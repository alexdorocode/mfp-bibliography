# Specification: Three-Source Bibliography–QuickGO Concordance Experiment

- **Proposed Identifier**: `EXP-THREE-SOURCE-QUICKGO-001`
- **Version**: 1.3 — Final Reconciled Specification (Post-Technical Review & Protocol Finalization)
- **Date**: 2026-11-24
- **Project**: `mfp-bibliography` (supporting the PEC research programme)
- **Status**: Normative Specification for Review; Not Implementation Authorization
- **Basis**: Scope defined in [docs/roadmap/three_source_quickgo_experiment_v0_1_en.md](../../docs/roadmap/three_source_quickgo_experiment_v0_1_en.md), revised under ratified human decisions (Questions 1–11), technical review corrections (Sections 3–13), and grounded in repository evidence from candidate release `v0.3.0`, Gate 4 audit deliverables, completed GATE-A database inspection ([docs/reports/quickgo_database_schema_inspection.md](../../docs/reports/quickgo_database_schema_inspection.md)), and historical pilot implementations ([quickgo_concordance.py](../../src/mfp_bibliography/quickgo_concordance.py), [go_aspect_enrichment.py](../../src/mfp_bibliography/go_aspect_enrichment.py)).

---

## 1. Purpose, Scientific Objectives & Operational Boundaries

### 1.1 Purpose
This specification defines the normative contract for extending the historical QuickGO concordance pilot (8 accessions, 353 raw source annotations, 12 pilot pairs) into a comprehensive, reproducible, and descriptive concordance study across the three cataloged multifunctional protein databases:
1. **MoonProt** (`SRC_MOONPROT`)
2. **MultitaskProtDB-II** (`SRC_MULTITASKPROTDB_II`)
3. **PlantMP** (`SRC_PLANTMP`)

The comparison evaluates source-extracted Gene Ontology (GO) annotations against a frozen capture extracted from the local `MFP_QuickV1` PostgreSQL database.

### 1.2 Scientific Objectives & Research Questions
The study is a descriptive concordance evaluation addressing six primary research questions:
1. **Source Annotation Inventory**: What GO terms does each bibliographic source contribute for eligible accessions across Molecular Function (`MF`), Biological Process (`BP`), and Cellular Component (`CC`)?
2. **External QuickGO Inventory**: What GO terms and evidence codes are available in the local `MFP_QuickV1` capture for these identical accessions?
3. **Set Concordance & Overlap**: For each eligible unit and GO aspect, what is the exact intersection ($S \cap Q$), union ($S \cup Q$), source-exclusive complement ($S \setminus Q$), and QuickGO-exclusive complement ($Q \setminus S$)?
4. **Evidence Code Sensitivity**: How do annotation coverage and set concordance transition when evidence restrictions are tightened from all available annotations (`ALL`) to classical experimental evidence (`EXP_CLASSIC`) and expanded high-throughput experimental evidence (`EXP_HIGH`)?
5. **Functional Facet Concordance**: Where bibliographic sources explicitly designate a functional facet (`CANONICAL` vs `MOONLIGHTING` vs `UNASSIGNED` vs complete inventory), how do the respective GO term sets compare against the external QuickGO annotation pool?
6. **Literature Reference Overlap**: At the granularity supported by the data (record-level vs annotation-level), what is the concordance between citations cited in the bibliographic databases and citations linked in QuickGO?

### 1.3 Boundary Distinctions and Scientific Non-Goals (Explicitly Out of Scope)
In accordance with repository governance ([ADR-001](../../docs/decisions/ADR-001-repository-scope.md), [ADR-007](../../docs/decisions/ADR-007-v1-scope-descope-bibliographic-relations.md), and [AGENTS.md](../../AGENTS.md)):
- **Descriptive Study, Not Ground Truth**: QuickGO is an external annotation aggregation, not biological ground truth. Concordance measures curatorial agreement, not biological reality.
- **Concordance Does Not Prove Moonlighting**: Overlap between bibliographic terms and QuickGO terms does not prove multifunctionality or moonlighting; absence of overlap does not disprove it.
- **No Directional Fractions as Machine Learning Metrics**: Directional overlap fractions ($\frac{|S \cap Q|}{|S|}$ and $\frac{|S \cap Q|}{|Q|}$) represent set containment, **NEVER** precision, recall, sensitivity, or specificity.
- **No Machine Learning or Embedding Generation**: Feature engineering, classifier training, and embedding generation are strictly out of scope.
- **No BioData Negative Controls**: `BioData` is a contextual reference population, never a verified negative control set.
- **No Enzyme Commission Classification**: The acronym `EC` in this specification refers strictly and exclusively to **Gene Ontology Evidence Code**, never Enzyme Commission.
- **No Heuristic GO Term Fabrication**: No GO terms may be inferred via regex, keyword matching, or text parsing without explicit provenance.
- **No Baseline Semantic Similarity or Ancestor Expansion**: Baseline concordance relies exclusively on exact string-matched GO CURIE identifiers (`GO:xxxxxxx`). Semantic similarity metrics and graph-based ancestor propagation are non-goals for the baseline.
- **No Catalog Regeneration or Upstream Repair**: This experiment consumes frozen catalog candidate `v0.3.0` as immutable input. It does not regenerate catalog tables or modify entity hashing algorithms.

---

## 2. Input Contracts & Execution Environment

