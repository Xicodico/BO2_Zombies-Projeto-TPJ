import pygame

from Shot import Shot
from Player import Player


from constants import SHOT_WIDTH, PLAYER_RADIUS

class Render():
    def __init__(self, scale, width, height):
        self.__scale = scale
        self.__width = width
        self.__height = height
        self.__dt = 0.0

        self.display = pygame.display.set_mode((self.__scale * self.__width, self.__scale * self.__height))


    # Setter and Getters -----------------

    def get_dt(self) -> float:
         return self.__dt

    def set_dt(self, dt) -> None:
         self.__dt = dt

    # ------------------------------------
    # Quit function ----------------------

    def quit(self) -> None:
        print("Game Over")
        pygame.quit()


    # ------------------------------------
    # Render function --------------------

    # ------------------------------------
    # Triangle shape ---------------------
    def triangle(self, position, length, size) -> list[pygame.Vector2]:
        forward = pygame.Vector2(0,size).rotate(180)
        right = pygame.Vector2(0,size).rotate(90) * length / 1.5

        a = position + forward * length
        b = position - forward * length - right
        c = position - forward * length + right
        return [a, b, c]



    # -------------------------------------
    # Render Shots ------------------------

    def draw_shot(self, shots: list[Shot]) -> None:
        for shot in shots:
            pygame.draw.circle(self.display, "white",shot.position, shot.radius, width=SHOT_WIDTH)


    def draw_players(self, players: list[Player]) -> None:
        for player in players:
            pygame.draw.polygon(self.display, "white", self.triangle(player.position, PLAYER_RADIUS,1), 0)

    # ------------------------------------
    # Update window ----------------------

    def update(self, clock: pygame.time.Clock, players, shots) -> None:

        self.display.fill("darkslategrey")

        
        self.draw_players(players)
        self.draw_shot(shots)

        pygame.display.flip()
        self.set_dt(clock.tick(30) / 1000)