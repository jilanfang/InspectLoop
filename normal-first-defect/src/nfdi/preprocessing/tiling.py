from __future__ import annotations


def generate_tiles(width: int, height: int, tile_size: int, overlap: int = 0) -> list[dict[str, int]]:
    if width <= 0 or height <= 0 or tile_size <= 0:
        raise ValueError("width, height, and tile_size must be positive")
    if overlap < 0 or overlap >= tile_size:
        raise ValueError("overlap must be >= 0 and smaller than tile_size")

    stride = tile_size - overlap
    tiles: list[dict[str, int]] = []
    y = 0
    while y < height:
        x = 0
        y2 = min(y + tile_size, height)
        y1 = max(0, y2 - tile_size)
        while x < width:
            x2 = min(x + tile_size, width)
            x1 = max(0, x2 - tile_size)
            tile = {"x1": x1, "y1": y1, "x2": x2, "y2": y2}
            if tile not in tiles:
                tiles.append(tile)
            if x + tile_size >= width:
                break
            x += stride
        if y + tile_size >= height:
            break
        y += stride
    return tiles

