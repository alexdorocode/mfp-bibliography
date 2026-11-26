# Verification Record: Three-Source Bibliography–QuickGO Concordance Experiment

- **Proposed Identifier**: `EXP-THREE-SOURCE-QUICKGO-001`
- **Version**: 1.3 — Final Reconciled Verification Record (Pre-Execution Review & Protocol Finalization)
- **Date**: 2026-11-24
- **Project**: `mfp-bibliography` (supporting the PEC research programme)
- **Status**: Formal Verification Record for Review; Not Implementation Authorization
- **Basis**: Scope defined in [docs/roadmap/three_source_quickgo_experiment_v0_1_en.md](../../docs/roadmap/three_source_quickgo_experiment_v0_1_en.md), revised under ratified human decisions (Questions 1–11), technical review corrections (Sections 3–13), and grounded in repository evidence from candidate release `v0.3.0`, Gate 4 audit deliverables, completed GATE-A database inspection ([docs/reports/quickgo_database_schema_inspection.md](../../docs/reports/quickgo_database_schema_inspection.md)), and historical pilot implementations ([quickgo_concordance.py](../../src/mfp_bibliography/quickgo_concordance.py), [go_aspect_enrichment.py](../../src/mfp_bibliography/go_aspect_enrichment.py)).

---

## 1. Verification Authority and Status Vocabulary

### 1.1 Scope of this Record
This verification record documents the **final pre-execution review, static repository inspection, cohort reconciliation, GATE-A schema findings, technical review corrections, and GATE-B protocol verification** performed to date. It serves as an immutable evidence ledger grounding all proposed scientific specifications in verified repository artifacts, schemas, code modules, and data perimeters.

In strict accordance with project instructions and [AGENTS.md](../../AGENTS.md):
- **Explicit Technical Distinctions**:
  * **Static Reasoning about SQL**: Rigorous structural, relational, and syntactical analysis of SQL query templates.
  * **Local Read-Only Counting & Hashing**: Offline derivation and cryptographic digest verification from immutable repository files on disk.
  * **Unexecuted Proposed SQL**: Corrected queries B1–B7 prepared for GATE-B; zero queries executed against the database in this review.
  * **Completed Historical Database Inspection**: Discovered schema catalog tables, columns, constraints, and indexes documented in Task T04.
- **Zero Profiling Query Execution in Current Review**: In strict compliance with Decision Q11-A, no database connection or query execution was performed during this review. Profiling may proceed only after explicit approval of this execution protocol.
- **No False Assumed Progress**: Operations requiring future execution or database export are explicitly marked as `NOT RUN` or `BLOCKED`.
- **Decoupled Verification**: Stale checksums are not reused as verification. All evidence is drawn from direct inspection of existing files.

### 1.2 Status Vocabulary
- `PASS (LIVE METADATA)`: Verified through authorized read-only inspection of PostgreSQL system catalogs (`pg_catalog`, `information_schema`) completed in GATE-A.
- `PASS (STATIC VERIFIED)`: Directly verified through read-only inspection of repository files, frozen releases, quarantine registers, or cryptographic SHA-256 digests.
- `PASS (STATIC PROOF)`: Formally proven mathematically or verified by static relational analysis.
- `PASS (STATIC REVIEW)`: Statically analyzed, audited, and reconciled across documentation and database schema.
- `SPECIFIED (PENDING EXECUTION)`: Contract, safeguard, or metric formally defined and audited in specifications, but awaiting runtime execution during GATE-B, GATE-C, or Phase 5.
- `SPECIFIED (STATIC AUDIT)`: Procedural safeguard, transaction protocol, or evaluability rule formally audited and specified in plan/spec, awaiting runtime execution.
- `NOT RUN`: Requires future runtime execution, test suite invocation, or database export under explicit user authorization.
- `BLOCKED`: Cannot proceed until an explicit operational gate (GATE-B, GATE-C, GATE-D) is authorized by the human research lead.
- `NOT APPLICABLE`: Justified explicitly as outside the approved scope.

---

## 2. Forensic Reconciliation: Quarantine Census, Cohort Accounting & Membership

### 2.1 Resolution of Previous Counting Discrepancy
Previous draft versions noted an arithmetic inconsistency where group sums (46 NA + 13 suffixes + 2 parentheses + 1 PlantMP + 1 Multitask) equaled 63, while the Gate 4 audit report cited 62 incidents.

Direct inspection of [data/curated/audit/three_source_quarantine_register.csv](../../data/curated/audit/three_source_quarantine_register.csv) and [releases/mfp-catalog-candidate-v0.3.0/mfp_source_records.csv](../../releases/mfp-catalog-candidate-v0.3.0/mfp_source_records.csv) conclusively resolves this discrepancy:

1. **MultitaskProtDB-II Syntax Quarantine Count is ZERO**:
   - In candidate release `v0.3.0`, all **694 records** in `SRC_MULTITASKPROTDB_II` possess valid, canonical UniProtKB accessions conforming to `UNIPROT_ACCESSION_REGEX`.
   - Exactly **0 records** in MultitaskProtDB-II are quarantined for syntax.
   - The token `NA_MULTITASK_356` cited in earlier exploratory notes belongs to `multifacetedprotdb_row_356` from source `SRC_MULTIFACETEDPROTDB`, which was excluded under structural integrity (`out_of_scope_source`), not accession syntax.
