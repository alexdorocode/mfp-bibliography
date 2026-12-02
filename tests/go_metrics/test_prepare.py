"""Synthetic offline unit tests for go_metrics_descriptive.prepare (Task T03)."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from go_metrics_descriptive.ontology import load_obo
from go_metrics_descriptive.prepare import (
    EVIDENCE_PARTITION_ALIASES,
    PreparedAnnotationInput,
    classify_evidence_code,
    is_negated_relation,
    prepare_annotations,
    prepare_track_f_proteins,
    select_track_f_source,
    serialize_prepared_summary,
)

PREPARE_TOY_OBO = """\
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
name: mf_term_1
namespace: molecular_function
is_a: GO:0003674 ! molecular_function

[Term]
id: GO:0000002
name: mf_term_2
namespace: molecular_function
alt_id: GO:0099901
is_a: GO:0000001 ! mf_term_1

[Term]
id: GO:0000010
name: bp_term_1
namespace: biological_process
is_a: GO:0008150 ! biological_process

[Term]
id: GO:0099902
name: obs_replaced_same_ns
namespace: molecular_function
is_obsolete: true
replaced_by: GO:0000001

[Term]
id: GO:0099903
name: obs_unreplaced
namespace: molecular_function
is_obsolete: true
consider: GO:0000001

[Term]
id: GO:0099904
name: obs_ambiguous
namespace: molecular_function
is_obsolete: true
replaced_by: GO:0000001
replaced_by: GO:0000010

