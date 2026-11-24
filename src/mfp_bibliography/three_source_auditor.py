"""Three-Source Catalog Inventory and Biological Identity Auditor.

This module implements the audit logic specified in SPEC-THREE-SOURCE-INVENTORY-AUDIT-001.
It performs an offline, reproducible audit across the three authorized multi-functional
protein sources:
  - SRC_MOONPROT
  - SRC_MULTITASKPROTDB_II
  - SRC_PLANTMP

All audit checks operate offline with zero network calls and enforce strict
relational, syntactic, and ontological invariants.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shutil
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set, Tuple

import jsonschema

# Regular expression for canonical UniProtKB accession format (offline syntax validation)
# Formats: [A-N,R-Z][0-9][A-Z][A-Z, 0-9][A-Z, 0-9][0-9] (6-char) or [O,P,Q][0-9][A-Z, 0-9]{3}[0-9] (6-char)
# or 10-char accessions: [A-N,R-Z][0-9][A-Z][A-Z, 0-9][A-Z, 0-9][0-9][A-Z][A-Z, 0-9][A-Z, 0-9][0-9]
UNIPROT_ACCESSION_REGEX = re.compile(
    r"^([A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9]|[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9][A-Z][A-Z0-9]{2}[0-9])$"
)

# Regular expression for standard Gene Ontology identifiers
GO_IDENTIFIER_REGEX = re.compile(r"^GO:[0-9]{7}$")

# Authorized three sources in scope
AUTHORIZED_SOURCES = {
    "SRC_MOONPROT",
    "SRC_MULTITASKPROTDB_II",
    "SRC_PLANTMP",
}

# Mandatory candidate release artifacts (spec.md §2.1 & MANIFEST.json)
MANDATORY_RELEASE_TABLES = [
    "mfp_source_records.csv",
    "mfp_proteins.csv",
    "mfp_identifiers.csv",
    "mfp_assertions.csv",
    "mfp_coverage.csv",
]
MANDATORY_RELEASE_FILES = MANDATORY_RELEASE_TABLES + ["MANIFEST.json"]

# Minimum expected headers based on DATA_DICTIONARY.md and scripts/build_mfp_catalog_mvp.py
EXPECTED_TABLE_HEADERS = {
    "mfp_source_records.csv": {"source_name", "source_record_id", "protein_id", "uniprot_id"},
    "mfp_proteins.csv": {"protein_id"},
    "mfp_identifiers.csv": {"protein_id", "identifier_value", "source_name", "source_record_id"},
    "mfp_assertions.csv": {"protein_id", "source_name", "source_record_id", "assertion_type", "assertion_value"},
    "mfp_coverage.csv": {"mpid", "status"},
}

SUMMARY_FIELDNAMES = [
    "metric_category",
    "source_name",
    "metric_name",
    "cardinality",
    "denominator",
    "percentage",
    "verification_status",
    "notes",
]

QUARANTINE_FIELDNAMES = [
    "source_record_id",
    "source_name",
    "row_locator",
    "protein_id",
    "uniprot_id",
    "quarantine_category",
    "primary_reason_code",
    "evidence_detail",
    "curatorial_action_required",
]

RELATIONAL_VIOLATION_CODES = {
    "source_record_key_collision",
    "missing_foreign_protein_id",
    "orphan_identifier_record",
    "orphan_assertion_record",
    "orphan_coverage_status_record",
    "unlinked_assertion_record",
    "row_conservation_violation",
}


class AuditOperationalError(RuntimeError):
    """Operational failure preventing audit execution (missing inputs, bad headers, schema violations)."""


def compute_file_sha256(path: Path) -> str:
    """Compute the hexadecimal SHA-256 digest of a local file."""
    hasher = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


@dataclass(frozen=True)
class QuarantineIncident:
    """Represents a single quarantine incident event.

    Compound primary key: (source_name, source_record_id, row_locator, primary_reason_code).
    """

    source_record_id: str
    source_name: str
    row_locator: str
    protein_id: Optional[str]
    uniprot_id: Optional[str]
    quarantine_category: str
    primary_reason_code: str
    evidence_detail: str
    curatorial_action_required: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert incident to a serializable dictionary matching the schema."""
        return {
            "source_record_id": self.source_record_id,
            "source_name": self.source_name,
            "row_locator": self.row_locator,
            "protein_id": self.protein_id,
            "uniprot_id": self.uniprot_id,
            "quarantine_category": self.quarantine_category,
            "primary_reason_code": self.primary_reason_code,
            "evidence_detail": self.evidence_detail,
            "curatorial_action_required": self.curatorial_action_required,
        }


@dataclass(frozen=True)
class InventorySummaryMetric:
    """Represents a single quantitative metric in the inventory summary."""

    metric_category: str
    source_name: str
    metric_name: str
    cardinality: int
    denominator: Optional[int]
    percentage: Optional[float]
    verification_status: str
    notes: Optional[str]

    def to_dict(self) -> Dict[str, Any]:
        """Convert metric to a serializable dictionary matching the schema."""
        return {
            "metric_category": self.metric_category,
            "source_name": self.source_name,
            "metric_name": self.metric_name,
            "cardinality": self.cardinality,
            "denominator": self.denominator,
            "percentage": self.percentage,
            "verification_status": self.verification_status,
            "notes": self.notes,
        }


@dataclass
class AuditReport:
    """Container for the complete audit output tables and verification state."""

    summary_rows: List[Dict[str, Any]] = field(default_factory=list)
    quarantine_rows: List[Dict[str, Any]] = field(default_factory=list)
    execution_status: str = "execution_success"  # execution_success | execution_failure
    verification_coverage: str = "complete_verification"  # complete_verification | partial_verification_raw_missing
    integrity_conformance: str = "integrity_conforming"  # integrity_conforming | non_conforming_integrity_violation
    input_digests: Dict[str, str] = field(default_factory=dict)


@dataclass
class ParsedRecord:
    """Represents a loaded source record with physical tracking."""

    source_record_id: str
    source_name: str
    protein_id: Optional[str]
    uniprot_id: Optional[str]
    raw_record_data: Dict[str, str]
    row_locator: str
    data_record_index: int


class QuarantineIncidentCollector:
    """Manages collection and deterministic deduplication/aggregation of quarantine incidents.

    Enforces the compound primary key:
      (source_name, source_record_id, row_locator, primary_reason_code)
    If multiple findings share this exact key, their evidence_detail values are deterministically
    aggregated (sorted and concatenated with '; ') without multiplying incident records.
    """

    def __init__(self) -> None:
        self._incidents: Dict[Tuple[str, str, str, str], QuarantineIncident] = {}
        self._evidence_parts: Dict[Tuple[str, str, str, str], List[str]] = {}

    def add_incident(
        self,
        source_record_id: str,
        source_name: str,
        row_locator: str,
        protein_id: Optional[str],
        uniprot_id: Optional[str],
        quarantine_category: str,
        primary_reason_code: str,
        evidence_detail: str,
        curatorial_action_required: str,
    ) -> None:
        """Add an incident or deterministically aggregate evidence if key already exists."""
        key = (source_name, source_record_id, row_locator, primary_reason_code)
        if key not in self._incidents:
            self._incidents[key] = QuarantineIncident(
                source_record_id=source_record_id,
                source_name=source_name,
                row_locator=row_locator,
                protein_id=protein_id,
                uniprot_id=uniprot_id,
                quarantine_category=quarantine_category,
                primary_reason_code=primary_reason_code,
                evidence_detail=evidence_detail,
                curatorial_action_required=curatorial_action_required,
            )
            self._evidence_parts[key] = [evidence_detail]
        else:
            if evidence_detail not in self._evidence_parts[key]:
                self._evidence_parts[key].append(evidence_detail)

    def get_incidents(self) -> List[QuarantineIncident]:
        """Return collected incidents sorted deterministically by compound key."""
        sorted_keys = sorted(self._incidents.keys())
        result: List[QuarantineIncident] = []
        for key in sorted_keys:
            base_incident = self._incidents[key]
            parts = sorted(self._evidence_parts[key])
            aggregated_detail = "; ".join(parts)
            result.append(
                QuarantineIncident(
                    source_record_id=base_incident.source_record_id,
                    source_name=base_incident.source_name,
                    row_locator=base_incident.row_locator,
                    protein_id=base_incident.protein_id,
                    uniprot_id=base_incident.uniprot_id,
                    quarantine_category=base_incident.quarantine_category,
                    primary_reason_code=base_incident.primary_reason_code,
                    evidence_detail=aggregated_detail,
                    curatorial_action_required=base_incident.curatorial_action_required,
                )
            )
        return result


