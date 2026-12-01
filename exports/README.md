# Exports (`exports/`)

This directory contains **regenerable audit and context bundles** created for external review or LLM context windows.

- **Not a source of truth**: Authoritative documents live under `docs/`, `specs/`, `configs/`, `data/`, `src/`, and `releases/`. Never treat files inside `exports/*/` as canonical sources.
- **Naming convention**: `<type>-<scope>-<YYYY-MM-DD>/` (for example, `audit-bundle-governance-2026-12-01/` or `audit-bundle-data-quickgo-2026-12-01/`).
- **Versioning policy**: Only `exports/README.md` is tracked in Git; generated bundle subdirectories (`exports/*/`) are ignored via `.gitignore`.
- **Regeneration**: Run the versioned builders under [`scripts/build_audit_bundles/`](../scripts/build_audit_bundles/README.md):

```bash
.venv/bin/python scripts/build_audit_bundles/build_governance_bundle.py
.venv/bin/python scripts/build_audit_bundles/build_data_quickgo_bundle.py
```
