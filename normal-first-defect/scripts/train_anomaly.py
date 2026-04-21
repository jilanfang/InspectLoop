#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from _bootstrap import add_src_to_path

add_src_to_path()

from nfdi.anomaly.runner import AnomalyRunConfig, describe_run, train_anomaly


def main() -> int:
    parser = argparse.ArgumentParser(description="Anomaly training entrypoint scaffold.")
    parser.add_argument("--model", choices=["patchcore", "efficientad"], default="patchcore")
    parser.add_argument("--dataset-root", required=True)
    parser.add_argument("--category", default=None)
    parser.add_argument("--output-dir", default="outputs/runs/anomaly")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()

    config = AnomalyRunConfig(
        model=args.model,
        dataset_root=Path(args.dataset_root),
        category=args.category,
        output_dir=Path(args.output_dir),
    )
    print(json.dumps(describe_run(config), indent=2, ensure_ascii=False))
    if args.execute:
        train_anomaly(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