def parse_csv_records(csv_path: Path) -> Tuple[List[Dict[str, str]], List[int]]:
    """Parse a CSV file and return the list of row dictionaries along with their 1-based data record indices.

    The 1-based data record index counts parsed logical CSV records, strictly excluding the header row,
    and is invariant to multi-line text fields within a record.
    """
    records: List[Dict[str, str]] = []
    record_indices: List[int] = []
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise AuditOperationalError(f"CSV file has no header: {csv_path}")
        idx = 1
        for row in reader:
            records.append({k: (v if v is not None else "") for k, v in row.items()})
            record_indices.append(idx)
            idx += 1
    return records, record_indices


def verify_mandatory_release_artifacts(candidate_release_dir: Path) -> Dict[str, str]:
    """Verify presence and readable headers of all six mandatory release artifacts per spec.md §2.1.

    Returns:
      Dictionary mapping filename to SHA-256 digest.
    Raises:
      AuditOperationalError if any mandatory artifact is missing or has an unreadable header.
    """
    if not candidate_release_dir.exists() or not candidate_release_dir.is_dir():
        raise AuditOperationalError(
            f"Candidate release directory does not exist or is not a directory: {candidate_release_dir}"
        )

    digests: Dict[str, str] = {}

    # Check presence of all 6 mandatory files
    for fname in MANDATORY_RELEASE_FILES:
        fpath = candidate_release_dir / fname
        if not fpath.is_file():
            raise AuditOperationalError(
                f"Missing mandatory release artifact: '{fname}' in {candidate_release_dir}"
            )
        digests[fname] = compute_file_sha256(fpath)

    # Validate MANIFEST.json can be parsed as JSON and verify declared table digests
    manifest_path = candidate_release_dir / "MANIFEST.json"
    try:
        with manifest_path.open("r", encoding="utf-8") as f:
            manifest_data = json.load(f)
    except Exception as exc:
        raise AuditOperationalError(f"MANIFEST.json is unparseable: {exc}") from exc

    packaged_outputs = manifest_data.get("packaged_outputs")
    if not isinstance(packaged_outputs, dict):
        raise AuditOperationalError(
            f"MANIFEST.json missing usable 'packaged_outputs' dictionary in {candidate_release_dir}"
        )

    for fname in MANDATORY_RELEASE_TABLES:
        if fname not in packaged_outputs:
            raise AuditOperationalError(
                f"MANIFEST.json missing declared digest entry for mandatory table '{fname}'"
            )
        entry = packaged_outputs[fname]
        if not isinstance(entry, dict) or "sha256" not in entry:
            raise AuditOperationalError(
                f"MANIFEST.json missing declared 'sha256' string for mandatory table '{fname}'"
            )
        declared_sha = str(entry["sha256"]).strip().lower()
        computed_sha = digests[fname].lower()
        if declared_sha != computed_sha:
            raise AuditOperationalError(
                f"Release digest mismatch for '{fname}': declared '{declared_sha}' != computed '{computed_sha}'"
            )

    # Validate headers of the 5 mandatory CSV tables
    for fname, expected_cols in EXPECTED_TABLE_HEADERS.items():
        csv_path = candidate_release_dir / fname
        try:
            with csv_path.open("r", encoding="utf-8", newline="") as f:
                reader = csv.reader(f)
                header = next(reader, None)
                if not header:
                    raise AuditOperationalError(f"Mandatory table '{fname}' is empty or lacks header row")
                header_set = {col.strip() for col in header}
                missing_cols = expected_cols - header_set
                if missing_cols:
                    raise AuditOperationalError(
                        f"Mandatory table '{fname}' missing required columns: {sorted(missing_cols)}"
                    )
        except StopIteration:
            raise AuditOperationalError(f"Mandatory table '{fname}' is empty")
        except Exception as exc:
            if isinstance(exc, AuditOperationalError):
                raise
            raise AuditOperationalError(f"Failed to read header from '{fname}': {exc}") from exc

    return digests


def load_three_source_catalog_records(
    candidate_release_dir: Path,
    collector: QuarantineIncidentCollector,
    repo_root: Path,
) -> Tuple[List[ParsedRecord], int, int]:
    """Load mfp_source_records.csv and enforce row tracking and key uniqueness invariants.

    Returns:
      (loaded_records, n_loaded_rows, n_distinct_keys)
    """
    source_records_path = candidate_release_dir / "mfp_source_records.csv"
    raw_rows, indices = parse_csv_records(source_records_path)
    n_loaded_rows = len(raw_rows)

    try:
        relative_path_str = str(source_records_path.relative_to(repo_root)).replace("\\", "/")
    except ValueError:
        relative_path_str = str(source_records_path).replace("\\", "/")

    parsed_records: List[ParsedRecord] = []
    seen_keys: Dict[Tuple[str, str], List[str]] = {}

    for row_dict, record_idx in zip(raw_rows, indices):
        source_name = row_dict.get("source_name", "").strip()
        source_record_id = row_dict.get("source_record_id", "").strip()
        protein_id = row_dict.get("protein_id", "").strip() or None
        uniprot_id = row_dict.get("uniprot_id", "").strip() or None

        row_locator = f"{relative_path_str}#record:{record_idx}"
        record = ParsedRecord(
            source_record_id=source_record_id,
            source_name=source_name,
            protein_id=protein_id,
            uniprot_id=uniprot_id,
            raw_record_data=row_dict,
            row_locator=row_locator,
            data_record_index=record_idx,
        )
        parsed_records.append(record)

        key = (source_name, source_record_id)
        if key not in seen_keys:
            seen_keys[key] = []
        seen_keys[key].append(row_locator)

    # Check key uniqueness without deduplicating rows
    n_distinct_keys = len(seen_keys)
    for (s_name, s_rec_id), locators in seen_keys.items():
        if len(locators) > 1:
            for loc in locators:
                collector.add_incident(
                    source_record_id=s_rec_id,
                    source_name=s_name,
                    row_locator=loc,
                    protein_id=None,
                    uniprot_id=None,
                    quarantine_category="structural_integrity",
                    primary_reason_code="source_record_key_collision",
                    evidence_detail=f"Key collision: ({s_name}, {s_rec_id}) appears in {len(locators)} rows: {', '.join(locators)}",
                    curatorial_action_required="Resolve source-local key ambiguity and preserve distinct rows",
                )

    return parsed_records, n_loaded_rows, n_distinct_keys


