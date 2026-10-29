"""The game simulation. No drawing and no keyboard here: the World is updated
with a PlayerInput per player, which keeps it ready for a network server."""
import random

from pygame.math import Vector2

from . import events
from .collision import resolve_circle_tiles, segment_circle_hit
from .entities import Player
from .events import EventBus
from .pathfinding import FlowField
from .settings import (SPAWN_INTERVAL, SPAWN_MAX_ALIVE, SPAWN_MIN_DIST, TILE,
                       ZOMBIE_RADIUS)
from .spatial import SpatialHash
from .tilemap import PLAYER, ZOMBIE
from .zombie import Zombie


class ZombieSpawner:
    """Step-1 spawner: keeps a steady trickle of zombies. Rounds come in step 2."""

    def __init__(self, world, interval=SPAWN_INTERVAL, max_alive=SPAWN_MAX_ALIVE):
        self.world = world
        self.interval = interval
        self.max_alive = max_alive
        self.timer = 1.0

    def update(self, dt):
        self.timer -= dt
        if self.timer > 0:
            return
        self.timer = self.interval
        world = self.world
        if sum(1 for z in world.zombies if z.alive) >= self.max_alive:
            return
        point = self.pick_spawn_point()
        if point is not None:
            world.spawn_zombie(point)

    def pick_spawn_point(self):
        players = self.world.alive_players()
        if not players:
            return None
        spawns = self.world.map.zombie_spawns

        def nearest(p):
            return min(p.distance_to(pl.pos) for pl in players)

        far_enough = [p for p in spawns if nearest(p) >= SPAWN_MIN_DIST] or spawns
        # Prefer the closest few so zombies arrive quickly, but keep it varied.
        far_enough.sort(key=nearest)
        return Vector2(random.choice(far_enough[:4]))


class World:
    def __init__(self, tilemap, bus=None):
        self.map = tilemap
        self.bus = bus or EventBus()
        self.players = {}
        self.zombies = []
        self.bullets = []
        self.time = 0.0
        self.flow_field = FlowField(tilemap, ZOMBIE)
        self.spawner = ZombieSpawner(self)
        self.zombie_grid = SpatialHash(cell_size=2 * TILE)
        self._game_over_sent = False

    # --- setup ---------------------------------------------------------
    def add_player(self, pid):
        spawns = self.map.player_spawns
        pos = spawns[pid % len(spawns)] if spawns else Vector2(TILE * 2, TILE * 2)
        player = Player(pid, pos)
        self.players[pid] = player
        return player

    def spawn_zombie(self, pos, **kwargs):
        zombie = Zombie(pos, self, **kwargs)
        self.zombies.append(zombie)
        self.bus.publish(events.ZOMBIE_SPAWNED, zombie=zombie)
        return zombie

    # --- queries ---------------------------------------------------------
    def alive_players(self):
        return [p for p in self.players.values() if p.alive]

    def nearest_player(self, pos):
        alive = self.alive_players()
        return min(alive, key=lambda p: p.pos.distance_squared_to(pos)) if alive else None

    # --- simulation step -----------------------------------------------
    def update(self, dt, inputs):
        self.time += dt
        for pid, player in self.players.items():
            intent = inputs.get(pid)
            if intent is not None:
                player.update(intent, self, dt)

        alive = self.alive_players()
        self.flow_field.update([p.pos for p in alive])
        self.spawner.update(dt)

        for z in self.zombies:
            z.update(self, dt)
        self._separate_bodies()
        self._update_bullets(dt)

        self.zombies = [z for z in self.zombies if not z.removed]
        self.bullets = [b for b in self.bullets if not b.removed]

        if self.players and not alive and not self._game_over_sent:
            self._game_over_sent = True
            self.bus.publish(events.ALL_PLAYERS_DEAD)

    def _rebuild_grid(self):
        self.zombie_grid.clear()
        for z in self.zombies:
            if z.solid:
                self.zombie_grid.insert(z)

    def _separate_bodies(self):
        """Zombies push each other apart; players and zombies shove each other."""
        self._rebuild_grid()
        for z in self.zombies:
            if not z.solid:
                continue
            push = Vector2()
            for other in self.zombie_grid.query(z.pos, z.radius * 2):
                if other is z:
                    continue
                offset = z.pos - other.pos
                d2 = offset.length_squared()
                min_d = z.radius + other.radius
                if 1e-6 < d2 < min_d * min_d:
                    d = d2 ** 0.5
                    push += offset / d * (min_d - d) * 0.5
            if push.length_squared() > 0:
                z.pos = resolve_circle_tiles(z.pos + push, z.radius, self.map, ZOMBIE)

        for p in self.alive_players():
            for z in self.zombie_grid.query(p.pos, p.radius + ZOMBIE_RADIUS):
                offset = p.pos - z.pos
                d2 = offset.length_squared()
                min_d = p.radius + z.radius
                if 1e-6 < d2 < min_d * min_d:
                    d = d2 ** 0.5
                    overlap = (min_d - d) * 0.5
                    n = offset / d
                    p.pos = resolve_circle_tiles(p.pos + n * overlap, p.radius, self.map, PLAYER)
                    z.pos = resolve_circle_tiles(z.pos - n * overlap, z.radius, self.map, ZOMBIE)

    def _update_bullets(self, dt):
        self._rebuild_grid()
        for b in self.bullets:
            b.prev = Vector2(b.pos)
            step = b.velocity * dt
            end = b.pos + step
            # Wall check along the path (bullet moves ~16px per tick).
            hit_wall_t = None
            n = max(1, int(step.length() // 8))
            for i in range(1, n + 1):
                if self.map.blocks_bullet_at(b.pos + step * (i / n)):
                    hit_wall_t = (i - 1) / n
                    break
            # Closest zombie hit along the path.
            best_t, best_z = None, None
            mid = b.pos + step * 0.5
            for z in self.zombie_grid.query(mid, step.length() / 2 + ZOMBIE_RADIUS):
                if not z.alive:          # killed by another bullet this tick
                    continue
                t = segment_circle_hit(b.pos, end, z.pos, z.radius)
                if t is not None and (best_t is None or t < best_t):
                    best_t, best_z = t, z
            if best_z is not None and (hit_wall_t is None or best_t <= hit_wall_t):
                b.pos = b.pos + step * best_t
                b.removed = True
                direction = b.velocity.normalize()
                if best_z.take_hit(b.damage, direction, self):
                    killer = self.players.get(b.owner)
                    if killer is not None:
                        killer.kills += 1
                    self.bus.publish(events.ZOMBIE_KILLED, zombie=best_z, killer=b.owner)
                continue
            if hit_wall_t is not None:
                b.pos = b.pos + step * hit_wall_t
                b.removed = True
                continue
            b.pos = end
            b.range_left -= step.length()
            if b.range_left <= 0:
                b.removed = True

