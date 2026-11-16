from Interactable import Interactable

class Door(Interactable):
    def __init__(self, x, y, rotation, width, height, cost, opens_zone, sprite):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(cost)

        self._opened = False
        self._opens_zone = opens_zone
        self._sprite = sprite