from __future__ import annotations

import random
from collections import defaultdict
from typing import Iterable


def split_ok_records(
    records: Iterable[dict[str, str]],
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> dict[str, list[dict[str, str]]]:
    """Split OK records into train/val/test while leaving non-OK records aside."""

    ok_records = [row for row in records if row.get("label_status") == "ok"]
    other_records = [row for row in records if row.get("label_status") != "ok"]
    rng = random.Random(seed)
    rng.shuffle(ok_records)

    train_end = int(len(ok_records) * train_ratio)
    val_end = train_end + int(len(ok_records) * val_ratio)
    return {
        "ok_train": ok_records[:train_end],
        "ok_val": ok_records[train_end:val_end],
        "ok_test": ok_records[val_end:],
        "non_ok": other_records,
    }


def group_by_product_station(records: Iterable[dict[str, str]]) -> dict[tuple[str, str], list[dict[str, str]]]:
    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in records:
        groups[(row.get("product", ""), row.get("station", ""))].append(row)
    return dict(groups)

