"""Tier A Synthetic Unit Tests for Three-Source Inventory & Biological Identity Auditor.

SPEC: SPEC-THREE-SOURCE-INVENTORY-AUDIT-001
All tests run strictly offline with synthetic isolated fixtures.
Never loads production data/raw/ or releases/.
"""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import jsonschema
import pytest

from mfp_bibliography.three_source_auditor import (
    AuditOperationalError,
    AuditReport,
    MANDATORY_RELEASE_FILES,
    QuarantineIncidentCollector,
    audit_three_source_inventory,
    compute_file_sha256,
    parse_csv_records,
    publish_audit_tables,
)


def sync_synthetic_manifest(cat_dir: Path) -> None:
    """Synchronize MANIFEST.json packaged_outputs digests with actual files on disk."""
    packaged_outputs = {}
    for table_name in [
        "mfp_source_records.csv",
        "mfp_proteins.csv",
        "mfp_identifiers.csv",
        "mfp_assertions.csv",
        "mfp_coverage.csv",
    ]:
        table_path = cat_dir / table_name
        if table_path.is_file():
            packaged_outputs[table_name] = {"sha256": compute_file_sha256(table_path)}

    manifest_data = {
        "candidate_id": "mfp-catalog-candidate-v0.3.0",
        "status": "CANDIDATE",
        "packaged_outputs": packaged_outputs,
    }
    with (cat_dir / "MANIFEST.json").open("w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)


@pytest.fixture
def schemas_dir() -> Path:
    """Return path to schemas directory in repository."""
    repo_root = Path(__file__).resolve().parents[1]
    schemas_path = repo_root / "data" / "curated" / "schemas"
    assert schemas_path.exists(), f"Schemas directory not found at {schemas_path}"
    return schemas_path


@pytest.fixture
def synthetic_catalog(tmp_path: Path) -> Path:
    """Create a minimal synthetic candidate catalog directory matching all 6 mandatory artifacts."""
    cat_dir = tmp_path / "candidate_v0.3.0"
    cat_dir.mkdir(parents=True, exist_ok=True)

    # 1. mfp_proteins.csv
    proteins = [
        {
            "protein_id": "MFP:U:0123456789abcdef",
            "canonical_uniprot_accession": "P12345",
            "canonical_name": "Prot A",
            "canonical_gene": "GENEA",
            "canonical_organism": "Homo sapiens",
            "taxonomy_id": "9606",
            "entity_status": "resolved",
        },
        {
            "protein_id": "MFP:U:abcdef0123456789",
            "canonical_uniprot_accession": "Q54321",
            "canonical_name": "Prot B",
            "canonical_gene": "GENEB",
            "canonical_organism": "Homo sapiens",
            "taxonomy_id": "9606",
            "entity_status": "resolved",
        },
        {
            "protein_id": "MFP:U:deadbeefcafe0001",
            "canonical_uniprot_accession": "O00001",
            "canonical_name": "Prot C",
            "canonical_gene": "GENEC",
            "canonical_organism": "Arabidopsis thaliana",
            "taxonomy_id": "3702",
            "entity_status": "resolved",
        },
    ]
    with (cat_dir / "mfp_proteins.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "protein_id",
                "canonical_uniprot_accession",
                "canonical_name",
                "canonical_gene",
                "canonical_organism",
                "taxonomy_id",
                "entity_status",
            ],
        )
        writer.writeheader()
        writer.writerows(proteins)

    # 2. mfp_source_records.csv
    source_records = [
        {
            "source_record_id": "rec_001",
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:0123456789abcdef",
            "uniprot_id": "P12345",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        },
        {
            "source_record_id": "rec_002",
            "source_name": "SRC_MULTITASKPROTDB_II",
            "protein_id": "MFP:U:0123456789abcdef",
            "uniprot_id": "P12345",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        },
        {
            "source_record_id": "rec_003",
            "source_name": "SRC_PLANTMP",
            "protein_id": "MFP:U:deadbeefcafe0001",
            "uniprot_id": "O00001",
            "organism": "Arabidopsis thaliana",
            "go_raw": "GO:0009507",
        },
    ]
    with (cat_dir / "mfp_source_records.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["source_record_id", "source_name", "protein_id", "uniprot_id", "organism", "go_raw"]
        )
        writer.writeheader()
        writer.writerows(source_records)

    # 3. mfp_identifiers.csv
    identifiers = [
        {
            "protein_id": "MFP:U:0123456789abcdef",
            "identifier_namespace": "UniProtKB_Accession",
            "identifier_value": "P12345",
            "source_name": "SRC_MOONPROT",
            "source_record_id": "rec_001",
            "is_primary": "True",
            "resolution_method": "direct",
            "original_value": "P12345",
        },
        {
            "protein_id": "MFP:U:deadbeefcafe0001",
            "identifier_namespace": "UniProtKB_Accession",
            "identifier_value": "O00001",
            "source_name": "SRC_PLANTMP",
            "source_record_id": "rec_003",
            "is_primary": "True",
            "resolution_method": "direct",
            "original_value": "O00001",
        },
    ]
    with (cat_dir / "mfp_identifiers.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "protein_id",
                "identifier_namespace",
                "identifier_value",
                "source_name",
                "source_record_id",
                "is_primary",
                "resolution_method",
                "original_value",
            ],
        )
        writer.writeheader()
        writer.writerows(identifiers)

    # 4. mfp_assertions.csv
    assertions = [
        {
            "protein_id": "MFP:U:0123456789abcdef",
            "source_name": "SRC_MOONPROT",
            "source_record_id": "rec_001",
            "assertion_type": "go_term",
            "assertion_value": "GO:0005634",
            "evidence_tier": "tier_1",
            "source_status": "valid",
            "original_value": "GO:0005634",
        },
        {
            "protein_id": "MFP:U:deadbeefcafe0001",
            "source_name": "SRC_PLANTMP",
            "source_record_id": "rec_003",
            "assertion_type": "go_term",
            "assertion_value": "GO:0009507",
            "evidence_tier": "tier_1",
            "source_status": "valid",
            "original_value": "GO:0009507",
        },
    ]
    with (cat_dir / "mfp_assertions.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "protein_id",
                "source_name",
                "source_record_id",
                "assertion_type",
                "assertion_value",
                "evidence_tier",
                "source_status",
                "original_value",
            ],
        )
        writer.writeheader()
        writer.writerows(assertions)

    # 5. mfp_coverage.csv
    coverage = [
        {
            "mpid": "1",
            "status": "acquired",
            "raw_path": "data/raw/moonprot/mpid_1.html",
            "source_url": "http://moonlightingproteins.org",
            "http_status": "200",
            "reason": "",
            "raw_sha256": "abcdef1234567890",
        },
        {
            "mpid": "2",
            "status": "acquired",
            "raw_path": "data/raw/moonprot/mpid_2.html",
            "source_url": "http://moonlightingproteins.org",
            "http_status": "200",
            "reason": "",
            "raw_sha256": "abcdef1234567891",
        },
    ]
    with (cat_dir / "mfp_coverage.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["mpid", "status", "raw_path", "source_url", "http_status", "reason", "raw_sha256"],
        )
        writer.writeheader()
        writer.writerows(coverage)

    # 6. MANIFEST.json with exact sha256 digests matching synthetic files
    sync_synthetic_manifest(cat_dir)

    return cat_dir


