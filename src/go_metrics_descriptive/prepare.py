"""Term preparation, evidence partitioning, and Track F source selection."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import json
from typing import Any, Iterable

from go_metrics_descriptive.ontology import NAMESPACE_TO_ASPECT, ROOT_GO_IDS, OntologyDAG

SRC_MULTITASK = "SRC_MULTITASKPROTDB_II"
SRC_PLANTMP = "SRC_PLANTMP"
SRC_MOONPROT = "SRC_MOONPROT"

EXP_CLASSIC_CODES: frozenset[str] = frozenset({"EXP", "IDA", "IPI", "IMP", "IGI", "IEP"})
EXP_HIGH_CODES: frozenset[str] = EXP_CLASSIC_CODES | frozenset(
    {"HTP", "HDA", "HMP", "HGI", "HEP"}
)
NON_EXP_ELIGIBLE_CODES: frozenset[str] = frozenset(
    {
        "ISS",
        "ISO",
        "ISA",
        "ISM",
        "IGC",
        "IBA",
        "IBD",
        "IKR",
        "IRD",
        "RCA",
        "TAS",
        "NAS",
        "IC",
        "IEA",
    }
)
ALL_ELIGIBLE_CODES: frozenset[str] = EXP_HIGH_CODES | NON_EXP_ELIGIBLE_CODES

EVIDENCE_PARTITION_ALIASES: dict[str, str] = {
    "EXP_CLASSIC": "EXP_CLASSIC",
    "EXP_CONVENTIONAL": "EXP_CLASSIC",
    "EXP_HIGH": "EXP_HIGH",
    "EXP_EXTENDED": "EXP_HIGH",
    "ALL_ELIGIBLE": "ALL_ELIGIBLE",
    "ALL": "ALL_ELIGIBLE",
}


@dataclass(frozen=True)
class PreparedAnnotationInput:
    """Normalized annotation input row prior to ontology and qualifier preparation."""

    protein_key: str
    source_id: str
    role: str | None
    raw_go_id: str
    declared_aspect: str | None = None
    evidence_code: str | None = None
    relation_raw: str | None = None


def is_negated_relation(relation_raw: str | None) -> bool:
    """Return True if GAF column 4 contains the ``NOT`` qualifier token."""
    if not relation_raw:
        return False
    tokens = {tok.strip() for tok in relation_raw.split("|") if tok.strip()}
    return "NOT" in tokens


def classify_evidence_code(evidence_code: str | None) -> tuple[str, frozenset[str]]:
    """Classify an evidence code into ``(category, nested_partitions)``."""
    if evidence_code is None or not evidence_code.strip():
        return "UNASSESSED", frozenset()
    code = evidence_code.strip()
    if code == "ND":
        return "ND_EXCLUDED", frozenset()
    if code in EXP_CLASSIC_CODES:
        return "EXP_CLASSIC", frozenset({"ALL_ELIGIBLE", "EXP_CLASSIC", "EXP_HIGH"})
    if code in EXP_HIGH_CODES:
        return "EXP_HIGH", frozenset({"ALL_ELIGIBLE", "EXP_HIGH"})
    if code in NON_EXP_ELIGIBLE_CODES:
        return "NON_EXP_ELIGIBLE", frozenset({"ALL_ELIGIBLE"})
    return "QUARANTINED", frozenset()


def select_track_f_source(has_multitask: bool, has_plantmp: bool) -> str | None:
    """Normative D2 source selection: catalog membership only, MT before PL, no fallback."""
    if has_multitask:
        return SRC_MULTITASK
    if has_plantmp:
        return SRC_PLANTMP
    return None


def _raw_term_aspect(dag: OntologyDAG, raw_go_id: str) -> str | None:
    term = dag.terms.get(raw_go_id)
    if term is not None:
        return NAMESPACE_TO_ASPECT.get(term.namespace)
    canonical = dag.alt_id_map.get(raw_go_id)
    if canonical is not None and canonical in dag.terms:
        return NAMESPACE_TO_ASPECT.get(dag.terms[canonical].namespace)
    return None


def prepare_annotations(
    dag: OntologyDAG,
    rows: Iterable[PreparedAnnotationInput],
    exclude_roots: bool = True,
) -> dict[str, Any]:
    """Resolve GO terms, filter NOT/ND/roots, and assign aspect strictly from OBO namespace."""
    status_counts = {
        "absent": 0,
        "alt_id": 0,
        "aspect_discrepancy": 0,
        "current": 0,
        "nd_excluded": 0,
        "not_excluded": 0,
        "obsolete_ambiguous_replacement": 0,
        "obsolete_replaced": 0,
        "obsolete_unreplaced": 0,
        "replacement_changed_namespace": 0,
        "roots_excluded": 0,
    }
    kept_rows: list[dict[str, Any]] = []

    for row in rows:
        if is_negated_relation(row.relation_raw):
            status_counts["not_excluded"] += 1
            continue

        ev_cat, ev_parts = classify_evidence_code(row.evidence_code)
        if ev_cat == "ND_EXCLUDED":
            status_counts["nd_excluded"] += 1
            continue

        res = dag.resolve_term(row.raw_go_id)
        if res.resolved_id is None or res.aspect is None:
            status_counts[res.status] += 1
            continue

        if res.status == "obsolete_replaced":
            raw_aspect = _raw_term_aspect(dag, row.raw_go_id)
            if raw_aspect is not None and raw_aspect != res.aspect:
                status_counts["replacement_changed_namespace"] += 1

        if row.declared_aspect in ("BP", "MF", "CC") and row.declared_aspect != res.aspect:
            status_counts["aspect_discrepancy"] += 1

        if exclude_roots and res.resolved_id in ROOT_GO_IDS:
            status_counts["roots_excluded"] += 1
            continue

        status_counts[res.status] += 1
        kept_rows.append(
            {
                "protein_key": row.protein_key,
                "source_id": row.source_id,
                "role": row.role,
                "raw_go_id": row.raw_go_id,
                "resolved_go_id": res.resolved_id,
                "aspect": res.aspect,
                "resolution_status": res.status,
                "evidence_category": ev_cat,
                "evidence_partitions": sorted(ev_parts),
            }
        )

    kept_rows.sort(
        key=lambda r: (
            r["protein_key"],
            r["source_id"],
            r["role"] or "",
            r["aspect"],
            r["resolved_go_id"],
            r["raw_go_id"],
        )
    )
    return {"kept_rows": kept_rows, "status_counts": status_counts}


def prepare_track_f_proteins(
    dag: OntologyDAG,
    rows: Iterable[PreparedAnnotationInput],
    catalog_membership: dict[str, set[str]],
    sensitivity_plantmp_for_shared: bool = False,
) -> dict[str, Any]:
    """Prepare Track F two-function term sets per protein under normative D2 precedence."""
    shared_mt_pl = sorted(
        p
        for p, srcs in catalog_membership.items()
        if SRC_MULTITASK in srcs and SRC_PLANTMP in srcs
    )

    selected_source_by_protein: dict[str, str] = {}
    for protein_key in sorted(catalog_membership):
        srcs = catalog_membership[protein_key]
        if sensitivity_plantmp_for_shared:
            if SRC_MULTITASK in srcs and SRC_PLANTMP in srcs:
                selected_source_by_protein[protein_key] = SRC_PLANTMP
            continue
        chosen = select_track_f_source(
            has_multitask=SRC_MULTITASK in srcs,
            has_plantmp=SRC_PLANTMP in srcs,
        )
        if chosen is not None:
            selected_source_by_protein[protein_key] = chosen

    filtered_rows = [
        row
        for row in rows
        if selected_source_by_protein.get(row.protein_key) == row.source_id
        and row.role in ("canonical", "moonlighting")
    ]
    prepared = prepare_annotations(dag, filtered_rows, exclude_roots=True)

    by_prot_aspect_role: dict[str, dict[str, dict[str, set[str]]]] = defaultdict(
        lambda: defaultdict(lambda: {"canonical": set(), "moonlighting": set()})
    )
    for rec in prepared["kept_rows"]:
        by_prot_aspect_role[rec["protein_key"]][rec["aspect"]][rec["role"]].add(
            rec["resolved_go_id"]
        )

    two_fn_by_aspect: dict[str, list[str]] = {"BP": [], "CC": [], "MF": []}
    for aspect in ("BP", "CC", "MF"):
        eligible = [
            p
            for p, aspects in by_prot_aspect_role.items()
            if aspects[aspect]["canonical"] and aspects[aspect]["moonlighting"]
        ]
        two_fn_by_aspect[aspect] = sorted(eligible)

    return {
        "mode": "sensitivity_plantmp_shared" if sensitivity_plantmp_for_shared else "primary_d2",
        "selected_source_by_protein": selected_source_by_protein,
        "shared_mt_pl_proteins": shared_mt_pl,
        "status_counts": prepared["status_counts"],
        "two_function_proteins_by_aspect": two_fn_by_aspect,
        "term_sets_by_protein": {
            p: {
                asp: {role: sorted(terms) for role, terms in sorted(roles.items())}
                for asp, roles in sorted(aspects.items())
            }
            for p, aspects in sorted(by_prot_aspect_role.items())
        },
    }


def serialize_prepared_summary(prepared_result: dict[str, Any]) -> str:
    """Serialize Track F preparation summary deterministically to canonical JSON."""
    payload = {
        "mode": prepared_result["mode"],
        "shared_mt_pl_count": len(prepared_result["shared_mt_pl_proteins"]),
        "selected_protein_count": len(prepared_result["selected_source_by_protein"]),
        "status_counts": prepared_result["status_counts"],
        "two_function_counts_by_aspect": {
            asp: len(pids)
            for asp, pids in sorted(prepared_result["two_function_proteins_by_aspect"].items())
        },
    }
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