### 2.1 Mandatory Candidate Release Tables (`v0.3.0`)
The experiment operates strictly on the immutable candidate release artifacts located in [releases/mfp-catalog-candidate-v0.3.0/](../../releases/mfp-catalog-candidate-v0.3.0/):
- `mfp_proteins.csv` (1,179 entities for the 3 in-scope sources; 2,367 overall)
- `mfp_source_records.csv` (1,508 records for the 3 in-scope sources; 2,962 overall; SHA-256: `89daf82e254c02943a98d11e7391504596ba86c607f33bf10bf39ae64b023129`)
- `mfp_identifiers.csv`
- `mfp_assertions.csv`
- `mfp_coverage.csv`
- `MANIFEST.json` and `checksums.sha256` (verified SHA-256 integrity)

### 2.2 Raw Source Data Perimeters
- **MoonProt**: 702 raw HTML files in [data/raw/moonprot/](../../data/raw/moonprot/) (`mpid_*.html`).
- **MultitaskProtDB-II**: Immutable CSV in [data/raw/multitaskprotdb-ii/proteins.csv](../../data/raw/multitaskprotdb-ii/proteins.csv) (694 records).
- **PlantMP**: Immutable CSVs in [data/raw/plantmp/](../../data/raw/plantmp/) (`PlantMP_all.csv`, 112 candidate records).

### 2.3 Reference Gene Ontology Snapshot
The reference Gene Ontology OBO snapshot is pinned to:
- **Version**: `releases/2026-01-23`
- **Canonical SHA-256**: `eee63704b5fe1c4680440341e07e759e92a472f3d30272e4f47497aa97943391`
- **Terms Count**: 48,251 primary terms; 3,646 alternate IDs.
- **Local Test Fixture**: [tests/fixtures/test_go_aspect_enrichment/test_ontology.obo](../../tests/fixtures/test_go_aspect_enrichment/test_ontology.obo).

### 2.4 Reference Audit Tables
- [data/curated/audit/three_source_inventory_summary.csv](../../data/curated/audit/three_source_inventory_summary.csv)
- [data/curated/audit/three_source_quarantine_register.csv](../../data/curated/audit/three_source_quarantine_register.csv) (SHA-256: `4870ce2f1f92dc46ef77c08444bf9a1c829c835f07f3e563c7fd0c6f67d4f930`)
- [data/curated/audit/manifest.json](../../data/curated/audit/manifest.json)

---

## 3. Cohort Eligibility, Quarantine Reconciliation & Multi-Source Membership

### 3.1 Source Scope & Aggregation Principle
- **In-Scope Sources**: MoonProt (`SRC_MOONPROT`), MultitaskProtDB-II (`SRC_MULTITASKPROTDB_II`), and PlantMP (`SRC_PLANTMP`).
- **Union Principle (REQ-C01)**: The study cohort comprises the **union of all eligible mappings** across the three sources, not merely the three-way intersection.
- **Source Independence (REQ-C02)**: Comparisons and inventories must be maintained and reported per source. A cross-source pooled view is an additional aggregation, never a replacement for source-specific results.

### 3.2 Quarantine Reconciliation & Deferral Policy (DECISION 4)
In accordance with ratified **Decision 4**, all unresolved or ambiguous accession mappings are strictly excluded from the baseline experiment and deferred to a separate, independently authorized increment.

Forensic reconciliation of `three_source_quarantine_register.csv` against `releases/mfp-catalog-candidate-v0.3.0/mfp_source_records.csv` establishes exactly **62 quarantined syntax records** across the 1,508 candidate source records:

1. **Group 1: Literal `"NA"` Accessions (REQ-C03)**:
   - Exactly **46 records** in MoonProt have `uniprot_id = "NA"` and map to fallback entity `MFP:U:3326c4b6cefa9550`.
   - **Normative Rule**: It is strictly forbidden to query the literal string `"NA"` in `MFP_QuickV1` or the QuickGO API.
   - Group 1 records are excluded as `quarantined_literal_na`.
   - Fallback entity `MFP:U:3326c4b6cefa9550` is an operational catalog grouping bucket and must never be treated as a resolved biological identity.
2. **Group 2: Accessions with UniProt Entry Name Suffixes (REQ-C04)**:
   - Exactly **13 records** in MoonProt contain UniProt entry-name suffixes with underscores (`_`) without parentheses:
     `moonprot_110` (`A0A0H3L8I8_MYCTE`), `moonprot_202` (`A0A0E0UUG2_LISMM`), `moonprot_21` (`A0A0H3L5C8_MYCTE`), `moonprot_365` (`A0A060IG42_STRSU`), `moonprot_505` (`A0A0H3C985_CAUVN`), `moonprot_52` (`A0A0F2E7M6_STROR`), `moonprot_546` (`A0A0H3GBK1_LISM4`), `moonprot_560` (`A0A075WFL4_ARCFL`), `moonprot_57` (`A0A0H2US80_STRPN`), `moonprot_66` (`A0A0H3LHU4_MYCTE`), `moonprot_8` (`A0A0H2UNG6_STRPN`), `moonprot_80` (`A0A0H3LCC3_MYCTE`), `moonprot_88` (`A0A0G7HBY7_9STRE`).
   - **Normative Rule**: Do not perform heuristic truncation or regex stripping in the baseline. These mappings remain pending resolution and are excluded as `quarantined_syntax_suffix`.
3. **Group 3: Accessions with Parenthesized Text (REQ-C04)**:
   - Exactly **2 records** in MoonProt contain parenthesized text:
     `moonprot_464` (`Q61371 (IFT88_MOUSE)`), `moonprot_481` (`Q96EB6 (SIR1_HUMAN)`).
   - **Normative Rule**: Excluded as `quarantined_syntax_parenthesis`. No automatic extraction of inner tokens.
