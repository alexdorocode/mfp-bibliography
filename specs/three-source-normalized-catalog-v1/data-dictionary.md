# Data Dictionary: `MFP_ThreeSourceNormalized` v1

- **Status**: Draft (Not Authorized for Execution)
- **Governing Spec**: [spec.md](spec.md)

## 1. `three_source_coverage.csv` (1,508 rows; PK: `source_record_id`)

| Column | Type | Nullable | Allowed Values / Format | Description |
|---|---|---|---|---|
| `source_record_id` | string | No | Non-empty (`moonprot_*`, `multitaskprotdb_ii_row_*`, `plantmp_order_*`) | Primary key; source-local record identifier |
| `protein_id` | string | Yes | `^MFP:(U:[0-9a-f]{16}\|F:[A-Za-z0-9_]+:[0-9a-f]{16})$` or `null` | `null` for all 62 `quarantined_syntax_invalid` records |
| `source_id` | string | No | `SRC_MOONPROT` \| `SRC_MULTITASKPROTDB_II` \| `SRC_PLANTMP` | Canonical source identifier |
| `identity_syntax_status` | string | No | `accession_syntax_valid` \| `quarantined_syntax_invalid` | Replaces `"eligible"` (`D04`) |
| `quarantine_status` | string | Yes | `pending_quarantine_review` \| `null` | Non-null for the 62 syntax quarantines |
| `has_intra_source_multiplicity` | boolean | No | `true` \| `false` | `true` for the 68 `multiplicity_unclassified` records (`D05`) |
| `is_shared_na_bucket` | boolean | No | `true` \| `false` | `true` for the 46 MoonProt `"NA"` records (`D05`) |
| `claims_extracted_count` | integer | No | `>= 0` | Count of rows in `three_source_claims.csv` for this record |
| `coverage_status` | string | No | `claims_extracted` \| `no_discrete_functional_statements` \| `unresolved_identity` \| `parse_failure` | Extraction accounting status |
| `metadata_annotation_raw` | string | Yes | Non-empty or `null` | Raw source metadata/score if present |
| `notes` | string | Yes | Non-empty or `null` | Technical/error notes (e.g. `moonprot_288` parse failure) |

## 2. `three_source_claims.csv` (PK: `claim_id`; FK: `source_record_id`)

| Column | Type | Nullable | Allowed Values / Format | Description |
|---|---|---|---|---|
| `claim_id` | string | No | `^MFP:FC:[A-Za-z0-9_]+:[0-9a-f]{16}$` | Deterministic claim identifier |
| `protein_id` | string | Yes | `MFPB_PROTEIN_ID_V1` or `null` | `null` for the 62 quarantined records |
| `source_id` | string | No | `SRC_MOONPROT` \| `SRC_MULTITASKPROTDB_II` \| `SRC_PLANTMP` | Source identifier |
| `source_record_id` | string | No | FK -> `three_source_coverage.csv` | Source-local record identifier |
| `claim_index` | integer | No | `>= 0` | Zero-based claim index within record |
| `claim_role_raw` | string | Yes | Verbatim role (`Function 1`, `Canonical_Function`, `canonical`, `moonlighting`, etc.) | Source-declared role |
| `raw_claim_field` | string | No | Non-empty | Source field name |
| `raw_claim_value` | string | No | Non-empty | Verbatim functional statement |
| `claim_assertion_type` | string | No | `curated` \| `predicted` \| `unresolved` | Source curation tier |
| `source_go_ids` | string | Yes | Semicolon-space delimited `GO:0000000` or `null` | Source-declared GO IDs |
| `source_go_aspects` | string | Yes | `BP`, `MF`, `CC`, `unassigned` or `null` | Source-declared GO aspects |
| `source_ec_number` | string | Yes | EC pattern or `null` | Source-declared EC number |
| `linked_reference_ids` | string | Yes | `PMID:...` delimited or `null` | Function-level references (MoonProt only) |
| `record_reference_ids` | string | Yes | Verbatim string or `null` | Record-level references (Multitask/PlantMP only) |
| `raw_file_path` | string | No | Repository-relative path | Immutable raw file path |
| `raw_row_or_url` | string | No | Locator (`row:N`, `order:N`, URL) | Raw record locator |
| `extraction_method` | string | No | Non-empty | Adapter identifier and version |
| `claim_status` | string | No | `valid` \| `unsegmented_text` \| `incomplete` \| `ambiguous` | Operational claim quality status |
| `notes` | string | Yes | Non-empty or `null` | Parsing caveats |

## 3. `three_source_go_annotations.csv` (PK: `annotation_id`; FKs: `source_record_id`, `claim_id`)

| Column | Type | Nullable | Allowed Values / Format | Description |
|---|---|---|---|---|
| `annotation_id` | string | No | `^MFP:SGA:[A-Za-z0-9_]+:[0-9a-f]{16}$` | Deterministic annotation identifier |
| `protein_id` | string | Yes | `MFPB_PROTEIN_ID_V1` or `null` | `null` for quarantined records |
| `source_id` | string | No | `SRC_MOONPROT` \| `SRC_MULTITASKPROTDB_II` \| `SRC_PLANTMP` | Source identifier |
| `source_record_id` | string | No | FK -> `three_source_coverage.csv` | Source-local record identifier |
| `claim_id` | string | Yes | FK -> `three_source_claims.csv` or `null` | `null` for protein-level MoonProt GO terms or missing-text GO |
| `source_field` | string | No | Non-empty | Source GO field name |
| `annotation_index` | integer | No | `>= 0` | Zero-based occurrence index |
| `raw_annotation_text` | string | No | Non-empty | Verbatim raw GO fragment |
| `go_id` | string | No | `^GO:[0-9]{7}$` | Source-explicit GO ID (never replaced) |
| `go_aspect` | string | Yes | `BP` \| `MF` \| `CC` \| `unassigned` \| `null` | Source-declared aspect only |
| `derived_go_aspect` | string | Yes | `BP` \| `MF` \| `CC` \| `obsolete_or_unknown` \| `null` | Derived from pinned ontology snapshot (`D07`) |
| `ontology_snapshot_id` | string | No | Non-empty | Pinned GO ontology snapshot identifier (`D07`) |
| `term_name` | string | Yes | Non-empty or `null` | Source-declared term label |
| `evidence_raw` | string | Yes | Non-empty or `null` | Verbatim raw evidence string |
| `evidence_status` | string | No | `SOURCE_DECLARED` \| `UNASSESSED` | `UNASSESSED` whenever `evidence_raw` is `null` (`D08`) |
| `annotation_status` | string | No | `parsed` \| `unassigned_aspect` \| `ambiguous` \| `raw_only` | Parse status |
| `notes` | string | Yes | Non-empty or `null` | Technical notes |

## 4. `three_source_f1_f2_view.csv` (1,508 rows; PK/FK: `source_record_id`)

Includes all 15 columns of `three_source_f1_f2_view.schema.json` (`protein_id`, `source_id`, `source_record_id`, `f1_text`, `f2_text`, `has_additional_functions`, `extra_functions_count`, `total_claims_count`, `role_semantics`, `source_certainty_raw`, `linked_reference_ids`, `record_reference_ids`, `quarantine_status`, `raw_file_path`, `raw_row_or_url`) plus `identity_syntax_status`, `has_intra_source_multiplicity`, and `is_shared_na_bucket` (`D04`, `D05`).
