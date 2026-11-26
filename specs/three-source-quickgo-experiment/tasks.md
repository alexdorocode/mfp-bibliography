# Task Breakdown: Three-Source Bibliography–QuickGO Concordance Experiment

- **Proposed Identifier**: `EXP-THREE-SOURCE-QUICKGO-001`
- **Version**: 1.3 — Final Reconciled Task Breakdown (Pre-Execution Review & Protocol Finalization)
- **Date**: 2026-11-24
- **Project**: `mfp-bibliography` (supporting the PEC research programme)
- **Status**: PAUSED AT T06/GATE-B (Formal Task Breakdown for Review; T07–T24 Not Authorized)
- **Basis**: Scope defined in [docs/roadmap/three_source_quickgo_experiment_v0_1_en.md](../../docs/roadmap/three_source_quickgo_experiment_v0_1_en.md), revised under ratified human decisions (Questions 1–11), technical review corrections (Sections 3–13), and grounded in repository evidence from candidate release `v0.3.0`, Gate 4 audit deliverables, completed GATE-A database inspection ([docs/reports/quickgo_database_schema_inspection.md](../../docs/reports/quickgo_database_schema_inspection.md)), and historical pilot implementations ([quickgo_concordance.py](../../src/mfp_bibliography/quickgo_concordance.py), [go_aspect_enrichment.py](../../src/mfp_bibliography/go_aspect_enrichment.py)).

---

## 1. Task Management Invariants & Operational Rules

### 1.1 Status Conventions
- `[ ]` (Unchecked): Pending authorization, dependency completion, or execution.
- `[x]` (Checked): Formally completed, verified by inspectable repository evidence, and approved.
- Checkboxes indicate verified completion with concrete evidence; they are never checked in advance as mere intention.

### 1.2 Explicit Write Boundaries
Every implementation task specifies an exhaustive, bounded list of allowed files:
- **Universal Invariant**: No task may create, edit, or delete files outside its declared write boundary.
- **Immutable Perimeters**: No task may modify `releases/`, `data/raw/`, `data/curated/audit/`, or `data/interim/pilot/`.
- **Git Restrictions**: No task authorizes `git add`, `git commit`, `git push`, branch switching, or history rewriting.

### 1.3 Stop Conditions
Execution must abort immediately if:
1. An attempt is made to query literal `"NA"`, `MFP:U:3326c4b6cefa9550`, or any of the 62 quarantined accession strings in `MFP_QuickV1`.
2. A live network connection or database connection is attempted without explicit written user authorization.
3. A task attempts to write outside its approved write boundary.
4. An automated test fails, or a cryptographic checksum does not match expected baseline digests.
5. Cohort derivation produces any count mismatch against expected reconciliation invariants (1,508 total, 62 quarantined, 1,446 eligible, 1,162 unique).
6. A database query exceeds the 15-second statement timeout, 5-second lock timeout, or the 60-second total execution budget (with up to 2.0s cancellation grace period).
7. Any of the 15 machine-checkable reconciliation assertions (including Check 1.6 pre-connection collision guard, Check 2.3 protein-count identities, and Check 2.7 alias equality condition) fails during GATE-B profiling.
8. Any target destination artifact (`query_cohort_accessions.csv`, `quickgo_cohort_coverage_profile.csv`, `quickgo_cohort_profiling_report.md`, `quickgo_profiling_manifest.json`) already exists on disk prior to database connection, triggering the pre-connection collision guard.

---

## 2. Phase 1: Specification Reconciliation & Governance

- [x] **T01 — Reconcile Master Specification Package and Database Protocol**
  * **Objective**: Reconcile [spec.md](spec.md), [plan.md](plan.md), [tasks.md](tasks.md), and [verification.md](verification.md) incorporating all ratified human decisions (Questions 1–11) and technical review corrections: aggregated level primary (DEC01), mandatory nested evidence filters with `EXP_HIGH` sensitivity (DEC02), 5-case evaluability matrix (DEC03), quarantine deferral (DEC04), literal GO ID baseline (DEC05), 4 mandatory bibliographic facet subsets (DEC06), completed GATE-A inspection findings (DEC07), and the finalized GATE-B cohort profiling protocol.
  * **Allowed Write Boundary**: `specs/three-source-quickgo-experiment/*.md`
  * **Depends On**: Scope reference [docs/roadmap/three_source_quickgo_experiment_v0_1_en.md](../../docs/roadmap/three_source_quickgo_experiment_v0_1_en.md).
  * **Authorization**: Specification authoring authorized by user directive.
  * **Evidence**: Four reconciled master documents authored with portable repository links, reconciled accounting, and exact catalog queries.

