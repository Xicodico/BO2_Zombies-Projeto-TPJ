import pygame
import random

from os.path import join
from Interactable import Interactable
from Player import Player
from WeaponsList import *


MYSTERYBOX = pygame.USEREVENT + 1

class Mystery_Box(Interactable):
    def __init__(self, x, y, rotation, width=180, height=100, spawn_points= []):
        super().__init__(x, y, rotation, width, height)


        self.set_cost(950)

        self.__list_of_weapons = [AN_94(x,y), Remington(x,y), Ray_Gun(x,y), MP40(x,y)]
        self.__spawn_points: list[tuple[float,float]] = spawn_points

        self.__randomize_weapon = True
        self._chosen_weapon = None


        path = join('SoundEffects','MysteryBox.mp3')
        pygame.mixer.init()

        self._sound = pygame.mixer.Sound(path)
        self._channel = None

        path = join('PerkImages','MysteryBox_Image.png')
        self._image = pygame.image.load(path)

        self.set_text(f'Hold E for {self.__class__.__name__.replace('_',' ')} (Cost: {self._cost})')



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
        self.set_cost(0)
        self._is_interactable = True
        self.__randomize_weapon = False
        self.load_UI([self._chosen_weapon])
        self.set_text(f'Hold E for {self._chosen_weapon.__class__.__name__.replace('_',' ')}')


    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player) -> None:

        if self.__randomize_weapon:
            super().interact(player)
            self._channel = self._sound.play(fade_ms=1000)
            pygame.time.set_timer(MYSTERYBOX, int(round(self._sound.get_length()*1000*0.8)))
            self._chosen_weapon = random.choice(self.__list_of_weapons)
            self._is_interactable = False
            

        else:
            player.set_weapon(self._chosen_weapon)
            self.set_cost(950)
            self.__randomize_weapon = True
            self.set_text(f'Hold E for {self.__class__.__name__.replace('_',' ')} (Cost: {self._cost})')