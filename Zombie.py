from __future__ import annotations

from typing import TYPE_CHECKING

import pygame
from Animation import ZombieAnimation
from constants import *
from FSM import FSM
from States import ZombieState, Chase, Attack, Dead
import random

if TYPE_CHECKING:
    from Player import Player

chase, attack, dead = Chase(), Attack(), Dead()
rules = {
     (chase, "attack"): attack,
     (attack, "chase"): chase,
     (chase, "die"): dead,
     (attack, "die"): dead,
}

class Zombie():
    def __init__(self, x: float, y: float, sprite, health = 100):

        self._fsm = FSM(chase, rules, self)
        self._zombie_speed = NORMAL_ZOMBIE_SPEED
        self._is_sprinting = False
        self._players: list[Player] = None
        self._dt = None
        
        self._health = health
        self._radius = 0
        self._isRunning = False
        self._direction: tuple[int,int] = (0,0)
        self._velocity = 0.0
        self._sprite = sprite
        self._position = (x,y)
        self._velocity = 0.0
        self.__rotation = 0.0
        self._spriteSheet = pygame.image.load(sprite).convert_alpha()

        size = self._spriteSheet.get_height()
        frames = [self._spriteSheet.subsurface(i * size,
                                                     0,
                                                     size,
                                                     size) for i in range(3)]
        self._anim = ZombieAnimation(frames)
        
        
        #for prototypes later........
    """     def clone(self, x, y) -> "Zombie":
            z = Zombie(x, y, self._sprite) 
            z._health = self._health
            return z """

    #getters
    def get_health(self) -> int:
        return self._health

    def get_position(self) -> tuple[float,float]:
        return self._position

    def get_direction(self) -> tuple[int, int]:
        return self._direction

    def get_rotation(self) -> float:
        return self.__rotation

    def get_players(self) -> list[Player]:
         return self._players

    #setters
    def set_health(self, health) -> None:
        self._health = health

    def set_rotation(self, rotation) -> None:
        self.__rotation = rotation
    
    def set_direction(self, dir) -> None:
         self._direction = dir

    def set_direction(self, direction) -> None:
        self._direction = direction
        self._velocity = 2*self._zombie_speed if self._is_sprinting else self._zombie_speed
    
    #methods
    def mul_velocity(self, dt) -> tuple[float,float]:
        return ( self._direction[0] * self._velocity * dt , \
                    self._direction[1] * self._velocity * dt)
    
    def move(self, dt):
         direction = self.mul_velocity(dt)
         x = self._position[0] + direction[0]
         y = self._position[1] + direction[1]
         self._position = (x,y)
         self._anim.update(dt)


    def update(self, dt, players):
        if(self._players == None):
            self._players = players
            self._dt = dt

        if self._health <= 0:
            self._fsm.tick("die")
        else:
            self._fsm.tick("chase")
        #  check if close to player to tick attack! 