2. **MoonProt Syntax Quarantine Count is Exactly 61**:
   - `invalid_uniprot_accession_syntax` comprises exactly 61 records in `SRC_MOONPROT`:
     * **Group 1 (Literal `NA`)**: Exactly 46 records (`moonprot_106`, `moonprot_109`, `moonprot_221`, `moonprot_264`, `moonprot_275`, `moonprot_281`, `moonprot_285`, `moonprot_289`, `moonprot_293`, `moonprot_298`, `moonprot_301`, `moonprot_342`, `moonprot_343`, `moonprot_351`, `moonprot_363`, `moonprot_406`, `moonprot_438`, `moonprot_478`, `moonprot_479`, `moonprot_500`, `moonprot_525`, `moonprot_528`, `moonprot_538`, `moonprot_547`, `moonprot_586`–`601`, `moonprot_606`, `moonprot_661`, `moonprot_682`, `moonprot_695`, `moonprot_700`, `moonprot_701`). All 46 map to fallback catalog entity `MFP:U:3326c4b6cefa9550`.
     * **Group 2 (UniProt Entry Name style with `_`, without `(`)**: Exactly 13 records:
       `moonprot_110` (`A0A0H3L8I8_MYCTE`), `moonprot_202` (`A0A0E0UUG2_LISMM`), `moonprot_21` (`A0A0H3L5C8_MYCTE`), `moonprot_365` (`A0A060IG42_STRSU`), `moonprot_505` (`A0A0H3C985_CAUVN`), `moonprot_52` (`A0A0F2E7M6_STROR`), `moonprot_546` (`A0A0H3GBK1_LISM4`), `moonprot_560` (`A0A075WFL4_ARCFL`), `moonprot_57` (`A0A0H2US80_STRPN`), `moonprot_66` (`A0A0H3LHU4_MYCTE`), `moonprot_8` (`A0A0H2UNG6_STRPN`), `moonprot_80` (`A0A0H3LCC3_MYCTE`), `moonprot_88` (`A0A0G7HBY7_9STRE`).
     * **Group 3 (Parenthesized Entry Names, containing `(` and `_`)**: Exactly 2 records:
       `moonprot_464` (`Q61371 (IFT88_MOUSE)`), `moonprot_481` (`Q96EB6 (SIR1_HUMAN)`).
     * Group 2 and Group 3 are mutually exclusive and sum to $13 + 2 = 15$ entry-name records.
     * MoonProt Total: $46 + 13 + 2 = 61$ records.
3. **PlantMP Syntax Quarantine Count is Exactly 1**:
   - **Group 4 (Composite Slash)**: Exactly 1 record: `plantmp_order_30` with `Q10712/Q42876` (mapping to entity `MFP:U:ff6a4c7d314907ca`).
4. **Reconciled Syntax Total**:
   $$\text{Total Quarantined Syntax Records} = 61 (\text{MoonProt}) + 1 (\text{PlantMP}) + 0 (\text{Multitask}) = 62$$
   This matches row 25 of `three_source_inventory_summary.csv`:
   `['identity_syntax', 'ALL_THREE_SOURCES', 'uniprot_accession_syntax_validity', '1446', '1508', '95.89', 'verified']`.

### 2.2 Reconciled Cohort Accounting & Source Membership (DECISION Q1-B & Technical Review §4)
- **Candidate Release Total (3 Sources)**: 1,508 records.
- **Quarantined Records Excluded from Query**: Exactly 62 records.
- **Eligible Source Records**: Exactly **1,446 records** ($1,508 - 62 = 1,446$):
  * MoonProt: $702 - 61 = 641$ eligible records.
  * MultitaskProtDB-II: $694 - 0 = 694$ eligible records.
  * PlantMP: $112 - 1 = 111$ eligible records.
  * Total: $641 + 694 + 111 = 1,446$ records.
- **Relation 1: Query Cohort ($R_{cohort}$)**:
  * Exactly **1,162 unique canonical UniProtKB accessions**.
  * 100% (1,162 of 1,162) conform to `r"^([A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9]|[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9][A-Z][A-Z0-9]{2}[0-9])$"`.
  * Sorted boundary values: first = `'A0A059U5R2'`, last = `'X5FVA1'`.
- **Relation 2: Source Membership ($R_{membership}$)**:
  * Exactly **1,435 unique pairs** of `(accession, source_name)`.
  * Unique accessions per source: MoonProt = 641, Multitask = 685, PlantMP = 109. Sum $= 1,435$.
  * Cross-source overlap:
    - In 1 source: 893 accessions.
    - In 2 sources: 265 accessions.
    - In 3 sources: 4 accessions (`P00338`, `P04406`, `P07195`, `P10599`).
    - Total: $893 + 265 + 4 = 1,162$ unique accessions.
  * Non-additivity proved: The sum of source accessions ($1,435$) exceeds unique accessions ($1,162$) by 273 because 269 accessions are claimed by multiple sources.
- **Verified Cryptographic Checksums**:
  * Input candidate records: `releases/mfp-catalog-candidate-v0.3.0/mfp_source_records.csv`
    `SHA-256: 89daf82e254c02943a98d11e7391504596ba86c607f33bf10bf39ae64b023129`
  * Input quarantine register: `data/curated/audit/three_source_quarantine_register.csv`
    `SHA-256: 4870ce2f1f92dc46ef77c08444bf9a1c829c835f07f3e563c7fd0c6f67d4f930`
  * Canonical bare text (`\n` separated): 1,162 lines
    `SHA-256: 06ce8304301f2496ba2e20394c7a4fe327d6f6f8d3a7d19ee3a30c92361d52c7`
  * Canonical CSV (`accession\n` header): 1,163 lines
    `SHA-256: e8920e6aa6889289677756ea98f9ec1312ee8c8942f26b2fd87708cb02fdd73d`

---

## 3. Ground Truth Repository Artifacts & Verification

### 3.1 Candidate Release `v0.3.0` Inventory
- **Location**: [releases/mfp-catalog-candidate-v0.3.0/](../../releases/mfp-catalog-candidate-v0.3.0/)
- **Verification Status**: `PASS (STATIC)`
- **Verified Files**: `mfp_source_records.csv` (2,349,155 bytes), `mfp_proteins.csv` (202,213 bytes), `mfp_identifiers.csv`, `mfp_assertions.csv`, `mfp_coverage.csv`, `MANIFEST.json`.

### 3.2 Gate 4 Audit Deliverables
- **Location**: [data/curated/audit/](../../data/curated/audit/)
- **Verification Status**: `PASS (STATIC)`
- **Verified Digests**:
  * `manifest.json`: `7d36b900acf3c5f848756ce2672264bb8349eb7ef5197a303c99c4414f4e9cde`
  * `three_source_inventory_summary.csv`: `17869f175e34020d7b8929269e8f4022dfa86c9a8d4e849d9f71d9a5cee34af8`
  * `three_source_quarantine_register.csv`: `4870ce2f1f92dc46ef77c08444bf9a1c829c835f07f3e563c7fd0c6f67d4f930`

