"""Render the whole map to a PNG (handy after editing maps/town.txt).

Usage:  python tools/render_map.py [output.png]
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame  # noqa: E402

from game.renderer import MapRenderer  # noqa: E402
from game.settings import MAP_PATH, ROOT  # noqa: E402
from game.tilemap import TileMap  # noqa: E402

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "maps" / "town_preview.png")
    pygame.init()
    pygame.display.set_mode((1, 1))
    renderer = MapRenderer(TileMap.load(MAP_PATH))
    surface = renderer.surface.copy()
    for rect, _ in renderer.lava:
        surface.fill((235, 110, 25), rect)
    pygame.image.save(surface, out)
    print("saved", out)
