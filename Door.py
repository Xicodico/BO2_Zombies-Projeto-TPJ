import pygame
from Player import Player
from Interactable import Interactable

from os.path import join

class Door(Interactable):
    def __init__(self, x, y, rotation, width, height, cost, opens_zone):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(cost)

        path = join('SoundEffects','BuySound.mp3')
        pygame.mixer.init()
        self._sound_buy = pygame.mixer.Sound(path)

        self._opened = False
        self._opens_zone = opens_zone

    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player) -> None:
        super().interact(player)
        self._is_interactable = False
        self._show_text = False
        self._opened = True

        self._channel = self._sound_buy.play(fade_ms=1000)

        print(f'Door opened at zone {self._opens_zone}')