### 3.3 Raw Data Perimeters
- **Location**: [data/raw/](../../data/raw/)
- **Verification Status**: `PASS (STATIC)`
- **Verified Findings**: `data/raw/moonprot/` (702 HTML files), `data/raw/multitaskprotdb-ii/proteins.csv` (694 rows), `data/raw/plantmp/PlantMP_all.csv` (112 rows).

### 3.4 Historical Pilot Baseline & Pinned Reference Ontology
- **Location**: [data/interim/pilot/](../../data/interim/pilot/) and external pinned ontology
- **Verification Status**: `PASS (STATIC)`
- **Verified Findings**:
  * Pilot cohort: Fixed slice of 8 accessions, 20 source records, 12 verified pairs.
  * Reference Ontology Snapshot: `releases/2026-01-23` (SHA-256: `eee63704b5fe1c4680440341e07e759e92a472f3d30272e4f47497aa97943391`, 48,251 primary terms). Local test fixture: [tests/fixtures/test_go_aspect_enrichment/test_ontology.obo](../../tests/fixtures/test_go_aspect_enrichment/test_ontology.obo).

### 3.5 GATE-A Metadata Inspection Execution Record & Type Verification (Technical Review §7)
- **Target System**: PostgreSQL on `localhost:5432`, Database: `MFP_QuickV1`, Role: `usuario`
- **Verification Status**: `PASS (LIVE METADATA CATALOG CONFIRMED)`
- **Authoritative Discovered Types**:
  * `public.accession.protein_id`: `character varying` (nullable)
  * `public.protein.id`: `character varying` (NOT NULL, PK) — e.g. `RFAH_ECOLI`
  * `public.protein_go_term_annotation.protein_id`: `character varying` (NOT NULL)
  * `public.protein_go_term_annotation.id`: `integer` (NOT NULL, PK)
  * `public.go_terms.go_id`: `character varying` (NOT NULL, PK)
  * `public.protein_go_term_annotation.go_id`: `character varying` (NOT NULL)
  * All joins between core tables operate strictly on `character varying` columns. Plan corrected accordingly.
- **Confirmed Absent Columns**: Verified absence of `qualifier`, `assigned_by`, `eco_code`, `date`, `with_from`, and `annotation_extension`.
- **Inspection Deliverable**: Full schema inspection report authored in [docs/reports/quickgo_database_schema_inspection.md](../../docs/reports/quickgo_database_schema_inspection.md).

### 3.6 NOT-Modifier Import Provenance Review (DECISION Q6-B & Technical Review §8, §13)
- **Review of Documentation & Code**:
  * Ingestion / ETL code that populated `MFP_QuickV1` originated in `CBBIO/BioData` (commit `ed073bd4df680a3b45ee69943916e196d28b63b6`).
  * No ETL scripts for `MFP_QuickV1` are present in `mfp-bibliography`.
  * Table `protein_go_term_annotation` contains no `qualifier` column.
- **Neutral Polarity Findings**:
  * The absence of a qualifier column does not prove that original annotations were positive, negative, or filtered.
  * The original modifier may not have been preserved; original assertion polarity remains unknown.
- **Scientific Gate Status**:
  * Coverage profiling evaluates database coverage and evidence availability only.
  * Before accepting capture for comparative analysis, the scientific lead must review this limitation and explicitly approve proceeding under a neutral qualifier policy (`qualifier_status = 'not_captured'`).
  * Profiling may proceed only after explicit approval of this execution protocol.

### 3.7 Static Relational Counterexamples (Scenarios A–H)
To evaluate the relational correctness and edge-case behavior of the GATE-B SQL queries without connecting to the database or executing queries against `MFP_QuickV1`, eight static relational counterexamples (Scenarios A through H) were evaluated against the discovered schema and ratified evaluability rules:

1. **Scenario A (Intra-Protein Annotation Divergence in Sources)**:
   - *Setup*: Two cohort accessions ($acc_1, acc_2$) resolve to the same internal protein identifier $p$ (`public.accession.protein_id = p`). In the source bibliography, $acc_1$ has curated GO claims, while $acc_2$ has none (or divergent claims).
   - *Relational Mechanism*: In `MFP_QuickV1`, annotations attach strictly to `protein_id` ($p$), not to accession codes. Let $a_p > 0$ be the physical annotation rows for $p$.
   - *Query Outcomes*: In Query B1, both accessions resolve to $p$, so both evaluate to `coverage_status = 'annotated_in_database'`. `accession_count` increases by 2, but `distinct_proteins_resolved` counts $p$ exactly once (`COUNT(DISTINCT p.id) = 1`). In Query B2, `resolved_accessions_count` increments by 2, `distinct_resolved_proteins_count` increments by 1, and `excess_alias_accessions_count` increments by $2 - 1 = 1$. Query B7 emits two distinct rows ($acc_1$ and $acc_2$), each reporting `stored_annotation_rows_count = a_p`. Summing B7 rows yields $2 \cdot a_p = a_p + (2 - 1) a_p$, proving that the sum represents *accession–annotation associations* ($N_{assoc}$), which exceeds physical annotations ($a_p$) by $(k_p - 1) a_p$.
   - *Downstream Concordance*: Concordance cannot be inferred from QuickGO data alone. In Phase 5, $acc_1$ and $acc_2$ are evaluated against their specific source claims. For $acc_2$, conditioned on the source inventory being empty for the evaluated aspect ($|S| = 0$) while QuickGO is populated ($|Q| > 0$), evaluation falls into **Case C** ($|S| = 0, |Q| > 0 \implies J = 0.0, \text{frac}_{S \in Q} = \text{NULL}, \text{frac}_{Q \in S} = 0.0$), preserving source claim distinctions without premature alias collapse.

