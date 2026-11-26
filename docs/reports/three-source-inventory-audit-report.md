# Three-Source Inventory and Biological Identity Audit Report

- **Document Identifier**: `REPORT-THREE-SOURCE-INVENTORY-AUDIT-001`
- **Target Candidate Release**: `releases/mfp-catalog-candidate-v0.3.0/`
- **Governing Specification**: [`specs/three-source-inventory-audit/spec.md`](../../specs/three-source-inventory-audit/spec.md)
- **Increment Lifecycle Stage**: **Gate 4 Narrative Closeout** (Diagnostic Evaluation; Read-Only)
- **Audit Execution Date**: 2026-11-24T15:06:25Z
- **Baseline Git HEAD**: `09dc0466517b3c000c63ebade3f4f42503252c2b` (`feature/functional-normalization`)
- **Published Audit Deliverables**: [`data/curated/audit/`](../../data/curated/audit/)

---

## 1. Executive Summary & Independent State Triad

This diagnostic report documents the empirical findings, accounting censuses, relational invariants, and curatorial observations resulting from the execution of the **Three-Source Inventory and Biological Identity Audit** on the five-source candidate release package `mfp-catalog-candidate-v0.3.0`.

In accordance with [`specs/three-source-inventory-audit/spec.md`](../../specs/three-source-inventory-audit/spec.md) §4.9, the auditor decouples operational execution, dependency verification coverage, and structural invariant conformance into three strictly orthogonal dimensions:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        INDEPENDENT AUDIT STATE TRIAD                                  │
├─────────────────────────┬──────────────────────────────────────┬───────────────────────┤
│ Dimension               │ Evaluated Status                     │ Operational Meaning   │
├─────────────────────────┼──────────────────────────────────────┼───────────────────────┤
│ Execution Status        │ execution_success                    │ Pipeline completed    │
│ Verification Coverage   │ complete_verification                │ All 3 raw files verified│
│ Integrity Conformance   │ non_conforming_integrity_violation   │ Diagnostic findings   │
└─────────────────────────┴──────────────────────────────────────┴───────────────────────┘
```

### Operational Meaning of the State Triad
1. **`execution_status: execution_success`**: The audit calculation engine ran to completion without unhandled exceptions. All candidate tables and raw files were parsed, all census metrics were computed, pre-publication validation against JSON Schemas (Draft 2020-12) passed with zero errors, and output tables were atomically promoted to `data/curated/audit/`.
2. **`verification_coverage: complete_verification`**: All three raw source artifacts (`MultitaskProtDB-II`, `PlantMP`, and `MoonProt`) were present in `data/raw/` with non-zero size, allowing the full cross-check suite to execute without falling back to degraded raw verification.
3. **`integrity_conformance: non_conforming_integrity_violation`**: The auditor detected evaluable structural non-conformances. Specifically, candidate release `v0.3.0` contains 1,454 physical data rows from two sources (`SRC_MULTIFACETEDPROTDB` and `SRC_MOONDB`) that lie outside the authorized three-source audit scope (`SRC_MOONPROT`, `SRC_MULTITASKPROTDB_II`, `SRC_PLANTMP`). Under the implemented accounting rules, these out-of-scope rows were quarantined under `structural_integrity` (`primary_reason_code: out_of_scope_source`), which mechanically forced the global integrity status to non-conforming.
4. **CLI Runner Exit Code `1`**: The audit runner script (`scripts/audit_three_source_inventory.py`) terminated with exit code `1`. Under the CLI contract, exit code `0` is reserved for audits that are both operationally successful and 100% conforming; exit code `1` is an informative diagnostic signal indicating that the audit completed successfully but recorded non-conformance findings in the quarantine register. Exit codes `2`, `3`, and `4` are reserved for operational halts.

---

## 2. Published Audit Deliverables & Cryptographic Verification

The audit produced exactly three tabular and metadata deliverables in `data/curated/audit/`. All output files were cryptographically hashed and verified against the published `manifest.json`.

| Deliverable Path | Physical Rows | File Size | SHA-256 Digest |
|---|---|---|---|
| [`data/curated/audit/three_source_inventory_summary.csv`](../../data/curated/audit/three_source_inventory_summary.csv) | 45 lines (1 header + 44 metrics) | 7,454 bytes | `17869f175e34020d7b8929269e8f4022dfa86c9a8d4e849d9f71d9a5cee34af8` |
| [`data/curated/audit/three_source_quarantine_register.csv`](../../data/curated/audit/three_source_quarantine_register.csv) | 1,585 lines (1 header + 1,584 incidents) | 498,923 bytes | `4870ce2f1f92dc46ef77c08444bf9a1c829c835f07f3e563c7fd0c6f67d4f930` |
| [`data/curated/audit/manifest.json`](../../data/curated/audit/manifest.json) | 32 lines (JSON object) | 1,704 bytes | `7d36b900acf3c5f848756ce2672264bb8349eb7ef5197a303c99c4414f4e9cde` |

### 2.1 Complete Published Manifest (`manifest.json`)
```json
{
  "manifest_version": "1.0.0",
  "target_scope": "three_source_inventory_audit",
  "gate": "Gate 3",
  "execution_metadata": {
    "execution_status": "execution_success",
    "verification_coverage": "complete_verification",
    "integrity_conformance": "non_conforming_integrity_violation",
    "timestamp": "2026-11-24T15:06:25.615914+00:00",
    "candidate_id": "mfp-catalog-candidate-v0.3.0",
    "git_commit": "09dc0466517b3c000c63ebade3f4f42503252c2b",
    "allow_missing_raw": true,
    "formats": [
      "csv"
    ]
  },
  "input_dataset_digests": {
    "mfp_source_records.csv": "89daf82e254c02943a98d11e7391504596ba86c607f33bf10bf39ae64b023129",
    "mfp_proteins.csv": "a2e6cde1eebcb620cc94e77f2d86923bbedc8d25f62f0acd888d3714930e5bfc",
    "mfp_identifiers.csv": "27afb04dd673ca81ea8f11b20b034fe8d4cb5a1efd41f140b1921306b2d9513c",
    "mfp_assertions.csv": "b3843dcdc99f6c172ce2ff49480024d12c4f239a52e326e23f86a4d80dc14fd5",
    "mfp_coverage.csv": "46889dcad5cab7907803c2f9e3ec127ad44da67dc133b03a56ff7de8bce9ad49",
    "MANIFEST.json": "ae811d28bad3bdd05be8df2d02607e056b4b4f5df7151c783b1bbac934c5963e",
    "raw:multitaskprotdb-ii/proteins.csv": "84871fd9ae5c5785adc14047d8a318b8b09aeadbfb12d9a7dd5d66a062cf6482",
    "raw:plantmp/PlantMP_all.csv": "97ae53eccbbd3a9c2a1e9b3247db8bcc0b66de929bf4471b37187de5e3a494a9",
    "raw:moonprot/artifact_index.csv": "2e09e297df0dc070c315870e6858e435c67f755575049490a59f9d87b5776b7d"
  },
  "output_dataset_digests": {
    "three_source_inventory_summary.csv": "17869f175e34020d7b8929269e8f4022dfa86c9a8d4e849d9f71d9a5cee34af8",
    "three_source_quarantine_register.csv": "4870ce2f1f92dc46ef77c08444bf9a1c829c835f07f3e563c7fd0c6f67d4f930"
  }
}
```

### 2.2 Input Artifact Immutability Audit
All consumed input files were verified for cryptographic immutability before and after audit execution. Zero bytes were modified across `releases/` and `data/raw/`.

| Input Artifact | Grain | SHA-256 Digest (Pre-Audit) | SHA-256 Digest (Post-Audit) | Integrity Status |
|---|---|---|---|---|
| `releases/mfp-catalog-candidate-v0.3.0/mfp_source_records.csv` | File | `89daf82e...3129` | `89daf82e...3129` | **VERIFIED IMMUTABLE** |
| `releases/mfp-catalog-candidate-v0.3.0/mfp_proteins.csv` | File | `a2e6cde1...5bfc` | `a2e6cde1...5bfc` | **VERIFIED IMMUTABLE** |
| `releases/mfp-catalog-candidate-v0.3.0/mfp_identifiers.csv` | File | `27afb04d...513c` | `27afb04d...513c` | **VERIFIED IMMUTABLE** |
| `releases/mfp-catalog-candidate-v0.3.0/mfp_assertions.csv` | File | `b3843dcd...4fd5` | `b3843dcd...4fd5` | **VERIFIED IMMUTABLE** |
| `releases/mfp-catalog-candidate-v0.3.0/mfp_coverage.csv` | File | `46889dca...ad49` | `46889dca...ad49` | **VERIFIED IMMUTABLE** |
| `releases/mfp-catalog-candidate-v0.3.0/MANIFEST.json` | File | `ae811d28...963e` | `ae811d28...963e` | **VERIFIED IMMUTABLE** |
| `data/raw/multitaskprotdb-ii/proteins.csv` | File | `84871fd9...6482` | `84871fd9...6482` | **VERIFIED IMMUTABLE** |
| `data/raw/plantmp/PlantMP_all.csv` | File | `97ae53ec...94a9` | `97ae53ec...94a9` | **VERIFIED IMMUTABLE** |
| `data/raw/moonprot/artifact_index.csv` | File | `2e09e297...6b7d` | `2e09e297...6b7d` | **VERIFIED IMMUTABLE** |
| `data/curated/schemas/three_source_inventory_summary.schema.json` | File | `6982295c...df07a` | `6982295c...df07a` | **VERIFIED IMMUTABLE** |
| `data/curated/schemas/three_source_quarantine_register.schema.json` | File | `5199f72e...e427` | `5199f72e...e427` | **VERIFIED IMMUTABLE** |

---

## 3. The Scope & Perimeter Question: Documentary Governance Analysis

A central finding of Gate 3 is the architectural tension between the five-source candidate release package and the three-source audit scope. A read-only documentary contrast resolves this question:

### 3.1 Contract of Candidate Release `v0.3.0`
- **Contract Reference**: `MFPB_0_19_MFP_CATALOG_MVP_V2`, formalized in [`releases/mfp-catalog-candidate-v0.3.0/README.md`](../../releases/mfp-catalog-candidate-v0.3.0/README.md) lines 5–11 and [`releases/mfp-catalog-candidate-v0.3.0/MANIFEST.json`](../../releases/mfp-catalog-candidate-v0.3.0/MANIFEST.json) (`candidate_id: mfp-catalog-candidate-v0.3.0`).
- **Declared Scope**: The candidate release explicitly defines an accession-first catalog derived from **five sources**:
  1. `SRC_MOONDB` (351 records)
  2. `SRC_MOONPROT` (702 records)
  3. `SRC_MULTIFACETEDPROTDB` (1,103 records)
  4. `SRC_MULTITASKPROTDB_II` (694 records)
  5. `SRC_PLANTMP` (112 records)
  Total source records: **2,962 rows**.
- **Governance Finding**: The presence of `SRC_MULTIFACETEDPROTDB` and `SRC_MOONDB` in `mfp_source_records.csv` is **entirely legitimate and expected** under the candidate release contract `v0.3.0`. These records are not data corruptions, accounting leaks, or pipeline errors.

### 3.2 Contract of the Three-Source Inventory Audit
- **Contract Reference**: [`specs/three-source-inventory-audit/spec.md`](../../specs/three-source-inventory-audit/spec.md) §1.1 ("Purpose") and [`docs/roadmap/pilot-to-three-source-validation-roadmap.md`](../../docs/roadmap/pilot-to-three-source-validation-roadmap.md) (Phase B, Tasks `TASK-EXT-04` through `TASK-EXT-07`).
- **Declared Scope**: The audit specification defines an intentional increment boundary:
  > *"This specification defines the strict scientific, data, and accounting contracts for executing a comprehensive, local, and reproducible inventory audit of the three primary curated moonlighting protein sources in the repository: 1. MoonProt (SRC_MOONPROT), 2. MultitaskProtDB-II (SRC_MULTITASKPROTDB_II), 3. PlantMP (SRC_PLANTMP)."*
- In §4.2, the specification mandates: *"Before evaluating foreign key relationships, the audit strictly bounds referential integrity checks to the perimeter of the three target sources."*

### 3.3 The Implemented Quarantine Rule (`out_of_scope_source`)
- **Code Reference**: [`src/mfp_bibliography/three_source_auditor.py`](../../src/mfp_bibliography/three_source_auditor.py) lines 41–45 and lines 472–490.
- **Mechanism**: The engine filters loaded records against `AUTHORIZED_SOURCES = {"SRC_MOONPROT", "SRC_MULTITASKPROTDB_II", "SRC_PLANTMP"}`. Any record with `source_name` outside this set is routed to `out_of_scope_records` and added to the incident collector with:
  * `quarantine_category = "structural_integrity"`
  * `primary_reason_code = "out_of_scope_source"`
  * `evidence_detail = "Source <name> is outside authorized three sources scope"`
- **Consequence**: Under the specification's strict non-conformance propagation rule (§4.9), any incident under `structural_integrity` forces global `integrity_conformance` to `non_conforming_integrity_violation`.

### 3.4 Documentary Conclusion
The two additional sources (`SRC_MULTIFACETEDPROTDB` and `SRC_MOONDB`) are:
> **Option (a)**: **Legitimate within the candidate release v0.3.0**, but **excluded from the analysis perimeter of this Phase B increment**.
>
> They are **NOT** biological errors, corrupt records, or pipeline bugs. The non-conformance flag emitted by the auditor is a mechanical artifact of auditing a five-source release artifact with an auditor whose structural integrity rules were hardcoded to expect only three sources.

---

## 4. Comprehensive Census, Partitions & Accounting Reconciliation

The audit executed complete row conservation, key collision tracking, Venn entity partitioning, and referential integrity verification across the candidate release.

### 4.1 Global Accounting & Row Conservation
Every single loaded row from `mfp_source_records.csv` is independently accounted for:
- $N_{\text{loaded\_rows}} = \mathbf{2,962}$
- $N_{\text{accounted\_rows}} = \mathbf{2,962}$ (1,508 in-scope + 1,454 out-of-scope)
- Row conservation rate: **100.00%** (`integrity_conforming`).
- Key uniqueness: $N_{\text{distinct\_keys}} = \mathbf{2,962}$ across the entire file (100.00% unique compound keys `(source_name, source_record_id)` before any filtering). Zero key collisions.

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        DATA RECORD ACCOUNTING FLOW                                     │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ Total Physical Rows Loaded from mfp_source_records.csv: 2,962                          │
│   ├── In-Scope Records (Three Sources): 1,508 (50.91%)                                 │
│   │     ├── SRC_MOONPROT:             702                                              │
│   │     ├── SRC_MULTITASKPROTDB_II:   694                                              │
│   │     └── SRC_PLANTMP:              112                                              │
│   └── Out-of-Scope Records (Quarantined): 1,454 (49.09%)                               │
│         ├── SRC_MULTIFACETEDPROTDB: 1,103                                              │
│         └── SRC_MOONDB:               351                                              │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 4.2 In-Scope Source Entity Censuses & Venn Partitions
Within the authorized 3-source perimeter (1,508 records), the records resolve into a universe of **1,179 unique catalog entities** (`protein_id`) under current ADR-005 hashing rules:

> [!IMPORTANT]
> **Catalog Entities vs. Certified Biological Census**:
> The count of 1,179 entities represents operational catalog entities generated deterministically under the rules of [`ADR-005`](../../docs/decisions/ADR-005-deterministic-protein-ids.md) and [`normalization.py`](../../src/mfp_bibliography/normalization.py). It must **not** be interpreted as an accredited or certified biological protein census:
> 1. **Placeholder Grouping**: The grouping of the 46 unannotated MoonProt records into a single placeholder catalog entity (`MFP:U:3326c4b6cefa9550`) directly affects the interpretation of the entity census; the true number of distinct biological identities represented by these records remains unresolved.
> 2. **Syntax Contamination & Dual Accessions**: Contaminated syntax (e.g. TrEMBL entry name mnemonics or slash-separated dual accessions) and unverified accession statuses (active vs secondary vs obsolete) mean that the catalog entity partition reflects pipeline-level grouping rules, not an experimentally certified biological truth.

| Source Name | Loaded Source Records | Unique Catalog Entities (`protein_id`) | Record-to-Entity Ratio |
|---|---|---|---|
| `SRC_MOONPROT` | 702 | 657 | 1.068 |
| `SRC_MULTITASKPROTDB_II` | 694 | 685 | 1.013 |
| `SRC_PLANTMP` | 112 | 110 | 1.018 |
| **All Three Sources (Union)** | **1,508** | **1,179** | **1.279** |

#### Venn Intersections Across the Three Sources ($N = 1,179$ Universe Entities)
- **Triple Intersection** ($M \cap T \cap P$): **4 catalog entities** (0.34% of universe). These four catalog entities are simultaneously documented across MoonProt, MultitaskProtDB-II, and PlantMP.
- **Pairwise Intersection (MoonProt $\cap$ MultitaskProtDB-II)**: **237 catalog entities** (20.10% inclusive of triple).
- **Pairwise Intersection (MoonProt $\cap$ PlantMP)**: **9 catalog entities** (0.76% inclusive of triple).
- **Pairwise Intersection (MultitaskProtDB-II $\cap$ PlantMP)**: **31 catalog entities** (2.63% inclusive of triple).

### 4.3 Referential Integrity Verification
Scoped referential integrity across candidate release tables yielded **100% compliance** across all four candidate auxiliary tables:
1. `source_records_protein_id_fk_conformance`: **1,508 / 1,508** (100.00%) in-scope source records link to a declared entity in `mfp_proteins.csv`. Zero missing foreign keys.
2. `identifiers_orphan_conformance`: **6,626 / 6,626** (100.00%) identifier records are free of orphan entity references.
3. `assertions_orphan_conformance`: **10,865 / 10,865** (100.00%) assertion records are free of orphan entity references.
4. `coverage_mpid_conformance`: **706 / 706** (100.00%) MoonProt coverage rows link to valid candidate metadata.

---

## 5. In-Depth Inspection of Quarantine Incidents & Cases

The quarantine register contains **1,584 incident records** affecting **1,538 distinct compound keys**. Because records can exhibit multiple distinct findings, subset cardinalities must not be added naively.

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        QUARANTINE INCIDENT & KEY CENSUS                                │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ Total Quarantine Incidents: 1,584                                                      │
│ Total Unique Quarantined Compound Keys: 1,538 (51.92% of 2,962 loaded keys)            │
│                                                                                        │
│ Subsets by Category:                                                                   │
│   ├── Out-of-Scope Sources (structural_integrity): 1,454 keys (49.09% of 2,962)         │
│   │     ├── SRC_MULTIFACETEDPROTDB: 1,103 keys                                         │
│   │     └── SRC_MOONDB:               351 keys                                         │
│   └── In-Scope Quarantine Keys (curatorial_or_multiplicity): 84 keys (2.84% of 2,962)  │
│         ├── Keys with accession_syntax incidents:           62 keys                    │
│         ├── Keys with multiplicity_unclassified incidents:  68 keys                    │
│         └── Overlap (Keys with BOTH syntax and multiplicity): 46 keys                  │
│             Formula: 62 + 68 - 46 = 84 unique in-scope keys!                           │
│                                                                                        │
│ Global Union: 1,454 (out-of-scope) + 84 (in-scope) = 1,538 total quarantined keys!     │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 5.1 Case Inspection 1: Accession Syntax Reconciliation ($N = 62$)

#### 5.1.1 Discrepancy Reconciliation Between Gate 3 and Gate 4 Summaries
A comparative reconciliation between the preliminary Gate 3 report and the verified quarantine dataset resolves the accession syntax census:

| Source Name | In-Scope Loaded Records | Gate 3 Summary Count | Gate 4 / Quarantine Register Count | Verification Status | Explanation of Discrepancy |
|---|---|---|---|---|---|
| `SRC_MOONPROT` | 702 | 60 | **61** | **VERIFIED (CSV)** | Gate 3 undercounted MoonProt by 1 incident (reported 60 instead of 61). |
| `SRC_MULTITASKPROTDB_II` | 694 | 1 | **0** | **VERIFIED (CSV)** | Gate 3 erroneously attributed 1 syntax incident to Multitask; all 694 records strictly conform to canonical syntax. |
| `SRC_PLANTMP` | 112 | 1 | **1** | **VERIFIED (CSV)** | Exact concordance (dual accession `Q10712/Q42876`). |
| **Total In-Scope** | **1,508** | **62** | **62** | **VERIFIED (CSV)** | Total incidents (62) is preserved; discrepancy is strictly an attribution error in the Gate 3 summary. |

The auditor's implemented regular expression ([`three_source_auditor.py`](../../src/mfp_bibliography/three_source_auditor.py) line 33) enforces canonical UniProtKB format:
```python
UNIPROT_ACCESSION_REGEX = re.compile(
    r"^([A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9]|[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9][A-Z][A-Z0-9]{2}[0-9][A-Z][A-Z0-9]{2}[0-9])$"
)
```
Evaluating all 1,508 in-scope records yields exactly **62 non-conforming rows** in `three_source_quarantine_register.csv`.

#### 5.1.2 Exhaustive and Mutually Exclusive Typological Groups
The 62 non-conforming records partition into **four strictly disjoint (mutually exclusive and collectively exhaustive) groups**:

| Group Identifier | Structural Typology Description | Source Name | Incident Count | Verbatim Format Pattern | Overlap with Other Groups |
|---|---|---|---|---|---|
| **Group 1** | Literal Placeholder String | `SRC_MOONPROT` | **46** | `"NA"` | None (Disjoint) |
| **Group 2** | Accession with Organism Mnemonic | `SRC_MOONPROT` | **13** | `<Accession>_<MNEMONIC>` | None (Disjoint) |
| **Group 3** | Accession with Parenthesized Entry Name | `SRC_MOONPROT` | **2** | `<Accession>\u00a0(<ENTRY_NAME>)` | None (Disjoint) |
| **Group 4** | Slash-Separated Dual Accession | `SRC_PLANTMP` | **1** | `<Accession1>/<Accession2>` | None (Disjoint) |
| *Conforming* | Canonical Accession Syntax | `SRC_MULTITASKPROTDB_II` | **0** | (All 694 records conform) | None (Disjoint) |
| **Sum of Disjoint Groups** | **All In-Scope Syntax Incidents** | **Three Sources** | **62** | | **Total: Exactly 62 (Zero Overlap)** |

#### 5.1.3 Exhaustive Listing of All 62 Syntax Incident Cases
The complete, unabridged inventory of all 62 physical records failing syntax validation in `data/curated/audit/three_source_quarantine_register.csv` and [`releases/mfp-catalog-candidate-v0.3.0/mfp_source_records.csv`](../../releases/mfp-catalog-candidate-v0.3.0/mfp_source_records.csv) is recorded below:

##### Group 1: MoonProt Literal Placeholder `"NA"` ($N = 46$)
- **Source**: `SRC_MOONPROT` | **Original Value**: `"NA"` | **Quarantine Reason**: `invalid_uniprot_accession_syntax`
- **Record Identifiers (46 records)**:
  `moonprot_106`, `moonprot_109`, `moonprot_221`, `moonprot_264`, `moonprot_275`, `moonprot_281`, `moonprot_285`, `moonprot_289`, `moonprot_293`, `moonprot_298`, `moonprot_301`, `moonprot_342`, `moonprot_343`, `moonprot_351`, `moonprot_363`, `moonprot_406`, `moonprot_438`, `moonprot_478`, `moonprot_479`, `moonprot_500`, `moonprot_525`, `moonprot_528`, `moonprot_538`, `moonprot_547`, `moonprot_586`, `moonprot_587`, `moonprot_588`, `moonprot_589`, `moonprot_590`, `moonprot_591`, `moonprot_592`, `moonprot_593`, `moonprot_594`, `moonprot_595`, `moonprot_596`, `moonprot_597`, `moonprot_598`, `moonprot_599`, `moonprot_600`, `moonprot_601`, `moonprot_606`, `moonprot_661`, `moonprot_682`, `moonprot_695`, `moonprot_700`, `moonprot_701`.

##### Group 2: MoonProt Accession with Organism Mnemonic ($N = 13$)
| # | Source Name | Source Record ID | Verbatim Original Value (`uniprot_id`) | Structural Suffix Observed |
|---|---|---|---|---|
| 1 | `SRC_MOONPROT` | `moonprot_8` | `A0A0H2UNG6_STRPN` | `_STRPN` |
| 2 | `SRC_MOONPROT` | `moonprot_21` | `A0A0H3L5C8_MYCTE` | `_MYCTE` |
| 3 | `SRC_MOONPROT` | `moonprot_52` | `A0A0F2E7M6_STROR` | `_STROR` |
| 4 | `SRC_MOONPROT` | `moonprot_57` | `A0A0H2US80_STRPN` | `_STRPN` |
| 5 | `SRC_MOONPROT` | `moonprot_66` | `A0A0H3LHU4_MYCTE` | `_MYCTE` |
| 6 | `SRC_MOONPROT` | `moonprot_80` | `A0A0H3LCC3_MYCTE` | `_MYCTE` |
| 7 | `SRC_MOONPROT` | `moonprot_88` | `A0A0G7HBY7_9STRE` | `_9STRE` |
| 8 | `SRC_MOONPROT` | `moonprot_110` | `A0A0H3L8I8_MYCTE` | `_MYCTE` |
| 9 | `SRC_MOONPROT` | `moonprot_202` | `A0A0E0UUG2_LISMM` | `_LISMM` |
| 10 | `SRC_MOONPROT` | `moonprot_365` | `A0A060IG42_STRSU` | `_STRSU` |
| 11 | `SRC_MOONPROT` | `moonprot_505` | `A0A0H3C985_CAUVN` | `_CAUVN` |
| 12 | `SRC_MOONPROT` | `moonprot_546` | `A0A0H3GBK1_LISM4` | `_LISM4` |
| 13 | `SRC_MOONPROT` | `moonprot_560` | `A0A075WFL4_ARCFL` | `_ARCFL` |

##### Group 3: MoonProt Accession with Parenthesized Entry Name ($N = 2$)
| # | Source Name | Source Record ID | Verbatim Original Value (`uniprot_id`) | Structural Anomaly Observed |
|---|---|---|---|---|
| 1 | `SRC_MOONPROT` | `moonprot_464` | `Q61371 (IFT88_MOUSE)` | Non-breaking space (` `) + entry name in parentheses |
| 2 | `SRC_MOONPROT` | `moonprot_481` | `Q96EB6 (SIR1_HUMAN)` | Non-breaking space (` `) + entry name in parentheses |

##### Group 4: PlantMP Slash-Separated Dual Accession ($N = 1$)
| # | Source Name | Source Record ID | Verbatim Original Value (`uniprot_id`) | Structural Anomaly Observed |
|---|---|---|---|---|
| 1 | `SRC_PLANTMP` | `plantmp_order_30` | `Q10712/Q42876` | Forward slash (`/`) separating two accession strings |

#### 5.1.4 Methodological Separation: Observation, Hypothesis, and Verified Scope
To enforce bioinformatic rigor, empirical observations are strictly separated from hypotheses and verified conclusions:

1. **Empirical Observation (Verified Offline)**:
   - Exactly 62 records in the 3-source perimeter fail the canonical regex.
   - 46 records contain the literal placeholder `"NA"`.
   - 13 records contain a 10-character prefix followed by an underscore and organism tag.
   - 2 records contain a 6-character prefix followed by parenthesized protein text.
   - 1 record contains two 6-character accessions separated by `/`.
   - MultitaskProtDB-II contains zero records failing accession regex syntax (694/694 conforming).
2. **Curatorial Hypothesis (Unverified)**:
   - The prefix strings in Groups 2 and 3, and both tokens in Group 4, might represent valid accession keys in the wider UniProtKB ecosystem.
   - The slash in `Q10712/Q42876` might reflect joint curation of heteromeric subunits or isoforms.
   - Regex-based token stripping could theoretically be used to propose cleaned candidate strings.
3. **Verified Conclusion & Operational Scope Boundary**:
   - **No Active Status Verification**: Check 4 (`biological_identity_active_accession_status`) evaluated to `unassessed` ($0/1,508$). Without an authorized frozen external UniProtKB snapshot, the existence, obsolescence, or secondary status of these accessions is **not verified**.
   - **No Inferred Subunits**: The biological nature of `Q10712/Q42876` (whether distinct subunits, isoforms, or alternative annotations) cannot be deduced from the presence of a slash character.
   - **No Unvalidated Regex Sanitization**: Regex extraction has not been validated against primary literature; ad-hoc trimming without curatorial review carries substantial risks of false identity attribution.

---

### 5.2 Case Inspection 2: Internal Multiplicity Characterization ($N = 68$)

#### 5.2.1 Discrepancy Reconciliation Between Gate 3 and Gate 4 Summaries
Under [`specs/three-source-inventory-audit/spec.md`](../../specs/three-source-inventory-audit/spec.md) §4.3 and §4.9, internal source multiplicity occurs when multiple records within the same source map to the same `protein_id`. Multiplicity is a **factual relational property**, not a structural defect.

A comparative reconciliation resolves the preliminary reporting discrepancy:

| Source Name | Loaded Records | Gate 3 Multiplicity Summary | Gate 4 / Quarantine Register Count | Unique Entities (`protein_id`) | Release Records Involved | Affected Record Keys | Status & Evidence |
|---|---|---|---|---|---|---|---|
| `SRC_MOONPROT` | 702 | 47 | **46** | 1 | 46 | 46 | **VERIFIED**: Exactly 46 records map to `MFP:U:3326c4b6cefa9550`. Zero other records exhibit multiplicity. Gate 3 reported 47 (+1 off-by-one error). |
| `SRC_MULTITASKPROTDB_II` | 694 | 17 | **18** | 9 | 18 | 18 | **VERIFIED**: Exactly 9 entities map to 2 records each ($9 \times 2 = 18$). A count of 17 would break pairwise multiplicity. Gate 3 reported 17 (-1 off-by-one error). |
| `SRC_PLANTMP` | 112 | 4 | **4** | 2 | 4 | 4 | **VERIFIED**: Exactly 2 entities map to 2 records each ($2 \times 2 = 4$). Exact match. |
| **Total In-Scope** | **1,508** | **68** | **68** | **12** | **68** | **68** | **VERIFIED**: Global sum of multiplicity incidents is identical (68); discrepancy is an off-by-one shift between MoonProt and Multitask in Gate 3 summary. |

#### 5.2.2 Full Relational Correspondence: Entities, Incidents, and Affected Keys
The table below documents the complete, bijective correspondence between the 12 catalog entities, the physical records in `mfp_source_records.csv`, and the incident rows in `three_source_quarantine_register.csv`:

| Source Name | Resolved Catalog Entity (`protein_id`) | Accession Key(s) | Release Records Grouped by Entity | Incident Rows in Quarantine | Affected Compound Keys `(source_name, source_record_id)` |
|---|---|---|---|---|---|
| `SRC_MOONPROT` | `MFP:U:3326c4b6cefa9550` | `NA` | 46 records (`moonprot_106`, `moonprot_109`, ..., `moonprot_701`) | 46 rows | 46 keys (`(SRC_MOONPROT, moonprot_106)`, ...) |
| `SRC_MULTITASKPROTDB_II` | `MFP:U:cee86889dcd6bca0` | `A1KFR2` | 2 records (`multitaskprotdb_ii_row_14`, `multitaskprotdb_ii_row_15`) | 2 rows | 2 keys |
| `SRC_MULTITASKPROTDB_II` | `MFP:U:1547695dc7a73c44` | `C2GUH0` | 2 records (`multitaskprotdb_ii_row_71`, `multitaskprotdb_ii_row_72`) | 2 rows | 2 keys |
| `SRC_MULTITASKPROTDB_II` | `MFP:U:e0f3d20a664a56d5` | `F9VMT6` | 2 records (`multitaskprotdb_ii_row_111`, `multitaskprotdb_ii_row_112`) | 2 rows | 2 keys |
| `SRC_MULTITASKPROTDB_II` | `MFP:U:fb36bcfad2096161` | `O94811` | 2 records (`multitaskprotdb_ii_row_152`, `multitaskprotdb_ii_row_153`) | 2 rows | 2 keys |
| `SRC_MULTITASKPROTDB_II` | `MFP:U:73a965cff64099f2` | `P59206` | 2 records (`multitaskprotdb_ii_row_414`, `multitaskprotdb_ii_row_415`) | 2 rows | 2 keys |
| `SRC_MULTITASKPROTDB_II` | `MFP:U:999d18c6ff28ce06` | `P9WPW9` | 2 records (`multitaskprotdb_ii_row_467`, `multitaskprotdb_ii_row_468`) | 2 rows | 2 keys |
| `SRC_MULTITASKPROTDB_II` | `MFP:U:b3c53cca89bd2232` | `P9WQP3` | 2 records (`multitaskprotdb_ii_row_471`, `multitaskprotdb_ii_row_472`) | 2 rows | 2 keys |
| `SRC_MULTITASKPROTDB_II` | `MFP:U:cf01faa57476cf78` | `Q91X52` | 2 records (`multitaskprotdb_ii_row_613`, `multitaskprotdb_ii_row_614`) | 2 rows | 2 keys |
| `SRC_MULTITASKPROTDB_II` | `MFP:U:fa5e5d3a8815eec3` | `Q97QS2` | 2 records (`multitaskprotdb_ii_row_627`, `multitaskprotdb_ii_row_628`) | 2 rows | 2 keys |
| `SRC_PLANTMP` | `MFP:U:c588ee5660979c91` | `Q8VYA3` | 2 records (`plantmp_order_62`, `plantmp_order_68`) | 2 rows | 2 keys |
| `SRC_PLANTMP` | `MFP:U:d4311752b7fa0243` | `F4I9D5` | 2 records (`plantmp_order_87`, `plantmp_order_88`) | 2 rows | 2 keys |
| **Total In-Scope** | **12 Entities** | | **68 Physical Records** | **68 Incident Rows** | **68 Affected Keys** |

#### 5.2.3 Source Multiplicity Case Analyses & Invariant Boundaries

##### 1. MoonProt Multiplicity Artifact ($1$ catalog entity, $46$ records)
- **Entity**: `MFP:U:3326c4b6cefa9550`.
- **Records Affected**: Exactly 46 records (`moonprot_106`, `moonprot_109`, `moonprot_221`, `moonprot_264`, `moonprot_275`, `moonprot_281`, `moonprot_285`, `moonprot_289`, `moonprot_293`, `moonprot_298`, `moonprot_301`, `moonprot_342`, `moonprot_343`, `moonprot_351`, `moonprot_363`, `moonprot_406`, `moonprot_438`, `moonprot_478`, `moonprot_479`, `moonprot_500`, `moonprot_525`, `moonprot_528`, `moonprot_538`, `moonprot_547`, `moonprot_586`–`moonprot_601`, `moonprot_606`, `moonprot_661`, `moonprot_682`, `moonprot_695`, `moonprot_700`, `moonprot_701`).
- **Causal Mechanism in Implementation**:
  In [`src/mfp_bibliography/normalization.py`](../../src/mfp_bibliography/normalization.py), `normalize_uniprot_accession("NA")` (lines 54–63) normalizes the literal string `"NA"` to `"NA"`. Subsequently, `make_protein_id_uniprot("NA")` (lines 71–80) executes:
  ```python
  def make_protein_id_uniprot(accession: str) -> str:
      canonical = normalize_uniprot_accession(accession)
      ...
      return f"MFP:U:{_protein_id_digest('uniprot', canonical)}"
  ```
  This hashes `MFPB_PROTEIN_ID_V1::uniprot::NA`, generating digest `3326c4b6cefa9550` (`MFP:U:3326c4b6cefa9550`). Because the pipeline did not filter `"NA"` as an empty/unresolvable token before calling `make_protein_id_uniprot`, all 46 disparate MoonProt records collapsed into a single entity instead of receiving distinct source-scoped fallback identifiers via `make_protein_id_fallback("SRC_MOONPROT", local_key)`.
- **Scientific Limitation**:
  * These 46 records must **not** be affirmed as 46 biologically distinct proteins.
  * Conversely, **no shared biological identity has been established** among them. They are simply 46 distinct source records in MoonProt that share an absent accession field (`"NA"`), mechanically grouped by deterministic hash resolution.

##### 2. MultitaskProtDB-II Annotation Multiplicity ($9$ catalog entities, $18$ records)
Nine canonical accessions each map to exactly **2 physical source records** in candidate release `v0.3.0`:
1. `A1KFR2` (`MFP:U:cee86889dcd6bca0`): `multitaskprotdb_ii_row_14`, `multitaskprotdb_ii_row_15`
2. `C2GUH0` (`MFP:U:1547695dc7a73c44`): `multitaskprotdb_ii_row_71`, `multitaskprotdb_ii_row_72`
3. `F9VMT6` (`MFP:U:e0f3d20a664a56d5`): `multitaskprotdb_ii_row_111`, `multitaskprotdb_ii_row_112`
4. `O94811` (`MFP:U:fb36bcfad2096161`): `multitaskprotdb_ii_row_152`, `multitaskprotdb_ii_row_153`
5. `P59206` (`MFP:U:73a965cff64099f2`): `multitaskprotdb_ii_row_414`, `multitaskprotdb_ii_row_415`
6. `P9WPW9` (`MFP:U:999d18c6ff28ce06`): `multitaskprotdb_ii_row_467`, `multitaskprotdb_ii_row_468`
7. `P9WQP3` (`MFP:U:b3c53cca89bd2232`): `multitaskprotdb_ii_row_471`, `multitaskprotdb_ii_row_472`
8. `Q91X52` (`MFP:U:cf01faa57476cf78`): `multitaskprotdb_ii_row_613`, `multitaskprotdb_ii_row_614`
9. `Q97QS2` (`MFP:U:fa5e5d3a8815eec3`): `multitaskprotdb_ii_row_627`, `multitaskprotdb_ii_row_628`
- **Methodological Separation**:
  * **Observation**: Nine accessions appear twice in MultitaskProtDB-II. Under ADR-001, distinct source rows are retained as separate observations without ad-hoc deduplication.
  * **Hypothesis**: The paired rows may capture distinct functional facets, citations, or experimental evidence in the source database.
  * **Verified Conclusion**: The relational multiplicity is verified ($N=18$ records, $9$ entities). However, whether the functional claims, text descriptions, or citations differ between paired rows has **not** been verified in this structural audit.

##### 3. PlantMP Multiplicity ($2$ catalog entities, $4$ records)
Two canonical accessions each map to exactly **2 physical source records** in candidate release `v0.3.0`:
1. `Q8VYA3` (`MFP:U:c588ee5660979c91`): `plantmp_order_62`, `plantmp_order_68`
2. `F4I9D5` (`MFP:U:d4311752b7fa0243`): `plantmp_order_87`, `plantmp_order_88`
- **Methodological Separation**:
  * **Observation**: Two accessions appear across two separate order entries in PlantMP.
  * **Hypothesis**: The entries may correspond to multiple functional assertions curated under different categories.
  * **Verified Conclusion**: Relational multiplicity is verified ($N=4$ records, $2$ entities). Claim-level variation remains unassessed.

---

## 6. Raw Data Dependency Cross-Check & Traceability

The audit evaluated raw file availability and recorded whole-file digests under `data/raw/`:

### 6.1 Automated Audit Cross-Check Bounds
The automated engine confirmed that all three raw dependencies exist on disk with non-zero size and registered their SHA-256 digests in `summary_rows` (metrics `40`–`42`):
- `data/raw/multitaskprotdb-ii/proteins.csv`: Present (1,324,061 bytes). Observed SHA-256: `84871fd9ae5c5785adc14047d8a318b8b09aeadbfb12d9a7dd5d66a062cf6482`.
- `data/raw/plantmp/PlantMP_all.csv`: Present (53,366 bytes). Observed SHA-256: `97ae53eccbbd3a9c2a1e9b3247db8bcc0b66de929bf4471b37187de5e3a494a9`.
- `data/raw/moonprot/artifact_index.csv`: Present (155,633 bytes). Observed SHA-256: `2e09e297df0dc070c315870e6858e435c67f755575049490a59f9d87b5776b7d`.

### 6.2 Independent Documentary Comparison Against Release Manifest
In addition to the automated checks, manual documentary comparison against [`releases/mfp-catalog-candidate-v0.3.0/MANIFEST.json`](../../releases/mfp-catalog-candidate-v0.3.0/MANIFEST.json) confirms exact byte-level correspondence:
- Multitask: `MANIFEST.json` key `inputs.raw_input_files.SRC_MULTITASKPROTDB_II.sha256_whole_file` declares `84871fd9ae5c5785adc14047d8a318b8b09aeadbfb12d9a7dd5d66a062cf6482` $\rightarrow$ **Exact Match**.
- PlantMP: `MANIFEST.json` key `inputs.raw_input_files.SRC_PLANTMP.sha256_whole_file` declares `97ae53eccbbd3a9c2a1e9b3247db8bcc0b66de929bf4471b37187de5e3a494a9` $\rightarrow$ **Exact Match**.
- MoonProt: `MANIFEST.json` key `inputs.moonprot_per_mpid_hashes.artifact_index_sha256_whole_file` declares `2e09e297df0dc070c315870e6858e435c67f755575049490a59f9d87b5776b7d` $\rightarrow$ **Exact Match**.

---

## 7. Verification Limits & Explicit Governance Boundaries

To preserve strict compliance with repository governance ([`AGENTS.md`](../../AGENTS.md) §1, §5), the following technical limitations are explicitly declared:

1. **No Biological Identity Verification**: Check 4 (`biological_identity_active_accession_status`) evaluated to `unassessed` ($0/1,508$, percentage `null`). No frozen external reference snapshot (e.g. UniProtKB release TSV) was authorized or supplied. The audit did **not** verify whether accessions are active, secondary, or deprecated.
2. **No QuickGO Aspect Enrichment**: Check 8 (`quickgo_pilot_coverage`) evaluated to `quickgo_coverage_unassessed_in_inventory` ($0/1,179$, percentage `null`). In adherence to [ADR-007](../../docs/decisions/ADR-007-v1-scope-descope-bibliographic-relations.md), external GO enrichment was descoped from the catalog baseline.
3. **No Biological Truth Certification**: The audit verifies relational integrity, row accounting, and syntax. It does **NOT** certify the biological validity of moonlighting claims or the truth of source annotations.
4. **Manifest Command Scope**: The output `manifest.json` records execution metadata (`candidate_id`, `git_commit`, `allow_missing_raw`, `formats`), but does not serialize the full command line arguments or input file paths. The exact execution string is maintained in the handoff record.
5. **Rejection of Unapproved Scientific Thresholds**: In [`specs/three-source-inventory-audit/spec.md`](../../specs/three-source-inventory-audit/spec.md) §3.2, an indicative 5% incident threshold was discussed. This threshold is **NOT** an approved repository rule and was not applied as an acceptance gate.

---

## 8. Conclusions, Governance Decisions & Candidate Next Increments

### 8.1 Observed Empirical Conclusions
The candidate release `v0.3.0` was evaluated against explicit structural and relational invariants:
1. **Foreign Key Referential Integrity**: Evaluated auxiliary tables exhibit **100% compliance** across all scoped relationships:
   - `source_records_protein_id_fk_conformance`: 1,508 / 1,508 (100.00%)
   - `identifiers_orphan_conformance`: 6,626 / 6,626 (100.00%)
   - `assertions_orphan_conformance`: 10,865 / 10,865 (100.00%)
   - `coverage_mpid_conformance`: 706 / 706 (100.00%)
2. **Row Accounting & Key Uniqueness**: Row conservation is completely satisfied ($2,962 / 2,962$ rows loaded and accounted for), with $2,962$ unique compound keys `(source_name, source_record_id)` and zero duplicate collisions.
3. **Curatorial Non-Conformances in Scoped Sources**:
   - 46 MoonProt records lack valid UniProtKB accessions (verbatim placeholder `"NA"`).
   - 15 MoonProt records carry entry name mnemonic or parenthesized label contamination.
   - 1 PlantMP record carries a dual accession string (`Q10712/Q42876`).
   - 68 records exhibit internal source multiplicity across 12 catalog entities.

### 8.2 Curatorial Questions Requiring Human Governance
1. **Perimeter Alignment for Release v0.3.0 vs Future v1.0**:
   - Candidate release `v0.3.0` contains 5 sources. Phase B of the roadmap focused exclusively on 3 sources.
   - *Decision Required*: Should future catalog releases formally separate candidate packaging into a 3-source core package vs a 5-source extended package, or should the audit engine be updated to support an explicit `--sources` perimeter argument?
2. **Resolution of Placeholder Accessions (`"NA"`)**:
   - The collapse of 46 distinct MoonProt records into pseudo-entity `MFP:U:3326c4b6cefa9550` demonstrates that placeholder strings must not be passed to entity hash resolution.
   - *Decision Required*: Formally adopt an entity resolution rule mapping missing accessions to unresolvable source-local entity IDs (`make_protein_id_fallback`) rather than hashing `"NA"`.
3. **Accession Syntax Treatment & Candidate Mapping**:
   - Fifteen records in MoonProt contain a candidate accession prefix followed by an organism mnemonic suffix or parenthesized entry name text.
   - One record in PlantMP contains two distinct accession tokens separated by a forward slash (`/`).
   - Candidate mapping proposals can be formulated, but biological identity must not be treated as resolved without independent curatorial and external database validation.
   - Zero transformations have been applied to verbatim candidate values.
   - *Decision Required*: Author an explicit curatorial mapping specification before altering or reinterpreting any raw accession values.

### 8.3 Possible Future Increments Pending Decision
The following engineering and curatorial improvements represent candidate future increments subject to explicit human review and authorization; no formal "Gate 5" is established in repository contracts:
- **Candidate Increment 1 (High Priority)**: Human review and sign-off on this narrative audit report (`REPORT-THREE-SOURCE-INVENTORY-AUDIT-001`).
- **Candidate Increment 2 (Medium Priority)**: Author an Architectural Decision Record (ADR) clarifying the entity resolution policy for records with unresolvable or missing accessions (`"NA"`), formally evaluating routing to `make_protein_id_fallback()`.
- **Candidate Increment 3 (Medium Priority)**: Extend the inventory auditor to accept configurable source perimeters (e.g. `--sources SRC_MOONPROT,SRC_MULTITASKPROTDB_II,SRC_PLANTMP` or `--all-sources`) to eliminate expected `out_of_scope_source` quarantine entries when evaluating candidate releases containing additional contractual sources.
- **Candidate Increment 4 (Low Priority / Deferred)**: Design an isolated curatorial cleaning specification for TrEMBL organism mnemonics and slash-separated dual accessions.
