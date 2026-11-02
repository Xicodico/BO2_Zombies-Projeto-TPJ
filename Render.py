import pygame

from Shot import Shot
from Player import Player


from constants import SHOT_WIDTH, PLAYER_RADIUS

class Render():
    def __init__(self, scale, width, height):
        self.__scale = scale
        self.__width = width
        self.__height = height

        self.display = pygame.display.set_mode((self.__scale * self.__width, self.__scale * self.__height))
        pygame.display.set_caption('BO2 Zombies')
        


    # ------------------------------------
    # Quit function ----------------------

    def quit(self) -> None:
        print("Game Over")
        pygame.quit()


    # ------------------------------------
    # Render function --------------------

    # ------------------------------------
    # Triangle shape ---------------------
    def triangle(self, position, length, rotation, size=1) -> list[pygame.Vector2]:
        forward = pygame.Vector2(0,size).rotate(rotation)
        right = pygame.Vector2(0,size).rotate(rotation+90) * length / 1.5

        a = position + forward * length
        b = position - forward * length - right
        c = position - forward * length + right
        return [a, b, c]



    # -------------------------------------
    # Render Shots ------------------------

    def draw_shot(self, shots: list[Shot]) -> None:
        for shot in shots:
            pygame.draw.circle(self.display, "white",center=shot.get_position(), radius=shot.get_radius(), width=SHOT_WIDTH)


    def draw_players(self, players: list[Player]) -> None:
        for player in players:
            pygame.draw.polygon(self.display, "white",
                                self.triangle(player.get_position(), PLAYER_RADIUS, player.get_rotation()), 0)

    # ------------------------------------
    # Update window ----------------------

    def update(self, players: list[Player], shots: list[Shot]) -> None:

        self.display.fill("gray20")

        self.draw_players(players)
        self.draw_shot(shots)

        pygame.display.flip()