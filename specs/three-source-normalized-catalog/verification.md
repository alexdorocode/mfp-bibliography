# Verification Record: Three-Source Normalized Functional Catalog (MVP)

- **Status**: NOT RUN (Specification Draft Only — Zero Tasks Executed)
- **Governing Spec**: [spec.md](spec.md)

## Planned Verification Gates (All Pending)

- [ ] **V01 — JSON Schema Conformance (Draft 2020-12)**
  - **Status**: `NOT RUN`
  - **Scope**: Validate `three_source_claims.csv`, `three_source_go_annotations.csv`, `three_source_coverage.csv`, and `three_source_f1_f2_view.csv` (including mandatory `role_semantics`).

- [ ] **V02 — Denominator & Quarantine Reconciliation (1,508 Records)**
  - **Status**: `NOT RUN`
  - **Scope**: Verify exact accounting (`702` MoonProt + `694` MultitaskProtDB-II + `112` PlantMP = `1,508` coverage rows) and exact 1:1 match of the `62` syntax quarantines (`61` MoonProt, `1` PlantMP, `0` Multitask) against `data/curated/audit/three_source_quarantine_register.csv`.

- [ ] **V03 — Population-Wide Extraction Completeness Check (All 1,508 Records)**
  - **Status**: `NOT RUN`
  - **Scope**: Automated check across the **entire population** (not a sample):
    - **MoonProt (all 702 HTML files)**: For each HTML file, `count(detected Function N blocks) == count(extracted claims)`, including all 61 syntax-quarantined records extracted with `protein_id = null` and `quarantine_status = "pending_quarantine_review"`.
    - **MultitaskProtDB-II (all 694 rows)**: For each row, `count(non-empty Canonical_Function / Moonlighting_function fields) == count(extracted claims)`.
    - **PlantMP (all 112 rows)**: For each row, `count(non-empty canonical_function_bp/mf and moonlighting_function_bp/mf fields) == count(extracted claims)`, including `plantmp_order_30` extracted with `protein_id = null` and `quarantine_status = "pending_quarantine_review"`.

- [ ] **V04 — Stratified Fidelity Sample Audit (Human + Scripted Contrast)**
  - **Status**: `NOT RUN`
  - **Scope**: Direct raw-vs-output inspection of a stratified sample (~15–20 real records covering MoonProt `K=0`, `K=1`, `K=2`, `K>=3`; PlantMP `confirmed`/`likely`/`predicted` and `BP+MF`; Multitask `Canonical+Moonlighting` and anomalous references) verifying verbatim text, `role_semantics`, `source_certainty_raw`, and reference granularity.

- [ ] **V05 — Byte-Stable Reproducibility & Immutability**
  - **Status**: `NOT RUN`
  - **Scope**: Double execution under `PYTHONHASHSEED=0` and `PYTHONHASHSEED=42` yielding identical SHA-256 digests, plus verified zero changes to `data/raw/`, `releases/mfp-catalog-candidate-v0.3.0/`, `data/curated/audit/`, and `data/interim/pilot/`.