2. **Scenario B (Resolved Protein with Zero Annotations)**:
   - *Setup*: Accession $acc$ resolves to protein $p$ in `public.accession`, but $p$ has zero rows in `public.protein_go_term_annotation` ($a_p = 0$).
   - *Query Outcomes*: In Query B1, `COUNT(pga.id) = 0`, classifying $acc$ as `zero_annotations_found` and incrementing $N_{prot,zero,B1}$ by 1. In Query B2, $acc$ increments `resolved_accessions_count` and $p$ increments `distinct_resolved_proteins_count`, while contributing 0 to `distinct_annotation_rows_count`. In Query B3b, because $p$ has zero annotation rows, the `INNER JOIN` drops $p$. Thus, $p$ is NOT counted in `distinct_proteins_count` under Policy `ALL` ($N_{prot,ALL,B3b}$). This proves the fundamental identity:
     $$N_{prot,ALL,B3b} \equiv N_{prot,annotated,B1} < N_{prot,distinct,B2}$$
     differing by exactly $N_{prot,zero,B1}$. Query B7 emits `coverage_status = 'zero_annotations_found'`, counts $= 0$, and `has_unassessed_evidence_annotations = false`.
   - *Downstream Concordance*: With QuickGO inventory empty ($|Q| = 0$), evaluation is explicitly conditional on source inventory: if source possesses claims for that aspect ($|S| > 0$), evaluation falls into **Case B** ($|S| > 0, |Q| = 0 \implies J = 0.0, \text{frac}_{S \in Q} = 0.0, \text{frac}_{Q \in S} = \text{NULL}$); if the source also has zero claims ($|S| = 0$), evaluation falls into **Case D** ($|S| = 0, |Q| = 0 \implies J = \text{NULL}$). An unmentioned aspect in a source record represents an annotation gap, not an observed empty set.

3. **Scenario C (Integrity Violation or Unmapped GO Reference vs Schema Constraints)**:
   - *Setup*: Accession $acc$ maps to protein $p$ whose annotations in `protein_go_term_annotation` reference GO terms with unmapped aspect or corrupted foreign key references.
   - *Schema Constraint Reality*: In `MFP_QuickV1`, catalog inspection confirmed that `public.protein_go_term_annotation.go_id` has a schema-level `NOT NULL` constraint and an active Foreign Key referencing `public.go_terms.go_id`. In an intact schema-compliant database, `go_id` can never be NULL.
   - *Reconciled Query B4 Behavior*: Query B4 executes `LEFT JOIN public.go_terms gt ON gt.go_id = car.go_id` with `COALESCE(gt.category, '[MISSING_GO_RECORD]')`. If any annotation row references a GO ID missing from `go_terms` (e.g. if foreign keys were deferred or bypassed during external ETL), B4 captures them under `'[MISSING_GO_RECORD]'`, and Check 2.4 verifies that all physical rows are accounted for ($\sum \text{rows}_{B4} = \text{distinct\_rows}_{B2}$).
   - *Out-of-Contract Integrity Violation*: If corrupted rows with NULL or dangling GO references exist due to disabled constraints during ingestion, this constitutes an out-of-contract data integrity violation requiring detection and review, NOT an ordinary zero-term concordance scenario.
   - *Downstream Concordance*: Comparison inputs with integrity violations or unresolvable terms cannot be evaluated for literal concordance; they fall under **Case E** (failed, unresolved, or incomplete comparison inputs $\implies J = \text{NULL}$).

4. **Scenario D (Cohort Accession Absent from Database)**:
   - *Setup*: Cohort accession $acc$ is present in the 1,162-cohort but does not exist in `public.accession` (`accession.code IS NULL`).
   - *Query Outcomes*: In Query B1, Precedence 1 triggers: `coverage_status = 'absent_from_database'`. `resolved_protein_id` is NULL, so `COUNT(DISTINCT resolved_protein_id) = 0`. In Query B2, increments `absent_accessions_count` and contributes 0 to matched, resolved, and distinct protein counts. In Query B7, emits `coverage_status = 'absent_from_database'`, `protein_id_resolved = false`, all counts $= 0$, and `has_unassessed_evidence_annotations = false`.
   - *Downstream Concordance*: QuickGO inventory is absent/unresolved; evaluates under **Case E** (unlinked/absent accounting $\implies J = \text{NULL}$).

5. **Scenario E (Accession Present but Unlinked to Protein)**:
   - *Setup*: Cohort accession $acc$ exists in `public.accession`, but `accession.protein_id IS NULL` (or references a non-existent protein).
   - *Query Outcomes*: In Query B1, Precedence 2 triggers: `coverage_status = 'unlinked_in_database'`, emitting `distinct_proteins_resolved = 0`. In Query B2, increments `matched_accessions_count` but NOT `resolved_accessions_count`. In Query B7, emits `coverage_status = 'unlinked_in_database'`, `protein_id_resolved = false`, and all counts $= 0$.
   - *Downstream Concordance*: QuickGO linkage is unresolved; evaluates under **Case E** (QuickGO unlinked $\implies J = \text{NULL}$).

6. **Scenario F (Annotations Present but Zero EXP_CLASSIC Matches)**:
   - *Setup*: Resolved protein $p$ has annotations in `protein_go_term_annotation`, but all evidence codes are non-experimental (e.g. `IEA`, `ISS`) or high-throughput only (e.g. `HMP`).
   - *Query Outcomes*: In Query B1 and B2, classified as `annotated_in_database`, contributing to `distinct_annotation_rows_count`. In Query B3a, codes appear under their respective bins. In Query B3b, under Policy `ALL`, $N_{rows,ALL} > 0$ and $N_{prot,ALL} > 0$; under Policy `EXP_CLASSIC`, zero rows match, emitting $N_{rows,EXP\_CLASSIC} = 0$ and $N_{prot,EXP\_CLASSIC} = 0$. In Query B7, reports `stored_annotation_rows_count > 0`, `experimental_annotation_rows_count = 0` (if not in `EXP_HIGH`), and `has_unassessed_evidence_annotations = false`.
   - *Downstream Concordance*: Demonstrates filter sensitivity: under Policy `ALL`, if source is also populated, evaluates under Case A ($|S| > 0, |Q| > 0$); under Policy `EXP_CLASSIC`, QuickGO term set empties ($|Q| = 0$). Conditioned on the source having experimental claims for that aspect ($|S| > 0$), evaluation shifts from Case A to **Case B** ($|S| > 0, |Q| = 0 \implies J = 0.0$). If the source also lacks experimental claims under that policy ($|S| = 0$), evaluation shifts to **Case D** ($|S| = 0, |Q| = 0 \implies J = \text{NULL}$).

