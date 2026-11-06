import pygame

from Shot import Shot
from Player import Player
from Interactable import Interactable


from constants import SHOT_WIDTH, PLAYER_RADIUS, LINE_WIDTH

class Render():
    def __init__(self, scale, width, height):
        self.__scale = scale
        self.__width = width
        self.__height = height

        self.display = pygame.display.set_mode((self.__scale * self.__width, self.__scale * self.__height))
        pygame.display.set_caption('BO2 Zombies')

        pygame.font.init()
        self.font = pygame.font.Font(pygame.font.get_default_font(), 18)
        text_surf = self.font.render('text',True,'red')
        self.display.blit(text_surf, (0,0))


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

    def draw_interactable(self, interactables: list[Interactable]):
        for interactable in interactables:
            int_x, int_y = interactable.get_position()
            int_w, int_h = interactable.get_draw_size()

            if interactable.get_radius():
                pygame.draw.circle(self.display, interactable.get_color(),center=interactable.get_position(), radius=interactable.get_radius(), width=LINE_WIDTH)
            else:
                pygame.draw.rect(self.display, interactable.get_color(), (self.__scale * int_x,
                                        self.__scale * int_y,
                                        self.__scale * int_w, self.__scale * int_h))

            if interactable.get_show_text():
                text_surface = self.font.render(interactable.get_text().replace('_',''), True, 'lightgoldenrod1')
                self.display.blit(text_surface, dest=(self.__scale*int_x-2*int_w,self.__scale *(int_y+int_h)))

    # ------------------------------------
    # Update window ----------------------

    def update(self, players: list[Player], shots: list[Shot], interactables: list[Interactable]) -> None:

        self.display.fill("gray20")

        self.draw_players(players)
        self.draw_shot(shots)
        self.draw_interactable(interactables)

        pygame.display.flip()