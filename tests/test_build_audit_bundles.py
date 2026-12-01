from __future__ import annotations

import hashlib
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _normalized_report_hash(p: Path) -> str:
    lines = [
        ln for ln in p.read_text(encoding="utf-8").splitlines()
        if not ln.startswith("Generated: ")
    ]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def _run_builder(script_rel: str, out_dir: Path) -> None:
    res = subprocess.run(
        [sys.executable, str(REPO_ROOT / script_rel), "--out", str(out_dir)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert out_dir.is_dir(), res.stdout


def test_governance_bundle_deterministic_and_verbatim(tmp_path: Path) -> None:
    script = "scripts/build_audit_bundles/build_governance_bundle.py"
    d1 = tmp_path / "r1" / "bundle"
    d2 = tmp_path / "r2" / "bundle"

    _run_builder(script, d1)
    time.sleep(0.02)
    _run_builder(script, d2)

    assert (d1 / "REPORT.md").is_file()
    assert (d1 / "inventory.md").is_file()
    assert (d1 / "status_map.md").is_file()

    copied = [p for p in d1.iterdir() if "__" in p.name or p.name == "AGENTS.md"]
    assert len(copied) == 15
    for cp in copied:
        orig = REPO_ROOT / cp.name.replace("__", "/")
        assert orig.is_file()
        assert _sha256(cp) == _sha256(orig)

    for p1 in sorted(d1.iterdir()):
        p2 = d2 / p1.name
        assert p2.is_file()
        if p1.name == "REPORT.md":
            assert _normalized_report_hash(p1) == _normalized_report_hash(p2)
        else:
            assert _sha256(p1) == _sha256(p2)


def test_data_quickgo_bundle_deterministic_and_verbatim(tmp_path: Path) -> None:
    script = "scripts/build_audit_bundles/build_data_quickgo_bundle.py"
    d1 = tmp_path / "r1" / "bundle"
    d2 = tmp_path / "r2" / "bundle"

    _run_builder(script, d1)
    time.sleep(0.02)
    _run_builder(script, d2)

    assert (d1 / "REPORT.md").is_file()
    assert (d1 / "inventory.md").is_file()
    assert (d1 / "verbatim_manifest.json").is_file()

    copied = [p for p in d1.iterdir() if "__" in p.name]
    assert len(copied) == 9
    for cp in copied:
        orig = REPO_ROOT / cp.name.replace("__", "/")
        assert orig.is_file()
        assert _sha256(cp) == _sha256(orig)

    for p1 in sorted(d1.iterdir()):
        p2 = d2 / p1.name
        assert p2.is_file()
        if p1.name == "REPORT.md":
            assert _normalized_report_hash(p1) == _normalized_report_hash(p2)
        else:
            assert _sha256(p1) == _sha256(p2)