- [x] **T02 — Review and Authorize Proposed Database Metadata Inspection (GATE-A)**
  * **Objective**: Human review of the proposed PostgreSQL metadata catalog inspection protocol in Section 4 of [plan.md](plan.md) and issuance of explicit authorization to execute read-only catalog discovery.
  * **Allowed Write Boundary**: None (Document review / user sign-off).
  * **Depends On**: T01.
  * **Authorization**: Explicit human authorization granted by scientific lead (`Execute the explicitly authorized GATE-A metadata inspection`).
  * **Evidence**: Authorization directive recorded in conversation transcript.

- [x] **T03 — Reconcile and Verify Cohort Derivation Locally (DECISION Q1-B)**
  * **Objective**: Execute local read-only deterministic derivation of the query cohort from candidate release `v0.3.0` (`mfp_source_records.csv`) excluding the 62 syntax quarantine records identified in `three_source_quarantine_register.csv`. Verify row counts, source distributions, 100% regex conformance, stable alphanumeric sort, and compute canonical SHA-256 digests.
  * **Allowed Write Boundary**: Read-only static inspection; document digests in `specs/three-source-quickgo-experiment/*.md`.
  * **Depends On**: T01.
  * **Authorization**: Read-only local derivation authorized under current task.
  * **Evidence**: Verified counts: 1,508 candidate records (702 MoonProt, 694 Multitask, 112 PlantMP); 62 quarantined records (61 MoonProt, 0 Multitask, 1 PlantMP); 1,446 eligible records (641 MoonProt, 694 Multitask, 111 PlantMP); exactly 1,162 unique canonical UniProtKB accessions. Bare text SHA-256: `06ce8304301f2496ba2e20394c7a4fe327d6f6f8d3a7d19ee3a30c92361d52c7`; CSV SHA-256: `e8920e6aa6889289677756ea98f9ec1312ee8c8942f26b2fd87708cb02fdd73d`.

- [x] **T04 — Execute Proposed Read-Only Metadata Inspection of `MFP_QuickV1` (GATE-A)**
  * **Objective**: Execute the 6 catalog queries defined in Section 4 of [plan.md](plan.md) against `MFP_QuickV1` under `READ ONLY` and 15s statement timeout. Document discovered schemas, tables, columns, constraints, and candidate fields for accession, GO ID, aspect, evidence code, modifier, taxon, and provenance.
  * **Allowed Write Boundary**:
    - `docs/reports/quickgo_database_schema_inspection.md`
  * **Depends On**: T02.
  * **Authorization**: Explicit GATE-A authorization granted.
  * **Execution Outcome**: **COMPLETED**. Connection succeeded using the authorized non-interactive batch mechanism. All 6 schema-independent catalog queries executed cleanly in a single `READ ONLY` transaction (committed without error). Discovered 12 tables in schema `public` (4 core GO tables: `accession`, `protein`, `go_terms`, `protein_go_term_annotation`), verified 4-tuple uniqueness constraint `(protein_id, go_id, evidence_code, publication_id)`, and confirmed absence of qualifier, assigned_by, eco_code, and date columns.
  * **Evidence**: Inspection report [docs/reports/quickgo_database_schema_inspection.md](../../docs/reports/quickgo_database_schema_inspection.md) documenting actual schema findings, column data types, foreign keys, and candidate field mappings.

---

## 3. Phase 2: Cohort Profiling Protocol (GATE-B)

