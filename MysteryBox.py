import pygame
import random

from os.path import join
from Interactable import Interactable
from Player import Player
from WeaponsList import *


MYSTERYBOX = pygame.USEREVENT + 1

class Mystery_Box(Interactable):
    def __init__(self, x, y, rotation, width=180, height=100):
        super().__init__(x, y, rotation, width, height)


        self.set_cost(950)

        self.__list_of_weapons = [AN_94(x,y), Remington_870_MCS(x,y)]
        self.__spawn_points: list[tuple[float,float]] = []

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


    # -----------------------------------------
    # Give random weapon ----------------------
    def give_weapon(self) -> None:
        self._is_interactable = True
        self._show_text = True

        self.set_text(f'Hold E for {self._chosen_weapon.__class__.__name__.replace('_',' ')}')


    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player) -> None:

        if self.__randomize_weapon:
            super().interact(player)
            self._channel = self._sound.play(fade_ms=1000)
            pygame.time.set_timer(MYSTERYBOX, self._sound.get_length()*1000*0.9)
            self._chosen_weapon = random.choice(self.__list_of_weapons)
            

        else:
            player.set_weapon(self._chosen_weapon)
            print('Current weapon: ', player.get_weapon())

            self.__randomize_weapon = True