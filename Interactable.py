import pygame

class Interactable():
    def __init__(self, x:float, y:float, rotation:float, width:int, height:int):

        self._x = x
        self._y = y
        self._rotation = rotation

        self._width = width
        self._height = height
        self._radius = None

        self._color = ''
        self._text = ''

        self._is_interactable = True
        self._show_text = False

        

    # -----------------------------------------
    # Getters ----------------------------------

    def get_position(self) -> tuple[float,float]:
        return (self._x, self._y)

    def get_rotation(self) -> float:
        return self._rotation

    def get_draw_size(self) -> tuple[int,int]:
        return (self._width, self._height)

    def get_color(self) -> str:
        return self._color

    def get_text(self) -> str:
        return self._text
    
    def get_radius(self):
        return self._radius

    def get_show_text(self) -> bool:
        return self._show_text

    def get_is_interactable(self) -> bool:
        return self._is_interactable

    def get_cost(self) -> int:
        return NotImplementedError()

    def get_color(self) -> str:
        raise NotImplementedError()

    def get_image(self) -> pygame.Surface:
        raise NotImplementedError()

    def get_player_perk_image(self) -> pygame.Surface:
        raise NotImplementedError()


    # -------------------------------------------
    # Setters -----------------------------------

    def set_position(self, x, y) -> None:
        self._x, self._y =  x, y

    def set_rotation(self, rotation) -> None:
        self._rotation = rotation

    def set_draw_size(self, width, height) -> None:
        self._width, self._height = width, height

    def set_color(self, color) -> None:
        self._color = color

    def set_is_interactable(self, is_interactable) -> None:
        self._is_interactable = is_interactable

    def set_show_text(self, show_text: bool) -> None:
        self._show_text = show_text

    def set_text(self, text: str) -> None:
        self._text = text

    def set_image(self, img: pygame.Surface) -> None:
        raise NotImplementedError()

    def set_player_perk_image(self, img: pygame.Surface) -> None:
        raise NotImplementedError()

    # --------------------------------------------
    # Interact Function --------------------------

    def interact(self, player):
        raise NotImplementedError()