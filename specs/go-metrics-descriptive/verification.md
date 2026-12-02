## Environment (recorded 2026-12-02)

- Path (outside the repository): `~/envs/mfp-go-metrics`, Python 3.12.13 (pyenv), created with `python3.12 -m venv`.
- Installed with `pip install goatools numpy scipy pytest` from PyPI; full freeze in `environment-freeze.txt`.
- Main versions: goatools 1.6.9, numpy 2.5.5, scipy 1.18.1, pytest 9.2.0.
- goatools loads `go-basic.obo` (2026-07-26, SHA-256 `b08d45b268b8c24ccb2513dbbbc7d4df9f6521c099b413f79eb31e06e0fa3bcc`) with 51,986 entries (`load_obsolete=True`).
- pandas and statsmodels are transitive dependencies of goatools and must not be imported by this package.

# Verification: Descriptive GO Metrics Increment

- **Status**: Template. All checks are pending; nothing has been executed.

| ADR-011 Criterion | Check | Command or evidence | Result |
|---|---|---|---|
| 1 | Toy DAG tests pass with hand-computed values | Offline test run (`pytest tests/go_metrics/`) | Pending |
| 2 | Specification test suites pass offline (incl. 4-case source-precedence synthetic test & `200`-replicate control) | Offline test run (`pytest tests/go_metrics/`) | Pending |
| 3 | `goatools` cross-check documented | Cross-check output and documented differences | Pending |
| 4 | Byte-identical reruns under two hash seeds (`PYTHONHASHSEED=0` and `42`; statistical seed `20261201`, `PCG64`) | SHA-256 comparison of outputs across both hash seeds | Pending |
| 5 | No network or database access in tests | Offline test configuration review | Pending |
| 6 | Manifest hashes of external & pinned inputs verified (`external-inputs.manifest.json` SHA-256 in run manifest) | SHA-256 verification of OBO, GAF 236, GPI 236, Swiss-Prot `2026_04`, ADR-009 manifest, and `analysis/` inputs | Pending |
| 7 | No existing frozen artifact changed | SHA-256 comparison of `releases/`, `data/raw/`, `data/curated/audit/`, accepted ADRs, and ADR-009 outputs | Pending |
| 8 | Gate G-F report (`>=200` MF), term-resolution report, and `SRC_PLANTMP` sensitivity analysis (proteins in both `SRC_MULTITASKPROTDB_II` and `SRC_PLANTMP`) | Report files and SHA-256 digests | Pending |
| 9 | `NOT` rows excluded in a test with a synthetic GAF column 4 line | Synthetic GAF `NOT` test result | Pending |
| — | Negative-distance regression test | Regression test result | Pending |
| — | Human review | Explicit sign-off record | Pending |
| T11 (i) | All existing tests pass unmodified and `is_a`-only outputs remain byte-identical | Offline `pytest` run and SHA-256 comparison | Pending |
| T11 (ii) | Toy DAG with `part_of` matches hand-computed Wang values (`w_is_a = 0.8`, `w_part_of = 0.6`) | `pytest tests/go_metrics/test_relations.py` | Pending |
| T11 (iii) | Ancestor closure with `part_of` remains strictly within the same OBO `namespace` | `pytest tests/go_metrics/test_relations.py` | Pending |
| T11 (iv) | `goatools` cannot verify Wang with `part_of`: verified against hand-computed toy DAG values | Documented hand-computed verification record | Pending |
| T11 (v) | Run manifest records the active relation set (`is_a` vs `is_a+part_of`) | Run manifest schema/output inspection | Pending |
