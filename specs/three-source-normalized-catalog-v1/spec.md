> **Status: DRAFT. This is not the ADR-009 specification package.** The approved, executed and signed package for ADR-009 is `specs/three-source-normalized-catalog/`. This directory is a separate draft of a v1 release contract with open decisions and authorizes nothing.

# Specification: `MFP_ThreeSourceNormalized` v1 Release Contract

- **Status**: Draft (Not Authorized for Execution)
- **Target Dataset**: `MFP_ThreeSourceNormalized` (`v1.0.0`, internal release)
- **Sources in Scope (`D01`)**: `SRC_MOONPROT`, `SRC_MULTITASKPROTDB_II`, `SRC_PLANTMP` only (no QuickGO, no MoonDB, no MultifacetedProtDB, no five-source extension).
- **Parked Dependencies (`D02`)**: `ADR-010` and Gold curation (`MFP_GroundTruthSeed` / `MFP_GroundTruthData`) are parked and out of scope.

---

## 1. Non-Claims (Binding Scope Boundaries)

1. The catalog records **only what sources claim**. It does **not** validate biology, physiological autonomy of functions, or functional relationships.
2. **Accession-syntax validity is not verified identity**: passing canonical UniProtKB regex syntax (`accession_syntax_valid`) does not verify that an accession is active, primary, unmerged, or taxonomically unambiguous.
3. The catalog is **not** a machine-learning training dataset, benchmark Gold set, or negative-control (`NMF`) set.
4. `F1`/`F2` in the inspection view do **not** imply a biological hierarchy (especially in MoonProt, where `F1`/`F2` reflect HTML display order).

---

## 2. Researcher Decisions Recorded as Inputs (`D01–D10`)

- **D01**: Scope limited to MoonProt, MultitaskProtDB-II, and PlantMP.
- **D02**: `ADR-010` and Gold curation parked.
- **D03**: The 46 MoonProt records with `uniprot_id = "NA"` are published in quarantine with `protein_id = null`; the `v0.3.0` fallback/collision bucket `MFP:U:3326c4b6cefa9550` is never treated as a biological identity.
- **D04**: Rename `"eligible"` to **`accession_syntax_valid`** (recommended final term: `accession_syntax_valid`, replacing `eligible` / `eligible_rows` in v1 schemas, manifests, code, and docs).
- **D05**: Multiplicity (`68` cases) and `v0.3.0`-bucketed `"NA"` records (`46` cases) are flagged with explicit boolean/categorical indicators; zero deduplication, merging, or repair.
- **D06**: Include `F1/F2` inspection view with mandatory `role_semantics` and `has_additional_functions` (`K > 2` in MoonProt), preserving all claims.
- **D07**: Include GO aspect as derived columns from a **pinned GO ontology snapshot**, strictly separate from the source-native `go_id` and `go_aspect` (which are never overwritten).
- **D08**: Annotations with null `evidence_raw` are published with explicit `UNASSESSED` evidence status; no Evidence Code is inferred.
- **D09**: Sequences and sequence hashes are out of v1.
- **D10**: Output format: CSV + dedicated Draft 2020-12 JSON Schema per table + `manifest.json` + `checksums.sha256` (internal release; acceptance via researcher checklist).

---

## 3. Release Contract: Tables, Keys, Vocabularies & Invariants

### 3.1 Tables and Relational Keys (Details in [data-dictionary.md](data-dictionary.md))

| Table | File | Primary Key | Foreign Keys | Grain |
|---|---|---|---|---|
| **Claims** | `three_source_claims.csv` | `claim_id` | `source_record_id` -> coverage; `protein_id` (nullable) | 1 row = 1 discrete claim (`claim_index >= 0`) |
| **Source GO Annotations** | `three_source_go_annotations.csv` | `annotation_id` | `source_record_id` -> coverage; `claim_id` (nullable) -> claims | 1 row = 1 explicit source GO annotation |
| **Coverage** | `three_source_coverage.csv` | `source_record_id` | `protein_id` (nullable) | 1 row = 1 input source record (`1,508`) |
| **F1/F2 Inspection View** | `three_source_f1_f2_view.csv` | `source_record_id` | `source_record_id` -> coverage | 1 row = 1 source record (`1,508`) |

### 3.2 Controlled Vocabularies & Absence Semantics

- **Identity & Quarantine (`three_source_coverage.csv`)**:
  - `identity_syntax_status`: `accession_syntax_valid` | `quarantined_syntax_invalid`
  - `quarantine_status`: `pending_quarantine_review` | `null`
  - `coverage_status`: `claims_extracted` | `no_discrete_functional_statements` | `unresolved_identity` | `parse_failure`
