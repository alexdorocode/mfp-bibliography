# Verification Record: Gold Curation Calibration Pilot

- **Status**: NOT RUN (Specification Draft Only — Zero Tasks Executed)
- **Governing Spec**: [spec.md](spec.md)

## Planned Verification Gates

- [ ] **V01 — JSON Schema Conformance (Draft 2020-12)**
  - **Scope**: Validate `data/curated/gold_adjudication.schema.json` (`Draft202012Validator.check_schema`) and verify conditional `if/then/else` rules: `admissible` rows require `review_duration_minutes >= 1` and `adjudication_class`; pre-review `excluded_*` rows require `exclusion_or_indeterminate_reason` and forbid `review_duration_minutes` and `adjudication_class` (no `0`, empty string, or placeholder values).
- [ ] **V02 — Zero-Circularity & Queue Integrity**
  - **Scope**: Confirm no `predicted` PlantMP records, no `protein_id = null` quarantines, no pre-filled adjudications in `specs/gold-curation-protocol/gold_adjudication_template.csv` or the initial queue, no cross-source overlap used as evidence, and no implied function-pair view, grouping, or research-plan classification.
- [ ] **V03 — Completeness of Time & Provenance Fields**
  - **Scope**: Confirm every reviewed (`admissible`) row has `review_duration_minutes >= 1`, `reviewer_id`, `inspected_pmids`, and `assay_independence`.
- [ ] **V04 — Second-Read Audit & Feasibility Go/No-Go Decision**
  - **Scope**: Record median/IQR review time, `indeterminate` rate, second-read agreement, and the feasibility and effort-calibration go/no-go decision (without estimating population-level yield, overlap, or effort, and without claiming biological validation).
