from __future__ import annotations

from math import sqrt
from typing import Iterable


def assess_image_array(
    image: Iterable[Iterable[float]],
    *,
    overexposed_mean: float = 245.0,
    underexposed_mean: float = 10.0,
    low_contrast_std: float = 2.0,
) -> dict[str, object]:
    """Return basic quality stats for a grayscale-like image array.

    The function intentionally accepts nested Python lists so the project can run
    its core tests without NumPy/OpenCV installed.
    """

    values = [float(pixel) for row in image for pixel in row]
    if not values:
        return {"ok": False, "issues": ["empty_image"], "mean": 0.0, "std": 0.0}

    mean = sum(values) / len(values)
    variance = sum((value - mean) ** 2 for value in values) / len(values)
    std = sqrt(variance)

    issues: list[str] = []
    if mean >= overexposed_mean:
        issues.append("overexposed")
    if mean <= underexposed_mean:
        issues.append("underexposed")
    if std <= low_contrast_std:
        issues.append("low_contrast")

    return {"ok": not issues, "issues": issues, "mean": mean, "std": std}

