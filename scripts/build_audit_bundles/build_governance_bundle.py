#!/usr/bin/env python3
"""Build the governance & ADR audit bundle under exports/audit-bundle-governance-<YYYY-MM-DD>/."""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import re
import shutil
from pathlib import Path


def find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "pyproject.toml").is_file():
            return p
    raise RuntimeError(f"Could not locate pyproject.toml above {start}")


REPO_ROOT = find_repo_root(Path(__file__).resolve().parent)

TARGET_FILES = [
    "docs/architecture/go-metrics-specification.md",
    "docs/decisions/ADR-008-functional-normalization-pilot-scope.md",
    "docs/decisions/ADR-009-three-source-normalized-catalog.md",
    "docs/decisions/ADR-010-gold-curation-and-benchmark-contract.md",
    "docs/decisions/README.md",
    "specs/three-source-quickgo-experiment/spec.md",
    "specs/gold-curation-protocol/gold_adjudication_template.csv",
    "specs/gold-curation-protocol/plan.md",
    "specs/gold-curation-protocol/spec.md",
    "specs/gold-curation-protocol/tasks.md",
    "specs/gold-curation-protocol/verification.md",
    "data/curated/source_go_annotations.schema.json",
    "data/curated/external_quickgo_annotations.schema.json",
    "data/curated/raw_quickgo_annotations.schema.json",
    "data/curated/gold_adjudication.schema.json",
    "AGENTS.md",
]

SIBLING_TARGET_FILES = [
    "02-decisions/RDR-0001-biological-target-and-claim-boundaries.md",
    "04-annex/scientific-core-review.md",
    "01-plan/00-nuclear-brief.qmd",
]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def extract_metadata_and_headings(p: Path) -> tuple[str, str, list[str]]:
    txt = p.read_text(encoding="utf-8", errors="replace")
    if p.suffix == ".json":
        obj = json.loads(txt)
        keys = list(obj.keys()) if isinstance(obj, dict) else []
        props = list(obj.get("properties", {}).keys()) if isinstance(obj, dict) else []
        return "schema (Draft 2020-12)", obj.get("$schema", ""), [f"top_keys={keys}", f"properties={props}"]
    if p.suffix == ".csv":
        hdr = txt.splitlines()[0] if txt.splitlines() else ""
        return "template_csv", "", [f"header={hdr}"]

    status = "no declarat"
    date_ver = "no declarat"
    headings: list[str] = []
    for ln in txt.splitlines():
        m_st = re.search(r"^\s*[-*]*\s*\*\*(?:Status|Epistemic Status|Document Status)\*\*:\s*(.+)$", ln, re.I)
        if m_st and status == "no declarat":
            status = m_st.group(1).strip()
        m_dt = re.search(r"^\s*[-*]*\s*\*\*(?:Date|Version)\*\*:\s*(.+)$", ln, re.I)
        if m_dt:
            date_ver = m_dt.group(1).strip() if date_ver == "no declarat" else f"{date_ver}; {m_dt.group(1).strip()}"
        m_h = re.match(r"^(#{1,3})\s+(.+)$", ln)
        if m_h:
            headings.append(f"{m_h.group(1)} {m_h.group(2).strip()}")
    if p.name == "go-metrics-specification.md" and status == "no declarat":
        status = "Proposed analytical design (NOT approved)"
    return status, date_ver, headings


