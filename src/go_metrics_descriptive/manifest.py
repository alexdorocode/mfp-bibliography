"""External and pinned input manifest verification for MFP_GoMetricsDescriptive."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

_SHA256_HEX_RE = re.compile(r"^[0-9a-f]{64}$")
_REQUIRED_TOP_KEYS = (
    "manifest_version",
    "increment",
    "external_inputs",
    "pinned_repository_inputs",
    "pinned_enrichment_inputs",
)
_INPUT_SECTIONS = (
    "external_inputs",
    "pinned_repository_inputs",
    "pinned_enrichment_inputs",
)


class ManifestError(ValueError):
    """Raised when a manifest file is malformed or fails schema validation."""


class ManifestVerificationError(RuntimeError):
    """Raised when one or more manifest entries fail existence, size, or hash checks."""


def compute_file_digest(path: Path, chunk_size: int = 1024 * 1024) -> tuple[int, str]:
    """Return ``(size_bytes, sha256_hex)`` for ``path`` using bounded-memory streaming."""
    hasher = hashlib.sha256()
    total_bytes = 0
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(chunk_size)
            if not chunk:
                break
            total_bytes += len(chunk)
            hasher.update(chunk)
    return total_bytes, hasher.hexdigest()


def serialize_canonical_json(payload: Any) -> str:
    """Serialize ``payload`` deterministically with sorted keys and a trailing newline."""
    return json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=True) + "\n"


def _validate_entry(entry: Any, section: str) -> dict[str, Any]:
    if not isinstance(entry, dict):
        raise ManifestError(f"Entry in '{section}' must be a JSON object.")
    entry_id = entry.get("id")
    if not isinstance(entry_id, str) or not entry_id.strip():
        raise ManifestError(f"Entry in '{section}' missing non-empty string 'id'.")

    rel_path = entry.get("path") if "path" in entry else entry.get("default_local_path")
    if not isinstance(rel_path, str) or not rel_path.strip():
        raise ManifestError(
            f"Entry '{entry_id}' in '{section}' missing 'path' or 'default_local_path'."
        )

    sha256 = entry.get("sha256")
    if not isinstance(sha256, str) or not _SHA256_HEX_RE.match(sha256):
        raise ManifestError(f"Invalid sha256 for entry '{entry_id}' in '{section}'.")

    if "size_bytes" in entry:
        size_bytes = entry["size_bytes"]
        if not isinstance(size_bytes, int) or isinstance(size_bytes, bool) or size_bytes < 0:
            raise ManifestError(f"Invalid size_bytes for entry '{entry_id}' in '{section}'.")

    normalized = dict(entry)
    normalized["section"] = section
    normalized["relative_path"] = rel_path
    return normalized


def load_manifest(manifest_path: Path) -> tuple[dict[str, Any], str]:
    """Load, validate, and hash an external-inputs manifest JSON file."""
    try:
        raw_bytes = manifest_path.read_bytes()
    except OSError as exc:
        raise ManifestError(f"Unable to read manifest '{manifest_path}': {exc}") from exc

    manifest_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    try:
        data = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ManifestError(f"Invalid JSON in manifest '{manifest_path}': {exc}") from exc

    if not isinstance(data, dict):
        raise ManifestError("Manifest root must be a JSON object.")

    for key in _REQUIRED_TOP_KEYS:
        if key not in data:
            raise ManifestError(f"Missing required manifest field: '{key}'.")

    seen_ids: set[str] = set()
    validated_entries: list[dict[str, Any]] = []
    for section in _INPUT_SECTIONS:
        items = data.get(section)
        if not isinstance(items, list):
            raise ManifestError(f"Manifest section '{section}' must be a list.")
        for item in items:
            normalized = _validate_entry(item, section)
            entry_id = normalized["id"]
            if entry_id in seen_ids:
                raise ManifestError(f"Duplicate entry id '{entry_id}' in manifest.")
            seen_ids.add(entry_id)
            validated_entries.append(normalized)

    validated_entries.sort(key=lambda e: e["id"])
    parsed = {
        "manifest_version": data["manifest_version"],
        "increment": data["increment"],
        "governing_adr": data.get("governing_adr"),
        "entries": validated_entries,
    }
    return parsed, manifest_sha256


def _verify_single_entry(entry: dict[str, Any], repo_root: Path) -> dict[str, Any]:
    target = (repo_root / entry["relative_path"]).resolve()
    result: dict[str, Any] = {
        "id": entry["id"],
        "section": entry["section"],
        "relative_path": entry["relative_path"],
        "expected_sha256": entry["sha256"],
        "expected_size_bytes": entry.get("size_bytes"),
    }
    if not target.is_file():
        result["actual_size_bytes"] = None
        result["actual_sha256"] = None
        result["status"] = "missing_file"
        return result

    actual_size, actual_sha256 = compute_file_digest(target)
    result["actual_size_bytes"] = actual_size
    result["actual_sha256"] = actual_sha256

    expected_size = entry.get("size_bytes")
    if expected_size is not None and actual_size != expected_size:
        result["status"] = "size_mismatch"
    elif actual_sha256 != entry["sha256"]:
        result["status"] = "sha256_mismatch"
    else:
        result["status"] = "ok"
    return result


def verify_manifest(
    manifest_path: Path,
    repo_root: Path | None = None,
    raise_on_error: bool = True,
) -> dict[str, Any]:
    """Verify all entries declared in ``manifest_path`` against files on disk."""
    resolved_manifest = manifest_path.resolve()
    root = repo_root.resolve() if repo_root is not None else resolved_manifest.parents[2]
    parsed, manifest_sha256 = load_manifest(resolved_manifest)

    verified = [_verify_single_entry(entry, root) for entry in parsed["entries"]]
    verified.sort(key=lambda item: item["id"])
    errors = [item for item in verified if item["status"] != "ok"]

    report: dict[str, Any] = {
        "manifest_version": parsed["manifest_version"],
        "increment": parsed["increment"],
        "manifest_sha256": manifest_sha256,
        "ok": len(errors) == 0,
        "error_count": len(errors),
        "entries": verified,
    }
    if errors and raise_on_error:
        summary = ", ".join(f"{e['id']}:{e['status']}" for e in errors)
        raise ManifestVerificationError(f"Manifest verification failed ({summary}).")
    return report


def build_run_manifest_record(
    verification_report: dict[str, Any],
    statistical_seed: int,
    prng: str,
    pythonhashseed: str | None = None,
) -> dict[str, Any]:
    """Build a deterministic run-manifest header referencing the verified input manifest."""
    if not verification_report.get("ok", False):
        raise ManifestVerificationError("Cannot build run manifest from failed verification.")
    return {
        "increment": verification_report["increment"],
        "external_inputs_manifest_sha256": verification_report["manifest_sha256"],
        "verified_input_count": len(verification_report["entries"]),
        "verified_inputs": [
            {
                "id": entry["id"],
                "section": entry["section"],
                "sha256": entry["actual_sha256"],
                "size_bytes": entry["actual_size_bytes"],
            }
            for entry in sorted(verification_report["entries"], key=lambda e: e["id"])
        ],
        "statistical_seed": statistical_seed,
        "prng": prng,
        "pythonhashseed": pythonhashseed,
    }
