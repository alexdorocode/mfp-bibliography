# Tasks: `MFP_ThreeSourceNormalized` v1 Release

- **Status**: Draft — All Tasks Unexecuted (`[ ]`) and Unauthorized Pending Researcher Sign-off

## Task Checklist

- [ ] **T01 — Resolve Open Questions & Authorize v1 Increment** (Unauthorized)
  - **Owner**: Researcher
  - **Inputs**: Open questions in [spec.md](spec.md) §7 (pinned GO ontology snapshot, `"eligible"` rename scope, v1 output directory).
  - **Write Boundary**: Governance sign-off only (no code/data edits).
  - **Stop Condition**: Any open question left unresolved blocks `T02–T05`.

- [ ] **T02 — Freeze Pinned GO Ontology Snapshot** (Unauthorized; depends on T01)
  - **Write Boundary**: Pinned ontology snapshot under `data/raw/` (append-only per `ADR-002`) + checksum entry.
  - **Stop Condition**: Missing SHA-256 or unpinned/live network fetch during build.

- [ ] **T03 — Author v1 Draft 2020-12 JSON Schemas (4 Tables)** (Unauthorized; depends on T01)
  - **Write Boundary**: Dedicated v1 schemas under `data/curated/` (`three_source_claims_v1.schema.json`, `three_source_go_annotations_v1.schema.json`, `three_source_coverage_v1.schema.json`, `three_source_f1_f2_view_v1.schema.json`), contract tests in `tests/`.
  - **Stop Condition**: Any schema fails `Draft202012Validator.check_schema` or modifies existing pilot schemas.

- [ ] **T04 — Implement v1 Builder Extensions (`D04`, `D05`, `D07`, `D08`)** (Unauthorized; depends on T02, T03)
  - **Write Boundary**: `src/mfp_bibliography/three_source_normalized_catalog.py` (or dedicated v1 module), `scripts/build_three_source_normalized_catalog.py`, and `tests/test_three_source_normalized_catalog.py`.
  - **Stop Condition**: Any inferred Evidence Code, overwritten `go_id`/`go_aspect`, or deduplication/merging of multiplicity records.

- [ ] **T05 — Execute Offline v1 Build, Verification & Researcher Checklist** (Unauthorized; depends on T04)
  - **Write Boundary**: Isolated v1 output directory and `specs/three-source-normalized-catalog-v1/verification.md`.
  - **Stop Condition**: Any count mismatch (`!= 1,508`), any schema failure, any difference between `PYTHONHASHSEED=0` and `42`, or any modification to `data/raw/` or `releases/mfp-catalog-candidate-v0.3.0/`.
