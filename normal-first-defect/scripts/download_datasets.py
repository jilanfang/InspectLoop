#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from _bootstrap import add_src_to_path

add_src_to_path()


DATASETS = {
    "mvtec_ad": "Use Anomalib MVTecAD datamodule for automatic preparation when anomalib is installed.",
    "mvtec_loco_ad": "Manual official download recommended; verify license.",
    "kolektor_sdd2": "Manual official download recommended; convert to YOLO/anomaly formats.",
    "visa": "Optional manual download; verify license.",
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Plan or trigger public dataset preparation.")
    parser.add_argument("--dataset", choices=sorted(DATASETS), required=True)
    parser.add_argument("--root", default="data/raw/public")
    parser.add_argument("--execute", action="store_true", help="Attempt automatic preparation where supported.")
    args = parser.parse_args()

    root = Path(args.root)
    root.mkdir(parents=True, exist_ok=True)
    print(f"dataset={args.dataset}")
    print(f"root={root}")
    print(DATASETS[args.dataset])

    if args.execute and args.dataset == "mvtec_ad":
        from anomalib.data import MVTecAD  # type: ignore

        MVTecAD(root=root / "MVTecAD", category="bottle")
        print("Initialized Anomalib MVTecAD datamodule for category=bottle.")
    elif args.execute:
        raise SystemExit(f"automatic download is not implemented for {args.dataset}; use official source.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

