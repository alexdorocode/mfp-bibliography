# PostgreSQL Database Cohort Profiling Report: `MFP_QuickV1` (GATE-B)

- **Initiative Identifier**: `EXP-THREE-SOURCE-QUICKGO-001`
- **Execution Date**: 2026-11-25
- **Execution Authority**: Explicit GATE-B Authorization from Scientific Lead (Turn 10)
- **Target System**: PostgreSQL on `localhost:5432`, Database: `MFP_QuickV1`, Role: `usuario`
- **Transaction Mode**: `REPEATABLE READ READ ONLY` (Single session, committed cleanly)
- **Cumulative Wall-Clock Execution Time**: 0.407s (Budget: 60.0s)
- **Status**: **GATE-B COHORT PROFILING COMPLETED (100% INVARIANTS SATISFIED)**

---

## 1. Executive Summary

Bounded read-only cohort profiling was executed against the local `MFP_QuickV1` PostgreSQL database for the 1,162 unique query accessions derived from candidate release `v0.3.0` across the three in-scope sources (`SRC_MOONPROT`, `SRC_MULTITASKPROTDB_II`, `SRC_PLANTMP`).
All eight query blocks (B1, B2, B3a, B3b, B4, B5, B6, B7) executed successfully within a single read-only transaction without query modification, connection retries, or temporary tables.
All Stage 1 preflight checks, Stage 2 intermediate assertions (Checks 2.1 through 2.7), and Stage 3 deliverable validations passed.

### Key Scientific and Technical Findings
1. **Cohort Linkage & Coverage Breakdown (Query B1)**:
   - **`annotated_in_database`**: 1014 accessions (87.3%), 1014 distinct database proteins resolved.
   - **`unlinked_in_database`**: 133 accessions (11.4%), 0 distinct database proteins resolved.
   - **`zero_annotations_found`**: 15 accessions (1.3%), 15 distinct database proteins resolved.
2. **Physical Annotations & Counting Units (Query B2)**:
   - Total distinct physical annotation rows for cohort: **34655**.
   - Total distinct GO terms linked to cohort: **4943**.
   - Resolved database proteins: **1029**.
   - Excess alias accessions: **0** across **0** convergent protein records (0 accessions).
3. **Nested Evidence Filtering Tiers (Query B3b)**:
   - **`ALL`**: 34655 rows, 1014 proteins, 4943 GO terms.
   - **`EXP_CLASSIC`**: 16357 rows, 688 proteins, 3225 GO terms.
   - **`EXP_HIGH`**: 17375 rows, 697 proteins, 3249 GO terms.
   - **`EXP_HIGH_HTP_ONLY`**: 1018 rows, 292 proteins, 81 GO terms.
4. **Repeated Support Analysis (Query B6)**:
   - Repeated support groups where `publication_id IS NULL`: **0** groups, containing **0** rows (**0** excess duplicate support rows).

---

## 2. Execution Parameters & Measured Statement Timings

| Operation / Query Block | Description | Measured Duration | Timeout Safeguard | Status |
|---|---|---|---|---|
| **Preamble** | Transaction start & session parameters | 0.021s | 15s session | SUCCESS |
| **Query B1** | Coverage status classification | 0.022s | 15s statement | SUCCESS |
| **Query B2** | Counting units & alias convergence | 0.050s | 15s statement | SUCCESS |
| **Query B3a** | Raw evidence code distribution | 0.054s | 15s statement | SUCCESS |
| **Query B3b** | Mandatory nested policy totals | 0.082s | 15s statement | SUCCESS |
| **Query B4** | GO aspect token distribution | 0.054s | 15s statement | SUCCESS |
| **Query B5** | Reference format & completeness | 0.057s | 15s statement | SUCCESS |
| **Query B6** | Repeated support under NULL publication | 0.004s | 15s statement | SUCCESS |
| **Query B7** | 8-field per-accession table | 0.058s | 15s statement | SUCCESS |
| **Commit** | Clean transaction commit & disconnect | 0.003s | 2.0s grace | SUCCESS |
| **Total** | Cumulative execution wall-clock | **0.407s** | **60.0s budget** | **PASS** |

---

## 3. Tabular Results for Query Blocks B1–B6

### 3.1 Query B1: Coverage Status Breakdown

| Coverage Status | Accession Count | Pct of Cohort | Distinct Resolved Proteins |
|---|---|---|---|
| `annotated_in_database` | 1014 | 87.26% | 1014 |
| `unlinked_in_database` | 133 | 11.45% | 0 |
| `zero_annotations_found` | 15 | 1.29% | 15 |

### 3.2 Query B2: Counting Units & Global Totals

