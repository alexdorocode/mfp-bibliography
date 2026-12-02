# ADR-011: Bounded Scope Extension for a Descriptive GO-Metrics Increment

- **Status**: Proposed (not accepted; pending human sign-off)
- **Date**: 2026-12-01
- **Deciders**: Scientific Lead, Repository Maintainers

## Context

- ADR-001 dedicates this repository to source-evidence infrastructure and defers ML modelling downstream. The GO metrics specification (`DOC-SPEC-GO-METRICS-V1`) leaves metric hosting open (DEC-MET-06) and states that documenting metric designs here does not decide that engines belong here.
- ADR-007 descoped external bibliographic relations and GO enrichment from the v1 baseline. ADR-009 satisfied the four post-v1 conditions for source-native claims and GO annotations: versioned relation schema, per-relation provenance, source-native identifiers without invention, byte-stable offline reproduction.
- The study sheet `S-GO-01` (research plan, proposed) needs MBL, Wang and Lin metrics and within-protein permutation nulls over source-native GO sets (Track F) and over GOA annotations with evidence (Track P).
- `mfp-dataset-designer` has no `AGENTS.md` or ADR system, no direct tests for `CBBIO/GO.py`, and a fallback MBL path that can return negative values (static inspection, lines 537-550, not executed).
- Local data in this repository (three-source normalized tables, protein identifiers, quarantine register) are the direct inputs of Track F.

## Decision (proposed)

1. Authorize one bounded increment, `MFP_GoMetricsDescriptive`, implementing descriptive GO semantic metrics and within-protein permutation analysis. It produces descriptive statistics only.
2. Inputs: `data/processed/three_source_normalized/` (read-only) and three external files pinned by manifest and kept outside git: `go-basic.obo` (data-version 2026-07-26), `goa_uniprot_all.gaf.236.gz` and `goa_uniprot_all.gpi.236.gz` (UniProt-GOA release 236). Only a human downloads external files; agents never fetch them.
3. Outputs: an isolated directory (proposed `data/processed/go_metrics_s_go_01/`) with a run manifest. Nothing in `releases/`, `data/raw/`, `data/curated/audit/`, accepted ADRs or ADR-009 outputs is modified.
4. Code lives in one isolated subpackage with its own tests, a defined interface (`HANDOFF-GO-METRICS-01`), and no dependency on catalog build code or on CBBIO. goatools is used only to parse the OBO and to cross-check results.
5. An SDD package `specs/go-metrics-descriptive/` (spec, plan, tasks, verification) defines tasks with explicit write boundaries.
6. The computational environment is separate from the catalog verification environment and is created once under explicit user authorization. No network or database access at runtime.
7. Scientific invariants stay in force: no fabricated GO mappings (aspect only from the ontology namespace), NOT annotations never positive, absence of annotation is not absence of function, BioData is never a verified negative class, metric scores are never labels (ADR-004) and never Gold adjudication (ADR-010).
8. The earlier exploratory outputs under `analysis/` (UniProt enrichment, positives v1) are classified as Tier 3 uncommitted experimental work. Any reuse inside this increment requires re-derivation under the task boundaries above.
9. Proposed edit to `AGENTS.md` (to be applied by a human): add this increment to "Currently Authorized Tasks" with the write boundaries of the SDD package, and add the external-input rule of point 2.

## Out of scope

Negative or control sets, ML training or embeddings, MultifacetedProtDB and MoonDB, Gold adjudication, any validated classification threshold, modification of the Designer repository.

## Alternatives considered

| Option | Reason not preferred |
|---|---|
| Host in `mfp-dataset-designer` | No governance infrastructure; defective fallback path; data handoff required |
| New standalone repository | Parallel structure without functional need |
| Reuse CBBIO directly | Untested fallback, possible negative MBL, unpinned dependency |

## Consequences

- Reproducible metrics under the repository's SDD and offline-verification practice.
- Scope of this repository widens by one bounded, descriptive increment; the ADR-001 boundary toward ML remains unchanged.
- A heavier optional dependency set, isolated by a separate environment.
- A later ADR may relocate or extract the module if a downstream analysis repository is established.

## Review criteria

1. Toy DAG tests pass with hand-computed values.
2. Specification test suites pass offline.
3. goatools cross-check documented.
4. Byte-identical reruns under two hash seeds.
5. No network or database access in tests.
6. Manifest hashes of external inputs verified.
7. No existing frozen artifact changed (checked by hash).

## Open decisions

Directory names; manifest location for external inputs; whether `analysis/` outputs are relocated or retained as Tier 3; advisor review of `S-GO-01`.
