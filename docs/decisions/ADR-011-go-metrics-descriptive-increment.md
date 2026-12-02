# ADR-011: Bounded Scope Extension for a Descriptive GO-Metrics Increment

- **Status**: Accepted
- **Date**: 2026-12-01
- **Accepted**: 2026-12-02 by <Àlex Dominguez i Rodriguez>
- **Revision**: rev. 2, 2026-12-02
- **Deciders**: Scientific Lead, Repository Maintainers

## Context

- ADR-001 dedicates this repository to source-evidence infrastructure and defers ML modelling downstream. The GO metrics specification (`DOC-SPEC-GO-METRICS-V1`) leaves metric hosting open (DEC-MET-06) and states that documenting metric designs here does not decide that engines belong here.
- ADR-007 descoped external bibliographic relations and GO enrichment from the v1 baseline. ADR-009 (accepted; MVP executed and verified 2026-11-26) satisfied the four post-v1 conditions for source-native claims and GO annotations.
- The study sheet `STUDY-GO-01` v0.2.0 and the handoff contract `HANDOFF-GO-METRICS-01` v0.2.0 live in `mfp-research-plan` with status `proposed` and no advisor agreement. They define the scientific design; this ADR concerns only whether and how the computation is hosted here.
- `mfp-dataset-designer` has no `AGENTS.md` or ADR system, no direct tests for `CBBIO/GO.py`, and a fallback MBL path that can return negative values (static inspection, lines 537-550, not executed).
- The inputs for Track F (three-source normalized tables, protein identifiers, quarantine register) are in this repository.
- Read-only audits of 2026-12-01 and 2026-12-02 verified the frozen manifests and the external inputs listed below, and showed that the single-pass streaming of the 11.7 GB annotation file takes about 12 minutes, with a peak of about 9 GiB of memory for a naive implementation.

## Decision

1. Authorize one bounded increment, `MFP_GoMetricsDescriptive`, implementing GO semantic metrics and the within-protein permutation analysis defined in `STUDY-GO-01`. Outputs are descriptive statistics and the pre-specified exploratory tests of that sheet (permutation, signed-rank and sign tests, bootstrap intervals). They are never labels, classes, validated thresholds or Gold adjudication.
2. Inputs, all kept outside git and pinned by a versioned manifest (path, size, SHA-256, upstream version and date). Only a human downloads external files. Values below were reported by the audit of 2026-12-02 and must be re-verified by a human before the manifest is committed.

| Input | Version | Size (bytes) | SHA-256 |
|---|---|---|---|
| `go-basic.obo` | data-version 2026-07-26 | 32,227,785 | `b08d45b268b8c24ccb2513dbbbc7d4df9f6521c099b413f79eb31e06e0fa3bcc` |
| `goa_uniprot_all.gaf.236.gz` | GAF 2.2, generated 2026-07-29, go-version 2026-07-26 | 11,714,420,656 | `e83aace4c9d18b8b9953eba6f61fe7dcd2490f6e8d1138de539490f406a0b434` |
| `goa_uniprot_all.gpi.236.gz` | GPI 1.2, generated 2026-07-28 | 2,699,568,772 | `4d836f0ffa3478d271848a2331c21b02ab2257e23674c84fd341df19b939e0ed` |
| `uniprot_sprot.fasta.gz` | UniProt 2026_04 (4 Nov 2026), 576,073 entries | 93,867,502 | `ee99d69f61547d4730fb5e3f71fa574447fbf51f7e841704a3b0f18b98321ac5` |

   The three-source normalized tables are read-only inputs (manifest SHA-256 `58de798dae24dd447272b888315fba3e84ec5942b20b613fdc70a7757d50f634`). The UniProt 2026_04 enrichment that defines the 1,029-protein perimeter was produced by a network step authorized outside this increment; it is **pinned by SHA-256 as an input and not re-derived**, because runtime is offline:

| Enrichment input (`analysis/positives_v1_enrichment/`) | SHA-256 |
|---|---|
| `positives_v1_enriched.csv` | `1db7eb06e4b423887e2dec69c5b253cfe02b83720a034d39727c25670423e885` |
| `missing_or_inactive_accessions.csv` | `2dd8f1c519d8b0b648e515dcb89334350f1914a50cab6b52e24d09359a6fbc81` |
| `raw/uniprot_20261201_111538Z/batch_manifest.json` | `7ef84273b4e1db5fcbbca31e7b167a7433ffefea37c0f6401e66fdaf3dcd7577` |

   The pinned-input manifest is a versioned, reviewed file `specs/go-metrics-descriptive/external-inputs.manifest.json`; each run manifest records its SHA-256.

