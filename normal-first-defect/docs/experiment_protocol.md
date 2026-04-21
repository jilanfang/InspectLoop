# Experiment Protocol

## Required Comparisons

1. Traditional YOLO few-shot.
2. PatchCore/EfficientAD OK-only.
3. PatchCore pseudo-labels followed by YOLO.
4. Human-accelerated ROI review.
5. Hard-negative iteration.

## Reporting

Every experiment writes:

- `metrics.json`
- candidate ROI JSONL
- review queue JSONL or CSV
- representative visual samples
- model/config version summary

## Primary Metrics

- `true_ng_recall_at_top_k`
- `ng_found_per_100_reviewed_roi`
- `human_time_per_image_seconds`
- `label_pollution_rate`
- `image_auroc`
- `pixel_auroc`
- `aupro`
- `map50`
- `recall`

