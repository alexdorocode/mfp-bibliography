# Specification: Descriptive GO Metrics Increment (`MFP_GoMetricsDescriptive`)

- **Status**: Proposed (depends on ADR-011)
- **Date**: 2026-12-01
- **Scientific design**: `S-GO-01` v0.2.0 (research plan), proposed
- **Contract**: `HANDOFF-GO-METRICS-01` v0.2.0

## 1. Purpose

Compute descriptive GO semantic metrics and within-protein permutation nulls for the 1,029-protein perimeter, as defined in `S-GO-01`. Outputs are descriptive statistics; no label, class, threshold validation or Gold status.

## 2. Functional requirements

- FR-1. Load the pinned OBO (is_a graph, namespace, alt_id, obsolescence) and verify its SHA-256 against the manifest before any computation.
- FR-2. Prepare term sets per protein, role and aspect (alt_id resolution, root exclusion, deduplication, NOT exclusion, evidence partitions) as in S-GO-01 section 6.
- FR-3. Compute MBL (DCA depth), Wang dissimilarity and Lin dissimilarity with the null states of the metrics specification.
- FR-4. Compute IC_ALL, IC_EXP_CLASSIC and IC_EXP_HIGH by streaming GAF 236 and GPI 236.
- FR-5. Run the within-protein permutation null (E1), the role-descriptor contrast (E2) and within-function dispersion (E3).
- FR-6. Run Track P dispersion under ALL, EXP_CLASSIC and EXP_HIGH with count-matched reduction.
- FR-7. Write long-format outputs and a run manifest with hashes, seeds and versions.

## 3. Invariants

No fabricated GO mappings; aspect only from the ontology namespace. NOT annotations never positive. Absence of annotation is not absence of function. BioData is never a verified negative class. A computed zero never denotes missing data. MBL is never negative. No network or database access at runtime. Frozen inputs are never modified.

## 4. Acceptance criteria

See `HANDOFF-GO-METRICS-01`, section 5, and `verification.md`.

## 5. Non-goals

Negative sets, ML training, embeddings, Gold adjudication, MultifacetedProtDB, MoonDB, modification of other repositories.
