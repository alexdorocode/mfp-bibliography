# Experiment: Concordance Between Three Bibliographic Sources and QuickGO

- Proposed identifier: EXP-THREE-SOURCE-QUICKGO-001
- Version: 0.1
- Date: November 24, 2026
- Project: mfp-bibliography, connected to the PEC research programme
- Status: reference document for the agreed scope; technical specification pending
- Basis: decisions provided by the scientific lead in this conversation

## 1. Purpose and authority of this document

This document preserves the initial experimental design before drafting the four master documents: spec.md, plan.md, tasks.md, and verification.md.

Its creation does not authorize repository writes, database connections, downloads, exports, implementation, execution, staging, commits, or pushes. Each subsequent action will require an explicit scope and authorization. This file does not supersede AGENTS.md or existing repository contracts.

## 2. Scientific objective

Compare the GO annotations from MoonProt, MultitaskProtDB-II, and PlantMP against annotations in a frozen capture obtained from the local MFP_QuickV1 database, distinguishing:

- Bibliographic versus QuickGO origin.
- Bibliographic source and annotation provider, where recorded.
- GO aspects: BP, MF, and CC.
- Evidence Code.
- Explicit functional facet: CANONICAL, MOONLIGHTING, or UNASSIGNED.
- Shared terms, exclusive terms, and the union of the inventories.
- Coverage, evaluability, and concordance under ALL, EXP_CLASSIC, and EXP_HIGH.

The expectation that bibliographic annotations may also appear in QuickGO is a hypothesis to test, not a premise enforced by the pipeline.

### Main questions

1. Which terms does each source provide for each eligible accession?
2. Which terms does QuickGO provide, and with which evidence?
3. Which terms overlap, and which occur on only one side?
4. How do coverage and concordance change when evidence is restricted?
5. How do overlaps vary by GO aspect and bibliographic functional facet?
6. Which references do the inventories share at the level supported by the data?

## 3. Relationship to the pilot and inventory audit

The new experiment extends the pilot approach without modifying its inputs, results, or manifests. The catalog audit is a starting diagnosis, not a certification of biological identity or functional truth.

The new cohort will not be defined solely by the current catalog entity count. An explicit eligibility and mapping table will be constructed. Differences in counts, digests, or provenance relative to historical packages must be explained before claiming exact continuity.

Historical data, the audit report, and audit outputs will be preserved without rewriting them.

## 4. Scope and cohort

### Included sources

- MoonProt.
- MultitaskProtDB-II.
- PlantMP.

The union of eligible mappings will be used, rather than only the three-way intersection. Results will remain separated by source; a combined view will be additional.

### Eligibility rules

- Do not query the literal NA or treat its grouped catalog entity as a resolved identity.
- Keep ambiguous mappings, compound strings, and values containing additional text pending until an authorized resolution exists.
- Do not automatically clean or split accessions to infer identities.
- Exclusion applies to the unresolved record/mapping, not to an entity with another independently eligible mapping.
- Record multiplicity alone is not a reason for exclusion.
- Preserve original records and exclusion reasons.
- Calculate exact cardinality after applying the rules; do not assume a final cohort size.
- Distinguish syntactic query eligibility from verification of identity, taxon, and accession status.

## 5. QuickGO data origin and reproducible capture

Priority is given to inspecting the local MFP_QuickV1 PostgreSQL database. The scientific lead reports that it is currently accessed using:

```bash
psql -h localhost -U usuario MFP_QuickV1
```

This command documents the reported access mechanism; it does not imply that it has been executed or that the schema or coverage has been verified for the new experiment. Credentials will not be included in this document or in manifests.

Following specific authorization, inspection will cover the schema, coverage, Evidence Codes, modifiers, taxa, references, providers, and temporal provenance. The local database will not be assumed identical to the historical pilot snapshot without evidence.

Exports will be designed to be read-only and use a consistent database view. The frozen capture will include the cohort denominator, annotations, coverage, and a manifest. It must distinguish:

- Annotations available.
- Missing or unresolved mapping.
- Resolved mapping with zero annotations observed in a complete query.
- Failed or incomplete query.

If the local database is insufficient, an alternative capture proposal will be presented before using an API or another source. Data origin will not change silently.

## 6. Annotation extraction and provenance

Structured annotations will be prepared for the three sources without modifying raw data. Where available, the following information will be preserved:

| Conceptual field | Purpose |
|---|---|
| accession | Mapping to the query cohort. |
| protein_id | Operational catalog identifier; not biological certification. |
| source_record_id | Original source record. |
| annotation_origin | BIBLIOGRAPHY or QUICKGO. |
| source_db | Source database or provider, according to the documented context. |
| annotation_id | Original annotation identifier, if available. |
| go_id_raw | Declared GO ID, preserved verbatim. |
| go_aspect_raw | Original aspect, if available. |
| evidence_code_raw | Original Evidence Code, if available. |
| functional_facet | CANONICAL, MOONLIGHTING, or UNASSIGNED. |
| functional_facet_raw | Original facet label, if available. |
| functional_facet_provenance | Column, block, or locator supporting facet assignment. |
| references | References with their actual available linkage level. |
| extraction_status | Extraction outcome and observed limitations. |