- **Multiplicity & Shared-Bucket Indicators (`D05`)**:
  - `has_intra_source_multiplicity`: boolean (`true` for the `68` records flagged `multiplicity_unclassified` in `three_source_quarantine_register.csv`).
  - `is_shared_na_bucket`: boolean (`true` for the `46` MoonProt `"NA"` records collapsed into `MFP:U:3326c4b6cefa9550` in `v0.3.0`).
- **GO Evidence & Absence Semantics (`D07`, `D08`)**:
  - **Absent** (`null` / empty in `evidence_raw` or `term_name`): the source did not provide a value.
  - **`UNASSESSED`** (`evidence_status = "UNASSESSED"` when `evidence_raw` is null): explicit non-inferred status; never mapped to `IEA`/`ND` or any ECO code.
  - **`indeterminate` / `unassigned`**: source provided a GO ID without a parseable aspect (`source_go_aspect = "unassigned"` or `null`). Derived aspect from the pinned ontology snapshot populates separate `derived_go_aspect` + `ontology_snapshot_id` columns.

### 3.3 Mandatory Build Invariants

1. **Denominator Conservation**: `count(coverage) == 1,508` (`702` MoonProt + `694` MultitaskProtDB-II + `112` PlantMP) = `1,446` `accession_syntax_valid` + `62` `quarantined_syntax_invalid`.
2. **Quarantine Isolation**: All `62` `quarantined_syntax_invalid` records have `protein_id = null` across all 4 tables and `quarantine_status = "pending_quarantine_review"`.
3. **Traceability**: Every row in `claims`, `go_annotations`, and `f1_f2_view` references an existing `source_record_id` in `coverage`.
4. **Byte-Stable Reproducibility**: `PYTHONHASHSEED=0` and `42` produce identical SHA-256 digests.

---

## 4. Population Reconciliation (Declared Counting Units)

| Subset | Counting Unit | Count | Breakdown / Explanation |
|---|---|---|---|
| **Total Three-Source Perimeter** | `source_record_id` | **1,508** | `702` MoonProt + `694` MultitaskProtDB-II + `112` PlantMP |
| `accession_syntax_valid` | `source_record_id` | **1,446** | `641` MoonProt + `694` MultitaskProtDB-II + `111` PlantMP |
| `claims_extracted` | `source_record_id` | **1,445** | `1,446` valid-syntax minus `1` `parse_failure` (`moonprot_288`) |
| `parse_failure` (extraction error) | `source_record_id` | **1** | `moonprot_288`: valid UniProt accession (`MFP:U:75a37d1de4bcf985`), malformed HTML prevented claim extraction (`0` claims; `22` protein-level GO annotations preserved) |
| `accession_syntax` quarantines | `source_record_id` | **62** | `61` MoonProt (`46` `"NA"`, `13` `<Acc>_<MNEMONIC>`, `2` `<Acc> (<ENTRY_NAME>)`) + `1` PlantMP (`plantmp_order_30`: `Q10712/Q42876`) + `0` Multitask |
| `multiplicity_unclassified` | `source_record_id` | **68** | `46` MoonProt `"NA"` (`MFP:U:3326c4b6cefa9550`) + `18` Multitask (`9` entities × `2`) + `4` PlantMP (`2` entities × `2`) |
| Shared `"NA"` bucket (overlap `62 ∩ 68`) | `source_record_id` | **46** | The `46` MoonProt `"NA"` records exhibit **both** `accession_syntax` and `multiplicity_unclassified` in `v0.3.0` |
| Union (`62 ∪ 68`) | `source_record_id` | **84** | $62 + 68 - 46 = 84$ unique `source_record_id`s with $\ge 1$ incident in `three_source_quarantine_register.csv` (`130` incident rows) |
| Historical `"17"` miscount | `source_record_id` | **18** (real) | Earlier notes mentioning `"17"` referred to an off-by-one (`-1`) miscount of MultitaskProtDB-II's `18` multiplicity rows, not syntax quarantines |

---

## 5. Gap Analysis (`D03–D10` vs Current `data/processed/three_source_normalized/`)