def audit_three_source_inventory(
    candidate_release_dir: Path,
    repo_root: Optional[Path] = None,
    raw_data_dir: Optional[Path] = None,
    allow_missing_raw: bool = False,
    quickgo_pilot_file: Optional[Path] = None,
) -> AuditReport:
    """Execute the full Three-Source Inventory and Biological Identity Audit.

    Args:
      candidate_release_dir: Directory containing candidate release v0.3.0 tables.
      repo_root: Root directory of repository (defaults to candidate_release_dir/../..).
      raw_data_dir: Path to raw data directory (data/raw/).
      allow_missing_raw: If True, allows absent MoonProt raw artifacts with partial_verification status (MultitaskProtDB-II and PlantMP remain strictly mandatory).
      quickgo_pilot_file: Path to QuickGO pilot annotations TSV if available.
    """
    if repo_root is None:
        repo_root = candidate_release_dir.resolve().parents[1]
    if raw_data_dir is None:
        raw_data_dir = repo_root / "data" / "raw"

    # 1. Verify mandatory release artifacts per spec.md §2.1
    input_digests = verify_mandatory_release_artifacts(candidate_release_dir)

    collector = QuarantineIncidentCollector()
    summary_metrics: List[InventorySummaryMetric] = []

    # 2. Load source records with row tracking
    parsed_records, n_loaded_rows, n_distinct_keys = load_three_source_catalog_records(
        candidate_release_dir=candidate_release_dir,
        collector=collector,
        repo_root=repo_root,
    )

    # Segregate records into in-scope and out-of-scope streams
    in_scope_records: List[ParsedRecord] = []
    out_of_scope_records: List[ParsedRecord] = []
    accounted_row_locators: Set[str] = set()

    for r in parsed_records:
        if r.source_name in AUTHORIZED_SOURCES:
            in_scope_records.append(r)
            accounted_row_locators.add(r.row_locator)
        else:
            out_of_scope_records.append(r)
            accounted_row_locators.add(r.row_locator)
            collector.add_incident(
                source_record_id=r.source_record_id,
                source_name=r.source_name,
                row_locator=r.row_locator,
                protein_id=r.protein_id,
                uniprot_id=r.uniprot_id,
                quarantine_category="structural_integrity",
                primary_reason_code="out_of_scope_source",
                evidence_detail=f"Source {r.source_name} is outside authorized three sources scope",
                curatorial_action_required="Exclude from three-source inventory candidate release",
            )

    # Independent row conservation check
    n_accounted_rows = len(accounted_row_locators)
    row_conservation_passed = (n_accounted_rows == n_loaded_rows)
    if not row_conservation_passed:
        # Detectable violation: produce diagnostic incident and non-conformance without unhandled exception
        collector.add_incident(
            source_record_id="CENSUS_ROW_CONSERVATION",
            source_name="ALL_THREE_SOURCES",
            row_locator=f"{candidate_release_dir.name}/mfp_source_records.csv#record:1",
            protein_id=None,
            uniprot_id=None,
            quarantine_category="structural_integrity",
            primary_reason_code="row_conservation_violation",
            evidence_detail=f"Row conservation violation: N_loaded_rows ({n_loaded_rows}) != N_accounted_rows ({n_accounted_rows})",
            curatorial_action_required="Investigate missing rows or accounting leak",
        )

    # Accounting & Census Metrics
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="census",
            source_name="ALL_THREE_SOURCES",
            metric_name="row_conservation_loaded_rows",
            cardinality=n_loaded_rows,
            denominator=n_loaded_rows,
            percentage=100.0,
            verification_status="verified",
            notes="Physical data rows loaded from candidate release mfp_source_records.csv",
        )
    )
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="census",
            source_name="ALL_THREE_SOURCES",
            metric_name="row_conservation_accounted_rows",
            cardinality=n_accounted_rows,
            denominator=n_loaded_rows,
            percentage=round((n_accounted_rows / n_loaded_rows * 100.0), 2) if n_loaded_rows > 0 else None,
            verification_status="integrity_conforming" if row_conservation_passed else "non_conforming_integrity_violation",
            notes="Total rows accounted for independently across output categories",
        )
    )
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="census",
            source_name="ALL_THREE_SOURCES",
            metric_name="distinct_source_record_keys",
            cardinality=n_distinct_keys,
            denominator=n_loaded_rows,
            percentage=round((n_distinct_keys / n_loaded_rows * 100.0), 2) if n_loaded_rows > 0 else None,
            verification_status="verified",
            notes="Distinct (source_name, source_record_id) keys before any deduplication",
        )
    )

    # Check 1: Cardinalities and Venn Partitions
    _reconcile_cardinalities_and_venn_partitions(in_scope_records, summary_metrics)

    # Check 2: Scoped Referential Integrity
    _audit_scoped_referential_integrity(candidate_release_dir, in_scope_records, collector, summary_metrics)

    # Check 3: Multiplicity Characterization
    _audit_source_entity_multiplicity(in_scope_records, collector, summary_metrics)

    # Check 4: Accession Syntax and Biological Identity
    _audit_accession_syntax_and_biological_identity(in_scope_records, collector, summary_metrics)

    # Check 5: Attribute Availability Matrix
    _audit_attribute_availability_matrix(in_scope_records, summary_metrics)

    # Check 6: Ontological Conformance and GO Standardization
    _audit_ontological_conformance(candidate_release_dir, in_scope_records, collector, summary_metrics)

    # Check 7: Typology of Missingness
    _audit_missingness_typology(in_scope_records, collector, summary_metrics)

    # Check 8: QuickGO Snapshot Coverage
    _audit_quickgo_snapshot_coverage(in_scope_records, quickgo_pilot_file, summary_metrics)

    # Raw Data Artifacts Cross-Check
    raw_status, raw_digests = _cross_check_raw_source_artifacts(
        raw_data_dir=raw_data_dir,
        allow_missing_raw=allow_missing_raw,
        summary_metrics=summary_metrics,
    )
    input_digests.update(raw_digests)

    # Aggregate incidents
    quarantine_incidents = collector.get_incidents()
    quarantine_rows = [inc.to_dict() for inc in quarantine_incidents]

    # Quarantine key census by category per spec.md §5.3 & §6.1
    structural_keys = {
        (r.source_name, r.source_record_id)
        for r in quarantine_incidents
        if r.quarantine_category == "structural_integrity"
    }
    curatorial_keys = {
        (r.source_name, r.source_record_id)
        for r in quarantine_incidents
        if r.quarantine_category != "structural_integrity"
    }
    total_affected_keys = {
        (r.source_name, r.source_record_id)
        for r in quarantine_incidents
    }

    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="quarantine_census",
            source_name="ALL_THREE_SOURCES",
            metric_name="affected_keys_structural_integrity",
            cardinality=len(structural_keys),
            denominator=n_distinct_keys,
            percentage=round((len(structural_keys) / n_distinct_keys * 100.0), 2) if n_distinct_keys > 0 else None,
            verification_status="verified",
            notes="Distinct (source_name, source_record_id) keys with >=1 structural integrity incident. Non-disjoint subset of total quarantined keys; may overlap with curatorial keys.",
        )
    )
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="quarantine_census",
            source_name="ALL_THREE_SOURCES",
            metric_name="affected_keys_curatorial_or_multiplicity",
            cardinality=len(curatorial_keys),
            denominator=n_distinct_keys,
            percentage=round((len(curatorial_keys) / n_distinct_keys * 100.0), 2) if n_distinct_keys > 0 else None,
            verification_status="verified",
            notes="Distinct (source_name, source_record_id) keys with >=1 curatorial or multiplicity incident. Non-disjoint subset of total quarantined keys; may overlap with structural keys.",
        )
    )
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="quarantine_census",
            source_name="ALL_THREE_SOURCES",
            metric_name="affected_keys_total_quarantined",
            cardinality=len(total_affected_keys),
            denominator=n_distinct_keys,
            percentage=round((len(total_affected_keys) / n_distinct_keys * 100.0), 2) if n_distinct_keys > 0 else None,
            verification_status="verified",
            notes="Distinct (source_name, source_record_id) keys with >=1 quarantine incident of any category. Union of structural and curatorial keys; non-disjoint (sum of subsets may exceed total).",
        )
    )

    summary_rows = [m.to_dict() for m in summary_metrics]

    # Independent Three-Dimensional Status Reporting per spec.md §4.9
    execution_status = "execution_success"
    verification_coverage = "complete_verification" if raw_status else "partial_verification_raw_missing"

    integrity_conformance = "integrity_conforming"
    # Propagate any structural integrity violation detected in metrics or quarantine register
    has_structural_metric_violation = any(
        m.verification_status == "non_conforming_integrity_violation"
        for m in summary_metrics
    )
    has_structural_quarantine_incident = any(
        r["quarantine_category"] == "structural_integrity"
        or r["primary_reason_code"] in RELATIONAL_VIOLATION_CODES
        for r in quarantine_rows
    )
    if not row_conservation_passed or has_structural_metric_violation or has_structural_quarantine_incident:
        integrity_conformance = "non_conforming_integrity_violation"

    return AuditReport(
        summary_rows=summary_rows,
        quarantine_rows=quarantine_rows,
        execution_status=execution_status,
        verification_coverage=verification_coverage,
        integrity_conformance=integrity_conformance,
        input_digests=input_digests,
    )


