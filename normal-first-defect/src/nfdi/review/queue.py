from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable


DEFAULT_REVIEW_FIELDS = (
    "rank",
    "roi_id",
    "image_id",
    "bbox_xyxy",
    "risk_score",
    "anomaly_score",
    "yolo_confidence",
    "novelty_score",
    "known_fp_similarity",
    "review_status",
    "review_result",
)


def write_review_queue(candidates: Iterable[dict[str, object]], output_path: str | Path) -> None:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = sorted((dict(item) for item in candidates), key=lambda row: float(row.get("risk_score", 0.0)), reverse=True)
    for rank, row in enumerate(rows, start=1):
        row.setdefault("rank", rank)
        row.setdefault("review_status", "pending")
        row.setdefault("review_result", "")

    if output.suffix == ".csv":
        _write_csv(rows, output)
    else:
        _write_jsonl(rows, output)


def _write_jsonl(rows: list[dict[str, object]], output: Path) -> None:
    with output.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def _write_csv(rows: list[dict[str, object]], output: Path) -> None:
    fieldnames = list(DEFAULT_REVIEW_FIELDS)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

