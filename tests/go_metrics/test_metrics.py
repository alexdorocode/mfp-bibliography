"""TDD unit tests for GO semantic metrics (MBL, Wang, Lin) and invariants."""

from __future__ import annotations

import ast
import math
import os
from pathlib import Path
import subprocess
import sys

import pytest

from go_metrics_descriptive.metrics import (
    ABS_TOL,
    REL_TOL,
    STATUS_INSUFFICIENT_TERMS,
    STATUS_INVALID_OUTPUT,
    STATUS_OK,
    STATUS_PARTIAL_COVERAGE,
    STATUS_UNCOVERED_TERM,
    STATUS_ZERO_IC_DENOMINATOR,
    WANG_IS_A_WEIGHT,
    aggregate_between_sets,
    aggregate_within_set,
    lin_dissimilarity,
    mbl_distance,
    wang_contributions,
    wang_dissimilarity,
)
from go_metrics_descriptive.ontology import OntologyDAG, TermRecord

ROOT_BP = "GO:0008150"


def _make_term(
    go_id: str,
    is_a: tuple[str, ...] = (),
    namespace: str = "biological_process",
) -> TermRecord:
    return TermRecord(
        go_id=go_id,
        name=go_id,
        namespace=namespace,
        is_a=is_a,
        alt_ids=(),
        is_obsolete=False,
        replaced_by=(),
        consider=(),
    )


def _asymmetric_tree_dag() -> OntologyDAG:
    """R -> A -> U (depths 0, 1, 2) and R -> B (depth 1)."""
    terms = {
        ROOT_BP: _make_term(ROOT_BP),
        "GO:0000001": _make_term("GO:0000001", (ROOT_BP,)),  # A
        "GO:0000002": _make_term("GO:0000002", ("GO:0000001",)),  # U
        "GO:0000003": _make_term("GO:0000003", (ROOT_BP,)),  # B
    }
    return OntologyDAG(data_version="toy", terms=terms, alt_id_map={})


def _diamond_dag() -> OntologyDAG:
    """Diamond + shortcut DAG to test Wang max-path and Lin MICA vs DCA.

    Edges (child -> parent):
      A -> R, B -> R
      C -> A, C -> B
      D -> C, D -> R (shortcut gives D shortest-path depth 1, while C has depth 2)
      E -> C
    """
    terms = {
        ROOT_BP: _make_term(ROOT_BP),
        "GO:0000010": _make_term("GO:0000010", (ROOT_BP,)),  # A
        "GO:0000011": _make_term("GO:0000011", (ROOT_BP,)),  # B
        "GO:0000012": _make_term("GO:0000012", ("GO:0000010", "GO:0000011")),  # C
        "GO:0000013": _make_term("GO:0000013", ("GO:0000012", ROOT_BP)),  # D
        "GO:0000014": _make_term("GO:0000014", ("GO:0000012",)),  # E
    }
    return OntologyDAG(data_version="toy-diamond", terms=terms, alt_id_map={})


def test_mbl_asymmetric_tree_hand_computed() -> None:
    dag = _asymmetric_tree_dag()
    res = mbl_distance(dag, "GO:0000002", "GO:0000003")  # U (h=2), B (h=1), DCA=R (h=0)
    assert res.status == STATUS_OK
    assert res.value == pytest.approx(3.0, abs=ABS_TOL, rel=REL_TOL)


def test_mbl_negative_distance_returns_invalid_output() -> None:
    class _CorruptDepthDAG(OntologyDAG):
        def depth(self, go_id: str) -> int:
            # Force h(A)=1, h(B)=2 with common ancestor C having h(C)=2 -> 1+2-4 = -1
            return {"GO:0000001": 1, "GO:0000002": 2, ROOT_BP: 2}[go_id]

    terms = {
        ROOT_BP: _make_term(ROOT_BP),
        "GO:0000001": _make_term("GO:0000001", (ROOT_BP,)),
        "GO:0000002": _make_term("GO:0000002", (ROOT_BP,)),
    }
    dag = _CorruptDepthDAG(data_version="corrupt", terms=terms, alt_id_map={})
    res = mbl_distance(dag, "GO:0000001", "GO:0000002")
    assert res.status == STATUS_INVALID_OUTPUT
    assert res.value is None


