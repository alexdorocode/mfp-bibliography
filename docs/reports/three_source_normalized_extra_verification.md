# Additional Read-Only Verification Report: `MFP_ThreeSourceNormalized`

- **Date**: 2026-11-26
- **Target Output Directory**: `data/processed/three_source_normalized/`
- **Governing Specification**: [`specs/three-source-normalized-catalog/spec.md`](../../specs/three-source-normalized-catalog/spec.md)
- **Status**: All 5 additional read-only checks executed; T05 formal human sign-off recorded on 2026-11-26, as recorded in [`specs/three-source-normalized-catalog/verification.md`](../../specs/three-source-normalized-catalog/verification.md).

## Summary of Results

| Check | Description | Status | Key Counts / Findings |
|---|---|---|---|
| **1** | Population-wide literal text fidelity | **PASS** | `3,112 / 3,112` exact matches (whitespace-normalized); `0` discrepancies |
| **2** | Population-wide reference fidelity & granularity | **PASS** | `3,112 / 3,112` exact matches; `0` discrepancies; `0` record-level refs promoted |
| **3** | Pilot regression (20 records) & `allow_quarantine_extraction=False` | **PASS** | `44/44` claims (`10` MoonProt rows differ only in relative vs absolute `raw_file_path`), `353/353` GO annotations identical, `20/20` coverage rows identical across shared columns; `allow_quarantine_extraction=False` returns `0` claims |
| **4** | Git persistence, recovery & checksum verification | **PASS** | Ignored by `.gitignore:8` (`data/*`); not tracked in Git; `sha256sum -c checksums.sha256` `5/5 OK` |
| **5** | PlantMP BP/MF separation in canonical claims vs `F1/F2` view | **PASS** | Canonical `three_source_claims.csv`: `323` separate rows (`0` `" \| "`); derived `three_source_f1_f2_view.csv`: `90` rows with `" \| "` |

---

## Detailed Findings

### 1. Population-Wide Literal Text Fidelity — **PASS**
- **Scope**: All `3,112` rows in `data/processed/three_source_normalized/three_source_claims.csv` compared against raw sources (`data/raw/moonprot/mpid_*.html`, `data/raw/multitaskprotdb-ii/proteins.csv`, `data/raw/plantmp/PlantMP_all.csv`) with whitespace-only normalization (`" ".join(s.split())`).
- **Result**: `3,112 / 3,112` exact matches (`0` discrepancies).

### 2. Population-Wide Reference Fidelity & Granularity — **PASS**
- **Scope**: All `3,112` claims checked for `linked_reference_ids` (MoonProt function-level PMIDs) and `record_reference_ids` (MultitaskProtDB-II `Reference`, PlantMP `pubmed_id`).
- **Result**: `3,112 / 3,112` exact matches (`0` discrepancies).
- **Granularity Isolation**: `0` record-level references promoted to `linked_reference_ids` in MultitaskProtDB-II or PlantMP; `0` MoonProt claims populated `record_reference_ids`.

### 3. Pilot Regression (20 Records) & Default Adapter Behavior — **PASS**
- **Scope**: Compared the 20 pilot `source_record_id`s in `data/processed/three_source_normalized/` against `data/interim/pilot/{functional_claims_pilot,source_go_annotations_pilot,functional_coverage_pilot}.csv`.
- **Claims (`44` vs `44`)**: `0` missing/extra rows; `34` rows 100% byte-identical; `10` MoonProt claims differ **exclusively** in `raw_file_path`:
  - `data/interim/pilot/functional_claims_pilot.csv`: absolute path `/home/alexdoro/repositories/mfp-bibliography/data/raw/moonprot/mpid_*.html`
  - `three_source_claims.csv`: repository-relative path `data/raw/moonprot/mpid_*.html` (conforming to `functional_claims.schema.json`).
- **GO Annotations (`353` vs `353`)**: `0` missing/extra rows; `0` column differences (`100%` identical).
- **Coverage (`20` vs `20`)**: `0` missing/extra rows; `0` differences across all shared columns (`three_source_coverage.csv` adds `quarantine_status`, which is empty/null for all 20 eligible pilot records).
- **Default Quarantine Flag (`allow_quarantine_extraction=False`)**: Verified directly on `moonprot_8` and `plantmp_order_30`: both return `0` claims, `0` annotations, `coverage_status="unresolved_identity"`, and `protein_id=None`, confirming full backwards compatibility.

### 4. Persistence, Recovery & Checksum Verification — **PASS**
- **Git Status**: `data/processed/three_source_normalized/` (including `manifest.json` and `checksums.sha256`) is ignored by `.gitignore:8` (`data/*`) and is not tracked in Git (`git ls-files` is empty).
- **Recovery**: Outputs are deterministically reproducible offline from Git-tracked code and immutable raw/release inputs:
  ```bash
  PYTHONPATH=src PYTHONHASHSEED=0 python3 scripts/build_three_source_normalized_catalog.py --output-dir data/processed/three_source_normalized
  ```
- **Integrity Verification**: Verified locally with `(cd data/processed/three_source_normalized && sha256sum -c checksums.sha256)` — all `5` files (`manifest.json`, `three_source_claims.csv`, `three_source_coverage.csv`, `three_source_f1_f2_view.csv`, `three_source_go_annotations.csv`) report `OK`.

### 5. PlantMP BP/MF Separation (`three_source_claims.csv` vs `three_source_f1_f2_view.csv`) — **PASS**
- **Canonical Claims (`three_source_claims.csv`)**: All `323` PlantMP claims preserve BP and MF as separate rows (`canonical_function_bp`: `92`, `canonical_function_mf`: `108`, `moonlighting_function_bp`: `43`, `moonlighting_function_mf`: `80`), with `0` occurrences of `" | "`.
- **Derived View (`three_source_f1_f2_view.csv`)**: `" | "` concatenation appears exclusively in the derived view (`90` PlantMP rows where both BP and MF are present for canonical and/or moonlighting).
