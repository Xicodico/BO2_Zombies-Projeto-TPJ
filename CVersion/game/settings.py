"""Game-wide constants. Tweak balance here."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # repository root
MAP_PATH = ROOT / "maps" / "town.txt"

# Display
SCREEN_W, SCREEN_H = 1280, 720
TITLE = "Town - Zombies"
MAX_FPS = 120

# Simulation runs at a fixed rate (deterministic, network friendly)
SIM_DT = 1.0 / 60.0
MAX_FRAME_TIME = 0.25

TILE = 32

# Player
PLAYER_RADIUS = 11
PLAYER_SPEED = 175.0
PLAYER_MAX_HP = 100
PLAYER_REGEN_DELAY = 4.0      # seconds without damage before health regenerates
PLAYER_REGEN_RATE = 30.0      # hp per second
LAVA_DPS = 35.0

# Zombies
ZOMBIE_RADIUS = 11
ZOMBIE_SPEED_MIN = 65.0
ZOMBIE_SPEED_MAX = 100.0
ZOMBIE_HP = 60
ZOMBIE_DAMAGE = 30
ZOMBIE_ATTACK_RANGE = 8.0     # extra reach beyond touching
ZOMBIE_ATTACK_WINDUP = 0.35
ZOMBIE_ATTACK_RECOVER = 0.6
ZOMBIE_SPAWN_TIME = 0.9       # rising out of the ground
ZOMBIE_CORPSE_TIME = 3.0
ZOMBIE_DIRECT_CHASE_DIST = 3 * TILE

# Step-1 spawner (replaced by rounds in step 2)
SPAWN_INTERVAL = 1.6
SPAWN_MAX_ALIVE = 14
SPAWN_MIN_DIST = 7 * TILE

# Bullets
BULLET_SPEED = 950.0
BULLET_RANGE = 700.0

# Players' colours (up to 4 players)
PLAYER_COLORS = [(60, 110, 200), (200, 70, 60), (70, 170, 80), (210, 180, 50)]