- [x] **T05 — Review and Authorize Bounded Cohort Profiling Protocol (GATE-B)**
  * **Objective**: Human review of the finalized GATE-B profiling protocol authored in Section 4 of [plan.md](plan.md) (Queries B1–B7 [exactly 8 query blocks: B1, B2, B3a, B3b, B4, B5, B6, B7; zero optional queries], deadline-safe standard-library `selectors` coprocess orchestration with concurrent bounded stderr draining, RFC 4180 quote-state framing safety, 60s client-side budget with 2s cancellation grace, 8-field per-accession contract, between-block intermediate checks with exact mathematical identities [Check 2.3 protein-count partition and Check 2.7 alias equality condition], pre-connection collision checks across all 4 destinations, failure logging strictly in tasks.md and verification.md without expanding write boundaries, manifest-last publication, and neutral NOT-modifier uncertainty disclosure) and issuance of explicit authorization to execute.
  * **Allowed Write Boundary**: None (Document review / user sign-off).
  * **Depends On**: T03, T04.
  * **Authorization**: Explicit human authorization granted by scientific lead ("You are explicitly authorized to perform T05 sign-off recording and execute one bounded attempt of T06 for: EXP-THREE-SOURCE-QUICKGO-001").
  * **Execution Outcome**: **COMPLETED**. Protocol reviewed, verified against pinned digests (plan.md SHA-256 `3837bad0d6b084612de0e15a7e2468243d3cad90f00bacffbdc833a2e2488e99`, tasks.md SHA-256 `ee783c5c111c6696c77ea6d02bdbb2cb77f7a7db9aa7c614effcbf6dd3ff069c`), and formally approved for execution.
  * **Evidence**: Explicit user instruction in conversation transcript.

- [x] **T06 — Execute Bounded Cohort Profiling Protocol (GATE-B)**
  * **Objective**: Execute the authorized GATE-B profiling protocol against `MFP_QuickV1` under single `REPEATABLE READ READ ONLY` transaction, 15s statement timeout, 5s lock timeout, and 60s total execution budget (+ up to 2.0s cancellation grace). Drive `psql` as a bidirectional coprocess with `selectors`, multiline quote-safe framing, and bounded stderr draining, perform pre-connection collision verification on all 4 destinations, evaluate intermediate reconciliation checks between query blocks, and enforce manifest-last completion semantics. Generate 8-field per-accession coverage profile table, comprehensive technical report, and execution manifest. If failure occurs, delete staging buffers, publish zero data artifacts, and record diagnostics directly in tasks.md and verification.md.
  * **Allowed Write Boundary**:
    - `data/interim/three_source_quickgo/query_cohort_accessions.csv`
    - `data/interim/three_source_quickgo/quickgo_cohort_coverage_profile.csv`
    - `docs/reports/quickgo_cohort_profiling_report.md`
    - `data/interim/three_source_quickgo/quickgo_profiling_manifest.json`
    - `specs/three-source-quickgo-experiment/tasks.md` (tracking record update)
    - `specs/three-source-quickgo-experiment/verification.md` (tracking record update)
  * **Depends On**: T05.
  * **Authorization**: Explicit GATE-B authorization granted for one bounded attempt (Turn 10).
  * **Execution Outcome**: **COMPLETED**. Executed on 2026-11-25. Destination collision check clean across all 4 files. Stage 1 preflight verified (1,508 candidate records, 62 syntax quarantine records, 1,446 eligible records, exactly 1,162 unique canonical accessions, 1,435 membership pairs). Single `REPEATABLE READ READ ONLY` session on `MFP_QuickV1` executed with statement timeout 15s, lock timeout 5s, idle session timeout 15s. All 8 query blocks (B1, B2, B3a, B3b, B4, B5, B6, B7) executed cleanly and committed without error. Cumulative wall-clock database execution time: **0.407s** (budget 60.0s). All 13 reconciliation checks passed (100% invariant satisfaction). Coverage breakdown: 1,014 accessions annotated (87.3%), 133 unlinked (11.4%), 15 zero annotations (1.3%), 0 absent. Counting units: 34,655 distinct physical annotation rows, 4,943 distinct GO terms, 1,029 distinct resolved proteins, 0 excess aliases. Nested policies: ALL = 34,655 rows (1,014 proteins), EXP_CLASSIC = 16,357 rows (688 proteins), EXP_HIGH = 17,375 rows (697 proteins), EXP_HIGH_HTP_ONLY = 1,018 rows (292 proteins). Repeated support where publication_id IS NULL: 0 groups, 0 excess rows. Deliverables staged privately and published in strict sequential order with manifest published strictly LAST.
  * **Evidence**: Four authorized deliverables published and cryptographically verified on disk:
    - [data/interim/three_source_quickgo/query_cohort_accessions.csv](../../data/interim/three_source_quickgo/query_cohort_accessions.csv) (1,162 data rows, SHA-256: `e8920e6aa6889289677756ea98f9ec1312ee8c8942f26b2fd87708cb02fdd73d`)
    - [data/interim/three_source_quickgo/quickgo_cohort_coverage_profile.csv](../../data/interim/three_source_quickgo/quickgo_cohort_coverage_profile.csv) (1,162 data rows, 8 fields, SHA-256: `aa0d352b559b8336564e14fb12b93c51d78ce808892ff3604f9f3e3487537507`)
    - [docs/reports/quickgo_cohort_profiling_report.md](../../docs/reports/quickgo_cohort_profiling_report.md) (Comprehensive technical report, SHA-256: `bfddaf0c6cc0367e95d5d7b5b3e156694bf39222e9aaf2bf6b49ad41777eb7be`)
    - [data/interim/three_source_quickgo/quickgo_profiling_manifest.json](../../data/interim/three_source_quickgo/quickgo_profiling_manifest.json) (Published strictly last, SHA-256: `a64cfe3e90769aba566da600852e5049e194ba418cd6cc33c7adc9797f381879`)

