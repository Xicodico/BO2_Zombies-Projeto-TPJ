import pygame

from Player import Player
from Shot import Shot


from constants import SCREEN_SCALE

class GameObject():

    def __init__(self, player: list[Player], shots: list[Shot],
                  zombies=[], Interactable=[], Non_Interactable=[]) -> None:
        
        self.__players: list[Player] = [player]
        self.__shots: list[Shot] = shots
        self.__clock = pygame.time.Clock()

        



    def get_clock(self) -> pygame.time.Clock:
        return self.__clock


    def running(self) -> bool:
        return True


    def update(self) -> None:
        for player in self.__players:
            player.update()

        pass