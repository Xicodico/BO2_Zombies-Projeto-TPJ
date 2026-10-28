import pygame

from Player import Player
from Shot import Shot


from constants import SCREEN_SCALE

class GameObject():

    def __init__(self, players: list[Player], shots= [],
                  zombies=[], Interactable=[], Non_Interactable=[]) -> None:
        
        self.__players: list[Player] = players
        self.__clock = pygame.time.Clock()
        self.__dt = 0.0

        
    # -----------------------------------------
    # Getters ---------------------------------

    def get_dt(self) -> float:
         return self.__dt

    def get_clock(self) -> pygame.time.Clock:
        return self.__clock


    # -----------------------------------------
    # Seters ----------------------------------


    def set_dt(self, dt) -> None:
         self.__dt = dt

    # ------------------------------------------
    # Game Running -----------------------------


    def running(self) -> bool:
        return True


    # ------------------------------------------
    # Update Game Object -----------------------


    def update(self) -> None:
        for player in self.__players:
            player.update(self.__dt)

            for shot in player.get_shots():
                shot.update(self.__dt)


        self.__dt = self.__clock.tick(60) / 1000