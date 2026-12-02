# Plan: `MFP_ThreeSourceNormalized` v1 Release

- **Status**: Draft (Not Authorized for Execution)
- **Governing Spec**: [spec.md](spec.md)

## Staged Execution (All Implementation Phases Currently Unauthorized)

1. **Phase 1 — Release Contract (Current)**: Author `specs/three-source-normalized-catalog-v1/` (`spec.md`, `data-dictionary.md`, `plan.md`, `tasks.md`, `verification.md`).
2. **Phase 2 — Pinned Ontology Snapshot & Researcher Sign-off (Unauthorized)**: Researcher answers open questions (pinned GO ontology snapshot source, `"eligible"` rename scope, output path) and authorizes `T02–T05`.
3. **Phase 3 — v1 Schemas & Builder Implementation (Unauthorized)**: Author dedicated Draft 2020-12 JSON Schemas for all 4 tables, add `D04/D05/D07/D08` fields, and write offline unit/integration tests.
4. **Phase 4 — Offline v1 Build & Checklist Verification (Unauthorized)**: Execute deterministic build (`PYTHONHASHSEED=0` vs `42`), validate all 4 tables against v1 schemas, reconcile all `1,508` rows, and complete the researcher checklist (`D10`).
