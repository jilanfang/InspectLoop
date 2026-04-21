from __future__ import annotations


def binary_auroc(labels: list[int], scores: list[float]) -> float:
    """Compute AUROC for binary labels without external dependencies."""

    if len(labels) != len(scores):
        raise ValueError("labels and scores must have the same length")
    positives = sum(1 for label in labels if label == 1)
    negatives = sum(1 for label in labels if label == 0)
    if positives == 0 or negatives == 0:
        return 0.0

    pairs = sorted(zip(scores, labels), key=lambda item: item[0])
    rank_sum = 0.0
    for rank, (_, label) in enumerate(pairs, start=1):
        if label == 1:
            rank_sum += rank
    return (rank_sum - positives * (positives + 1) / 2.0) / (positives * negatives)


def pixel_auroc(label_maps: list[list[list[int]]], score_maps: list[list[list[float]]]) -> float:
    labels: list[int] = []
    scores: list[float] = []
    for label_map, score_map in zip(label_maps, score_maps):
        for label_row, score_row in zip(label_map, score_map):
            for label, score in zip(label_row, score_row):
                labels.append(int(label))
                scores.append(float(score))
    return binary_auroc(labels, scores)

