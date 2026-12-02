# Tasks: Descriptive GO Metrics Increment

- **Status**: Proposed. No task is authorized until `ADR-011` (rev. 2) is accepted **and** each individual task receives explicit human authorization.
- Paths are proposals to be confirmed by a human before `T01` starts: `<pkg>` = isolated subpackage placeholder (options: `src/mfp_bibliography/go_metrics/`, `src/go_metrics_descriptive/`, `src/mfp_bibliography/go_metrics_descriptive/`), `tests/go_metrics/`, `data/processed/go_metrics_s_go_01/`.

| ID | Task | Allowed write boundary (exclusive) | Authorization & Depends on |
|---|---|---|---|
| T01 | External-input manifest verification routine against `external-inputs.manifest.json` | `<pkg>/manifest.py`, `tests/go_metrics/test_manifest.py` | Individual human sign-off; `ADR-011` |
| T02 | OBO parser and DAG utilities (`is_a`, `namespace`, `alt_id`, `obsolete`, `replaced_by`, depth) + toy DAG | `<pkg>/ontology.py`, `tests/go_metrics/test_ontology.py` | Individual human sign-off; `T01` |
| T03 | Term preparation (`alt_id`, roots, aspect, GAF col 4 `NOT` synthetic test, `EXP_CLASSIC`/`EXP_HIGH` equivalence, source precedence synthetic test) | `<pkg>/prepare.py`, `tests/go_metrics/test_prepare.py` | Individual human sign-off; `T02` |
| T04 | MBL, Wang, Lin with null states and invariants | `<pkg>/metrics.py`, `tests/go_metrics/test_metrics.py` | Individual human sign-off; `T02` |
| T05 | `goatools` cross-check and regression test for the negative-distance case | `tests/go_metrics/test_cross_check.py` | Individual human sign-off; `T04` |
| T06 | Permutation engine (`PCG64`, seed `20261201`), exploratory tests (`E1–E3`), and `200`-replicate reduction control | `<pkg>/analysis.py`, `tests/go_metrics/test_analysis.py` | Individual human sign-off; `T03`, `T04` |
| T07 | Track F runner on source-native tables, Gate G-F report (`>=200` MF), and term-resolution report | `<pkg>/runners/track_f.py`, `data/processed/go_metrics_s_go_01/` | Individual human sign-off; `T06` |
| T08 | Bounded-memory single-pass streaming IC from GAF 236 and GPI 236 (no disk decompression) | `<pkg>/ic.py`, `data/processed/go_metrics_s_go_01/`, `tests/go_metrics/test_ic.py` | Individual human sign-off; `T01`, `T03` |
| T09 | Track P runner (`ALL_ELIGIBLE`, `EXP_CLASSIC`, `EXP_HIGH`, `200`-replicate reduction control) | `<pkg>/runners/track_p.py`, `data/processed/go_metrics_s_go_01/` | Individual human sign-off; `T06`, `T08` |
| T10 | Run manifest (referencing `external-inputs.manifest.json` SHA-256), `PYTHONHASHSEED=0`/`42` determinism checks, and `verification.md` record | `<pkg>/manifest.py`, `data/processed/go_metrics_s_go_01/`, `specs/go-metrics-descriptive/verification.md` | Individual human sign-off; `T07`, `T09` |

Each task is strictly confined to its allowed write boundary, closes with the handoff summary format of `AGENTS.md` section 7, and requires explicit human sign-off before the next task starts.