---

## 4. Phase 3: Bounded Snapshot Export (GATE-C)

- [ ] **T07 — Review and Authorize Bounded Snapshot Export (GATE-C)**
  * **Objective**: Human review of profiling findings in `quickgo_cohort_profiling_report.md`, review of the NOT-modifier provenance disclosure (Decision Q6-B), and explicit authorization to execute raw capture export.
  * **Allowed Write Boundary**: None (Document review / user sign-off).
  * **Depends On**: T06.
  * **Authorization**: Explicit GATE-C authorization required.
  * **Evidence**: Explicit user directive in conversation transcript.

- [ ] **T08 — Execute Bounded SQL Extraction for 1,162 Accessions**
  * **Objective**: Execute the approved, bounded SQL query exporting QuickGO annotations and query coverage status for the 1,162 query accessions into raw interim CSVs.
  * **Allowed Write Boundary**:
    - `data/interim/three_source_quickgo/raw_quickgo_annotations.csv`
    - `data/interim/three_source_quickgo/raw_quickgo_coverage.csv`
  * **Depends On**: T07.
  * **Authorization**: Explicit GATE-C authorization required.
  * **Evidence**: Output CSVs generated with recorded row counts and SHA-256 digests.

- [ ] **T09 — Validate QuickGO Raw Capture & Generate Capture Manifest**
  * **Objective**: Validate raw capture tables using [src/mfp_bibliography/quickgo_raw_validator.py](../../src/mfp_bibliography/quickgo_raw_validator.py) against `raw_quickgo_annotations.schema.json` and `raw_quickgo_coverage.schema.json`.
  * **Allowed Write Boundary**:
    - `data/interim/three_source_quickgo/quickgo_capture_manifest.json`
  * **Depends On**: T08.
  * **Authorization**: Scoped validation authorization required.
  * **Evidence**: Validator exit code 0; manifest recording input/output checksums and query state distributions.

---

## 5. Phase 4: Source Extraction Adapters & Aspect Enrichment

- [ ] **T10 — Generalize MultitaskProtDB-II Extraction Adapter**
  * **Objective**: Connect [src/mfp_bibliography/functional_claims_multitask.py](../../src/mfp_bibliography/functional_claims_multitask.py) to `data/raw/multitaskprotdb-ii/proteins.csv` to extract canonical and moonlighting GO terms, record-level PubMed citations, and provenance keys for all 694 records (0 quarantined).
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/functional_claims_multitask.py`
    - `tests/test_functional_claims_multitask.py`
    - `data/interim/three_source_quickgo/source_go_annotations_multitask.csv`
  * **Depends On**: T03.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: 100% test pass asserting schema conformance against `source_go_annotations.schema.json`.

- [ ] **T11 — Generalize PlantMP Extraction Adapter**
  * **Objective**: Connect [src/mfp_bibliography/functional_claims_plantmp.py](../../src/mfp_bibliography/functional_claims_plantmp.py) to `data/raw/plantmp/PlantMP_all.csv`, isolating quarantined record `plantmp_order_30`, and parsing BP and MF GO terms for the 111 eligible records, tagging absence of CC terms and uncurated evidence as `UNASSESSED`.
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/functional_claims_plantmp.py`
    - `tests/test_functional_claims_plantmp.py`
    - `data/interim/three_source_quickgo/source_go_annotations_plantmp.csv`
  * **Depends On**: T03.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: Unit test asserting 0 false CC terms and proper missing-evidence classification.

