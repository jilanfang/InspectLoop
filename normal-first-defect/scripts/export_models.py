#!/usr/bin/env python3
from __future__ import annotations

import argparse

from _bootstrap import add_src_to_path

add_src_to_path()

from nfdi.export.models import export_yolo_model, yolo_export_command


def main() -> int:
    parser = argparse.ArgumentParser(description="Build model export commands for deployment.")
    parser.add_argument("--model", required=True)
    parser.add_argument("--format", default="onnx", choices=["onnx", "openvino", "engine"])
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    print(" ".join(yolo_export_command(args.model, args.format)))
    if args.execute:
        export_yolo_model(args.model, args.format)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
