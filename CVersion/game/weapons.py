"""Weapons. WeaponSpec holds the shared stats (Prototype/Flyweight);
Weapon holds the per-player state (ammo, timers)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class WeaponSpec:
    name: str
    damage: int
    fire_delay: float
    mag_size: int
    reserve: int | None        # None = infinite
    reload_time: float
    spread_deg: float = 2.0
    pellets: int = 1


PISTOL = WeaponSpec("M1911", damage=25, fire_delay=0.18, mag_size=8,
                    reserve=None, reload_time=1.3)


class Weapon:
    def __init__(self, spec: WeaponSpec):
        self.spec = spec
        self.ammo = spec.mag_size
        self.reserve = spec.reserve
        self.cooldown = 0.0
        self.reload_left = 0.0

    @property
    def reloading(self):
        return self.reload_left > 0

    def update(self, dt):
        self.cooldown = max(0.0, self.cooldown - dt)
        if self.reload_left > 0:
            self.reload_left -= dt
            if self.reload_left <= 0:
                self._finish_reload()

    def can_fire(self):
        return self.cooldown <= 0 and self.ammo > 0 and not self.reloading

    def fire(self):
        self.ammo -= 1
        self.cooldown = self.spec.fire_delay

    def start_reload(self):
        if self.reloading or self.ammo == self.spec.mag_size or self.reserve == 0:
            return False
        self.reload_left = self.spec.reload_time
        return True

    def _finish_reload(self):
        self.reload_left = 0.0
        need = self.spec.mag_size - self.ammo
        if self.reserve is None:
            self.ammo += need
        else:
            got = min(need, self.reserve)
            self.ammo += got
            self.reserve -= got
