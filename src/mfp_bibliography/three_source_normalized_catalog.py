"""Full-perimeter Three-Source Normalized Functional Catalog (MFP_ThreeSourceNormalized).

Implements ADR-009 / specs/three-source-normalized-catalog/ by reusing the three
existing source adapters without reimplementing them:
- mfp_bibliography.functional_claims_moonprot
- mfp_bibliography.functional_claims_multitask
- mfp_bibliography.functional_claims_plantmp
"""

from __future__ import annotations

import copy
import csv
import hashlib
import io
import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from mfp_bibliography.functional_claims_moonprot import (
    ANNOTATION_ID_SCHEME_VERSION as MOONPROT_ANN_SCHEME,
    CLAIM_ID_SCHEME_VERSION as MOONPROT_CLAIM_SCHEME,
    EXTRACTION_METHOD as MOONPROT_EXTRACTION_METHOD,
    SOURCE_ID as MOONPROT_SOURCE_ID,
    extract_claims_from_moonprot_record,
)
from mfp_bibliography.functional_claims_multitask import (
    ANNOTATION_ID_SCHEME_VERSION as MULTITASK_ANN_SCHEME,
    CLAIM_ID_SCHEME_VERSION as MULTITASK_CLAIM_SCHEME,
    EXTRACTION_METHOD as MULTITASK_EXTRACTION_METHOD,
    SOURCE_ID as MULTITASK_SOURCE_ID,
    extract_claims_from_multitask_row,
)
from mfp_bibliography.functional_claims_plantmp import (
    ANNOTATION_ID_SCHEME_VERSION as PLANTMP_ANN_SCHEME,
    CLAIM_ID_SCHEME_VERSION as PLANTMP_CLAIM_SCHEME,
    EXTRACTION_METHOD as PLANTMP_EXTRACTION_METHOD,
    SOURCE_ID as PLANTMP_SOURCE_ID,
    extract_claims_from_plantmp_row,
)
from mfp_bibliography.moonprot_parser import (
    MoonProtKnownAbsentError,
    MoonProtParseError,
    parse_moonprot_html,
)

DATASET_NAME = "MFP_ThreeSourceNormalized"
QUARANTINE_STATUS_PENDING = "pending_quarantine_review"
AUTHORIZED_THREE_SOURCES = frozenset(
    {MOONPROT_SOURCE_ID, MULTITASK_SOURCE_ID, PLANTMP_SOURCE_ID}
)

ROLE_SEMANTICS_BY_SOURCE: dict[str, str] = {
    MOONPROT_SOURCE_ID: "entry_display_order_not_canonical_vs_moonlighting",
    MULTITASK_SOURCE_ID: "source_declared_canonical_and_moonlighting",
    PLANTMP_SOURCE_ID: "source_declared_canonical_and_moonlighting_bp_mf_grouped",
}

CLAIMS_FIELDS = [
    "claim_id",
    "protein_id",
    "source_id",
    "source_record_id",
    "claim_index",
    "claim_role_raw",
    "raw_claim_field",
    "raw_claim_value",
    "claim_assertion_type",
    "source_go_ids",
    "source_go_aspects",
    "source_ec_number",
    "linked_reference_ids",
    "record_reference_ids",
    "raw_file_path",
    "raw_row_or_url",
    "extraction_method",
    "claim_status",
    "notes",
]

ANNOTATIONS_FIELDS = [
    "annotation_id",
    "protein_id",
    "source_id",
    "source_record_id",
    "claim_id",
    "source_field",
    "annotation_index",
    "raw_annotation_text",
    "go_id",
    "go_aspect",
    "term_name",
    "evidence_raw",
    "annotation_status",
    "notes",
]

COVERAGE_FIELDS = [
    "source_record_id",
    "protein_id",
    "source_id",
    "claims_extracted_count",
    "coverage_status",
    "metadata_annotation_raw",
    "notes",
    "quarantine_status",
]

