from __future__ import annotations

from typing import Iterable


def review_acceleration_metrics(
    candidates: Iterable[dict[str, object]],
    ground_truth: Iterable[dict[str, object]],
    *,
    top_k: int,
    reviewed_count: int | None = None,
    review_minutes: float | None = None,
) -> dict[str, float]:
    candidate_rows = sorted((dict(row) for row in candidates), key=lambda row: int(row.get("rank", 10**9)))
    gt_rows = list(ground_truth)
    top_roi_ids = {str(row.get("roi_id")) for row in candidate_rows[:top_k]}
    matched_gt = [row for row in gt_rows if str(row.get("matched_roi_id")) in top_roi_ids]

    total_gt = len(gt_rows)
    recall = len(matched_gt) / total_gt if total_gt else 0.0
    reviewed = reviewed_count if reviewed_count is not None else len(candidate_rows[:top_k])
    ng_found_per_100 = (len(matched_gt) * 100.0 / reviewed) if reviewed else 0.0

    image_count = len({str(row.get("image_id")) for row in candidate_rows}) or 1
    human_time_seconds = (review_minutes * 60.0 / image_count) if review_minutes is not None else 0.0

    return {
        "true_ng_recall_at_top_k": recall,
        "ng_found_per_100_reviewed_roi": ng_found_per_100,
        "human_time_per_image_seconds": human_time_seconds,
        "reviewed_roi_count": float(reviewed),
        "true_ng_found": float(len(matched_gt)),
        "true_ng_total": float(total_gt),
    }


def label_pollution_rate(review_rows: Iterable[dict[str, object]]) -> float:
    rows = list(review_rows)
    if not rows:
        return 0.0
    polluted = [row for row in rows if row.get("review_result") in {"false_positive", "wrong_label"}]
    return len(polluted) / len(rows)
