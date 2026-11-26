"""Unit and small-sample integration tests for MFP_ThreeSourceNormalized."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError
import pytest

from mfp_bibliography.functional_claims_moonprot import (
    SOURCE_ID as MOONPROT_SOURCE_ID,
    extract_claims_from_moonprot_record,
)
from mfp_bibliography.functional_claims_multitask import (
    SOURCE_ID as MULTITASK_SOURCE_ID,
    extract_claims_from_multitask_row,
)
from mfp_bibliography.functional_claims_plantmp import (
    SOURCE_ID as PLANTMP_SOURCE_ID,
    extract_claims_from_plantmp_row,
)
from mfp_bibliography.moonprot_parser import MoonProtFunctionDetail, MoonProtRecord
from mfp_bibliography.three_source_normalized_catalog import (
    QUARANTINE_STATUS_PENDING,
    ROLE_SEMANTICS_BY_SOURCE,
    build_f1_f2_view_row,
    build_three_source_normalized_catalog,
    process_moonprot_records,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
F1_F2_SCHEMA_PATH = REPO_ROOT / "data" / "curated" / "three_source_f1_f2_view.schema.json"


def _load_f1_f2_validator() -> Draft202012Validator:
    schema = json.loads(F1_F2_SCHEMA_PATH.read_text(encoding="utf-8"))
    return Draft202012Validator(schema)


def test_f1_f2_schema_requires_mandatory_role_semantics() -> None:
    validator = _load_f1_f2_validator()
    valid_row = build_f1_f2_view_row(
        source_id=MOONPROT_SOURCE_ID,
        source_record_id="moonprot_1",
        protein_id="MFP:U:44b217c1cc5847ae",
        claims=[
            {"raw_claim_value": "Func 1", "linked_reference_ids": "PMID:123"},
            {"raw_claim_value": "Func 2", "linked_reference_ids": None},
        ],
        quarantine_status=None,
        raw_file_path="data/raw/moonprot/mpid_1.html",
        raw_row_or_url="http://www.moonlightingproteins.org/protein_detail/?mpid=1",
    )
    validator.validate(valid_row)

    invalid_row = dict(valid_row)
    invalid_row["role_semantics"] = None
    with pytest.raises(ValidationError):
        validator.validate(invalid_row)


@pytest.mark.parametrize(
    ("num_functions", "expected_has_additional", "expected_extra"),
    [
        (0, False, 0),
        (1, False, 0),
        (2, False, 0),
        (3, True, 1),
        (4, True, 2),
    ],
)
def test_moonprot_f1_f2_view_additional_functions_flag(
    num_functions: int,
    expected_has_additional: bool,
    expected_extra: int,
) -> None:
    claims = [
        {"raw_claim_value": f"Function {i + 1} text", "linked_reference_ids": f"PMID:{1000 + i}"}
        for i in range(num_functions)
    ]
    row = build_f1_f2_view_row(
        source_id=MOONPROT_SOURCE_ID,
        source_record_id="moonprot_999",
        protein_id="MFP:U:0123456789abcdef",
        claims=claims,
        quarantine_status=None,
        raw_file_path="data/raw/moonprot/mpid_999.html",
        raw_row_or_url="http://www.moonlightingproteins.org/protein_detail/?mpid=999",
    )
    assert row["role_semantics"] == ROLE_SEMANTICS_BY_SOURCE[MOONPROT_SOURCE_ID]
    assert row["has_additional_functions"] is expected_has_additional
    assert row["extra_functions_count"] == expected_extra
    assert row["total_claims_count"] == num_functions


def test_multitask_f1_f2_view_semantics_and_reference_preservation() -> None:
    claims, _, cov = extract_claims_from_multitask_row(
        row={
            "UniProt": "P04406",
            "Canonical_Function": "Glyceraldehyde-3-phosphate dehydrogenase",
            "Moonlighting_function": "Transcriptional coactivator",
            "GO": "",
            "GO_Moon": "",
            "Reference": "12345678",
        },
        row_index=1,
        protein_id="MFP:U:87b422d735269d8c",
        return_annotations=True,
    )
    view = build_f1_f2_view_row(
        source_id=MULTITASK_SOURCE_ID,
        source_record_id=cov["source_record_id"],
        protein_id=cov["protein_id"],
        claims=claims,
        quarantine_status=None,
        raw_file_path="data/raw/multitaskprotdb-ii/proteins.csv",
        raw_row_or_url="row:2",
    )
    assert view["f1_text"] == "Glyceraldehyde-3-phosphate dehydrogenase"
    assert view["f2_text"] == "Transcriptional coactivator"
    assert view["has_additional_functions"] is False
    assert view["role_semantics"] == "source_declared_canonical_and_moonlighting"
    assert view["linked_reference_ids"] is None
    assert view["record_reference_ids"] == "12345678"


@pytest.mark.parametrize("certainty", ["confirmed", "likely", "predicted"])
def test_plantmp_preserves_certainty_tiers_and_groups_bp_mf(certainty: str) -> None:
    claims, _, cov = extract_claims_from_plantmp_row(
        row={
            "order": "10",
            "uniport_id": "P34788",
            "type": certainty,
            "pubmed_id": "23456789",
            "canonical_function_bp": "BP canonical",
            "canonical_function_mf": "MF canonical",
            "moonlighting_function_bp": "BP moon",
            "moonlighting_function_mf": "",
            "go_canonical_bp": "",
            "go_canonical_mf": "",
            "go_moonlighting_bp": "",
            "go_moonlighting_mf": "",
        },
        row_index=10,
        protein_id="MFP:U:d0cd1a882c7acdf3",
        return_annotations=True,
    )
    view = build_f1_f2_view_row(
        source_id=PLANTMP_SOURCE_ID,
        source_record_id=cov["source_record_id"],
        protein_id=cov["protein_id"],
        claims=claims,
        quarantine_status=None,
        raw_file_path="data/raw/plantmp/PlantMP_all.csv",
        raw_row_or_url="order:10",
        source_certainty_raw=certainty,
    )
    assert len(claims) == 3
    assert view["f1_text"] == "BP canonical | MF canonical"
    assert view["f2_text"] == "BP moon"
    assert view["source_certainty_raw"] == certainty
    assert view["role_semantics"] == "source_declared_canonical_and_moonlighting_bp_mf_grouped"
    assert view["has_additional_functions"] is False


def test_quarantine_extraction_preserves_claims_with_null_protein_id() -> None:
    record = MoonProtRecord(
        moonprot_id="8",
        protein_name="Example",
        uniprot_id="A0A0H2UNG6_STRPN",
        raw_go_terms="GO:0003824 catalytic activity",
        functions=(
            MoonProtFunctionDetail(
                function_index=1,
                description="Primary enzyme function",
                ec_number="1.1.1.1",
                cellular_location="cytoplasm",
                pmids=("11111111",),
                references_raw="PMID: 11111111",
            ),
        ),
    )
    claims, annotations, cov = extract_claims_from_moonprot_record(
        record=record,
        source_record_id="moonprot_8",
        protein_id=None,
        catalog_lookup=None,
        allow_unanchored=False,
        return_annotations=True,
        allow_quarantine_extraction=True,
    )
    assert len(claims) == 1
    assert claims[0]["protein_id"] is None
    assert claims[0]["source_record_id"] == "moonprot_8"
    assert len(annotations) == 1
    assert annotations[0]["protein_id"] is None
    assert cov["protein_id"] is None
    assert cov["coverage_status"] == "unresolved_identity"
    assert cov["claims_extracted_count"] == 1

    p_claims, _, p_cov = extract_claims_from_plantmp_row(
        row={
            "order": "30",
            "uniport_id": "Q10712/Q42876",
            "type": "confirmed",
            "pubmed_id": "99999999",
            "canonical_function_bp": "Dual subunit canonical",
            "canonical_function_mf": "",
            "moonlighting_function_bp": "",
            "moonlighting_function_mf": "Dual subunit moonlighting",
            "go_canonical_bp": "",
            "go_canonical_mf": "",
            "go_moonlighting_bp": "",
            "go_moonlighting_mf": "",
        },
        row_index=30,
        protein_id=None,
        catalog_lookup=None,
        allow_unanchored=False,
        return_annotations=True,
        allow_quarantine_extraction=True,
    )
    assert len(p_claims) == 2
    assert all(c["protein_id"] is None for c in p_claims)
    assert p_cov["protein_id"] is None
    assert p_cov["coverage_status"] == "unresolved_identity"
    assert p_cov["claims_extracted_count"] == 2


def test_typed_error_handling_records_parse_failure_without_halting(tmp_path: Path) -> None:
    moon_dir = tmp_path / "moonprot"
    moon_dir.mkdir()
    with (moon_dir / "artifact_index.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["mpid", "url", "raw_file_path"])
        writer.writeheader()
        writer.writerow({"mpid": "9999", "url": "http://example.org/9999", "raw_file_path": "data/raw/moonprot/mpid_9999.html"})
    # Deliberately omit mpid_9999.html to trigger FileNotFoundError (OSError)

    claims, annotations, coverage, view, errors = process_moonprot_records(
        moonprot_dir=moon_dir,
        catalog_lookup={"moonprot_9999": "MFP:U:0123456789abcdef"},
        quarantined_ids=set(),
    )
    assert claims == []
    assert annotations == []
    assert len(errors) == 1
    assert "FileNotFoundError" in errors[0]["error"]
    assert len(coverage) == 1
    assert coverage[0]["coverage_status"] == "parse_failure"
    assert coverage[0]["claims_extracted_count"] == 0
    assert "extraction_error: FileNotFoundError:" in coverage[0]["notes"]
    assert len(view) == 1
    assert view[0]["role_semantics"] == ROLE_SEMANTICS_BY_SOURCE[MOONPROT_SOURCE_ID]


def test_small_sample_integration_build_offline(tmp_path: Path) -> None:
    out_dir = tmp_path / "three_source_normalized_sample"
    manifest = build_three_source_normalized_catalog(
        repo_root=REPO_ROOT,
        output_dir=out_dir,
        moonprot_limit=3,
        multitask_limit=3,
        plantmp_limit=3,
    )
    assert manifest["dataset_name"] == "MFP_ThreeSourceNormalized"
    assert manifest["counts"]["total_coverage_rows"] == 9
    assert manifest["counts"]["by_source"] == {
        MOONPROT_SOURCE_ID: 3,
        MULTITASK_SOURCE_ID: 3,
        PLANTMP_SOURCE_ID: 3,
    }
    assert manifest["counts"]["extraction_errors"] == 0
    for fname in (
        "three_source_claims.csv",
        "three_source_go_annotations.csv",
        "three_source_coverage.csv",
        "three_source_f1_f2_view.csv",
        "manifest.json",
        "checksums.sha256",
    ):
        assert (out_dir / fname).exists()
