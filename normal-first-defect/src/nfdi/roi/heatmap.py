from __future__ import annotations

from collections import deque
from typing import Iterable


def heatmap_to_rois(
    heatmap: Iterable[Iterable[float]],
    *,
    threshold: float,
    min_area: int = 1,
) -> list[dict[str, object]]:
    grid = [[float(value) for value in row] for row in heatmap]
    if not grid or not grid[0]:
        return []

    height = len(grid)
    width = len(grid[0])
    visited = [[False for _ in range(width)] for _ in range(height)]
    rois: list[dict[str, object]] = []

    for y in range(height):
        for x in range(width):
            if visited[y][x] or grid[y][x] < threshold:
                continue
            component = _flood_fill(grid, visited, x, y, threshold)
            if len(component) < min_area:
                continue
            xs = [point[0] for point in component]
            ys = [point[1] for point in component]
            scores = [grid[point[1]][point[0]] for point in component]
            rois.append(
                {
                    "bbox_xyxy": [min(xs), min(ys), max(xs), max(ys)],
                    "area": len(component),
                    "score": max(scores),
                    "mean_score": sum(scores) / len(scores),
                }
            )

    return sorted(rois, key=lambda item: float(item["score"]), reverse=True)


def _flood_fill(
    grid: list[list[float]],
    visited: list[list[bool]],
    start_x: int,
    start_y: int,
    threshold: float,
) -> list[tuple[int, int]]:
    height = len(grid)
    width = len(grid[0])
    queue: deque[tuple[int, int]] = deque([(start_x, start_y)])
    visited[start_y][start_x] = True
    component: list[tuple[int, int]] = []

    while queue:
        x, y = queue.popleft()
        component.append((x, y))
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if nx < 0 or ny < 0 or nx >= width or ny >= height:
                continue
            if visited[ny][nx] or grid[ny][nx] < threshold:
                continue
            visited[ny][nx] = True
            queue.append((nx, ny))
    return component

