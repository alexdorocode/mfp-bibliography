# Audit Bundle Builders (`scripts/build_audit_bundles/`)

Deterministic, offline Python 3 stdlib scripts that generate regenerable audit bundles under `exports/`.

## Scripts

- `build_governance_bundle.py`: extracts governance, ADR (`008–010`), gold-curation protocol, and schema copies into `exports/audit-bundle-governance-<YYYY-MM-DD>/`.
- `build_data_quickgo_bundle.py`: extracts `three_source_go_annotations.csv` summaries, F1/F2 calculability, `positives_v1` reconciliation, GATE-C summary, and verbatim report/proposal copies into `exports/audit-bundle-data-quickgo-<YYYY-MM-DD>/`.

## Usage

```bash
.venv/bin/python scripts/build_audit_bundles/build_governance_bundle.py
.venv/bin/python scripts/build_audit_bundles/build_data_quickgo_bundle.py
```

### Options

- `--out PATH`: Override the default `exports/<name>-<YYYY-MM-DD>/` output directory.
- `--extra-root PATH`: Optional sibling repository root(s) to check for external targets (repeatable).

## Dependencies

- Python 3.11+ standard library only (no external packages, no network access).
