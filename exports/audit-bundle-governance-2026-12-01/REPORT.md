# Documentation Audit Report (`exports/audit-bundle-governance-2026-12-01/`)
Generated: 2026-12-01T19:10:50.578202+00:00

## 1. Respostes a les preguntes (3a–3e)

### 3a) Què significa "gold" a `ADR-010` i quins criteris/nivells defineix
- **`ADR-010`** (`docs/decisions/ADR-010-gold-curation-and-benchmark-contract.md`, estat `Proposed`, L3) defineix la curació Gold com a **adjudicació humana independent de literatura primària** (mai automàtica ni per LLM, i el solapament entre bases de dades mai compta com a evidència independent; L23–25, L48–50).
- **4 etiquetes mútuament excloents** (`adjudication_class`, `D1`, L17–22): `strict_moonlighting`, `broad_multifunctional`, `not_supported`, `indeterminate`.
- **2 nivells/estadis** (`ADR-010` L41–44): `MFP_GroundTruthSeed` (subconjunt congelat pre-scoring, `B0.5`) i `MFP_GroundTruthData` (vista acumulativa de benchmark restringida a `{strict_moonlighting, broad_multifunctional}`, mai `source_curated_unreviewed`).
- **Suport bibliogràfic (`D3`, L26–28)**: n'hi ha prou amb un únic article peer-reviewed amb **assajos experimentals separats** (`assay_independence` ∈ `{separate_papers, separate_assays_same_paper, single_assay_insufficient, not_assessable}`).
- **Cua operativa (`D4–D5`, L29–35)**: `source_certainty_raw` (`confirmed`, `likely`, `predicted`) només ordena la cua (`predicted` exclòs de la cua inicial); revisor primari **Alex Doro** + mostra estratificada amb `second_read_audit` en log append-only conforme a `gold_adjudication.schema.json`.

### 3b) Per què l'experiment QuickGO està aturat a GATE-B i què el desbloqueja
- **Matís clau detectat**: `ADR-009` L16 afirma que `EXP-THREE-SOURCE-QUICKGO-001` està pausat a `T06/GATE-B`, i `specs/three-source-quickgo-experiment/tasks.md` L7 indica `Status: PAUSED AT T06/GATE-B`. Tanmateix, el registre d'execució a `tasks.md` L82–98 mostra que **`T06` (GATE-B) ja es va completar el 2026-11-25** (`0.407 s`, 13/13 checks superats, 4 artefactes publicats), i la fase següent bloquejada és **`T07 / GATE-C`** (`tasks.md` L104–109).
- **Què el desbloqueja** (`tasks.md` L104–109): revisió humana de `docs/reports/quickgo_cohort_profiling_report.md`, resolució de la **Decisió Q6-B** (política neutra `qualifier_status = 'not_captured'` per absència de columna `qualifier` a `MFP_QuickV1`, `spec.md` L212–219), i **autorització explícita de GATE-C** per executar `T08` (extracció SQL acotada).

### 3c) `evidence_raw` a `source_go_annotations` (`data/processed/three_source_normalized/three_source_go_annotations.csv`)
- Sí, l'esquema `data/curated/source_go_annotations.schema.json` (L20, L87–91) defineix `evidence_raw` (string verbatim o `null`).
- Recompte real per font a `data/processed/three_source_normalized/three_source_go_annotations.csv`:
  - `SRC_MOONPROT`: **0** / 11643 tenen `evidence_raw` no buit.
  - `SRC_PLANTMP`: **0** / 1327 tenen `evidence_raw` no buit.
  - `SRC_MULTITASKPROTDB_II`: **9558** / 14804 tenen `evidence_raw` no buit.

### 3d) `go_terms_universe.csv`
- **no determinable / no trobat**: `go_terms_universe.csv` no existeix en aquest repositori.

### 3e) Quin catàleg és canònic
- **Doble nivell vigent sense contradicció formal**:
  - Per a l'**inventari d'identitats de 5 fonts**: `releases/mfp-catalog-candidate-v0.3.0/` (`2,962` registres, `2,322` proteïnes `MFPB_PROTEIN_ID_V1`, `AGENTS.md` §1.1, `ADR-009` L9).
  - Per a la **normalització funcional de 3 fonts**: `MFP_ThreeSourceNormalized` a `data/processed/three_source_normalized/` (`1,508` registres: `1,446` elegibles + `62` quarantenes, `1,162` proteïnes elegibles; `ADR-009` L20–35, L69, acceptat el 2026-11-26).

## 2. Contradiccions detectades i decisions per a l'usuari

1. **Fitxers absents**: `docs/decisions/README.md` (índex d'ADRs) i `go_terms_universe.csv` no existeixen a `mfp-bibliography` (els fitxers de repos veïns s'han separat a `--extra-root`).
2. **Etiqueta `PAUSED AT T06/GATE-B` vs `T06 COMPLETED`**: `tasks.md` L7 i `ADR-009` L16 diuen "paused at T06/GATE-B", però `tasks.md` L82–98 marca `T06` com a `[x] COMPLETED` i `T07` (GATE-C) com a `[ ]` pendent. **Decisió necessària**: actualitzar la capçalera a `PAUSED AT T07/GATE-C` o autoritzar `GATE-C`.
3. **Estat de `ADR-010` i `specs/gold-curation-protocol/`**: `ADR-010` és `Proposed` (2026-11-26) i `AGENTS.md` §1.1 només autoritza `T02–T04` d'`ADR-009`. **Decisió necessària**: signar `ADR-010` (`D1–D5`) per autoritzar el pilot de curació Gold (`10–20` proteïnes).
