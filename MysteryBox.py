import pygame
import random

from os.path import join
from Interactable import Interactable
from Player import Player
from WeaponsList import *


MYSTERYBOX = pygame.USEREVENT + 1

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

        x, y = self.get_position()
        self.__list_of_weapons = [AN_94(x, y), Remington(x, y), Ray_Gun(x, y), MP40(x, y)]

        self.__randomize_weapon = True
        self._chosen_weapon = None


        path = join('SoundEffects','MysteryBox.mp3')
        pygame.mixer.init()

        self._sound = pygame.mixer.Sound(path)
        self._channel = None

        path = join('PerkImages','MysteryBox_Image.png')
        self._image = pygame.image.load(path)

        self.set_text(f'Hold E for {self.__class__.__name__.replace('_',' ')} (Cost: {self._cost})')

    def _set_active_spawn(self, spawn) -> None:
        self.__active_spawn = spawn
        self.set_position(spawn.x, spawn.y)
        self.set_rotation(spawn.rotation)
        self.set_draw_size(spawn.width, spawn.height)

    def get_spawn_image(self, spawn) -> pygame.Surface:
        if not any(spawn is spawn_point for spawn_point in self.__spawn_points):
            raise ValueError("Spawn point does not belong to this Mystery Box.")
        return self.__box_image if spawn is self.__active_spawn else self.__teddy_image


    def get_image(self) -> pygame.Surface:
        return self._image


    # ----------------------------------------
    # Load Weapons UI ------------------------

    def load_UI(self, weapon_list: list[Weapon]) -> None:
        name = random.choice(weapon_list).__class__.__name__.replace('_','')
        ui = pygame.image.load(f"WeaponImages/UI/{name}_UI.png").convert_alpha()
        return ui


    # -----------------------------------------
    # Give random weapon ----------------------
    def give_weapon(self) -> None:
        if self._chosen_weapon != 'Teddy':
            self.set_cost(0)
            self.load_UI([self._chosen_weapon])
            self.set_text(f'Hold E for {self._chosen_weapon.__class__.__name__.replace('_',' ')}')

        else:
            self.change_position()

        self._is_interactable = True
        self._show_text = True
        self.__randomize_weapon = True

    # -----------------------------------------
    # Change box spot -------------------------

    def change_position(self) -> None:
        available_spawns = [
            spawn for spawn in self.__spawn_points
            if spawn is not self.__active_spawn
        ]
        self._set_active_spawn(random.choice(available_spawns))


    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player) -> None:

        if self.__randomize_weapon:
            super().interact(player)
            self._channel = self._sound.play(fade_ms=1000)
            pygame.time.set_timer(MYSTERYBOX, int(round(self._sound.get_length()*1000*0.8)), loops=1)
            self.__list_of_weapons = []
            self._chosen_weapon = random.choice(self.__list_of_weapons + ['Teddy'])
            print(self._chosen_weapon)
            self._is_interactable = False
            self._show_text = False

        else:
            player.set_weapon(self._chosen_weapon)
            self.set_cost(950)
            self.__randomize_weapon = True
            self.set_text(f'Hold E for {self.__class__.__name__.replace('_',' ')} (Cost: {self._cost})')