4. **Group 4: Composite Accession Strings (REQ-C04)**:
   - Exactly **1 record** in PlantMP contains a slash-separated string: `plantmp_order_30` (`Q10712/Q42876`).
   - **Normative Rule**: Excluded as `quarantined_syntax_composite`. Do not split into multiple queries in the baseline.
5. **MultitaskProtDB-II Syntax Reconciliation**:
   - Exactly **0 records** in MultitaskProtDB-II have invalid accession syntax in candidate release `v0.3.0` (all 694 records possess valid canonical UniProt accessions). The previously noted token `NA_MULTITASK_356` belongs to out-of-scope source `SRC_MULTIFACETEDPROTDB` (`multifacetedprotdb_row_356`), which was excluded under structural integrity, not syntax.

### 3.3 Two Distinct Logical Relations & Multi-Source Representation (DECISION Q1-B & Technical Review §4)
To avoid count inflation, loss of source provenance, or Cartesian products in profiling, the pipeline formally defines two distinct logical relations derived strictly from eligible records:

1. **Logical Relation 1: Query Cohort ($R_{cohort}$)**:
   - **Cardinality**: Exactly **1,162 rows** (one row per unique canonical UniProtKB accession).
   - **Role**: Serves as the outer query denominator for database joins and global deduplication.
   - **Validation Checks**:
     * Total candidate source records: exactly 1,508.
     * Quarantined syntax records: exactly 62.
     * Eligible source records: exactly 1,446.
     * Unique canonical query accessions: exactly 1,162.
     * Biological accession format validation: 100% of 1,162 accessions conform to `UNIPROT_ACCESSION_REGEX = r"^([A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9]|[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9][A-Z][A-Z0-9]{2}[0-9])$"`.
     * SQL transport alphanumeric safety check: 100% of 1,162 accessions conform to `SQL_SAFE_IDENTIFIER_REGEX = r"^[A-Z0-9]+$"`, ensuring pure alphanumeric uppercase characters with zero punctuation, quotes, whitespace, or SQL metacharacters.
     * Canonical bare newline text SHA-256: `06ce8304301f2496ba2e20394c7a4fe327d6f6f8d3a7d19ee3a30c92361d52c7`.
     * Canonical CSV (`accession\n...`) SHA-256: `e8920e6aa6889289677756ea98f9ec1312ee8c8942f26b2fd87708cb02fdd73d`.
2. **Logical Relation 2: Source Membership Relation ($R_{membership}$)**:
   - **Cardinality**: Exactly **1,435 pairs** of `(accession, source_name)` across the eligible records.
   - **Source Allowlist Validation**: 100% of source identifiers must belong to `ALLOWED_SOURCES = {'SRC_MOONPROT', 'SRC_MULTITASKPROTDB_II', 'SRC_PLANTMP'}`.
   - **Distribution by Source**:
     * MoonProt (`SRC_MOONPROT`): 641 unique accessions.
     * MultitaskProtDB-II (`SRC_MULTITASKPROTDB_II`): 685 unique accessions.
     * PlantMP (`SRC_PLANTMP`): 109 unique accessions.
     * Sum across sources: $641 + 685 + 109 = 1,435$ pairs.
   - **Cross-Source Overlap Structure**:
     * In exactly 1 source: 893 accessions.
     * In exactly 2 sources: 265 accessions.
     * In all 3 sources: 4 accessions (`P00338`, `P04406`, `P07195`, `P10599`).
     * Total unique accessions: $893 + 265 + 4 = 1,162$.
     * Total memberships: $893(1) + 265(2) + 4(3) = 1,435$.
   - **Non-Additivity Invariant**: Because 269 accessions belong to multiple sources, source-level counts are **NEVER additive** across sources. Global aggregates must be computed over the deduplicated query cohort, while source-level aggregates are computed over each source's specific accession slice.
   - **Serialization in Per-Accession Deliverables**:
     * In `quickgo_cohort_coverage_profile.csv`, source memberships are stored in column `source_membership` as a pipe-separated string sorted in strict alphabetical order of canonical source identifiers:
       e.g., `SRC_MOONPROT`, `SRC_MOONPROT|SRC_MULTITASKPROTDB_II`, or `SRC_MOONPROT|SRC_MULTITASKPROTDB_II|SRC_PLANTMP`.
     * This eliminates the need for an extra file while guaranteeing lossless, machine-checkable membership provenance without duplicating cohort rows.

---

## 4. QuickGO Database Origin, Discovered Schema & Bounded Profiling Contract

### 4.1 Confirmed Live Database Schema & Data Types (GATE-A Completed & Technical Review §7)
Inspection of the live system catalog in Task T04 ([docs/reports/quickgo_database_schema_inspection.md](../../docs/reports/quickgo_database_schema_inspection.md)) established the authoritative schema in schema `public`:
- **Core Tables and Verified Column Types**:
  1. `public.accession`:
     * `code`: `character varying` (NOT NULL, Primary Key).
     * `primary`: `boolean` (nullable).
     * `protein_id`: `character varying` (nullable, Foreign Key $\to$ `protein.id`).
  2. `public.protein`:
     * `id`: `character varying` (NOT NULL, Primary Key) — entry-name style identifier (e.g. `RFAH_ECOLI`).
  3. `public.go_terms`:
     * `go_id`: `character varying` (NOT NULL, Primary Key) — canonical GO CURIE (e.g. `GO:0008150`).
     * `category`: `character varying` (NOT NULL) — aspect indicator.
  4. `public.protein_go_term_annotation`:
     * `id`: `integer` (NOT NULL, Primary Key) — synthetic auto-incrementing annotation row ID.
     * `protein_id`: `character varying` (NOT NULL, Foreign Key $\to$ `protein.id`).
     * `go_id`: `character varying` (NOT NULL, Foreign Key $\to$ `go_terms.go_id`).
     * `evidence_code`: `character varying` (NOT NULL) — 2- or 3-letter code.
     * `publication_id`: `character varying` (nullable) — reference token.
