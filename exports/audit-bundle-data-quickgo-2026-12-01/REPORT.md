# Data & Documentation Audit Report (`exports/audit-bundle-data-quickgo-2026-12-01/`)
Generated: 2026-12-01T19:10:50.728953+00:00

## 1. `three_source_go_annotations.csv` per Font (`go_annotations_summary.csv`)

- **Fitxer audiat**: `data/processed/three_source_normalized/three_source_go_annotations.csv` (**27774** files).
- **`go-basic.obo`**: **no disponible** al repositori (només existeix el fixture `tests/fixtures/test_go_aspect_enrichment/test_ontology.obo`); per tant `% obsolets/absents` és **no disponible**.

| Font | Files | `protein_id` distints | `% claim_id` no nul | `go_id` distints | `go_aspect` | Classificació evidència |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `SRC_MOONPROT` | 11643 | 622 | 0.00% | 2663 | `{"null": 11643}` | `{"UNASSESSED": 11643}` |
| `SRC_PLANTMP` | 1327 | 109 | 92.39% | 436 | `{"BP": 657, "MF": 670}` | `{"UNASSESSED": 1327}` |
| `SRC_MULTITASKPROTDB_II` | 14804 | 685 | 100.00% | 4434 | `{"BP": 6089, "CC": 2429, "MF": 3973, "unassigned": 2313}` | `{"EXP_CLASSIC": 3924, "NON_EXPERIMENTAL": 5633, "UNASSESSED": 5247}` |

## 2. Claims i Vista F1/F2: Parells Intra-Aspecte vs Inter-Aspecte (`f1_f2_go_calculability.csv`)

- **`three_source_f1_f2_view.csv`**: 1508 files.

| Font | Proteïnes ≥2 claims amb GO | Intra-aspecte calculables | Només inter-aspecte | Desglossament de rols |
| --- | ---: | ---: | ---: | --- |
| `SRC_MOONPROT` | 0 | 0 | 0 | `ordinal_F1_vs_F2` |
| `SRC_PLANTMP` | 109 | 86 | 5 | `{"both_roles_have_go": 91, "single_role_only_go": 18}` |
| `SRC_MULTITASKPROTDB_II` | 674 | 612 | 38 | `{"both_roles_have_go": 650, "single_role_only_go": 24}` |

## 3. Reconciliació `positives_v1.csv` vs `three_source_normalized` (`reconciliation_positives_v1_vs_three_source.csv`)

- **`positives_v1.csv`**: **1177** accessions úniques.
- **`three_source_normalized` elegibles (`claims_extracted`)**: **1162** accessions úniques (esperades: 1.162).
- **Intersecció**: **1162**.
- **Només a `positives_v1.csv`**: **15** (`A0A060IG42, A0A075WFL4, A0A0E0UUG2, A0A0F2E7M6, A0A0G7HBY7, A0A0H2US80, A0A0H3C985, A0A0H3GBK1, A0A0H3L5C8, A0A0H3L8I8, A0A0H3LCC3, A0A0H3LHU4, P0A7Y4, Q61371, Q96EB6`) — accessions recuperades a `positives_v1` mitjançant neteja de sufix `_ESPECIE`, parèntesis/NBSP o capçalera FASTA (`P0A7Y4`), mentre que a `three_source_normalized` consten en quarantena (`three_source_quarantine_register.csv`).
- **Només a `three_source_normalized`**: **0** (``) — `Q10712/Q42876` (composta exclosa a `positives_v1`) i `NA` (entitat sintètica `NA` sense accessió vàlida).

## 4. Còpies literals i SHA-256 (`verbatim_manifest.json`)

- Copiats **9** fitxers literals amb SHA-256 verificat a `exports/audit-bundle-data-quickgo-2026-12-01/`.

## 5. Resum del GATE-C (`quickgo_cohort_profiling_report.md` & `tasks.md`)

- **Mida de la cohort (`quickgo_cohort_profiling_report.md` L15, L61–65)**: **1,162** accessions úniques (`1,014` `annotated_in_database` [87.26%], `133` `unlinked_in_database` [11.45%], `15` `zero_annotations_found` [1.29%]; `34,655` files físiques d'anotació, `4,943` GO terms).
- **Distribució d'evidència al perfil (`quickgo_cohort_profiling_report.md` L107–115)**:
  - `ALL`: **34,655** files (`1,014` proteïnes, `4,943` GO terms).
  - `EXP_CLASSIC`: **16,357** files (`688` proteïnes, `3,225` GO terms).
  - `EXP_HIGH`: **17,375** files (`697` proteïnes, `3,249` GO terms; `EXP_HIGH_HTP_ONLY`: `1,018` files, `292` proteïnes).
- **Decisió Q6-B (`quickgo_cohort_profiling_report.md` L181–183, `tasks.md` L104–109)**: la taula `protein_go_term_annotation` de `MFP_QuickV1` no té columna `qualifier`, de manera que no es poden distingir anotacions negatives (`NOT`). La decisió `Q6-B` resta **PENDING** abans d'autoritzar `T07/GATE-C` (exportació acotada `T08`).
