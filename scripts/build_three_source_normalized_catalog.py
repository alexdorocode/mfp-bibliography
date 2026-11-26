#!/usr/bin/env python3
"""Offline batch runner for MFP_ThreeSourceNormalized (ADR-009)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from mfp_bibliography.three_source_normalized_catalog import (
    build_three_source_normalized_catalog,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = REPO_ROOT / "data" / "processed" / "three_source_normalized"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build MFP_ThreeSourceNormalized catalog offline from frozen snapshots."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Isolated output directory (default: data/processed/three_source_normalized).",
    )
    parser.add_argument("--moonprot-limit", type=int, default=None)
    parser.add_argument("--multitask-limit", type=int, default=None)
    parser.add_argument("--plantmp-limit", type=int, default=None)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    manifest = build_three_source_normalized_catalog(
        repo_root=REPO_ROOT,
        output_dir=args.output_dir,
        moonprot_limit=args.moonprot_limit,
        multitask_limit=args.multitask_limit,
        plantmp_limit=args.plantmp_limit,
    )
    print(json.dumps(manifest["counts"], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
