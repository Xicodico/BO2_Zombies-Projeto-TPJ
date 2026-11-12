import pygame
from Animation import ZombieAnimation
from constants import *

class Zombie():
    def __init__(self, x: float, y: float, sprite):
        self._health = 100
        self._radius = 0
        self._isRunning = False
        self._direction: tuple[int,int] = (0,0)
        self._sprite = sprite
        self._x, self._y = x, y
        self.__rotation = 0.0
        self._spriteSheet = pygame.image.load(sprite).convert_alpha()
        frames = [self._spriteSheet.subsurface(i * ZOMBIE_SPRITE_FRAME,
                                                     0,
                                                     ZOMBIE_SPRITE_FRAME,
                                                     ZOMBIE_SPRITE_FRAME) for i in range(1)]
        self._anim = ZombieAnimation(frames)
        
        
        #for prototypes later........
    """     def clone(self, x, y) -> "Zombie":
            z = Zombie(x, y, self._sprite) 
            z._health = self._health
            return z """

    #getters
    def get_health(self) -> int:
        return self._health

    def get_position(self) -> int:
        return (self._x, self._y)

    def get_rotation(self) -> float:
            return self.__rotation

    #setters
    def set_zombie_health(self, health) -> None:
        self._health = health

    def set_rotation(self, rotation) -> None:
            self.__rotation = rotation


    #methods

    def update(self, dt, players):
        pass