def _reconcile_cardinalities_and_venn_partitions(
    records: Sequence[ParsedRecord],
    summary_metrics: List[InventorySummaryMetric],
) -> None:
    """Compute per-source entity sets, pairwise intersections, triple intersection, and disjoint partitions."""
    source_protein_map: Dict[str, Set[str]] = {s: set() for s in AUTHORIZED_SOURCES}
    source_record_counts: Dict[str, int] = {s: 0 for s in AUTHORIZED_SOURCES}

    for r in records:
        source_record_counts[r.source_name] += 1
        if r.protein_id:
            source_protein_map[r.source_name].add(r.protein_id)

    # Per-source census
    for s_name in sorted(AUTHORIZED_SOURCES):
        summary_metrics.append(
            InventorySummaryMetric(
                metric_category="census",
                source_name=s_name,
                metric_name="source_records_count",
                cardinality=source_record_counts[s_name],
                denominator=len(records),
                percentage=round((source_record_counts[s_name] / len(records) * 100.0), 2)
                if len(records) > 0
                else None,
                verification_status="verified",
                notes=f"Total records loaded for {s_name}",
            )
        )
        summary_metrics.append(
            InventorySummaryMetric(
                metric_category="census",
                source_name=s_name,
                metric_name="unique_protein_entities",
                cardinality=len(source_protein_map[s_name]),
                denominator=None,
                percentage=None,
                verification_status="verified",
                notes=f"Unique protein_id entities observed in {s_name}",
            )
        )

    # Venn calculations
    s_moon = source_protein_map["SRC_MOONPROT"]
    s_multi = source_protein_map["SRC_MULTITASKPROTDB_II"]
    s_plant = source_protein_map["SRC_PLANTMP"]

    all_entities = s_moon | s_multi | s_plant
    triple_intersection = s_moon & s_multi & s_plant

    inter_moon_multi = s_moon & s_multi
    inter_moon_plant = s_moon & s_plant
    inter_multi_plant = s_multi & s_plant

    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="venn_partition",
            source_name="ALL_THREE_SOURCES",
            metric_name="universe_unique_protein_entities",
            cardinality=len(all_entities),
            denominator=len(all_entities),
            percentage=100.0,
            verification_status="verified",
            notes="Union of all unique protein_id entities across the three sources",
        )
    )
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="venn_partition",
            source_name="ALL_THREE_SOURCES",
            metric_name="triple_intersection",
            cardinality=len(triple_intersection),
            denominator=len(all_entities),
            percentage=round((len(triple_intersection) / len(all_entities) * 100.0), 2)
            if len(all_entities) > 0
            else None,
            verification_status="verified",
            notes="Proteins shared across all three sources simultaneously",
        )
    )
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="venn_partition",
            source_name="SRC_MOONPROT_x_SRC_MULTITASKPROTDB_II",
            metric_name="pairwise_intersection_inclusive",
            cardinality=len(inter_moon_multi),
            denominator=len(all_entities),
            percentage=round((len(inter_moon_multi) / len(all_entities) * 100.0), 2)
            if len(all_entities) > 0
            else None,
            verification_status="verified",
            notes="Proteins shared between MoonProt and MultitaskProtDB-II (inclusive of triple)",
        )
    )
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="venn_partition",
            source_name="SRC_MOONPROT_x_SRC_PLANTMP",
            metric_name="pairwise_intersection_inclusive",
            cardinality=len(inter_moon_plant),
            denominator=len(all_entities),
            percentage=round((len(inter_moon_plant) / len(all_entities) * 100.0), 2)
            if len(all_entities) > 0
            else None,
            verification_status="verified",
            notes="Proteins shared between MoonProt and PlantMP (inclusive of triple)",
        )
    )
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="venn_partition",
            source_name="SRC_MULTITASKPROTDB_II_x_SRC_PLANTMP",
            metric_name="pairwise_intersection_inclusive",
            cardinality=len(inter_multi_plant),
            denominator=len(all_entities),
            percentage=round((len(inter_multi_plant) / len(all_entities) * 100.0), 2)
            if len(all_entities) > 0
            else None,
            verification_status="verified",
            notes="Proteins shared between MultitaskProtDB-II and PlantMP (inclusive of triple)",
        )
    )