[Term]
id: GO:0099907
name: obs_cross_ns_bp_to_mf
namespace: biological_process
is_obsolete: true
replaced_by: GO:0000001
"""


def _load_toy_dag(tmp_path: Path):
    obo_path = tmp_path / "prepare-toy.obo"
    obo_path.write_text(PREPARE_TOY_OBO, encoding="utf-8")
    return load_obo(obo_path)


def test_evidence_partitions_and_nd_not_handling() -> None:
    cat, parts = classify_evidence_code("IDA")
    assert cat == "EXP_CLASSIC"
    assert parts == frozenset({"ALL_ELIGIBLE", "EXP_CLASSIC", "EXP_HIGH"})

    cat_htp, parts_htp = classify_evidence_code("HTP")
    assert cat_htp == "EXP_HIGH"
    assert parts_htp == frozenset({"ALL_ELIGIBLE", "EXP_HIGH"})

    cat_iea, parts_iea = classify_evidence_code("IEA")
    assert cat_iea == "NON_EXP_ELIGIBLE"
    assert parts_iea == frozenset({"ALL_ELIGIBLE"})

    cat_nd, parts_nd = classify_evidence_code("ND")
    assert cat_nd == "ND_EXCLUDED"
    assert parts_nd == frozenset()

    cat_none, parts_none = classify_evidence_code(None)
    assert cat_none == "UNASSESSED"
    assert parts_none == frozenset()

    assert EVIDENCE_PARTITION_ALIASES["EXP_CONVENTIONAL"] == "EXP_CLASSIC"
    assert EVIDENCE_PARTITION_ALIASES["EXP_EXTENDED"] == "EXP_HIGH"

    assert is_negated_relation("NOT") is True
    assert is_negated_relation("NOT|enables") is True
    assert is_negated_relation("contributes_to|NOT") is True
    assert is_negated_relation("enables") is False
    assert is_negated_relation(None) is False


def test_resolution_statuses_cross_namespace_replacement_roots_nd_and_not(tmp_path: Path) -> None:
    dag = _load_toy_dag(tmp_path)
    rows = [
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0000001", "MF", "IDA", "enables"),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0099901", "MF", "IDA", None),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0099907", "BP", "IDA", None),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0099902", "MF", "IDA", None),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0099903", "MF", "IDA", None),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0099904", "MF", "IDA", None),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:9999999", "MF", "IDA", None),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0003674", "MF", "IDA", None),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0000010", "BP", "ND", None),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0000010", "BP", "IDA", "NOT|involved_in"),
    ]
    res = prepare_annotations(dag, rows)
    counts = res["status_counts"]
    assert counts["current"] == 1
    assert counts["alt_id"] == 1
    assert counts["obsolete_replaced"] == 2
    assert counts["obsolete_unreplaced"] == 1
    assert counts["obsolete_ambiguous_replacement"] == 1
    assert counts["absent"] == 1
    assert counts["roots_excluded"] == 1
    assert counts["nd_excluded"] == 1
    assert counts["not_excluded"] == 1
    assert counts["replacement_changed_namespace"] == 1

    # GO:0099907 (declared BP, obsolete BP -> replaced_by GO:0000001 MF) must get MF aspect
    kept_mf = {r["resolved_go_id"] for r in res["kept_rows"] if r["aspect"] == "MF"}
    kept_bp = {r["resolved_go_id"] for r in res["kept_rows"] if r["aspect"] == "BP"}
    assert kept_mf == {"GO:0000001", "GO:0000002"}
    assert kept_bp == set()


def test_track_f_four_case_source_selection_and_sensitivity(tmp_path: Path) -> None:
    dag = _load_toy_dag(tmp_path)

    assert select_track_f_source(has_multitask=True, has_plantmp=False) == "SRC_MULTITASKPROTDB_II"
    assert select_track_f_source(has_multitask=False, has_plantmp=True) == "SRC_PLANTMP"
    assert select_track_f_source(has_multitask=True, has_plantmp=True) == "SRC_MULTITASKPROTDB_II"
    assert select_track_f_source(has_multitask=False, has_plantmp=False) is None

    membership = {
        "P_MT_ONLY": {"SRC_MULTITASKPROTDB_II"},
        "P_PL_ONLY": {"SRC_PLANTMP"},
        "P_BOTH": {"SRC_MULTITASKPROTDB_II", "SRC_PLANTMP"},
        "P_MT_SINGLE_FN": {"SRC_MULTITASKPROTDB_II", "SRC_PLANTMP"},
    }
    rows = [
        # Case 1: MT only, both functions in MF
        PreparedAnnotationInput("P_MT_ONLY", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0000001", None, None, None),
        PreparedAnnotationInput("P_MT_ONLY", "SRC_MULTITASKPROTDB_II", "moonlighting", "GO:0000002", None, None, None),
        # Case 2: PL only, both functions in MF
        PreparedAnnotationInput("P_PL_ONLY", "SRC_PLANTMP", "canonical", "GO:0000001", None, None, None),
        PreparedAnnotationInput("P_PL_ONLY", "SRC_PLANTMP", "moonlighting", "GO:0000002", None, None, None),
        # Case 3: Both sources; MT has both functions in MF, PL also has both
        PreparedAnnotationInput("P_BOTH", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0000001", None, None, None),
        PreparedAnnotationInput("P_BOTH", "SRC_MULTITASKPROTDB_II", "moonlighting", "GO:0000002", None, None, None),
        PreparedAnnotationInput("P_BOTH", "SRC_PLANTMP", "canonical", "GO:0000001", None, None, None),
        PreparedAnnotationInput("P_BOTH", "SRC_PLANTMP", "moonlighting", "GO:0000002", None, None, None),
        # Case 4: Both sources; MT has ONLY canonical (single function), PL has BOTH -> must NOT fall back to PL!
        PreparedAnnotationInput("P_MT_SINGLE_FN", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0000001", None, None, None),
        PreparedAnnotationInput("P_MT_SINGLE_FN", "SRC_PLANTMP", "canonical", "GO:0000001", None, None, None),
        PreparedAnnotationInput("P_MT_SINGLE_FN", "SRC_PLANTMP", "moonlighting", "GO:0000002", None, None, None),
    ]
    primary = prepare_track_f_proteins(dag, rows, membership, sensitivity_plantmp_for_shared=False)
    assert primary["two_function_proteins_by_aspect"]["MF"] == ["P_BOTH", "P_MT_ONLY", "P_PL_ONLY"]
    assert "P_MT_SINGLE_FN" not in primary["two_function_proteins_by_aspect"]["MF"]
    assert primary["selected_source_by_protein"]["P_MT_SINGLE_FN"] == "SRC_MULTITASKPROTDB_II"

    sensitivity = prepare_track_f_proteins(dag, rows, membership, sensitivity_plantmp_for_shared=True)
    assert sensitivity["shared_mt_pl_proteins"] == ["P_BOTH", "P_MT_SINGLE_FN"]
    assert sensitivity["two_function_proteins_by_aspect"]["MF"] == ["P_BOTH", "P_MT_SINGLE_FN"]


def test_prepare_byte_stable_serialization(tmp_path: Path) -> None:
    dag = _load_toy_dag(tmp_path)
    membership = {"P1": {"SRC_MULTITASKPROTDB_II"}}
    rows = [
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "canonical", "GO:0000001", None, None, None),
        PreparedAnnotationInput("P1", "SRC_MULTITASKPROTDB_II", "moonlighting", "GO:0000002", None, None, None),
    ]
    res = prepare_track_f_proteins(dag, rows, membership)
    s1 = serialize_prepared_summary(res)
    s2 = serialize_prepared_summary(res)
    assert s1 == s2
    assert hashlib.sha256(s1.encode("utf-8")).hexdigest() == hashlib.sha256(s2.encode("utf-8")).hexdigest()
