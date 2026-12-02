# Inventory & Verbatim Copies (`exports/audit-bundle-governance-2026-12-01/`)

| Ruta original | Estat / Trobat | Mida (bytes) | SHA-256 | Estat declarat | Data / Versió | Còpia literal |
| --- | --- | ---: | --- | --- | --- | --- |
| `docs/architecture/go-metrics-specification.md` | trobat | 95097 | `1cc0261264689d40...` | Proposed analytical design (NOT approved) | no declarat | [docs__architecture__go-metrics-specification.md](docs__architecture__go-metrics-specification.md) |
| `docs/decisions/ADR-008-functional-normalization-pilot-scope.md` | trobat | 7219 | `04b3a624309636d9...` | Superseded by [ADR-009](ADR-009-three-source-normalized-catalog.md) (2026-11-26; 20-record pilot results in `specs/functional-normalization-pilot/` and `data/interim/pilot/` remain valid) | 2026-11-06 | [docs__decisions__ADR-008-functional-normalization-pilot-scope.md](docs__decisions__ADR-008-functional-normalization-pilot-scope.md) |
| `docs/decisions/ADR-009-three-source-normalized-catalog.md` | trobat | 7930 | `2be22426e7b788db...` | Accepted | 2026-11-26 | [docs__decisions__ADR-009-three-source-normalized-catalog.md](docs__decisions__ADR-009-three-source-normalized-catalog.md) |
| `docs/decisions/ADR-010-gold-curation-and-benchmark-contract.md` | trobat | 5691 | `d472587179a9f442...` | Proposed (Not Accepted; Pending Human Sign-off) | 2026-11-26 | [docs__decisions__ADR-010-gold-curation-and-benchmark-contract.md](docs__decisions__ADR-010-gold-curation-and-benchmark-contract.md) |
| `docs/decisions/README.md` | **no trobat** | — | — | — | — | — |
| `specs/three-source-quickgo-experiment/spec.md` | trobat | 41422 | `509e748d5a3c9182...` | Normative Specification for Review; Not Implementation Authorization | 1.3 — Final Reconciled Specification (Post-Technical Review & Protocol Finalization); 2026-11-24; `releases/2026-01-23` | [specs__three-source-quickgo-experiment__spec.md](specs__three-source-quickgo-experiment__spec.md) |
| `specs/gold-curation-protocol/gold_adjudication_template.csv` | trobat | 295 | `be12993d925b79e1...` | template_csv |  | [specs__gold-curation-protocol__gold_adjudication_template.csv](specs__gold-curation-protocol__gold_adjudication_template.csv) |
| `specs/gold-curation-protocol/plan.md` | trobat | 1332 | `62b9836d9a0828ba...` | Draft (Not Authorized for Execution) | no declarat | [specs__gold-curation-protocol__plan.md](specs__gold-curation-protocol__plan.md) |
| `specs/gold-curation-protocol/spec.md` | trobat | 3086 | `a89a7c745d8d4088...` | Draft (Proposed; Not Authorized for Execution) | no declarat | [specs__gold-curation-protocol__spec.md](specs__gold-curation-protocol__spec.md) |
| `specs/gold-curation-protocol/tasks.md` | trobat | 1366 | `e9d1a7d6ee726e7e...` | Draft — All Tasks Unexecuted (`[ ]`) and Pending Human Authorization | no declarat | [specs__gold-curation-protocol__tasks.md](specs__gold-curation-protocol__tasks.md) |
| `specs/gold-curation-protocol/verification.md` | trobat | 1597 | `9ac18ff91f3671b4...` | NOT RUN (Specification Draft Only — Zero Tasks Executed) | no declarat | [specs__gold-curation-protocol__verification.md](specs__gold-curation-protocol__verification.md) |
| `data/curated/source_go_annotations.schema.json` | trobat | 3733 | `ffa119079aa5459d...` | schema (Draft 2020-12) | https://json-schema.org/draft/2020-12/schema | [data__curated__source_go_annotations.schema.json](data__curated__source_go_annotations.schema.json) |
| `data/curated/external_quickgo_annotations.schema.json` | trobat | 3536 | `40f5f9b0b86ada51...` | schema (Draft 2020-12) | https://json-schema.org/draft/2020-12/schema | [data__curated__external_quickgo_annotations.schema.json](data__curated__external_quickgo_annotations.schema.json) |
| `data/curated/raw_quickgo_annotations.schema.json` | trobat | 2351 | `4e22d9fd35737a9c...` | schema (Draft 2020-12) | https://json-schema.org/draft/2020-12/schema | [data__curated__raw_quickgo_annotations.schema.json](data__curated__raw_quickgo_annotations.schema.json) |
| `data/curated/gold_adjudication.schema.json` | trobat | 5164 | `c6caabcedd0fa59a...` | schema (Draft 2020-12) | https://json-schema.org/draft/2020-12/schema | [data__curated__gold_adjudication.schema.json](data__curated__gold_adjudication.schema.json) |
| `AGENTS.md` | trobat | 10736 | `559d7e9e1b1c2344...` | no declarat | no declarat | [AGENTS.md](AGENTS.md) |
| `02-decisions/RDR-0001-biological-target-and-claim-boundaries.md` (extra-root) | **no trobat** | — | — | — | — | — |
| `04-annex/scientific-core-review.md` (extra-root) | **no trobat** | — | — | — | — | — |
| `01-plan/00-nuclear-brief.qmd` (extra-root) | **no trobat** | — | — | — | — | — |