3. Outputs go to an isolated directory (`data/processed/go_metrics_s_go_01/`) with a run manifest. Nothing in `releases/`, `data/raw/`, `data/curated/audit/`, accepted ADRs or ADR-009 outputs is modified.
4. Code lives in one isolated subpackage with its own tests, a defined interface (`HANDOFF-GO-METRICS-01`), and no dependency on catalog build code or on CBBIO. The package is `src/go_metrics_descriptive/`. goatools is used to parse the ontology and to cross-check results; NumPy and SciPy are used for statistics.
5. An SDD package `specs/go-metrics-descriptive/` (spec, plan, tasks, verification) defines tasks with explicit write boundaries; each task needs its own authorization.
6. The computational environment is separate from the catalog verification environment and is created once under explicit user authorization. No network or database access at runtime. External annotation files are read as a stream, filtered by the accession sets of the study, without decompressing to disk; the implementation must bound its memory.
7. Scientific invariants stay in force: no fabricated GO mappings; the aspect of an explicit GO id is read from the ontology namespace (a deterministic lookup); obsolete terms without replacement are excluded and reported, not remapped; NOT annotations are never positive (GAF column 4 is parsed for `NOT`); absence of annotation is not absence of function; BioData is never a verified negative class; protein-level GO annotations (MoonProt) are not attributed to individual functions; metric scores are not scientific labels, evidence tiers or benchmark roles (ADR-004) and are not Gold adjudication (ADR-010).
8. How this increment meets the four post-v1 conditions of ADR-007 for external GO data:

| Condition | How it is met |
|---|---|
| Versioned relation schema | Versioned long-format output and input schemas in `HANDOFF-GO-METRICS-01` |
| Per-relation provenance | Every annotation row keeps its source, relation, reference and evidence code |
| Source-native identifiers without invention | Accessions and GO ids exactly as in the pinned files; aspect only from the ontology |
| Byte-stable offline reproduction | Hash-verified inputs and byte-identical reruns under two hash seeds |

9. Parameters frozen in section 0 of `STUDY-GO-01` are not edited after results are inspected; later corrections go to a dated errata appendix. All outputs are labelled exploratory, with no advisor agreement.
10. The earlier exploratory outputs under `analysis/` are Tier 3 uncommitted experimental work. They are reused only through the SHA-256 pinning of decision 2.
11. Proposed `AGENTS.md` edits (change set B) are applied by a human only after this ADR is accepted.

## Out of scope

Negative or control sets, ML training or embeddings, MultifacetedProtDB and MoonDB, Gold adjudication, any validated classification threshold, function-level attribution of MoonProt GO annotations (a separate, evaluated protocol would be needed), modification of the Designer repository.

## Alternatives considered

| Option | Reason not preferred |
|---|---|
| Host in `mfp-dataset-designer` | No governance infrastructure; defective fallback path; data handoff required |
| New standalone repository | Parallel structure without functional need |
| Reuse CBBIO directly | Untested fallback, possible negative MBL, unpinned dependency |

## Consequences

- Reproducible metrics under the repository's SDD and offline-verification practice.
- The scope of this repository widens by one bounded increment; the ADR-001 boundary toward ML stays unchanged.
- A heavier optional dependency set, isolated by a separate environment.
- Large external inputs make the manifest the unit of reproducibility.
- A later ADR may relocate or extract the module if a downstream analysis repository is established.

## Review criteria

1. Toy DAG tests pass with hand-computed values.
2. Specification test suites pass offline.
3. goatools cross-check documented.
4. Byte-identical reruns under two hash seeds.
5. No network or database access in tests.
6. Manifest hashes of external inputs verified.
7. No existing frozen artifact changed (checked by hash).
8. Gate G-F report and term-resolution report generated from the frozen thresholds.
9. NOT rows excluded in a test with a synthetic GAF line.

## Open decisions

Advisor review of `STUDY-GO-01`. Resolved on 2026-12-02: the canonical package of ADR-009 is `specs/three-source-normalized-catalog/`; `specs/three-source-normalized-catalog-v1/` is a draft of a separate v1 release contract (status banner added).
