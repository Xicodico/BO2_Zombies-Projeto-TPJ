import pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT

class Camera():
    def __init__(self):
        self.x = 0
        self.y = 0

    def follow(self, pos):
        self.x = pos[0] - SCREEN_WIDTH / 2
        self.y = pos[1] - SCREEN_HEIGHT / 2