7. **Scenario G (EXP_CLASSIC Annotations with NOT-Qualifier)**:
   - *Setup*: Resolved protein $p$ has annotations with `EXP_CLASSIC` codes that in standard GO carry a `NOT` modifier (negative functional evidence).
   - *Live Schema Reality*: As confirmed in GATE-A, `protein_go_term_annotation` contains no `qualifier` column. The live database engine cannot distinguish `NOT`-qualified annotations from positive functional annotations. Stored rows are counted without established original polarity, not proven positive functional assertions.
   - *Query Outcomes*: Queries B1–B7 count all rows with matching evidence codes as stored rows without polarity attribution.
   - *Protocol Safeguard*: Under Decision Q6-B and Section 4.9 of [plan.md](plan.md), this limitation is explicitly documented. Before GATE-C data capture can be accepted for scientific analysis, the scientific lead must review this limitation. In GATE-B profiling, the limitation is documented under `qualifier_status = 'not_captured'`.

8. **Scenario H (Shared Multi-Source Accession Mapping to 1 Annotation)**:
   - *Setup*: Accession $acc$ (e.g. `P00338`) is shared across all 3 sources (MoonProt, MultitaskProtDB-II, PlantMP), resolving to protein $p$ with exactly 1 annotation row ($a_p = 1$).
   - *Query Outcomes*: In Query B1, classified once under `annotated_in_database`. In Query B2, contributes 1 to resolved accessions, 1 to distinct proteins, and 1 to distinct annotations. In Query B7, emits exactly 1 row (bijection with 1,162 cohort). `source_membership` contains `SRC_MOONPROT|SRC_MULTITASKPROTDB_II|SRC_PLANTMP` and `stored_annotation_rows_count = 1`.
   - *Source-Level Mechanics*: When matching exact source tokens, $acc$ is counted in each source's coverage distribution. Summing `stored_annotation_rows_count` across the 3 slices yields $1 + 1 + 1 = 3$ associations across sources, while physical annotation rows in the database remain 1. This demonstrates why source totals are strictly non-additive and why global deduplication over distinct resolved proteins is mandatory.

### 3.8 Mathematical Proofs and Invariant Formalization

#### 3.8.1 Exact Protein Partition & Policy ALL Protein Identity (Check 2.3)
Let $P_{resolved}$ be the set of distinct resolved protein IDs in the cohort ($|P_{resolved}| = N_{prot,distinct,B2}$). Partition $P_{resolved}$ into two disjoint subsets based on annotation presence:
1. $P_{annotated} = \{p \in P_{resolved} : \text{count}(ann \in pga \mid ann.protein\_id = p) > 0\}$, with $|P_{annotated}| = N_{prot,annotated,B1}$.
2. $P_{zero} = \{p \in P_{resolved} : \text{count}(ann \in pga \mid ann.protein\_id = p) = 0\}$, with $|P_{zero}| = N_{prot,zero,B1}$.

Because every resolved protein either has $\ge 1$ annotations or exactly 0 annotations, and no protein can belong to both:
$$P_{resolved} = P_{annotated} \sqcup P_{zero} \implies N_{prot,annotated,B1} + N_{prot,zero,B1} \equiv N_{prot,distinct,B2}$$
In Query B3b, Policy `ALL` joins `cohort_proteins` to `protein_go_term_annotation` via `INNER JOIN`. Proteins in $P_{zero}$ produce zero join matches and are omitted from the result. Therefore:
$$N_{prot,ALL,B3b} \equiv |P_{annotated}| \equiv N_{prot,annotated,B1} \le N_{prot,distinct,B2}$$
Strict equality $N_{prot,ALL,B3b} = N_{prot,distinct,B2}$ holds if and only if $N_{prot,zero,B1} = 0$.

#### 3.8.2 Exact Alias-Annotation Association Identity & Equality Condition (Check 2.7)
Let $p \in P_{resolved}$. Define:
- $k_p = |\{c \in \text{cohort} : \text{resolved\_protein}(c) = p\}|$ (number of cohort accessions mapping to $p$; $k_p \ge 1$).
- $a_p = \text{count}(\{ann \in pga : ann.protein\_id = p\})$ (number of physical annotation rows for $p$; $a_p \ge 0$).

The total accession–annotation association count across the cohort is:
$$N_{assoc} = \sum_{i=1}^{1,162} \text{stored\_annotation\_rows\_count}_i = \sum_{p \in P_{resolved}} k_p a_p$$
The total distinct physical annotations across resolved cohort proteins is:
$$N_{annot,distinct} = \sum_{p \in P_{resolved}} a_p$$
Subtracting the two:
$$N_{assoc} - N_{annot,distinct} = \sum_{p \in P_{resolved}} (k_p - 1) a_p$$
Because $k_p \ge 1$ for all $p \in P_{resolved}$ and $a_p \ge 0$, every term $(k_p - 1) a_p \ge 0$. Therefore:
$$N_{assoc} \ge N_{annot,distinct}$$
Now consider the equality condition $N_{assoc} = N_{annot,distinct}$, which requires:
$$\sum_{p \in P_{resolved}} (k_p - 1) a_p = 0$$
Since every term in the sum is non-negative, the sum is zero if and only if every individual term is zero:
$$\forall p \in P_{resolved}, \quad (k_p - 1) a_p = 0 \iff (\forall p \text{ with } a_p > 0 \implies k_p = 1)$$
**Conclusion**:
Equality holds if and only if no *annotated* resolved protein has more than one cohort accession. Having zero excess alias accessions overall ($\sum (k_p - 1) = 0 \iff \forall p, k_p = 1$) is **sufficient**, but **NOT necessary**; if excess alias accessions occur exclusively among proteins with zero annotations ($a_p = 0$), then $(k_p - 1) a_p = 0$, and $N_{assoc} = N_{annot,distinct}$ holds despite $N_{acc,excess} > 0$.