## Arbre de títols / claus per fitxer

### `docs/architecture/go-metrics-specification.md` (SHA-256: `1cc0261264689d406c30446cddb7e7d89857a94ce6c4618e4788796aeeb2d30d`)

- # Gene Ontology Metrics and Semantic Dissimilarity Specification: Mathematical Formulations, Aggregation Contracts, and Analytical Boundaries
- ## Document Control & Epistemic Status
- ## 1. Purpose, Epistemic Scope, and Analytical Boundaries
- ### 1.1 Purpose of Metric Recovery and Epistemic Distinctions
- ### 1.2 Separation of Interpretation Boundaries
- ### 1.3 Repository Responsibility and Scope Boundaries
- ## 2. General Metric Domain, Term Preparation, and Proposed Aggregation Conventions
- ### 2.1 General Domain and Input Term Sets
- ### 2.2 Admissible Term Pairs and Graph Projections
- ### 2.3 Proposed Aggregation Conventions and Coverage Guardrails
- ### 2.4 Numerical States, Absence, and Undefined Values
- ### 2.5 Recovered Proposed Evidence Partitions and Input Selection Conditions
- ## 3. Metric Inventory: Detailed Specifications
- ### 3.1 Minimum Branch Length (MBL)
- ### 3.2 Information Content (IC) and Protein Mean
- ### 3.3 Wang Semantic Dissimilarity
- ### 3.4 Lin Semantic Dissimilarity
- ### 3.5 Resnik Semantic Similarity (Contextual Research Inventory)
- ### 3.6 Cross-Aspect Associations (NPMI)
- ### 3.7 Evidence, Term, and Bibliographic Descriptors
- ## 4. Analytical Dependencies and Parameter Decisions
- ### 4.1 GO Ontology Release and Permitted Relationships
- ### 4.2 Annotation Snapshot and Evidence Policy
- ### 4.3 Negation and Unknown Polarity
- ### 4.4 Direct Annotations vs Ancestor Propagation
- ### 4.5 Obsolete Terms and Identifier Resolution
- ### 4.6 Background Population and Counting Unit
- ### 4.7 Frequency and Information Content Estimation
- ### 4.8 Duplicate Occurrences and Set Projections
- ### 4.9 Pairwise Comparison vs Protein-Level Aggregation
- ... (+20 més)

### `docs/decisions/ADR-008-functional-normalization-pilot-scope.md` (SHA-256: `04b3a624309636d9f423e5b0fca7a5377ed30e753795de84d5f8061e89c46c0a`)

- # ADR-008: Bounded Scope Extension for a Functional-Normalization Pilot
- ## Context
- ## Decision
- ## Relationship to ADR-007
- ## Consequences
- ## Alternatives Considered
- ## Deferred Questions

### `docs/decisions/ADR-009-three-source-normalized-catalog.md` (SHA-256: `2be22426e7b788db07426f629073ba53e42ebd94dca684c30aadfe4e31d5d70a`)

