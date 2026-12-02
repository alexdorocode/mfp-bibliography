"""GO semantic metrics (MBL, Wang, Lin) and aggregation with null states."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Callable, Iterable, Mapping

from go_metrics_descriptive.ontology import OntologyDAG

WANG_IS_A_WEIGHT = 0.8
ABS_TOL = 1e-12
REL_TOL = 1e-9

STATUS_OK = "OK"
STATUS_INVALID_OUTPUT = "INVALID_OUTPUT"
STATUS_ZERO_IC_DENOMINATOR = "ZERO_IC_DENOMINATOR"
STATUS_UNCOVERED_TERM = "UNCOVERED_TERM"
STATUS_INSUFFICIENT_TERMS = "INSUFFICIENT_TERMS"
STATUS_PARTIAL_COVERAGE = "PARTIAL_COVERAGE"
STATUS_UNKNOWN_TERM = "UNKNOWN_TERM"
STATUS_NO_COMMON_ANCESTOR = "NO_COMMON_ANCESTOR"


@dataclass(frozen=True)
class PairMetricResult:
    """Outcome of a pairwise semantic metric evaluation."""

    term_a: str
    term_b: str
    value: float | None
    status: str


@dataclass(frozen=True)
class SetMetricResult:
    """Outcome of a term-set aggregation (within-set or between-sets)."""

    value: float | None
    available_mean: float | None
    status: str
    candidate_pairs: int
    valid_pairs: int


def _is_valid_current_term(dag: OntologyDAG, go_id: str) -> bool:
    term = dag.terms.get(go_id)
    return term is not None and not term.is_obsolete


def _clamp_unit_interval(val: float) -> float | None:
    if not math.isfinite(val):
        return None
    if val < -ABS_TOL or val > 1.0 + ABS_TOL:
        return None
    if val < 0.0:
        return 0.0
    if val > 1.0:
        return 1.0
    return val


def mbl_distance(dag: OntologyDAG, term_a: str, term_b: str) -> PairMetricResult:
    """Compute MBL structural distance using DCA depth on the is_a DAG."""
    if not (_is_valid_current_term(dag, term_a) and _is_valid_current_term(dag, term_b)):
        return PairMetricResult(term_a=term_a, term_b=term_b, value=None, status=STATUS_UNKNOWN_TERM)

    if term_a == term_b:
        return PairMetricResult(term_a=term_a, term_b=term_b, value=0.0, status=STATUS_OK)

    common = (dag.ancestors(term_a) | {term_a}) & (dag.ancestors(term_b) | {term_b})
    if not common:
        return PairMetricResult(
            term_a=term_a, term_b=term_b, value=None, status=STATUS_NO_COMMON_ANCESTOR
        )

    dca_depth = max(dag.depth(u) for u in common)
    dist = float(dag.depth(term_a) + dag.depth(term_b) - 2 * dca_depth)
    if dist < 0.0 or not math.isfinite(dist):
        return PairMetricResult(
            term_a=term_a, term_b=term_b, value=None, status=STATUS_INVALID_OUTPUT
        )
    return PairMetricResult(term_a=term_a, term_b=term_b, value=dist, status=STATUS_OK)


def wang_contributions(
    dag: OntologyDAG,
    term: str,
    w_is_a: float = WANG_IS_A_WEIGHT,
) -> dict[str, float]:
    """Compute Wang S_a(u) semantic contributions over the is_a ancestor sub-DAG."""
    if not _is_valid_current_term(dag, term):
        raise ValueError(f"Term '{term}' is unknown or obsolete.")

    nodes = dag.ancestors(term) | {term}
    children_in_subdag: dict[str, list[str]] = {u: [] for u in nodes}
    for v in nodes:
        t = dag.terms.get(v)
        if t is None:
            continue
        for parent in t.is_a:
            if parent in nodes:
                children_in_subdag[parent].append(v)

    memo: dict[str, float] = {term: 1.0}

    def _contrib(u: str) -> float:
        if u in memo:
            return memo[u]
        best = 0.0
        for child in children_in_subdag.get(u, ()):
            cand = w_is_a * _contrib(child)
            if cand > best:
                best = cand
        memo[u] = best
        return best

    for u in sorted(nodes):
        _contrib(u)
    return memo


def wang_dissimilarity(
    dag: OntologyDAG,
    term_a: str,
    term_b: str,
    w_is_a: float = WANG_IS_A_WEIGHT,
) -> PairMetricResult:
    """Compute Wang semantic dissimilarity (1 - W) in [0, 1] using is_a edges."""
    if not (_is_valid_current_term(dag, term_a) and _is_valid_current_term(dag, term_b)):
        return PairMetricResult(term_a=term_a, term_b=term_b, value=None, status=STATUS_UNKNOWN_TERM)

    if term_a == term_b:
        return PairMetricResult(term_a=term_a, term_b=term_b, value=0.0, status=STATUS_OK)

    sa = wang_contributions(dag, term_a, w_is_a=w_is_a)
    sb = wang_contributions(dag, term_b, w_is_a=w_is_a)
    sv_a = sum(sa.values())
    sv_b = sum(sb.values())
    denom = sv_a + sv_b
    if denom <= 0.0 or not math.isfinite(denom):
        return PairMetricResult(
            term_a=term_a, term_b=term_b, value=None, status=STATUS_INVALID_OUTPUT
        )

    shared = sum(sa[u] + sb[u] for u in (sa.keys() & sb.keys()))
    dissim = _clamp_unit_interval(1.0 - (shared / denom))
    if dissim is None:
        return PairMetricResult(
            term_a=term_a, term_b=term_b, value=None, status=STATUS_INVALID_OUTPUT
        )
    return PairMetricResult(term_a=term_a, term_b=term_b, value=dissim, status=STATUS_OK)


def lin_dissimilarity(
    dag: OntologyDAG,
    term_a: str,
    term_b: str,
    ic_map: Mapping[str, float],
) -> PairMetricResult:
    """Compute Lin semantic dissimilarity (1 - L) using MICA and IC in nats."""
    if not (_is_valid_current_term(dag, term_a) and _is_valid_current_term(dag, term_b)):
        return PairMetricResult(term_a=term_a, term_b=term_b, value=None, status=STATUS_UNKNOWN_TERM)

    ic_a = ic_map.get(term_a)
    ic_b = ic_map.get(term_b)
    if (
        ic_a is None
        or ic_b is None
        or not math.isfinite(ic_a)
        or not math.isfinite(ic_b)
        or ic_a < 0.0
        or ic_b < 0.0
    ):
        return PairMetricResult(
            term_a=term_a, term_b=term_b, value=None, status=STATUS_UNCOVERED_TERM
        )

    denom = ic_a + ic_b
    if denom <= 0.0:
        return PairMetricResult(
            term_a=term_a, term_b=term_b, value=None, status=STATUS_ZERO_IC_DENOMINATOR
        )

    if term_a == term_b:
        return PairMetricResult(term_a=term_a, term_b=term_b, value=0.0, status=STATUS_OK)

    common = (dag.ancestors(term_a) | {term_a}) & (dag.ancestors(term_b) | {term_b})
    if not common:
        return PairMetricResult(
            term_a=term_a, term_b=term_b, value=None, status=STATUS_NO_COMMON_ANCESTOR
        )

    covered_common = [
        ic_map[u]
        for u in common
        if u in ic_map and ic_map[u] is not None and math.isfinite(ic_map[u]) and ic_map[u] >= 0.0
    ]
    if not covered_common:
        return PairMetricResult(
            term_a=term_a, term_b=term_b, value=None, status=STATUS_UNCOVERED_TERM
        )

    ic_mica = max(covered_common)
    dissim = _clamp_unit_interval(1.0 - (2.0 * ic_mica / denom))
    if dissim is None:
        return PairMetricResult(
            term_a=term_a, term_b=term_b, value=None, status=STATUS_INVALID_OUTPUT
        )
    return PairMetricResult(term_a=term_a, term_b=term_b, value=dissim, status=STATUS_OK)


def _aggregate_pair_results(results: list[PairMetricResult]) -> SetMetricResult:
    n_cand = len(results)
    if n_cand == 0:
        return SetMetricResult(
            value=None,
            available_mean=None,
            status=STATUS_INSUFFICIENT_TERMS,
            candidate_pairs=0,
            valid_pairs=0,
        )

    valid_vals = [r.value for r in results if r.status == STATUS_OK and r.value is not None]
    n_valid = len(valid_vals)
    avail = (sum(valid_vals) / n_valid) if n_valid > 0 else None

    if n_valid == n_cand:
        return SetMetricResult(
            value=avail,
            available_mean=avail,
            status=STATUS_OK,
            candidate_pairs=n_cand,
            valid_pairs=n_valid,
        )

    if any(r.status == STATUS_INVALID_OUTPUT for r in results):
        status = STATUS_INVALID_OUTPUT
    elif n_valid > 0 or any(r.status == STATUS_UNCOVERED_TERM for r in results):
        status = STATUS_PARTIAL_COVERAGE
    else:
        status = results[0].status

    return SetMetricResult(
        value=None,
        available_mean=avail,
        status=status,
        candidate_pairs=n_cand,
        valid_pairs=n_valid,
    )


def aggregate_within_set(
    terms: Iterable[str],
    pair_fn: Callable[[str, str], PairMetricResult],
) -> SetMetricResult:
    """Aggregate pairwise metric over unique unordered pairs within a term set."""
    unique_terms = sorted(set(terms))
    if len(unique_terms) < 2:
        return SetMetricResult(
            value=None,
            available_mean=None,
            status=STATUS_INSUFFICIENT_TERMS,
            candidate_pairs=0,
            valid_pairs=0,
        )

    results = [
        pair_fn(unique_terms[i], unique_terms[j])
        for i in range(len(unique_terms))
        for j in range(i + 1, len(unique_terms))
    ]
    return _aggregate_pair_results(results)


def aggregate_between_sets(
    terms_a: Iterable[str],
    terms_b: Iterable[str],
    pair_fn: Callable[[str, str], PairMetricResult],
) -> SetMetricResult:
    """Aggregate pairwise metric over all (a, b) pairs between two term sets."""
    sorted_a = sorted(set(terms_a))
    sorted_b = sorted(set(terms_b))
    if not sorted_a or not sorted_b:
        return SetMetricResult(
            value=None,
            available_mean=None,
            status=STATUS_INSUFFICIENT_TERMS,
            candidate_pairs=0,
            valid_pairs=0,
        )

    results = [pair_fn(a, b) for a in sorted_a for b in sorted_b]
    return _aggregate_pair_results(results)
