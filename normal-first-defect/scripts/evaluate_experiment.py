#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from _bootstrap import add_src_to_path

add_src_to_path()

from nfdi.metrics.review import review_acceleration_metrics


def _load_jsonl(path: str) -> list[dict[str, object]]:
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate human-accelerated review metrics.")
    parser.add_argument("--candidates", required=True)
    parser.add_argument("--ground-truth", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--review-minutes", type=float, default=None)
    args = parser.parse_args()

    candidates = _load_jsonl(args.candidates)
    ground_truth = _load_jsonl(args.ground_truth)
    metrics = review_acceleration_metrics(
        candidates,
        ground_truth,
        top_k=args.top_k,
        reviewed_count=min(args.top_k, len(candidates)),
        review_minutes=args.review_minutes,
    )
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(metrics, handle, indent=2, ensure_ascii=False, sort_keys=True)
    print(json.dumps(metrics, indent=2, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