@pytest.fixture
def synthetic_mandatory_raw(tmp_path: Path) -> Path:
    """Create synthetic raw directory with mandatory tracked raw files (Multitask and PlantMP).

    MoonProt artifact_index.csv is omitted, simulating a clean clone where MoonProt raw is absent.
    """
    raw_dir = tmp_path / "synthetic_raw_mandatory"
    multitask_dir = raw_dir / "multitaskprotdb-ii"
    plantmp_dir = raw_dir / "plantmp"
    multitask_dir.mkdir(parents=True, exist_ok=True)
    plantmp_dir.mkdir(parents=True, exist_ok=True)

    with (multitask_dir / "proteins.csv").open("w", encoding="utf-8") as f:
        f.write("source_row_id,uniprot_acc,function_type,notes\n1,P12345,canonical,synth\n")
    with (plantmp_dir / "PlantMP_all.csv").open("w", encoding="utf-8") as f:
        f.write("Order,PlantMP_ID,UniProtKB_ID,Primary_Function\n1,PL001,O00001,synth\n")
    return raw_dir


@pytest.fixture
def synthetic_complete_raw(tmp_path: Path) -> Path:
    """Create synthetic raw directory with all three raw files (Multitask, PlantMP, and MoonProt)."""
    raw_dir = tmp_path / "synthetic_raw_complete"
    multitask_dir = raw_dir / "multitaskprotdb-ii"
    plantmp_dir = raw_dir / "plantmp"
    moonprot_dir = raw_dir / "moonprot"
    multitask_dir.mkdir(parents=True, exist_ok=True)
    plantmp_dir.mkdir(parents=True, exist_ok=True)
    moonprot_dir.mkdir(parents=True, exist_ok=True)

    with (multitask_dir / "proteins.csv").open("w", encoding="utf-8") as f:
        f.write("source_row_id,uniprot_acc,function_type,notes\n1,P12345,canonical,synth\n")
    with (plantmp_dir / "PlantMP_all.csv").open("w", encoding="utf-8") as f:
        f.write("Order,PlantMP_ID,UniProtKB_ID,Primary_Function\n1,PL001,O00001,synth\n")
    with (moonprot_dir / "artifact_index.csv").open("w", encoding="utf-8") as f:
        f.write("mpid,status,raw_path,source_url,http_status,reason,raw_sha256\n1,valid,data/raw/moonprot/mpid_1.html,http://example.com,200,,synth\n")
    return raw_dir


def test_row_conservation_and_key_collision(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test Check 1 & Check 2: Row conservation N_loaded = N_accounted and collision tracking."""
    # Modify mfp_source_records.csv to introduce a duplicate key (SRC_MOONPROT, duplicate_rec)
    rows = [
        {
            "source_record_id": "duplicate_rec",
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:0123456789abcdef",
            "uniprot_id": "P12345",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        },
        {
            "source_record_id": "duplicate_rec",  # Key collision!
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:0123456789abcdef",
            "uniprot_id": "P12345",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        },
        {
            "source_record_id": "unique_rec",
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:0123456789abcdef",
            "uniprot_id": "P12345",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        },
    ]
    with (synthetic_catalog / "mfp_source_records.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["source_record_id", "source_name", "protein_id", "uniprot_id", "organism", "go_raw"]
        )
        writer.writeheader()
        writer.writerows(rows)
    sync_synthetic_manifest(synthetic_catalog)

    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )

    # 1. Row conservation
    loaded_metric = next(m for m in report.summary_rows if m["metric_name"] == "row_conservation_loaded_rows")
    accounted_metric = next(m for m in report.summary_rows if m["metric_name"] == "row_conservation_accounted_rows")
    assert loaded_metric["cardinality"] == 3
    assert accounted_metric["cardinality"] == 3
    assert loaded_metric["cardinality"] == accounted_metric["cardinality"]

    # 2. Key collision detection
    distinct_keys_metric = next(m for m in report.summary_rows if m["metric_name"] == "distinct_source_record_keys")
    assert distinct_keys_metric["cardinality"] == 2

    # 3. Quarantine contains both colliding rows, traceable by distinct locators
    collisions = [r for r in report.quarantine_rows if r["primary_reason_code"] == "source_record_key_collision"]
    assert len(collisions) == 2
    assert collisions[0]["row_locator"].endswith("#record:1")
    assert collisions[1]["row_locator"].endswith("#record:2")
    assert report.integrity_conformance == "non_conforming_integrity_violation"


def test_multiline_csv_records_locator(tmp_path: Path) -> None:
    """Test that CSV parsing counts logical records rather than lines for row_locator."""
    csv_file = tmp_path / "multiline.csv"
    with csv_file.open("w", encoding="utf-8", newline="") as f:
        f.write('id,description\n')
        f.write('1,"Line 1 of record 1\nLine 2 of record 1"\n')
        f.write('2,"Record 2 single line"\n')

    records, indices = parse_csv_records(csv_file)
    assert len(records) == 2
    assert indices == [1, 2]
    assert records[0]["id"] == "1"
    assert "Line 2" in records[0]["description"]
    assert records[1]["id"] == "2"


def test_multiple_incidents_on_single_record(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test that a record with multiple distinct incidents records multiple incidents while remaining 1 census row."""
    # Record has empty uniprot_id AND non-existent foreign key protein_id
    rows = [
        {
            "source_record_id": "bad_rec",
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:non_existent_protein",  # Missing FK
            "uniprot_id": "",  # Empty field
            "organism": "Homo sapiens",
            "go_raw": "",
        }
    ]
    with (synthetic_catalog / "mfp_source_records.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["source_record_id", "source_name", "protein_id", "uniprot_id", "organism", "go_raw"]
        )
        writer.writeheader()
        writer.writerows(rows)
    sync_synthetic_manifest(synthetic_catalog)

    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )

    # Loaded & accounted must be exactly 1
    loaded_metric = next(m for m in report.summary_rows if m["metric_name"] == "row_conservation_loaded_rows")
    assert loaded_metric["cardinality"] == 1

    # Incidents must be 2 distinct findings
    reasons = {r["primary_reason_code"] for r in report.quarantine_rows}
    assert "missing_foreign_protein_id" in reasons
    assert "missingness_empty_field" in reasons
    assert len(report.quarantine_rows) >= 2


