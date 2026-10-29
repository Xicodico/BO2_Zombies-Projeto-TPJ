"""Spatial hash grid (broad phase): only test collisions between nearby objects."""
from collections import defaultdict


class SpatialHash:
    def __init__(self, cell_size=64):
        self.cell = cell_size
        self.buckets = defaultdict(list)

    def clear(self):
        self.buckets.clear()

    def insert(self, obj):
        key = (int(obj.pos.x // self.cell), int(obj.pos.y // self.cell))
        self.buckets[key].append(obj)

    def query(self, pos, radius):
        c = self.cell
        x0, x1 = int((pos.x - radius) // c), int((pos.x + radius) // c)
        y0, y1 = int((pos.y - radius) // c), int((pos.y + radius) // c)
        for cy in range(y0, y1 + 1):
            for cx in range(x0, x1 + 1):
                yield from self.buckets.get((cx, cy), ())
