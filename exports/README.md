# Exports (`exports/`)

This directory contains **regenerable audit and context bundles** created for external review or LLM context windows.

- **Not a source of truth**: Authoritative documents live under `docs/`, `specs/`, `configs/`, `data/`, `src/`, and `releases/`. Never treat files inside `exports/*/` as canonical sources.
- **Naming convention**: `<type>-<scope>-<YYYY-MM-DD>/` (for example, `audit-bundle-governance-2026-12-01/` or `audit-bundle-data-quickgo-2026-12-01/`).
- **Versioning policy**: Only `exports/README.md` is tracked in Git; generated bundle subdirectories (`exports/*/`) are ignored via `.gitignore`.
- **Regeneration**: Run the `build_docs_extract*.py` script inside each bundle directory using `.venv/bin/python`:

```bash
.venv/bin/python exports/audit-bundle-governance-2026-12-01/build_docs_extract.py
.venv/bin/python exports/audit-bundle-data-quickgo-2026-12-01/build_docs_extract_2.py
```