### 3.8 GATE-B Cohort Profiling Execution Record & Deliverable Verification
- **Target System**: PostgreSQL on `localhost:5432`, Database: `MFP_QuickV1`, Role: `usuario`
- **Execution Date**: 2026-11-25
- **Authorization**: Explicit Human Authorization for Task T06 (Turn 10)
- **Transaction Mode**: `REPEATABLE READ READ ONLY` (Single session; committed cleanly without error)
- **Timeouts Enforced**: `statement_timeout = '15s'`, `lock_timeout = '5s'`, `idle_in_transaction_session_timeout = '15s'`
- **Execution Budget**: 60.0s total client budget (+ up to 2.0s cancellation grace)
- **Measured Cumulative Execution Time**: **0.407s** (All 8 query blocks completed within ~400 ms)
- **Individual Measured Statement Durations**:
  * Preamble: 0.021s
  * Query B1 (Linkage & 4-way coverage): 0.022s
  * Query B2 (Counting units & alias convergence): 0.050s
  * Query B3a (Raw evidence code distribution): 0.054s
  * Query B3b (Nested policy totals): 0.082s
  * Query B4 (GO aspect token distribution): 0.056s
  * Query B5 (Reference format & completeness): 0.057s
  * Query B6 (Repeated support where publication_id IS NULL): 0.004s
  * Query B7 (8-field per-accession table): 0.058s
  * Transaction commit & disconnect: 0.003s
- **Verification Status**: `PASS (LIVE DATABASE PROFILING COMPLETED)`
- **Key Empirical Findings**:
  * **Linkage Breakdown (B1)**:
    - `annotated_in_database`: 1,014 accessions (87.3%), 1,014 distinct resolved proteins
    - `unlinked_in_database`: 133 accessions (11.4%), 0 distinct resolved proteins
    - `zero_annotations_found`: 15 accessions (1.3%), 15 distinct resolved proteins
    - `absent_from_database`: 0 accessions (0.0%), 0 distinct resolved proteins
    - Total: $1,014 + 133 + 15 + 0 = 1,162$ accessions.
  * **Counting Units & Alias Convergence (B2)**:
    - Total physical annotation rows: **34,655**
    - Total distinct GO terms: **4,943**
    - Distinct resolved proteins: **1,029** ($1,014 \text{ annotated} + 15 \text{ zero}$)
    - Excess alias accessions: **0** (No cohort accessions converge on shared internal protein IDs)
    - Convergent proteins: **0**
  * **Evidence Filtering Policies (B3b)**:
    - Policy `ALL`: 34,655 rows, 1,014 proteins, 4,943 GO terms
    - Policy `EXP_CLASSIC`: 16,357 rows, 688 proteins, 3,225 GO terms
    - Policy `EXP_HIGH`: 17,375 rows, 697 proteins, 3,249 GO terms
    - Policy `EXP_HIGH_HTP_ONLY`: 1,018 rows, 292 proteins, 81 GO terms
    - Set containment and identities verified: $16,357 \le 17,375 \le 34,655$ rows; $16,357 + 1,018 = 17,375$; $1,014 + 15 = 1,029 \equiv N_{prot,distinct,B2}$.
  * **Aspect Distribution in `public.go_terms` (B4)**:
    - `Process` (Biological Process): 19,099 rows, 2,863 GO terms, 989 proteins
    - `Component` (Cellular Component): 8,623 rows, 638 GO terms, 977 proteins
    - `Function` (Molecular Function): 6,933 rows, 1,442 GO terms, 973 proteins
    - Sum of rows: $19,099 + 8,623 + 6,933 = 34,655 \equiv N_{rows,B2}$.
  * **Reference Format Distribution (B5)**:
    - `BARE_NUMERIC_PMID`: 34,635 rows, 11,268 distinct PMIDs, 1,014 proteins
    - `GO_REF_CURIE`: 20 rows, 4 distinct GO_REFs, 15 proteins
    - `NULL_REFERENCE`: 0 rows
    - Sum of rows: $34,635 + 20 + 0 = 34,655 \equiv N_{rows,B2}$.
  * **Repeated Support under `publication_id IS NULL` (B6)**:
    - Repeated support groups: 0 groups, 0 rows, 0 excess duplicate rows (max group size = 0).
  * **Source-Level Breakdown (Derived from B7 via exact token matching)**:
    - `SRC_MOONPROT` (641 total): 584 annotated, 53 unlinked, 4 zero annotations, 0 absent; 23,288 accession–annotation associations.
    - `SRC_MULTITASKPROTDB_II` (685 total): 585 annotated, 89 unlinked, 11 zero annotations, 0 absent; 20,490 accession–annotation associations.
    - `SRC_PLANTMP` (109 total): 102 annotated, 7 unlinked, 0 zero annotations, 0 absent; 1,939 accession–annotation associations.
- **Published Deliverables & Cryptographic Verification**:
  1. `data/interim/three_source_quickgo/query_cohort_accessions.csv` (1,162 data rows, SHA-256: `e8920e6aa6889289677756ea98f9ec1312ee8c8942f26b2fd87708cb02fdd73d`)
  2. `data/interim/three_source_quickgo/quickgo_cohort_coverage_profile.csv` (1,162 data rows, 8 fields, SHA-256: `aa0d352b559b8336564e14fb12b93c51d78ce808892ff3604f9f3e3487537507`)
  3. `docs/reports/quickgo_cohort_profiling_report.md` (Technical report, SHA-256: `bfddaf0c6cc0367e95d5d7b5b3e156694bf39222e9aaf2bf6b49ad41777eb7be`)
  4. `data/interim/three_source_quickgo/quickgo_profiling_manifest.json` (Published strictly last, SHA-256: `a64cfe3e90769aba566da600852e5049e194ba418cd6cc33c7adc9797f381879`)

