"""OBO ontology parser and is_a DAG utilities for MFP_GoMetricsDescriptive."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Iterable

NAMESPACE_TO_ASPECT: dict[str, str] = {
    "biological_process": "BP",
    "molecular_function": "MF",
    "cellular_component": "CC",
}

ROOT_GO_IDS: frozenset[str] = frozenset({"GO:0003674", "GO:0008150", "GO:0005575"})


class OntologyError(ValueError):
    """Raised when an OBO file cannot be read or contains invalid structure."""


@dataclass(frozen=True)
class TermRecord:
    """Immutable representation of a single OBO [Term] stanza."""

    go_id: str
    name: str
    namespace: str
    is_a: tuple[str, ...]
    alt_ids: tuple[str, ...]
    is_obsolete: bool
    replaced_by: tuple[str, ...]
    consider: tuple[str, ...]

    @property
    def aspect(self) -> str | None:
        return NAMESPACE_TO_ASPECT.get(self.namespace)


@dataclass(frozen=True)
class ResolutionResult:
    """Deterministic resolution outcome for a single raw GO identifier."""

    raw_id: str
    resolved_id: str | None
    status: str
    aspect: str | None


class OntologyDAG:
    """In-memory GO is_a DAG with deterministic resolution and depth/ancestor queries."""

    def __init__(
        self,
        data_version: str | None,
        terms: dict[str, TermRecord],
        alt_id_map: dict[str, str],
    ) -> None:
        self.data_version = data_version
        self.terms = terms
        self.alt_id_map = alt_id_map
        self._depths: dict[str, int] = self._compute_depths()

    @property
    def current_terms(self) -> dict[str, TermRecord]:
        return {tid: t for tid, t in self.terms.items() if not t.is_obsolete}

    @property
    def obsolete_with_replacement(self) -> dict[str, TermRecord]:
        return {
            tid: t for tid, t in self.terms.items() if t.is_obsolete and len(t.replaced_by) == 1
        }

    @property
    def obsolete_ambiguous_replacement(self) -> dict[str, TermRecord]:
        return {
            tid: t for tid, t in self.terms.items() if t.is_obsolete and len(t.replaced_by) >= 2
        }

    @property
    def obsolete_without_replacement(self) -> dict[str, TermRecord]:
        return {tid: t for tid, t in self.terms.items() if t.is_obsolete and not t.replaced_by}

    def _compute_depths(self) -> dict[str, int]:
        """Compute shortest-path is_a depth from roots (root depth = 0)."""
        children: dict[str, list[str]] = {}
        for tid, term in self.terms.items():
            if term.is_obsolete:
                continue
            for parent in term.is_a:
                children.setdefault(parent, []).append(tid)

        depths: dict[str, int] = {}
        queue: deque[str] = deque()
        for root in sorted(ROOT_GO_IDS):
            if root in self.terms and not self.terms[root].is_obsolete:
                depths[root] = 0
                queue.append(root)

        while queue:
            cur = queue.popleft()
            next_depth = depths[cur] + 1
            for child in sorted(children.get(cur, ())):
                if child not in depths or next_depth < depths[child]:
                    depths[child] = next_depth
                    queue.append(child)
        return depths

    def resolve_term(self, raw_id: str) -> ResolutionResult:
        """Resolve a GO ID deterministically using OBO alt_id and replaced_by only."""
        term = self.terms.get(raw_id)
        if term is None:
            canonical = self.alt_id_map.get(raw_id)
            if canonical is None:
                return ResolutionResult(raw_id=raw_id, resolved_id=None, status="absent", aspect=None)
            target = self.terms.get(canonical)
            if target is None or target.is_obsolete:
                return ResolutionResult(
                    raw_id=raw_id, resolved_id=None, status="obsolete_unreplaced", aspect=None
                )
            return ResolutionResult(
                raw_id=raw_id, resolved_id=canonical, status="alt_id", aspect=target.aspect
            )

        if not term.is_obsolete:
            return ResolutionResult(
                raw_id=raw_id, resolved_id=raw_id, status="current", aspect=term.aspect
            )

        if len(term.replaced_by) >= 2:
            return ResolutionResult(
                raw_id=raw_id,
                resolved_id=None,
                status="obsolete_ambiguous_replacement",
                aspect=None,
            )

        if len(term.replaced_by) == 1:
            rep_id = term.replaced_by[0]
            rep_term = self.terms.get(rep_id)
            if rep_term is not None and not rep_term.is_obsolete:
                return ResolutionResult(
                    raw_id=raw_id,
                    resolved_id=rep_id,
                    status="obsolete_replaced",
                    aspect=rep_term.aspect,
                )
        return ResolutionResult(
            raw_id=raw_id, resolved_id=None, status="obsolete_unreplaced", aspect=None
        )

    def depth(self, go_id: str) -> int:
        """Return shortest-path is_a depth from root (0 for roots)."""
        if go_id not in self._depths:
            raise OntologyError(f"Depth unavailable for term '{go_id}'.")
        return self._depths[go_id]

    def ancestors(self, go_id: str) -> frozenset[str]:
        """Return all proper is_a ancestors of ``go_id``."""
        if go_id not in self.terms:
            raise OntologyError(f"Unknown term '{go_id}'.")
        visited: set[str] = set()
        stack = list(self.terms[go_id].is_a)
        while stack:
            parent = stack.pop()
            if parent in visited:
                continue
            visited.add(parent)
            parent_term = self.terms.get(parent)
            if parent_term is not None:
                stack.extend(parent_term.is_a)
        return frozenset(visited)


def _flush_term(
    cur: dict[str, Any] | None,
    terms: dict[str, TermRecord],
    alt_id_map: dict[str, str],
) -> None:
    if cur is None or not cur.get("id"):
        return
    go_id = cur["id"]
    record = TermRecord(
        go_id=go_id,
        name=cur.get("name", ""),
        namespace=cur.get("namespace", ""),
        is_a=tuple(cur["is_a"]),
        alt_ids=tuple(cur["alt_id"]),
        is_obsolete=cur["is_obsolete"],
        replaced_by=tuple(cur["replaced_by"]),
        consider=tuple(cur["consider"]),
    )
    terms[go_id] = record
    for alt in record.alt_ids:
        alt_id_map[alt] = go_id


def load_obo(obo_path: Path) -> OntologyDAG:
    """Parse an OBO file into an ``OntologyDAG``."""
    try:
        text = obo_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise OntologyError(f"Unable to read OBO '{obo_path}': {exc}") from exc

    data_version: str | None = None
    terms: dict[str, TermRecord] = {}
    alt_id_map: dict[str, str] = {}
    cur: dict[str, Any] | None = None
    in_header = True

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line == "[Term]":
            in_header = False
            _flush_term(cur, terms, alt_id_map)
            cur = {
                "id": None,
                "name": "",
                "namespace": "",
                "is_a": [],
                "alt_id": [],
                "is_obsolete": False,
                "replaced_by": [],
                "consider": [],
            }
        elif line.startswith("[") and line.endswith("]"):
            in_header = False
            _flush_term(cur, terms, alt_id_map)
            cur = None
        elif line == "":
            _flush_term(cur, terms, alt_id_map)
            cur = None
        elif in_header:
            if line.startswith("data-version: "):
                data_version = line[len("data-version: ") :].strip()
        elif cur is not None:
            if line.startswith("id: "):
                cur["id"] = line[4:].strip()
            elif line.startswith("name: "):
                cur["name"] = line[6:].strip()
            elif line.startswith("namespace: "):
                cur["namespace"] = line[11:].strip()
            elif line.startswith("is_a: "):
                parent = line[6:].split("!", 1)[0].strip()
                cur["is_a"].append(parent)
            elif line.startswith("alt_id: "):
                cur["alt_id"].append(line[8:].strip())
            elif line == "is_obsolete: true":
                cur["is_obsolete"] = True
            elif line.startswith("replaced_by: "):
                cur["replaced_by"].append(line[13:].strip())
            elif line.startswith("consider: "):
                cur["consider"].append(line[10:].strip())

    _flush_term(cur, terms, alt_id_map)
    return OntologyDAG(data_version=data_version, terms=terms, alt_id_map=alt_id_map)


def resolve_terms(
    dag: OntologyDAG,
    raw_ids: Iterable[str],
    exclude_roots: bool = True,
) -> dict[str, Any]:
    """Resolve raw GO IDs against ``dag`` and group valid terms by OBO aspect."""
    kept: dict[str, set[str]] = {"BP": set(), "CC": set(), "MF": set()}
    counts = {
        "absent": 0,
        "alt_id": 0,
        "current": 0,
        "obsolete_ambiguous_replacement": 0,
        "obsolete_replaced": 0,
        "obsolete_unreplaced": 0,
        "roots_excluded": 0,
    }
    for raw_id in raw_ids:
        res = dag.resolve_term(raw_id)
        if res.resolved_id is None or res.aspect is None:
            counts[res.status] += 1
            continue
        if exclude_roots and res.resolved_id in ROOT_GO_IDS:
            counts["roots_excluded"] += 1
            continue
        counts[res.status] += 1
        kept[res.aspect].add(res.resolved_id)

    return {
        "kept_by_aspect": {aspect: sorted(ids) for aspect, ids in sorted(kept.items())},
        "counts": counts,
    }


def serialize_ontology_summary(dag: OntologyDAG) -> str:
    """Serialize deterministic OBO summary counts to canonical JSON."""
    by_ns: dict[str, int] = {}
    for term in dag.current_terms.values():
        by_ns[term.namespace] = by_ns.get(term.namespace, 0) + 1

    payload = {
        "data_version": dag.data_version,
        "total_terms": len(dag.terms),
        "current_terms": len(dag.current_terms),
        "alt_id_count": len(dag.alt_id_map),
        "obsolete_ambiguous_replacement": len(dag.obsolete_ambiguous_replacement),
        "obsolete_with_replacement": len(dag.obsolete_with_replacement),
        "obsolete_without_replacement": len(dag.obsolete_without_replacement),
        "current_by_namespace": dict(sorted(by_ns.items())),
    }
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
