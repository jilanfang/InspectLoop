from __future__ import annotations


def bbox_area(bbox_xyxy: list[float] | tuple[float, float, float, float]) -> float:
    x1, y1, x2, y2 = bbox_xyxy
    return max(0.0, x2 - x1 + 1) * max(0.0, y2 - y1 + 1)


def bbox_iou(a: list[float] | tuple[float, float, float, float], b: list[float] | tuple[float, float, float, float]) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1 = max(ax1, bx1)
    iy1 = max(ay1, by1)
    ix2 = min(ax2, bx2)
    iy2 = min(ay2, by2)
    intersection = bbox_area([ix1, iy1, ix2, iy2])
    if intersection == 0:
        return 0.0
    union = bbox_area(a) + bbox_area(b) - intersection
    return intersection / union if union else 0.0

