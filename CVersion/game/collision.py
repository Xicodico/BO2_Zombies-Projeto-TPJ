"""Collision helpers: circle vs tile grid, circle vs circle, segment vs circle."""
import math

from pygame.math import Vector2

from .settings import TILE


def resolve_circle_tiles(pos, radius, tilemap, mover, iterations=2):
    """Push a circle out of every blocking tile it overlaps.

    Uses the closest point on each tile's rectangle, so circles slide along
    walls and round corners smoothly. Returns the corrected position.
    """
    x, y = pos.x, pos.y
    for _ in range(iterations):
        moved = False
        tx0, tx1 = int((x - radius) // TILE), int((x + radius) // TILE)
        ty0, ty1 = int((y - radius) // TILE), int((y + radius) // TILE)
        for ty in range(ty0, ty1 + 1):
            for tx in range(tx0, tx1 + 1):
                if not tilemap.blocks(tx, ty, mover):
                    continue
                left, top = tx * TILE, ty * TILE
                cx = min(max(x, left), left + TILE)
                cy = min(max(y, top), top + TILE)
                dx, dy = x - cx, y - cy
                d2 = dx * dx + dy * dy
                if d2 >= radius * radius:
                    continue
                if d2 > 1e-9:
                    d = math.sqrt(d2)
                    push = radius - d
                    x += dx / d * push
                    y += dy / d * push
                else:
                    # Centre is inside the tile: push out along the shortest axis.
                    exits = [(x - left + radius, -1, 0), (left + TILE - x + radius, 1, 0),
                             (y - top + radius, 0, -1), (top + TILE - y + radius, 0, 1)]
                    dist, sx, sy = min(exits)
                    x += sx * dist
                    y += sy * dist
                moved = True
        if not moved:
            break
    return Vector2(x, y)


def move_circle(pos, delta, radius, tilemap, mover):
    """Move by delta, sub-stepping so fast movers can't tunnel through walls."""
    steps = max(1, int(delta.length() // (radius * 0.5)) + 1)
    step = delta / steps
    for _ in range(steps):
        pos = resolve_circle_tiles(pos + step, radius, tilemap, mover)
    return pos


def circles_overlap(a, ra, b, rb):
    return a.distance_squared_to(b) < (ra + rb) ** 2


def segment_circle_hit(p0, p1, centre, radius):
    """Return t in [0, 1] where segment p0->p1 first touches the circle, or None."""
    d = p1 - p0
    f = p0 - centre
    a = d.dot(d)
    if a < 1e-12:
        return 0.0 if f.length_squared() <= radius * radius else None
    b = 2 * f.dot(d)
    c = f.dot(f) - radius * radius
    disc = b * b - 4 * a * c
    if disc < 0:
        return None
    disc = math.sqrt(disc)
    t1 = (-b - disc) / (2 * a)
    t2 = (-b + disc) / (2 * a)
    if 0 <= t1 <= 1:
        return t1
    if t1 < 0 <= t2:          # segment starts inside the circle
        return 0.0
    return None


def line_of_sight(tilemap, a, b, mover, step=TILE / 4):
    """True if no tile blocking `mover` lies on the straight line a->b."""
    delta = b - a
    dist = delta.length()
    if dist < 1e-6:
        return True
    n = int(dist // step) + 1
    for i in range(1, n + 1):
        p = a + delta * (i / n)
        if tilemap.tile_at_pos(p).blocks(mover):
            return False
    return True
