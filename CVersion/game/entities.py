"""Players and bullets. Zombies live in zombie.py."""
import itertools
import math
import random

from pygame.math import Vector2

from . import events
from .collision import move_circle
from .settings import (BULLET_RANGE, BULLET_SPEED, PLAYER_COLORS, PLAYER_MAX_HP,
                       PLAYER_RADIUS, PLAYER_REGEN_DELAY, PLAYER_REGEN_RATE,
                       PLAYER_SPEED)
from .tilemap import PLAYER
from .weapons import PISTOL, Weapon

_ids = itertools.count(1)


class Entity:
    radius = 10

    def __init__(self, pos):
        self.id = next(_ids)
        self.pos = Vector2(pos)
        self.alive = True
        self.removed = False      # True once the World should drop it


class Player(Entity):
    radius = PLAYER_RADIUS

    def __init__(self, pid, pos):
        super().__init__(pos)
        self.pid = pid
        self.color = PLAYER_COLORS[pid % len(PLAYER_COLORS)]
        self.hp = float(PLAYER_MAX_HP)
        self.facing = Vector2(0, 1)
        self.velocity = Vector2()
        self.weapon = Weapon(PISTOL)
        self.since_damage = 999.0
        self.muzzle_flash = 0.0
        self.hurt_flash = 0.0
        self.kills = 0

    def update(self, intent, world, dt):
        if not self.alive:
            return
        self.since_damage += dt
        self.muzzle_flash = max(0.0, self.muzzle_flash - dt)
        self.hurt_flash = max(0.0, self.hurt_flash - dt)
        if intent.aim.length_squared() > 0:
            self.facing = Vector2(intent.aim)
        elif intent.move.length_squared() > 0:
            self.facing = Vector2(intent.move)

        self.velocity = intent.move * PLAYER_SPEED
        self.pos = move_circle(self.pos, self.velocity * dt, self.radius, world.map, PLAYER)

        weapon = self.weapon
        weapon.update(dt)
        if intent.reload:
            weapon.start_reload()
        if intent.fire and weapon.can_fire():
            self._shoot(world)
        elif intent.fire and weapon.ammo == 0:
            weapon.start_reload()

        hazard = world.map.tile_at_pos(self.pos).damage
        if hazard:
            self.take_damage(hazard * dt, world)
        elif self.since_damage >= PLAYER_REGEN_DELAY:
            self.hp = min(PLAYER_MAX_HP, self.hp + PLAYER_REGEN_RATE * dt)

    def _shoot(self, world):
        spec = self.weapon.spec
        self.weapon.fire()
        self.muzzle_flash = 0.05
        muzzle = self.pos + self.facing * (self.radius + 6)
        for _ in range(spec.pellets):
            angle = random.uniform(-spec.spread_deg, spec.spread_deg)
            direction = self.facing.rotate(angle)
            world.bullets.append(Bullet(muzzle, direction * BULLET_SPEED, self.pid, spec.damage))
        world.bus.publish(events.SHOT_FIRED, player=self)

    def take_damage(self, amount, world):
        if not self.alive:
            return
        self.hp -= amount
        self.since_damage = 0.0
        self.hurt_flash = 0.25
        world.bus.publish(events.PLAYER_DAMAGED, player=self, amount=amount)
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
            world.bus.publish(events.PLAYER_DIED, player=self)


class Bullet(Entity):
    radius = 2

    def __init__(self, pos, velocity, owner, damage):
        super().__init__(pos)
        self.prev = Vector2(pos)
        self.velocity = Vector2(velocity)
        self.owner = owner
        self.damage = damage
        self.range_left = BULLET_RANGE

    @property
    def angle(self):
        return math.degrees(math.atan2(self.velocity.y, self.velocity.x))