- **Foreign Keys**: All foreign key relationships are strictly single-column joins on `character varying` fields (`protein_id`, `go_id`).
- **Unique Constraint**: `uq_pga_protein_go_evidence_publication` on `(protein_id, go_id, evidence_code, publication_id)`.
- **Confirmed Absent Columns**: `qualifier`, `assigned_by`, `eco_code`, `date`, `with_from`, and `annotation_extension` do NOT exist.
- **Confirmed Facet Purity**: Schema contains zero facet columns. Every QuickGO annotation has `functional_facet = UNASSIGNED`.

### 4.2 Exact Accession Matching, Counting Units & Alias Metrics (DECISION Q4-A & Technical Review §5)
- **Matching Join**: Query accessions are matched strictly against `accession.code`. They are never replaced with primary accessions or filtered by `accession.primary = true`.
- **Explicit Counting Units**: To eliminate ambiguity between physical rows and joined associations, the following distinct metrics are defined:
  1. $N_{acc,query}$: Total unique query accessions submitted (1,162).
  2. $N_{acc,matched}$: Cohort accessions present in `public.accession.code`.
  3. $N_{acc,resolved}$: Cohort accessions with non-NULL `protein_id` resolving to a record in `public.protein.id`.
  4. $N_{prot,distinct}$: Distinct resolved internal protein identifiers (`protein.id`) linked to cohort accessions.
  5. $N_{assoc}$: Accession-annotation association count (sum of per-accession stored annotation rows: $\sum_{i=1}^{1,162} \text{stored\_annotation\_rows\_count}_i$).
  6. $N_{annot,distinct}$: Distinct physical annotation rows (`protein_go_term_annotation.id`) linked to distinct resolved proteins.
  7. $N_{go,distinct}$: Distinct GO term identifiers (`pga.go_id`) linked to distinct resolved proteins.
- **Alias Convergence Metrics & Exact Mathematical Invariants**:
  When multiple cohort accessions link to the same internal `protein.id`:
  * Let $k_p = |\{c \in \text{cohort} : \text{resolved\_protein}(c) = p\}|$ be the number of cohort accessions mapping to protein $p$.
  * Let $a_p$ be the number of physical annotation rows for protein $p$ in `protein_go_term_annotation`.
  * $N_{prot,convergent}$: Number of distinct resolved proteins mapped to by $\ge 2$ cohort accessions ($|\{p : k_p \ge 2\}|$).
  * $N_{acc,convergent}$: Number of cohort accessions mapping to convergent proteins ($\sum_{p : k_p \ge 2} k_p$).
  * $N_{acc,excess}$: Additional alias accessions beyond one per resolved protein ($\sum_{p} (k_p - 1) = N_{acc,resolved} - N_{prot,distinct}$).
  * Total cohort accession–annotation associations:
    $$N_{assoc} = \sum_{p} k_p a_p$$
  * Total distinct physical annotations across resolved proteins:
    $$N_{annot,distinct} = \sum_{p} a_p$$
  * Difference and Inequality:
    $$N_{assoc} - N_{annot,distinct} = \sum_{p} (k_p - 1) a_p \ge 0$$
    since $k_p \ge 1$ for all resolved proteins and $a_p \ge 0$.
  * **Exact Alias Equality Condition**:
    $$N_{assoc} = N_{annot,distinct} \iff \sum_{p} (k_p - 1) a_p = 0 \iff (\forall p \text{ with } a_p > 0 \implies k_p = 1)$$
    That is, equality holds if and only if no *annotated* resolved protein has more than one cohort accession. Having zero excess alias accessions overall ($N_{acc,excess} = 0$) is sufficient, but **NOT necessary**; excess alias accessions occurring exclusively among proteins with zero annotations ($a_p = 0$) do not inflate $N_{assoc}$. In global profiling, deduplicated annotation row counts are derived directly from distinct resolved proteins, **never** by summing per-accession counts.

### 4.3 Four-Way Cohort Coverage States & Structural Precedence (DECISION Q2-B & Technical Review §9)
To distinguish external missingness, database linkage gaps, and legitimate zero counts, each of the 1,162 query accessions is classified into exactly one of four mutually exclusive states under strict precedence:

1. `absent_from_database` (Precedence 1):
   - Condition: `accession.code IS NULL` (accession string does not exist in `public.accession`).
2. `unlinked_in_database` (Precedence 2):
   - Condition: `accession.code IS NOT NULL` AND (`accession.protein_id IS NULL` OR `protein.id IS NULL`).
   - Structural note: Under enforced foreign keys, non-NULL `accession.protein_id` must resolve to `protein.id`. This state identifies accessions present in the accession index but lacking linked protein records.
3. `zero_annotations_found` (Precedence 3):
   - Condition: `protein.id IS NOT NULL` AND `COUNT(protein_go_term_annotation.id) = 0`.
   - Legitimate zero count: Protein is indexed in database, but zero GO annotations are stored ($|Q| = 0$). When evaluated against source claims in Phase 5, evaluates conditionally under Case B (if source is non-empty: $|S| > 0, |Q| = 0 \implies J = 0.0$) or Case D (if source is also empty: $|S| = 0, |Q| = 0 \implies J = \text{NULL}$).
4. `annotated_in_database` (Precedence 4):
   - Condition: `protein.id IS NOT NULL` AND `COUNT(protein_go_term_annotation.id) >= 1`.
   - Populated QuickGO inventory ($|Q| > 0$): Eligible for concordance evaluation under Case A (if source non-empty: $|S| > 0, |Q| > 0$) or Case C (if source empty: $|S| = 0, |Q| > 0 \implies J = 0.0$).

