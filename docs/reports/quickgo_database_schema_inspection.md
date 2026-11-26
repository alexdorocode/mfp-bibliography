# PostgreSQL Database Metadata Inspection Report: `MFP_QuickV1`

- **Initiative Identifier**: `EXP-THREE-SOURCE-QUICKGO-001`
- **Execution Date**: 2026-11-24
- **Inspection Authority**: Explicit GATE-A Authorization from Scientific Lead
- **Target System**: PostgreSQL on `localhost:5432`, Database: `MFP_QuickV1`, Role: `usuario`
- **Status**: **GATE-A Inspection Successfully Completed (Catalog Metadata Confirmed)**
- **Governing Protocol**: Section 4 of [plan.md](../../specs/three-source-quickgo-experiment/plan.md)

---

## 1. Inspection Identity & Administrative Scope

### 1.1 Objective
Execute the bounded, read-only metadata catalog discovery defined in Section 4 of [plan.md](../../specs/three-source-quickgo-experiment/plan.md) to discover administrative schema structures (tables, columns, types, keys, constraints, and indexes) in local database `MFP_QuickV1` without accessing, scanning, or extracting user data rows.

### 1.2 Target Specification
- **Host**: `localhost` (127.0.0.1)
- **Port**: `5432`
- **Database**: `MFP_QuickV1`
- **User / Role**: `usuario`
- **Client**: `psql` (PostgreSQL client version 16+)
- **Execution Mode**: Non-interactive batch, transaction-level read-only safeguards, zero application row reading.

---

## 2. Execution Safeguards & Connection Record

### 2.1 Chronological Execution History
1. **Initial Execution Attempt (Failed)**:
   - Connection executed using `PGCONNECT_TIMEOUT=10 psql -h localhost -U usuario -d MFP_QuickV1 -w -X -v ON_ERROR_STOP=1`.
   - Result: Server reached on `127.0.0.1:5432`, but connection was rejected: `fe_sendauth: no password supplied` (exit code 2).
   - Safe stop applied: Process terminated immediately without credential guessing or network scanning.
2. **Subsequent Resumption Attempt (Successful)**:
   - Following local credential provisioning by the user, connection was re-executed using the authorized non-interactive batch mechanism with `-w` (no password prompt) and `-X` (no `.psqlrc`).
   - Result: Successful connection establishment to `MFP_QuickV1`.
   - All 6 approved catalog metadata queries executed and committed cleanly within a single read-only transaction.

### 2.2 Applied Session Safeguards
In strict accordance with the approved protocol, the session opened with:
```sql
BEGIN TRANSACTION READ ONLY;
SET statement_timeout = '15s';
SET lock_timeout = '5s';
SET idle_in_transaction_session_timeout = '15s';
```
- **Transaction Mode**: Read-only transaction verified. Any attempt to write, alter, or drop would fail immediately.
- **Role Privileges vs Transaction Constraints**: Role `usuario` executed within an explicit `READ ONLY` transaction block. Account-level DDL/write privileges were not tested or exercised.
- **Transaction Termination**: Transaction closed cleanly via `COMMIT;` after reading catalog views.

---

## 3. Query Execution Record

All six schema-independent catalog queries specified in Section 4.5 of [plan.md](../../specs/three-source-quickgo-experiment/plan.md) were executed:

