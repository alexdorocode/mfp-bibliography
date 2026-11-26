# Tasks: Three-Source Normalized Functional Catalog (MVP)

- **Status**: Accepted — T01–T05 Complete (Accepted by Àlex Dominguez i Rodriguez, scientific lead, recorded on his instruction by the repository agent on 2026-11-26.)

## Task Checklist

- [x] **T01 — Accept ADR-009 & Record Governance Updates**
  - **Owner**: Human Scientific Lead / Governance Stage
  - **Resolved Decisions**: Official dataset name `MFP_ThreeSourceNormalized`; all 62 syntax quarantines extracted with `protein_id = null` and `quarantine_status = "pending_quarantine_review"`, linked by `source_record_id`; `ADR-008` marked `Superseded` upon accepting `ADR-009` (pilot results remain valid).
  - **Completion Gate**: Mark `[x]` only when `ADR-009` status is `Accepted`.

- [x] **T02 — Author `F1/F2` View Schema (Mandatory `role_semantics`)**
  - **Write Boundary**: `data/curated/three_source_f1_f2_view.schema.json`, contract tests in `tests/`.
  - **Depends On**: T01.

- [x] **T03 — Implement Full-Perimeter Batch Runner & `F1/F2` View Builder**
  - **Write Boundary**: `scripts/build_three_source_normalized_catalog.py`, helper functions if needed in `src/mfp_bibliography/`, unit tests in `tests/`.
  - **Reuses**: `functional_claims_moonprot.py`, `functional_claims_multitask.py`, `functional_claims_plantmp.py`, `three_source_quarantine_register.csv`.
  - **Depends On**: T02.

- [x] **T04 — Execute Offline Build & Run Full Verification Suite**
  - **Write Boundary**: Isolated output directory (`data/processed/three_source_normalized/`), `specs/three-source-normalized-catalog/verification.md`.
  - **Checks**: JSON Schema validation, 1,508 denominator accounting, 62 quarantine reconciliation, population-wide completeness check, stratified fidelity sample, and `PYTHONHASHSEED=0` vs `42` byte-reproducibility.
  - **Depends On**: T03.

- [x] **T05 — Human Review & Sign-off**
  - **Owner**: Human Scientific Lead
  - **Depends On**: T04.
  - **Acceptance Note**: Accepted by Àlex Dominguez i Rodriguez, scientific lead, recorded on his instruction by the repository agent on 2026-11-26. Acceptance covers T01-T05 of the MFP_ThreeSourceNormalized MVP only. It does not imply biological validation of the claims, Gold status, approval of any downstream use, or advisor approval.