| Metric Name | Value | Meaning |
|---|---|---|
| `query_accessions_count` | 1162 | Denominator query accessions |
| `matched_accessions_count` | 1162 | Accessions matched in `public.accession` |
| `resolved_accessions_count` | 1029 | Accessions resolving to non-null `protein.id` |
| `distinct_resolved_proteins_count` | 1029 | Unique protein entities resolved in database |
| `convergent_proteins_count` | 0 | Proteins resolved from >1 cohort accession |
| `convergent_accessions_count` | 0 | Total cohort accessions involved in convergence |
| `excess_alias_accessions_count` | 0 | Excess accession aliases ($N_{res} - N_{prot}$) |
| `distinct_annotation_rows_count` | 34655 | Physical annotation rows in `protein_go_term_annotation` |
| `distinct_go_terms_count` | 4943 | Distinct Gene Ontology terms in annotations |

### 3.3 Query B3a: Raw Evidence Code Distribution

| Raw Evidence Code | Evidence Classification | Annotation Rows | Distinct Proteins | Distinct GO Terms |
|---|---|---|---|---|
| `IDA` | `EXP_CLASSIC` | 6719 | 633 | 2008 |
| `IPI` | `EXP_CLASSIC` | 5720 | 497 | 253 |
| `IMP` | `EXP_CLASSIC` | 2449 | 427 | 1459 |
| `EXP` | `EXP_CLASSIC` | 1061 | 303 | 244 |
| `IGI` | `EXP_CLASSIC` | 205 | 93 | 171 |
| `IEP` | `EXP_CLASSIC` | 203 | 85 | 128 |
| `HDA` | `EXP_HIGH_HTP` | 969 | 282 | 71 |
| `HTP` | `EXP_HIGH_HTP` | 35 | 34 | 2 |
| `HMP` | `EXP_HIGH_HTP` | 10 | 10 | 7 |
| `HEP` | `EXP_HIGH_HTP` | 4 | 4 | 3 |
| `IEA` | `RECOGNIZED_NON_EXPERIMENTAL` | 9183 | 1010 | 2760 |
| `IBA` | `RECOGNIZED_NON_EXPERIMENTAL` | 2716 | 632 | 1082 |
| `ISO` | `RECOGNIZED_NON_EXPERIMENTAL` | 1513 | 63 | 871 |
| `ISS` | `RECOGNIZED_NON_EXPERIMENTAL` | 1432 | 297 | 900 |
| `TAS` | `RECOGNIZED_NON_EXPERIMENTAL` | 1261 | 309 | 530 |
| `NAS` | `RECOGNIZED_NON_EXPERIMENTAL` | 786 | 220 | 349 |
| `RCA` | `RECOGNIZED_NON_EXPERIMENTAL` | 143 | 44 | 67 |
| `IC` | `RECOGNIZED_NON_EXPERIMENTAL` | 106 | 62 | 51 |
| `ISM` | `RECOGNIZED_NON_EXPERIMENTAL` | 93 | 85 | 10 |
| `ISA` | `RECOGNIZED_NON_EXPERIMENTAL` | 29 | 16 | 5 |
| `ND` | `RECOGNIZED_NON_EXPERIMENTAL` | 18 | 14 | 3 |

### 3.4 Query B3b: Nested Policy Totals

| Policy Identifier | Description | Annotation Rows | Distinct Proteins | Distinct GO Terms |
|---|---|---|---|---|
| `ALL` | All evidence codes | 34655 | 1014 | 4943 |
| `EXP_CLASSIC` | 6 classical experimental codes | 16357 | 688 | 3225 |
| `EXP_HIGH` | 11 experimental codes (classic + HTP) | 17375 | 697 | 3249 |
| `EXP_HIGH_HTP_ONLY` | High-throughput exclusive codes | 1018 | 292 | 81 |

### 3.5 Query B4: GO Aspect Distribution in `public.go_terms`

| Raw Category Token | Annotation Rows | Distinct GO Terms | Distinct Proteins |
|---|---|---|---|
| `P` | 11088 | 2965 | 955 |
| `C` | 9605 | 618 | 936 |
| `F` | 8897 | 1180 | 985 |
| `molecular_function` | 4862 | 40 | 475 |
| `biological_process` | 163 | 106 | 114 |
| `cellular_component` | 40 | 34 | 32 |

### 3.6 Query B5: Reference Format and Completeness Distribution

| Publication Format Category | Annotation Rows | Distinct Publication Tokens | Distinct Proteins |
|---|---|---|---|
| `BARE_NUMERIC_PMID` | 18841 | 7383 | 699 |
| `GO_REF_CURIE` | 15185 | 29 | 1014 |
| `NULL_REFERENCE` | 629 | 0 | 254 |

### 3.7 Query B6: Repeated Support Analysis (`publication_id IS NULL`)

| Metric | Value | Interpretation |
|---|---|---|
| Repeated Support Groups | 0 | Unique `(protein_id, go_id, evidence_code)` tuples with >1 NULL pub row |
| Rows in Repeated Groups | 0 | Total physical annotation rows belonging to repeated groups |
| Excess Rows Count | 0 | Duplicate support rows beyond the primary instance |
| Maximum Group Size | 0 | Largest multiplicity observed for a single NULL-pub tuple |

