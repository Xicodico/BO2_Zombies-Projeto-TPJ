import pygame

from Player import Player

from os.path import join

class Magic():
    def __init__(self, x: float, y: float, radius:float):
        self._x = x
        self._y = y
        self._radius = radius

        self._symbol = None # Corresponde ao Símbolo que aparece depois no player UI da perk
                            # que acabou de apanhar


        path = join('SoundEffects','Machine_Jingle',self.__class__.__name__.replace('_','') + '_Jingle.mp3')
        self._sound = pygame.mixer.Sound(path)

        self._channel = self._sound.play(loops=-1)
        if self._channel is not None:
            self._channel.set_volume(0.0)


    # Getters -----------------------
    def get_position(self) -> tuple[float, float]:
        return (self._x, self._y)

    def get_radius(self) -> float:
        return self._radius


    # Setters ------------------------
    def set_positions(self, pos: tuple[float, float]) -> None:
        self._x , self._y = pos

    def set_radius(self, radius) -> None:
        self._radius = radius


    # Give magic to player ---------------
    def give_magic(self, player: Player) -> None:
        player.add_magic(self.__class__.__name__.replace('_',''))
        player.add_magic_UI(self._symbol)



class InstaKill(Magic):
    def __init__(self, x, y, radius):
        super().__init__(x, y, radius)


class Double_Points