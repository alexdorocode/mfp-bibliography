# Verification Record: Three-Source Normalized Functional Catalog (MVP)

- **Status**: ACCEPTED (T01–T05 Complete; Accepted by Àlex Dominguez i Rodriguez, scientific lead, recorded on his instruction by the repository agent on 2026-11-26.)
- **Acceptance Scope**: Acceptance covers T01-T05 of the MFP_ThreeSourceNormalized MVP only. It does not imply biological validation of the claims, Gold status, approval of any downstream use, or advisor approval.
- **Governing Spec**: [spec.md](spec.md)
- **Output Directory**: `data/processed/three_source_normalized/`

## Verification Gates (Executed 2026-11-26)

- [x] **V01 — JSON Schema Conformance (Draft 2020-12)**
  - **Status**: `PASS`
  - **Counts**: `3,112` claims, `27,774` source GO annotations, `1,508` coverage rows, `1,508` `F1/F2` view rows (mandatory `role_semantics` enforced). Zero validation errors.

- [x] **V02 — Denominator & Quarantine Reconciliation (1,508 Records)**
  - **Status**: `PASS`
  - **Counts**: `702` MoonProt + `694` MultitaskProtDB-II + `112` PlantMP = `1,508` coverage rows (`1,446` eligible + `62` syntax quarantines).
  - **Quarantine Match**: Exact 1:1 match (`62/62`: `61` MoonProt, `1` PlantMP, `0` Multitask) against `data/curated/audit/three_source_quarantine_register.csv`; all 62 have `protein_id = null`, `coverage_status = "unresolved_identity"`, and `quarantine_status = "pending_quarantine_review"`. Zero extraction errors (`0`).

- [x] **V03 — Population-Wide Extraction Completeness Check (All 1,508 Records)**
  - **Status**: `PASS`
  - **MoonProt (702/702)**: Exact match across all 702 HTML files (`K=0`: 1 [`moonprot_288`], `K=1`: 1 [`moonprot_38`], `K=2`: 700, `K>=3`: 0 in frozen snapshot; all 61 syntax quarantines extracted with `protein_id = null`).
  - **MultitaskProtDB-II (694/694)**: Exact match across all 694 rows.
  - **PlantMP (112/112)**: Exact match across all 112 rows (`confirmed`: 62, `likely`: 12, `predicted`: 38; `plantmp_order_30` extracted with `protein_id = null`).

- [x] **V04 — Stratified Fidelity Sample Audit (Scripted Contrast)**
  - **Status**: `PASS`
  - **Scope**: Inspected MoonProt `K=0` (`moonprot_288`), `K=1` (`moonprot_38`), `K=2` quarantine (`moonprot_106`, `moonprot_8`), PlantMP `confirmed` (`plantmp_order_52`), `likely` (`plantmp_order_74`), `predicted` (`plantmp_order_81`), `plantmp_order_30` (quarantine), and Multitask (`multitaskprotdb_ii_row_1`), confirming verbatim text, `role_semantics`, `source_certainty_raw`, and reference granularity.

- [x] **V05 — Byte-Stable Reproducibility & Immutability**
  - **Status**: `PASS`
  - **Double Run (`PYTHONHASHSEED=0` vs `42`)**: Identical `checksums.sha256`:
    - `58de798dae24dd447272b888315fba3e84ec5942b20b613fdc70a7757d50f634  manifest.json`
    - `b49fd8cd8813c4f6b4920f0d5a2812226c15d25d8660efb82102e2d614fa3cd5  three_source_claims.csv`
    - `a35da8836cc2fbad87ebaa5ec3776c4e10dff30a3b3e3d9ef6d956378e1a4344  three_source_coverage.csv`
    - `d3ef3cbd9af216b67ae4c58b43c5178cdf6dbd9fecf1f4d698cb436560c4bad8  three_source_f1_f2_view.csv`
    - `7628cc7a739cb9ceb084442fe9fb2f6e3926d4b818f7097413f1aa6658adf537  three_source_go_annotations.csv`
  - **Immutable Directories (Before == After SHA-256)**:
    - `data/raw`: `2967d85ef7e316f3a85b956732a945a09420f6bbc6cd494f6f71ad6622f4641b`
    - `releases/mfp-catalog-candidate-v0.3.0`: `fca81533433e62c8da5c8cd17101e02a455e68b11a4d33b9f00dd71b186dfa5e`
    - `data/curated/audit`: `183334ebb5e4cf1c62c090a88e0195023d0fc7a1fc7b80730c957f1fa017c0bf`
    - `data/interim/pilot`: `c56652ebe1b08908c54c84f912e789899f907a9a6631aa156a2fa2e66a3fdfd9`

## Reproduction Anchor & Cryptographic Checksums (2026-11-26)

Because `data/processed/three_source_normalized/` is ignored by Git (`.gitignore:8`), the exact accepted build is anchored below for deterministic offline reproduction and verification:

- **Acceptance Date**: `2026-11-26`
- **`manifest.json` SHA-256**: `58de798dae24dd447272b888315fba3e84ec5942b20b613fdc70a7757d50f634`
- **Exact Reproduction Command**:
  ```bash
  PYTHONPATH=src PYTHONHASHSEED=0 python3 scripts/build_three_source_normalized_catalog.py --output-dir data/processed/three_source_normalized
  ```
- **Exact `checksums.sha256` Contents**:
  ```text
  58de798dae24dd447272b888315fba3e84ec5942b20b613fdc70a7757d50f634  manifest.json
  b49fd8cd8813c4f6b4920f0d5a2812226c15d25d8660efb82102e2d614fa3cd5  three_source_claims.csv
  a35da8836cc2fbad87ebaa5ec3776c4e10dff30a3b3e3d9ef6d956378e1a4344  three_source_coverage.csv
  d3ef3cbd9af216b67ae4c58b43c5178cdf6dbd9fecf1f4d698cb436560c4bad8  three_source_f1_f2_view.csv
  7628cc7a739cb9ceb084442fe9fb2f6e3926d4b818f7097413f1aa6658adf537  three_source_go_annotations.csv
  ```