| Query ID | Target Catalog & Scope | Executed SQL | Status | Observed Cardinality |
|---|---|---|---|---|
| **Query 1** | User schemas enumeration | `SELECT schema_name FROM information_schema.schemata WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'pg_toast') ORDER BY schema_name;` | **SUCCESS** | 1 schema (`public`) |
| **Query 2** | Tables & views enumeration | `SELECT table_schema, table_name, table_type FROM information_schema.tables WHERE table_schema NOT IN ('pg_catalog', 'information_schema') ORDER BY table_schema, table_name;` | **SUCCESS** | 12 base tables |
| **Query 3** | Column definitions & types | `SELECT table_schema, table_name, column_name, ordinal_position, data_type, is_nullable FROM information_schema.columns WHERE table_schema NOT IN ('pg_catalog', 'information_schema') ORDER BY table_schema, table_name, ordinal_position;` | **SUCCESS** | 68 columns across 12 tables |
| **Query 4** | Primary keys & unique constraints | `SELECT tc.table_schema, tc.table_name, tc.constraint_name, tc.constraint_type, kcu.column_name FROM information_schema.table_constraints tc JOIN information_schema.key_column_usage kcu ON tc.constraint_name = kcu.constraint_name AND tc.table_schema = kcu.table_schema WHERE tc.table_schema NOT IN ('pg_catalog', 'information_schema') AND tc.constraint_type IN ('PRIMARY KEY', 'UNIQUE') ORDER BY tc.table_schema, tc.table_name, kcu.ordinal_position;` | **SUCCESS** | 18 constraint key definitions |
| **Query 5** | Foreign key relationships | `SELECT tc.table_schema, tc.table_name, kcu.column_name AS local_column, ccu.table_schema AS foreign_table_schema, ccu.table_name AS foreign_table_name, ccu.column_name AS foreign_column_name FROM information_schema.table_constraints tc JOIN information_schema.key_column_usage kcu ON tc.constraint_name = kcu.constraint_name AND tc.table_schema = kcu.table_schema JOIN information_schema.constraint_column_usage ccu ON ccu.constraint_name = tc.constraint_name AND ccu.table_schema = tc.table_schema WHERE tc.constraint_type = 'FOREIGN KEY' AND tc.table_schema NOT IN ('pg_catalog', 'information_schema') ORDER BY tc.table_schema, tc.table_name, kcu.column_name;` | **SUCCESS** | 12 foreign key mappings |
| **Query 6** | Database indexes | `SELECT schemaname, tablename, indexname, indexdef FROM pg_catalog.pg_indexes WHERE schemaname NOT IN ('pg_catalog', 'information_schema') ORDER BY schemaname, tablename, indexname;` | **SUCCESS** | 23 indexes |

---

## 4. Observed Schema: Tables, Columns, Constraints & Indexes

The live database contains 12 base tables in schema `public`. Four tables govern Gene Ontology evidence; eight tables support structural biology and embeddings from the wider PIS platform:

### 4.1 Four Core Gene Ontology Tables

#### Table 1: `public.accession`
Stores UniProtKB accession strings and their mapping to internal database protein records.
- **Columns**:
  * `code` (`character varying`, NOT NULL, Ordinal 1) — Primary accession string.
  * `primary` (`boolean`, nullable, Ordinal 2) — Boolean flag indicating canonical/primary status.
  * `tag` (`character varying`, nullable, Ordinal 3).
  * `protein_id` (`character varying`, nullable, Ordinal 4) — Foreign key pointing to `protein.id`.
  * `created_at` (`timestamp without time zone`, nullable, Ordinal 5).
  * `updated_at` (`timestamp without time zone`, nullable, Ordinal 6).
- **Constraints & Indexes**:
  * Primary Key: `accession_pkey` on `(code)` (`CREATE UNIQUE INDEX accession_pkey ON public.accession USING btree (code)`).
  * Foreign Key: `accession.protein_id` $\to$ `protein.id`.

#### Table 2: `public.protein`
Stores protein entities cataloged in the historical database snapshot.
- **Columns**:
  * `id` (`character varying`, NOT NULL, Ordinal 1) — Database protein identifier (e.g. `RFAH_ECOLI`).
  * `sequence_id` (`integer`, nullable, Ordinal 2) — Foreign key to `sequence.id`.
  * `data_class` (`character varying`, nullable, Ordinal 3).
  * `molecule_type` (`character varying`, nullable, Ordinal 4).
  * `created_date` (`date`, nullable, Ordinal 5).
  * `sequence_update_date` (`date`, nullable, Ordinal 6).
  * `annotation_update_date` (`date`, nullable, Ordinal 7).
  * `description` (`character varying`, nullable, Ordinal 8).
  * `gene_name` (`character varying`, nullable, Ordinal 9).
  * `organism` (`character varying`, nullable, Ordinal 10).
  * `organelle` (`character varying`, nullable, Ordinal 11).
  * `taxonomy_id` (`character varying`, nullable, Ordinal 12).
  * `comments` (`character varying`, nullable, Ordinal 13).
  * `protein_existence` (`integer`, nullable, Ordinal 14).
  * `seqinfo` (`character varying`, nullable, Ordinal 15).
  * `disappeared` (`boolean`, nullable, Ordinal 16).
  * `created_at` (`timestamp without time zone`, nullable, Ordinal 17).
  * `updated_at` (`timestamp without time zone`, nullable, Ordinal 18).
- **Constraints & Indexes**:
  * Primary Key: `protein_pkey` on `(id)` (`CREATE UNIQUE INDEX protein_pkey ON public.protein USING btree (id)`).
  * Foreign Key: `protein.sequence_id` $\to$ `sequence.id`.

