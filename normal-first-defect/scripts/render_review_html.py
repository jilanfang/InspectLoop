#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from _bootstrap import add_src_to_path

add_src_to_path()

from nfdi.review.html import render_review_html


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a static HTML review queue.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    render_review_html(rows, args.output)
    print(f"wrote={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

