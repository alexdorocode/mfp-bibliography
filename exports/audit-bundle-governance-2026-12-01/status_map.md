# Status Map (`exports/audit-bundle-governance-2026-12-01/status_map.md`)

| Document | Estat | Dependències | Contradiccions / Matisos |
| --- | --- | --- | --- |
| `AGENTS.md` | **agreed** (governance) | ADRs 001–009 | Autoritza T02–T04 d'`ADR-009`; `ADR-010` és posterior (`Proposed`) i encara no hi figura com a autoritzat. |
| `docs/decisions/ADR-008-functional-normalization-pilot-scope.md` | **superseded** (per `ADR-009:57`) | `ADR-001..007` | Va autoritzar el pilot de 20 registres; formalment substituït per `ADR-009`. |
| `docs/decisions/ADR-009-three-source-normalized-catalog.md` | **agreed** (`Accepted`, 2026-11-26) | `ADR-006`, `ADR-007`, `v0.3.0` | Defineix `MFP_ThreeSourceNormalized` (1.508 registres) com a catàleg funcional normalitzat vigent; deixa fora `BioData`, `QuickGO` i `Gold`. |
| `docs/decisions/ADR-010-gold-curation-and-benchmark-contract.md` | **proposed** (2026-11-26) | `ADR-004`, `ADR-009`, `gold_adjudication.schema.json` | Matisa `docs/source-claims-contract.md` (`primary_target_eligible` != Gold) i unifica `B0.5` (`MFP_GroundTruthSeed`) amb `§12.2` (`MFP_GroundTruthData`). |
| `specs/gold-curation-protocol/*` | **draft** (Proposed) | `ADR-010`, `MFP_ThreeSourceNormalized` | Pendent d'aprovació humana d'`ADR-010` (`D1–D5`). |
| `specs/three-source-quickgo-experiment/spec.md` | **paused** (at `T06/GATE-B`, `ADR-009:16`) | `v0.3.0`, `MFP_QuickV1` | `T06` (GATE-B) ja completat el 2026-11-25; bloquejat a `T07/GATE-C` (pendent autorització d'exportació i decisió `Q6-B` sobre `qualifier` absent). |
| `docs/architecture/go-metrics-specification.md` | **proposed** (analytical design) | `04_especificacion_metricas.md`, `04a` | NO és especificació executable ni contracte vigent; `ADR-008:38` i `ADR-001` difereixen/ajornen motors de similitud semàntica. |
| `data/curated/*.schema.json` | **agreed** (schemas) | `ADR-009` / `ADR-010` / `QuickGO` | `gold_adjudication.schema.json` depèn d'`ADR-010` (`Proposed`). |
