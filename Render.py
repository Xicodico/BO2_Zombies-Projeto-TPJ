from __future__ import annotations

from typing import TYPE_CHECKING

import pygame
import pytmx

from ShotSystem import Shot, Weapon
from Player import Player
from Zombie import Zombie
from Interactable import Interactable
from Camera import Camera
from Door import Door


from MysteryBox import Mystery_Box

if TYPE_CHECKING:
    from GameObject import GameObject

from States import Paused


from constants import *

from constants import SHOT_WIDTH, PLAYER_RADIUS, LINE_WIDTH, PERK_RENDER_SIZE, SHOT_RADIUS, \
                      POINTS_POS_X, POINTS_POS_Y, PERK_POS_X, PERK_POS_Y, \
                      FONT_BULLET_COUNT_SIZE, FONT_INTERACTABLE_SIZE, FONT_POINTS_SIZE, \
                      FONT_ROUND_SIZE, FONT_WEAPON_NAME_SIZE, \
                      WEAPON_POS_X, WEAPON_POS_Y, \
                      BULLET_COUNT_POS_X, BULLET_COUNT_POS_Y, \
                      FONT_PAUSED_SIZE, FONT_PAUSED_OPTIONS_SIZE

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


    # -------------------------------------
    # Render Shots ------------------------

    def draw_shot(self, shots: list[Shot], camera: Camera) -> None:
        for shot in shots:
            shot_x, shot_y = shot.get_position()
            screen_pos = (shot_x - camera.x, shot_y - camera.y)
            pygame.draw.circle(self.display, "white", center=screen_pos,
                               radius=shot.get_radius(), width=SHOT_WIDTH)

    def draw_weapon(self, weapon: Weapon, camera: Camera) -> None:
        text_surface = self.font_weapon_name.render(weapon.__class__.__name__.replace('_',''),
                                                      True, 'whitesmoke')
        self.display.blit(text_surface, dest=(self.__scale * WEAPON_POS_X, self.__scale * WEAPON_POS_Y))


        text_surface = self.font_bullet_count.render(f'{weapon.get_curr_magazine()} / {weapon.get_rest_ammo()}',
                                                        True, 'whitesmoke')
        self.display.blit(text_surface, dest=(self.__scale * BULLET_COUNT_POS_X,
                                              self.__scale * BULLET_COUNT_POS_Y))

        shots = weapon.get_bullets()
        if shots:
            self.draw_shot(shots, camera)

    def draw_zombies(self, zombies: list[Zombie], gameObject, camera: Camera) -> None:
        for zombie in zombies:
            px, py = zombie.get_position()
            screen_pos = pygame.Vector2(px - camera.x, py - camera.y)
            frame = zombie._anim.image().copy()
            rotate = pygame.transform.rotate(frame, -zombie.get_rotation())
            rect = rotate.get_rect(center=(px - camera.x, py - camera.y))
            self.display.blit(rotate, rect)

    def draw_players(self, players: list[Player], gameObject) -> None:
        for player in players:
            px, py = player.get_position()
            camera = player.get_camera()
            screen_pos = pygame.Vector2(px - camera.x, py - camera.y)

            frame = player._animation.image().copy()
            wep = player.get_weapon()
            gun_index = 5 if player._shoot_timer > 0 else 0
            frame.blit(wep.get_frame(gun_index), (0, 0))
            rotate = pygame.transform.rotate(frame, -player.get_rotation())

            rect = rotate.get_rect(center=(px - camera.x, py - camera.y))
            self.display.blit(rotate, rect)

            """ pygame.draw.polygon(self.display, "white",
                                self.triangle(screen_pos, PLAYER_RADIUS, player.get_rotation()), 0) """

            text_surface = self.font_points.render(str(player.get_points()), True, 'whitesmoke')
            self.display.blit(text_surface, dest=( POINTS_POS_X * self.__scale,
                                                   POINTS_POS_Y * self.__scale))


            camera = player.get_camera()
            self.draw_weapon(player._weapon, camera)

            if player._weapon.get_reloading():
                pygame.draw.circle(self.display, 'darkolivegreen2',
                                 center=(screen_pos.x - PLAYER_RADIUS - 10, \
                                 screen_pos.y - PLAYER_RADIUS - 10)
                                 , radius=SHOT_RADIUS*2, width=LINE_WIDTH)


            for counter, perk in enumerate(player._current_perks_UI):

                new_img = pygame.transform.scale(perk,
                                                (self.__scale * PERK_RENDER_SIZE,
                                                 self.__scale * PERK_RENDER_SIZE))
                
                self.display.blit(new_img, dest=(self.__scale * 
                ( PERK_POS_X + (PERK_RENDER_SIZE * (counter-1) ) ),
                                                 self.__scale * PERK_POS_Y))

            #draw wave - shouldnt be here : ) but the hud is so.............
            text_surface = self.font_interactables.render(f'Wave : {gameObject._round}' , True, 'lightgoldenrod1')
            self.display.blit(text_surface, dest=(SCREEN_WIDTH-200,
                                                  SCREEN_HEIGHT-300))
            

    def draw_interactable(self, interactables: list[Interactable], camera: Camera):
        for interactable in interactables:
            if interactable.get_show_text():
                int_x, int_y = interactable.get_position()
                int_w, int_h = interactable.get_draw_size()

                text_surface = self.font_interactables.render(interactable.get_text().replace('_',''), True, 'lightgoldenrod1')
                self.display.blit(text_surface, dest=(self.__scale * (int_x-int_w-camera.x),
                                                      self.__scale * (int_y+int_h-camera.y)))

            if isinstance(interactable, Mystery_Box) and interactable._render_random_weapons:
                int_x, int_y = interactable.get_position()
                int_w, int_h = interactable.get_draw_size()

                if interactable._randomize_weapon:
                    self.display.blit(interactable.load_UI(interactable._list_of_weapons),
                                      dest=(self.__scale * (int_x-camera.x),
                                            self.__scale * (int_y-int_h-camera.y)))

                else: 
                     self.display.blit(interactable.load_UI([interactable._chosen_weapon]),
                                       dest=(self.__scale * (int_x-camera.x),
                                             self.__scale * (int_y-int_h-camera.y)))
    # ------------------------------------
    # Update window ----------------------

    def update(
        self,
        players: list[Player],
        interactables: list[Interactable],
        town_map,
        mystery_box: Mystery_Box,
        game_object: GameObject
    ) -> None:

        self.display.fill("gray20")

        #isto da render do mapa todo de frame a frame - problema a resolver
        for player in players:
            for layer in town_map.visible_layers:
                if isinstance(layer, pytmx.TiledTileLayer):
                    for x, y, image in layer.tiles():
                        self.display.blit(image, (x * town_map.tilewidth - player.get_camera().x, y * town_map.tileheight - player.get_camera().y))
                elif isinstance(layer, pytmx.TiledObjectGroup):
                    
                    for obj in layer:
                        if layer.name == 'Mystery Box':
                            image = mystery_box.get_spawn_image(obj)
                        elif layer.name == 'Doors':
                            if obj.name not in game_object._opened_zones:
                                image = obj.image
                            else:
                                image = None
                        else:
                            image = obj.image

                        if image:
                            self.display.blit(image, (obj.x - player.get_camera().x, obj.y - player.get_camera().y))
        

        
        self.draw_zombies(game_object._zombies, game_object, players[0].get_camera())
        self.draw_players(players, game_object)
        if players:
            self.draw_weapon(players[0].get_weapon(), players[0].get_camera())

        if interactables:
            self.draw_interactable(interactables, players[0].get_camera())

        # render pause screen
        if isinstance(game_object.get_state(), Paused):
            game_object.get_state().pauseMenu.draw(self.display)

        pygame.display.flip()