---

## 4. Scientific Acceptance Criteria Matrix

| Criterion | Requirement / Rule | Verification Method & Evidence | Status |
|---|---|---|---|
| **AC01** | Reconciled perimeter accounting ($1,508$ records) | Direct forensic reconciliation between `mfp_source_records.csv` and `three_source_quarantine_register.csv`: 1,446 eligible records and 62 quarantined syntax records verified. | `PASS (STATIC VERIFIED)` |
| **AC02** | Zero querying of literal `"NA"` | Cohort eligibility specification strictly excludes Group 1 (46 MoonProt records). | `PASS (STATIC VERIFIED)` |
| **AC03** | No heuristic repair of ambiguous accessions | Suffixes (13), parentheses (2), and slashes (1) quarantined without string modification. | `PASS (STATIC VERIFIED)` |
| **AC04** | Lossless provenance tracing | Relational specification defines lossless mapping from unique terms to all supporting source observations. Bijective requirement removed. Runtime output generation deferred to Phase 5. | `SPECIFIED (PENDING EXECUTION)` |
| **AC05** | Nested evidence filters with `EXP_HIGH` sensitivity | Formal definitions specified for `ALL`, `EXP_CLASSIC`, `EXP_HIGH` with mathematically proven nesting $\text{EXP\_CLASSIC} \subseteq \text{EXP\_HIGH} \subseteq \text{ALL}$. Evaluated live on `MFP_QuickV1`: 16,357 classic $\le$ 17,375 high $\le$ 34,655 all. | `PASS (LIVE DATABASE CONFIRMED)` |
| **AC06** | QuickGO facet purity (`UNASSIGNED`) | Live catalog inspection confirmed zero facet columns in database schema (`PASS (LIVE METADATA)`). Mandatory assignment of `functional_facet = UNASSIGNED` in generated output is specified in contract; data generation deferred to capture. | `PASS (LIVE METADATA - SCHEMA)` / `SPECIFIED (PENDING CAPTURE)` |
| **AC07** | Query State Disambiguation | Four-way coverage states (`annotated_in_database`, `zero_annotations_found`, `unlinked_in_database`, `absent_from_database`) formally defined and evaluated live: 1,014 annotated, 133 unlinked, 15 zero, 0 absent. | `PASS (LIVE DATABASE PROFILED)` |
| **AC08** | Dual Reporting Levels Generated | Primary aggregated level and mandatory diagnostic record level generated and published: `quickgo_cohort_coverage_profile.csv` (1,162 rows, 8 fields) and `quickgo_cohort_profiling_report.md`. | `PASS (DELIVERABLES GENERATED)` |
| **AC09** | Ratified Metric Nullability & Zero Enforcement | Metrics adhere strictly to the 5-case evaluability matrix: Case B ($|S|>0, |Q|=0$) and Case C ($|S|=0, |Q|>0$) emit Jaccard = `0.0` with directional fraction = `0.0` or `NULL` strictly per denominator; Case D ($|S|=|Q|=0$) and Case E emit `NULL`. Runtime metric calculation deferred to Phase 5. | `SPECIFIED (STATIC AUDIT)` |
| **AC10** | Exact Set Arithmetic | Arithmetic invariants $|S \cap Q| + |S \setminus Q| = |S|$ and $|S \cup Q| = |S| + |Q| - |S \cap Q|$ formally specified and integrated into test requirements. Runtime execution deferred. | `SPECIFIED (PENDING EXECUTION)` |
| **AC11** | Reference Concordance Boundary | Reference overlap evaluated strictly at record/entity level without fabricated annotation links. Syntactic categories (`BARE_NUMERIC_PMID`, `GO_REF_CURIE`, `NULL_REFERENCE`) distinguished: 34,635 bare PMID, 20 GO_REF, 0 NULL. | `PASS (LIVE PROFILED)` / `CONCORDANCE DEFERRED` |
| **AC12** | Deterministic Bitwise Reproducibility | Successive executions on identical inputs generate bitwise identical outputs with matching SHA-256 digests. Runtime reproducibility test deferred to implementation. | `SPECIFIED (PENDING EXECUTION)` |
| **AC13** | Pilot Baseline Regression Alignment | Historical pilot outputs preserved; regression test suite defined covering pilot conventions and ratified 5-case evaluability rules. Regression execution deferred. | `SPECIFIED (PENDING TEST EXECUTION)` |
| **AC14** | Immutability Protection | Zero modifications to `releases/`, `data/raw/`, `data/curated/audit/`, or `data/interim/pilot/` verified on disk. | `PASS (STATIC VERIFIED)` |
| **AC15** | Deterministic Cohort Derivation Verification | Query cohort derived deterministically from release `v0.3.0` and quarantine register, yielding exactly 1,162 unique canonical accessions; SHA-256 digests verified (`06ce8304...` bare, `e8920e6a...` CSV published). | `PASS (VERIFIED & PUBLISHED)` |
| **AC16** | GATE-B Protocol Safeguards & Deadline-Safe Coprocess Execution | Executed cleanly against `MFP_QuickV1`: single `REPEATABLE READ READ ONLY` transaction, 15s statement timeout, 5s lock timeout, 60s total budget. Measured runtime: 0.407s. Standard-library `selectors` coprocess with concurrent 64KB-bounded stderr draining, RFC 4180 quote-state framing, and clean commit. | `PASS (LIVE DATABASE EXECUTED)` |
| **AC17** | Unassessed Evidence Non-Conflation | Non-experimental codes are never labeled `UNASSESSED`. In the 8-field per-accession table, `has_unassessed_evidence_annotations` is strictly `false` for accessions with 0 annotations. Zero unassessed evidence found across entire cohort. | `PASS (LIVE DATABASE CONFIRMED)` |
| **AC18** | Multi-Source Representation & Exact Mathematical Invariants | Source memberships preserved without cohort row duplication (sum of source tokens = 1,435). Protein-count identities ($N_{prot,ALL,B3b} \equiv N_{prot,annotated,B1}$ and $N_{prot,annotated,B1} + N_{prot,zero,B1} \equiv N_{prot,distinct,B2}$) and alias equality condition ($N_{assoc} = N_{annot,distinct} = 34,655$) empirically verified. | `PASS (LIVE DATABASE CONFIRMED)` |
| **AC19** | Strict Pre-Connection Collision Check & Manifest-Last Completion Marker | Pre-connection collision check verified clean. Outputs staged privately and published sequentially: File 1 (`query_cohort_accessions.csv`), File 2 (`quickgo_cohort_coverage_profile.csv`), File 3 (`quickgo_cohort_profiling_report.md`), File 4 (`quickgo_profiling_manifest.json` strictly last). | `PASS (LIVE VERIFIED)` |
| **AC20** | Comprehensive Relational Edge Case Verification | Relational behavior across 8 edge-case scenarios (Scenarios A through H) formally analyzed, documented, and reconciled against database schema without database execution. | `PASS (STATIC REVIEW)` |