def _audit_scoped_referential_integrity(
    candidate_release_dir: Path,
    in_scope_records: Sequence[ParsedRecord],
    collector: QuarantineIncidentCollector,
    summary_metrics: List[InventorySummaryMetric],
) -> None:
    """Verify scoped foreign key referential integrity across candidate release tables.

    All five tables are mandatory per spec.md §2.1.
    """
    # 1. mfp_proteins.csv
    proteins_path = candidate_release_dir / "mfp_proteins.csv"
    protein_rows, _ = parse_csv_records(proteins_path)
    defined_protein_ids = {r.get("protein_id", "").strip() for r in protein_rows}

    missing_protein_fks = 0
    for r in in_scope_records:
        if r.protein_id and r.protein_id not in defined_protein_ids:
            missing_protein_fks += 1
            collector.add_incident(
                source_record_id=r.source_record_id,
                source_name=r.source_name,
                row_locator=r.row_locator,
                protein_id=r.protein_id,
                uniprot_id=r.uniprot_id,
                quarantine_category="structural_integrity",
                primary_reason_code="missing_foreign_protein_id",
                evidence_detail=f"protein_id '{r.protein_id}' does not exist in mfp_proteins.csv",
                curatorial_action_required="Ensure all referenced protein_ids are declared in mfp_proteins.csv",
            )

    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="referential_integrity",
            source_name="ALL_THREE_SOURCES",
            metric_name="source_records_protein_id_fk_conformance",
            cardinality=len(in_scope_records) - missing_protein_fks,
            denominator=len(in_scope_records),
            percentage=round(((len(in_scope_records) - missing_protein_fks) / len(in_scope_records) * 100.0), 2)
            if len(in_scope_records) > 0
            else None,
            verification_status="integrity_conforming" if missing_protein_fks == 0 else "non_conforming_integrity_violation",
            notes="Verification of foreign key constraint mfp_source_records.protein_id -> mfp_proteins.protein_id",
        )
    )

    # 2. mfp_identifiers.csv (mandatory)
    ident_path = candidate_release_dir / "mfp_identifiers.csv"
    ident_rows, ident_indices = parse_csv_records(ident_path)
    rel_ident = ident_path.name
    orphan_ident_count = 0
    for r_dict, r_idx in zip(ident_rows, ident_indices):
        p_id = r_dict.get("protein_id", "").strip()
        s_name = r_dict.get("source_name", "").strip()
        if s_name in AUTHORIZED_SOURCES and p_id and p_id not in defined_protein_ids:
            orphan_ident_count += 1
            collector.add_incident(
                source_record_id=r_dict.get("source_record_id", r_dict.get("identifier_value", f"ident_row_{r_idx}")),
                source_name=s_name,
                row_locator=f"{rel_ident}#record:{r_idx}",
                protein_id=p_id,
                uniprot_id=None,
                quarantine_category="structural_integrity",
                primary_reason_code="orphan_identifier_record",
                evidence_detail=f"Identifier row references undefined protein_id '{p_id}'",
                curatorial_action_required="Remove or remap orphan identifier record",
            )
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="referential_integrity",
            source_name="ALL_THREE_SOURCES",
            metric_name="identifiers_orphan_conformance",
            cardinality=len(ident_rows) - orphan_ident_count,
            denominator=len(ident_rows),
            percentage=round(((len(ident_rows) - orphan_ident_count) / len(ident_rows) * 100.0), 2)
            if len(ident_rows) > 0
            else None,
            verification_status="integrity_conforming" if orphan_ident_count == 0 else "non_conforming_integrity_violation",
            notes="Verification of orphan-freedom for mfp_identifiers.csv",
        )
    )

    # 3. mfp_assertions.csv (mandatory)
    assertions_path = candidate_release_dir / "mfp_assertions.csv"
    asst_rows, asst_indices = parse_csv_records(assertions_path)
    rel_asst = assertions_path.name
    orphan_asst_count = 0
    valid_source_keys = {(r.source_name, r.source_record_id) for r in in_scope_records}

    for r_dict, r_idx in zip(asst_rows, asst_indices):
        p_id = r_dict.get("protein_id", "").strip()
        s_name = r_dict.get("source_name", "").strip()
        s_rec_id = r_dict.get("source_record_id", "").strip()

        if s_name in AUTHORIZED_SOURCES:
            if p_id and p_id not in defined_protein_ids:
                orphan_asst_count += 1
                collector.add_incident(
                    source_record_id=s_rec_id or f"asst_row_{r_idx}",
                    source_name=s_name,
                    row_locator=f"{rel_asst}#record:{r_idx}",
                    protein_id=p_id,
                    uniprot_id=None,
                    quarantine_category="structural_integrity",
                    primary_reason_code="orphan_assertion_record",
                    evidence_detail=f"Assertion references undefined protein_id '{p_id}'",
                    curatorial_action_required="Remove or remap orphan assertion",
                )
            if (s_name, s_rec_id) not in valid_source_keys:
                collector.add_incident(
                    source_record_id=s_rec_id or f"asst_row_{r_idx}",
                    source_name=s_name,
                    row_locator=f"{rel_asst}#record:{r_idx}",
                    protein_id=p_id or None,
                    uniprot_id=None,
                    quarantine_category="structural_integrity",
                    primary_reason_code="unlinked_assertion_record",
                    evidence_detail=f"Assertion compound key ({s_name}, {s_rec_id}) not found in source records",
                    curatorial_action_required="Link assertion to valid source record",
                )

    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="referential_integrity",
            source_name="ALL_THREE_SOURCES",
            metric_name="assertions_orphan_conformance",
            cardinality=len(asst_rows) - orphan_asst_count,
            denominator=len(asst_rows),
            percentage=round(((len(asst_rows) - orphan_asst_count) / len(asst_rows) * 100.0), 2)
            if len(asst_rows) > 0
            else None,
            verification_status="integrity_conforming" if orphan_asst_count == 0 else "non_conforming_integrity_violation",
            notes="Verification of orphan-freedom for mfp_assertions.csv",
        )
    )

    # 4. mfp_coverage.csv (mandatory)
    cov_path = candidate_release_dir / "mfp_coverage.csv"
    cov_rows, _ = parse_csv_records(cov_path)
    cov_conforming = all(bool(r.get("mpid", "").strip()) for r in cov_rows)
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="referential_integrity",
            source_name="SRC_MOONPROT",
            metric_name="coverage_mpid_conformance",
            cardinality=len(cov_rows),
            denominator=len(cov_rows),
            percentage=100.0 if cov_conforming else 0.0,
            verification_status="integrity_conforming" if cov_conforming else "non_conforming_integrity_violation",
            notes="Verification of coverage rows in mfp_coverage.csv",
        )
    )


def _audit_source_entity_multiplicity(
    records: Sequence[ParsedRecord],
    collector: QuarantineIncidentCollector,
    summary_metrics: List[InventorySummaryMetric],
) -> None:
    """Characterize multiplicity between source records and canonical protein entities.

    Per spec.md §4.9, multiplicity_unclassified is a factual property and NOT an integrity violation.
    """
    for s_name in sorted(AUTHORIZED_SOURCES):
        s_recs = [r for r in records if r.source_name == s_name]
        protein_to_recs: Dict[str, List[ParsedRecord]] = {}
        for r in s_recs:
            if r.protein_id:
                if r.protein_id not in protein_to_recs:
                    protein_to_recs[r.protein_id] = []
                protein_to_recs[r.protein_id].append(r)

        n_to_one_proteins = 0
        for p_id, p_records in protein_to_recs.items():
            if len(p_records) > 1:
                n_to_one_proteins += 1
                for pr in p_records:
                    collector.add_incident(
                        source_record_id=pr.source_record_id,
                        source_name=pr.source_name,
                        row_locator=pr.row_locator,
                        protein_id=pr.protein_id,
                        uniprot_id=pr.uniprot_id,
                        quarantine_category="multiplicity_unclassified",
                        primary_reason_code="multiplicity_unclassified",
                        evidence_detail=f"Multiple source records ({len(p_records)}) map to protein_id '{p_id}' without verified functional role/isoform distinction",
                        curatorial_action_required="Maintain all records; defer biological classification until evidence is available",
                    )

        summary_metrics.append(
            InventorySummaryMetric(
                metric_category="multiplicity",
                source_name=s_name,
                metric_name="entities_with_multiple_source_records",
                cardinality=n_to_one_proteins,
                denominator=len(protein_to_recs),
                percentage=round((n_to_one_proteins / len(protein_to_recs) * 100.0), 2)
                if len(protein_to_recs) > 0
                else None,
                verification_status="verified",
                notes=f"Proteins in {s_name} mapped to by >1 source record (preserved as multiplicity_unclassified)",
            )
        )


