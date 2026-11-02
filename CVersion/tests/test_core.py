"""Run with:  python -m unittest discover tests"""
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from pygame.math import Vector2  # noqa: E402

from game import events  # noqa: E402
from game.collision import resolve_circle_tiles, segment_circle_hit  # noqa: E402
from game.input import PlayerInput  # noqa: E402
from game.settings import MAP_PATH, TILE  # noqa: E402
from game.tilemap import PLAYER, ZOMBIE, TileMap, tile_centre  # noqa: E402
from game.world import World  # noqa: E402
from game.zombie import ATTACK, CHASE  # noqa: E402

SMALL = ["XXXXXXX",
         "X.....X",
         "X..#..X",
         "X.....X",
         "XXXXXXX"]


class TileMapTests(unittest.TestCase):
    def test_town_loads(self):
        m = TileMap.load(MAP_PATH)
        self.assertEqual((m.width, m.height), (80, 60))
        self.assertEqual(len(m.player_spawns), 4)
        self.assertGreaterEqual(len(m.zombie_spawns), 8)

    def test_windows_let_zombies_through_only(self):
        m = TileMap(["W"])
        self.assertTrue(m.blocks(0, 0, PLAYER))
        self.assertFalse(m.blocks(0, 0, ZOMBIE))

    def test_every_zombie_spawn_can_reach_the_players(self):
        m = TileMap.load(MAP_PATH)
        world = World(m)
        world.add_player(0)
        world.flow_field.update([world.players[0].pos])
        for s in m.zombie_spawns:
            self.assertTrue(math.isfinite(world.flow_field.distance_at(s)), f"spawn {s} unreachable")


class CollisionTests(unittest.TestCase):
    def test_circle_pushed_out_of_wall(self):
        m = TileMap(SMALL)
        wall_centre = tile_centre(3, 2)
        pos = resolve_circle_tiles(wall_centre + Vector2(-TILE / 2 - 5, 0), 10, m, PLAYER)
        self.assertLessEqual(pos.x, 3 * TILE - 10 + 1e-6)

    def test_segment_circle(self):
        self.assertAlmostEqual(segment_circle_hit(Vector2(0, 0), Vector2(10, 0), Vector2(5, 0), 1), 0.4)
        self.assertIsNone(segment_circle_hit(Vector2(0, 0), Vector2(10, 0), Vector2(5, 5), 1))


class WorldTests(unittest.TestCase):
    def setUp(self):
        self.world = World(TileMap(["X" * 12] + ["X" + "." * 10 + "X"] * 6 + ["X" * 12]))
        self.world.spawner.max_alive = 0
        self.player = self.world.add_player(0)
        self.player.pos = tile_centre(2, 3)

    def run_for(self, seconds, intent=None):
        for _ in range(int(seconds * 60)):
            self.world.update(1 / 60, {0: intent or PlayerInput()})

    def test_bullet_kills_zombie_and_publishes_event(self):
        killed = []
        self.world.bus.subscribe(events.ZOMBIE_KILLED, lambda zombie, killer: killed.append(killer))
        z = self.world.spawn_zombie(tile_centre(8, 3), hp=20)
        z.fsm.change(CHASE, self.world)
        self.run_for(0.05, PlayerInput(aim=Vector2(1, 0), fire=True))
        self.run_for(0.5)
        self.assertEqual(killed, [0])
        self.assertFalse(z.alive)

    def test_zombie_chases_then_attacks(self):
        z = self.world.spawn_zombie(tile_centre(9, 3))
        self.run_for(1.0)
        self.assertEqual(z.state, "chase")
        damaged = []
        self.world.bus.subscribe(events.PLAYER_DAMAGED, lambda player, amount: damaged.append(amount))
        for _ in range(60 * 6):
            self.world.update(1 / 60, {0: PlayerInput()})
            if z.fsm.current is ATTACK:
                break
        self.assertIs(z.fsm.current, ATTACK)
        self.run_for(0.5)
        self.assertTrue(damaged)
        self.assertLess(self.player.hp, 100)

    def test_game_over_when_all_players_dead(self):
        over = []
        self.world.bus.subscribe(events.ALL_PLAYERS_DEAD, lambda: over.append(True))
        self.player.take_damage(1000, self.world)
        self.run_for(0.1)
        self.assertEqual(over, [True])

    def test_player_input_roundtrip(self):
        i = PlayerInput(Vector2(1, 0), Vector2(0, -1), True, False)
        self.assertEqual(PlayerInput.from_dict(i.to_dict()), i)



class NetworkTests(unittest.TestCase):
    def test_host_and_client_over_localhost(self):
        import time
        from game.net import Client, RemoteWorld, Server, snapshot
        server = Server(port=5599)
        client = Client("127.0.0.1", 5599)
        try:
            world = World(TileMap.load(MAP_PATH))
            world.add_player(0)
            deadline = time.time() + 3
            while client.pid is None or client.state is None:
                joined, _, inputs = server.poll()
                for pid in joined:
                    world.add_player(pid)
                if client.pid is not None:
                    client.send_input(PlayerInput(move=Vector2(1, 0)))
                world.update(1 / 60, inputs)
                server.broadcast(snapshot(world, 0, False))
                time.sleep(0.01)
                self.assertLess(time.time(), deadline)
            remote = RemoteWorld(world.map)
            remote.apply(client.state)
            self.assertEqual(sorted(remote.players), [0, 1])
        finally:
            client.close()
            server.close()


if __name__ == "__main__":
    unittest.main()
