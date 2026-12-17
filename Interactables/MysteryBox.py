import pygame
import random

from os.path import join
from Interactables.Interactable import Interactable
from Entities.Player import Player
from Weapons.WeaponsList import *


MYSTERYBOX_END = pygame.USEREVENT + 1

class Mystery_Box(Interactable):
    def __init__(self, spawn_points: list):

        self.__spawn_points = spawn_points
        self.__active_spawn = next(
            (spawn for spawn in spawn_points if spawn.properties.get('start_active')),
            None,
        )

        inactive_spawns = [spawn for spawn in spawn_points if spawn is not self.__active_spawn]
        self.__box_image = self.__active_spawn.image
        self.__teddy_image = inactive_spawns[0].image


        super().__init__(
            self.__active_spawn.x,
            self.__active_spawn.y,
            self.__active_spawn.rotation,
            self.__active_spawn.width,
            self.__active_spawn.height,
        )
        self._set_active_spawn(self.__active_spawn)

        self.set_cost(950)
        self._list_of_weapons: list[type[Weapon]] = [AN_94, Remington, MP40, Ray_Gun]

        self._randomize_weapon = True
        self._chosen_weapon: type[Weapon] | str | None = None
        self._render_random_weapons = False
        self._teddy_chance = 0 # Chance in percentage
        self._teddy_counter = 0

        self._random_ui = None
        self._random_name = None
        self._randomize_counter =  0    # Segundo entre frames das armas que são mostradas pela mystery box
                                        # Temos 60 frames por segundo aproximadamente por isso, demora 60 * x segundos

        path = join('Assets','Sounds','MysteryBox.mp3')
        self._sound_box = pygame.mixer.Sound(path)

        path = join('Assets','Sounds','BuySound.mp3')
        self._sound_buy = pygame.mixer.Sound(path)

        path = join('Assets','Sounds','TeddySound.mp3')
        self._sound_teddy= pygame.mixer.Sound(path)
        self._sound_teddy.set_volume(0.7)

        self._channel = None
        
        self.set_text(f'Hold E for {self.__class__.__name__.replace('_',' ')} (Cost: {self._cost})')

    def _set_active_spawn(self, spawn) -> None:
        self.__active_spawn = spawn
        self.set_position(spawn.x, spawn.y)
        self.set_rotation(spawn.rotation)
        self.set_draw_size(spawn.width, spawn.height)

    def get_spawn_image(self, spawn) -> pygame.Surface:
        return self.__box_image if spawn is self.__active_spawn else self.__teddy_image


    # ----------------------------------------
    # Load Weapons UI ------------------------

    def load_UI(self, list_of_weapons) -> pygame.Surface:
        if not list_of_weapons:
            list_of_weapons = self._list_of_weapons
            

        if self._randomize_counter <= 0:

            self._random_name = random.choice(list_of_weapons).__name__.replace('_','')
            self._randomize_counter = 30

        if len(list_of_weapons) > 1:
            self._randomize_counter -= 1

        else:
            self._random_name = list_of_weapons[0].__name__.replace('_','')


        self._random_ui = pygame.image.load(f"Assets/Images/Weapons/UI/{self._random_name}_UI.png").convert_alpha()
        self._random_ui = pygame.transform.scale_by(self._random_ui, 0.4)
        return self._random_ui


    # -----------------------------------------
    # Give random weapon ----------------------
    def give_weapon(self) -> None:

        if self._chosen_weapon != 'Teddy':
            self.set_cost(0)
            self.load_UI([self._chosen_weapon])
            self.set_text(f'Hold E for {self._chosen_weapon.__name__.replace('_',' ')}')
            self._randomize_weapon = False

        else:
            self.change_position()
            self._render_random_weapons = False

        self._is_interactable = True
        self._show_text = True



    # -----------------------------------------
    # Change box spot -------------------------

    def change_position(self) -> None:
        available_spawns = [
            spawn for spawn in self.__spawn_points
            if spawn is not self.__active_spawn
        ]
        self._channel = self._sound_teddy.play(fade_ms=1000)
        self._sound_teddy.fadeout(int(self._sound_teddy.get_length()*1000))
        self._set_active_spawn(random.choice(available_spawns))


    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player) -> None:

        if self._randomize_weapon:
            super().interact(player)

            self._channel = self._sound_box.play(fade_ms=1000)
            self._sound_box.fadeout(int(self._sound_box.get_length()*1000))
            pygame.time.set_timer(MYSTERYBOX_END, int(round(self._sound_box.get_length()*1000*0.8)), loops=1)

            number = random.randrange(0,100)

            if number <= self._teddy_chance:
                self._chosen_weapon = 'Teddy'
                self._teddy_counter = -1
            elif number <= 95:
                self._chosen_weapon = random.choice(self._list_of_weapons[:-1])
            else:
                self._chosen_weapon = Ray_Gun

            self._teddy_counter += 1
            self._is_interactable = False
            self._show_text = False
            self._render_random_weapons = True

            if self._teddy_counter <= 4:
                self._teddy_chance = 0               
            elif self._teddy_counter <= 8:
                self._teddy_chance = 15
            elif self._teddy_counter <= 13:
                self._teddy_chance = 30
            else:
                self._teddy_chance = 50



        else:
            self._randomize_counter = 0
            self._render_random_weapons = False

            if not isinstance(self._chosen_weapon, type) or not issubclass(self._chosen_weapon, Weapon):
                raise RuntimeError('Mystery Box reward is not a weapon class')
            
            player.set_weapon(self._chosen_weapon(*player.get_position()))
            if 'Speed_Cola' in player.get_perks():
                weapon = player.get_weapon()
                weapon.set_reload_time(weapon.get_reload_time() * 0.5)
                weapon.set_reload_cooldown(weapon.get_reload_cooldown() * 0.5)

            if 'InstaKill' in player._current_magics:
                weapon = player.get_weapon()
                weapon.set_dmg(float('inf'))

            
            self._randomize_weapon = True
            self._channel = self._sound_buy.play(fade_ms=1000)
            self._sound_buy.fadeout(int(self._sound_buy.get_length()*1000))

            self.set_text(f'Hold E for {self.__class__.__name__.replace('_',' ')} (Cost: {self._cost})')
            self.set_cost(950)
