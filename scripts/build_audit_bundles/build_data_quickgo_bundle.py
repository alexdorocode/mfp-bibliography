#!/usr/bin/env python3
"""Build the data & QuickGO audit bundle under exports/audit-bundle-data-quickgo-<YYYY-MM-DD>/."""

from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import shutil
from pathlib import Path


def find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "pyproject.toml").is_file():
            return p
    raise RuntimeError(f"Could not locate pyproject.toml above {start}")


REPO_ROOT = find_repo_root(Path(__file__).resolve().parent)

EXP_CLASSIC = {"EXP", "IDA", "IPI", "IMP", "IGI", "IEP"}
EXP_HIGH = EXP_CLASSIC | {"HTP", "HDA", "HMP", "HGI", "HEP"}
RECOGNIZED_NON_EXP = {
    "ISS", "ISO", "ISA", "ISM", "IGC", "IBA", "IBD", "IKR", "IRD", "RCA",
    "TAS", "NAS", "IC", "IEA", "ND",
}

TASK4_FILES = [
    "data/curated/audit/three_source_quarantine_register.csv",
    "data/processed/three_source_normalized/manifest.json",
    "docs/reports/three-source-inventory-audit-report.md",
    "specs/three-source-quickgo-experiment/tasks.md",
    "docs/reports/quickgo_cohort_profiling_report.md",
    "docs/architecture/scientific-background.md",
    "docs/roadmap/core/experiment_definition.md",
    "docs/archive/proposals-2026-10-spanish/02_protocolo_cientifico_y_analisis.md",
    "docs/roadmap/core/experimental-master-proposal.md",
]

EXTRA_TARGETS = [
    "go_terms_universe.csv",
    "CBBIO/GO.py",
    "03-studies",
    "05-specs-handoff",
    "bibliography/README.md",
]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def classify_ev_prefix(ev_raw: str) -> str:
    s = ev_raw.strip()
    if not s or s.lower() == "null":
        return "UNASSESSED"
    prefix = s.split(":", 1)[0].strip().upper()
    if prefix in EXP_CLASSIC:
        return "EXP_CLASSIC"
    if prefix in EXP_HIGH:
        return "EXP_HIGH_HTP"
    if prefix in RECOGNIZED_NON_EXP:
        return "NON_EXPERIMENTAL"
    return "UNASSESSED"


