"""Tile map loaded from a text file (one character per tile).

Tile types are shared, immutable objects (Flyweight pattern): the grid only
stores characters, and every '#' tile points at the same TileType.
"""
from dataclasses import dataclass

from pygame.math import Vector2

from .settings import LAVA_DPS, TILE

PLAYER, ZOMBIE = "player", "zombie"


@dataclass(frozen=True)
class TileType:
    name: str
    blocks_player: bool = False
    blocks_zombie: bool = False
    blocks_bullet: bool = False
    damage: float = 0.0          # damage per second to players standing on it

    def blocks(self, mover):
        return self.blocks_player if mover == PLAYER else self.blocks_zombie


_SOLID = dict(blocks_player=True, blocks_zombie=True, blocks_bullet=True)

TILE_TYPES = {
    "X": TileType("edge", **_SOLID),
    "#": TileType("wall", **_SOLID),
    "D": TileType("door", **_SOLID),
    "C": TileType("car", **_SOLID),
    "W": TileType("window", blocks_player=True),
    "B": TileType("rubble", blocks_player=True, blocks_zombie=True),
    ".": TileType("road"),
    "=": TileType("lane"),
    ",": TileType("sidewalk"),
    "_": TileType("floor"),
    "r": TileType("debris"),
    "L": TileType("lava", damage=LAVA_DPS),
    "S": TileType("zombie_spawn"),
    "P": TileType("player_spawn"),
}
OUT_OF_BOUNDS = TILE_TYPES["X"]


class TileMap:
    def __init__(self, rows):
        if not rows or any(len(r) != len(rows[0]) for r in rows):
            raise ValueError("map rows must all have the same length")
        unknown = {c for r in rows for c in r} - TILE_TYPES.keys()
        if unknown:
            raise ValueError(f"unknown tile characters: {sorted(unknown)}")
        self.rows = rows
        self.width = len(rows[0])
        self.height = len(rows)
        self.pixel_width = self.width * TILE
        self.pixel_height = self.height * TILE
        self.zombie_spawns = self._centres_of("S")
        self.player_spawns = self._centres_of("P")

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            rows = [line.rstrip("\n") for line in f if line.strip()]
        return cls(rows)

    def _centres_of(self, char):
        return [tile_centre(x, y)
                for y, row in enumerate(self.rows)
                for x, c in enumerate(row) if c == char]

    def char_at(self, tx, ty):
        if 0 <= tx < self.width and 0 <= ty < self.height:
            return self.rows[ty][tx]
        return "X"

    def tile(self, tx, ty):
        return TILE_TYPES[self.char_at(tx, ty)]

    def tile_at_pos(self, pos):
        return self.tile(int(pos[0] // TILE), int(pos[1] // TILE))

    def blocks(self, tx, ty, mover):
        return self.tile(tx, ty).blocks(mover)

    def blocks_bullet_at(self, pos):
        return self.tile_at_pos(pos).blocks_bullet


def tile_of(pos):
    return int(pos[0] // TILE), int(pos[1] // TILE)


def tile_centre(tx, ty):
    return Vector2(tx * TILE + TILE / 2, ty * TILE + TILE / 2)
