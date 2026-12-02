# Plan: Descriptive GO Metrics Increment

- **Status**: Approved 2026-12-02 by Àlex Dominguez i Rodriguez (depends on `ADR-011` rev. 2, accepted, and [`spec.md`](spec.md)).
- **Date**: 2026-12-01 (updated 2026-12-02)

## Approach

1. **Inputs and integrity.** Pin external inputs (`go-basic.obo`, GAF 236, GPI 236, Swiss-Prot 2026_04), the ADR-009 catalog manifest, and the three `analysis/positives_v1_enrichment/` artifacts in [`external-inputs.manifest.json`](external-inputs.manifest.json); verify all SHA-256 digests as the first step of every run.
2. **Core library.** OBO parser and DAG utilities, then metric functions (MBL, Wang, Lin) with null states, each validated on a hand-computed toy DAG before touching real data.
3. **Preparation layer.** Term preparation shared by both tracks, including `EXP_CLASSIC` (`EXP_CONVENTIONAL`) and `EXP_HIGH` (`EXP_EXTENDED`) equivalence, GAF column 4 `NOT` exclusion, and normative source precedence determined solely by catalog membership (`SRC_MULTITASKPROTDB_II` if present; `SRC_PLANTMP` only when absent from `SRC_MULTITASKPROTDB_II`; no fallback by annotation availability), plus the pre-specified `SRC_PLANTMP` sensitivity analysis for proteins present in both sources (31 in the perimeter Venn, verified in `T03`).
4. **IC layer.** One single-pass streaming scan over `goa_uniprot_all.gaf.236.gz` and `goa_uniprot_all.gpi.236.gz` without decompressing to disk, filtered to the study accession sets with bounded memory, producing term counts under `ALL_ELIGIBLE` (`ND` excluded), `EXP_CLASSIC`, and `EXP_HIGH`.
5. **Analysis layer.** Permutation engine (`PCG64`, seed `20261201`) and pre-specified exploratory tests (`E1–E3`) for Track F; dispersion and `200`-replicate count-matched term-count reduction control (`PCG64`, seed `20261201`) for Track P.
6. **Outputs.** Long-format tables and a run manifest referencing the SHA-256 of `external-inputs.manifest.json`; byte-identical determinism checks under `PYTHONHASHSEED=0` and `42` (distinct from the statistical seed `20261201`).

## Staging

- **Stage A (no external data)**: Toy DAG, metrics, `NOT` exclusion and source-precedence synthetic tests, plus `T11` (`part_of` relation-set option in ontology and Wang metrics, before `T07` and `T09` executions).
- **Stage B (Track F)**: Source-native tables (`data/processed/three_source_normalized/`), Gate G-F evaluation (`>=200` proteins in `MF`), and term-resolution report, using thresholds frozen in `STUDY-GO-01` section 0 and `S-GO-01_appendixB_errata_2026-12-02.md`. Primary `is_a`-only runs execute first; declared `part_of` sensitivity executes after the primary runs.
- **Stage C (IC & Track P)**: Streaming IC (`is_a` propagation only) and Track P dispersion on GAF 236 / GPI 236. Primary `is_a`-only runs execute first; declared `part_of` sensitivity executes after the primary runs.

## Dependencies

Separate computational environment with `goatools`, `NumPy` (`PCG64`), and `SciPy` (versions pinned with hashes), created once under explicit human authorization. Runtime is strictly offline.

## Testing Strategy

- Specification test suites (symmetry, permutation and duplicate invariance, float tolerance, range bounds).
- Toy DAG with hand-computed values; `goatools` cross-check; regression test for negative-distance fallback.
- Synthetic GAF column 4 `NOT` exclusion test; synthetic 4-case source-precedence test (`MT` only, `PL` only, both, and `MT` single-function — which must be excluded from the two-function analysis).
- Byte-identical reruns under `PYTHONHASHSEED=0` and `42`; offline execution with no network or database access.

## Risks & Resolved Decisions

- **Resolved (`src/go_metrics_descriptive/`)**: Isolated subpackage path confirmed (2026-12-02).
- **Resolved (source precedence)**: Normative catalog-membership rule confirmed (2026-12-02): `SRC_MULTITASKPROTDB_II` if present, `SRC_PLANTMP` only if absent from `SRC_MULTITASKPROTDB_II`, no fallback by annotation availability, plus `SRC_PLANTMP` sensitivity analysis for proteins present in both sources (31 in perimeter Venn).
- **Technical risks**: `Wang` availability in `goatools`; GAF 236 streaming memory/runtime (~12 min, ~9 GiB for naive `mawk` full-universe set vs bounded accession-filtered stream); July 2026 GOA snapshot older than UniProt `2026_04`.
