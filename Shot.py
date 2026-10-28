import pygame
from circleshape import CircleShape
from constants import SHOT_RADIUS, LINE_WIDTH

class Shot(CircleShape):
    def __init__(self, x: float, y: float):
        super().__init__(x,y,SHOT_RADIUS)

    def update(self, dt) -> None:
        self.position += self.velocity * dt
    