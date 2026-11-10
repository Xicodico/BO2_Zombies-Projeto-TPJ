import pygame

class Zombie():
    def __init__(self, x: float, y: float):
        self._health = 100
        
        self._isRunning = False
        self._direction = tuple[int,int] = (0,0)