def test_identity_and_root_properties() -> None:
    dag = _asymmetric_tree_dag()
    ic_map = {
        ROOT_BP: 0.0,
        "GO:0000001": -math.log(0.5),
        "GO:0000002": -math.log(0.25),
        "GO:0000003": -math.log(0.5),
    }

    for tid in ("GO:0000001", "GO:0000002", "GO:0000003"):
        assert mbl_distance(dag, tid, tid).value == pytest.approx(0.0, abs=ABS_TOL, rel=REL_TOL)
        assert wang_dissimilarity(dag, tid, tid).value == pytest.approx(0.0, abs=ABS_TOL, rel=REL_TOL)
        assert lin_dissimilarity(dag, tid, tid, ic_map).value == pytest.approx(0.0, abs=ABS_TOL, rel=REL_TOL)

    # Root pairing
    u = "GO:0000002"
    assert mbl_distance(dag, u, ROOT_BP).value == pytest.approx(2.0, abs=ABS_TOL, rel=REL_TOL)
    w_root = wang_dissimilarity(dag, u, ROOT_BP)
    assert w_root.status == STATUS_OK
    assert 0.0 < w_root.value <= 1.0
    l_root = lin_dissimilarity(dag, u, ROOT_BP, ic_map)
    assert l_root.status == STATUS_OK
    assert l_root.value == pytest.approx(1.0, abs=ABS_TOL, rel=REL_TOL)


def test_wang_max_path_contribution_and_hand_computed_values() -> None:
    dag = _diamond_dag()
    assert WANG_IS_A_WEIGHT == 0.8

    # For D: D->C (0.8), D->R (0.8 via shortcut, vs 0.8*0.8*0.8=0.512 via C->A/B->R)
    # S_D(D)=1.0, S_D(C)=0.8, S_D(A)=0.64, S_D(B)=0.64, S_D(R)=0.8 (max path D->R!)
    contrib_d = wang_contributions(dag, "GO:0000013")
    assert contrib_d["GO:0000013"] == pytest.approx(1.0, abs=ABS_TOL, rel=REL_TOL)
    assert contrib_d["GO:0000012"] == pytest.approx(0.8, abs=ABS_TOL, rel=REL_TOL)
    assert contrib_d["GO:0000010"] == pytest.approx(0.64, abs=ABS_TOL, rel=REL_TOL)
    assert contrib_d["GO:0000011"] == pytest.approx(0.64, abs=ABS_TOL, rel=REL_TOL)
    assert contrib_d[ROOT_BP] == pytest.approx(0.8, abs=ABS_TOL, rel=REL_TOL)

    # Asymmetric tree: U (R->A->U) and B (R->B)
    tdag = _asymmetric_tree_dag()
    # S_U: U=1.0, A=0.8, R=0.64 -> SV(U)=2.44
    # S_B: B=1.0, R=0.8 -> SV(B)=1.80
    # Shared: R -> (0.64 + 0.8) = 1.44; W = 1.44 / (2.44 + 1.80) = 1.44 / 4.24
    expected_dw = 1.0 - (1.44 / 4.24)
    res = wang_dissimilarity(tdag, "GO:0000002", "GO:0000003")
    assert res.status == STATUS_OK
    assert 0.0 <= res.value <= 1.0
    assert res.value == pytest.approx(expected_dw, abs=ABS_TOL, rel=REL_TOL)


def test_lin_uses_mica_not_dca_and_handles_zero_and_uncovered() -> None:
    # Diamond where C (depth 2) has lower IC than A (depth 1): MICA must be A, not C (DCA).
    dag = _diamond_dag()
    # Add two children of D and E? Actually D and E share {C, A, B, R}.
    # Depth(C)=2, Depth(A)=1, Depth(B)=1, Depth(R)=0.
    # Make IC(A) = 2.5 nats > IC(C) = 1.0 nats so MICA(D, E) = A (2.5), while DCA(D, E) = C (1.0).
    ic_map = {
        ROOT_BP: 0.0,
        "GO:0000010": 2.5,  # A (MICA)
        "GO:0000011": 0.5,  # B
        "GO:0000012": 1.0,  # C (DCA)
        "GO:0000013": 3.0,  # D
        "GO:0000014": 4.0,  # E
    }
    res = lin_dissimilarity(dag, "GO:0000013", "GO:0000014", ic_map)
    expected = 1.0 - (2.0 * 2.5) / (3.0 + 4.0)
    assert res.status == STATUS_OK
    assert res.value == pytest.approx(expected, abs=ABS_TOL, rel=REL_TOL)

    # Zero denominator
    zero_res = lin_dissimilarity(dag, ROOT_BP, ROOT_BP, ic_map)
    assert zero_res.status == STATUS_ZERO_IC_DENOMINATOR
    assert zero_res.value is None

    # Uncovered term: never imputed
    partial_ic = {k: v for k, v in ic_map.items() if k != "GO:0000014"}
    unc_res = lin_dissimilarity(dag, "GO:0000013", "GO:0000014", partial_ic)
    assert unc_res.status == STATUS_UNCOVERED_TERM
    assert unc_res.value is None