def test_deterministic_detail_aggregation() -> None:
    """Test that QuarantineIncidentCollector deterministically aggregates details for duplicate compound keys."""
    collector = QuarantineIncidentCollector()

    collector.add_incident(
        source_record_id="rec_A",
        source_name="SRC_MOONPROT",
        row_locator="file.csv#record:10",
        protein_id=None,
        uniprot_id=None,
        quarantine_category="ontological_conformance",
        primary_reason_code="malformed_go_identifier",
        evidence_detail="Detail B",
        curatorial_action_required="Fix format",
    )
    collector.add_incident(
        source_record_id="rec_A",
        source_name="SRC_MOONPROT",
        row_locator="file.csv#record:10",
        protein_id=None,
        uniprot_id=None,
        quarantine_category="ontological_conformance",
        primary_reason_code="malformed_go_identifier",
        evidence_detail="Detail A",
        curatorial_action_required="Fix format",
    )

    incidents = collector.get_incidents()
    assert len(incidents) == 1
    assert incidents[0].evidence_detail == "Detail A; Detail B"


def test_unassessed_biological_identity_status(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test Check 4: In absence of frozen reference, biological identity status is unassessed."""
    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )

    bio_metric = next(
        m for m in report.summary_rows if m["metric_name"] == "biological_identity_active_accession_status"
    )
    assert bio_metric["verification_status"] == "unassessed"
    assert bio_metric["percentage"] is None
    assert "unassessed" in bio_metric["notes"].lower()


def test_missingness_typology_isolation(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test Check 7: Missingness distinguishes empty field as missingness_empty_field."""
    rows = [
        {
            "source_record_id": "rec_empty",
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:0123456789abcdef",
            "uniprot_id": "",  # Empty field
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        },
        {
            "source_record_id": "rec_valid",
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:0123456789abcdef",
            "uniprot_id": "P12345",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        },
    ]
    with (synthetic_catalog / "mfp_source_records.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["source_record_id", "source_name", "protein_id", "uniprot_id", "organism", "go_raw"]
        )
        writer.writeheader()
        writer.writerows(rows)
    sync_synthetic_manifest(synthetic_catalog)

    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )

    missing_incidents = [
        r for r in report.quarantine_rows if r["quarantine_category"] == "missingness_typology"
    ]
    assert len(missing_incidents) == 1
    assert missing_incidents[0]["primary_reason_code"] == "missingness_empty_field"


def test_source_entity_multiplicity_conforming(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test Check 3: Multiplicity produces quarantine rows under multiplicity_unclassified without non-conformance."""
    # 2 records pointing to the same protein_id within SRC_MOONPROT
    rows = [
        {
            "source_record_id": "rec_A",
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:0123456789abcdef",
            "uniprot_id": "P12345",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        },
        {
            "source_record_id": "rec_B",
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:0123456789abcdef",
            "uniprot_id": "P12345",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        },
    ]
    with (synthetic_catalog / "mfp_source_records.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["source_record_id", "source_name", "protein_id", "uniprot_id", "organism", "go_raw"]
        )
        writer.writeheader()
        writer.writerows(rows)

    # Align assertions and identifiers with rec_A and rec_B
    with (synthetic_catalog / "mfp_assertions.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "protein_id",
                "source_name",
                "source_record_id",
                "assertion_type",
                "assertion_value",
                "evidence_tier",
                "source_status",
                "original_value",
            ],
        )
        writer.writeheader()
        writer.writerow({
            "protein_id": "MFP:U:0123456789abcdef",
            "source_name": "SRC_MOONPROT",
            "source_record_id": "rec_A",
            "assertion_type": "go_term",
            "assertion_value": "GO:0005634",
            "evidence_tier": "tier_1",
            "source_status": "valid",
            "original_value": "GO:0005634",
        })
        writer.writerow({
            "protein_id": "MFP:U:0123456789abcdef",
            "source_name": "SRC_MOONPROT",
            "source_record_id": "rec_B",
            "assertion_type": "go_term",
            "assertion_value": "GO:0005634",
            "evidence_tier": "tier_1",
            "source_status": "valid",
            "original_value": "GO:0005634",
        })

    with (synthetic_catalog / "mfp_identifiers.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "protein_id",
                "identifier_namespace",
                "identifier_value",
                "source_name",
                "source_record_id",
                "is_primary",
                "resolution_method",
                "original_value",
            ],
        )
        writer.writeheader()
        writer.writerow({
            "protein_id": "MFP:U:0123456789abcdef",
            "identifier_namespace": "UniProtKB_Accession",
            "identifier_value": "P12345",
            "source_name": "SRC_MOONPROT",
            "source_record_id": "rec_A",
            "is_primary": "True",
            "resolution_method": "direct",
            "original_value": "P12345",
        })
        writer.writerow({
            "protein_id": "MFP:U:0123456789abcdef",
            "identifier_namespace": "UniProtKB_Accession",
            "identifier_value": "P12345",
            "source_name": "SRC_MOONPROT",
            "source_record_id": "rec_B",
            "is_primary": "True",
            "resolution_method": "direct",
            "original_value": "P12345",
        })
    sync_synthetic_manifest(synthetic_catalog)

    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )

    multi_incidents = [
        r for r in report.quarantine_rows if r["quarantine_category"] == "multiplicity_unclassified"
    ]
    assert len(multi_incidents) == 2
    assert multi_incidents[0]["primary_reason_code"] == "multiplicity_unclassified"

    # Per spec.md §4.9: Multiplicity is a factual property and NOT an integrity violation
    assert report.integrity_conformance == "integrity_conforming"


def test_row_conservation_violation_diagnostic_non_conforming(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Test that a detectable row conservation discrepancy produces a diagnostic metric and non-conformance without crashing."""
    import mfp_bibliography.three_source_auditor as auditor_mod

    # Monkeypatch to simulate an accounting leak where an accounted locator is dropped
    orig_load = auditor_mod.load_three_source_catalog_records

    def mock_load(candidate_release_dir, collector, repo_root):
        recs, n_loaded, n_keys = orig_load(candidate_release_dir, collector, repo_root)
        # Drop one record to simulate leak in accounting
        return recs[:-1], n_loaded, n_keys

    monkeypatch.setattr(auditor_mod, "load_three_source_catalog_records", mock_load)

    # Must NOT raise unhandled exception
    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )

    # Produces diagnostic incident
    conservation_incidents = [
        r for r in report.quarantine_rows if r["primary_reason_code"] == "row_conservation_violation"
    ]
    assert len(conservation_incidents) == 1
    assert "Row conservation violation" in conservation_incidents[0]["evidence_detail"]

    # Produces non_conforming_integrity_violation
    assert report.integrity_conformance == "non_conforming_integrity_violation"
    assert report.execution_status == "execution_success"
    acc_metric = next(m for m in report.summary_rows if m["metric_name"] == "row_conservation_accounted_rows")
    assert acc_metric["verification_status"] == "non_conforming_integrity_violation"


