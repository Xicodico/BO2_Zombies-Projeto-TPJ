import pygame
from Interactable import Interactable
from Player import Player


class Perks(Interactable):
    def __init__(self, x, y, rotation, width=40, height=80):
        super().__init__(x, y, rotation, width, height)

        self._cost = None
        self._color = None
        self._symbol = None

        self.set_text(f'Hold E to buy {self.__class__.__name__} (Cost: {self._cost})')


    # --------------------------------
    # Getters ------------------------

    def get_cost(self) -> int:
        return self._cost

    def get_color(self) -> str:
        return self._color


    def get_symbol(self) -> pygame.Surface:
        return self._symbol

    # --------------------------------
    # Setters ------------------------

    def set_cost(self, cost) -> None:
        self._cost = cost
        self.set_text(f'Hold E to buy {self.__class__.__name__} (Cost: {self._cost})')

    def set_color(self, color) -> None:
        self._color = color

    def set_symbol(self, symbol: pygame.Surface):
        self._symbol = symbol



    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player):
        if player.get_points() >= self._cost:
            player.set_points(player.get_points() - self._cost)
            print(f'Interacted with  {self.__class__.__name__}')




class Jugger_Nog(Perks):
    def __init__(self, x, y, rotation, width=40, height=80):
        super().__init__(x, y, rotation, width, height)

        self._color = 'red'
        self.set_cost(2500)
        self._symbol = None


class Speed_Cola(Perks):
    def __init__(self, x, y, rotation, width=10, height=40):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(3000)
        self._symbol = None


class Quick_Revive(Perks):
    def __init__(self, x, y, rotation, width=10, height=40):
        super().__init__(x, y, rotation, width, height)
        self.set_cost(1500)
        self._symbol = None


class Double_Tap(Perks):
    def __init__(self, x, y, rotation, width=10, height=40):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(2000)
        self._symbol = None


class Stamina_Up(Perks):
    def __init__(self, x, y, rotation, width=10, height=40):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(2000)
        self._symbol = None