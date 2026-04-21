#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from _bootstrap import add_src_to_path

add_src_to_path()

from nfdi.roi.heatmap import heatmap_to_rois


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert anomaly heatmaps to ROI candidate JSONL.")
    parser.add_argument("--input", required=True, help="JSON list of objects with image_id and heatmap.")
    parser.add_argument("--output", required=True)
    parser.add_argument("--threshold", type=float, default=0.5)
    parser.add_argument("--min-area", type=int, default=1)
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as handle:
        predictions = json.load(handle)

    count = 0
    with open(args.output, "w", encoding="utf-8") as handle:
        for item in predictions:
            for index, roi in enumerate(heatmap_to_rois(item["heatmap"], threshold=args.threshold, min_area=args.min_area)):
                row = {
                    "roi_id": f"{item['image_id']}:{index}",
                    "image_id": item["image_id"],
                    "bbox_xyxy": roi["bbox_xyxy"],
                    "anomaly_score": roi["score"],
                    "roi_area": roi["area"],
                    "source": "anomaly_heatmap",
                }
                handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
                count += 1
    print(f"roi_candidates={count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