def main() -> None:
    parser = argparse.ArgumentParser(description="Build data & QuickGO audit bundle.")
    parser.add_argument("--out", type=str, default=None, help="Output directory (overrides default exports/...).")
    parser.add_argument("--extra-root", action="append", default=[], help="Optional sibling repository root(s).")
    args = parser.parse_args()

    today_str = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    out_dir = Path(args.out).resolve() if args.out else (REPO_ROOT / "exports" / f"audit-bundle-data-quickgo-{today_str}")
    extra_roots = [Path(r).resolve() for r in args.extra_root]
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        bundle_label = str(out_dir.relative_to(REPO_ROOT))
    except ValueError:
        bundle_label = out_dir.name

    go_path = REPO_ROOT / "data/processed/three_source_normalized/three_source_go_annotations.csv"
    go_rows = list(csv.DictReader(go_path.open("r", encoding="utf-8")))

    sources = ["SRC_MOONPROT", "SRC_PLANTMP", "SRC_MULTITASKPROTDB_II"]
    t1_rows = []
    for src in sources:
        sub = [r for r in go_rows if r["source_id"] == src]
        prots = set(r["protein_id"] for r in sub if r["protein_id"])
        non_null_claim = sum(1 for r in sub if r["claim_id"].strip() and r["claim_id"].strip().lower() != "null")
        src_fields = collections.Counter(r["source_field"] for r in sub)
        aspects = collections.Counter((r["go_aspect"].strip() or "null") for r in sub)
        ev_prefixes = collections.Counter(
            (r["evidence_raw"].split(":", 1)[0].strip().upper() if r["evidence_raw"].strip() else "(null)")
            for r in sub
        )
        ev_classes = collections.Counter(classify_ev_prefix(r["evidence_raw"]) for r in sub)
        distinct_go = len(set(r["go_id"] for r in sub if r["go_id"]))
        t1_rows.append({
            "source_id": src,
            "rows": len(sub),
            "distinct_protein_id": len(prots),
            "pct_claim_id_non_null": f"{100.0 * non_null_claim / len(sub):.2f}" if sub else "0.00",
            "source_field_values": json.dumps(dict(sorted(src_fields.items()))),
            "go_aspect_dist": json.dumps(dict(sorted(aspects.items()))),
            "evidence_prefix_dist": json.dumps(dict(sorted(ev_prefixes.items()))),
            "evidence_spec_class": json.dumps(dict(sorted(ev_classes.items()))),
            "distinct_go_ids": distinct_go,
            "pct_obsolete_or_absent_obo": "no disponible (go-basic.obo absent del repo)",
        })

    with (out_dir / "go_annotations_summary.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(t1_rows[0].keys()))
        w.writeheader()
        w.writerows(t1_rows)

    claims_path = REPO_ROOT / "data/processed/three_source_normalized/three_source_claims.csv"
    f12_path = REPO_ROOT / "data/processed/three_source_normalized/three_source_f1_f2_view.csv"
    claims_rows = list(csv.DictReader(claims_path.open("r", encoding="utf-8")))
    f12_rows = list(csv.DictReader(f12_path.open("r", encoding="utf-8")))

    go_by_claim: dict[str, list[tuple[str, str]]] = collections.defaultdict(list)
    for r in go_rows:
        cid = r["claim_id"].strip()
        if cid and cid.lower() != "null":
            go_by_claim[cid].append((r["go_id"], r["go_aspect"].strip() or "null"))

    claims_by_src_prot: dict[tuple[str, str], list[dict[str, str]]] = collections.defaultdict(list)
    for c in claims_rows:
        pid = c["protein_id"].strip()
        if pid and pid.lower() != "null" and c["claim_id"] in go_by_claim:
            claims_by_src_prot[(c["source_id"], pid)].append(c)

    t2_rows = []
    for src in sources:
        prots_ge2 = 0
        intra_calculable = 0
        inter_only = 0
        role_pairs_detail = collections.Counter()
        all_pids = sorted({pid for (s, pid) in claims_by_src_prot if s == src})
        for pid in all_pids:
            clist = claims_by_src_prot[(src, pid)]
            if len(clist) < 2:
                continue
            prots_ge2 += 1
            if src == "SRC_MOONPROT":
                f1_aspects = {asp for c in clist if c["claim_role_raw"] == "Function 1" for _, asp in go_by_claim[c["claim_id"]] if asp in ("BP", "MF", "CC")}
                f2_aspects = {asp for c in clist if c["claim_role_raw"] == "Function 2" for _, asp in go_by_claim[c["claim_id"]] if asp in ("BP", "MF", "CC")}
                if f1_aspects & f2_aspects:
                    intra_calculable += 1
                elif f1_aspects and f2_aspects:
                    inter_only += 1
            else:
                can_roles = {"canonical", "Canonical_Function"}
                moon_roles = {"moonlighting", "Moonlighting_function"}
                a1 = {asp for c in clist if c["claim_role_raw"] in can_roles for _, asp in go_by_claim[c["claim_id"]] if asp in ("BP", "MF", "CC")}
                a2 = {asp for c in clist if c["claim_role_raw"] in moon_roles for _, asp in go_by_claim[c["claim_id"]] if asp in ("BP", "MF", "CC")}
                if a1 and a2:
                    role_pairs_detail["both_roles_have_go"] += 1
                    if a1 & a2:
                        intra_calculable += 1
                    else:
                        inter_only += 1
                else:
                    role_pairs_detail["single_role_only_go"] += 1
        t2_rows.append({
            "source_id": src,
            "proteins_ge2_claims_with_go": prots_ge2,
            "intra_aspect_calculable_proteins": intra_calculable,
            "inter_aspect_only_proteins": inter_only,
            "role_breakdown": json.dumps(dict(sorted(role_pairs_detail.items()))) if role_pairs_detail else "ordinal_F1_vs_F2",
        })

    with (out_dir / "f1_f2_go_calculability.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(t2_rows[0].keys()))
        w.writeheader()
        w.writerows(t2_rows)

    pos_path = REPO_ROOT / "analysis/positives_v1/positives_v1.csv"
    pos_accs = {r["accession"].strip().upper(): r for r in csv.DictReader(pos_path.open("r", encoding="utf-8"))}

    cov_path = REPO_ROOT / "data/processed/three_source_normalized/three_source_coverage.csv"
    mfp_prot_path = REPO_ROOT / "releases/mfp-catalog-candidate-v0.3.0/mfp_proteins.csv"
    pid_to_acc = {
        r["protein_id"]: r["canonical_uniprot_accession"].strip().upper()
        for r in csv.DictReader(mfp_prot_path.open("r", encoding="utf-8"))
    }
    ts_eligible_pids = {
        r["protein_id"]
        for r in csv.DictReader(cov_path.open("r", encoding="utf-8"))
        if r["coverage_status"] == "claims_extracted" and r["protein_id"].strip()
    }
    ts_accs = {pid_to_acc[pid]: pid for pid in ts_eligible_pids if pid in pid_to_acc}

    only_in_pos = sorted(set(pos_accs.keys()) - set(ts_accs.keys()))
    only_in_ts = sorted(set(ts_accs.keys()) - set(pos_accs.keys()))

    q_path = REPO_ROOT / "data/curated/audit/three_source_quarantine_register.csv"
    q_by_uid = {r["uniprot_id"].strip().upper(): r for r in csv.DictReader(q_path.open("r", encoding="utf-8")) if r["uniprot_id"].strip()}

    rec_rows = []
    for a in only_in_pos:
        if any(a in q_uid for q_uid in q_by_uid):
            cause = "sufix_reparat_o_nbsp_a_positives_v1 (quarantena_a_three_source)"
        elif a == "P0A7Y4":
            cause = "recuperada_de_FASTA_a_positives_v1 (quarantena_NA_a_three_source)"
        else:
            cause = "quarantena_o_altre_a_three_source"
        rec_rows.append({"side": "only_in_positives_v1", "accession": a, "sources": pos_accs[a]["source_ids"], "cause": cause})

    for a in only_in_ts:
        cause = "quarantena_o_no_resoluble" if a in ("Q10712/Q42876", "NA") else "altre"
        rec_rows.append({"side": "only_in_three_source", "accession": a, "sources": ts_accs[a], "cause": cause})

    with (out_dir / "reconciliation_positives_v1_vs_three_source.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["side", "accession", "sources", "cause"])
        w.writeheader()
        w.writerows(rec_rows)

    manifest_list = []
    for rel in TASK4_FILES:
        src_p = REPO_ROOT / rel
        flat = rel.replace("/", "__")
        shutil.copy2(src_p, out_dir / flat)
        manifest_list.append({
            "original_path": rel,
            "copied_filename": flat,
            "size_bytes": src_p.stat().st_size,
            "sha256": sha256_file(src_p),
        })
    (out_dir / "verbatim_manifest.json").write_text(json.dumps(manifest_list, indent=2), encoding="utf-8")

    inv_lines = [
        f"# Bundle Inventory (`{bundle_label}/inventory.md`)",
        "",
        "| Original Path | Copied Filename | Size (bytes) | SHA-256 |",
        "| --- | --- | ---: | --- |",
    ]
    for m in manifest_list:
        inv_lines.append(
            f"| `{m['original_path']}` | [{m['copied_filename']}]({m['copied_filename']}) | {m['size_bytes']} | `{m['sha256']}` |"
        )
    if extra_roots:
        inv_lines += ["", "## Extra Root Checks (`--extra-root`)", ""]
        for er in extra_roots:
            for t in EXTRA_TARGETS:
                ep = er / t
                if ep.is_file():
                    inv_lines.append(f"- `{ep}`: **trobat** ({ep.stat().st_size} B, SHA-256 `{sha256_file(ep)}`)")
                elif ep.exists():
                    inv_lines.append(f"- `{ep}`: **trobat (directori)**")
                else:
                    inv_lines.append(f"- `{ep}`: **no trobat**")
    (out_dir / "inventory.md").write_text("\n".join(inv_lines) + "\n", encoding="utf-8")

    gen_ts = dt.datetime.now(dt.timezone.utc).isoformat()
    rep = [
        f"# Data & Documentation Audit Report (`{bundle_label}/`)",
        f"Generated: {gen_ts}",
        "",
        "## 1. `three_source_go_annotations.csv` per Font (`go_annotations_summary.csv`)",
        "",
        f"- **Fitxer audiat**: `data/processed/three_source_normalized/three_source_go_annotations.csv` (**{len(go_rows)}** files).",
        "- **`go-basic.obo`**: **no disponible** al repositori (només existeix el fixture `tests/fixtures/test_go_aspect_enrichment/test_ontology.obo`); per tant `% obsolets/absents` és **no disponible**.",
        "",
        "| Font | Files | `protein_id` distints | `% claim_id` no nul | `go_id` distints | `go_aspect` | Classificació evidència |",
        "| --- | ---: | ---: | ---: | ---: | --- | --- |",
    ]
    for r in t1_rows:
        rep.append(
            f"| `{r['source_id']}` | {r['rows']} | {r['distinct_protein_id']} | {r['pct_claim_id_non_null']}% | "
            f"{r['distinct_go_ids']} | `{r['go_aspect_dist']}` | `{r['evidence_spec_class']}` |"
        )

    rep += [
        "",
        "## 2. Claims i Vista F1/F2: Parells Intra-Aspecte vs Inter-Aspecte (`f1_f2_go_calculability.csv`)",
        "",
        f"- **`three_source_f1_f2_view.csv`**: {len(f12_rows)} files.",
        "",
        "| Font | Proteïnes ≥2 claims amb GO | Intra-aspecte calculables | Només inter-aspecte | Desglossament de rols |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for r in t2_rows:
        rep.append(
            f"| `{r['source_id']}` | {r['proteins_ge2_claims_with_go']} | {r['intra_aspect_calculable_proteins']} | "
            f"{r['inter_aspect_only_proteins']} | `{r['role_breakdown']}` |"
        )

    rep += [
        "",
        "## 3. Reconciliació `positives_v1.csv` vs `three_source_normalized` (`reconciliation_positives_v1_vs_three_source.csv`)",
        "",
        f"- **`positives_v1.csv`**: **{len(pos_accs)}** accessions úniques.",
        f"- **`three_source_normalized` elegibles (`claims_extracted`)**: **{len(ts_accs)}** accessions úniques (esperades: 1.162).",
        f"- **Intersecció**: **{len(set(pos_accs) & set(ts_accs))}**.",
        f"- **Només a `positives_v1.csv`**: **{len(only_in_pos)}** (`{', '.join(only_in_pos)}`) — accessions recuperades a `positives_v1` mitjançant neteja de sufix `_ESPECIE`, parèntesis/NBSP o capçalera FASTA (`P0A7Y4`), mentre que a `three_source_normalized` consten en quarantena (`three_source_quarantine_register.csv`).",
        f"- **Només a `three_source_normalized`**: **{len(only_in_ts)}** (`{', '.join(only_in_ts)}`) — `Q10712/Q42876` (composta exclosa a `positives_v1`) i `NA` (entitat sintètica `NA` sense accessió vàlida).",
        "",
        "## 4. Còpies literals i SHA-256 (`verbatim_manifest.json`)",
        "",
        f"- Copiats **{len(manifest_list)}** fitxers literals amb SHA-256 verificat a `{bundle_label}/`.",
        "",
        "## 5. Resum del GATE-C (`quickgo_cohort_profiling_report.md` & `tasks.md`)",
        "",
        "- **Mida de la cohort (`quickgo_cohort_profiling_report.md` L15, L61–65)**: **1,162** accessions úniques (`1,014` `annotated_in_database` [87.26%], `133` `unlinked_in_database` [11.45%], `15` `zero_annotations_found` [1.29%]; `34,655` files físiques d'anotació, `4,943` GO terms).",
        "- **Distribució d'evidència al perfil (`quickgo_cohort_profiling_report.md` L107–115)**:",
        "  - `ALL`: **34,655** files (`1,014` proteïnes, `4,943` GO terms).",
        "  - `EXP_CLASSIC`: **16,357** files (`688` proteïnes, `3,225` GO terms).",
        "  - `EXP_HIGH`: **17,375** files (`697` proteïnes, `3,249` GO terms; `EXP_HIGH_HTP_ONLY`: `1,018` files, `292` proteïnes).",
        "- **Decisió Q6-B (`quickgo_cohort_profiling_report.md` L181–183, `tasks.md` L104–109)**: la taula `protein_go_term_annotation` de `MFP_QuickV1` no té columna `qualifier`, de manera que no es poden distingir anotacions negatives (`NOT`). La decisió `Q6-B` resta **PENDING** abans d'autoritzar `T07/GATE-C` (exportació acotada `T08`).",
        "",
    ]
    (out_dir / "REPORT.md").write_text("\n".join(rep), encoding="utf-8")
    print(f"Data & QuickGO bundle built at {out_dir}")


if __name__ == "__main__":
    main()
