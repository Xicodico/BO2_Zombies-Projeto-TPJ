# Town map (Tiled)

`town.tmx` is a top-down, Boxhead-style version of BO2 **Town**. It was built from the
references in `Materials/` (mainly `BO2 Town Map.png`). Open it in Tiled to edit it. The
game loads it with `pytmx`.

![preview](town_preview.png)

* Size: **84 × 88 tiles**, tiles are **32 × 32 px** (2688 × 2816 px).
* `tilesets/town_tiles.tsx` + `town_tiles.png`: ground, walls, roofs, facades, fence and decals (32 × 32).
* `tilesets/town_objects.tsx` + `objects/*.png`: sprites used as tile objects: cars, perks, the
  mystery box, the bricks with a teddy bear, doors, windows, furniture, rubble and lights.
  The perk machines are the existing sprites from `CVersion/assets/perks/`.

## Layout

| Where | What |
|---|---|
| Centre | Crossroads with the **Pack-a-Punch** at the edge of a lava pool and a burning car |
| North road | Rubble with bits of lava, parked cars. Cars block the road at the top |
| North-west | Fenced alley between buildings with the **starting mystery box** |
| North-east | Ruined building with **Jugger-Nog**, behind a buyable door (west windows for zombies) |
| South-west | **Bar** (2 buyable doors): pool table, bar counter, **Stamin-Up**, mystery box spot. **Quick Revive** is outside its south wall |
| South-east | **Bank** (1 buyable door): teller counter, vault, **Speed Cola**, mystery box spot |
| South-west corner | Parking lot and the **collapsed building** (walkable ruins, rubble, fire) |
| Map edges | Rows of cars and rubble close the four roads. Everything beyond them is out of bounds |

Double Tap is not placed because the sketch does not show where it goes. Its sprite is in
the tileset (`perk_double_tap`), so you can drop it in from Tiled.

## Layers (draw order, bottom to top)

pytmx always lists tile layers before object layers, so the file uses that same order.
What you see in Tiled is the order you get if you draw `tmx.visible_layers` from first to last.

| Layer | Type | Use |
|---|---|---|
| Ground | tiles | asphalt, sidewalk, floors, lava (lava tiles are animated and have `hazard = "lava"`) |
| Ground Decals | tiles | lane markings, debris, stains, papers, parking lines |
| Cracks | tiles | glowing lava cracks and dark asphalt cracks |
| Shading | tiles | lava glow around pools and building shadows |
| Buildings | tiles | walls, roofs, facades, chain-link fence |
| Roof Details | tiles | AC units, vents, chimneys, skylights, burning holes |
| Out Of Bounds | tiles (55 % opacity) | darkens the area players can never reach |
| Lighting | objects | soft light pools (street lamps, fire, lava, machines). Cosmetic only |
| Cars | objects | car sprites (their collision is in **Collision**) |
| Props | objects | furniture, rubble, barrels, lamps... (their collision is in **Collision**) |
| Doors | objects | buyable doors, **solid until bought** |
| Windows | objects | boarded windows, **solid for players, zombies climb through** |
| Machines | objects | perk machines + Pack-a-Punch, solid |
| Mystery Box | objects | the 3 box locations, solid |
| Collision | objects | every static collider (see below) |
| Zones | objects (hidden) | rooms that open when a door is bought |
| Spawns | objects | player and zombie spawn points |

## Object classes and properties

The class is in each object's **Class** field in Tiled (`obj.type` in pytmx). Properties are in `obj.properties`.

| Layer | Class | Properties |
|---|---|---|
| Collision | `building`, `wall`, `car`, `fence`, `prop`, `prop_tall`, `bounds` | `blocks_players`, `blocks_zombies`, `blocks_bullets` (bool) |
| Doors | `door` | `cost` (int), `opens_zone` (str), `open` (bool, starts false) |
| Windows | `window` | `zone` (str), `boards` (int) |
| Machines | `perk` | `perk` (same name as the classes in `Perks.py`: `Jugger_Nog`, `Speed_Cola`, `Stamina_Up`, `Quick_Revive`), `cost`, `zone` |
| Machines | `pack_a_punch` | `cost`, `zone` |
| Mystery Box | `mystery_box_spawn` | `start_active` (only `box_alley` is true), `cost` (950), `zone` |
| Zones | `zone` | `zone` (`bar`, `bank`, `jugger_room`). Anything outside a zone is `street` |
| Spawns | `player_spawn` | `player` (1-4) |
| Spawns | `zombie_spawn` | `zone`. Only use a spawn once its zone is open |

Collision notes:
* `fence` and `prop` let bullets through. Walls, buildings, cars and tall props block them.
* The angled cars use **polygon** colliders (`obj.points`). Everything else is a rectangle.
* `bounds` rectangles cover the out-of-bounds roads behind the car barricades.
* Tile objects (doors, windows, machines, boxes) are colliders themselves, so they are not repeated in **Collision**.
* The inactive box spots show `bricks_teddy`. When the box moves, swap the images of the box objects.

## Loading with pytmx

```bash
pip install pytmx
```

```python
import pytmx
from os.path import join

# after pygame.display.set_mode(...)
town_map = pytmx.load_pygame(join('Assets', 'Maps', 'town.tmx'))

for layer in town_map.visible_layers:
    if isinstance(layer, pytmx.TiledTileLayer):
        for x, y, image in layer.tiles():
            screen.blit(image, (x * town_map.tilewidth - cam_x, y * town_map.tileheight - cam_y))
    elif isinstance(layer, pytmx.TiledObjectGroup):
        for obj in layer:
            if obj.image:                      # pytmx already converts tile objects to top-left x, y
                screen.blit(obj.image, (obj.x - cam_x, obj.y - cam_y))

walls = [pygame.Rect(o.x, o.y, o.width, o.height)
         for o in town_map.get_layer_by_name('Collision') if not hasattr(o, 'points')]
doors = list(town_map.get_layer_by_name('Doors'))
perks = list(town_map.get_layer_by_name('Machines'))
```

Note: pytmx copies a sprite's tile properties into the object (for example `sprite`, `source`, `width`). Use `obj.properties['sprite']` to know which image an object uses.
