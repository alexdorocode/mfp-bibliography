"""Synthetic offline unit tests for go_metrics_descriptive.ontology (Task T02)."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from go_metrics_descriptive.ontology import (
    ROOT_GO_IDS,
    OntologyError,
    load_obo,
    resolve_terms,
    serialize_ontology_summary,
)

TOY_OBO = """\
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
name: child_mf_1
namespace: molecular_function
is_a: GO:0003674 ! molecular_function

[Term]
id: GO:0000002
name: child_mf_2
namespace: molecular_function
alt_id: GO:0099901
is_a: GO:0000001 ! child_mf_1

[Term]
id: GO:0000003
name: diamond_mf_3
namespace: molecular_function
is_a: GO:0000001 ! child_mf_1
is_a: GO:0000002 ! child_mf_2

[Term]
id: GO:0000010
name: child_bp_1
namespace: biological_process
is_a: GO:0008150 ! biological_process

[Term]
id: GO:0099902
name: obsolete_with_replacement
namespace: molecular_function
is_obsolete: true
replaced_by: GO:0000001

[Term]
id: GO:0099903
name: obsolete_without_replacement
namespace: molecular_function
is_obsolete: true
consider: GO:0000001

[Term]
id: GO:0099904
name: obsolete_with_multiple_replacements
namespace: molecular_function
is_obsolete: true
replaced_by: GO:0000001
replaced_by: GO:0000010

[Term]
id: GO:0099905
name: obsolete_chained_replacement
namespace: molecular_function
is_obsolete: true
replaced_by: GO:0099902

[Term]
id: GO:0099906
name: obsolete_absent_replacement
namespace: molecular_function
is_obsolete: true
replaced_by: GO:9999998

[Typedef]
id: part_of
name: part of
"""


def _write_toy_obo(tmp_path: Path, text: str = TOY_OBO) -> Path:
    obo_path = tmp_path / "toy-go.obo"
    obo_path.write_text(text, encoding="utf-8")
    return obo_path


def test_load_obo_counts_and_missing_file(tmp_path: Path) -> None:
    with pytest.raises(OntologyError, match="Unable to read OBO"):
        load_obo(tmp_path / "missing.obo")

    dag = load_obo(_write_toy_obo(tmp_path))
    assert dag.data_version == "releases/2026-07-26"
    assert len(dag.terms) == 12
    assert dag.alt_id_map == {"GO:0099901": "GO:0000002"}
    assert len(dag.obsolete_with_replacement) == 3
    assert len(dag.obsolete_ambiguous_replacement) == 1
    assert len(dag.obsolete_without_replacement) == 1


def test_resolve_alt_id_obsolete_and_absent(tmp_path: Path) -> None:
    dag = load_obo(_write_toy_obo(tmp_path))

    # Current term
    r_cur = dag.resolve_term("GO:0000001")
    assert r_cur.resolved_id == "GO:0000001"
    assert r_cur.status == "current"
    assert r_cur.aspect == "MF"

    # alt_id resolves to canonical term
    r_alt = dag.resolve_term("GO:0099901")
    assert r_alt.resolved_id == "GO:0000002"
    assert r_alt.status == "alt_id"
    assert r_alt.aspect == "MF"

    # Obsolete with replaced_by resolves to replacement
    r_rep = dag.resolve_term("GO:0099902")
    assert r_rep.resolved_id == "GO:0000001"
    assert r_rep.status == "obsolete_replaced"
    assert r_rep.aspect == "MF"

    # Obsolete without replaced_by (even with consider) is NOT remapped
    r_unrep = dag.resolve_term("GO:0099903")
    assert r_unrep.resolved_id is None
    assert r_unrep.status == "obsolete_unreplaced"

    # Absent term
    r_abs = dag.resolve_term("GO:9999999")
    assert r_abs.resolved_id is None
    assert r_abs.status == "absent"
    assert r_abs.aspect is None


def test_aspect_comes_only_from_namespace_and_roots_excluded(tmp_path: Path) -> None:
    dag = load_obo(_write_toy_obo(tmp_path))
    res = resolve_terms(
        dag,
        ["GO:0003674", "GO:0008150", "GO:0000001", "GO:0099901", "GO:0099902", "GO:0099903", "GO:9999999"],
        exclude_roots=True,
    )
    assert res["kept_by_aspect"] == {
        "BP": [],
        "CC": [],
        "MF": ["GO:0000001", "GO:0000002"],
    }
    assert res["counts"] == {
        "absent": 1,
        "alt_id": 1,
        "current": 1,
        "obsolete_ambiguous_replacement": 0,
        "obsolete_replaced": 1,
        "obsolete_unreplaced": 1,
        "roots_excluded": 2,
    }
    assert ROOT_GO_IDS == frozenset({"GO:0003674", "GO:0008150", "GO:0005575"})


def test_depth_and_ancestors_in_dag(tmp_path: Path) -> None:
    dag = load_obo(_write_toy_obo(tmp_path))
    assert dag.depth("GO:0003674") == 0
    assert dag.depth("GO:0000001") == 1
    assert dag.depth("GO:0000002") == 2
    # Diamond node: shortest path to root is 2 (via GO:0000001), longest is 3 (via GO:0000002)
    assert dag.depth("GO:0000003") == 2
    assert dag.ancestors("GO:0000003") == frozenset({"GO:0000001", "GO:0000002", "GO:0003674"})
    assert dag.ancestors("GO:0003674") == frozenset()


def test_byte_stable_summary_serialization(tmp_path: Path) -> None:
    dag = load_obo(_write_toy_obo(tmp_path))
    s1 = serialize_ontology_summary(dag)
    s2 = serialize_ontology_summary(dag)
    assert s1 == s2
    assert s1.endswith("\n")
    assert hashlib.sha256(s1.encode("utf-8")).hexdigest() == hashlib.sha256(s2.encode("utf-8")).hexdigest()


def test_ambiguous_chained_absent_and_consider_replacements(tmp_path: Path) -> None:
    dag = load_obo(_write_toy_obo(tmp_path))

    # (i) >= 2 replaced_by -> obsolete_ambiguous_replacement, never resolved to first
    r_amb = dag.resolve_term("GO:0099904")
    assert r_amb.resolved_id is None
    assert r_amb.status == "obsolete_ambiguous_replacement"
    assert r_amb.aspect is None

    # (ii) replacement pointing to obsolete (chain) or absent id -> unresolved
    r_chain = dag.resolve_term("GO:0099905")
    assert r_chain.resolved_id is None
    assert r_chain.status == "obsolete_unreplaced"

    r_abs_rep = dag.resolve_term("GO:0099906")
    assert r_abs_rep.resolved_id is None
    assert r_abs_rep.status == "obsolete_unreplaced"

    # (iii) consider is never used to remap; ambiguous is excluded and counted
    res = resolve_terms(
        dag,
        ["GO:0000001", "GO:0099903", "GO:0099904", "GO:0099905", "GO:0099906"],
        exclude_roots=True,
    )
    assert res["kept_by_aspect"] == {"BP": [], "CC": [], "MF": ["GO:0000001"]}
    assert res["counts"]["current"] == 1
    assert res["counts"]["obsolete_ambiguous_replacement"] == 1
    assert res["counts"]["obsolete_unreplaced"] == 3
