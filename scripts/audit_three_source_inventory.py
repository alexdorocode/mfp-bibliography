#!/usr/bin/env python3
"""CLI runner for the Three-Source Catalog Inventory and Biological Identity Audit.

Performs offline audit of candidate release v0.3.0 tables against SPEC-THREE-SOURCE-INVENTORY-AUDIT-001.

Usage:
    poetry run python scripts/audit_three_source_inventory.py \\
        --candidate-dir releases/mfp-catalog-candidate-v0.3.0 \\
        --output-dir data/curated/audit \\
        --schemas-dir data/curated/schemas \\
        --allow-missing-raw
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from mfp_bibliography.three_source_auditor import (
    AuditOperationalError,
    audit_three_source_inventory,
    publish_audit_tables,
)


def get_git_commit_head(repo_root: Path) -> str:
    """Retrieve current Git commit HEAD hash if available."""
    try:
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            check=True,
        )
        return res.stdout.strip()
    except Exception:
        return "untracked_or_git_unavailable"


def parse_arguments(argv: list[str]) -> argparse.Namespace:
    """Parse command line arguments for the inventory audit runner."""
    parser = argparse.ArgumentParser(
        description="Audit three-source catalog candidate inventory, referential integrity, and biological identity offline."
    )
    parser.add_argument(
        "--candidate-dir",
        "--release-dir",
        dest="candidate_dir",
        type=Path,
        required=True,
        help="Path to directory containing candidate release CSV tables (e.g. releases/mfp-catalog-candidate-v0.3.0).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        required=True,
        help="Destination directory for audit output tables (e.g. data/curated/audit). Must NOT exist prior to run.",
    )
    parser.add_argument(
        "--schemas-dir",
        type=Path,
        default=Path("data/curated/schemas"),
        help="Directory containing validation JSON schemas (default: data/curated/schemas).",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=None,
        help="Repository root directory (inferred automatically if omitted).",
    )
    parser.add_argument(
        "--raw-dir",
        "--raw-data-dir",
        dest="raw_data_dir",
        type=Path,
        default=None,
        help="Directory containing frozen raw source artifacts (default: <repo-root>/data/raw).",
    )
    parser.add_argument(
        "--allow-missing-raw",
        action="store_true",
        default=False,
        help="Permit partial verification on clean clones where untracked MoonProt raw artifacts are absent.",
    )
    parser.add_argument(
        "--quickgo-pilot-file",
        type=Path,
        default=None,
        help="Optional path to QuickGO pilot annotations TSV snapshot.",
    )
    parser.add_argument(
        "--format",
        choices=["csv", "json", "both"],
        default="both",
        help="Output formats to produce (default: both).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Execute audit CLI workflow with atomic staging, schema pre-validation, and destination guards."""
    if argv is None:
        argv = sys.argv[1:]

    args = parse_arguments(argv)

    candidate_dir = args.candidate_dir.resolve()
    output_dir = args.output_dir.resolve()
    schemas_dir = args.schemas_dir.resolve()
    repo_root = args.repo_root.resolve() if args.repo_root else candidate_dir.parents[1]
    raw_data_dir = args.raw_data_dir.resolve() if args.raw_data_dir else (repo_root / "data" / "raw")
    quickgo_file = args.quickgo_pilot_file.resolve() if args.quickgo_pilot_file else None

    # Spec §5.5 Rule 1: Target Directory Non-Existence Check
    if output_dir.exists():
        sys.stderr.write(
            f"ERROR: Destination path specified in --output-dir already exists: {output_dir}. "
            "Overwriting existing directories is prohibited; execution requires a new destination.\n"
        )
        return 2

    # Prevent output directory inside or equal to candidate release directory
    if output_dir == candidate_dir or candidate_dir in output_dir.parents:
        sys.stderr.write(
            f"ERROR: Output directory cannot be inside or identical to candidate release directory: {output_dir}\n"
        )
        return 2

    # Validate input candidate directory existence
    if not candidate_dir.exists() or not candidate_dir.is_dir():
        sys.stderr.write(f"ERROR: Candidate directory does not exist or is not a directory: {candidate_dir}\n")
        return 2

    # Ensure schema directory exists
    if not schemas_dir.exists() or not schemas_dir.is_dir():
        sys.stderr.write(f"ERROR: Schemas directory does not exist: {schemas_dir}\n")
        return 2

    print("=== Starting Three-Source Inventory Audit ===")
    print(f"Candidate directory : {candidate_dir}")
    print(f"Output directory    : {output_dir}")
    print(f"Schemas directory   : {schemas_dir}")
    print(f"Allow missing raw   : {args.allow_missing_raw}")

    formats = ("csv", "json") if args.format == "both" else (args.format,)

    try:
        report = audit_three_source_inventory(
            candidate_release_dir=candidate_dir,
            repo_root=repo_root,
            raw_data_dir=raw_data_dir,
            allow_missing_raw=args.allow_missing_raw,
            quickgo_pilot_file=quickgo_file,
        )
    except AuditOperationalError as op_err:
        sys.stderr.write(f"ERROR: Operational failure during audit: {op_err}\n")
        return 2
    except Exception as exc:
        sys.stderr.write(f"FATAL: Unexpected operational error during audit execution: {exc}\n")
        return 3

    print("Audit execution completed:")
    print(f"  - Execution status       : {report.execution_status}")
    print(f"  - Verification coverage  : {report.verification_coverage}")
    print(f"  - Integrity conformance  : {report.integrity_conformance}")
    print(f"  - Summary metrics count  : {len(report.summary_rows)}")
    print(f"  - Quarantine findings    : {len(report.quarantine_rows)}")

    # Pre-publication schema validation, atomic staging, and publication
    git_head = get_git_commit_head(repo_root)
    manifest_metadata = {
        "candidate_id": candidate_dir.name,
        "git_commit": git_head,
        "allow_missing_raw": args.allow_missing_raw,
        "formats": list(formats),
    }

    try:
        publish_audit_tables(
            report=report,
            output_dir=output_dir,
            schemas_dir=schemas_dir,
            formats=formats,
            manifest_metadata=manifest_metadata,
        )
    except AuditOperationalError as op_err:
        sys.stderr.write(f"ERROR: Publishing rejected: {op_err}\n")
        return 2
    except Exception as exc:
        sys.stderr.write(f"FATAL: Pre-publication validation or atomic promotion failed: {exc}\n")
        return 4

    print(f"Published audit tables and manifest.json to {output_dir}")
    print("=== Three-Source Inventory Audit Finished Successfully ===")

    # Non-zero exit code 1 if integrity violations were detected
    if report.integrity_conformance == "non_conforming_integrity_violation":
        print("WARNING: Audit completed with integrity violations recorded in quarantine register.")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
