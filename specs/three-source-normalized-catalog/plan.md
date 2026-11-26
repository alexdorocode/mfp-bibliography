# Plan: Three-Source Normalized Functional Catalog (MVP)

- **Status**: Approved (Authorized for T02–T04)
- **Basis**: Condensed single-increment SDD plan under [AGENTS.md](../../AGENTS.md) §4.1 and Accepted [ADR-009](../../docs/decisions/ADR-009-three-source-normalized-catalog.md).

## 1. Architecture & Reuse
Reuse existing tested components without rewriting parsers or schemas:
- **Adapters**: `src/mfp_bibliography/functional_claims_moonprot.py`, `functional_claims_multitask.py`, `functional_claims_plantmp.py`.
- **Schemas**: `data/curated/functional_claims.schema.json`, `source_go_annotations.schema.json`, `functional_coverage.schema.json`, plus a new Draft 2020-12 schema for `three_source_f1_f2_view`.
- **Quarantine & Catalog Inputs**: `releases/mfp-catalog-candidate-v0.3.0/` and `data/curated/audit/three_source_quarantine_register.csv`.

## 2. Staged Execution (Single Increment)
1. **Contract & Quarantine Alignment**: Finalize the `F1/F2` view schema (enforcing mandatory `role_semantics`) and implement the resolved quarantine policy (extract claims for all 62 syntax-quarantined records with `protein_id = null` and `quarantine_status = "pending_quarantine_review"`, linked by `source_record_id`, without repairing accessions).
2. **Batch Runner (`scripts/build_three_source_normalized_catalog.py`)**: Iterate over all 1,508 frozen records (`702` MoonProt HTML, `694` Multitask rows, `112` PlantMP rows), enforce deterministic total ordering, and emit canonical tables + `F1/F2` view + `manifest.json` + `checksums.sha256` to an isolated output directory.
3. **Verification**: Run offline `pytest` suite, population-wide extraction completeness checks, stratified fidelity audit, and `PYTHONHASHSEED=0` vs `42` byte-reproducibility check.

## 3. Hard Boundaries
- Zero modifications to `data/raw/`, `releases/mfp-catalog-candidate-v0.3.0/`, `data/curated/audit/`, or `data/interim/pilot/`.
- Zero live database or network calls.
