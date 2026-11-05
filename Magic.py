from Interactable import Interactable

class Magic(Interactable):
    def __init__(self, x, y, rotation, width, height, radius:float):
        super().__init__(x, y, rotation, width, height)

        self._radius = radius



    def get_radius(self) -> float:
        return self._radius

    def set_radius(self, radius) -> None:
        self._radius = radius