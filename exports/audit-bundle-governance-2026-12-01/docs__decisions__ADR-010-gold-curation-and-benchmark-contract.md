# ADR-010: Gold Curation Protocol and Benchmark Contract (`MFP_GroundTruthSeed` / `MFP_GroundTruthData`)

- **Status**: Proposed (Not Accepted; Pending Human Sign-off)
- **Date**: 2026-11-26
- **Deciders**: Scientific Lead (Alex Doro), Repository Maintainers

## Context

`MFP_ThreeSourceNormalized` ([ADR-009](ADR-009-three-source-normalized-catalog.md)) provides a normalized, auditable three-source catalog of 1,508 records (1,162 unique eligible `protein_id` entities and 62 syntax-quarantined records). Per [ADR-004](ADR-004-evidence-label-benchmark-separation.md), scientific label, evidence tier, and benchmark role must remain strictly separated, and benchmark-role assignment criteria were left as a deferred governance question.

To prepare Gold benchmark curation without circularity or conflation with source-level claims, five human decisions (`D1–D5`) and two documentary conflicts (`docs/source-claims-contract.md` and `docs/roadmap/core/experimental-master-proposal.md`) must be formalized.

## Decision

We propose the following five binding rules for Gold curation:

1. **D1 — Separate Adjudication Labels**:
   - Gold adjudication uses four mutually exclusive `adjudication_class` labels rather than collapsing all multifunctionality into a single binary flag:
     - `strict_moonlighting`: at least two physiologically autonomous biochemical/functional activities not attributable to gene fusion, multiple isoforms, or pleiotropic downstream effects.
     - `broad_multifunctional`: at least two distinct experimentally demonstrated functions that do not satisfy strict moonlighting autonomy.
     - `not_supported`: primary literature inspected does not support two distinct functions.
     - `indeterminate`: primary literature cannot be assessed (e.g., paywall, ambiguous entity/isoform, insufficient assay detail).
2. **D2 — Mandatory Independent Review vs Source-Curated Tier**:
   - Any entry declared Gold-reviewed requires independent human literature inspection.
   - Unreviewed entries from curated sources remain strictly in a separate non-Gold tier (`source_curated_unreviewed`) and are **never** promoted to Gold by inheritance.
3. **D3 — Bibliographic Support Criterion**:
   - A single peer-reviewed paper containing **separate experimental assays** for each function is sufficient for Gold adjudication.
   - The `assay_independence` field explicitly records whether evidence comes from `separate_papers`, `separate_assays_same_paper`, `single_assay_insufficient`, or `not_assessable`.
4. **D4 — Role of PlantMP Certainty Categories (`source_certainty_raw`)**:
   - `source_certainty_raw` (`confirmed`, `likely`, `predicted`) is used **only** to order the operational review queue and never acts as an adjudication label.
   - `predicted` records do **not** enter the initial review queue.
5. **D5 — Reviewer Governance & Second-Read Audit**:
   - Primary human reviewer: **Alex Doro** (single reviewer for the calibration pilot and primary queue).
   - A stratified sample receives an independent **second-read audit** (exact second-read sampling fraction and second-read protocol to be finalized after the calibration pilot).
   - All adjudications are recorded in an append-only log conforming to `data/curated/gold_adjudication.schema.json`.

## Resolution of Existing Documentary Conflicts (Proposed Edits Only)

1. **`docs/source-claims-contract.md` (`primary_target_eligible`)**:
   - `primary_target_eligible` in `source_claims.schema.json` denotes **source-claim eligibility** (`operational_status = curated`), **never** Gold benchmark adjudication. Downstream consumers must not treat `primary_target_eligible = true` as `MFP_GroundTruthSeed` or `MFP_GroundTruthData` membership.
2. **Unification of `B0.5` (`MFP_GroundTruthSeed`) and `§12.2` (`MFP_GroundTruthData`)**:
   - Both artifacts are unified under one two-stage contract governed by `gold_adjudication.schema.json` and rules `D1–D5`:
     - **`MFP_GroundTruthSeed` (Pre-Scoring Seed, `B0.5`)**: The frozen, cryptographically fingerprinted subset of human-adjudicated proteins established *prior* to any semantic dissimilarity or ML scoring, preventing circular curatorial bias.
     - **`MFP_GroundTruthData` (Strict Benchmark View, `§12.2`)**: The cumulative, release-grade strict benchmark view extracted from `MFP_CuratedData` after full-queue adjudication and second-read sign-off, restricted to `adjudication_class` in `{strict_moonlighting, broad_multifunctional}` (never `source_curated_unreviewed`).

## Non-Negotiable Invariants

- Cross-source overlap (e.g., a protein appearing in 2 or 3 databases) is **never** treated as independent evidence.
- No target Gold dataset size is assumed or enforced.
- No automated or LLM-based Gold adjudication is permitted.
- Gold adjudication does not define or imply any function-pair view, grouping or research-plan classification.

## Proposed Follow-up Edits to Existing Documents (Not Yet Applied)

- `docs/source-claims-contract.md`: Add an explicit note under `primary_target_eligible` clarifying it is source-level eligibility only, not Gold benchmark adjudication.
- `docs/roadmap/core/experimental-master-proposal.md` (`B0.5`, `§12.2`, `DEC-13`, `DEC-21`): Reference `ADR-010` and `gold_adjudication.schema.json`, unify the two-stage `MFP_GroundTruthSeed` -> `MFP_GroundTruthData` contract, and update `DEC-21` to reflect `D1–D5` (single-paper separate-assay sufficiency + single primary reviewer with second-read sample).
- `docs/decisions/ADR-004-evidence-label-benchmark-separation.md`: Optionally add a follow-up pointer to `ADR-010` resolving its deferred question on benchmark-role assignment criteria.
