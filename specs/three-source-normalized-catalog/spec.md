# Specification: Three-Source Normalized Functional Catalog (MVP)

- **Status**: Approved (Authorized for T02–T04)
- **Governing ADR**: Accepted [ADR-009](../../docs/decisions/ADR-009-three-source-normalized-catalog.md)
- **Target Scope**: 1,508 frozen records across MoonProt (702), MultitaskProtDB-II (694), and PlantMP (112)

## 1. Resolved Human Decisions
1. **Official Name**: `MFP_ThreeSourceNormalized`
2. **Quarantine Handling (62 syntax quarantines)**: Extract functional claims for all 62 quarantined records with `protein_id = null` and `quarantine_status = "pending_quarantine_review"`, linked by `source_record_id`. Never repair accessions or create protein entities.
3. **ADR-008 Disposition**: `ADR-008` transitions to `Superseded` upon accepting `ADR-009`; the 20-record pilot results remain valid.

## 2. Data Model & Unit of Representation
- **Canonical Claims (`three_source_claims.csv`)**: 1 row = 1 discrete functional statement (`claim_index >= 0`), conforming to `functional_claims.schema.json`.
- **Canonical Source GO Annotations (`three_source_go_annotations.csv`)**: 1 row = 1 explicit source GO annotation, conforming to `source_go_annotations.schema.json`.
- **Canonical Coverage (`three_source_coverage.csv`)**: 1 row = 1 `source_record_id` across all 1,508 input records, conforming to `functional_coverage.schema.json` (plus `quarantine_status`).
- **Derived `F1/F2` Inspection View (`three_source_f1_f2_view.csv`)**: 1 row = 1 `(protein_id, source_id, source_record_id)` summarizing `f1_text`, `f2_text`, `extra_functions_count`, `role_semantics` (**mandatory, non-null**), `source_certainty_raw`, `linked_reference_ids`, `record_reference_ids`, and `quarantine_status`.

## 3. Source-Specific Mapping & Invariants
- **MoonProt (702)**: Dynamic $K$-block extraction (`functions[0..K-1]`). `role_semantics = "entry_display_order_not_canonical_vs_moonlighting"`. `F1/F2` reflect page order (`Function 1`, `Function 2`), **not** canonical vs moonlighting status. Function-level PMIDs -> `linked_reference_ids`; protein-level GO -> `source_go_annotations` (`claim_id = null`).
- **MultitaskProtDB-II (694)**: `Canonical_Function` -> `F1`, `Moonlighting_function` -> `F2`, `role_semantics = "source_declared_canonical_and_moonlighting"`. Record-level `Reference` -> `record_reference_ids` verbatim.
- **PlantMP (112)**: `canonical_function_{bp,mf}` grouped under `canonical` (`F1`), `moonlighting_function_{bp,mf}` grouped under `moonlighting` (`F2`), `role_semantics = "source_declared_canonical_and_moonlighting_bp_mf_grouped"`. `type` (`confirmed`/`likely`/`predicted`) preserved in `source_certainty_raw` and `notes` without excluding `likely`/`predicted`. Record-level `pubmed_id` -> `record_reference_ids` verbatim.
- **Quarantines (62 syntax quarantines)**: Reconciled 1:1 with `data/curated/audit/three_source_quarantine_register.csv` (`61` MoonProt, `1` PlantMP, `0` Multitask; note that Multitask's 18 `multiplicity_unclassified` rows represent `9` entities × `2` records of legitimate intra-source multiplicity, not syntax quarantines). Never silently dropped or auto-repaired; claims are extracted with `protein_id = null` and `quarantine_status = "pending_quarantine_review"`, linked by `source_record_id`.
- **Deferred Fields (PEC Downstream)**: Sequences, MoonProt organism, PDBs, `Models`, `Human_Disease`, `Drugs`, `Induction`, `Long_Description` are out of scope for this MVP.

## 4. End-of-MVP Completion Criterion
- **What a human CAN do with the `F1/F2` view**: Inspect side-by-side, for every protein and source record in the 1,508-record perimeter, the extracted functional statements (`F1`, `F2`, and count of any extra functions), their native `role_semantics`, PlantMP certainty tier, references, and raw provenance.
- **What a human CANNOT conclude**: Biological truth, physiological autonomy of functions (strict moonlighting), NMF negative class status, or cross-source semantic equivalence.
