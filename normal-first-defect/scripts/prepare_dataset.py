#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from _bootstrap import add_src_to_path

add_src_to_path()

from nfdi.datasets.manifest import load_manifest
from nfdi.datasets.split import split_ok_records


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a customer manifest and create default splits.")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    rows = load_manifest(args.manifest)
    splits = split_ok_records(rows)
    payload = {key: [row["image_id"] for row in value] for key, value in splits.items()}
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
    print(f"validated_rows={len(rows)}")
    print(f"wrote={args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

