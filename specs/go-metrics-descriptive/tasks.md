# Tasks: Descriptive GO Metrics Increment

- **Status**: Proposed. No task is authorized until ADR-011 is accepted and each task receives explicit authorization.
- Paths are proposals to be confirmed against the repository layout: `<pkg>` = isolated subpackage, `tests/go_metrics/`, `data/processed/go_metrics_s_go_01/`.

| ID | Task | Allowed write boundary | Depends on |
|---|---|---|---|
| T01 | External-input manifest and hash verification routine | `<pkg>/manifest`, `tests/go_metrics/` | ADR-011 |
| T02 | OBO parser and DAG utilities (is_a, namespace, alt_id, obsolete, depth) with toy DAG | `<pkg>/ontology`, `tests/go_metrics/` | T01 |
| T03 | Term preparation (alt_id, roots, aspect, NOT, evidence partitions) | `<pkg>/prepare`, `tests/go_metrics/` | T02 |
| T04 | MBL, Wang, Lin with null states and invariants | `<pkg>/metrics`, `tests/go_metrics/` | T02 |
| T05 | goatools cross-check and regression test for the negative-distance case | `tests/go_metrics/` | T04 |
| T06 | Permutation engine and role-contrast estimands (E1-E3) | `<pkg>/analysis`, `tests/go_metrics/` | T03, T04 |
| T07 | Track F runner on source-native tables and Gate G-F report | `<pkg>/runners`, `data/processed/go_metrics_s_go_01/` | T06 |
| T08 | Streaming IC from GAF 236 and GPI 236 | `<pkg>/ic`, `data/processed/go_metrics_s_go_01/` | T01, T03 |
| T09 | Track P runner (ALL, EXP_CLASSIC, EXP_HIGH, count-matched reduction) | `<pkg>/runners`, `data/processed/go_metrics_s_go_01/` | T06, T08 |
| T10 | Manifest, determinism checks and verification record | `<pkg>/manifest`, `verification.md` | T07, T09 |

Each task closes with the handoff summary format of `AGENTS.md` section 7 and requires human sign-off before the next task starts.