#### Table 3: `public.go_terms`
Controlled vocabulary reference table for Gene Ontology terms.
- **Columns**:
  * `go_id` (`character varying`, NOT NULL, Ordinal 1) — Canonical GO CURIE (e.g. `GO:0008150`).
  * `category` (`character varying`, NOT NULL, Ordinal 2) — Aspect indicator.
  * `description` (`character varying`, nullable, Ordinal 3) — Term name/label.
- **Constraints & Indexes**:
  * Primary Key: `go_terms_pkey` on `(go_id)` (`CREATE UNIQUE INDEX go_terms_pkey ON public.go_terms USING btree (go_id)`).

#### Table 4: `public.protein_go_term_annotation`
The central annotation table linking proteins to GO terms, evidence codes, and literature citations.
- **Columns**:
  * `id` (`integer`, NOT NULL, Ordinal 1) — Synthetic auto-incrementing primary key.
  * `protein_id` (`character varying`, NOT NULL, Ordinal 2) — Foreign key to `protein.id`.
  * `go_id` (`character varying`, NOT NULL, Ordinal 3) — Foreign key to `go_terms.go_id`.
  * `evidence_code` (`character varying`, NOT NULL, Ordinal 4) — 2- or 3-letter GO Evidence Code.
  * `publication_id` (`character varying`, nullable, Ordinal 5) — Reference token.
- **Constraints & Indexes**:
  * Primary Key: `protein_go_term_annotation_pkey` on `(id)` (`CREATE UNIQUE INDEX protein_go_term_annotation_pkey ON public.protein_go_term_annotation USING btree (id)`).
  * Composite Unique Constraint: `uq_pga_protein_go_evidence_publication` on `(protein_id, go_id, evidence_code, publication_id)`.
  * Foreign Key: `protein_go_term_annotation.protein_id` $\to$ `protein.id`.
  * Foreign Key: `protein_go_term_annotation.go_id` $\to$ `go_terms.go_id`.
  * B-tree Index: `ix_protein_go_term_annotation_protein_id` on `(protein_id)`.
  * B-tree Index: `ix_protein_go_term_annotation_go_id` on `(go_id)`.
  * B-tree Index: `ix_protein_go_term_annotation_publication_id` on `(publication_id)`.

### 4.2 Other Discovered Tables (Out of Scope for Concordance)
The following eight tables were discovered in the catalog but do not store Gene Ontology annotations:
- `chain` (columns: `id`, `name`, `structure_id`, `sequence_id`, `accession_code`)
- `sequence` (columns: `id`, `sequence`, `sequence_hash`, `length`, `created_at`, `updated_at`)
- `sequence_embedding_type` (columns: `id`, `name`, `dimension`, `description`)
- `sequence_embeddings` (columns: `id`, `sequence_id`, `embedding_type_id`, `layer_index`, `embedding`)
- `state` (columns: `id`, `name`, `description`)
- `structural_alignment_types` (columns: `id`, `name`, `description`)
- `structure` (columns: `id`, `protein_id`, `state_id`, `file_path`, `format`, `method`, `resolution`)
- `structure_3di` (columns: `id`, `structure_id`, `chain_id`, `state_id`, `sequence_3di`)

### 4.3 Composite-Key & Join Metadata Caveats
- All foreign keys between the core GO tables (`accession`, `protein`, `go_terms`, `protein_go_term_annotation`) are strictly **single-column foreign keys** (`protein_id`, `go_id`, `sequence_id`).
- In Query 5, joining `information_schema.table_constraints`, `key_column_usage`, and `constraint_column_usage` on `constraint_name` correctly reflects 1:1 column bindings because no multi-column foreign keys exist in these tables.
- Table `protein_go_term_annotation` contains a composite **unique constraint** (`uq_pga_protein_go_evidence_publication`) spanning 4 columns: `(protein_id, go_id, evidence_code, publication_id)`.

---

## 5. Candidate Experiment Mappings & Structural Facts vs Hypotheses

