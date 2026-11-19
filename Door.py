import pygame
from Player import Player
from Interactable import Interactable

from os.path import join

class Door(Interactable):
    def __init__(self, x, y, rotation, width, height, cost, opens_zone):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(cost)

        pygame.mixer.init()
        path = join('SoundEffects','BuySound.mp3')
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
        self._sound_buy.fadeout(int(self._sound_buy.get_length()*1000))