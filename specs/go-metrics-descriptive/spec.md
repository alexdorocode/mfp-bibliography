# Specification: Descriptive GO Metrics Increment (`MFP_GoMetricsDescriptive`)

- **Status**: Approved 2026-12-02 by Àlex Dominguez i Rodriguez (depends on `ADR-011` rev. 2, accepted).
- **Date**: 2026-12-01 (updated 2026-12-02)
- **Scientific design**: `STUDY-GO-01` (`S-GO-01`) v0.2.0 and `S-GO-01_appendixB_errata_2026-12-02.md` in `mfp-research-plan` (status `proposed`, no advisor agreement)
- **Contract**: `HANDOFF-GO-METRICS-01` v0.2.0

## 1. Purpose

Compute descriptive GO semantic metrics, within-protein permutation nulls, and pre-specified exploratory statistical tests (`permutation`, `signed-rank`, `sign` tests, and `bootstrap` intervals) for the 1,029-protein perimeter defined in `STUDY-GO-01`. Outputs are strictly exploratory descriptive statistics: never scientific labels, evidence tiers, benchmark roles (`ADR-004`), validated classification thresholds, or Gold adjudication (`ADR-010`).

## 2. Functional Requirements

- **FR-1 (Inputs & Manifest Integrity)**: Verify SHA-256 digests of all external and pinned inputs against [`external-inputs.manifest.json`](external-inputs.manifest.json) (`go-basic.obo` 2026-07-26, `goa_uniprot_all.gaf.236.gz` 236, `goa_uniprot_all.gpi.236.gz` 236, `uniprot_sprot.fasta.gz` 2026_04, `data/processed/three_source_normalized/manifest.json`, and the three pinned `analysis/positives_v1_enrichment/` inputs) before any computation. Load `go-basic.obo` (`is_a` graph, `namespace`, `alt_id`, obsolescence, `replaced_by`).
- **FR-2 (Term Preparation & Source Precedence)**: Prepare term sets per protein, role, and aspect (`alt_id` resolution, root exclusion, deduplication, `NOT` exclusion via GAF column 4, and evidence partitions with `EXP_CLASSIC = EXP_CONVENTIONAL` and `EXP_HIGH = EXP_EXTENDED`). For Track F, apply one source per protein determined solely by catalog membership: if the protein has a record in `SRC_MULTITASKPROTDB_II`, analyze it only with `SRC_MULTITASKPROTDB_II`; use `SRC_PLANTMP` only for proteins without a `SRC_MULTITASKPROTDB_II` record, with no fallback by annotation availability (a protein with only a single annotated function in `SRC_MULTITASKPROTDB_II` is excluded from the two-function analysis). In addition, run a pre-specified sensitivity analysis using `SRC_PLANTMP` for proteins present in both sources (31 in the perimeter Venn; count verified by `T03`).
- **FR-3 (Semantic Metrics)**: Compute MBL (DCA depth), Wang dissimilarity, and Lin dissimilarity with the null states defined in `DOC-SPEC-GO-METRICS-V1` and its v0.2 amendments.
- **FR-4 (Streaming IC Computation)**: Compute `IC_ALL`, `IC_EXP_CLASSIC` (`EXP_CONVENTIONAL`), and `IC_EXP_HIGH` (`EXP_EXTENDED`) in a single streaming pass over `goa_uniprot_all.gaf.236.gz` and `goa_uniprot_all.gpi.236.gz`, without decompressing to disk, filtered to the study accession sets with bounded memory.
- **FR-5 (Track F Analysis & Gate G-F)**: Evaluate Gate G-F (`>=200` proteins in `MF` with `>=1` valid non-root term in both functions) and emit a term-resolution report (vigent, `alt_id`, obsolete with/without replacement, absent). Run the within-protein permutation null (`E1`), role-descriptor contrast (`E2`), and within-function dispersion (`E3`) using statistical RNG `PCG64` with seed `20261201` (distinct from runtime `PYTHONHASHSEED` `0` and `42`).
- **FR-6 (Track P Analysis)**: Run Track P dispersion under `ALL_ELIGIBLE` (`ND` excluded), `EXP_CLASSIC` (`EXP_CONVENTIONAL`), and `EXP_HIGH` (`EXP_EXTENDED`) with `200` replicates for the count-matched term-count reduction control (RNG `PCG64`, seed `20261201`).
- **FR-7 (Outputs & Run Manifest)**: Write long-format tables to the isolated output directory and a run manifest recording the SHA-256 of `external-inputs.manifest.json`, all input/output hashes, statistical seed (`20261201`, `PCG64`), runtime hash seeds (`PYTHONHASHSEED` `0`/`42`), and package versions.
- **FR-8 (Optional `part_of` Sensitivity)**: The default ontology graph uses `is_a` relations only. An explicit relation-set option (`is_a+part_of`) adds `part_of` edges strictly within the same OBO `namespace` (cross-namespace `part_of` edges are excluded; formal recording of cross-namespace exclusion in `STUDY-GO-01` remains an open human decision). `w_part_of = 0.6` (`w_is_a = 0.8`) applies to Wang dissimilarity only; MBL, Lin, and IC `is_a` propagation are unchanged. The active relation set is recorded in the run manifest, and primary `is_a`-only results remain unchanged.

## 3. Invariants

No fabricated GO mappings; aspect is read solely from the ontology namespace (deterministic lookup); obsolete terms without replacement are excluded and reported, never remapped. `NOT` annotations (GAF column 4) are never positive. Absence of annotation is not absence of function. `BioData` is never a verified negative class. Protein-level GO annotations (`SRC_MOONPROT`) are never attributed to individual functions. A computed zero never denotes missing data; MBL is never negative. Metric scores are never labels (`ADR-004`) or Gold adjudication (`ADR-010`). No network or database access at runtime; frozen inputs and `analysis/` enrichment inputs are never modified or re-derived.

## 4. Acceptance Criteria

See `HANDOFF-GO-METRICS-01` section 5, `ADR-011` (rev. 2) review criteria `1–9`, and [`verification.md`](verification.md).

## 5. Non-Goals

Negative or control sets, ML training or embeddings, `MultifacetedProtDB` and `MoonDB`, Gold adjudication, validated classification thresholds, function-level attribution of MoonProt GO annotations, modification of `mfp-dataset-designer` or other repositories.