These names describe the conceptual model, not an already approved physical schema. The bibliographic source being compared will remain distinct from any provider recorded within QuickGO. Original identifiers will not be assumed globally unique without checking their namespace; a separate internal key will be defined if needed.

Record-level references will not be assigned to individual annotations unless the source establishes that link. An absent field, an extraction error, and observed absence will be represented as different states.

## 7. Functional facet: explicit requirement

| Value | Assignment rule |
|---|---|
| CANONICAL | A bibliographic annotation explicitly linked to a function identified as canonical. |
| MOONLIGHTING | A bibliographic annotation explicitly linked to a function identified as moonlighting. |
| UNASSIGNED | No explicit, unambiguous assignment exists, or the annotation originates from QuickGO. |

The facet belongs to the annotation or its functional association, not globally to the protein.

### Invariants

1. Preserve the facet whenever the source supports a traceable association with the annotation.
2. Do not infer CANONICAL from Function 1 or MOONLIGHTING from Function 2 without documented source semantics.
3. General page-level terms without explicit functional linkage are UNASSIGNED.
4. Every QUICKGO annotation has functional_facet = UNASSIGNED.
5. Sharing an accession or GO ID does not transfer a bibliographic facet to QuickGO.
6. UNASSIGNED does not mean absence of moonlighting or negative evidence.
7. If a term explicitly appears in both bibliographic facets, preserve the separate observations. It may belong to both subsets, but is counted only once in the overall unique-term inventory.

Comparisons may contrast the CANONICAL, MOONLIGHTING, and UNASSIGNED bibliographic subsets, as well as the complete inventory, against QuickGO. An overlap will be described as a term shared with that bibliographic facet, not as a moonlighting function certified by QuickGO.

## 8. Agreed evidence filters

EC means Evidence Code exclusively in this study. Enzyme Commission classification is not included.

| Filter | Included codes |
|---|---|
| ALL | No Evidence Code restriction; subject to the other common policies. |
| EXP_CLASSIC | EXP, IDA, IPI, IMP, IGI, IEP. |
| EXP_HIGH | All EXP_CLASSIC codes plus HTP, HDA, HMP, HGI, HEP. |

EXP_HIGH is the expanded experimental set, not the high-throughput-only set. It replaces the provisional names EXP_HIGHT and EXP_ALL.

Filters will apply to both sides where explicit evidence exists. An annotation without an Evidence Code may enter ALL, but will not enter experimental arms by assumption. Missing or uninterpretable evidence will be recorded as unassessed, not non-experimental.

If a source has no eligible annotations because evidence codes are unavailable, that limitation will be reported; it will not be interpreted as absence of function or functional disagreement. Evidence normalization must be validated and original values preserved.

## 9. Ontology and analytical views

### Aspects

BP, MF, and CC will be analyzed separately. Where aspect derivation from a GO ID is required, a pinned ontology with a recorded version and SHA-256 will be used, preserving the original aspect, derived aspect, mapping status, and conflicts.

### Two views

- Captured-inventory view: retains visibility of root terms and ND annotations, with explicit accounting.
- Specific-functional view: excludes roots and ND according to a documented policy and records every exclusion.

Evidence filtering and ontology view are independent axes; their effects will not be conflated.

### Comparison baseline

- Exact overlap of explicitly recorded GO IDs.
- No ancestor expansion or semantic similarity.
- No silent replacement of obsolete or alternative IDs.
- Any remapping requires an explicit, traceable policy distinct from the literal baseline.
- NOT and other relevant modifiers will be preserved; negative assertions will not be mixed with positive support. If the field is unavailable, the limitation will be declared and filtering will not be claimed.

## 10. Comparison units and levels

Two levels have been agreed:

1. Aggregated: accession × source × aspect × filter, with terms grouped and provenance preserved.
2. Record-level: source record × aspect × filter, with the corresponding accession/mapping explicit.

Ontology views and bibliographic facets will be added as identifiable analytical dimensions. Repeated evaluations of the same entity will not be treated as independent biological observations.

Proposal pending ratification: use the aggregated level as the primary analysis and the record level as diagnostic detail. Inclusion here does not constitute approval of that priority.

The global union of sources will be additional and will not replace source-specific comparisons.

## 11. Sets, metrics, and evaluability

For each comparable unit, view, facet, and filter, let B be the bibliographic inventory and Q the QuickGO inventory:

- B and Q: the eligible inventories.
- B ∪ Q: all terms appearing on at least one side.
- B ∩ Q: shared terms.
- B \ Q: bibliography-only terms.
- Q \ B: QuickGO-only terms.
- Jaccard: |B ∩ Q| / |B ∪ Q|.
- Directional overlap fractions: |B ∩ Q| / |B| and |B ∩ Q| / |Q|, where denominators and states permit calculation.

These will not be presented as precision/recall against absolute ground truth. Unique terms will be distinguished from annotation rows and their supporting evidence.

### Coverage

Reporting will distinguish cohort, exclusions, records, operational entities, accessions, annotations, unique terms, mappings, evaluable units, and reasons for non-evaluability, with explicit denominators.