def test_orphan_references_non_conforming(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test Check 2: Orphan references in identifiers or assertions trigger non_conforming_integrity_violation."""
    # Inject orphan row in mfp_identifiers.csv
    with (synthetic_catalog / "mfp_identifiers.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "protein_id",
                "identifier_namespace",
                "identifier_value",
                "source_name",
                "source_record_id",
                "is_primary",
                "resolution_method",
                "original_value",
            ],
        )
        writer.writeheader()
        writer.writerow({
            "protein_id": "MFP:U:ORPHAN_IDENTIFIER",
            "identifier_namespace": "UniProtKB_Accession",
            "identifier_value": "Q99999",
            "source_name": "SRC_MOONPROT",
            "source_record_id": "rec_001",
            "is_primary": "False",
            "resolution_method": "direct",
            "original_value": "Q99999",
        })
    sync_synthetic_manifest(synthetic_catalog)

    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )

    orphan_incidents = [r for r in report.quarantine_rows if r["primary_reason_code"] == "orphan_identifier_record"]
    assert len(orphan_incidents) == 1
    assert report.integrity_conformance == "non_conforming_integrity_violation"


def test_missing_mandatory_release_table_operational_failure(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test spec.md §2.1: Missing any of the 6 mandatory candidate artifacts raises AuditOperationalError."""
    for mandatory_file in MANDATORY_RELEASE_FILES:
        target_path = synthetic_catalog / mandatory_file
        backup_path = tmp_path / f"backup_{mandatory_file}"
        shutil.copy(target_path, backup_path)
        target_path.unlink()

        try:
            with pytest.raises(AuditOperationalError) as exc_info:
                audit_three_source_inventory(
                    candidate_release_dir=synthetic_catalog,
                    repo_root=tmp_path,
                    raw_data_dir=synthetic_mandatory_raw,
                    allow_missing_raw=True,
                )
            assert f"Missing mandatory release artifact: '{mandatory_file}'" in str(exc_info.value)
        finally:
            shutil.copy(backup_path, target_path)


def test_raw_mandatory_multitask_absent_fails_with_and_without_flag(
    synthetic_catalog: Path, tmp_path: Path
) -> None:
    """Test spec.md §2.2: Multitask raw is mandatory tracked; absence raises AuditOperationalError with or without flag."""
    raw_dir = tmp_path / "raw_no_multitask"
    plantmp_dir = raw_dir / "plantmp"
    plantmp_dir.mkdir(parents=True, exist_ok=True)
    with (plantmp_dir / "PlantMP_all.csv").open("w", encoding="utf-8") as f:
        f.write("Order,PlantMP_ID,UniProtKB_ID,Primary_Function\n1,PL001,O00001,synth\n")

    # 1. Without allow_missing_raw -> fails
    with pytest.raises(AuditOperationalError) as exc_info_1:
        audit_three_source_inventory(
            candidate_release_dir=synthetic_catalog,
            repo_root=tmp_path,
            raw_data_dir=raw_dir,
            allow_missing_raw=False,
        )
    assert "Missing mandatory tracked raw file" in str(exc_info_1.value)
    assert "multitaskprotdb-ii" in str(exc_info_1.value)

    # 2. With allow_missing_raw -> still fails (flag does not waive mandatory Multitask)
    with pytest.raises(AuditOperationalError) as exc_info_2:
        audit_three_source_inventory(
            candidate_release_dir=synthetic_catalog,
            repo_root=tmp_path,
            raw_data_dir=raw_dir,
            allow_missing_raw=True,
        )
    assert "Missing mandatory tracked raw file" in str(exc_info_2.value)
    assert "multitaskprotdb-ii" in str(exc_info_2.value)


def test_raw_mandatory_plantmp_absent_fails_with_and_without_flag(
    synthetic_catalog: Path, tmp_path: Path
) -> None:
    """Test spec.md §2.2: PlantMP raw is mandatory tracked; absence raises AuditOperationalError with or without flag."""
    raw_dir = tmp_path / "raw_no_plantmp"
    multitask_dir = raw_dir / "multitaskprotdb-ii"
    multitask_dir.mkdir(parents=True, exist_ok=True)
    with (multitask_dir / "proteins.csv").open("w", encoding="utf-8") as f:
        f.write("source_row_id,uniprot_acc,function_type,notes\n1,P12345,canonical,synth\n")

    # 1. Without allow_missing_raw -> fails
    with pytest.raises(AuditOperationalError) as exc_info_1:
        audit_three_source_inventory(
            candidate_release_dir=synthetic_catalog,
            repo_root=tmp_path,
            raw_data_dir=raw_dir,
            allow_missing_raw=False,
        )
    assert "Missing mandatory tracked raw file" in str(exc_info_1.value)
    assert "PlantMP_all.csv" in str(exc_info_1.value)

    # 2. With allow_missing_raw -> still fails (flag does not waive mandatory PlantMP)
    with pytest.raises(AuditOperationalError) as exc_info_2:
        audit_three_source_inventory(
            candidate_release_dir=synthetic_catalog,
            repo_root=tmp_path,
            raw_data_dir=raw_dir,
            allow_missing_raw=True,
        )
    assert "Missing mandatory tracked raw file" in str(exc_info_2.value)
    assert "PlantMP_all.csv" in str(exc_info_2.value)


def test_raw_optional_moonprot_absent_behavior(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test spec.md §2.2: MoonProt raw is optional/conditional; fails without flag, partial coverage with flag."""
    # 1. Without allow_missing_raw -> fails with AuditOperationalError mentioning MoonProt
    with pytest.raises(AuditOperationalError) as exc_info:
        audit_three_source_inventory(
            candidate_release_dir=synthetic_catalog,
            repo_root=tmp_path,
            raw_data_dir=synthetic_mandatory_raw,
            allow_missing_raw=False,
        )
    assert "MoonProt raw artifacts missing" in str(exc_info.value)

    # 2. With allow_missing_raw -> succeeds with partial_verification_raw_missing
    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )
    assert report.execution_status == "execution_success"
    assert report.verification_coverage == "partial_verification_raw_missing"


def test_raw_complete_verification_when_all_three_present(
    synthetic_catalog: Path, synthetic_complete_raw: Path, tmp_path: Path
) -> None:
    """Test spec.md §2.2: When Multitask, PlantMP, and MoonProt are all present, verification_coverage is complete_verification."""
    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_complete_raw,
        allow_missing_raw=False,
    )
    assert report.execution_status == "execution_success"
    assert report.verification_coverage == "complete_verification"


def test_operational_failure_cannot_yield_integrity_conforming(tmp_path: Path) -> None:
    """Test spec.md §4.9: Operational failure halts runner and cannot yield integrity_conforming."""
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "audit_three_source_inventory.py"
    missing_dir = tmp_path / "non_existent_candidate_dir"

    # 1. CLI runner operational failure
    cmd = [
        sys.executable,
        str(script_path),
        "--candidate-dir",
        str(missing_dir),
        "--output-dir",
        str(tmp_path / "out"),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode != 0
    assert "does not exist" in res.stderr
    out_dir = tmp_path / "out"
    # Must never declare conforming on operational failure
    assert "integrity_conforming" not in res.stdout
    assert "integrity_conforming" not in res.stderr
    # Must never create output directory or manifest on operational failure
    assert not out_dir.exists()
    assert not (out_dir / "manifest.json").exists()

    # 2. Direct library invocation raises AuditOperationalError
    with pytest.raises(AuditOperationalError):
        audit_three_source_inventory(
            candidate_release_dir=missing_dir,
            repo_root=tmp_path,
            raw_data_dir=tmp_path / "data" / "raw",
            allow_missing_raw=True,
        )


def test_cli_output_dir_exists_fails(
    synthetic_catalog: Path, schemas_dir: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test spec.md §5.5: CLI halts immediately if --output-dir already exists (even if empty)."""
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "audit_three_source_inventory.py"
    existing_dir = tmp_path / "already_exists_dir"
    existing_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable,
        str(script_path),
        "--candidate-dir",
        str(synthetic_catalog),
        "--output-dir",
        str(existing_dir),
        "--schemas-dir",
        str(schemas_dir),
        "--raw-dir",
        str(synthetic_mandatory_raw),
        "--allow-missing-raw",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 2
    assert "Destination path specified in --output-dir already exists" in res.stderr


def test_cli_schema_validation_failure_leaves_no_output_dir(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test spec.md §5.5: If schema validation fails during staging, staging is deleted and output_dir does NOT exist."""
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "audit_three_source_inventory.py"
    out_dir = tmp_path / "schema_failure_out"

    # Create dummy invalid schemas dir with schema requiring non-existent field
    bad_schemas_dir = tmp_path / "bad_schemas"
    bad_schemas_dir.mkdir(parents=True, exist_ok=True)
    bad_schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "required": ["impossible_field"],
        "properties": {"impossible_field": {"type": "string"}},
    }
    with (bad_schemas_dir / "three_source_inventory_summary.schema.json").open("w", encoding="utf-8") as f:
        json.dump(bad_schema, f)
    with (bad_schemas_dir / "three_source_quarantine_register.schema.json").open("w", encoding="utf-8") as f:
        json.dump(bad_schema, f)

    cmd = [
        sys.executable,
        str(script_path),
        "--candidate-dir",
        str(synthetic_catalog),
        "--output-dir",
        str(out_dir),
        "--schemas-dir",
        str(bad_schemas_dir),
        "--raw-dir",
        str(synthetic_mandatory_raw),
        "--allow-missing-raw",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode != 0
    # Crucial invariant: destination output_dir was NOT created
    assert not out_dir.exists(), "Staging failed to clean up; output_dir should not exist"


def test_cli_manifest_present_with_correct_digests(
    synthetic_catalog: Path, schemas_dir: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test spec.md §5.4: manifest.json is generated in output-dir with exact digests and independent states."""
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "audit_three_source_inventory.py"
    out_dir = tmp_path / "manifest_test_out"

    cmd = [
        sys.executable,
        str(script_path),
        "--candidate-dir",
        str(synthetic_catalog),
        "--output-dir",
        str(out_dir),
        "--schemas-dir",
        str(schemas_dir),
        "--raw-dir",
        str(synthetic_mandatory_raw),
        "--allow-missing-raw",
        "--format",
        "both",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0, f"CLI failed: {res.stderr}"

    manifest_file = out_dir / "manifest.json"
    assert manifest_file.exists(), "manifest.json was not generated in output directory"

    with manifest_file.open("r", encoding="utf-8") as f:
        manifest = json.load(f)

    # 1. Independent execution metadata states per spec.md §4.9
    meta = manifest["execution_metadata"]
    assert meta["execution_status"] == "execution_success"
    assert meta["verification_coverage"] == "partial_verification_raw_missing"
    assert meta["integrity_conformance"] == "integrity_conforming"

    # 2. Input digests match candidate files
    input_digests = manifest["input_dataset_digests"]
    for mandatory_name in MANDATORY_RELEASE_FILES:
        assert mandatory_name in input_digests
        actual_input_sha = compute_file_sha256(synthetic_catalog / mandatory_name)
        assert input_digests[mandatory_name] == actual_input_sha

    # 3. Output digests match generated tables
    output_digests = manifest["output_dataset_digests"]
    assert "three_source_inventory_summary.csv" in output_digests
    assert "three_source_quarantine_register.csv" in output_digests
    for out_name, out_sha in output_digests.items():
        assert compute_file_sha256(out_dir / out_name) == out_sha


def test_release_manifest_digest_verification_success(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test Adjustment 1: When calculated table digests match MANIFEST.json packaged_outputs, audit succeeds."""
    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )
    assert report.execution_status == "execution_success"


def test_release_manifest_digest_mismatch_failure(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test Adjustment 1: A digest discrepancy between CSV and MANIFEST.json raises AuditOperationalError."""
    # Modify mfp_source_records.csv without updating MANIFEST.json
    with (synthetic_catalog / "mfp_source_records.csv").open("a", encoding="utf-8") as f:
        f.write("\n")

    with pytest.raises(AuditOperationalError) as exc_info:
        audit_three_source_inventory(
            candidate_release_dir=synthetic_catalog,
            repo_root=tmp_path,
            raw_data_dir=synthetic_mandatory_raw,
            allow_missing_raw=True,
        )
    assert "Release digest mismatch for 'mfp_source_records.csv'" in str(exc_info.value)


def test_release_manifest_missing_entry_failure(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test Adjustment 1: A missing mandatory table entry in packaged_outputs raises AuditOperationalError."""
    manifest_path = synthetic_catalog / "MANIFEST.json"
    with manifest_path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    del data["packaged_outputs"]["mfp_proteins.csv"]
    with manifest_path.open("w", encoding="utf-8") as f:
        json.dump(data, f)

    with pytest.raises(AuditOperationalError) as exc_info:
        audit_three_source_inventory(
            candidate_release_dir=synthetic_catalog,
            repo_root=tmp_path,
            raw_data_dir=synthetic_mandatory_raw,
            allow_missing_raw=True,
        )
    assert "MANIFEST.json missing declared digest entry for mandatory table 'mfp_proteins.csv'" in str(exc_info.value)


def test_release_manifest_failure_leaves_no_output_dir(
    synthetic_catalog: Path, schemas_dir: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test Adjustment 1: Release manifest digest mismatch fails CLI and leaves no output-dir."""
    script_path = Path(__file__).resolve().parents[1] / "scripts" / "audit_three_source_inventory.py"
    out_dir = tmp_path / "digest_mismatch_out"

    # Modify mfp_source_records.csv without updating MANIFEST.json
    with (synthetic_catalog / "mfp_source_records.csv").open("a", encoding="utf-8") as f:
        f.write("\n")

    cmd = [
        sys.executable,
        str(script_path),
        "--candidate-dir",
        str(synthetic_catalog),
        "--output-dir",
        str(out_dir),
        "--schemas-dir",
        str(schemas_dir),
        "--raw-dir",
        str(synthetic_mandatory_raw),
        "--allow-missing-raw",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode != 0
    assert "Release digest mismatch" in res.stderr
    assert not out_dir.exists(), "Output directory should not exist on digest verification failure"
    assert not out_dir.exists(), "Output directory should not exist on digest verification failure"


def test_schemas_meta_validation(schemas_dir: Path) -> None:
    """Test that both curated JSON schemas are valid Draft 2020-12 schemas."""
    summary_schema_path = schemas_dir / "three_source_inventory_summary.schema.json"
    quarantine_schema_path = schemas_dir / "three_source_quarantine_register.schema.json"

    with summary_schema_path.open("r", encoding="utf-8") as f:
        summary_schema = json.load(f)
    with quarantine_schema_path.open("r", encoding="utf-8") as f:
        quarantine_schema = json.load(f)

    # Check meta-schemas
    jsonschema.Draft202012Validator.check_schema(summary_schema)
    jsonschema.Draft202012Validator.check_schema(quarantine_schema)


def test_schemas_example_record_validation(schemas_dir: Path) -> None:
    """Test that conforming example records (including row conservation violation) validate, and malformed records fail."""
    with (schemas_dir / "three_source_inventory_summary.schema.json").open("r", encoding="utf-8") as f:
        sum_schema = json.load(f)
    with (schemas_dir / "three_source_quarantine_register.schema.json").open("r", encoding="utf-8") as f:
        quar_schema = json.load(f)

    # Conforming summary record
    valid_summary_row = {
        "metric_category": "census",
        "source_name": "ALL_THREE_SOURCES",
        "metric_name": "row_conservation_accounted_rows",
        "cardinality": 1508,
        "denominator": 1508,
        "percentage": 100.0,
        "verification_status": "integrity_conforming",
        "notes": "Verified row conservation",
    }
    jsonschema.validate(instance=valid_summary_row, schema=sum_schema)

    # Conforming quarantine record with row_conservation_violation
    valid_quarantine_row = {
        "source_record_id": "CENSUS_ROW_CONSERVATION",
        "source_name": "ALL_THREE_SOURCES",
        "row_locator": "releases/mfp-catalog-candidate-v0.3.0/mfp_source_records.csv#record:1",
        "protein_id": None,
        "uniprot_id": None,
        "quarantine_category": "structural_integrity",
        "primary_reason_code": "row_conservation_violation",
        "evidence_detail": "Discrepancy detected",
        "curatorial_action_required": "Investigate missing rows",
    }
    jsonschema.validate(instance=valid_quarantine_row, schema=quar_schema)

    # Invalid quarantine record (bad locator format)
    invalid_quarantine_row = dict(valid_quarantine_row)
    invalid_quarantine_row["row_locator"] = "invalid_locator_format"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(instance=invalid_quarantine_row, schema=quar_schema)


def test_quarantine_key_census_by_category(
    synthetic_catalog: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test spec.md §5.3: Summary metrics separate affected keys by quarantine category."""
    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        repo_root=tmp_path,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )

    metrics = {m["metric_name"]: m for m in report.summary_rows if m["metric_category"] == "quarantine_census"}
    assert "affected_keys_structural_integrity" in metrics
    assert "affected_keys_curatorial_or_multiplicity" in metrics
    assert "affected_keys_total_quarantined" in metrics


def test_table_determinism_and_manifest_boundary(
    synthetic_catalog: Path, schemas_dir: Path, synthetic_mandatory_raw: Path, tmp_path: Path
) -> None:
    """Test deterministic output generation and JSON schema compliance."""
    out_dir_1 = tmp_path / "run_1"
    out_dir_2 = tmp_path / "run_2"

    script_path = Path(__file__).resolve().parents[1] / "scripts" / "audit_three_source_inventory.py"

    cmd_1 = [
        sys.executable,
        str(script_path),
        "--candidate-dir",
        str(synthetic_catalog),
        "--output-dir",
        str(out_dir_1),
        "--schemas-dir",
        str(schemas_dir),
        "--raw-dir",
        str(synthetic_mandatory_raw),
        "--allow-missing-raw",
        "--format",
        "both",
    ]
    subprocess.run(cmd_1, check=True)

    cmd_2 = [
        sys.executable,
        str(script_path),
        "--candidate-dir",
        str(synthetic_catalog),
        "--output-dir",
        str(out_dir_2),
        "--schemas-dir",
        str(schemas_dir),
        "--raw-dir",
        str(synthetic_mandatory_raw),
        "--allow-missing-raw",
        "--format",
        "both",
    ]
    subprocess.run(cmd_2, check=True)

    # Check identical bytes across two runs for tabular datasets
    for fname in [
        "three_source_inventory_summary.csv",
        "three_source_quarantine_register.csv",
        "three_source_inventory_summary.json",
        "three_source_quarantine_register.json",
    ]:
        b1 = (out_dir_1 / fname).read_bytes()
        b2 = (out_dir_2 / fname).read_bytes()
        assert b1 == b2, f"Determinism failure for {fname}"

    # Validate output JSON tables against Draft 2020-12 schemas
    with (schemas_dir / "three_source_inventory_summary.schema.json").open("r", encoding="utf-8") as f:
        sum_schema = json.load(f)
    with (schemas_dir / "three_source_quarantine_register.schema.json").open("r", encoding="utf-8") as f:
        quar_schema = json.load(f)

    with (out_dir_1 / "three_source_inventory_summary.json").open("r", encoding="utf-8") as f:
        sum_data = json.load(f)
    for row in sum_data:
        jsonschema.validate(instance=row, schema=sum_schema)

    with (out_dir_1 / "three_source_quarantine_register.json").open("r", encoding="utf-8") as f:
        quar_data = json.load(f)
    for row in quar_data:
        jsonschema.validate(instance=row, schema=quar_schema)


def test_quickgo_unassessed_when_no_snapshot_supplied(
    synthetic_catalog: Path,
    synthetic_mandatory_raw: Path,
) -> None:
    """Check 8: When no QuickGO snapshot is supplied, emit quickgo_coverage_unassessed_in_inventory."""
    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
        quickgo_pilot_file=None,
    )
    quickgo_metrics = [
        r for r in report.summary_rows if r["metric_category"] == "quickgo_coverage"
    ]
    assert len(quickgo_metrics) == 1
    m = quickgo_metrics[0]
    assert m["metric_name"] == "quickgo_pilot_coverage"
    assert m["cardinality"] == 0
    assert m["denominator"] is not None and m["denominator"] > 0
    assert m["percentage"] is None
    assert m["verification_status"] == "quickgo_coverage_unassessed_in_inventory"
    assert "unassessed" in m["notes"]


def _prepare_4_protein_synthetic_catalog(cat_dir: Path) -> None:
    """Extend synthetic_catalog with 2 more proteins so that 4 distinct catalog proteins exist.

    Uses csv.DictWriter with canonical schemas on mfp_proteins.csv and mfp_source_records.csv.
    Auxiliary tables (identifiers, assertions, coverage) do not require additions because referential
    integrity requires orphan-freedom (all identifiers/assertions must point to valid proteins),
    not exhaustive cross-table coverage for every catalog entity.
    """
    # Append P99999 to mfp_proteins.csv
    with (cat_dir / "mfp_proteins.csv").open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "protein_id",
                "canonical_uniprot_accession",
                "canonical_name",
                "canonical_gene",
                "canonical_organism",
                "taxonomy_id",
                "entity_status",
            ],
        )
        writer.writerow({
            "protein_id": "MFP:U:9999999999999999",
            "canonical_uniprot_accession": "P99999",
            "canonical_name": "Prot D",
            "canonical_gene": "GENED",
            "canonical_organism": "Homo sapiens",
            "taxonomy_id": "9606",
            "entity_status": "resolved",
        })

    # Append Q54321 (rec_004) and P99999 (rec_005) to mfp_source_records.csv
    with (cat_dir / "mfp_source_records.csv").open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["source_record_id", "source_name", "protein_id", "uniprot_id", "organism", "go_raw"],
        )
        writer.writerow({
            "source_record_id": "rec_004",
            "source_name": "SRC_MULTITASKPROTDB_II",
            "protein_id": "MFP:U:abcdef0123456789",
            "uniprot_id": "Q54321",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        })
        writer.writerow({
            "source_record_id": "rec_005",
            "source_name": "SRC_MOONPROT",
            "protein_id": "MFP:U:9999999999999999",
            "uniprot_id": "P99999",
            "organism": "Homo sapiens",
            "go_raw": "GO:0005634",
        })

    sync_synthetic_manifest(cat_dir)


def test_quickgo_reconciliation_with_synthetic_snapshot(
    synthetic_catalog: Path,
    synthetic_mandatory_raw: Path,
    tmp_path: Path,
) -> None:
    """Check 8: When QuickGO snapshot is supplied, evaluate all 4 spec categories with exact counts.

    Tests:
    - linked_in_quickgo: 1 (P12345, annotations_available)
    - unlinked_in_quickgo: 1 (Q54321, unlinked_in_database with empty database_protein_id)
    - zero_annotations: 1 (O00001, empty link identifiers and status zero_annotations_found)
    - outside_capture_slice: 1 (P99999, omitted from capture snapshot)
    """
    _prepare_4_protein_synthetic_catalog(synthetic_catalog)

    quickgo_file = tmp_path / "synthetic_quickgo_coverage.csv"
    with quickgo_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["accession", "protein_id", "database_protein_id", "quickgo_coverage_status"],
        )
        writer.writeheader()
        writer.writerow({
            "accession": "P12345",
            "protein_id": "MFP:U:0123456789abcdef",
            "database_protein_id": "P12345_ECOLI",
            "quickgo_coverage_status": "annotations_available",
        })
        writer.writerow({
            "accession": "Q54321",
            "protein_id": "",
            "database_protein_id": "",
            "quickgo_coverage_status": "unlinked_in_database",
        })
        # Catalog accession with empty link identifiers and explicit zero_annotations_found
        writer.writerow({
            "accession": "O00001",
            "protein_id": "",
            "database_protein_id": "",
            "quickgo_coverage_status": "zero_annotations_found",
        })

    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
        quickgo_pilot_file=quickgo_file,
    )
    q_metrics = {
        r["metric_name"]: r for r in report.summary_rows if r["metric_category"] == "quickgo_coverage"
    }
    assert "linked_in_quickgo" in q_metrics
    assert "unlinked_in_quickgo" in q_metrics
    assert "zero_annotations" in q_metrics
    assert "outside_capture_slice" in q_metrics

    # Verify structural integrity conformance: the 4-protein catalog introduces 0 incidents
    assert report.integrity_conformance == "integrity_conforming"
    assert len(report.quarantine_rows) == 0

    # Verify exact counts per category
    assert q_metrics["linked_in_quickgo"]["cardinality"] == 1
    assert q_metrics["linked_in_quickgo"]["percentage"] == 25.0
    assert q_metrics["linked_in_quickgo"]["denominator"] == 4

    assert q_metrics["unlinked_in_quickgo"]["cardinality"] == 1
    assert q_metrics["unlinked_in_quickgo"]["percentage"] == 25.0
    assert q_metrics["unlinked_in_quickgo"]["denominator"] == 4

    # Explicit zero_annotations_found with empty link IDs must be classified as zero_annotations, not unlinked
    assert q_metrics["zero_annotations"]["cardinality"] == 1
    assert q_metrics["zero_annotations"]["percentage"] == 25.0
    assert q_metrics["zero_annotations"]["denominator"] == 4

    assert q_metrics["outside_capture_slice"]["cardinality"] == 1
    assert q_metrics["outside_capture_slice"]["percentage"] == 25.0
    assert q_metrics["outside_capture_slice"]["denominator"] == 4

    # Check conservation: sum of cardinalities equals denominator
    den = q_metrics["linked_in_quickgo"]["denominator"]
    total_cards = sum(m["cardinality"] for m in q_metrics.values())
    assert total_cards == den == 4
    for m in q_metrics.values():
        assert m["verification_status"] == "verified"


def test_quickgo_reconciliation_with_tsv_snapshot_and_commas_in_text(
    synthetic_catalog: Path,
    synthetic_mandatory_raw: Path,
    tmp_path: Path,
) -> None:
    """Check 8: When QuickGO snapshot is a TSV with commas in text fields, detect delimiter and evaluate exact counts."""
    _prepare_4_protein_synthetic_catalog(synthetic_catalog)

    quickgo_tsv = tmp_path / "synthetic_quickgo_coverage.tsv"
    tsv_content = (
        "accession\tdatabase_protein_id\tquickgo_coverage_status\tnotes\n"
        "P12345\tP12345_ECOLI\tannotations_available\tEvidence from PMID:12345, verified by curator, high quality\n"
        "Q54321\t\tunlinked_in_database\tUnlinked accession, needs manual review, pending resolution\n"
        "O00001\t\tzero_annotations_found\tZero annotations found in QuickGO, checked on 2026-11-24, confirmed\n"
    )
    quickgo_tsv.write_text(tsv_content, encoding="utf-8")

    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
        quickgo_pilot_file=quickgo_tsv,
    )
    q_metrics = {
        r["metric_name"]: r for r in report.summary_rows if r["metric_category"] == "quickgo_coverage"
    }

    # Verify structural integrity conformance: 0 quarantine incidents
    assert report.integrity_conformance == "integrity_conforming"
    assert len(report.quarantine_rows) == 0

    # Verify exact counts despite commas in text fields
    assert q_metrics["linked_in_quickgo"]["cardinality"] == 1
    assert q_metrics["unlinked_in_quickgo"]["cardinality"] == 1
    assert q_metrics["zero_annotations"]["cardinality"] == 1
    assert q_metrics["outside_capture_slice"]["cardinality"] == 1
    assert sum(m["cardinality"] for m in q_metrics.values()) == 4
    for m in q_metrics.values():
        assert m["verification_status"] == "verified"


def test_state_triad_integrity_propagation_on_metric_or_quarantine_violation(
    synthetic_catalog: Path,
    synthetic_mandatory_raw: Path,
) -> None:
    """Ensure any structural integrity violation in metrics or incidents strictly propagates to non_conforming."""
    # Introduce a broken foreign key in mfp_identifiers.csv
    ident_path = synthetic_catalog / "mfp_identifiers.csv"
    rows, indices = parse_csv_records(ident_path)
    # Add an identifier row pointing to non-existent protein
    broken_row = dict(rows[0])
    broken_row["protein_id"] = "MFP:P:NON_EXISTENT_9999"
    broken_row["identifier_id"] = "MFP:ID:NON_EXISTENT_9999"
    with ident_path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(broken_row.keys()))
        writer.writerow(broken_row)
    sync_synthetic_manifest(synthetic_catalog)

    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )
    assert report.execution_status == "execution_success"
    assert report.verification_coverage == "partial_verification_raw_missing"
    # Must strictly propagate to non_conforming_integrity_violation
    assert report.integrity_conformance == "non_conforming_integrity_violation"

    # Verify that the broken foreign key is in quarantine rows
    orphan_incidents = [
        r for r in report.quarantine_rows if r["primary_reason_code"] == "orphan_identifier_record"
    ]
    assert len(orphan_incidents) > 0
    assert orphan_incidents[0]["quarantine_category"] == "structural_integrity"


def test_quarantine_census_subsets_and_union_notes(
    synthetic_catalog: Path,
    synthetic_mandatory_raw: Path,
) -> None:
    """Verify quarantine census metrics define non-disjoint structural/curatorial subsets and union."""
    report = audit_three_source_inventory(
        candidate_release_dir=synthetic_catalog,
        raw_data_dir=synthetic_mandatory_raw,
        allow_missing_raw=True,
    )
    census_metrics = {
        r["metric_name"]: r for r in report.summary_rows if r["metric_category"] == "quarantine_census"
    }
    assert "affected_keys_structural_integrity" in census_metrics
    assert "affected_keys_curatorial_or_multiplicity" in census_metrics
    assert "affected_keys_total_quarantined" in census_metrics

    m_struct = census_metrics["affected_keys_structural_integrity"]
    m_curat = census_metrics["affected_keys_curatorial_or_multiplicity"]
    m_total = census_metrics["affected_keys_total_quarantined"]

    # Denominators must equal total distinct source keys
    assert m_struct["denominator"] == m_total["denominator"]
    assert m_curat["denominator"] == m_total["denominator"]
    assert m_total["denominator"] is not None and m_total["denominator"] > 0

    # Cardinality subset relationship: each subset is <= union
    assert m_struct["cardinality"] <= m_total["cardinality"]
    assert m_curat["cardinality"] <= m_total["cardinality"]

    # Notes must explicitly mention non-disjoint / union
    assert "Non-disjoint" in m_struct["notes"]
    assert "Non-disjoint" in m_curat["notes"]
    assert "Union" in m_total["notes"] or "union" in m_total["notes"].lower()