---

## 4. Source-Level Coverage Breakdown (Derived from B7)

In strict compliance with Decision Q3-B and Section 4.2 of [plan.md](../../specs/three-source-quickgo-experiment/plan.md), source-level metrics are derived via exact token matching from `quickgo_cohort_coverage_profile.csv`.
Per-accession annotation counts are summed strictly as **Accession–Annotation Associations** ($N_{assoc,source}$); distinct physical annotation counts and distinct GO term counts cannot be summed across accessions due to alias convergence and cross-accession GO term sharing.

| Source Identifier | Total Accessions | Annotated | Zero Annots | Unlinked | Absent | Accession–Annot Associations ($N_{assoc}$) |
|---|---|---|---|---|---|---|
| `SRC_MOONPROT` | 641 | 579 | 1 | 61 | 0 | 19798 |
| `SRC_MULTITASKPROTDB_II` | 685 | 590 | 11 | 84 | 0 | 22618 |
| `SRC_PLANTMP` | 109 | 104 | 4 | 1 | 0 | 1824 |

---

## 5. Summary of Evaluated Machine-Checkable Reconciliation Checks

| Check ID | Description | Expected Value / Relationship | Observed Value | Verdict |
|---|---|---|---|---|
| **Check 1.1** | Candidate input 3-source rows & SHA-256 | 1,508 rows, `89daf82e254c0294...` | 1,508 rows, confirmed | **PASS** |
| **Check 1.2** | Syntax quarantine rows & SHA-256 | 62 rows, `4870ce2f1f92dc46...` | 62 rows, confirmed | **PASS** |
| **Check 1.3** | Eligible records & unique accessions | 1,446 records -> 1,162 unique accessions | 1,446 -> 1,162, 100% regex valid | **PASS** |
| **Check 1.4** | Unique membership pairs & distribution | 1,435 pairs (641 / 685 / 109) | 1,435 pairs confirmed | **PASS** |
| **Check 1.5** | Cohort CSV serialization SHA-256 | `e8920e6aa6889289...` | Confirmed | **PASS** |
| **Check 1.6** | Pre-connection collision guard | Zero destination files exist | Clean | **PASS** |
| **Check 2.1** | B1 total accessions & absent protein count | Total = 1,162; absent resolved = 0 | Total = 1,162; absent = 0 | **PASS** |
| **Check 2.2** | B2 counting units reconcile with B1 | $N_{res} = N_{prot} + N_{alias}$ ($N_{alias} \ge 0$) | 1029 = 1029 + 0 | **PASS** |
| **Check 2.3** | B3 nested policies & partition identity | $N_{rows,B3a} = N_{rows,ALL} = N_{rows,B2}$; $N_{prot,ALL} + N_{prot,zero} \equiv N_{prot,B2}$ | Verified exact equality across all tiers | **PASS** |
| **Check 2.4** | B4 aspect rows sum | $\sum N_{rows,B4} = N_{rows,B2}$ | Sum = 34655 confirmed | **PASS** |
| **Check 2.5** | B5 reference format rows sum | $\sum N_{rows,B5} = N_{rows,B2}$ | Sum = 34655 confirmed | **PASS** |
| **Check 2.6** | B6 repeated support accounting | $N_{rows} = N_{groups} + N_{excess}$ ($N_{groups} > 0 \implies max \ge 2$) | 0 = 0 + 0 | **PASS** |
| **Check 2.7** | B7 8-field table bijection & associations | 1,162 rows, zero-annot guard, $N_{assoc} \ge N_{annot,distinct}$ | 1,162 rows, bijection valid, $N_{assoc} \ge N_{annot}$ | **PASS** |

---

## 6. Operational Limitations and Scientific Invariants

1. **Absence of NOT-Modifier in QuickGO Schema (Decision Q6-B)**:
   - As confirmed by GATE-A metadata inspection, `protein_go_term_annotation` contains no `qualifier` column.
   - Negative annotations (e.g. `NOT contributes_to`) cannot be distinguished from positive assertions within this schema snapshot. Decision Q6-B remains formally PENDING before scientific capture acceptance.
2. **Non-Additivity of Source Counts**:
   - Summing source accession counts ($641 + 685 + 109 = 1,435$) exceeds unique cohort accessions ($1,162$) by 273 because 269 accessions are claimed by multiple sources.
   - Summing distinct GO terms across sources or accessions is mathematically invalid. GATE-B provides per-accession deliverables; fully deduplicated source-level annotations are deferred to pipeline execution.
3. **Scope Boundary**:
   - This profiling report does not calculate scientific concordance, evaluate moonlighting mechanisms, or authorize pipeline implementation.
