from __future__ import annotations

from nfdi.roi.geometry import bbox_iou


def precision_recall(tp: int, fp: int, fn: int) -> dict[str, float]:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {"precision": precision, "recall": recall}


def average_precision_at_iou(
    predictions: list[dict[str, object]],
    ground_truth: list[dict[str, object]],
    *,
    iou_threshold: float = 0.5,
) -> dict[str, float]:
    """Compute a compact AP-style score for a single class.

    This is not a replacement for pycocotools. It is a lightweight scaffold
    metric for early POC checks when optional COCO tooling is unavailable.
    """

    sorted_predictions = sorted(predictions, key=lambda row: float(row.get("score", 0.0)), reverse=True)
    matched_gt: set[int] = set()
    tp = 0
    fp = 0
    precisions: list[float] = []
    recalls: list[float] = []

    for prediction in sorted_predictions:
        pred_box = prediction.get("bbox_xyxy")
        best_iou = 0.0
        best_index = -1
        for index, gt in enumerate(ground_truth):
            if index in matched_gt:
                continue
            gt_box = gt.get("bbox_xyxy")
            if not isinstance(pred_box, list) or not isinstance(gt_box, list):
                continue
            iou = bbox_iou(pred_box, gt_box)
            if iou > best_iou:
                best_iou = iou
                best_index = index
        if best_iou >= iou_threshold and best_index >= 0:
            matched_gt.add(best_index)
            tp += 1
        else:
            fp += 1
        pr = precision_recall(tp, fp, len(ground_truth) - tp)
        precisions.append(pr["precision"])
        recalls.append(pr["recall"])

    ap = _step_average_precision(precisions, recalls)
    final = precision_recall(tp, fp, len(ground_truth) - tp)
    return {"ap": ap, "precision": final["precision"], "recall": final["recall"]}


def _step_average_precision(precisions: list[float], recalls: list[float]) -> float:
    if not precisions:
        return 0.0
    previous_recall = 0.0
    area = 0.0
    for precision, recall in zip(precisions, recalls):
        area += max(0.0, recall - previous_recall) * precision
        previous_recall = recall
    return area
