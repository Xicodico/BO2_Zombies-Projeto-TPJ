import pygame
import pytmx

from ShotSystem import Shot, Weapon
from Player import Player
from Interactable import Interactable
from Camera import Camera


from constants import *

""" from constants import SHOT_WIDTH, PLAYER_RADIUS, LINE_WIDTH, PERK_RENDER_SIZE, SHOT_RADIUS, \
                      POINTS_POS_X, POINTS_POS_Y, PERK_POS_X, PERK_POS_Y, \
                      FONT_BULLET_COUNT_SIZE, FONT_INTERACTABLE_SIZE, FONT_POINTS_SIZE, \
                      FONT_ROUND_SIZE, FONT_WEAPON_NAME_SIZE, \
                      WEAPON_POS_X, WEAPON_POS_Y, \
                      BULLET_COUNT_POS_X, BULLET_COUNT_POS_Y """

class Render():
    def __init__(self, scale, width, height):
        self.__scale = scale
        self.__width = width
        self.__height = height

        self.display = pygame.display.set_mode((self.__scale * self.__width, self.__scale * self.__height))
        pygame.display.set_caption('BO2 Zombies')

        pygame.font.init()
        self.font_interactables = pygame.font.Font(pygame.font.get_default_font(), FONT_INTERACTABLE_SIZE)
        self.font_points = pygame.font.Font(pygame.font.get_default_font(), FONT_POINTS_SIZE)
        self.font_round = pygame.font.Font(pygame.font.get_default_font(), FONT_ROUND_SIZE)
        self.font_bullet_count = pygame.font.Font(pygame.font.get_default_font(), FONT_BULLET_COUNT_SIZE)
        self.font_weapon_name = pygame.font.Font(pygame.font.get_default_font(), FONT_WEAPON_NAME_SIZE)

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

    def draw_weapon(self, weapon: Weapon) -> None:


        text_surface = self.font_weapon_name.render(weapon.__class__.__name__.replace('_',''),
                                                      True, 'whitesmoke')
        self.display.blit(text_surface, dest=(self.__scale * WEAPON_POS_X, self.__scale * WEAPON_POS_Y))


        text_surface = self.font_bullet_count.render(f'{weapon.get_curr_magazine()} / {weapon.get_rest_ammo()}',
                                                        True, 'whitesmoke')
        self.display.blit(text_surface, dest=(self.__scale * BULLET_COUNT_POS_X,
                                              self.__scale * BULLET_COUNT_POS_Y))



        shots = weapon.get_bullets()
        if shots:
            self.draw_shot(shots)



    def draw_players(self, players: list[Player], camera: Camera) -> None:
        for player in players:
            px, py = player.get_position()
            screen_pos = pygame.Vector2(px - camera.x, py - camera.y)
            pygame.draw.polygon(self.display, "white",
                                self.triangle(screen_pos, PLAYER_RADIUS, player.get_rotation()), 0)

            text_surface = self.font_points.render(str(player.get_points()), True, 'whitesmoke')
            self.display.blit(text_surface, dest=( POINTS_POS_X * self.__scale,
                                                   POINTS_POS_Y * self.__scale))


            self.draw_weapon(player._weapon)

            if player._weapon.get_reloading():
                pygame.draw.circle(self.display, 'darkolivegreen2',
                                 center=(player.get_position()[0] - PLAYER_RADIUS - 10, \
                                 player.get_position()[1] - PLAYER_RADIUS - 10)
                                 , radius=SHOT_RADIUS*2, width=LINE_WIDTH)


            for counter, perk in enumerate(player._current_perks_UI):

                new_img = pygame.transform.scale(perk,
                                                (self.__scale * PERK_RENDER_SIZE,
                                                 self.__scale * PERK_RENDER_SIZE))
                
                self.display.blit(new_img, dest=(self.__scale * 
                ( PERK_POS_X + (PERK_RENDER_SIZE * (counter-1) ) ),
                                                 self.__scale * PERK_POS_Y))

    def draw_interactable(self, interactables):
        for interactable in interactables:
            int_x, int_y = interactable.x, interactable.y
            int_w, int_h = interactable.width, interactable.height

            

    """ def draw_interactable(self, interactables: list[Interactable]):
        for interactable in interactables:
            int_x, int_y = interactable.get_position()
            int_w, int_h = interactable.get_draw_size()

            if interactable.get_radius():
                pygame.draw.circle(self.display, interactable.get_color(),center=interactable.get_position(), radius=interactable.get_radius(), width=LINE_WIDTH)
            else:
                new_img = pygame.transform.scale(interactable.get_image(),
                                                 (self.__scale * int_w, self.__scale * int_h))

                self.display.blit(new_img, dest=(self.__scale * int_x,
                                                self.__scale * int_y))

            if interactable.get_show_text():
                text_surface = self.font_interactables.render(interactable.get_text().replace('_',''), True, 'lightgoldenrod1')
                self.display.blit(text_surface, dest=(self.__scale*(int_x-int_w),self.__scale *(int_y+int_h))) """

    # ------------------------------------
    # Update window ----------------------

    def update(self, players: list[Player], shots: list[Shot], interactables: list[Interactable], town_map, camera: Camera) -> None:

        self.display.fill("gray20")

        for layer in town_map.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, image in layer.tiles():
                    self.display.blit(image, (x * town_map.tilewidth - camera.x, y * town_map.tileheight - camera.y))
            elif isinstance(layer, pytmx.TiledObjectGroup):
                for obj in layer:
                    if obj.image:                      
                        self.display.blit(obj.image, (obj.x - camera.x, obj.y - camera.y))
        
        walls = [pygame.Rect(o.x, o.y, o.width, o.height)
                for o in town_map.get_layer_by_name('Collision') if not hasattr(o, 'points')]
        doors = list(town_map.get_layer_by_name('Doors'))
        perks = list(town_map.get_layer_by_name('Machines'))
        interactables = None
        interactables = doors + perks

        self.draw_players(players, camera)
        self.draw_shot(shots)
        self.draw_interactable(interactables) #process interactables.. 

        pygame.display.flip()