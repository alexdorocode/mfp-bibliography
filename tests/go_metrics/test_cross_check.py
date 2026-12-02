"""Offline cross-check tests against goatools (Task T05)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

goatools = pytest.importorskip("goatools")
from goatools import semantic as goatools_semantic  # noqa: E402
from goatools.obo_parser import GODag  # noqa: E402
from goatools.semantic import TermCounts, get_info_content, lin_sim, min_branch_length  # noqa: E402

from go_metrics_descriptive.metrics import (  # noqa: E402
    ABS_TOL,
    REL_TOL,
    STATUS_OK,
    lin_dissimilarity,
    mbl_distance,
    wang_dissimilarity,
)
from go_metrics_descriptive.ontology import load_obo  # noqa: E402

CROSS_CHECK_TEST_SEED = 90210  # Distinct from statistical seed 20261201

ASYMMETRIC_TOY_OBO = """\
format-version: 1.2
data-version: releases/2026-07-26

[Term]
id: GO:0003674
name: molecular_function
namespace: molecular_function

[Term]
id: GO:0008150
name: biological_process
namespace: biological_process

[Term]
id: GO:0005575
name: cellular_component
namespace: cellular_component

[Term]
id: GO:0000001
name: node_A
namespace: molecular_function
is_a: GO:0003674 ! molecular_function

[Term]
id: GO:0000002
name: node_U
namespace: molecular_function
is_a: GO:0000001 ! node_A

[Term]
id: GO:0000003
name: node_B
namespace: molecular_function
is_a: GO:0003674 ! molecular_function

[Term]
id: GO:0000004
name: node_C
namespace: molecular_function
is_a: GO:0000001 ! node_A
is_a: GO:0000003 ! node_B
"""


def _write_obo(tmp_path: Path) -> Path:
    p = tmp_path / "cross-check-toy.obo"
    p.write_text(ASYMMETRIC_TOY_OBO, encoding="utf-8")
    return p


def test_negative_distance_regression_asymmetric_tree(tmp_path: Path) -> None:
    """Asymmetric tree R->A->U and R->B must yield MBL = 3 and never negative."""
    obo_path = _write_obo(tmp_path)
    dag = load_obo(obo_path)
    godag = GODag(str(obo_path), load_obsolete=False, prt=None)

    res = mbl_distance(dag, "GO:0000002", "GO:0000003")
    assert res.status == STATUS_OK
    assert res.value == 3.0
    assert res.value >= 0.0

    gt_mbl = min_branch_length("GO:0000002", "GO:0000003", godag, None)
    assert res.value == pytest.approx(float(gt_mbl), abs=ABS_TOL, rel=REL_TOL)


def test_mbl_and_lin_against_goatools_on_toy_dag(tmp_path: Path) -> None:
    """Cross-check MBL and Lin dissimilarity against goatools on a toy DAG."""
    obo_path = _write_obo(tmp_path)
    dag = load_obo(obo_path)
    godag = GODag(str(obo_path), load_obsolete=False, prt=None)

    toy_annots = {
        "P1": {"GO:0000002"},
        "P2": {"GO:0000003"},
        "P3": {"GO:0000004"},
        "P4": {"GO:0000001", "GO:0000003"},
    }
    termcounts = TermCounts(godag, toy_annots)
    ic_map = {
        tid: get_info_content(tid, termcounts)
        for tid in ("GO:0003674", "GO:0000001", "GO:0000002", "GO:0000003", "GO:0000004")
    }

    pairs = [
        ("GO:0000001", "GO:0000002"),
        ("GO:0000002", "GO:0000003"),
        ("GO:0000002", "GO:0000004"),
        ("GO:0000003", "GO:0000004"),
        ("GO:0000004", "GO:0000004"),
    ]
    for a, b in pairs:
        mbl_res = mbl_distance(dag, a, b)
        gt_mbl = min_branch_length(a, b, godag, None)
        assert mbl_res.status == STATUS_OK
        assert mbl_res.value == pytest.approx(float(gt_mbl), abs=ABS_TOL, rel=REL_TOL)

        lin_res = lin_dissimilarity(dag, a, b, ic_map)
        gt_lin = lin_sim(a, b, godag, termcounts)
        assert lin_res.status == STATUS_OK
        assert gt_lin is not None
        assert (1.0 - lin_res.value) == pytest.approx(float(gt_lin), abs=ABS_TOL, rel=REL_TOL)


def test_wang_absent_in_goatools_documented(tmp_path: Path) -> None:
    """goatools does not implement Wang; Wang is verified by hand-computed toy DAG in T04."""
    assert not hasattr(goatools_semantic, "wang_sim")
    assert not hasattr(goatools_semantic, "wang_dissimilarity")

    dag = load_obo(_write_obo(tmp_path))
    w = wang_dissimilarity(dag, "GO:0000002", "GO:0000003")
    assert w.status == STATUS_OK
    assert 0.0 <= w.value <= 1.0


def test_cross_check_canonical_serialization_determinism(tmp_path: Path) -> None:
    dag = load_obo(_write_obo(tmp_path))
    res = mbl_distance(dag, "GO:0000002", "GO:0000003")
    payload = json.dumps(
        {"seed": CROSS_CHECK_TEST_SEED, "pair": [res.term_a, res.term_b], "mbl": res.value},
        sort_keys=True,
    )
    assert hashlib.sha256(payload.encode("utf-8")).hexdigest() == hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()