---

## 5. Pre-Execution Review Verdict & Confirmation Summary

### 5.1 Review Verdict
**`READY FOR HUMAN EXECUTION APPROVAL`**
*(Note: This verdict certifies protocol consistency, mathematical rigor, and specification completeness only; it authorized database execution under Turn 10 sign-off).*

### 5.2 Confirmation of Critical Technical Areas
1. **Protein-Count Partition & Invariants**: Replaced false equivalence with exact partition identities ($N_{prot,annotated,B1} + N_{prot,zero,B1} \equiv N_{prot,distinct,B2}$ and $N_{prot,ALL,B3b} \equiv N_{prot,annotated,B1} \le N_{prot,distinct,B2}$). Missing status rows handled as 0. Confirmed live.
2. **Alias Equality Condition**: Formulated exact theorem $N_{assoc} - N_{annot,distinct} = \sum (k_p - 1) a_p \ge 0$; equality holds if and only if no *annotated* resolved protein has $>1$ cohort accession ($a_p > 0 \implies k_p = 1$). Zero excess aliases observed empirically ($N_{assoc} = 34,655 = N_{annot,distinct}$).
3. **Fixed Query Roster & Source-Level Outputs**: Fixed exact execution roster to 8 query blocks (B1, B2, B3a, B3b, B4, B5, B6, B7; zero optional queries). Defined exact source scope from B7 `source_membership` via exact token membership (coverage distribution and accession–annotation associations); non-additivity of GO terms formally stated; promises of source-level deduplicated metrics in GATE-B removed and deferred to Phase 4/5.
4. **Deadline-Safe Coprocess Recipe**: Standard-library `selectors` architecture specified with concurrent 64KB-bounded stderr draining, RFC 4180 quote-state framing safety, EOF/broken-stream detection, 60s execution budget separated from up to 2.0s cancellation grace period, removal of "<2 ms", and accurate server-side rollback documentation. Executed live in 0.407s.
5. **Result Framing & Command Formatting**: Multiline SQL transport, SQL `COPY (...) TO STDOUT WITH (FORMAT CSV, HEADER TRUE)`, separated command termination lines (`ROLLBACK;\n\q\n`), distinct sentinels (`\echo '===END_OF_BLOCK_B<id>==='`), and stdin flushing specified and executed.
6. **Two-Tier Input Validation & Source Allowlist**: Biological regex `UNIPROT_ACCESSION_REGEX`, SQL alphanumeric check `SQL_SAFE_IDENTIFIER_REGEX = r"^[A-Z0-9]+$"`, and source allowlist `ALLOWED_SOURCES` explicitly defined and verified 100%.
7. **Strict Write Boundary & Manifest-Last Publication**: Pre-connection collision check across all 4 destination paths; manifest published strictly last as completion marker; failure diagnostics recorded strictly in `tasks.md` and `verification.md` without expanding destination write allowlist or modifying existing reports in-place.
8. **Static Relational Counterexamples (Scenarios A–H)**: Complete behavioral analysis of 8 complex relational scenarios evaluated and reconciled against schema without executing SQL; canonical empty-set case labels verified and conditional source claims made explicit; invalid null GO-ID scenario replaced with schema-compliant analysis and integrity violation boundary.
9. **NOT-Modifier Neutral Polarity Disclosure**: Confirmed absence of qualifier column from schema; neutral polarity documented; stored rows counted without established polarity, not proven positive assertions; explicit human gate required before scientific capture acceptance.
10. **Zero PostgreSQL Execution & Immutability**: All pre-existing perimeters (`releases/`, `data/raw/`, `data/curated/audit/`) preserved intact.

---

## 6. Phase 2 (GATE-B) Execution Outcome Summary

- **Execution Date & Time**: 2026-11-25
- **Execution Outcome**: **SUCCESS**
- **Database Connection**: `localhost:5432/MFP_QuickV1`, role `usuario`, single `REPEATABLE READ READ ONLY` transaction.
- **Measured Wall-Clock Execution Time**: **0.407 seconds** (Budget: 60.0s).
- **All 13 Machine-Checkable Invariants**: **100% PASS**.
- **Deliverables Published**:
  1. `data/interim/three_source_quickgo/query_cohort_accessions.csv` (SHA-256: `e8920e6aa6889289677756ea98f9ec1312ee8c8942f26b2fd87708cb02fdd73d`)
  2. `data/interim/three_source_quickgo/quickgo_cohort_coverage_profile.csv` (SHA-256: `aa0d352b559b8336564e14fb12b93c51d78ce808892ff3604f9f3e3487537507`)
  3. `docs/reports/quickgo_cohort_profiling_report.md` (SHA-256: `bfddaf0c6cc0367e95d5d7b5b3e156694bf39222e9aaf2bf6b49ad41777eb7be`)
  4. `data/interim/three_source_quickgo/quickgo_profiling_manifest.json` (SHA-256: `a64cfe3e90769aba566da600852e5049e194ba418cd6cc33c7adc9797f381879`, Published STRICTLY LAST).
- **Next Decision Gate**: Phase 3 / GATE-C authorization (Task T07) required before any raw annotation export.