- # ADR-009: Bounded Three-Source Normalized Functional Catalog (Post-v0.3.0)
- ## Context
- ## Decision
- ## Scope
- ## Out of Scope (Deferred)
- ## Consequences
- ## Relationship to Existing ADRs
- ## Review Criteria
- ## Follow-up / Implementation Status

### `docs/decisions/ADR-010-gold-curation-and-benchmark-contract.md` (SHA-256: `d472587179a9f4423ab1f3d9aec47fb035691e033fef3e115624b29444721a8d`)

- # ADR-010: Gold Curation Protocol and Benchmark Contract (`MFP_GroundTruthSeed` / `MFP_GroundTruthData`)
- ## Context
- ## Decision
- ## Resolution of Existing Documentary Conflicts (Proposed Edits Only)
- ## Non-Negotiable Invariants
- ## Proposed Follow-up Edits to Existing Documents (Not Yet Applied)

### `specs/three-source-quickgo-experiment/spec.md` (SHA-256: `509e748d5a3c9182a23e5c9482aedcf029cf28214a817fca339adae928ce0d51`)

- # Specification: Three-Source Bibliography–QuickGO Concordance Experiment
- ## 1. Purpose, Scientific Objectives & Operational Boundaries
- ### 1.1 Purpose
- ### 1.2 Scientific Objectives & Research Questions
- ### 1.3 Boundary Distinctions and Scientific Non-Goals (Explicitly Out of Scope)
- ## 2. Input Contracts & Execution Environment
- ### 2.1 Mandatory Candidate Release Tables (`v0.3.0`)
- ### 2.2 Raw Source Data Perimeters
- ### 2.3 Reference Gene Ontology Snapshot
- ### 2.4 Reference Audit Tables
- ## 3. Cohort Eligibility, Quarantine Reconciliation & Multi-Source Membership
- ### 3.1 Source Scope & Aggregation Principle
- ### 3.2 Quarantine Reconciliation & Deferral Policy (DECISION 4)
- ### 3.3 Two Distinct Logical Relations & Multi-Source Representation (DECISION Q1-B & Technical Review §4)
- ## 4. QuickGO Database Origin, Discovered Schema & Bounded Profiling Contract
- ### 4.1 Confirmed Live Database Schema & Data Types (GATE-A Completed & Technical Review §7)
- ### 4.2 Exact Accession Matching, Counting Units & Alias Metrics (DECISION Q4-A & Technical Review §5)
- ### 4.3 Four-Way Cohort Coverage States & Structural Precedence (DECISION Q2-B & Technical Review §9)
- ### 4.4 NOT-Modifier Provenance Prerequisite (DECISION Q6-B & Technical Review §13)
- ### 4.5 Missing Provider & Date Information (DECISION Q7-A)
- ### 4.6 Repeated Support Analysis Where `publication_id IS NULL` (DECISION Q8-A & Technical Review §8)
- ### 4.7 Final Eight-Field Per-Accession Deliverable Contract (Technical Review §3 & §12)
- ## 5. Evidence Filtering Contract & Reporting Priority (DECISION 2 & Technical Review §3, §6)
- ### 5.1 Traceable Evidence Code Reference Vocabulary
- ### 5.2 Mandatory Nested Evidence Filters
- ### 5.3 Reporting Priority
- ## 6. Functional Facet Invariants & Mandatory Comparisons (DECISION 6)
- ### 6.1 Four Mandatory Bibliographic Subsets
- ### 6.2 QuickGO Facet Invariant (Universal `UNASSIGNED`)
- ## 7. Literal GO ID Baseline & Aspect Enrichment (DECISION 5)
- ... (+13 més)

### `specs/gold-curation-protocol/gold_adjudication_template.csv` (SHA-256: `be12993d925b79e1699f9db649a29ce9c35ad0f79e3fc13e58af87954571c1d5`)

- header=adjudication_id,protein_id,source_record_ids,admissibility_status,priority_tier,reviewer_id,review_role,review_date,review_duration_minutes,inspected_pmids,assay_independence,f1_verified_summary,f2_verified_summary,adjudication_class,exclusion_or_indeterminate_reason,adjudication_version,notes

### `specs/gold-curation-protocol/plan.md` (SHA-256: `62b9836d9a0828ba9b9216edefe346dcb92ecbf0cf832fe7972e1448583e45ed`)

- # Plan: Gold Curation Calibration Pilot
- ## 1. Architecture & Reuse
- ## 2. Staged Execution

