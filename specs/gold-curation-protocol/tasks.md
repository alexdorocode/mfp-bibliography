# Tasks: Gold Curation Calibration Pilot

- **Status**: Draft — All Tasks Unexecuted (`[ ]`) and Pending Human Authorization

## Task Checklist

- [ ] **T01 — Review & Accept ADR-010 and Gold Curation Protocol Spec**
  - **Owner**: Human Scientific Lead (Alex Doro)
  - **Open Decision**: Confirm second-read reviewer/protocol for `D5` and approve `ADR-010` + proposed edits to `source-claims-contract.md` and `experimental-master-proposal.md`.

- [ ] **T02 — Validate `gold_adjudication.schema.json` & Template Contract**
  - **Write Boundary**: `tests/test_gold_adjudication_contract.py` (only after T01 authorization).
  - **Depends On**: T01.

- [ ] **T03 — Generate Stratified 10–20 Protein Calibration Queue**
  - **Write Boundary**: Isolated queue file under `data/processed/gold_pilot/` (no pre-filled adjudications).
  - **Depends On**: T02.

- [ ] **T04 — Execute Human Calibration Review & Time Measurement**
  - **Owner**: Alex Doro
  - **Output**: Completed append-only adjudication log for the 10–20 proteins + second-read sample.
  - **Depends On**: T03.

- [ ] **T05 — Evaluate Pilot Metrics & Make Feasibility Go/No-Go Decision**
  - **Owner**: Human Scientific Lead (Alex Doro)
  - **Output**: Recorded feasibility and effort-calibration go/no-go decision in `specs/gold-curation-protocol/verification.md`.
  - **Depends On**: T04.
