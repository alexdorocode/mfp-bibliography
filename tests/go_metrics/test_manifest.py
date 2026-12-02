"""Synthetic offline unit tests for go_metrics_descriptive.manifest (Task T01)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from go_metrics_descriptive.manifest import (
    ManifestError,
    ManifestVerificationError,
    build_run_manifest_record,
    compute_file_digest,
    load_manifest,
    serialize_canonical_json,
    verify_manifest,
)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _write_synthetic_manifest(tmp_path: Path) -> tuple[Path, Path]:
    """Create a valid synthetic manifest and its referenced files under tmp_path."""
    repo_root = tmp_path / "repo"
    constants_dir = tmp_path / "CONSTANTS"
    repo_root.mkdir()
    constants_dir.mkdir()

    ext_bytes = b"format-version: 1.2\n[Term]\nid: GO:0003674\n"
    ext_file = constants_dir / "go-basic.obo"
    ext_file.write_bytes(ext_bytes)

    repo_bytes = b'{"manifest": "adr-009"}\n'
    repo_file = repo_root / "data" / "processed" / "manifest.json"
    repo_file.parent.mkdir(parents=True)
    repo_file.write_bytes(repo_bytes)

    enr_bytes = b"accession_v1,status\nP04406,active\n"
    enr_file = repo_root / "analysis" / "enriched.csv"
    enr_file.parent.mkdir(parents=True)
    enr_file.write_bytes(enr_bytes)

    manifest_obj = {
        "manifest_version": "1.0.0",
        "increment": "MFP_GoMetricsDescriptive",
        "governing_adr": "ADR-011",
        "external_inputs": [
            {
                "id": "z_ext_obo",
                "filename": "go-basic.obo",
                "default_local_path": "../CONSTANTS/go-basic.obo",
                "version": "2026-07-26",
                "size_bytes": len(ext_bytes),
                "sha256": _sha256_bytes(ext_bytes),
            }
        ],
        "pinned_repository_inputs": [
            {
                "id": "a_repo_manifest",
                "path": "data/processed/manifest.json",
                "sha256": _sha256_bytes(repo_bytes),
            }
        ],
        "pinned_enrichment_inputs": [
            {
                "id": "m_enr_csv",
                "path": "analysis/enriched.csv",
                "size_bytes": len(enr_bytes),
                "sha256": _sha256_bytes(enr_bytes),
            }
        ],
    }
    manifest_path = repo_root / "specs" / "external-inputs.manifest.json"
    manifest_path.parent.mkdir(parents=True)
    manifest_path.write_text(json.dumps(manifest_obj, indent=2) + "\n", encoding="utf-8")
    return repo_root, manifest_path


def test_compute_file_digest_streaming(tmp_path: Path) -> None:
    payload = b"GO:0008150\tbiological_process\n" * 100
    target = tmp_path / "sample.tsv"
    target.write_bytes(payload)
    size_bytes, sha256 = compute_file_digest(target, chunk_size=64)
    assert size_bytes == len(payload)
    assert sha256 == _sha256_bytes(payload)


def test_load_manifest_rejects_malformed_json(tmp_path: Path) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{not valid json", encoding="utf-8")
    with pytest.raises(ManifestError, match="Invalid JSON"):
        load_manifest(bad)


def test_load_manifest_rejects_missing_required_fields(tmp_path: Path) -> None:
    bad = tmp_path / "missing_fields.json"
    bad.write_text(json.dumps({"manifest_version": "1.0.0"}), encoding="utf-8")
    with pytest.raises(ManifestError, match="Missing required manifest field"):
        load_manifest(bad)


def test_load_manifest_rejects_missing_entry_fields_and_bad_hash(tmp_path: Path) -> None:
    bad = tmp_path / "bad_entry.json"
    obj = {
        "manifest_version": "1.0.0",
        "increment": "MFP_GoMetricsDescriptive",
        "external_inputs": [{"id": "obo", "default_local_path": "../CONSTANTS/obo", "sha256": "xyz"}],
        "pinned_repository_inputs": [],
        "pinned_enrichment_inputs": [],
    }
    bad.write_text(json.dumps(obj), encoding="utf-8")
    with pytest.raises(ManifestError, match="Invalid sha256"):
        load_manifest(bad)


def test_verify_manifest_success_and_canonical_order(tmp_path: Path) -> None:
    repo_root, manifest_path = _write_synthetic_manifest(tmp_path)
    report = verify_manifest(manifest_path, repo_root=repo_root)
    assert report["ok"] is True
    assert report["error_count"] == 0
    assert report["manifest_sha256"] == _sha256_bytes(manifest_path.read_bytes())
    ids = [entry["id"] for entry in report["entries"]]
    assert ids == ["a_repo_manifest", "m_enr_csv", "z_ext_obo"]
    assert all(entry["status"] == "ok" for entry in report["entries"])


def test_verify_manifest_detects_size_mismatch(tmp_path: Path) -> None:
    repo_root, manifest_path = _write_synthetic_manifest(tmp_path)
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    data["pinned_enrichment_inputs"][0]["size_bytes"] += 1
    manifest_path.write_text(json.dumps(data), encoding="utf-8")

    report = verify_manifest(manifest_path, repo_root=repo_root, raise_on_error=False)
    assert report["ok"] is False
    by_id = {e["id"]: e for e in report["entries"]}
    assert by_id["m_enr_csv"]["status"] == "size_mismatch"

    with pytest.raises(ManifestVerificationError, match="size_mismatch"):
        verify_manifest(manifest_path, repo_root=repo_root, raise_on_error=True)


def test_verify_manifest_detects_sha256_mismatch(tmp_path: Path) -> None:
    repo_root, manifest_path = _write_synthetic_manifest(tmp_path)
    target = repo_root / "data" / "processed" / "manifest.json"
    target.write_bytes(b'{"manifest": "tampered"}\n')

    report = verify_manifest(manifest_path, repo_root=repo_root, raise_on_error=False)
    assert report["ok"] is False
    by_id = {e["id"]: e for e in report["entries"]}
    assert by_id["a_repo_manifest"]["status"] == "sha256_mismatch"


def test_verify_manifest_detects_missing_file(tmp_path: Path) -> None:
    repo_root, manifest_path = _write_synthetic_manifest(tmp_path)
    (tmp_path / "CONSTANTS" / "go-basic.obo").unlink()

    report = verify_manifest(manifest_path, repo_root=repo_root, raise_on_error=False)
    assert report["ok"] is False
    by_id = {e["id"]: e for e in report["entries"]}
    assert by_id["z_ext_obo"]["status"] == "missing_file"


def test_run_manifest_reference_and_byte_stable_serialization(tmp_path: Path) -> None:
    repo_root, manifest_path = _write_synthetic_manifest(tmp_path)
    report = verify_manifest(manifest_path, repo_root=repo_root)
    run_record = build_run_manifest_record(
        verification_report=report,
        statistical_seed=20261201,
        prng="PCG64",
        pythonhashseed="0",
    )
    assert run_record["external_inputs_manifest_sha256"] == report["manifest_sha256"]
    assert run_record["verified_input_count"] == 3

    s1 = serialize_canonical_json(run_record)
    s2 = serialize_canonical_json(dict(reversed(list(run_record.items()))))
    assert s1 == s2
    assert s1.endswith("\n")
    assert _sha256_bytes(s1.encode("utf-8")) == _sha256_bytes(s2.encode("utf-8"))
