#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from _bootstrap import add_src_to_path

add_src_to_path()

from nfdi.yolo.runner import YoloRunConfig, build_train_command, train_yolo


def main() -> int:
    parser = argparse.ArgumentParser(description="YOLO training command builder.")
    parser.add_argument("--task", choices=["detect", "segment", "classify"], default="detect")
    parser.add_argument("--model", default="yolo26n.pt")
    parser.add_argument("--data-yaml", required=True)
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--output-dir", default="outputs/runs/yolo")
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()

    config = YoloRunConfig(
        task=args.task,
        model=args.model,
        data_yaml=Path(args.data_yaml),
        epochs=args.epochs,
        imgsz=args.imgsz,
        output_dir=Path(args.output_dir),
    )
    command = build_train_command(config)
    print(" ".join(command))
    if args.execute:
        train_yolo(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