### 4.4 NOT-Modifier Provenance Prerequisite (DECISION Q6-B & Technical Review §13)
- **Schema Reality**: Physical table `protein_go_term_annotation` contains no `qualifier` or negation column.
- **Repository Documentation Evidence**: As established in Gate A and pilot documentation, `MFP_QuickV1` was loaded externally from `CBBIO/BioData` (commit `ed073bd...`). The ETL code is not present in this repository.
- **Neutral Polarity Invariant**:
  * The absence of a qualifier column does not prove that original annotations were positive, negative, or filtered.
  * The original modifier may not have been preserved; original assertion polarity remains unknown.
- **Operational Boundary**:
  * Coverage profiling under GATE-B may proceed only after explicit approval of the execution protocol.
  * Before accepting any capture for scientific comparison, the scientific lead must review this uncertainty and authorize proceeding under a neutral qualifier policy (`qualifier_status = 'not_captured'`). Under no circumstances may `NOT` exclusion be assumed without empirical evidence.

### 4.5 Missing Provider & Date Information (DECISION Q7-A)
- Columns `assigned_by` and annotation `date` are confirmed absent.
- `assigned_by` is recorded as explicitly unrecorded (`NULL`). No default values may be fabricated.
- Annotation `date` is recorded as explicitly unrecorded (`NULL`). Protein modification timestamps (`protein.updated_at`) must **NEVER** be substituted for annotation dates.

### 4.6 Repeated Support Analysis Where `publication_id IS NULL` (DECISION Q8-A & Technical Review §8)
- **Constraint Behavior**: The composite unique constraint `uq_pga_protein_go_evidence_publication` treats `NULL` values as distinct under standard SQL rules. Therefore, multiple rows for the same `(protein_id, go_id, evidence_code)` may exist where `publication_id IS NULL`.
- **Grouping Key**: Strictly `(protein_id, go_id, evidence_code)` over rows where `publication_id IS NULL`.
- **Reported Metrics**:
  * Number of repeated-support groups ($n_g > 1$).
  * Number of annotation rows in repeated groups ($\sum n_g$).
  * Number of excess rows ($\sum (n_g - 1)$).
  * Maximum group size ($\max(n_g)$).
- **Preservation Invariant**: Original database rows and primary keys (`pga.id`) must be preserved without merging or deduplication.

