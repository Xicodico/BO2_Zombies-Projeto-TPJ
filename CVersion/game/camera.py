from pygame.math import Vector2


class Camera:
    """Follows a target smoothly and never shows outside the map."""

    def __init__(self, view_w, view_h, world_w, world_h, smoothing=8.0):
        self.view = Vector2(view_w, view_h)
        self.world = Vector2(world_w, world_h)
        self.smoothing = smoothing
        self.offset = Vector2()       # world position of the screen's top-left

    def _clamp(self, v):
        v.x = min(max(v.x, 0), max(0, self.world.x - self.view.x))
        v.y = min(max(v.y, 0), max(0, self.world.y - self.view.y))
        return v

    def snap_to(self, target):
        self.offset = self._clamp(Vector2(target) - self.view / 2)

    def follow(self, target, dt):
        goal = self._clamp(Vector2(target) - self.view / 2)
        t = min(1.0, self.smoothing * dt)
        self.offset += (goal - self.offset) * t

    def to_screen(self, pos):
        return Vector2(pos) - self.offset

    def to_world(self, screen_pos):
        return Vector2(screen_pos) + self.offset