F1_F2_VIEW_FIELDS = [
    "protein_id",
    "source_id",
    "source_record_id",
    "f1_text",
    "f2_text",
    "has_additional_functions",
    "extra_functions_count",
    "total_claims_count",
    "role_semantics",
    "source_certainty_raw",
    "linked_reference_ids",
    "record_reference_ids",
    "quarantine_status",
    "raw_file_path",
    "raw_row_or_url",
]


def compute_sha256_bytes(data: bytes) -> str:
    """Compute SHA-256 hex digest of raw bytes."""
    return hashlib.sha256(data).hexdigest()


def serialize_csv(rows: list[dict[str, Any]], fieldnames: list[str]) -> bytes:
    """Serialize row dicts into deterministic LF-terminated UTF-8 CSV bytes."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        serialized: dict[str, Any] = {}
        for key in fieldnames:
            val = row.get(key)
            if val is None:
                serialized[key] = ""
            elif isinstance(val, bool):
                serialized[key] = "true" if val else "false"
            else:
                serialized[key] = val
        writer.writerow(serialized)
    return buf.getvalue().encode("utf-8")


def load_quarantine_register(quarantine_path: Path) -> set[str]:
    """Load authoritative accession_syntax quarantine source_record_ids."""
    quarantined: set[str] = set()
    with quarantine_path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row.get("quarantine_category") == "accession_syntax":
                srid = (row.get("source_record_id") or "").strip()
                if srid:
                    quarantined.add(srid)
    return quarantined


def load_v030_catalog_lookup(
    source_records_path: Path,
    proteins_path: Path,
) -> dict[str, dict[str, str]]:
    """Load authoritative source_record_id -> protein_id mapping from v0.3.0."""
    valid_proteins: set[str] = set()
    with proteins_path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            pid = (row.get("protein_id") or "").strip()
            if pid:
                valid_proteins.add(pid)

    lookups: dict[str, dict[str, str]] = {src: {} for src in AUTHORIZED_THREE_SOURCES}
    with source_records_path.open("r", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            src = (row.get("source_name") or "").strip()
            if src not in AUTHORIZED_THREE_SOURCES:
                continue
            srid = (row.get("source_record_id") or "").strip()
            pid = (row.get("protein_id") or "").strip()
            if srid and pid:
                if valid_proteins and pid not in valid_proteins:
                    raise ValueError(
                        f"Catalog integrity violation: {src} {srid} references unknown protein {pid}"
                    )
                lookups[src][srid] = pid
    return lookups


def _dedup_join(values: list[str | None], sep: str = "; ") -> str | None:
    seen: set[str] = set()
    ordered: list[str] = []
    for val in values:
        if val and val not in seen:
            seen.add(val)
            ordered.append(val)
    return sep.join(ordered) if ordered else None


def build_f1_f2_view_row(
    source_id: str,
    source_record_id: str,
    protein_id: str | None,
    claims: list[dict[str, Any]],
    quarantine_status: str | None,
    raw_file_path: str,
    raw_row_or_url: str,
    source_certainty_raw: str | None = None,
    record_reference_ids: str | None = None,
) -> dict[str, Any]:
    """Derive a non-lossy F1/F2 inspection row from extracted claims."""
    role_semantics = ROLE_SEMANTICS_BY_SOURCE[source_id]
    total_claims = len(claims)

    f1_text: str | None = None
    f2_text: str | None = None
    extra_count = 0
    linked_refs: str | None = None
    rec_refs = record_reference_ids

    if source_id == MOONPROT_SOURCE_ID:
        if total_claims >= 1:
            f1_text = claims[0]["raw_claim_value"]
        if total_claims >= 2:
            f2_text = claims[1]["raw_claim_value"]
        extra_count = max(0, total_claims - 2)
        linked_refs = _dedup_join([c.get("linked_reference_ids") for c in claims], sep="; ")
        rec_refs = None
    elif source_id == MULTITASK_SOURCE_ID:
        for c in claims:
            if c.get("claim_role_raw") == "Canonical_Function":
                f1_text = c["raw_claim_value"]
            elif c.get("claim_role_raw") == "Moonlighting_function":
                f2_text = c["raw_claim_value"]
            if rec_refs is None and c.get("record_reference_ids"):
                rec_refs = c["record_reference_ids"]
    elif source_id == PLANTMP_SOURCE_ID:
        canonical_vals = [
            c["raw_claim_value"]
            for c in claims
            if c.get("claim_role_raw") == "canonical"
        ]
        moon_vals = [
            c["raw_claim_value"]
            for c in claims
            if c.get("claim_role_raw") == "moonlighting"
        ]
        f1_text = " | ".join(canonical_vals) if canonical_vals else None
        f2_text = " | ".join(moon_vals) if moon_vals else None
        for c in claims:
            if rec_refs is None and c.get("record_reference_ids"):
                rec_refs = c["record_reference_ids"]
    else:
        raise ValueError(f"Unsupported source_id for F1/F2 view: {source_id}")

    return {
        "protein_id": protein_id,
        "source_id": source_id,
        "source_record_id": source_record_id,
        "f1_text": f1_text,
        "f2_text": f2_text,
        "has_additional_functions": extra_count > 0,
        "extra_functions_count": extra_count,
        "total_claims_count": total_claims,
        "role_semantics": role_semantics,
        "source_certainty_raw": source_certainty_raw,
        "linked_reference_ids": linked_refs,
        "record_reference_ids": rec_refs,
        "quarantine_status": quarantine_status,
        "raw_file_path": raw_file_path,
        "raw_row_or_url": raw_row_or_url,
    }


def _typed_error_coverage(
    source_id: str,
    source_record_id: str,
    protein_id: str | None,
    quarantine_status: str | None,
    exc: Exception,
) -> dict[str, Any]:
    return {
        "source_record_id": source_record_id,
        "protein_id": None if quarantine_status else protein_id,
        "source_id": source_id,
        "claims_extracted_count": 0,
        "coverage_status": "parse_failure",
        "metadata_annotation_raw": None,
        "notes": f"extraction_error: {type(exc).__name__}: {exc}",
        "quarantine_status": quarantine_status,
    }


def process_moonprot_records(
    moonprot_dir: Path,
    catalog_lookup: dict[str, str],
    quarantined_ids: set[str],
    limit: int | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, str]]]:
    """Process MoonProt HTML records via artifact_index.csv and existing adapter."""
    index_path = moonprot_dir / "artifact_index.csv"
    with index_path.open("r", encoding="utf-8", newline="") as handle:
        entries = list(csv.DictReader(handle))

    entries.sort(key=lambda r: int(r["mpid"]))
    if limit is not None:
        entries = entries[:limit]

    claims_all: list[dict[str, Any]] = []
    annotations_all: list[dict[str, Any]] = []
    coverage_all: list[dict[str, Any]] = []
    f1_f2_all: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []

    for entry in entries:
        mpid = entry["mpid"].strip()
        srid = f"moonprot_{mpid}"
        raw_rel_path = (entry.get("raw_file_path") or f"data/raw/moonprot/mpid_{mpid}.html").strip()
        html_path = moonprot_dir / Path(raw_rel_path).name
        url_locator = (entry.get("url") or f"http://www.moonlightingproteins.org/protein_detail/?mpid={mpid}").strip()

        is_quarantined = srid in quarantined_ids
        q_status = QUARANTINE_STATUS_PENDING if is_quarantined else None
        expected_pid = None if is_quarantined else catalog_lookup.get(srid)

        try:
            html_content = html_path.read_text(encoding="utf-8")
            parsed_record = parse_moonprot_html(html_content, expected_mpid=mpid)
            claims, annotations, coverage = extract_claims_from_moonprot_record(
                parsed_record,
                source_record_id=srid,
                protein_id=None if is_quarantined else expected_pid,
                catalog_lookup=None if is_quarantined else catalog_lookup,
                allow_unanchored=False,
                raw_file_path=raw_rel_path,
                raw_row_or_url=url_locator,
                return_annotations=True,
                raw_content=html_content,
                allow_quarantine_extraction=is_quarantined,
            )
            coverage["quarantine_status"] = q_status
            claims_all.extend(claims)
            annotations_all.extend(annotations)
            coverage_all.append(coverage)
            f1_f2_all.append(
                build_f1_f2_view_row(
                    source_id=MOONPROT_SOURCE_ID,
                    source_record_id=srid,
                    protein_id=coverage["protein_id"],
                    claims=claims,
                    quarantine_status=q_status,
                    raw_file_path=raw_rel_path,
                    raw_row_or_url=url_locator,
                )
            )
        except (MoonProtParseError, MoonProtKnownAbsentError, OSError, ValueError, KeyError) as exc:
            errors.append({"source_id": MOONPROT_SOURCE_ID, "source_record_id": srid, "error": f"{type(exc).__name__}: {exc}"})
            cov = _typed_error_coverage(MOONPROT_SOURCE_ID, srid, expected_pid, q_status, exc)
            coverage_all.append(cov)
            f1_f2_all.append(
                build_f1_f2_view_row(
                    source_id=MOONPROT_SOURCE_ID,
                    source_record_id=srid,
                    protein_id=cov["protein_id"],
                    claims=[],
                    quarantine_status=q_status,
                    raw_file_path=raw_rel_path,
                    raw_row_or_url=url_locator,
                )
            )

    return claims_all, annotations_all, coverage_all, f1_f2_all, errors


def process_multitask_records(
    multitask_csv_path: Path,
    catalog_lookup: dict[str, str],
    quarantined_ids: set[str],
    limit: int | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, str]]]:
    """Process MultitaskProtDB-II CSV rows using the existing adapter."""
    with multitask_csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    if limit is not None:
        rows = rows[:limit]

    claims_all: list[dict[str, Any]] = []
    annotations_all: list[dict[str, Any]] = []
    coverage_all: list[dict[str, Any]] = []
    f1_f2_all: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []

    raw_rel = "data/raw/multitaskprotdb-ii/proteins.csv"

    for idx, row in enumerate(rows, start=1):
        srid = f"multitaskprotdb_ii_row_{idx}"
        raw_locator = f"row:{idx + 1}"
        is_quarantined = srid in quarantined_ids
        q_status = QUARANTINE_STATUS_PENDING if is_quarantined else None
        expected_pid = None if is_quarantined else catalog_lookup.get(srid)
        raw_ref = (row.get("Reference") or "").strip() or None

        try:
            claims, annotations, coverage = extract_claims_from_multitask_row(
                row=row,
                row_index=idx,
                protein_id=expected_pid,
                raw_file_path=raw_rel,
                return_annotations=True,
            )
            coverage["quarantine_status"] = q_status
            claims_all.extend(claims)
            annotations_all.extend(annotations)
            coverage_all.append(coverage)
            f1_f2_all.append(
                build_f1_f2_view_row(
                    source_id=MULTITASK_SOURCE_ID,
                    source_record_id=srid,
                    protein_id=coverage["protein_id"],
                    claims=claims,
                    quarantine_status=q_status,
                    raw_file_path=raw_rel,
                    raw_row_or_url=raw_locator,
                    record_reference_ids=raw_ref,
                )
            )
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append({"source_id": MULTITASK_SOURCE_ID, "source_record_id": srid, "error": f"{type(exc).__name__}: {exc}"})
            cov = _typed_error_coverage(MULTITASK_SOURCE_ID, srid, expected_pid, q_status, exc)
            coverage_all.append(cov)
            f1_f2_all.append(
                build_f1_f2_view_row(
                    source_id=MULTITASK_SOURCE_ID,
                    source_record_id=srid,
                    protein_id=cov["protein_id"],
                    claims=[],
                    quarantine_status=q_status,
                    raw_file_path=raw_rel,
                    raw_row_or_url=raw_locator,
                    record_reference_ids=raw_ref,
                )
            )

    return claims_all, annotations_all, coverage_all, f1_f2_all, errors


def process_plantmp_records(
    plantmp_csv_path: Path,
    catalog_lookup: dict[str, str],
    quarantined_ids: set[str],
    limit: int | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, str]]]:
    """Process PlantMP CSV rows using the existing adapter."""
    with plantmp_csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    if limit is not None:
        rows = rows[:limit]

    claims_all: list[dict[str, Any]] = []
    annotations_all: list[dict[str, Any]] = []
    coverage_all: list[dict[str, Any]] = []
    f1_f2_all: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []

    raw_rel = "data/raw/plantmp/PlantMP_all.csv"

    for idx, row in enumerate(rows, start=1):
        order = (row.get("order") or "").strip()
        srid = f"plantmp_order_{order}" if order else f"plantmp_order_{idx}"
        raw_locator = f"order:{order}" if order else f"row:{idx + 1}"
        is_quarantined = srid in quarantined_ids
        q_status = QUARANTINE_STATUS_PENDING if is_quarantined else None
        expected_pid = None if is_quarantined else catalog_lookup.get(srid)
        certainty_raw = (row.get("type") or "").strip() or None
        raw_ref = (row.get("pubmed_id") or "").strip() or None

        try:
            claims, annotations, coverage = extract_claims_from_plantmp_row(
                row=row,
                row_index=idx,
                protein_id=None if is_quarantined else expected_pid,
                catalog_lookup=None if is_quarantined else catalog_lookup,
                allow_unanchored=False,
                raw_file_path=raw_rel,
                return_annotations=True,
                allow_quarantine_extraction=is_quarantined,
            )
            coverage["quarantine_status"] = q_status
            claims_all.extend(claims)
            annotations_all.extend(annotations)
            coverage_all.append(coverage)
            f1_f2_all.append(
                build_f1_f2_view_row(
                    source_id=PLANTMP_SOURCE_ID,
                    source_record_id=srid,
                    protein_id=coverage["protein_id"],
                    claims=claims,
                    quarantine_status=q_status,
                    raw_file_path=raw_rel,
                    raw_row_or_url=raw_locator,
                    source_certainty_raw=certainty_raw,
                    record_reference_ids=raw_ref,
                )
            )
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append({"source_id": PLANTMP_SOURCE_ID, "source_record_id": srid, "error": f"{type(exc).__name__}: {exc}"})
            cov = _typed_error_coverage(PLANTMP_SOURCE_ID, srid, expected_pid, q_status, exc)
            coverage_all.append(cov)
            f1_f2_all.append(
                build_f1_f2_view_row(
                    source_id=PLANTMP_SOURCE_ID,
                    source_record_id=srid,
                    protein_id=cov["protein_id"],
                    claims=[],
                    quarantine_status=q_status,
                    raw_file_path=raw_rel,
                    raw_row_or_url=raw_locator,
                    source_certainty_raw=certainty_raw,
                    record_reference_ids=raw_ref,
                )
            )

    return claims_all, annotations_all, coverage_all, f1_f2_all, errors


def _make_nullable_protein_schema(schema: dict[str, Any]) -> dict[str, Any]:
    copied = copy.deepcopy(schema)
    copied["properties"]["protein_id"] = {
        "type": ["string", "null"],
        "pattern": copied["properties"]["protein_id"]["pattern"],
    }
    return copied


def validate_normalized_catalog(
    claims: list[dict[str, Any]],
    annotations: list[dict[str, Any]],
    coverage: list[dict[str, Any]],
    f1_f2_view: list[dict[str, Any]],
    schemas_dir: Path,
    quarantined_ids: set[str],
) -> dict[str, int]:
    """Validate all four output tables against Draft 2020-12 JSON Schemas."""
    claims_schema = json.loads((schemas_dir / "functional_claims.schema.json").read_text(encoding="utf-8"))
    ann_schema = json.loads((schemas_dir / "source_go_annotations.schema.json").read_text(encoding="utf-8"))
    cov_schema = json.loads((schemas_dir / "functional_coverage.schema.json").read_text(encoding="utf-8"))
    f1_f2_schema = json.loads((schemas_dir / "three_source_f1_f2_view.schema.json").read_text(encoding="utf-8"))

    claims_eligible_val = Draft202012Validator(claims_schema)
    claims_quar_val = Draft202012Validator(_make_nullable_protein_schema(claims_schema))
    ann_eligible_val = Draft202012Validator(ann_schema)
    ann_quar_val = Draft202012Validator(_make_nullable_protein_schema(ann_schema))
    cov_base_val = Draft202012Validator(cov_schema)
    f1_f2_val = Draft202012Validator(f1_f2_schema)

    for row in claims:
        if row["source_record_id"] in quarantined_ids:
            claims_quar_val.validate(row)
        else:
            claims_eligible_val.validate(row)

    for row in annotations:
        if row["source_record_id"] in quarantined_ids:
            ann_quar_val.validate(row)
        else:
            ann_eligible_val.validate(row)

    for row in coverage:
        q_status = row.get("quarantine_status")
        if q_status not in (None, QUARANTINE_STATUS_PENDING):
            raise ValueError(f"Invalid quarantine_status {q_status!r} for {row['source_record_id']}")
        base_row = {k: v for k, v in row.items() if k != "quarantine_status"}
        cov_base_val.validate(base_row)

    for row in f1_f2_view:
        f1_f2_val.validate(row)

    return {
        "claims_validated": len(claims),
        "annotations_validated": len(annotations),
        "coverage_validated": len(coverage),
        "f1_f2_view_validated": len(f1_f2_view),
    }


def build_three_source_normalized_catalog(
    repo_root: Path,
    output_dir: Path,
    moonprot_limit: int | None = None,
    multitask_limit: int | None = None,
    plantmp_limit: int | None = None,
) -> dict[str, Any]:
    """Run the full-perimeter (or bounded-limit) offline catalog build."""
    raw_moonprot_dir = repo_root / "data" / "raw" / "moonprot"
    raw_multitask_path = repo_root / "data" / "raw" / "multitaskprotdb-ii" / "proteins.csv"
    raw_plantmp_path = repo_root / "data" / "raw" / "plantmp" / "PlantMP_all.csv"
    v030_dir = repo_root / "releases" / "mfp-catalog-candidate-v0.3.0"
    quarantine_path = repo_root / "data" / "curated" / "audit" / "three_source_quarantine_register.csv"
    schemas_dir = repo_root / "data" / "curated"

    quarantined_ids = load_quarantine_register(quarantine_path)
    catalog_lookups = load_v030_catalog_lookup(
        v030_dir / "mfp_source_records.csv",
        v030_dir / "mfp_proteins.csv",
    )

    m_claims, m_ann, m_cov, m_view, m_err = process_moonprot_records(
        raw_moonprot_dir, catalog_lookups[MOONPROT_SOURCE_ID], quarantined_ids, limit=moonprot_limit
    )
    t_claims, t_ann, t_cov, t_view, t_err = process_multitask_records(
        raw_multitask_path, catalog_lookups[MULTITASK_SOURCE_ID], quarantined_ids, limit=multitask_limit
    )
    p_claims, p_ann, p_cov, p_view, p_err = process_plantmp_records(
        raw_plantmp_path, catalog_lookups[PLANTMP_SOURCE_ID], quarantined_ids, limit=plantmp_limit
    )

    claims = sorted(
        m_claims + t_claims + p_claims,
        key=lambda r: (r["protein_id"] or "", r["source_id"], r["source_record_id"], r["claim_index"], r["claim_id"]),
    )
    annotations = sorted(
        m_ann + t_ann + p_ann,
        key=lambda r: (r["protein_id"] or "", r["source_id"], r["source_record_id"], r["source_field"], r["annotation_index"], r["annotation_id"]),
    )
    coverage = sorted(
        m_cov + t_cov + p_cov,
        key=lambda r: (r["protein_id"] or "", r["source_id"], r["source_record_id"]),
    )
    f1_f2_view = sorted(
        m_view + t_view + p_view,
        key=lambda r: (r["protein_id"] or "", r["source_id"], r["source_record_id"]),
    )
    errors = m_err + t_err + p_err

    validation_counts = validate_normalized_catalog(
        claims, annotations, coverage, f1_f2_view, schemas_dir, quarantined_ids
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    artifacts_bytes = {
        "three_source_claims.csv": serialize_csv(claims, CLAIMS_FIELDS),
        "three_source_go_annotations.csv": serialize_csv(annotations, ANNOTATIONS_FIELDS),
        "three_source_coverage.csv": serialize_csv(coverage, COVERAGE_FIELDS),
        "three_source_f1_f2_view.csv": serialize_csv(f1_f2_view, F1_F2_VIEW_FIELDS),
    }

    for filename, payload in artifacts_bytes.items():
        (output_dir / filename).write_bytes(payload)

    quarantined_in_run = sum(1 for r in coverage if r.get("quarantine_status") == QUARANTINE_STATUS_PENDING)
    manifest = {
        "manifest_version": "1.0.0",
        "dataset_name": DATASET_NAME,
        "governing_adr": "ADR-009",
        "counts": {
            "total_coverage_rows": len(coverage),
            "by_source": {
                MOONPROT_SOURCE_ID: len(m_cov),
                MULTITASK_SOURCE_ID: len(t_cov),
                PLANTMP_SOURCE_ID: len(p_cov),
            },
            "quarantined_rows": quarantined_in_run,
            "eligible_rows": len(coverage) - quarantined_in_run,
            "claims": len(claims),
            "go_annotations": len(annotations),
            "f1_f2_view_rows": len(f1_f2_view),
            "extraction_errors": len(errors),
        },
        "extraction_errors": errors,
        "code_provenance": {
            MOONPROT_SOURCE_ID: {
                "extraction_method": MOONPROT_EXTRACTION_METHOD,
                "claim_scheme": MOONPROT_CLAIM_SCHEME,
                "annotation_scheme": MOONPROT_ANN_SCHEME,
            },
            MULTITASK_SOURCE_ID: {
                "extraction_method": MULTITASK_EXTRACTION_METHOD,
                "claim_scheme": MULTITASK_CLAIM_SCHEME,
                "annotation_scheme": MULTITASK_ANN_SCHEME,
            },
            PLANTMP_SOURCE_ID: {
                "extraction_method": PLANTMP_EXTRACTION_METHOD,
                "claim_scheme": PLANTMP_CLAIM_SCHEME,
                "annotation_scheme": PLANTMP_ANN_SCHEME,
            },
        },
        "artifacts": {
            name: {"sha256": compute_sha256_bytes(payload), "size_bytes": len(payload)}
            for name, payload in sorted(artifacts_bytes.items())
        },
        "validation": validation_counts,
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    (output_dir / "manifest.json").write_bytes(manifest_bytes)

    checksum_lines = [
        f"{compute_sha256_bytes(payload)}  {name}"
        for name, payload in sorted(artifacts_bytes.items())
    ]
    checksum_lines.append(f"{compute_sha256_bytes(manifest_bytes)}  manifest.json")
    checksum_lines.sort(key=lambda line: line.split("  ", 1)[1])
    checksums_bytes = ("\n".join(checksum_lines) + "\n").encode("utf-8")
    (output_dir / "checksums.sha256").write_bytes(checksums_bytes)

    return manifest
