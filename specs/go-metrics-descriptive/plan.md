# Plan: Descriptive GO Metrics Increment

- **Status**: Proposed (depends on ADR-011 and the specification)

## Approach

1. **Inputs and integrity.** Manifest of external files (path, size, SHA-256); hash verification as the first step of every run.
2. **Core library.** OBO parser and DAG utilities, then metric functions with null states, each validated on a hand-computed toy DAG before touching real data.
3. **Preparation layer.** Term preparation shared by both tracks.
4. **IC layer.** One streaming pass over GAF 236 and GPI 236 produces term counts for the three evidence conditions.
5. **Analysis layer.** Permutation engine and role contrasts for Track F; dispersion and count-matched reduction for Track P.
6. **Outputs.** Long-format tables and manifest; determinism checks.

## Staging

Stage A (no external data): toy DAG, metrics, tests. Stage B: Track F on source-native tables. Stage C: IC and Track P on GAF 236. Gate G-F is evaluated at the end of Stage B preparation, using the thresholds frozen in `S-GO-01` section 0.

## Dependencies

Separate environment with goatools, NumPy and SciPy (versions pinned with hashes). Installation needs network once, under explicit user authorization.

## Testing strategy

Specification test suites (symmetry, permutation and duplicate invariance, float tolerance, range bounds); toy DAG with hand-computed values; goatools cross-check; regression test for the known negative-distance case; byte-identical reruns under PYTHONHASHSEED=0 and 42; offline execution.

## Risks

Wang may not be available in goatools (to be checked); GAF 236 streaming time and memory; July snapshot older than the UniProt 2026_04 accession perimeter; `db_subset` possibly absent in GPI data rows.
