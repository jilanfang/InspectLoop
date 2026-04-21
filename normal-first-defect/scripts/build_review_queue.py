#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from _bootstrap import add_src_to_path

add_src_to_path()

from nfdi.review.queue import write_review_queue


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a review queue JSONL/CSV from ranked candidates.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--top-k", type=int, default=0, help="0 keeps all candidates.")
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    rows = rows[: args.top_k] if args.top_k else rows
    write_review_queue(rows, args.output)
    print(f"review_queue_rows={len(rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