def _audit_accession_syntax_and_biological_identity(
    records: Sequence[ParsedRecord],
    collector: QuarantineIncidentCollector,
    summary_metrics: List[InventorySummaryMetric],
) -> None:
    """Audit syntactic validity and biological identity status offline."""
    valid_syntax_count = 0
    total_with_accession = 0

    for r in records:
        acc = r.uniprot_id
        if acc:
            total_with_accession += 1
            if UNIPROT_ACCESSION_REGEX.match(acc):
                valid_syntax_count += 1
            else:
                collector.add_incident(
                    source_record_id=r.source_record_id,
                    source_name=r.source_name,
                    row_locator=r.row_locator,
                    protein_id=r.protein_id,
                    uniprot_id=r.uniprot_id,
                    quarantine_category="accession_syntax",
                    primary_reason_code="invalid_uniprot_accession_syntax",
                    evidence_detail=f"Accession '{acc}' violates standard UniProtKB regex syntax",
                    curatorial_action_required="Review and correct accession syntax or flag as non-canonical",
                )

    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="identity_syntax",
            source_name="ALL_THREE_SOURCES",
            metric_name="uniprot_accession_syntax_validity",
            cardinality=valid_syntax_count,
            denominator=total_with_accession,
            percentage=round((valid_syntax_count / total_with_accession * 100.0), 2)
            if total_with_accession > 0
            else None,
            verification_status="verified",
            notes="Syntactic conformance against canonical UniProtKB accession regular expression",
        )
    )
    # Biological identity offline status: recorded explicitly as unassessed in the absence of an authorized frozen reference
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="biological_identity",
            source_name="ALL_THREE_SOURCES",
            metric_name="biological_identity_active_accession_status",
            cardinality=0,
            denominator=total_with_accession,
            percentage=None,
            verification_status="unassessed",
            notes="Biological identity state (active/secondary/deleted/merged) unassessed due to absence of authorized frozen reference snapshot",
        )
    )


def _audit_attribute_availability_matrix(
    records: Sequence[ParsedRecord],
    summary_metrics: List[InventorySummaryMetric],
) -> None:
    """Audit attribute availability across the sources."""
    core_attributes = ["protein_id", "uniprot_id", "source_record_id", "source_name"]
    for s_name in sorted(AUTHORIZED_SOURCES):
        s_recs = [r for r in records if r.source_name == s_name]
        n_recs = len(s_recs)
        for attr in core_attributes:
            present_count = sum(
                1 for r in s_recs if r.raw_record_data.get(attr) and r.raw_record_data.get(attr, "").strip() != ""
            )
            summary_metrics.append(
                InventorySummaryMetric(
                    metric_category="attribute_availability",
                    source_name=s_name,
                    metric_name=f"attribute_present_{attr}",
                    cardinality=present_count,
                    denominator=n_recs,
                    percentage=round((present_count / n_recs * 100.0), 2) if n_recs > 0 else None,
                    verification_status="verified",
                    notes=f"Completeness of attribute {attr} in {s_name}",
                )
            )


def _audit_ontological_conformance(
    candidate_release_dir: Path,
    records: Sequence[ParsedRecord],
    collector: QuarantineIncidentCollector,
    summary_metrics: List[InventorySummaryMetric],
) -> None:
    """Audit Gene Ontology term format conformance offline in mandatory assertions and source records."""
    assertions_path = candidate_release_dir / "mfp_assertions.csv"
    asst_rows, indices = parse_csv_records(assertions_path)
    rel_path = assertions_path.name
    total_go_terms = 0
    valid_go_terms = 0

    record_map: Dict[str, ParsedRecord] = {r.protein_id: r for r in records if r.protein_id}

    for row_dict, r_idx in zip(asst_rows, indices):
        asst_type = row_dict.get("assertion_type", "").strip()
        asst_val = row_dict.get("assertion_value", "").strip()
        p_id = row_dict.get("protein_id", "").strip()
        s_rec_id = row_dict.get("source_record_id", f"asst_{r_idx}").strip()
        s_name = row_dict.get("source_name", "CANDIDATE_RELEASE").strip()
        row_loc = f"{rel_path}#record:{r_idx}"

        associated_record = record_map.get(p_id)

        # Check any assertion claiming a GO term or value looking like GO CURIE
        if asst_type == "go_term" or asst_val.startswith("GO:"):
            total_go_terms += 1
            if GO_IDENTIFIER_REGEX.match(asst_val):
                valid_go_terms += 1
            else:
                collector.add_incident(
                    source_record_id=s_rec_id,
                    source_name=s_name,
                    row_locator=row_loc,
                    protein_id=p_id or None,
                    uniprot_id=associated_record.uniprot_id if associated_record else None,
                    quarantine_category="ontological_conformance",
                    primary_reason_code="malformed_go_identifier",
                    evidence_detail=f"Term '{asst_val}' does not match standard GO:0000000 format",
                    curatorial_action_required="Re-extract or curate GO identifier format",
                )

    # Also inspect go_raw in source records
    for r in records:
        go_raw = r.raw_record_data.get("go_raw", "").strip()
        if go_raw:
            # Look for explicit CURIEs
            curies = re.findall(r"GO:[0-9]+", go_raw)
            for curie in curies:
                total_go_terms += 1
                if GO_IDENTIFIER_REGEX.match(curie):
                    valid_go_terms += 1
                else:
                    collector.add_incident(
                        source_record_id=r.source_record_id,
                        source_name=r.source_name,
                        row_locator=r.row_locator,
                        protein_id=r.protein_id,
                        uniprot_id=r.uniprot_id,
                        quarantine_category="ontological_conformance",
                        primary_reason_code="malformed_go_identifier",
                        evidence_detail=f"Raw GO entry '{curie}' does not match standard GO:0000000 format",
                        curatorial_action_required="Re-extract or curate GO identifier format",
                    )

    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="ontological_conformance",
            source_name="ALL_THREE_SOURCES",
            metric_name="go_identifier_syntax_conformance",
            cardinality=valid_go_terms,
            denominator=total_go_terms,
            percentage=round((valid_go_terms / total_go_terms * 100.0), 2) if total_go_terms > 0 else None,
            verification_status="verified",
            notes="Syntactic validation of GO terms in candidate release",
        )
    )


def _audit_missingness_typology(
    records: Sequence[ParsedRecord],
    collector: QuarantineIncidentCollector,
    summary_metrics: List[InventorySummaryMetric],
) -> None:
    """Classify missing attributes according to the authorized missingness typology."""
    for r in records:
        if not r.uniprot_id:
            collector.add_incident(
                source_record_id=r.source_record_id,
                source_name=r.source_name,
                row_locator=r.row_locator,
                protein_id=r.protein_id,
                uniprot_id=None,
                quarantine_category="missingness_typology",
                primary_reason_code="missingness_empty_field",
                evidence_detail="uniprot_id field is completely empty in source record",
                curatorial_action_required="Resolve or annotate missing accession identifier",
            )

    unassigned_count = sum(1 for r in records if not r.uniprot_id)
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="missingness_typology",
            source_name="ALL_THREE_SOURCES",
            metric_name="empty_uniprot_accession_fields",
            cardinality=unassigned_count,
            denominator=len(records),
            percentage=round((unassigned_count / len(records) * 100.0), 2) if len(records) > 0 else None,
            verification_status="verified",
            notes="Records with empty accession strings (classified as empty_field)",
        )
    )


