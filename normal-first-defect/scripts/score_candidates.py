#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from _bootstrap import add_src_to_path

add_src_to_path()

from nfdi.ranking.score import rank_candidates


def main() -> int:
    parser = argparse.ArgumentParser(description="Score and rank ROI candidates for human review.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    ranked = rank_candidates(rows)
    with open(args.output, "w", encoding="utf-8") as handle:
        for row in ranked:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"ranked_candidates={len(ranked)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

