# CVersion: step 1 (single-player core)

This is a top-down zombies survival game set on the Town map (`../maps/town.txt`), made with PyGame.

## Run

```bash
pip install -r requirements.txt
python main.py                          # play
python -m unittest discover tests       # tests
python tools/render_map.py              # re-render ../maps/town_preview.png after editing the map
```

**Controls:** WASD or the arrow keys move, the mouse aims, left click or Space shoots, R reloads, P pauses and Esc goes to the menu.

## What step 1 includes

- The Town tile map, rendered with a Boxhead-style fake wall height. The lava is animated and hurts players.
- A camera that follows the player and is clamped to the map edges.
- The player can move, aim with the mouse, and shoot an M1911 with a magazine and reload. Health regenerates after 4 s without taking damage.
- Zombies rise from spawn points, path through the map (including windows), attack, die and leave corpses.
- Collisions: circles against tiles (you slide along walls), body pushing, and bullet rays against zombies.
- Menu, play, pause and game-over screens, plus a HUD.
- A simple spawner that keeps zombies coming. **Rounds, points and buying things come in step 2.**

## Course patterns: where to find them

| Pattern (course deck) | Where |
|---|---|
| **Game Loop** with a fixed timestep | `game/app.py` (`App.run`) |
| **Finite State Machine** | `game/fsm.py` (generic) and `game/zombie.py` (Spawning → Chase → Attack → Dead, plus Wander) |
| **State** (application screens) | `game/scenes.py` (Menu / Play / GameOver) |
| **Observer / event-driven** | `game/events.py` (`EventBus`), used by `world.py`, `entities.py` and `scenes.py` |
| **Command** | `game/input.py` (keys → `Command` → `PlayerInput`) |
| **Flyweight** | `game/tilemap.py` (shared `TileType`s) and `game/weapons.py` (`WeaponSpec`) |
| **Spatial partition** (collisions broad phase) | `game/spatial.py` |
| **AI pathfinding** (flow field / Dijkstra) | `game/pathfinding.py` |
| **Update method** | `update(dt)` on every entity |

## Ready for multiplayer (step 3)

`World` (`game/world.py`) never touches the keyboard or the screen. Each tick it receives
`{player_id: PlayerInput}`, and `PlayerInput` already has `to_dict`/`from_dict`. A server can
run the `World` and receive inputs from clients, and the clients only need to render.

## Layout

```
main.py
game/
  app.py         game loop + scene switching
  scenes.py      menu / play / game over
  settings.py    all tunable numbers
  tilemap.py     map loading + tile types
  world.py       the simulation + step-1 spawner
  entities.py    Player, Bullet
  zombie.py      Zombie + FSM states
  weapons.py     weapon specs + ammo/reload
  input.py       Command pattern input
  events.py      EventBus
  fsm.py         generic state machine
  collision.py   circle/tile/segment tests
  spatial.py     spatial hash
  pathfinding.py flow field
  camera.py, renderer.py
tests/test_core.py
tools/render_map.py
```