def _audit_quickgo_snapshot_coverage(
    records: Sequence[ParsedRecord],
    quickgo_file: Optional[Path],
    summary_metrics: List[InventorySummaryMetric],
) -> None:
    """Assess pilot coverage against QuickGO offline snapshot if provided.

    Per spec.md §2.4 & §4.8:
    - If no snapshot is supplied (quickgo_file is None or does not exist), emit status
      'quickgo_coverage_unassessed_in_inventory' with percentage None and note explaining
      that external GO enrichment is descoped from the catalog baseline per ADR-007.
    - If a local QuickGO snapshot file is provided, evaluate the 4 spec categories:
      * linked_in_quickgo: Protein entity exists in capture and has linked annotations.
      * unlinked_in_quickgo: Accession exists but protein_id is NULL/unlinked in capture slice.
      * zero_annotations: Accession captured but contains 0 annotations.
      * outside_capture_slice: Accession omitted from the declared QuickGO capture slice.
    """
    unique_proteins = {r.protein_id for r in records if r.protein_id}
    uniprot_to_protein = {r.uniprot_id: r.protein_id for r in records if r.protein_id and r.uniprot_id}

    if not quickgo_file or not quickgo_file.exists():
        summary_metrics.append(
            InventorySummaryMetric(
                metric_category="quickgo_coverage",
                source_name="ALL_THREE_SOURCES",
                metric_name="quickgo_pilot_coverage",
                cardinality=0,
                denominator=len(unique_proteins),
                percentage=None,
                verification_status="quickgo_coverage_unassessed_in_inventory",
                notes="QuickGO pilot coverage check unassessed in inventory audit; no snapshot file supplied (external GO enrichment descoped per ADR-007)",
            )
        )
        return

    # Parse provided QuickGO snapshot file (CSV or TSV)
    linked_proteins: Set[str] = set()
    unlinked_proteins: Set[str] = set()
    zero_annot_proteins: Set[str] = set()

    with quickgo_file.open("r", encoding="utf-8", newline="") as f:
        first_line = f.readline()
        f.seek(0)
        if quickgo_file.suffix.lower() in (".tsv", ".tab"):
            delimiter = "\t"
        elif "\t" in first_line and ("," not in first_line or first_line.count("\t") >= first_line.count(",")):
            delimiter = "\t"
        else:
            delimiter = ","
        reader = csv.DictReader(f, delimiter=delimiter)
        for row in reader:
            raw_acc = (row.get("accession") or row.get("uniprot_accession") or "").strip()
            raw_prot = (row.get("protein_id") or row.get("database_protein_id") or "").strip()
            status = (row.get("quickgo_coverage_status") or "").strip().lower()

            matched_pid = None
            if raw_prot in unique_proteins:
                matched_pid = raw_prot
            elif raw_acc in uniprot_to_protein:
                matched_pid = uniprot_to_protein[raw_acc]

            if matched_pid:
                # Explicit status takes absolute precedence over empty link identifiers
                if status in ("zero_annotations_found", "zero_annotations"):
                    zero_annot_proteins.add(matched_pid)
                elif status in ("annotations_available", "linked_in_quickgo"):
                    linked_proteins.add(matched_pid)
                elif status in ("unlinked_in_database", "unlinked_in_quickgo"):
                    unlinked_proteins.add(matched_pid)
                elif not raw_prot:
                    unlinked_proteins.add(matched_pid)
                else:
                    # In an annotations table without status column, row presence indicates linked annotations
                    linked_proteins.add(matched_pid)

    total_p = len(unique_proteins)
    cat_linked: Set[str] = set()
    cat_unlinked: Set[str] = set()
    cat_zero: Set[str] = set()
    cat_outside: Set[str] = set()

    for p in unique_proteins:
        if p in linked_proteins:
            cat_linked.add(p)
        elif p in zero_annot_proteins:
            cat_zero.add(p)
        elif p in unlinked_proteins:
            cat_unlinked.add(p)
        else:
            cat_outside.add(p)

    distribution = [
        ("linked_in_quickgo", len(cat_linked), "Protein entity exists in QuickGO capture and has linked annotations"),
        ("unlinked_in_quickgo", len(cat_unlinked), "Accession exists in QuickGO capture but protein_id is unlinked/null"),
        ("zero_annotations", len(cat_zero), "Accession captured in QuickGO capture but has 0 associated annotations"),
        ("outside_capture_slice", len(cat_outside), "Catalog protein omitted from declared QuickGO capture slice"),
    ]

    for metric_name, count, desc in distribution:
        summary_metrics.append(
            InventorySummaryMetric(
                metric_category="quickgo_coverage",
                source_name="ALL_THREE_SOURCES",
                metric_name=metric_name,
                cardinality=count,
                denominator=total_p,
                percentage=round((count / total_p * 100.0), 2) if total_p > 0 else None,
                verification_status="verified",
                notes=f"{desc} (reconciled against local snapshot: {quickgo_file.name})",
            )
        )


def _cross_check_raw_source_artifacts(
    raw_data_dir: Optional[Path],
    allow_missing_raw: bool,
    summary_metrics: List[InventorySummaryMetric],
) -> Tuple[bool, Dict[str, str]]:
    """Cross-check availability and integrity of raw source files under data/raw/.

    Per spec.md §2.2:
    - MultitaskProtDB-II (data/raw/multitaskprotdb-ii/proteins.csv) is mandatory tracked in Git.
      Absence raises AuditOperationalError unconditionally (with or without allow_missing_raw).
    - PlantMP (data/raw/plantmp/PlantMP_all.csv) is mandatory tracked in Git.
      Absence raises AuditOperationalError unconditionally (with or without allow_missing_raw).
    - MoonProt (data/raw/moonprot/artifact_index.csv) is conditional / local-only.
      Absence raises AuditOperationalError if allow_missing_raw is False;
      if allow_missing_raw is True, sets MoonProt verification status to partial_verification_raw_missing
      and allows audit execution to continue.

    Returns:
      (all_complete, digests_dict)
    """
    raw_digests: Dict[str, str] = {}
    if raw_data_dir is None:
        raise AuditOperationalError("Raw data directory path is None")

    # Required files per spec.md §2.2
    multitask_file = raw_data_dir / "multitaskprotdb-ii" / "proteins.csv"
    plantmp_file = raw_data_dir / "plantmp" / "PlantMP_all.csv"
    moonprot_index = raw_data_dir / "moonprot" / "artifact_index.csv"

    # 1. MultitaskProtDB-II (mandatory tracked - raises AuditOperationalError with or without flag)
    if not (multitask_file.is_file() and multitask_file.stat().st_size > 0):
        raise AuditOperationalError(f"Missing mandatory tracked raw file: {multitask_file}")
    raw_digests["raw:multitaskprotdb-ii/proteins.csv"] = compute_file_sha256(multitask_file)
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="raw_artifact_crosscheck",
            source_name="SRC_MULTITASKPROTDB_II",
            metric_name="raw_source_artifact_availability",
            cardinality=1,
            denominator=1,
            percentage=100.0,
            verification_status="verified",
            notes=f"Raw artifact present with non-zero size and SHA-256 recorded: {multitask_file.name}",
        )
    )

    # 2. PlantMP (mandatory tracked - raises AuditOperationalError with or without flag)
    if not (plantmp_file.is_file() and plantmp_file.stat().st_size > 0):
        raise AuditOperationalError(f"Missing mandatory tracked raw file: {plantmp_file}")
    raw_digests["raw:plantmp/PlantMP_all.csv"] = compute_file_sha256(plantmp_file)
    summary_metrics.append(
        InventorySummaryMetric(
            metric_category="raw_artifact_crosscheck",
            source_name="SRC_PLANTMP",
            metric_name="raw_source_artifact_availability",
            cardinality=1,
            denominator=1,
            percentage=100.0,
            verification_status="verified",
            notes=f"Raw artifact present with non-zero size and SHA-256 recorded: {plantmp_file.name}",
        )
    )

    # 3. MoonProt (conditional / local-only per spec.md §1.2 & §2.2)
    moonprot_present = moonprot_index.is_file() and moonprot_index.stat().st_size > 0
    if moonprot_present:
        raw_digests["raw:moonprot/artifact_index.csv"] = compute_file_sha256(moonprot_index)
        summary_metrics.append(
            InventorySummaryMetric(
                metric_category="raw_artifact_crosscheck",
                source_name="SRC_MOONPROT",
                metric_name="raw_source_artifact_availability",
                cardinality=1,
                denominator=1,
                percentage=100.0,
                verification_status="verified",
                notes="Raw artifact index present with non-zero size and SHA-256 recorded: artifact_index.csv",
            )
        )
    else:
        if not allow_missing_raw:
            raise AuditOperationalError(
                f"MoonProt raw artifacts missing in {raw_data_dir / 'moonprot'}. "
                "Pass --allow-missing-raw to permit partial verification on a clean clone."
            )
        summary_metrics.append(
            InventorySummaryMetric(
                metric_category="raw_artifact_crosscheck",
                source_name="SRC_MOONPROT",
                metric_name="raw_source_artifact_availability",
                cardinality=0,
                denominator=1,
                percentage=0.0,
                verification_status="partial_verification_raw_missing",
                notes="raw_dependency_absent_on_clone: skipped MoonProt raw HTML cross-check",
            )
        )

    all_complete = moonprot_present
    return all_complete, raw_digests


