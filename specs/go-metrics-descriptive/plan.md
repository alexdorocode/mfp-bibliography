# Plan: Descriptive GO Metrics Increment

- **Status**: Proposed (depends on `ADR-011` rev. 2 and [`spec.md`](spec.md))
- **Date**: 2026-12-01 (updated 2026-12-02)

## Approach

1. **Inputs and integrity.** Pin external inputs (`go-basic.obo`, GAF 236, GPI 236, Swiss-Prot 2026_04), the ADR-009 catalog manifest, and the three `analysis/positives_v1_enrichment/` artifacts in [`external-inputs.manifest.json`](external-inputs.manifest.json); verify all SHA-256 digests as the first step of every run.
2. **Core library.** OBO parser and DAG utilities, then metric functions (MBL, Wang, Lin) with null states, each validated on a hand-computed toy DAG before touching real data.
3. **Preparation layer.** Term preparation shared by both tracks, including `EXP_CLASSIC` (`EXP_CONVENTIONAL`) and `EXP_HIGH` (`EXP_EXTENDED`) equivalence, GAF column 4 `NOT` exclusion, and source precedence (`SRC_MULTITASKPROTDB_II` before `SRC_PLANTMP`, subject to open human decision on single-function fallback).
4. **IC layer.** One single-pass streaming scan over `goa_uniprot_all.gaf.236.gz` and `goa_uniprot_all.gpi.236.gz` without decompressing to disk, filtered to the study accession sets with bounded memory, producing term counts under `ALL_ELIGIBLE` (`ND` excluded), `EXP_CLASSIC`, and `EXP_HIGH`.
5. **Analysis layer.** Permutation engine (`PCG64`, seed `20261201`) and pre-specified exploratory tests (`E1–E3`) for Track F; dispersion and `200`-replicate count-matched term-count reduction control (`PCG64`, seed `20261201`) for Track P.
6. **Outputs.** Long-format tables and a run manifest referencing the SHA-256 of `external-inputs.manifest.json`; byte-identical determinism checks under `PYTHONHASHSEED=0` and `42` (distinct from the statistical seed `20261201`).

## Staging

- **Stage A (no external data)**: Toy DAG, metrics, `NOT` exclusion and source-precedence synthetic tests.
- **Stage B (Track F)**: Source-native tables (`data/processed/three_source_normalized/`), Gate G-F evaluation (`>=200` proteins in `MF`), and term-resolution report, using thresholds frozen in `STUDY-GO-01` section 0 and `S-GO-01_appendixB_errata_2026-12-02.md`.
- **Stage C (IC & Track P)**: Streaming IC and Track P dispersion on GAF 236 / GPI 236.

## Dependencies

Separate computational environment with `goatools`, `NumPy` (`PCG64`), and `SciPy` (versions pinned with hashes), created once under explicit human authorization. Runtime is strictly offline.

## Testing Strategy

- Specification test suites (symmetry, permutation and duplicate invariance, float tolerance, range bounds).
- Toy DAG with hand-computed values; `goatools` cross-check; regression test for negative-distance fallback.
- Synthetic GAF column 4 `NOT` exclusion test; synthetic source-precedence test (`MT` only, `PL` only, both, and `MT` single-function).
- Byte-identical reruns under `PYTHONHASHSEED=0` and `42`; offline execution with no network or database access.

## Risks & Open Decisions

- **Open human decision (`<pkg>`)**: Target isolated subpackage path not yet chosen (options: `src/mfp_bibliography/go_metrics/`, `src/go_metrics_descriptive/`, `src/mfp_bibliography/go_metrics_descriptive/`).
- **Open human decision (source precedence fallback)**: Whether `SRC_PLANTMP` is used when `SRC_MULTITASKPROTDB_II` has only a single annotated function (`N=395` vs `N=396` in `MF`).
- **Technical risks**: `Wang` availability in `goatools`; GAF 236 streaming memory/runtime (~12 min, ~9 GiB for naive `mawk` full-universe set vs bounded accession-filtered stream); July 2026 GOA snapshot older than UniProt `2026_04`.
