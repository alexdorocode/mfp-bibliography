# Specification: Gold Curation Calibration Pilot (`MFP_GroundTruthSeed`)

- **Status**: Draft (Proposed; Not Authorized for Execution)
- **Governing ADR**: Proposed [ADR-010](../../docs/decisions/ADR-010-gold-curation-and-benchmark-contract.md)
- **Target Scope**: 10–20 eligible proteins from `MFP_ThreeSourceNormalized` (`data/processed/three_source_normalized/`)

## 1. Purpose
Establish and calibrate the human literature-curation workflow for Gold adjudication (`D1–D5`) as a feasibility and effort-calibration exercise. The pilot measures per-protein review time, tests the `gold_adjudication.schema.json` grid on real primary literature, and informs a feasibility and effort-calibration go/no-go decision. It does not estimate population-level yield, overlap, or effort, and does not validate biology. Gold adjudication does not define or imply any function-pair view, grouping or research-plan classification.

## 2. Calibration Cohort Selection Criteria (10–20 Proteins)
- **Zero-Circularity Rule**: Selection **must not** use cross-source overlap count (2-source or 3-source overlap) as an inclusion or evidence criterion, and **must not** target a predetermined Gold yield.
- **Eligibility**:
  - `protein_id` resolved (`MFP:U:...`, excluding all 62 syntax quarantines).
  - `total_claims_count >= 2` in `three_source_f1_f2_view.csv`.
  - At least one primary bibliographic pointer (`linked_reference_ids` or `record_reference_ids`).
  - `source_certainty_raw != "predicted"` (PlantMP `predicted` excluded from initial queue per `D4`).
- **Stratified Sampling (15–20 proteins total)**:
  - **Stratum A (MoonProt, distinct function-level PMIDs)**: 4–5 proteins.
  - **Stratum B (MoonProt, shared PMID across F1/F2)**: 3–4 proteins.
  - **Stratum C (MultitaskProtDB-II, record-level PMID only)**: 3–4 proteins.
  - **Stratum D (PlantMP `confirmed`, record-level PMID)**: 3–4 proteins.
  - **Stratum E (PlantMP `likely`, record-level PMID)**: 2–3 proteins.

## 3. Mandatory Measurements & Outputs
1. **Per-Protein Review Grid**: Every reviewed protein is logged in an append-only CSV conforming to `data/curated/gold_adjudication.schema.json`.
2. **Time-on-Task Measurement**: Record `review_duration_minutes` (integer >= 1) for every protein reviewed.
3. **Second-Read Audit Sample**: Independent second-read pass on a subset (e.g., 4–5 proteins) to measure agreement and refine edge-case instructions (e.g., `domain_fusion`, `isoform_ambiguity`, `separate_assays_same_paper`).

## 4. Feasibility and Effort-Calibration Go/No-Go Decision
After completing the 10–20 protein pilot, the Scientific Lead makes a feasibility and effort-calibration go/no-go decision based strictly on:
- Observed median and IQR of `review_duration_minutes` per protein.
- Observed `indeterminate` rate (e.g., paywall or insufficient assay detail).
- Discrepancy rate observed in the second-read sample.
- Available human curator capacity (never a fixed target Gold size).

This pilot does not estimate population-level yield, overlap, or effort, and does not validate biology.
