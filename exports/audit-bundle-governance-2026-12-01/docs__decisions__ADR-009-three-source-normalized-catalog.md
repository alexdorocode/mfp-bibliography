# ADR-009: Bounded Three-Source Normalized Functional Catalog (Post-v0.3.0)

- **Status**: Accepted
- **Date**: 2026-11-26
- **Deciders**: Scientific Lead, Repository Maintainers

## Context

Candidate release `v0.3.0` (`releases/mfp-catalog-candidate-v0.3.0/`) provides an immutable five-source accession-first catalog (2,962 source records; 2,322 protein entities under `MFPB_PROTEIN_ID_V1`), in which MoonProt and PlantMP lack extracted functional statements and literature references, and MultitaskProtDB-II retains only raw unparsed text.

A 20-record pilot (`specs/functional-normalization-pilot/`) validated relational claim/GO schemas (`MFPB_FUNCTIONAL_CLAIM_V1`, `MFPB_SOURCE_GO_ANNOTATION_V1`, `functional_coverage.schema.json`) and three source adapters (`functional_claims_moonprot.py`, `functional_claims_multitask.py`, `functional_claims_plantmp.py`). Separately, the Gate 4 audit (`docs/reports/three-source-inventory-audit-report.md`) and `data/curated/audit/three_source_quarantine_register.csv` reconciled the exact three-source perimeter in `v0.3.0`:
- **Total three-source records**: 1,508 (`702` MoonProt, `694` MultitaskProtDB-II, `112` PlantMP).
- **Authoritative syntax quarantines (`accession_syntax` / `invalid_uniprot_accession_syntax`)**: **62 records** (`61` MoonProt, `1` PlantMP, `0` MultitaskProtDB-II). Earlier exploratory notes mentioning "17 Multitask anomalies" referred to an off-by-one (`-1`) miscount of MultitaskProtDB-II's **18** legitimate intra-source multiplicity records (`9` entities × `2` records each, classified as `multiplicity_unclassified` in `three_source_quarantine_register.csv` and corrected in `three-source-inventory-audit-report.md` §5), not syntax quarantines.
- **Eligible records**: 1,446 (`641` MoonProt, `694` MultitaskProtDB-II, `111` PlantMP).

Meanwhile, `EXP-THREE-SOURCE-QUICKGO-001` has been formally paused at `T06/GATE-B` (`specs/three-source-quickgo-experiment/tasks.md`), shifting priority to completing an integrated, normalized three-source catalog from the frozen snapshots.

## Decision

We propose a bounded, offline-reproducible **Three-Source Normalized Functional Catalog** (`MFP_ThreeSourceNormalized`) covering all **1,508** frozen records of MoonProt, MultitaskProtDB-II, and PlantMP:

1. **Relational Canonical Tables + Inspection View**:
   - Canonical relational tables preserving multiplicity (`claims`, `source_go_annotations`, `coverage`).
   - A derived, non-lossy `F1/F2` inspection view (`1` row per `(protein_id, source_id, source_record_id)`) with a mandatory `role_semantics` column documenting that MoonProt `F1`/`F2` reflect entry display order (`functions[0]`, `functions[1]`), not `canonical`/`moonlighting` status.
2. **Quarantine Preservation**:
   - The 62 syntax-quarantined records remain explicitly referenced via `three_source_quarantine_register.csv` (`coverage_status = "unresolved_identity"`, `protein_id = null`, `quarantine_status = "pending_quarantine_review"`), never silently dropped or heuristically repaired. All 62 quarantined records still have their functional claims extracted with `protein_id = null` and `quarantine_status = "pending_quarantine_review"`, linked by `source_record_id`, without repairing any accession or creating any protein entity.
3. **Source-Native Semantics**:
   - PlantMP certainty categories (`confirmed`, `likely`, `predicted`) are preserved without excluding `likely` or `predicted` records.
   - Reference granularity (`linked_reference_ids` for MoonProt function-level PMIDs; `record_reference_ids` for Multitask/PlantMP record-level references) is preserved without promotion.

## Scope