| Decision | Status | Evidence (`data/processed/three_source_normalized/*` & Repo) |
|---|---|---|
| **D03** (`46` `"NA"` in quarantine, no entity) | **Satisfied** | All `46` `"NA"` records have `protein_id = ""` (`null`), `coverage_status = "unresolved_identity"`, `quarantine_status = "pending_quarantine_review"` in `three_source_coverage.csv` and `three_source_claims.csv`. |
| **D04** (Rename `eligible` -> `accession_syntax_valid`) | **Not Satisfied** | `manifest.json` uses `"eligible_rows": 1446`; `eligible` also appears in `36` source/doc/schema files (see Section 6). |
| **D05** (Flag `68` multiplicity & `46` shared `"NA"` indicators) | **Not Satisfied** | No deduplication/merging occurs, **but** neither `three_source_coverage.csv` nor `three_source_f1_f2_view.csv` has `has_intra_source_multiplicity` or `is_shared_na_bucket` columns. |
| **D06** (`F1/F2` view, `role_semantics`, `K > 2` flag) | **Satisfied** | `three_source_f1_f2_view.csv` has `role_semantics`, `has_additional_functions`, `extra_functions_count`; `three_source_claims.csv` preserves all `3,112` claims. |
| **D07** (Derived GO aspect from pinned ontology snapshot) | **Not Satisfied** | `three_source_go_annotations.csv` only has source-native `go_aspect` (`11,643` empty, `2,313` `unassigned`); no pinned GO ontology snapshot exists in `data/`, and no `derived_go_aspect` / `ontology_snapshot_id` columns exist. |
| **D08** (Null `evidence_raw` -> `UNASSESSED`) | **Partly Satisfied** | No Evidence Code is inferred (`18,216` rows have empty `evidence_raw`), **but** no explicit `evidence_status = "UNASSESSED"` column/token is emitted. |
| **D09** (No sequences / sequence hashes) | **Satisfied** | Zero sequence or sequence-hash columns in any output CSV or schema. |
| **D10** (CSV + JSON Schema per table + manifest + SHA-256) | **Partly Satisfied** | CSVs, `manifest.json`, `checksums.sha256`, and `three_source_f1_f2_view.schema.json` exist, **but** `claims`, `go_annotations`, and `coverage` lack dedicated v1 Draft 2020-12 schemas matching their exact v1 columns/nullability. |

---

## 6. Inventory of Artifacts Containing `"eligible"` (`D04`)

- **Schemas (`3`)**: `data/curated/quickgo_concordance.schema.json`, `data/curated/source_claims.schema.json`, `data/curated/three_source_f1_f2_view.schema.json`
- **Code (`7`)**: `src/mfp_bibliography/analysis_q5.py`, `moondb_claims.py`, `plantmp_claims.py`, `quickgo_concordance.py`, `source_claims.py`, `three_source_normalized_catalog.py`, `validation.py`
- **Docs & Specs (`26`)**: `docs/architecture/go-metrics-specification.md`, `docs/archive/proposals-2026-11-catalan/experiment-guio-v2.md`, `docs/audits/2026-11-06_repository-sdd-functional-normalization-audit.md`, `docs/decisions/ADR-006-coverage-only-moonprot-status-rows.md`, `ADR-009-three-source-normalized-catalog.md`, `ADR-010-gold-curation-and-benchmark-contract.md`, `docs/reports/{amendment-report-documentation-and-bibliographic-evolution,quickgo-pilot-p1-p2-completion-report,quickgo-pilot-p4-descriptive-analysis-report,quickgo-pilot-preservation-record,three_source_normalized_extra_verification}.md`, `docs/roadmap/{core/experiment_definition,core/experiment_guio_v1,draft-pilot-preservation-communication-and-operational-roadmap,draft-proposal-mfp-quickv1-evidence-integration-pilot,three_source_quickgo_experiment_v0_1_en}.md`, `docs/source-claims-contract.md`, `specs/{functional-normalization-pilot,gold-curation-protocol,quickgo-pilot-concordance-recomparison,three-source-normalized-catalog,three-source-quickgo-experiment}/*`.
*(Note: `ADR-006` and `ADR-009` are accepted/immutable ADRs; `source_claims.schema.json` uses `primary_target_eligible` / `control_eligible`, which are separate from `accession_syntax_valid`.)*

---

## 7. Open Questions Requiring the Researcher

1. **Pinned GO Ontology Snapshot (`D07`)**: Which frozen GO OBO/JSON snapshot should be used for `derived_go_aspect` (and where should it be frozen under `data/raw/`), since no ontology file currently exists in `data/`?
2. **Scope of `"eligible"` Rename (`D04`)**: Should `accession_syntax_valid` replace `"eligible"` only in `three_source_normalized_catalog` v1 artifacts (`manifest.json`, schemas, code, `specs/three-source-normalized-catalog-v1/`), leaving historical pilot/QuickGO/ADR-006/ADR-009 files untouched?
3. **Output Directory Naming**: Should v1 write to a new versioned directory (e.g. `data/processed/three_source_normalized_v1/` or `releases/mfp-three-source-normalized-v1.0.0/`) to preserve the existing `data/processed/three_source_normalized/` MVP output?