def test_aggregation_cardinality_partial_coverage_and_invariances() -> None:
    dag = _asymmetric_tree_dag()
    ic_map = {
        ROOT_BP: 0.0,
        "GO:0000001": -math.log(0.5),
        "GO:0000002": -math.log(0.25),
        # GO:0000003 intentionally omitted (uncovered)
    }

    # k < 2 -> INSUFFICIENT_TERMS
    for terms in ([], ["GO:0000001"]):
        res = aggregate_within_set(terms, lambda a, b: mbl_distance(dag, a, b))
        assert res.status == STATUS_INSUFFICIENT_TERMS
        assert res.value is None
        assert res.available_mean is None

    # Partial coverage: {A, U, B} where B is uncovered for Lin
    res_part = aggregate_within_set(
        ["GO:0000001", "GO:0000002", "GO:0000003"],
        lambda a, b: lin_dissimilarity(dag, a, b, ic_map),
    )
    d_au = lin_dissimilarity(dag, "GO:0000001", "GO:0000002", ic_map).value
    assert res_part.candidate_pairs == 3
    assert res_part.valid_pairs == 1
    assert res_part.value is None
    assert res_part.status == STATUS_PARTIAL_COVERAGE
    assert res_part.available_mean == pytest.approx(d_au, abs=ABS_TOL, rel=REL_TOL)

    # Symmetry, permutation invariance, duplicate invariance
    pair_ab = wang_dissimilarity(dag, "GO:0000002", "GO:0000003").value
    pair_ba = wang_dissimilarity(dag, "GO:0000003", "GO:0000002").value
    assert pair_ab == pytest.approx(pair_ba, abs=ABS_TOL, rel=REL_TOL)

    order1 = aggregate_within_set(
        ["GO:0000001", "GO:0000002", "GO:0000003"],
        lambda a, b: wang_dissimilarity(dag, a, b),
    )
    order2 = aggregate_within_set(
        ["GO:0000003", "GO:0000001", "GO:0000002", "GO:0000001"],
        lambda a, b: wang_dissimilarity(dag, a, b),
    )
    assert order1.status == STATUS_OK
    assert order1.candidate_pairs == order2.candidate_pairs == 3
    assert order1.value == pytest.approx(order2.value, abs=ABS_TOL, rel=REL_TOL)

    # Between-set aggregation
    bet = aggregate_between_sets(
        ["GO:0000002"],
        ["GO:0000003"],
        lambda a, b: mbl_distance(dag, a, b),
    )
    assert bet.status == STATUS_OK
    assert bet.value == pytest.approx(3.0, abs=ABS_TOL, rel=REL_TOL)


def test_determinism_under_pythonhashseed_0_and_42() -> None:
    code = (
        "from go_metrics_descriptive.ontology import OntologyDAG, TermRecord\n"
        "from go_metrics_descriptive.metrics import aggregate_within_set, wang_dissimilarity\n"
        "r='GO:0008150'; a='GO:0000001'; u='GO:0000002'; b='GO:0000003'\n"
        "mk=lambda g,p=(): TermRecord(g,g,'biological_process',p,(),False,(),())\n"
        "dag=OntologyDAG('t',{r:mk(r),a:mk(a,(r,)),u:mk(u,(a,)),b:mk(b,(r,))},{})\n"
        "res=aggregate_within_set([u,b,a], lambda x,y: wang_dissimilarity(dag,x,y))\n"
        "print(f'{res.value:.15f}|{res.status}|{res.candidate_pairs}|{res.valid_pairs}')\n"
    )
    outputs = []
    for seed in ("0", "42"):
        env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONPATH="src")
        proc = subprocess.run(
            [sys.executable, "-c", code],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        outputs.append(proc.stdout.strip())
    assert outputs[0] == outputs[1]


def test_metrics_module_ast_isolation() -> None:
    metrics_path = Path("src/go_metrics_descriptive/metrics.py")
    tree = ast.parse(metrics_path.read_text(encoding="utf-8"))
    forbidden_roots = {
        "mfp_bibliography",
        "CBBIO",
        "pandas",
        "statsmodels",
        "urllib",
        "requests",
        "http",
        "sqlite3",
        "psycopg2",
        "pymysql",
    }
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    assert imported.isdisjoint(forbidden_roots), f"Forbidden imports: {imported & forbidden_roots}"