- **Inputs**: Frozen artifacts in `data/raw/moonprot/` (702 HTML), `data/raw/multitaskprotdb-ii/proteins.csv` (694 rows), `data/raw/plantmp/PlantMP_all.csv` (112 rows), `releases/mfp-catalog-candidate-v0.3.0/`, and `data/curated/audit/three_source_quarantine_register.csv`.
- **Outputs**: Isolated versioned artifacts (e.g. `data/processed/three_source_normalized/`), leaving `releases/mfp-catalog-candidate-v0.3.0/`, `data/raw/`, `data/curated/audit/`, and `data/interim/pilot/` completely immutable.

## Out of Scope (Deferred)

- **Biological & Structural Metadata Deferred (Required Downstream for PEC)**: Protein amino acid sequences, MoonProt organism extraction, PDB identifiers (`PDBs`, `PDB_UniProt`), `Models`, `Human_Disease`, `Drugs`, `Induction`, and `Long_Description` are explicitly deferred from this MVP; they remain required for downstream Protein Embedding Classifier (PEC) benchmark construction in subsequent increments/repositories.
- MoonDB and MultifacetedProtDB functional normalization (`TASK-06` remains deferred).
- Live database or network access (`EXP-THREE-SOURCE-QUICKGO-001` paused at `T06/GATE-B`).
- Gold/ground-truth biological adjudication (`DEC-21`, `B0.5`, `MFP_GroundTruthSeed`, `MFP_GroundTruthData`).
- ML training, NMF negative control sets, or PEC benchmarks (`ADR-001`).

## Consequences

- Delivers a complete, auditable three-source functional claim and reference inventory without conflating extraction with biological adjudication.
- Provides a clean, versioned upstream foundation for future Gold curation (`B0.5`) and downstream PEC metadata enrichment.

## Relationship to Existing ADRs

- **ADR-006 (Accepted)**: Preserved verbatim. MoonProt `known_absent` (MPID 103) and `unresolved` (MPIDs 542, 543, 626) remain coverage-only status rows and never create protein entities or functional claims.
- **ADR-007 (Accepted)**: Satisfies ADR-007's four post-v1 conditions, each verified explicitly as follows:
  1. *Versioned relation schema*: Verified via Draft 2020-12 JSON Schema checks (`functional_claims.schema.json`, `source_go_annotations.schema.json`, `functional_coverage.schema.json`, and `F1/F2` view schema) separating protein identity, source record, claim, GO term, and reference.
  2. *Per-relation provenance*: Verified via non-null provenance fields (`source_id`, `source_record_id`, `raw_file_path`, `raw_row_or_url`, `extraction_method`) and strict enforcement of `linked_reference_ids` vs `record_reference_ids` separation.
  3. *Source-native identifiers without invention*: Verified by deterministic ID derivation, zero synthetic GO/PMID fabrication, and explicit `protein_id = null` / quarantine linkage for the 62 syntax quarantines.
  4. *Byte-stable reproduction & offline gates*: Verified by double execution under `PYTHONHASHSEED=0` and `42` with matching SHA-256 digests, offline `pytest` suite, and population-wide extraction completeness checks.
- **ADR-008 (Superseded upon acceptance of ADR-009)**: `ADR-008` was scoped to the 20-record pilot; upon accepting `ADR-009`, `ADR-008` transitions to `Superseded` while preserving the 20-record pilot results as valid historical deliverables.

## Review Criteria

1. 100% denominator accounting across all 1,508 source records (`1,446` eligible + `62` syntax quarantines).
2. Population-wide extraction completeness verified (MoonProt `Function N` blocks == extracted claims per HTML; Multitask/PlantMP non-empty fields == extracted claims per row, including the 62 quarantined records with `protein_id = null`).
3. Stratified manual/scripted fidelity audit passed against raw HTML/CSV files.
4. Byte-identical reproduction across `PYTHONHASHSEED=0` and `42`.
5. All three human decisions resolved: official name `MFP_ThreeSourceNormalized`, quarantine claim extraction with `protein_id = null` and `quarantine_status = pending_quarantine_review`, and `ADR-008` marked `Superseded` upon accepting `ADR-009`.

## Follow-up / Implementation Status

- **2026-11-26**: `MFP_ThreeSourceNormalized` MVP (`T01–T05`) was executed offline across all 1,508 records, verified (`V01–V05` and additional read-only verification checks `1–5` all passed), and formally accepted (`manifest.json` SHA-256: `58de798dae24dd447272b888315fba3e84ec5942b20b613fdc70a7757d50f634`).