- [ ] **T12 — Implement MoonProt HTML Batch Extraction Runner**
  * **Objective**: Connect [src/mfp_bibliography/functional_claims_moonprot.py](../../src/mfp_bibliography/functional_claims_moonprot.py) to all 702 HTML files in `data/raw/moonprot/`, isolating the 61 quarantined syntax records, extracting unlinked page-level GO terms (`functional_facet = UNASSIGNED`) and explicit function assertions for the 641 eligible records.
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/functional_claims_moonprot.py`
    - `tests/test_functional_claims_moonprot.py`
    - `data/interim/three_source_quickgo/source_go_annotations_moonprot.csv`
  * **Depends On**: T03.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: Automated validation against `source_go_annotations.schema.json` across all eligible records.

- [ ] **T13 — Full-Perimeter Aspect Enrichment with Pinned Ontology Snapshot**
  * **Objective**: Execute [src/mfp_bibliography/go_aspect_enrichment.py](../../src/mfp_bibliography/go_aspect_enrichment.py) over the consolidated source annotations using pinned OBO snapshot `releases/2026-01-23` (SHA-256: `eee63704b...`), mapping unannotated terms to `BP`, `MF`, or `CC` namespaces, while strictly maintaining original GO IDs in the literal comparison baseline.
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/go_aspect_enrichment.py`
    - `tests/test_go_aspect_enrichment.py`
    - `data/interim/three_source_quickgo/derived_source_go_aspects.csv`
  * **Depends On**: T10–T12.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: Aspect enrichment report verifying zero unhandled obsolete or malformed terms and literal GO ID retention.

---

## 6. Phase 5: Concordance Engine Generalization & Metric Calculation

- [ ] **T14 — Decouple Hardcoded Pilot Universe in `quickgo_concordance.py`**
  * **Objective**: Refactor `quickgo_concordance.py` to remove hardcoded 12 pilot pairs and support loading arbitrary dynamic cohorts from `query_cohort_accessions.csv` (1,162 unique accessions).
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/quickgo_concordance.py`
    - `tests/test_quickgo_concordance.py`
  * **Depends On**: T03, T09, T13.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: Tests passing with arbitrary dynamic cohort lists.

- [ ] **T15 — Implement Nested Evidence Filters (`ALL`, `EXP_CLASSIC`, `EXP_HIGH`)**
  * **Objective**: Implement nested evidence code filtering logic in `quickgo_concordance.py` ensuring strict set nesting $\text{EXP\_CLASSIC} \subseteq \text{EXP\_HIGH} \subseteq \text{ALL}$, treating unassessed codes as included in `ALL` but excluded from experimental tiers.
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/quickgo_concordance.py`
    - `tests/test_quickgo_concordance.py`
  * **Depends On**: T14.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: Unit tests verifying strict set containment and proper classification of legacy and high-throughput codes.

- [ ] **T16 — Implement Ratified 5-Case Evaluability Matrix**
  * **Objective**: Update concordance calculation to implement the ratified 5-case evaluability matrix: Cases B and C emit Jaccard = `0.0`, directional fraction = `0.0` (or `NULL` where denominator is 0); Case D and Case E emit `NULL`. Add `frac_source_in_quickgo` and `frac_quickgo_in_source` columns.
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/quickgo_concordance.py`
    - `tests/test_quickgo_concordance.py`
  * **Depends On**: T14.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: Unit test asserting exact metric output across all 5 evaluability states.

- [ ] **T17 — Implement 4 Mandatory Facet Subsets**
  * **Objective**: Implement evaluation of `COMPLETE`, `CANONICAL`, `MOONLIGHTING`, and `UNASSIGNED` bibliographic subsets against the unfiltered QuickGO inventory.
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/quickgo_concordance.py`
    - `tests/test_quickgo_concordance.py`
  * **Depends On**: T14.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: Test verifying QuickGO inventory remains identical across all 4 facet comparisons.

