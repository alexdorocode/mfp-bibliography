# Verification Checklist: `MFP_ThreeSourceNormalized` v1

- **Status**: NOT RUN (Draft Contract Only — Zero Tasks Executed)
- **Governing Spec**: [spec.md](spec.md)

## Planned Verification Gates (`D10` Researcher Checklist)

- [ ] **V01 — Dedicated v1 JSON Schema Conformance (Draft 2020-12)**
  - Validate all 4 CSVs (`three_source_claims.csv`, `three_source_go_annotations.csv`, `three_source_coverage.csv`, `three_source_f1_f2_view.csv`) against their dedicated v1 schemas.
- [ ] **V02 — Denominator, Quarantine & Multiplicity Reconciliation**
  - Verify `1,508` coverage rows (`1,446` `accession_syntax_valid` [`1,445` `claims_extracted` + `1` `parse_failure` at `moonprot_288`] + `62` `quarantined_syntax_invalid`), `has_intra_source_multiplicity == true` for all `68` cases, and `is_shared_na_bucket == true` for all `46` MoonProt `"NA"` rows.
- [ ] **V03 — Derived GO Aspect & `UNASSESSED` Evidence Invariants (`D07`, `D08`)**
  - Verify `go_id` and source `go_aspect` are never overwritten, `derived_go_aspect` + `ontology_snapshot_id` match the pinned ontology snapshot, and all `18,216` null `evidence_raw` rows emit `evidence_status = "UNASSESSED"` with zero inferred Evidence Codes.
- [ ] **V04 — Non-Inclusion Invariants (`D01`, `D09`)**
  - Verify zero QuickGO, MoonDB, MultifacetedProtDB, or sequence/hash columns exist.
- [ ] **V05 — Byte-Stable Reproducibility & Immutability**
  - Verify `PYTHONHASHSEED=0` vs `42` produce identical `checksums.sha256` and `data/raw/`, `releases/mfp-catalog-candidate-v0.3.0/`, and `data/curated/audit/` remain byte-identical.
