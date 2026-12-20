import pygame
import random

from Entities.Player import Player
from Entities.Zombie import Zombie
from Interactables.Interactable import Interactable
from Interactables.Door import Door
from Interactables.PackAPunch import PackAPunch
from PowerUps.Magic import Magic, Nuke, Max_Ammo, Insta_Kill, Double_Points

from constants import PLAYER_INTERACT_DISTANCE, ZOMBIE_SPRITES, MAX_ALIVE_ZOMBIES, ZOMBIE_SPAWN_DELAY_MIN, ZOMBIE_SPAWN_DELAY_MAX, PLAYER_RADIUS, MAGIC_RENDER_SIZE, LAVA_DAMAGE, LAVA_CRACK_DAMAGE
from math import sqrt, pow
from os.path import join
from Core.States import GameState, Paused, Playing, Finish
from UI.UI import HUD

class GameObject():

    def __init__(self, players: list[Player], interactables: list[Interactable], town_map = None):

        # ----------------------------------------
        # Zombies and Waves ----------------------
        self._round = 1
        self.round_change_flag = False

        self._zombies: list[Zombie] = []
        self._zombies_to_spawn = 6
        self._zombie_spawns = []
        self._town_map = town_map

        for obj_spawns in town_map.get_layer_by_name('Spawns'):
            if obj_spawns.type == "zombie_spawn":
                self._zombie_spawns.append((obj_spawns.x, obj_spawns.y)) 

        self._dead_zombies: list[Zombie] = []
        self._exploded_zombies: list[Zombie] = []
        self._spawn_timers = [random.uniform(ZOMBIE_SPAWN_DELAY_MIN, ZOMBIE_SPAWN_DELAY_MAX) for _ in self._zombie_spawns]
        path = join('Assets','Sounds','Round_End.mp3')
        self._round_end_sound = pygame.mixer.Sound(path)

        # -----------------------------------------
        # Colosions and doors ---------------------

        collision = town_map.get_layer_by_name('Collision')

        self._walls = self.build_walls()

        self._opened_zones: set[str] = set()
        
        self._angled = [(o.x, o.y, o.width, o.height, o.rotation) for o in collision if o.rotation or hasattr(o, 'points')]

        self._lava = {}
        for layer_name in ('Cracks', 'Ground'):
            for x, y, gid in town_map.get_layer_by_name(layer_name).iter_data():
                props = town_map.get_tile_properties_by_gid(gid)
                if props and props.get('hazard') == 'lava':
                    self._lava[(x, y)] = LAVA_DAMAGE
                elif props and props.get('hazard') == 'lava_crack':
                    self._lava[(x, y)] = LAVA_CRACK_DAMAGE
        

        # ------------------------------------------

        self.perks = list(town_map.get_layer_by_name('Machines'))
        self._interactables: list[Interactable] = interactables

        self._power_ups: list[Magic] = []
        self._power_ups_list = [Nuke, Insta_Kill, Double_Points, Max_Ammo]
        self._powerup_probability = 2 # Mas também há quem diga que se a equipa chegar a um certo score
                                      # o powerup é garantido
        self._spawned_powerups = 0
        self._powerup_limit = 4 # Há o limite de 4 powerups por ronda

        self.__players: list[Player] = players
        self._explosion_shots = []

        self.__clock = pygame.time.Clock()
        self.__dt = 0.0

        self._state = Playing()
        self._hud = HUD()

        
    # -----------------------------------------
    # Getters ---------------------------------

    def get_dt(self) -> float:
         return self.__dt

    def get_clock(self) -> pygame.time.Clock:
        return self.__clock

    def get_state(self) -> GameState:
        return self._state 

    def get_players(self) -> list[Player]:
        return self.__players

    def get_zombies(self) -> list[Zombie]:
        return self._zombies

    def get_zombies_to_spawn(self) -> int:
        return self._zombies_to_spawn
    
    # -----------------------------------------
    # Seters ----------------------------------

    def set_dt(self, dt) -> None:
         self.__dt = dt

    def set_state(self, state) -> None:
        self._state.exit(self)
        self._state = state
        self._state.enter(self)

    def set_zombies_to_spawn(self, num) -> None:
        self._zombies_to_spawn = num

    def set_zombies(self, zmb : list[Zombie]) -> None:
        self._zombies = zmb


    # -------------------------------------------
    # Restart Game -----------------------------

    def build_walls(self) -> list[pygame.Rect]:
        collision = self._town_map.get_layer_by_name('Collision')
        doors = self._town_map.get_layer_by_name('Doors')
        machines = self._town_map.get_layer_by_name('Machines')
        boxes = self._town_map.get_layer_by_name('Mystery Box')
        return [pygame.Rect(o.x, o.y, o.width, o.height) for o in collision
                if not o.rotation and not hasattr(o, 'points')] + \
               [pygame.Rect(d.x, d.y, d.width, d.height) for d in doors] + \
               [pygame.Rect(m.x, m.y, m.width, m.height) for m in machines] + \
               [pygame.Rect(b.x, b.y, b.width, b.height) for b in boxes]

    def restart_game(self) -> None:
        self._round = 1
        self.round_change_flag = False

        self._zombies: list[Zombie] = []
        self._zombies_to_spawn = 6
        self._dead_zombies: list[Zombie] = []
        self._exploded_zombies: list[Zombie] = []
        self._spawn_timers = [random.uniform(ZOMBIE_SPAWN_DELAY_MIN, ZOMBIE_SPAWN_DELAY_MAX) for _ in self._zombie_spawns]

        self._walls = self.build_walls()

        self._opened_zones: set[str] = set()

        self._power_ups: list[Magic] = []
        self._spawned_powerups = 0
        self._explosion_shots = []





    # ------------------------------------------
    # Game Running -----------------------------

    def running(self) -> bool:
        return all(player.get_player_running() for player in self.__players)

    def move_zombie(self, dt) -> None:
        pass

    def spawn_zombie(self, dt) -> None:
        for i, (x, y) in enumerate(self._zombie_spawns):
            self._spawn_timers[i] -= dt

            if self._spawn_timers[i] <= 0 and self._zombies_to_spawn > 0 and len(self._zombies) < MAX_ALIVE_ZOMBIES:
                health = 50
                health += 50 * self._round
                self._zombies.append(Zombie(x,
                                            y,
                                            random.choice(ZOMBIE_SPRITES),
                                            health))
                self._zombies_to_spawn -= 1
                self._spawn_timers[i] = random.uniform(ZOMBIE_SPAWN_DELAY_MIN, ZOMBIE_SPAWN_DELAY_MAX)


    # -----------------------------------------
    # Calculate Player Distance to Interactable
    # If the distance is inferior to the interactable distance range then he cannot interact with it

    def distance_to_interactable(self, player: Player):
        px , py = player.get_position()

        for interactable in self._interactables:

            ix, iy = ( interactable.get_position()[0] + interactable.get_draw_size()[0]/2,
                    interactable.get_position()[1] + interactable.get_draw_size()[1]/2)

            distance = sqrt( pow( px-ix , 2) + pow( py-iy , 2) )

            if interactable.get_is_interactable() and interactable.__class__.__name__ not in player._current_perks:
                if distance <= PLAYER_INTERACT_DISTANCE:
                    interactable.set_show_text(True)

                    if player.get_points() >= interactable.get_cost():
                        player.set_can_interact(True)
                    else:
                        player.set_can_interact(False)

                else:
                    interactable.set_show_text(False)

            if interactable.has_sound():
                interactable.change_volume(distance)

            if isinstance(interactable, PackAPunch):
                if player._weapon.__class__ in interactable._list_of_weapons:
                    interactable.set_show_text(False)
                    interactable.set_is_interactable(False)
                else:
                    interactable.set_is_interactable(True)
            


    # ----------------------------------------
    # Make an interaction possible. If it is a door open it, if it is a box give a weapon, if it is a perk give the name string
    
    def interaction(self, player: Player):
        px , py = player.get_position()
        
        for interactable in self._interactables:
            if interactable.get_is_interactable():
                ix, iy = ( interactable.get_position()[0] + interactable.get_draw_size()[0]/2,
                        interactable.get_position()[1] + interactable.get_draw_size()[1]/2)


                if sqrt( pow( px-ix , 2) + pow( py-iy , 2) ) <= PLAYER_INTERACT_DISTANCE:
                    interactable.interact(player)

                if isinstance(interactable, Door) and interactable._opened:
                    self._opened_zones.add(interactable._opens_zone)


        for d in self._interactables:
            if isinstance(d, Door):
                if d._opens_zone in self._opened_zones and \
                    pygame.Rect(d._x, d._y, d._width, d._height) in self._walls:
                    d._opened = True
                    d._is_interactable = False
                    self._walls.remove(pygame.Rect(d._x, d._y, d._width, d._height))
        

    # ---------------------------------------------------
    # Approaching magic drops ---------------------------

    def magic_interaction(self, player: Player):
        px , py = player.get_position()
                
        for magic in self._power_ups:

            if magic.timer_over(self.__dt):
                self._power_ups.remove(magic)

            mx, my = magic.get_position()

            if sqrt( pow( px-mx , 2) + pow( py-my , 2) ) <= MAGIC_RENDER_SIZE:
                for player_gameobj in self.__players:
                    magic.activate_magic(player_gameobj)

                if isinstance(magic, Nuke):
                    for player_gameobj in self.__players:
                        player_gameobj.add_points(400)
                        
                    for zombie in self._zombies:
                        zombie.set_health(0)

                self._power_ups.remove(magic)

    # ------------------------------------------
    # Update Game Object -----------------------

    def update(self) -> None:
        self.get_state().update(self)
        self.__dt = self.__clock.tick(60) / 1000