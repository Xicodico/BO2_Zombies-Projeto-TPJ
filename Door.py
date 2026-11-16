import pygame
from Player import Player
from Interactable import Interactable

class Door(Interactable):
    def __init__(self, x, y, rotation, width, height, cost, opens_zone):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(cost)

        self._opened = False
        self._opens_zone = opens_zone

    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player) -> None:
        super().interact(player)
        self._is_interactable = False
        self._show_text = False
        self._opened = True

        print(f'Door opened at zone {self._opens_zone}')