- [ ] **T18 — Implement Dual Reporting Levels**
  * **Objective**: Implement aggregation logic to generate both the primary Aggregated Accession-by-Source level and the mandatory diagnostic Source-Record level.
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/quickgo_concordance.py`
    - `tests/test_quickgo_concordance.py`
  * **Depends On**: T14–T17.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: Tests verifying row counts, primary keys, and aggregation integrity across both levels.

- [ ] **T19 — Generalize Bibliographic Reference Concordance Engine**
  * **Objective**: Generalize citation comparison in `quickgo_concordance.py` to evaluate record/entity level citation overlap across all eligible accessions between source citations and QuickGO publications.
  * **Allowed Write Boundary**:
    - `src/mfp_bibliography/quickgo_concordance.py`
    - `tests/test_quickgo_concordance.py`
    - `data/curated/three_source_quickgo/quickgo_reference_concordance.csv`
  * **Depends On**: T14, T09, T13.
  * **Authorization**: Scoped implementation authorization required.
  * **Evidence**: Unit tests verifying canonical CURIE normalization and citation set arithmetic.

- [ ] **T20 — Regression Suite Execution & Historical Pilot Equivalence**
  * **Objective**: Run full test suite including historical pilot tests (`test_quickgo_concordance_recomparison.py`) to confirm that pilot regressions pass cleanly and ratified 5-case evaluability extensions do not cause silent regressions.
  * **Allowed Write Boundary**: Read-only test execution.
  * **Depends On**: T14–T19.
  * **Authorization**: Scoped test execution authorization required.
  * **Evidence**: 100% test pass recorded across unit and regression suites.

---

## 7. Phase 6: Synthesis Reporting & Archival

- [ ] **T21 — End-to-End Pipeline Execution across Three Sources**
  * **Objective**: Execute generalized concordance CLI runner across all eligible records in the three sources against the frozen QuickGO capture, emitting aggregated and source-record matrices.
  * **Allowed Write Boundary**:
    - `scripts/build_three_source_quickgo_concordance.py`
    - `data/curated/three_source_quickgo/concordance_matrix_aggregated.csv`
    - `data/curated/three_source_quickgo/concordance_matrix_source_records.csv`
    - `data/curated/three_source_quickgo/concordance_observation_links.csv`
  * **Depends On**: T20.
  * **Authorization**: Full pipeline execution authorization required (GATE-D).
  * **Evidence**: Output tables generated with zero schema violations.

- [ ] **T22 — Cryptographic Manifest Generation & Integrity Verification**
  * **Objective**: Generate immutable `manifest.json` for the full run, recording input/output SHA-256 checksums, effective configuration parameters, and summary distribution metrics.
  * **Allowed Write Boundary**:
    - `data/curated/three_source_quickgo/manifest.json`
    - `data/curated/three_source_quickgo/checksums.sha256`
  * **Depends On**: T21.
  * **Authorization**: Scoped validation authorization required.
  * **Evidence**: Checksum verification script passing with 100% integrity.

- [ ] **T23 — Author Synthesis Findings Report & Concordance Tables**
  * **Objective**: Author final synthesis report documenting answers to the 6 primary research questions, coverage transitions across evidence filters, facet concordance patterns, and literature overlap findings.
  * **Allowed Write Boundary**:
    - `docs/reports/three_source_quickgo_concordance_report.md`
  * **Depends On**: T21, T22.
  * **Authorization**: Documentation authoring authorized.
  * **Evidence**: Synthesis report authored with embedded summary tables.

- [ ] **T24 — Final Acceptance Sign-off & Milestone Archive**
  * **Objective**: Human review of final deliverables and formal milestone closure.
  * **Allowed Write Boundary**: None (Human sign-off).
  * **Depends On**: T23.
  * **Authorization**: Human maintainer sign-off required.
  * **Evidence**: Human approval directive recorded in conversation transcript.
