"""Flow field pathfinding.

Instead of running A* for every zombie, we run one Dijkstra search outward
from all players. Every tile then stores its distance to the nearest player,
and a zombie just walks to the neighbouring tile with the smallest distance.
Cost is the same for 1 or 100 zombies.
"""
import heapq
import math

from pygame.math import Vector2

from .tilemap import ZOMBIE, tile_centre, tile_of

INF = math.inf
_DIRS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
         (1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)),
         (-1, 1, math.sqrt(2)), (-1, -1, math.sqrt(2))]


class FlowField:
    def __init__(self, tilemap, mover=ZOMBIE):
        self.map = tilemap
        self.mover = mover
        self.w, self.h = tilemap.width, tilemap.height
        self.dist = [INF] * (self.w * self.h)
        self._targets = None
        self.rebuild_graph()

    def _walkable(self, tx, ty):
        return not self.map.blocks(tx, ty, self.mover)

    def _can_step(self, x, y, dx, dy):
        if not self._walkable(x + dx, y + dy):
            return False
        # No cutting corners diagonally past a wall.
        if dx and dy and not (self._walkable(x + dx, y) and self._walkable(x, y + dy)):
            return False
        return True

    def rebuild_graph(self):
        """Precompute each tile's neighbours. Call again if the map changes
        (e.g. a door is bought in step 2)."""
        w, h = self.w, self.h
        self.neighbours = [[] for _ in range(w * h)]
        for y in range(h):
            for x in range(w):
                if not self._walkable(x, y):
                    continue
                self.neighbours[y * w + x] = [((y + dy) * w + x + dx, cost)
                                              for dx, dy, cost in _DIRS
                                              if self._can_step(x, y, dx, dy)]
        self._targets = None

    def update(self, target_positions):
        """Recompute only if the set of target tiles changed."""
        targets = frozenset(tile_of(p) for p in target_positions)
        if targets == self._targets:
            return False
        self._targets = targets
        w, h = self.w, self.h
        dist = [INF] * (w * h)
        heap = []
        for (tx, ty) in targets:
            if 0 <= tx < w and 0 <= ty < h:
                dist[ty * w + tx] = 0.0
                heap.append((0.0, ty * w + tx))
        heapq.heapify(heap)
        neighbours = self.neighbours
        push, pop = heapq.heappush, heapq.heappop
        while heap:
            d, i = pop(heap)
            if d > dist[i]:
                continue
            for j, cost in neighbours[i]:
                nd = d + cost
                if nd < dist[j]:
                    dist[j] = nd
                    push(heap, (nd, j))
        self.dist = dist
        return True

    def distance_at(self, pos):
        tx, ty = tile_of(pos)
        if 0 <= tx < self.w and 0 <= ty < self.h:
            return self.dist[ty * self.w + tx]
        return INF

    def direction_at(self, pos):
        """Unit vector towards the best neighbouring tile (zero if none)."""
        tx, ty = tile_of(pos)
        if not (0 <= tx < self.w and 0 <= ty < self.h):
            return Vector2()
        i = ty * self.w + tx
        best, best_d = None, self.dist[i]
        for j, _ in self.neighbours[i]:
            if self.dist[j] < best_d:
                best, best_d = j, self.dist[j]
        if best is None:
            return Vector2()
        v = tile_centre(best % self.w, best // self.w) - pos
        return v.normalize() if v.length_squared() > 1e-6 else Vector2()
