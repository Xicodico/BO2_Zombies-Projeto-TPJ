# Game related constants -------------------------

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SCREEN_SCALE = 1

LINE_WIDTH = 2

# Player related constants -------------------------

PLAYER_RADIUS = 15
PLAYER_TURN_SPEED = 300
NORMAL_PLAYER_SPEED = 200
SPRINT_MULTIPLIER = 1.35
FASTER_PLAYER_SPEED = NORMAL_PLAYER_SPEED + NORMAL_PLAYER_SPEED * 0.15

PLAYER_SHOOT_SPEED = 1500
PLAYER_SHOOT_COOLDOWN_SECONDS = 0.3

DOWN_TIME_SECONDS = 5
INVICIBLE_DURATION_SECONDS = 3

PLAYER_INTERACT_DISTANCE = PLAYER_RADIUS * 5
PLAYER_HOLD_NUMBER = 15

PLAYER_REGEN_DELAY = 5
PLAYER_REGEN_TIME = 10
PLAYER_START_POINTS = 500

LAVA_DAMAGE = 15
LAVA_CRACK_DAMAGE = 5
LAVA_DAMAGE_INTERVAL = 1

BLOOD_HEALTH_THRESHOLD = 75
BLOOD_DROPS_CYCLE = 4
BLOOD_HIT_ATTACK = 0.05
BLOOD_HIT_DECAY = 0.4
BLOOD_LAVA_ATTACK = 0.15
BLOOD_LAVA_DECAY = 0.25

BLIND_TIMER = 3

PLAYER_SPRITES = ["Assets/Images/Player/CDC_Agent_Blue.png",
                  "Assets/Images/Player/CDC_Agent_Orange.png",
                  "Assets/Images/Player/CDC_Agent_White.png",
                  "Assets/Images/Player/CDC_Agent_Yellow.png"]
PLAYER_SPRITE_STATES = {"IDLE" : [0],
                         "WALK" : [1, 2, 3, 4],
                         "SHOOT": [5],
                         "DEAD" : [7],
                         "DOWNED" : [8]
                         }
PLAYER_SPRITE_FRAME = 64 

# Zombie related constants -----------------------------
NORMAL_ZOMBIE_SPEED = 60
FASTER_ZOMBIE_SPEED = NORMAL_ZOMBIE_SPEED * 1.5
SLOWER_ZOMBIE_SPEED = NORMAL_ZOMBIE_SPEED * 0.75

ZOMBIE_RADIUS = 15

ZOMBIE_ATTACK_COOLDOWN = 3
ZOMBIE_DAMAGE = 50

MAX_ALIVE_ZOMBIES = 24
MAX_DEAD_ZOMBIES = 18

ZOMBIE_SPAWN_DELAY_MIN = 3
ZOMBIE_SPAWN_DELAY_MAX = 5
ZOMBIE_WANDER_RUN_CHANCE = 0.4
ZOMBIE_WANDER_TURN_MIN = 1.0
ZOMBIE_WANDER_TURN_MAX = 3.0

ZOMBIE_SPRITES = ["Assets/Images/Zombies/Zombie_Walker_1.png",
                  "Assets/Images/Zombies/Zombie_Walker_2.png",
                  "Assets/Images/Zombies/Zombie_Walker_3.png",
                  "Assets/Images/Zombies/Zombie_Brute.png",
                  "Assets/Images/Zombies/Zombie_Burned.png"]
ZOMBIE_SPRITE_STATES = {"WALK" : [0, 1, 2],
                        "ATTACK" : [4, 5],
                        "DEAD" : [6]
                        }
ZOMBIE_SPRITE_FRAME = 64

ZOMBIE_EXPLOSION_RADIUS = 3 * ZOMBIE_RADIUS
ZOMBIE_EXPLOSION_LIFETIME_SECONDS = 0.5

# Perk related constants ----------------------

PERK_RENDER_SIZE = 50
PERK_POS_X = 75
PERK_POS_Y = SCREEN_HEIGHT - 150

PERK_HEARABLE_DISTANCE = PLAYER_INTERACT_DISTANCE * 2
PERK_CONSTANT_HEARING_DISTANCE = PLAYER_RADIUS * 2

# Point Position constants ----------------

POINTS_POS_X = SCREEN_WIDTH - 125
POINTS_POS_Y = SCREEN_HEIGHT - 150

POINT_RENDER_TIME = 10

# Shot related constants ---------------------

SHOT_WIDTH = 2
SHOT_RADIUS = 10
SHOT_RENDER_RADIUS = 5
SHOT_EXPLOSION_RADIUS = 60
SHOT_EXPLOSION_LIFETIME = 0.1

# Bullet count position constants -----------------

BULLET_COUNT_POS_X = POINTS_POS_X - 40
BULLET_COUNT_POS_Y = POINTS_POS_Y + 50


# Weapon position constants ---------

WEAPON_POS_X = BULLET_COUNT_POS_X
WEAPON_POS_Y = BULLET_COUNT_POS_Y - 15


# Wave related constants -----------

WAVE_POS_X = PERK_RENDER_SIZE - 15
WAVE_POS_Y = SCREEN_HEIGHT -  PERK_RENDER_SIZE - 15


# Magic related constants -----------------

MAGIC_RENDER_SIZE = PERK_RENDER_SIZE
MAGIC_POS_X = SCREEN_WIDTH / 2
MAGIC_POS_Y = WAVE_POS_Y

MAGIC_INTERACT_DISTANCE = PLAYER_RADIUS * 3



# Font related constants ------------------
#HUD ---------------------------------------
FONT_WAVE_SIZE = 60
FONT_INTERACTABLE_SIZE = 18
FONT_POINTS_SIZE = 24
FONT_BULLET_COUNT_SIZE = 32
FONT_WEAPON_NAME_SIZE = 18

#PAUSE MENU -----------------------------
FONT_PAUSED_SIZE = 64
FONT_PAUSED_OPTIONS_SIZE = 32




# Random constants ---------------------
PI = 3.141592653589793