def main() -> None:
    parser = argparse.ArgumentParser(description="Build governance & ADR audit bundle.")
    parser.add_argument("--out", type=str, default=None, help="Output directory (overrides default exports/...).")
    parser.add_argument("--extra-root", action="append", default=[], help="Optional sibling repository root(s).")
    args = parser.parse_args()

    today_str = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    out_dir = Path(args.out).resolve() if args.out else (REPO_ROOT / "exports" / f"audit-bundle-governance-{today_str}")
    extra_roots = [Path(r).resolve() for r in args.extra_root]
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        bundle_label = str(out_dir.relative_to(REPO_ROOT))
    except ValueError:
        bundle_label = out_dir.name

    inv_lines = [
        f"# Inventory & Verbatim Copies (`{bundle_label}/`)",
        "",
        "| Ruta original | Estat / Trobat | Mida (bytes) | SHA-256 | Estat declarat | Data / Versió | Còpia literal |",
        "| --- | --- | ---: | --- | --- | --- | --- |",
    ]
    headings_sections = ["", "## Arbre de títols / claus per fitxer", ""]

    for rel in TARGET_FILES:
        p = REPO_ROOT / rel
        if not p.exists():
            inv_lines.append(f"| `{rel}` | **no trobat** | — | — | — | — | — |")
            continue
        flat_name = rel.replace("/", "__")
        shutil.copy2(p, out_dir / flat_name)
        sz = p.stat().st_size
        digest = sha256_file(p)
        st, dv, hds = extract_metadata_and_headings(p)
        inv_lines.append(f"| `{rel}` | trobat | {sz} | `{digest[:16]}...` | {st} | {dv} | [{flat_name}]({flat_name}) |")
        headings_sections.append(f"### `{rel}` (SHA-256: `{digest}`)")
        headings_sections.append("")
        for h in hds[:30]:
            headings_sections.append(f"- {h}")
        if len(hds) > 30:
            headings_sections.append(f"- ... (+{len(hds) - 30} més)")
        headings_sections.append("")

    for rel in SIBLING_TARGET_FILES:
        found = next(((er / rel) for er in extra_roots if (er / rel).exists()), None)
        if found is None:
            inv_lines.append(f"| `{rel}` (extra-root) | **no trobat** | — | — | — | — | — |")
        else:
            flat_name = f"extra__{rel.replace('/', '__')}"
            shutil.copy2(found, out_dir / flat_name)
            sz = found.stat().st_size
            digest = sha256_file(found)
            st, dv, _ = extract_metadata_and_headings(found)
            inv_lines.append(f"| `{found}` | trobat | {sz} | `{digest[:16]}...` | {st} | {dv} | [{flat_name}]({flat_name}) |")

    (out_dir / "inventory.md").write_text("\n".join(inv_lines + headings_sections), encoding="utf-8")

    status_map = [
        f"# Status Map (`{bundle_label}/status_map.md`)",
        "",
        "| Document | Estat | Dependències | Contradiccions / Matisos |",
        "| --- | --- | --- | --- |",
        "| `AGENTS.md` | **agreed** (governance) | ADRs 001–009 | Autoritza T02–T04 d'`ADR-009`; `ADR-010` és posterior (`Proposed`) i encara no hi figura com a autoritzat. |",
        "| `docs/decisions/ADR-008-functional-normalization-pilot-scope.md` | **superseded** (per `ADR-009:57`) | `ADR-001..007` | Va autoritzar el pilot de 20 registres; formalment substituït per `ADR-009`. |",
        "| `docs/decisions/ADR-009-three-source-normalized-catalog.md` | **agreed** (`Accepted`, 2026-11-26) | `ADR-006`, `ADR-007`, `v0.3.0` | Defineix `MFP_ThreeSourceNormalized` (1.508 registres) com a catàleg funcional normalitzat vigent; deixa fora `BioData`, `QuickGO` i `Gold`. |",
        "| `docs/decisions/ADR-010-gold-curation-and-benchmark-contract.md` | **proposed** (2026-11-26) | `ADR-004`, `ADR-009`, `gold_adjudication.schema.json` | Matisa `docs/source-claims-contract.md` (`primary_target_eligible` != Gold) i unifica `B0.5` (`MFP_GroundTruthSeed`) amb `§12.2` (`MFP_GroundTruthData`). |",
        "| `specs/gold-curation-protocol/*` | **draft** (Proposed) | `ADR-010`, `MFP_ThreeSourceNormalized` | Pendent d'aprovació humana d'`ADR-010` (`D1–D5`). |",
        "| `specs/three-source-quickgo-experiment/spec.md` | **paused** (at `T06/GATE-B`, `ADR-009:16`) | `v0.3.0`, `MFP_QuickV1` | `T06` (GATE-B) ja completat el 2026-11-25; bloquejat a `T07/GATE-C` (pendent autorització d'exportació i decisió `Q6-B` sobre `qualifier` absent). |",
        "| `docs/architecture/go-metrics-specification.md` | **proposed** (analytical design) | `04_especificacion_metricas.md`, `04a` | NO és especificació executable ni contracte vigent; `ADR-008:38` i `ADR-001` difereixen/ajornen motors de similitud semàntica. |",
        "| `data/curated/*.schema.json` | **agreed** (schemas) | `ADR-009` / `ADR-010` / `QuickGO` | `gold_adjudication.schema.json` depèn d'`ADR-010` (`Proposed`). |",
    ]
    (out_dir / "status_map.md").write_text("\n".join(status_map) + "\n", encoding="utf-8")

    by_src = collections.defaultdict(lambda: [0, 0])
    with (REPO_ROOT / "data/processed/three_source_normalized/three_source_go_annotations.csv").open("r", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            by_src[r["source_id"]][0] += 1
            if r["evidence_raw"].strip():
                by_src[r["source_id"]][1] += 1

    gen_ts = dt.datetime.now(dt.timezone.utc).isoformat()
    rep = [
        f"# Documentation Audit Report (`{bundle_label}/`)",
        f"Generated: {gen_ts}",
        "",
        "## 1. Respostes a les preguntes (3a–3e)",
        "",
        "### 3a) Què significa \"gold\" a `ADR-010` i quins criteris/nivells defineix",
        "- **`ADR-010`** (`docs/decisions/ADR-010-gold-curation-and-benchmark-contract.md`, estat `Proposed`, L3) defineix la curació Gold com a **adjudicació humana independent de literatura primària** (mai automàtica ni per LLM, i el solapament entre bases de dades mai compta com a evidència independent; L23–25, L48–50).",
        "- **4 etiquetes mútuament excloents** (`adjudication_class`, `D1`, L17–22): `strict_moonlighting`, `broad_multifunctional`, `not_supported`, `indeterminate`.",
        "- **2 nivells/estadis** (`ADR-010` L41–44): `MFP_GroundTruthSeed` (subconjunt congelat pre-scoring, `B0.5`) i `MFP_GroundTruthData` (vista acumulativa de benchmark restringida a `{strict_moonlighting, broad_multifunctional}`, mai `source_curated_unreviewed`).",
        "- **Suport bibliogràfic (`D3`, L26–28)**: n'hi ha prou amb un únic article peer-reviewed amb **assajos experimentals separats** (`assay_independence` ∈ `{separate_papers, separate_assays_same_paper, single_assay_insufficient, not_assessable}`).",
        "- **Cua operativa (`D4–D5`, L29–35)**: `source_certainty_raw` (`confirmed`, `likely`, `predicted`) només ordena la cua (`predicted` exclòs de la cua inicial); revisor primari **Alex Doro** + mostra estratificada amb `second_read_audit` en log append-only conforme a `gold_adjudication.schema.json`.",
        "",
        "### 3b) Per què l'experiment QuickGO està aturat a GATE-B i què el desbloqueja",
        "- **Matís clau detectat**: `ADR-009` L16 afirma que `EXP-THREE-SOURCE-QUICKGO-001` està pausat a `T06/GATE-B`, i `specs/three-source-quickgo-experiment/tasks.md` L7 indica `Status: PAUSED AT T06/GATE-B`. Tanmateix, el registre d'execució a `tasks.md` L82–98 mostra que **`T06` (GATE-B) ja es va completar el 2026-11-25** (`0.407 s`, 13/13 checks superats, 4 artefactes publicats), i la fase següent bloquejada és **`T07 / GATE-C`** (`tasks.md` L104–109).",
        "- **Què el desbloqueja** (`tasks.md` L104–109): revisió humana de `docs/reports/quickgo_cohort_profiling_report.md`, resolució de la **Decisió Q6-B** (política neutra `qualifier_status = 'not_captured'` per absència de columna `qualifier` a `MFP_QuickV1`, `spec.md` L212–219), i **autorització explícita de GATE-C** per executar `T08` (extracció SQL acotada).",
        "",
        "### 3c) `evidence_raw` a `source_go_annotations` (`data/processed/three_source_normalized/three_source_go_annotations.csv`)",
        "- Sí, l'esquema `data/curated/source_go_annotations.schema.json` (L20, L87–91) defineix `evidence_raw` (string verbatim o `null`).",
        "- Recompte real per font a `data/processed/three_source_normalized/three_source_go_annotations.csv`:",
        f"  - `SRC_MOONPROT`: **{by_src['SRC_MOONPROT'][1]}** / {by_src['SRC_MOONPROT'][0]} tenen `evidence_raw` no buit.",
        f"  - `SRC_PLANTMP`: **{by_src['SRC_PLANTMP'][1]}** / {by_src['SRC_PLANTMP'][0]} tenen `evidence_raw` no buit.",
        f"  - `SRC_MULTITASKPROTDB_II`: **{by_src['SRC_MULTITASKPROTDB_II'][1]}** / {by_src['SRC_MULTITASKPROTDB_II'][0]} tenen `evidence_raw` no buit.",
        "",
        "### 3d) `go_terms_universe.csv`",
        "- **no determinable / no trobat**: `go_terms_universe.csv` no existeix en aquest repositori.",
        "",
        "### 3e) Quin catàleg és canònic",
        "- **Doble nivell vigent sense contradicció formal**:",
        "  - Per a l'**inventari d'identitats de 5 fonts**: `releases/mfp-catalog-candidate-v0.3.0/` (`2,962` registres, `2,322` proteïnes `MFPB_PROTEIN_ID_V1`, `AGENTS.md` §1.1, `ADR-009` L9).",
        "  - Per a la **normalització funcional de 3 fonts**: `MFP_ThreeSourceNormalized` a `data/processed/three_source_normalized/` (`1,508` registres: `1,446` elegibles + `62` quarantenes, `1,162` proteïnes elegibles; `ADR-009` L20–35, L69, acceptat el 2026-11-26).",
        "",
        "## 2. Contradiccions detectades i decisions per a l'usuari",
        "",
        "1. **Fitxers absents**: `docs/decisions/README.md` (índex d'ADRs) i `go_terms_universe.csv` no existeixen a `mfp-bibliography` (els fitxers de repos veïns s'han separat a `--extra-root`).",
        "2. **Etiqueta `PAUSED AT T06/GATE-B` vs `T06 COMPLETED`**: `tasks.md` L7 i `ADR-009` L16 diuen \"paused at T06/GATE-B\", però `tasks.md` L82–98 marca `T06` com a `[x] COMPLETED` i `T07` (GATE-C) com a `[ ]` pendent. **Decisió necessària**: actualitzar la capçalera a `PAUSED AT T07/GATE-C` o autoritzar `GATE-C`.",
        "3. **Estat de `ADR-010` i `specs/gold-curation-protocol/`**: `ADR-010` és `Proposed` (2026-11-26) i `AGENTS.md` §1.1 només autoritza `T02–T04` d'`ADR-009`. **Decisió necessària**: signar `ADR-010` (`D1–D5`) per autoritzar el pilot de curació Gold (`10–20` proteïnes).",
        "",
    ]
    (out_dir / "REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"Governance bundle built at {out_dir}")


if __name__ == "__main__":
    main()
