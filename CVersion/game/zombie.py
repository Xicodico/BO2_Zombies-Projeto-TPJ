"""Zombies and their finite state machine.

    SPAWNING --(risen)--> CHASE --(player in reach)--> ATTACK --(recovered)--> CHASE
        any state --(hp <= 0)--> DEAD --(corpse timer)--> removed
    CHASE --(no players alive)--> WANDER
"""
import random

from pygame.math import Vector2

from .collision import line_of_sight, move_circle
from .entities import Entity
from .fsm import State, StateMachine
from .settings import (ZOMBIE_ATTACK_RANGE, ZOMBIE_ATTACK_RECOVER,
                       ZOMBIE_ATTACK_WINDUP, ZOMBIE_CORPSE_TIME, ZOMBIE_DAMAGE,
                       ZOMBIE_DIRECT_CHASE_DIST, ZOMBIE_HP, ZOMBIE_RADIUS,
                       ZOMBIE_SPAWN_TIME, ZOMBIE_SPEED_MAX, ZOMBIE_SPEED_MIN)
from .tilemap import ZOMBIE


class Spawning(State):
    name = "spawning"

    def enter(self, z, world):
        z.timer = ZOMBIE_SPAWN_TIME

    def update(self, z, world, dt):
        z.timer -= dt
        return CHASE if z.timer <= 0 else None


class Chase(State):
    name = "chase"

    def update(self, z, world, dt):
        target = world.nearest_player(z.pos)
        if target is None:
            return WANDER
        z.target = target
        to_target = target.pos - z.pos
        dist = to_target.length()
        if dist <= z.radius + target.radius + ZOMBIE_ATTACK_RANGE:
            return ATTACK
        if dist < ZOMBIE_DIRECT_CHASE_DIST and line_of_sight(world.map, z.pos, target.pos, ZOMBIE):
            direction = to_target / dist
        else:
            direction = world.flow_field.direction_at(z.pos)
            if direction.length_squared() == 0 and dist > 0:
                direction = to_target / dist
        z.walk(direction, world, dt)
        return None


class Attack(State):
    name = "attack"

    def enter(self, z, world):
        z.timer = ZOMBIE_ATTACK_WINDUP
        z.has_hit = False

    def update(self, z, world, dt):
        z.timer -= dt
        target = z.target
        if target is not None and target.alive:
            to_target = target.pos - z.pos
            if to_target.length_squared() > 0:
                z.facing = to_target.normalize()
        if not z.has_hit and z.timer <= 0:
            z.has_hit = True
            z.timer = ZOMBIE_ATTACK_RECOVER
            reach = z.radius + target.radius + ZOMBIE_ATTACK_RANGE + 6
            if target.alive and z.pos.distance_to(target.pos) <= reach:
                target.take_damage(ZOMBIE_DAMAGE, world)
        elif z.has_hit and z.timer <= 0:
            return CHASE
        return None


class Wander(State):
    name = "wander"

    def enter(self, z, world):
        z.timer = 0.0

    def update(self, z, world, dt):
        if world.nearest_player(z.pos) is not None:
            return CHASE
        z.timer -= dt
        if z.timer <= 0:
            z.timer = random.uniform(1.0, 3.0)
            z.wander_dir = Vector2(1, 0).rotate(random.uniform(0, 360))
        z.walk(z.wander_dir, world, dt, speed_scale=0.35)
        return None


class Dead(State):
    name = "dead"

    def enter(self, z, world):
        z.alive = False
        z.timer = ZOMBIE_CORPSE_TIME

    def update(self, z, world, dt):
        z.timer -= dt
        if z.timer <= 0:
            z.removed = True
        return None


SPAWNING, CHASE, ATTACK, WANDER, DEAD = Spawning(), Chase(), Attack(), Wander(), Dead()


class Zombie(Entity):
    radius = ZOMBIE_RADIUS

    def __init__(self, pos, world, hp=ZOMBIE_HP, speed=None):
        super().__init__(pos)
        self.hp = hp
        self.max_hp = hp
        self.speed = speed or random.uniform(ZOMBIE_SPEED_MIN, ZOMBIE_SPEED_MAX)
        self.facing = Vector2(0, 1)
        self.knockback = Vector2()
        self.hit_flash = 0.0
        self.timer = 0.0
        self.has_hit = False
        self.target = None
        self.wander_dir = Vector2()
        self.anim = random.uniform(0, 10)
        self.fsm = StateMachine(self, SPAWNING, world)

    @property
    def state(self):
        return self.fsm.state_name

    @property
    def solid(self):
        """Spawning and dead zombies don't block or get shot."""
        return self.alive and self.fsm.current is not SPAWNING

    def update(self, world, dt):
        self.hit_flash = max(0.0, self.hit_flash - dt)
        if self.knockback.length_squared() > 1:
            self.pos = move_circle(self.pos, self.knockback * dt, self.radius, world.map, ZOMBIE)
            self.knockback *= max(0.0, 1 - 10 * dt)
        self.fsm.update(world, dt)

    def walk(self, direction, world, dt, speed_scale=1.0):
        if direction.length_squared() == 0:
            return
        self.facing = Vector2(direction)
        self.anim += dt * self.speed / 12
        step = direction * self.speed * speed_scale * dt
        self.pos = move_circle(self.pos, step, self.radius, world.map, ZOMBIE)

    def take_hit(self, damage, direction, world):
        if not self.alive:
            return False
        self.hp -= damage
        self.hit_flash = 0.08
        self.knockback += direction * 120
        if self.hp <= 0:
            self.fsm.change(DEAD, world)
            return True
        return False