An error, incomplete query, unrepresented aspect, or observed empty set will not automatically become Jaccard zero. Empty-set conventions and filtering-induced empty inventories will be specified in spec.md and tested.

### Comparisons between filters

Separate analyses will address:

- Changes in coverage and evaluability.
- Changes in concordance over the same units evaluable under the compared filters.

Differences caused solely by changing cohorts will not be attributed to the evidence filter.

### Bibliographic references

Shared and exclusive references will be included at the level actually supported: record or entity. Sharing a citation will not establish support for the same functional claim. Reviewing article content is outside scope.

## 12. Planned workflow

1. Ratify the scope and draft the four SDD documents under authorization.
2. Authorize and perform read-only technical inspection of inputs and the local database.
3. Fix the cohort, mappings, field availability, ontology, and provenance.
4. Implement the required extraction, normalization, and comparison components, reusing pilot components where appropriate.
5. Run synthetic tests and regressions protecting historical behavior.
6. Authorize exports/captures and generate frozen datasets with manifests.
7. Authorize and execute the study, publishing versioned outputs to new destinations.
8. Review tables, figures, limitations, and the report.

Development will proceed incrementally by source under constant policies. Resolving every curatorial case is not required before a first valid result, but all errors and exclusions must be accounted for. No new formal governance gate will be invented; the structure will be checked against repository instructions.

## 13. Validation and general acceptance criteria

- Historical inputs remain intact, verified by digest where applicable.
- Traceable correspondence between cohort, mappings, annotations, and results.
- Keys and cardinalities validated without silent loss or join-induced duplication.
- Complete accounting of processed, excluded, and failed records.
- Evidence filters with explicit membership and membership tests.
- Facets assigned only with explicit provenance; QuickGO always UNASSIGNED.
- Consistent unions, intersections, and differences; unique terms distinguished from annotations.
- Query states, missing evidence, and non-evaluability preserved.
- Schema validation and cross-row invariant validation.
- Deterministic tabular outputs for identical inputs and configuration; variable metadata identified separately.
- Pilot regression verification without rewriting the baseline.
- No biological verification claims based solely on syntax or concordance.

## 14. Planned deliverables

- Cohort and exclusion table.
- Mapping and provenance tables.
- Structured annotations for the three sources.
- QuickGO capture and coverage for the full queried cohort.
- Derived aspects and ontology diagnostics where required.
- Concordance matrices at both levels, by aspect, filter, view, and facet.
- Coverage tables and transitions between filters.
- Reference comparison at the supported level.
- Manifests recording effective configuration, versions, inputs/outputs, and digests.
- Markdown report and descriptive figures.

Locations and physical schemas will be approved in the specification. New outputs will not overwrite the pilot, audit, or release. Preservation outside Git and an independent copy must be planned; third-party data will not be published without permission.

## 15. Out of scope

- Embedding-based classification or PEC model training.
- Demonstration of moonlighting from concordance scores.
- Claim-level literature curation.
- General identity repair and release regeneration.
- General auditor refactoring or extension to every catalog source.
- Semantic similarity and ancestor expansion as the baseline.
- Enzyme Commission classification.

Any extension requires an explicit decision.

## 16. Technical unknowns and pending decisions

Under the appropriate authorizations, the technical team must establish:

- The actual schema, access, coverage, and provenance of MFP_QuickV1.
- Preservation of modifiers, Evidence Codes, taxa, and references.
- Cohort cardinality and ambiguous mappings.
- Adapter coverage, HTML errors, and unrepresented fields.
- Ontology availability and digest.
- The relationship between the current local capture and historical exports.
- Code reuse without propagating fixed pilot lists and cardinalities.
- The need for additional internal identifiers and traceable normalization.
- Preservation and access permissions for new artifacts.

Decisions to ratify in the specification:

1. Which comparison level is primary; proposal: aggregated.
2. The specific ontology and detailed handling of conflicts, obsolete terms, and alternative IDs.
3. Evaluability and empty-set conventions.
4. Handling of field limitations where the snapshot cannot support a required check.
5. Physical contracts, output names, and authorizations for each phase.

## 17. The next four master documents

| Document | Responsibility |
|---|---|
| spec.md | Scientific and data contract, scope, dimensions, policies, and acceptance criteria. |
| plan.md | Architecture, data flows, reuse, progressive implementation, risks, and validation. |
| tasks.md | Tasks, dependencies, write boundaries, stop criteria, and authorizations. |
| verification.md | Available evidence, completed checks, and pending checks; no future work presented as executed. |

## 18. Initial decision record

- ALL, EXP_CLASSIC, and EXP_HIGH confirmed; EXP_HIGH is the expanded experimental set.
- EC means Evidence Code only.
- Accepted provenance model: annotation_origin, source_db, annotation_id.
- Both comparison levels accepted.
- Bibliographic reference comparison included, without claim curation.
- Explicit preservation of CANONICAL/MOONLIGHTING; UNASSIGNED when no assignment exists and for QuickGO.
- This document is a saveable initial reference. It does not initiate the experiment or approve repository changes.
