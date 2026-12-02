# Plan: Gold Curation Calibration Pilot

- **Status**: Draft (Not Authorized for Execution)
- **Governing ADR**: Proposed [ADR-010](../../docs/decisions/ADR-010-gold-curation-and-benchmark-contract.md)

## 1. Architecture & Reuse
- **Inputs (Read-Only)**:
  - `data/processed/three_source_normalized/three_source_f1_f2_view.csv`
  - `data/processed/three_source_normalized/three_source_claims.csv`
- **Contracts**:
  - `data/curated/gold_adjudication.schema.json` (Draft 2020-12)
  - `specs/gold-curation-protocol/gold_adjudication_template.csv` (empty header-only append-only template)

## 2. Staged Execution
1. **Governance Sign-off**: Human review and acceptance of `ADR-010` and this SDD package.
2. **Queue Generation (Deterministic, Offline)**: Sample 10–20 eligible proteins across Strata A–E using a fixed seed, emitting a review queue without any pre-filled adjudications.
3. **Human Calibration Review**: Alex Doro inspects primary literature for the 10–20 proteins, recording `adjudication_class`, `assay_independence`, `inspected_pmids`, and `review_duration_minutes`.
4. **Second-Read Sample & Go/No-Go Decision**: Perform second-read check on the designated sample, compute summary statistics (time/protein, `indeterminate` rate, agreement), and record the feasibility and effort-calibration go/no-go decision.
