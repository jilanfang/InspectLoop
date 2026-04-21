# Findings: Normal-First Defect Learning

## Core Thesis

For many real industrial defect inspection scenarios, requiring hundreds of labeled NG samples at project start is unrealistic. A more practical entry point is to learn the distribution of qualified products first, use anomaly detection to discover suspicious regions, and only train supervised defect detectors after verified NG samples have accumulated.

## Key Design Decisions

- Use normal-first anomaly detection as the cold-start stage.
- Keep YOLO/YOLO-seg as the known-defect learning stage, not the initial dependency.
- Treat the small OK/NG classifier as optional in early pilots and useful after enough ROI review data has been collected.
- Use `OK / NG / uncertain` instead of forcing every candidate into a binary decision.
- Never let anomaly heatmaps directly become YOLO labels without filtering or review.

## Research Support

- PatchCore supports one-class industrial anomaly detection using normal patch features and nearest-neighbor scoring.
- EfficientAD supports fast student-teacher anomaly detection suitable for latency-sensitive inspection.
- Two-stage defect frameworks support candidate localization plus secondary classification.
- Anomaly-to-classification work supports converting anomaly localization outputs into ROI-level defect classification workflows.

## Main Open Risk

Existing benchmark results do not guarantee performance in real industrial environments. Domain drift, unstable imaging, product batch variation, and ambiguous defect definitions are the real blockers.