### 4.7 Final Eight-Field Per-Accession Deliverable Contract (Technical Review §3 & §12)
Execution of GATE-B bounded profiling produces a dedicated per-accession table (`data/interim/three_source_quickgo/quickgo_cohort_coverage_profile.csv`) strictly conforming to this 8-field contract:
1. `accession` (string, canonical UniProt accession, NOT NULL).
2. `source_membership` (string, sorted pipe-separated source identifiers e.g. `SRC_MOONPROT|SRC_MULTITASKPROTDB_II`, NOT NULL).
3. `coverage_status` (enum: `annotated_in_database`, `zero_annotations_found`, `unlinked_in_database`, `absent_from_database`, NOT NULL).
4. `protein_id_resolved` (boolean: `true` if `accession.protein_id` resolves to `protein.id`, else `false`, NOT NULL).
5. `stored_annotation_rows_count` (integer $\ge 0$, count of actual annotation rows linked to this accession's resolved protein, NOT NULL).
6. `distinct_go_terms_count` (integer $\ge 0$, count of distinct GO IDs linked to this accession's resolved protein, NOT NULL).
7. `experimental_annotation_rows_count` (integer $\ge 0$, count of actual annotation rows linked to this accession's resolved protein with evidence code in `EXP_HIGH`, NOT NULL).
8. `has_unassessed_evidence_annotations` (boolean: strictly `true` iff $\ge 1$ actual annotation row [`pga.id IS NOT NULL`] has evidence code that is NULL, blank, or not in the recognized standard GO evidence code vocabulary; strictly `false` if `stored_annotation_rows_count = 0`, NOT NULL).

*Explicit Exclusions*: Strictly excludes GO IDs, publication IDs, sequences, raw annotation rows, and internal database `protein_id` strings.

**Exact Source-Level Output Scope & Non-Additivity Rules**:
- *Source Accession Coverage Breakdown*: Derived directly from B7 by matching each canonical source token via exact token membership (e.g. splitting `source_membership` on `|` and testing `'SRC_MOONPROT' in tokens`, or exact pattern matching `(^|\|)SRC_MOONPROT(\||$)`). Substring matching is prohibited.
- *Source Accession–Annotation Associations*: Summing `stored_annotation_rows_count` across accessions with exact membership in a specific source yields the total *source accession–annotation associations* ($N_{assoc,source}$), NOT physical distinct annotation rows, because intra-source alias accessions duplicate row counts for shared resolved proteins.
- *Strict Non-Additivity of Distinct GO Terms*: Summing `distinct_go_terms_count` across accessions within a source does **NOT** equal source-wide distinct GO terms, as distinct accessions frequently share overlapping GO terms. Distinct GO terms cannot be summed across rows.
- *Bound on Source Deduplication*: GATE-B profiling deliverables are derived strictly from the query cohort denominator and the 8-field per-accession table (`quickgo_cohort_coverage_profile.csv`). Consequently, source-level reporting in the GATE-B profiling report is strictly limited to (a) accession coverage distributions per source, and (b) accession–annotation associations per source. Deduplicated physical annotation counts and distinct GO term counts per source cannot be derived from accession-level deliverables without full annotation inventories, and are **NOT** promised or computed in GATE-B; they are formally deferred to Phase 4/5 pipeline slice execution when raw annotations captured under GATE-C are evaluated.

---

## 5. Evidence Filtering Contract & Reporting Priority (DECISION 2 & Technical Review §3, §6)

### 5.1 Traceable Evidence Code Reference Vocabulary
To eliminate conflation between experimental, non-experimental, and unassessed evidence, the pipeline adheres to the standard Gene Ontology / Evidence & Conclusion Ontology (ECO) vocabulary:
1. **Experimental Evidence Tiers**:
   - `EXP_CLASSIC` (6 codes): `EXP`, `IDA`, `IPI`, `IMP`, `IGI`, `IEP`.
   - `EXP_HIGH` (11 codes): `EXP_CLASSIC` $\cup$ `{HTP, HDA, HMP, HGI, HEP}`.
2. **Recognized Non-Experimental Evidence (15 codes)**:
   - Computational / Sequence: `ISS`, `ISO`, `ISA`, `ISM`, `IGC`, `IBA`, `IBD`, `IKR`, `IRD`, `RCA`.
   - Author Statement: `TAS`, `NAS`.
   - Curatorial / Electronic: `IC`, `IEA`.
   - No Biological Data: `ND`.
3. **Unassessed / Uninterpretable Evidence**:
   - Missing or blank (`evidence_code IS NULL OR TRIM(evidence_code) = ''`).
   - Unrecognized syntax (any string outside the 26 recognized codes above).

*Non-Conflation Rule*: Recognized non-experimental codes (such as `IEA`, `ISS`, `TAS`) must **NEVER** be classified as `UNASSESSED`. Unassessed evidence is strictly restricted to missing, blank, or unrecognized strings.

### 5.2 Mandatory Nested Evidence Filters
All three filters are mandatory to compute and retain:
1. **`ALL` (Unrestricted Policy)**: Includes all annotation rows regardless of evidence code.
2. **`EXP_CLASSIC` (Classic Experimental Evidence)**: Restricted strictly to the 6 classical codes.
3. **`EXP_HIGH` (Expanded High-Throughput Evidence)**: Restricted to the 11 experimental codes.

Nested set containment holds strictly:
$$\text{EXP\_CLASSIC} \subseteq \text{EXP\_HIGH} \subseteq \text{ALL}$$

### 5.3 Reporting Priority
- **Main Scientific Baselines**: `ALL` and `EXP_CLASSIC` are the primary reporting tiers.
- **Mandatory Sensitivity Analysis**: `EXP_HIGH` is a mandatory secondary sensitivity analysis.
- **Auxiliary Category**: High-throughput exclusive codes (`EXP_HIGH_HTP_ONLY = EXP_HIGH \setminus EXP_CLASSIC`) may be reported as an auxiliary category, but must never replace the cumulative `EXP_HIGH` filter.

---

## 6. Functional Facet Invariants & Mandatory Comparisons (DECISION 6)

### 6.1 Four Mandatory Bibliographic Subsets
For every eligible comparison unit, aspect, evidence filter, and ontology view, the pipeline evaluates four distinct bibliographic facet subsets against the corresponding external QuickGO inventory:
1. **`COMPLETE`**: Complete bibliographic inventory for the unit.
2. **`CANONICAL`**: Terms explicitly linked to canonical function.
3. **`MOONLIGHTING`**: Terms explicitly linked to moonlighting function.
4. **`UNASSIGNED`**: Terms with unassigned facet linkage.

### 6.2 QuickGO Facet Invariant (Universal `UNASSIGNED`)
- **Universal Rule**: Every QuickGO annotation, without exception, has `functional_facet = UNASSIGNED`.
- **No QuickGO Subsetting**: When comparing a bibliographic subset (`CANONICAL` or `MOONLIGHTING`) against QuickGO, **QuickGO annotations are NOT filtered by facet**. The subset label describes the bibliographic inventory, not a transferred QuickGO classification.
- **Zero Facet Transfer**: QuickGO annotations never inherit a functional facet from bibliographic records.

---

## 7. Literal GO ID Baseline & Aspect Enrichment (DECISION 5)

### 7.1 Literal Comparison Baseline
- Concordance is evaluated on **original GO IDs** (`source_go_id`) without silently substituting alternative or replacement identifiers.
- The comparison baseline relies strictly on literal string equality (`GO:xxxxxxx`).
- Normalized-ID remapping is not a mandatory baseline in this increment.

### 7.2 Aspect Enrichment & Decoupled Identifier Tracking
Missing aspects are derived from the pinned reference ontology snapshot (`releases/2026-01-23`, SHA-256: `eee63704b...`) using [go_aspect_enrichment.py](../../src/mfp_bibliography/go_aspect_enrichment.py).

The observation store tracks:
1. `source_go_id`: Original GO CURIE from raw source.
2. `ontology_resolution_status`: State machine classification (`resolved_primary`, `resolved_secondary_alt_id`, `obsolete_replaced_by`, `obsolete_unreplaced`, `unknown_identifier`).
3. `resolved_go_id`: Current primary term if resolved via secondary mapping.
4. `replaced_by_go_id`: Replacement term if obsolete.
5. `source_declared_aspect`: Original aspect if declared in raw source.
6. `derived_aspect`: Aspect derived from ontology namespace (`BP`, `MF`, `CC`).
7. `comparison_go_id`: Identifier used in comparison (strictly `source_go_id` for literal baseline).

---

## 8. Primary Reporting Level, Evaluability Matrix & Set Metrics (DECISION 1 & 3)

### 8.1 Reporting Levels (DECISION 1)
- **Primary Scientific Reporting Level**: **Aggregated Accession-by-Source Level**.
  * Composite Key: `(accession, source_id, aspect, evidence_filter, ontology_view, facet_subset)`.
  * `protein_id` is retained as an operational catalog identifier without assuming it is interchangeable with a biologically verified accession.
- **Mandatory Diagnostic Detail**: **Source-Record Level**.
  * Composite Key: `(source_record_id, accession, source_id, aspect, evidence_filter, ontology_view, facet_subset)`.
  * Preserves source-record multiplicity and raw assertion provenance.

### 8.2 Evaluability Matrix & Metric Nullability (DECISION 3)
For known, complete inventories $S$ (bibliographic source) and $Q$ (QuickGO), metrics are defined across five mutually exclusive evaluability states:

| State | Condition | Jaccard ($J$) | $\text{frac}_{S \in Q}$ | $\text{frac}_{Q \in S}$ | $|S \cap Q|$ | $|S \cup Q|$ | $|S \setminus Q|$ | $|Q \setminus S|$ | Analytical Meaning |
|---|---|---|---|---|---|---|---|---|---|
| **Case A** | $|S| > 0$ and $|Q| > 0$ | $\frac{\|S \cap Q\|}{\|S \cup Q\|}$ | $\frac{\|S \cap Q\|}{\|S\|}$ | $\frac{\|S \cap Q\|}{\|Q\|}$ | $O$ | $U$ | $C_S$ | $C_Q$ | Both inventories populated; compute all metrics normally. |
| **Case B** | $|S| > 0$ and $|Q| = 0$ | `0.0` | `0.0` | `NULL` | `0` | $\|S\|$ | $\|S\|$ | `0` | Source-exclusive inventory; QuickGO empty. |
| **Case C** | $|S| = 0$ and $|Q| > 0$ | `0.0` | `NULL` | `0.0` | `0` | $\|Q\|$ | `0` | $\|Q\|$ | QuickGO-exclusive inventory; source empty. |
| **Case D** | $|S| = 0$ and $|Q| = 0$ | `NULL` | `NULL` | `NULL` | `0` | `0` | `0` | `0` | Both inventories empty under policy; ratio is mathematically undefined ($0/0$). |
| **Case E** | Retrieval failed, unlinked, absent, or unresolved | `NULL` | `NULL` | `NULL` | `NULL` | `NULL` | `NULL` | `NULL` | Incomplete or unassessed inventory; metrics must not be manufactured. |

---

## 9. Bibliographic Reference Concordance

### 9.1 Citation Granularity & Linkage
- MultitaskProtDB-II and MoonProt link citations primarily at the record/entity level.
- Reference overlap is computed strictly at the **record/entity level** after normalizing to canonical CURIEs (`PMID:<digits>`, `DOI:<doi>`).
- Syntactic categorization of references in QuickGO (`BARE_NUMERIC_PMID`, `GO_REF_CURIE`, `NULL_REFERENCE`) does not constitute bibliographic validation of cited contents.

---

## 10. Traceability & Internal Identifiers Contract

### 10.1 Lossless Observation Provenance
- Replace "bijective" term traceability with **complete, lossless provenance**: every unique GO term row in the concordance matrix maps to all supporting raw source observations via an observation linking ledger (`concordance_observation_links.csv`).
- Original source annotation identifiers must be preserved in their native form.

---

## 11. Acceptance Criteria (AC01–AC20)

- **AC01 (Reconciled Perimeter Accounting)**: Exactly 1,446 eligible records and 62 quarantined syntax records accounted for in `cohort_eligibility_ledger.csv`.
- **AC02 (Zero NA Querying)**: Literal `"NA"` and its fallback entity are never queried.
- **AC03 (No Silent Accession Repair)**: Ambiguous accessions are quarantined without heuristic repair.
- **AC04 (Lossless Provenance Tracing)**: Unique GO term rows trace losslessly to all supporting raw source observations.
- **AC05 (Nested Evidence Filters with EXP_HIGH Sensitivity)**: Exact set membership is tested; $\text{EXP\_CLASSIC} \subseteq \text{EXP\_HIGH} \subseteq \text{ALL}$ holds strictly; `EXP_HIGH` is emitted as a mandatory secondary sensitivity table.
- **AC06 (QuickGO Facet Purity)**: 100% of QuickGO annotations have `functional_facet = UNASSIGNED`. QuickGO is not filtered by facet.
- **AC07 (Query State Disambiguation)**: Coverage states (`annotated_in_database`, `zero_annotations_found`, `unlinked_in_database`, `absent_from_database`) are strictly distinguished from operational query failures.
- **AC08 (Dual Reporting Levels Generated)**: Aggregated accession-by-source level emitted as primary; source-record level emitted as mandatory diagnostic detail.
- **AC09 (Ratified Metric Nullability & Zero Enforcement)**: Metrics adhere strictly to the 5-case evaluability matrix.
- **AC10 (Exact Set Arithmetic)**: For all populated inventories, $|S \cap Q| + |S \setminus Q| = |S|$ and $|S \cup Q| = |S| + |Q| - |S \cap Q|$.
- **AC11 (Reference Concordance Boundary)**: Reference overlap evaluated strictly at record/entity level without fabricated annotation links.
- **AC12 (Deterministic Bitwise Reproducibility)**: Successive executions on identical inputs generate bitwise identical outputs with matching SHA-256 digests.
- **AC13 (Pilot Baseline Regression Alignment)**: Historical pilot outputs preserved; regressions test both pilot conventions and ratified 5-case evaluability rules with explicit transition documentation.
- **AC14 (Immutability Protection)**: Zero modifications to `releases/`, `data/raw/`, `data/curated/audit/`, or `data/interim/pilot/`.
- **AC15 (Deterministic Cohort Derivation Verification)**: Query cohort derived deterministically, yielding exactly 1,162 unique canonical accessions with verified SHA-256 digests (`06ce8304...` bare text, `e8920e6a...` CSV).
- **AC16 (GATE-B Protocol Safeguards & Deadline-Safe Coprocess Execution)**: Protocol restricted to inline CTE transport, single `REPEATABLE READ READ ONLY` transaction, 15s statement timeout, 5s lock timeout, 60s total execution budget + 2s cancellation grace, standard-library `selectors` coprocess orchestration with concurrent bounded stderr draining, distinct sentinels, separate multiline command termination (`ROLLBACK;\n\q\n`), and accurate server-side cleanup documentation.
- **AC17 (Unassessed Evidence Non-Conflation)**: Non-experimental codes are never labeled `UNASSESSED`. In the 8-field per-accession table, `has_unassessed_evidence_annotations` is strictly `false` for accessions with 0 annotations. Evidence evaluated only on real rows (`pga.id IS NOT NULL`).
- **AC18 (Multi-Source & Exact Mathematical Invariants)**: Source memberships are preserved without cohort row duplication. Protein-count identities ($N_{prot,ALL,B3b} \equiv N_{prot,annotated,B1}$ and $N_{prot,annotated,B1} + N_{prot,zero,B1} \equiv N_{prot,distinct,B2}$) and exact alias equality condition ($N_{assoc} = N_{annot,distinct} \iff \forall p, a_p > 0 \implies k_p = 1$) formally verified.
- **AC19 (Strict Pre-Connection Collision Check & Manifest-Last Completion Marker)**: All 4 destination artifact paths verified non-existent before connecting to PostgreSQL. Artifact publication stages files in private temporary directory; success manifest published strictly last as completion marker. A run is valid iff manifest exists with matching checksums; failure diagnostics never modify existing reports in-place.
- **AC20 (Static Relational Edge Cases)**: Relational behavior across 8 edge-case scenarios (Scenarios A through H) formally analyzed and documented in Section 3.7 of [verification.md](verification.md) without database execution.

---

## 12. Ratified Decisions & Operational Gates

### 12.1 Ratified Decisions Record
- **DECISION 1 (Primary Reporting Level)**: Aggregated level primary; source-record level diagnostic detail.
- **DECISION 2 (Evidence Tiers & Priority)**: `ALL` and `EXP_CLASSIC` primary; `EXP_HIGH` mandatory sensitivity analysis; nested sets.
- **DECISION 3 (Observed Empty Sets & Nullability)**: 5-case evaluability matrix replacing universal NULL.
- **DECISION 4 (Quarantine Deferral & Reconciliation)**: 62 quarantined records deferred; 1,446 eligible records reconciled.
- **DECISION 5 (Literal GO ID Baseline)**: Original GO IDs compared without silent alternative/replacement ID substitution.
- **DECISION 6 (Mandatory Facet Subsets)**: Four bibliographic subsets evaluated against unfiltered QuickGO inventory.
- **DECISION 7 (Documentation & Proposed Inspection Only)**: Phase bounded to documentation reconciliation and metadata inspection protocol authoring.
- **DECISION Q1-B (Cohort Derivation)**: Local read-only deterministic derivation from release `v0.3.0` and quarantine register.
- **DECISION Q2-B (Profiling Scope)**: Bounded field-aptitude and coverage profiling strictly over the 1,162 accessions.
- **DECISION Q3-B (Deliverables & Per-Accession Contract)**: Global and source aggregates plus 8-field per-accession table (`quickgo_cohort_coverage_profile.csv`).
- **DECISION Q4-A (Accession Matching)**: Exact matching on `accession.code`, alias-aware aggregate counting.
- **DECISION Q5-A (Discrepancy Stop)**: Immediate stop on any cohort derivation or profiling count mismatch.
- **DECISION Q6-B (NOT-Modifier Review)**: Coverage profiling authorized to proceed only after explicit approval of this execution protocol; report uncertainty regarding upstream ETL NOT-modifier handling before scientific capture acceptance.
- **DECISION Q7-A (Provider & Date Limitations)**: `assigned_by` = NULL, `date` = NULL; do not substitute protein update dates.
- **DECISION Q8-A (Repeated Support Rows)**: Profile duplicate support tuples where `publication_id IS NULL` while preserving original rows.
- **DECISION Q9-A (Failure & Budget Safeguards)**: Stop on first error; 15s statement timeout, 60s total budget; rollback on error.
- **DECISION Q10-B (Artifact Contracts)**: Dedicated contracts defined under `data/interim/three_source_quickgo/` and `docs/reports/`.
- **DECISION Q11-A (Preparation Only)**: Author GATE-B protocol in master documents; stop for approval before connecting to database.

### 12.2 Operational Gates Sequence
1. **GATE-A: Database Metadata Inspection**: **COMPLETED**. Live PostgreSQL schema catalog inspection executed and documented in [docs/reports/quickgo_database_schema_inspection.md](../../docs/reports/quickgo_database_schema_inspection.md).
2. **GATE-B: Bounded Cohort Profiling Protocol**: **PENDING HUMAN AUTHORIZATION**. Review of the exact GATE-B profiling protocol and authorization to execute read-only cohort profiling over the 1,162 accessions.
3. **GATE-C: Bounded Snapshot Export Approval**: Human authorization required to export raw annotations and coverage for the 1,162 accessions into interim capture artifacts.
4. **GATE-D: Pipeline Implementation & Concordance Synthesis**: Human authorization required to execute full concordance pipeline across the three sources.