def write_csv_table(output_path: Path, rows: Sequence[Mapping[str, Any]], fieldnames: Sequence[str]) -> None:
    """Write a list of row dictionaries deterministically to a CSV file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            formatted_row: Dict[str, Any] = {}
            for k in fieldnames:
                v = row.get(k)
                if v is None:
                    formatted_row[k] = ""
                elif isinstance(v, float):
                    formatted_row[k] = f"{v:.2f}"
                else:
                    formatted_row[k] = str(v)
            writer.writerow(formatted_row)


def write_json_table(output_path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    """Write rows deterministically to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2, ensure_ascii=False)
        f.write("\n")


def validate_audit_tables_against_schemas(
    summary_rows: Sequence[Mapping[str, Any]],
    quarantine_rows: Sequence[Mapping[str, Any]],
    schemas_dir: Path,
) -> None:
    """Validate summary and quarantine in-memory rows against formal JSON Schemas before publishing."""
    summary_schema_path = schemas_dir / "three_source_inventory_summary.schema.json"
    quarantine_schema_path = schemas_dir / "three_source_quarantine_register.schema.json"

    if not summary_schema_path.exists():
        raise AuditOperationalError(f"Missing summary schema: {summary_schema_path}")
    if not quarantine_schema_path.exists():
        raise AuditOperationalError(f"Missing quarantine schema: {quarantine_schema_path}")

    with summary_schema_path.open("r", encoding="utf-8") as f:
        summary_schema = json.load(f)
    with quarantine_schema_path.open("r", encoding="utf-8") as f:
        quarantine_schema = json.load(f)

    summary_validator = jsonschema.Draft202012Validator(summary_schema)
    for idx, row in enumerate(summary_rows):
        errors = list(summary_validator.iter_errors(dict(row)))
        if errors:
            raise jsonschema.ValidationError(
                f"Summary row {idx} violates schema: {errors[0].message} (row: {row})"
            )

    quarantine_validator = jsonschema.Draft202012Validator(quarantine_schema)
    for idx, row in enumerate(quarantine_rows):
        errors = list(quarantine_validator.iter_errors(dict(row)))
        if errors:
            raise jsonschema.ValidationError(
                f"Quarantine row {idx} violates schema: {errors[0].message} (row: {row})"
            )


def publish_audit_tables(
    report: AuditReport,
    output_dir: Path,
    schemas_dir: Path,
    formats: Sequence[str] = ("csv", "json"),
    manifest_metadata: Optional[Dict[str, Any]] = None,
) -> Path:
    """Validate schemas, generate Gate 3 manifest, and atomically promote tables to output_dir per spec.md §5.5.

    Guarantees:
      1. Target Directory Non-Existence Check: aborts immediately if output_dir already exists.
      2. Atomic Staging Directory: outputs are generated in temporary staging on same filesystem.
      3. Pre-Publication Schema Validation: if validation fails, staging is deleted and workspace untouched.
      4. Atomic Promotion: staging is renamed atomically to output_dir.
      5. Gate 3 Manifest: manifest.json is generated containing input and output digests.
    """
    # 1. Target Directory Non-Existence Check
    if output_dir.exists():
        raise AuditOperationalError(
            f"Publishing rejected: Destination path specified in --output-dir already exists: {output_dir}. "
            "Overwriting existing directories is prohibited; execution requires a new destination."
        )

    # 2. Atomic Staging Directory on same filesystem
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    staging_dir = Path(tempfile.mkdtemp(prefix=".tmp_audit_staging_", dir=output_dir.parent))

    try:
        # Pre-publication schema validation before writing
        validate_audit_tables_against_schemas(
            summary_rows=report.summary_rows,
            quarantine_rows=report.quarantine_rows,
            schemas_dir=schemas_dir,
        )

        # Write tabular deliverables to staging
        if "csv" in formats or "both" in formats:
            write_csv_table(
                output_path=staging_dir / "three_source_inventory_summary.csv",
                rows=report.summary_rows,
                fieldnames=SUMMARY_FIELDNAMES,
            )
            write_csv_table(
                output_path=staging_dir / "three_source_quarantine_register.csv",
                rows=report.quarantine_rows,
                fieldnames=QUARANTINE_FIELDNAMES,
            )

        if "json" in formats or "both" in formats:
            write_json_table(
                output_path=staging_dir / "three_source_inventory_summary.json",
                rows=report.summary_rows,
            )
            write_json_table(
                output_path=staging_dir / "three_source_quarantine_register.json",
                rows=report.quarantine_rows,
            )

        # Compute output dataset digests for manifest
        output_digests: Dict[str, str] = {}
        for child in staging_dir.iterdir():
            if child.is_file() and child.name != "manifest.json":
                output_digests[child.name] = compute_file_sha256(child)

        # Generate Gate 3 manifest.json
        manifest_payload = {
            "manifest_version": "1.0.0",
            "target_scope": "three_source_inventory_audit",
            "gate": "Gate 3",
            "execution_metadata": {
                "execution_status": report.execution_status,
                "verification_coverage": report.verification_coverage,
                "integrity_conformance": report.integrity_conformance,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                **(manifest_metadata or {}),
            },
            "input_dataset_digests": report.input_digests,
            "output_dataset_digests": output_digests,
        }
        manifest_path = staging_dir / "manifest.json"
        with manifest_path.open("w", encoding="utf-8") as f:
            json.dump(manifest_payload, f, indent=2, ensure_ascii=False)
            f.write("\n")

        # 4. Atomic Promotion to destination
        staging_dir.rename(output_dir)
        return output_dir

    except Exception:
        # If any validation or generation error occurs, discard staging leaving workspace untouched
        shutil.rmtree(staging_dir, ignore_errors=True)
        raise
