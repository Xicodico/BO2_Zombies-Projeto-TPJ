import pygame
from constants import SHOT_RADIUS


class Weapon():
    def __init__(self):
        pass




class Shot():
    def __init__(self, x: float, y: float):
        self.__position = (x,y)
        self.__radius = SHOT_RADIUS
        self.__velocity = (0,0)


    # ------------------------------------
    # Getters ---------------------------

    def get_position(self) -> tuple[float,float]:
        return self.__position

    def get_velocity(self) -> tuple[float,float]:
        return self.__velocity

    def get_radius(self) -> float:
        return self.__radius

    # ----------------------------------

    def set_velocity(self, velocity) -> None:
        self.__velocity = velocity



    # -------------------------------
    # Update ------------------------

    def update(self, dt) -> None:
        self.__position = (self.__position[0] + self.__velocity[0] * dt, \
                            self.__position[1] + self.__velocity[1] * dt)