from __future__ import annotations

from typing import Iterable


DEFAULT_WEIGHTS = {
    "anomaly_score": 1.0,
    "yolo_confidence": 1.0,
    "novelty_score": 1.0,
    "location_risk": 0.5,
    "known_fp_similarity": -1.0,
}


def score_candidate(candidate: dict[str, object], weights: dict[str, float] | None = None) -> float:
    active_weights = DEFAULT_WEIGHTS | (weights or {})
    score = 0.0
    for key, weight in active_weights.items():
        score += float(candidate.get(key, 0.0) or 0.0) * weight
    return round(score, 12)


def rank_candidates(
    candidates: Iterable[dict[str, object]],
    *,
    weights: dict[str, float] | None = None,
) -> list[dict[str, object]]:
    scored: list[dict[str, object]] = []
    for index, candidate in enumerate(candidates):
        row = dict(candidate)
        row["risk_score"] = score_candidate(row, weights)
        row["_input_index"] = index
        scored.append(row)

    ranked = sorted(scored, key=lambda item: (-float(item["risk_score"]), int(item["_input_index"])))
    for rank, item in enumerate(ranked, start=1):
        item["rank"] = rank
        item.pop("_input_index", None)
    return ranked