### `specs/gold-curation-protocol/spec.md` (SHA-256: `a89a7c745d8d4088ef8b1f5b83406efc72daa31a4b4c271b0eab5d3a19a25c0e`)

- # Specification: Gold Curation Calibration Pilot (`MFP_GroundTruthSeed`)
- ## 1. Purpose
- ## 2. Calibration Cohort Selection Criteria (10–20 Proteins)
- ## 3. Mandatory Measurements & Outputs
- ## 4. Feasibility and Effort-Calibration Go/No-Go Decision

### `specs/gold-curation-protocol/tasks.md` (SHA-256: `e9d1a7d6ee726e7e3656b21e0fdc0a44cade7216ea833cd350bc155fd5bd5877`)

- # Tasks: Gold Curation Calibration Pilot
- ## Task Checklist

### `specs/gold-curation-protocol/verification.md` (SHA-256: `9ac18ff91f3671b48204ceedd44bf4a65b1546b1f9c5e150658424bdf4781c20`)

- # Verification Record: Gold Curation Calibration Pilot
- ## Planned Verification Gates

### `data/curated/source_go_annotations.schema.json` (SHA-256: `ffa119079aa5459d950de5b2b20db9ef01bfdc67e02b8d71042864332f3b2c43`)

- top_keys=['$schema', '$id', 'title', 'description', 'type', 'additionalProperties', 'required', 'properties']
- properties=['annotation_id', 'protein_id', 'source_id', 'source_record_id', 'claim_id', 'source_field', 'annotation_index', 'raw_annotation_text', 'go_id', 'go_aspect', 'term_name', 'evidence_raw', 'annotation_status', 'notes']

### `data/curated/external_quickgo_annotations.schema.json` (SHA-256: `40f5f9b0b86ada5155d692dbfc2f506c4d688ef971395d654b9e0847a58fc1ed`)

- top_keys=['$schema', '$id', 'title', 'description', 'type', 'additionalProperties', 'required', 'properties']
- properties=['annotation_id', 'protein_id', 'uniprot_accession', 'database_protein_id', 'database_annotation_id', 'capture_id', 'go_id', 'go_aspect', 'evidence_code', 'reference_type', 'reference_id', 'qualifier_status', 'assigned_by', 'source_database']

### `data/curated/raw_quickgo_annotations.schema.json` (SHA-256: `4e22d9fd35737a9cc479dd7932e63f3a3ce2b2a59fa65ce1ba4c065c5d5efab3`)

- top_keys=['$schema', '$id', 'title', 'description', 'type', 'additionalProperties', 'required', 'properties']
- properties=['database_annotation_id', 'accession', 'database_protein_id', 'go_id', 'raw_category', 'evidence_code', 'publication_id']

### `data/curated/gold_adjudication.schema.json` (SHA-256: `c6caabcedd0fa59ae4f4fd419164eedc36563af4f0ff00234eb128965c7c9576`)

- top_keys=['$schema', '$id', 'title', 'description', 'type', 'additionalProperties', 'required', 'allOf', 'properties']
- properties=['adjudication_id', 'protein_id', 'source_record_ids', 'admissibility_status', 'priority_tier', 'reviewer_id', 'review_role', 'review_date', 'review_duration_minutes', 'inspected_pmids', 'assay_independence', 'f1_verified_summary', 'f2_verified_summary', 'adjudication_class', 'exclusion_or_indeterminate_reason', 'adjudication_version', 'notes']

### `AGENTS.md` (SHA-256: `559d7e9e1b1c23445536fa85cfc7602c64b354097bd080e96d50709b060d0829`)

- # Agent Guidance and Operational Rules for `mfp-bibliography`
- ## 1. Repository Purpose and Operational Boundaries
- ### 1.1 Boundary Distinctions
- ### 1.2 Explicit Non-Goals (Out of Scope)
- ## 2. Document Authority and Reading Order
- ## 3. Language Policy for Production Artifacts
- ## 4. Specification-Driven Development (SDD) Workflow
- ### 4.1 Minimal Lifecycle
- ### 4.2 Explicit Write Boundaries
- ## 5. Scientific and Bioinformatic Invariants
- ## 6. Prohibited Autonomous Actions
- ## 7. Required Agent Handoff Format
- ### Handoff Summary
