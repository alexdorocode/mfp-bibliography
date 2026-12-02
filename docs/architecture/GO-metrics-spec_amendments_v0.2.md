# Proposed Amendments to DOC-SPEC-GO-METRICS-V1 and Resolution Proposals for DEC-MET-01..06 (v0.2)

- **Status**: Proposed. Patch proposal, not an edit of the existing specification.
- **Date**: 2026-12-01
- **Target**: `docs/architecture/go-metrics-specification.md` (`DOC-SPEC-GO-METRICS-V1`, "recovered analytical design proposed, pending scientific and implementation review")
- **Adoption path**: ADR-011 (proposed) plus the SDD package `specs/go-metrics-descriptive/`. Accepted ADRs are not edited.
- **Convention note**: adoption by the project lead is convention acceptance only; scientific validation requires thesis-advisor sign-off.
- **Changelog**: v0.2: DEC-MET-02 uses GPI 236 for the reviewed universe; DEC-MET-06 resolved to this repository; added A9 and A10.

## 1. Resolution proposals

| ID | Question | Proposed resolution | Rationale |
|---|---|---|---|
| DEC-MET-01 | GO release and relations | `go-basic.obo` data-version 2026-07-26 (SHA-256 `b08d45b268b8c24ccb2513dbbbc7d4df9f6521c099b413f79eb31e06e0fa3bcc`). v1 uses is_a only for MBL, Wang and IC propagation; part_of is a sensitivity | Pairs with GOA release 236 (header go-version 2026-07-26); simplest reproducible baseline |
| DEC-MET-02 | IC reference population and unit | GAF 236 restricted to DB = UniProtKB and to accessions with `db_subset` Swiss-Prot in GPI 236; unit = distinct protein with at least one valid annotation in the aspect; is_a propagation; NOT excluded; IC_ALL, IC_EXP_CLASSIC and IC_EXP_HIGH from the same file | Same universe isolates the evidence effect; BioData (experimental-only GO) cannot yield IC_ALL |
| DEC-MET-03 | MBL variant | DCA depth difference; any negative value is INVALID_OUTPUT; BFS shortest path as sensitivity | Matches the primary formulation; avoids the external fallback defect |
| DEC-MET-04 | Lin zero denominator | Null with status ZERO_IC_DENOMINATOR | No imputation |
| DEC-MET-05 | NPMI thresholds | Keep n >= 5 and pair coverage >= 0.80 as provisional; compute only when met; exploratory | Not statistically justified yet |
| DEC-MET-06 | Hosting | This repository, as an isolated subpackage under ADR-011 | Governance infrastructure and data proximity; ML boundary of ADR-001 unchanged |

## 2. Proposed additions

**A1. Term-level descriptors.** Per term and protein: depth, IC, minimum, mean and maximum distance to the other terms of the same set and aspect, and to the terms of the other function.

**A2. Role-contrast estimands.** Function-pair distance D_AB (mean over pairs a in A, b in B); within-protein permutation null preserving set sizes after removing shared terms; estimability (at least 3 pooled terms, both sets non-empty, non-zero null variance); the per-protein percentile is descriptive, not a p-value; cohort tests are pre-specified in the study sheet.

**A3. Aspect resolution.** When a source gives no aspect, use the namespace of the resolved term. Text-based inference stays prohibited.

**A4. Roots.** Confirm exclusion of the three aspect roots from scoring sets; report root fraction per source and field.

**A5. Evidence naming.** EXP_CONVENTIONAL equals EXP_CLASSIC (6 codes); EXP_EXTENDED equals EXP_HIGH (11 codes); ALL is the controlled set of recognized codes with ND excluded from scoring sets; unrecognized codes are quarantined and reported.

**A6. Source asymmetry.** If one function's annotations carry evidence codes and the other's do not (MultitaskProtDB-II: 99.07% versus 1.04%), evidence filtering is not applied to that comparison and a count-matched reduction control is mandatory.

**A7. Ancestor-descendant diagnostic.** Always report the fraction of compared pairs that are ancestor-descendant.

**A8. Observed defects to record.** (i) The CBBIO fallback for MBL can return a negative value (static inspection, lines 537-550 of `CBBIO/GO.py`; not executed). (ii) The ADR-009 catalog contains a parser artifact in evidence_raw (`ATP:carbamate`, annotation `MFP:SGA:MULTITASKPROTDB_II:0dc3d1ce2f19a4ab`). Corrections go into new derived versions, not frozen artifacts.

**A9. GAF 2.2 parsing.** Column 4 holds the relation; NOT is detected by splitting on `|`. Column 1 must be UniProtKB; ComplexPortal and RNAcentral rows are ignored; isoform identifiers (column 17) collapse to the canonical accession.

**A10. Term-resolution gate.** If more than 1% of annotation rows (perimeter proteins or Swiss-Prot universe) carry GO ids absent from the OBO or obsolete without replacement, results are flagged as degraded and a decision is required before interpretation. Unresolved terms are excluded and reported, never remapped by heuristics.

## 3. Items left open

Replicate counts of the historical downsampling protocol and PRNG for that protocol (this increment fixes its own: seed 20261201, PCG64); conjunction semantics for multi-reference annotations; handling of newly created evidence codes.
