from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable


REQUIRED_FIELDS = (
    "image_id",
    "path",
    "label_status",
    "product",
    "line",
    "station",
    "batch",
    "capture_time",
    "source",
    "review_status",
)

VALID_LABEL_STATUSES = {"ok", "ng", "unknown", "uncertain"}


class ManifestError(ValueError):
    """Raised when a customer dataset manifest is invalid."""


def load_manifest(path: str | Path) -> list[dict[str, str]]:
    manifest_path = Path(path)
    with manifest_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        _validate_fields(reader.fieldnames or [])
        rows = [normalize_record(row) for row in reader]

    if not rows:
        raise ManifestError(f"manifest has no rows: {manifest_path}")
    return rows


def normalize_record(row: dict[str, str]) -> dict[str, str]:
    normalized = {key: (row.get(key) or "").strip() for key in REQUIRED_FIELDS}
    if normalized["label_status"] not in VALID_LABEL_STATUSES:
        raise ManifestError(
            f"invalid label_status {normalized['label_status']!r}; "
            f"expected one of {sorted(VALID_LABEL_STATUSES)}"
        )
    if not normalized["image_id"]:
        raise ManifestError("image_id must not be empty")
    if not normalized["path"]:
        raise ManifestError(f"path must not be empty for image_id={normalized['image_id']}")
    return normalized


def write_manifest(rows: Iterable[dict[str, str]], path: str | Path) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(REQUIRED_FIELDS))
        writer.writeheader()
        for row in rows:
            writer.writerow(normalize_record(row))


def _validate_fields(fieldnames: list[str]) -> None:
    missing = [field for field in REQUIRED_FIELDS if field not in fieldnames]
    if missing:
        raise ManifestError(f"manifest missing required fields: {', '.join(missing)}")

