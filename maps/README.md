# Town tile map

`town.txt` is a top-down, 2D take on the Town map (see `Materials/town_map.jpg`):
a crossroads with a lava crater in the middle and buildings in the four corners.
Each character is one tile (32×32 px in the game). The map is 80×60 tiles.
You can edit it in any text editor, as long as every row keeps the same length.

| Char | Tile | Players | Zombies | Bullets |
|------|------|---------|---------|---------|
| `X` | Map edge | blocked | blocked | blocked |
| `#` | Building wall | blocked | blocked | blocked |
| `W` | Window (barrier) | blocked | **pass** | pass |
| `D` | Door (buyable in step 2) | blocked | blocked | blocked |
| `C` | Car / truck | blocked | blocked | blocked |
| `B` | Rubble, rocks, counters (low cover) | blocked | blocked | pass |
| `.` | Road | walk | walk | pass |
| `=` | Lane marking (road) | walk | walk | pass |
| `,` | Sidewalk | walk | walk | pass |
| `_` | Building floor | walk | walk | pass |
| `r` | Debris (cosmetic) | walk | walk | pass |
| `L` | Lava (hurts players) | walk | walk | pass |
| `S` | Zombie spawn | walk | walk | pass |
| `P` | Player spawn (4) | walk | walk | pass |

## Layout

- **North-west:** the Bar, which has two rooms, an open side entrance and a front door.
- **North-east:** the Bank. It has a vault behind a door, plus an open front entrance and a side entrance.
- **South-west:** the Diner, which has a counter and a door to the street.
- **South-east:** the Garage, with doors facing the parking lot.
- **Centre:** the lava crater with rocks, a smaller lava pool on the north road, and a lava crack running south-east.
- Zombies spawn where the roads leave the map and outside the buildings' windows.

`town_preview.png` is a render of the map made with `CVersion/tools/render_map.py`.