### 5.1 Confirmed Structural Facts (Verified by Catalog Inspection)
1. **No Direct Accession Column in Annotations**: `protein_go_term_annotation` links directly to `protein_id`, **not** to `accession.code`. Linking an accession to annotations strictly requires joining `accession` to `protein_go_term_annotation` via `accession.protein_id = protein_go_term_annotation.protein_id`.
2. **Nullable Linkage in `accession`**: Column `accession.protein_id` is nullable (`is_nullable = YES`). Accessions present in `accession` where `protein_id IS NULL` will not resolve to any annotation rows.
3. **Confirmed Absence of Standard QuickGO Columns**:
   * **No `qualifier` column**: Annotations lack positive/negative polarity qualifiers (`NOT`, `enables`, `contributes_to`). Neutral policy `qualifier_status = "not_captured"` is structurally verified as necessary.
   * **No `assigned_by` / `provider` column**: Annotation provider is unrecorded. Mapped to schema `null` (`""`).
   * **No `eco_code` column**: Evidence is stored solely as `evidence_code` (`varchar`); no ECO CURIE column exists.
   * **No `date` column**: Annotation timestamps are absent (only `protein.annotation_update_date` exists at protein level).
   * **No `with_from` column**: Secondary interaction partners are absent.
4. **4-Tuple Uniqueness Structure**: `UNIQUE (protein_id, go_id, evidence_code, publication_id)` confirms that multiple publications for the same protein, GO term, and evidence code create multiple rows.

### 5.2 Provisional Semantic Interpretations (Requiring Data-Level Verification)
The following candidate field mappings represent verified structural columns whose actual value conventions remain provisional until bounded data profiling:
- `accession.code` $\to$ Candidate query target for canonical UniProtKB accessions.
- `protein_go_term_annotation.go_id` $\to$ Candidate GO identifier (expected format `GO:\d{7}`).
- `go_terms.category` $\to$ Candidate aspect indicator (requires confirming whether values are `P`/`F`/`C` or long-form strings).
- `protein_go_term_annotation.evidence_code` $\to$ Candidate Evidence Code (expected 2- or 3-letter codes).
- `protein_go_term_annotation.publication_id` $\to$ Candidate literature reference (expected bare PMIDs and `GO_REF` CURIEs).

### 5.3 Scientific Facet Invariant
- **No Facet Columns in Database**: The schema confirms zero functional facet columns (`canonical`, `moonlighting`).
- **Universal Contract**: Every QuickGO annotation exported from `MFP_QuickV1` strictly has `functional_facet = UNASSIGNED`. QuickGO annotations are **NOT filtered by facet** when evaluating bibliographic `CANONICAL` or `MOONLIGHTING` subsets.

---

## 6. Unverified Data-Level Requirements

The following requirements cannot be established from catalog metadata alone and remain unverified technical unknowns:
1. **Cohort Coverage**: The exact match rate and annotation yield of the 1,162 unique query accessions against `accession.code` and `protein_go_term_annotation` is unknown.
2. **Zero-Annotation vs Unlinked Accessions**: How many of the 1,162 accessions fall into `annotated_in_database`, `zero_annotations_found`, `unlinked_in_database`, or `absent_from_database` requires bounded query execution.
3. **Evidence Code Distribution**: The actual breakdown between `EXP_CLASSIC` (6 codes), `EXP_HIGH` (11 codes), and non-experimental codes across the cohort is unmeasured.
4. **Publication Format Breakdown**: The exact proportion of bare PMIDs vs `GO_REF` CURIEs vs `NULL` references for the cohort requires profiling.
5. **Snapshot Point-in-Time Freshness**: Whether the database contains exactly the 96,265 rows observed on `2026-11-12` or has undergone subsequent loading is unverified.

---

## 7. Proposed Next Bounded Step: GATE-B Cohort Profiling

Now that administrative catalog structures are verified, the next logical step is a **bounded data profiling query** (GATE-B) to establish cohort coverage before executing full export:

### 7.1 Proposed GATE-B Questions
1. How many of the 1,162 unique query accessions match `accession.code`?
2. How many matching accessions have `accession.protein_id IS NOT NULL`?
3. How many distinct proteins resolve from the matching accessions?
4. How many matching proteins have $\ge 1$ row in `protein_go_term_annotation`?
5. How many total annotation rows correspond to the 1,162 accessions?

### 7.2 Proposed Safeguards for GATE-B
- Temporary staging table or explicit `VALUES` clause containing the 1,162 query accessions.
- Read-only transaction (`BEGIN TRANSACTION READ ONLY;`).
- Aggregate counts only (e.g. `COUNT(DISTINCT a.code)`), returning summary numbers without exporting individual biological annotations.
- Bounded timeout: 15 seconds.
- Stop condition: Profiling query must be reviewed and authorized before execution.
