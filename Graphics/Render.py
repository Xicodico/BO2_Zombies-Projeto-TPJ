from __future__ import annotations

from typing import TYPE_CHECKING

import pygame
import pytmx

from Weapons.ShotSystem import Shot, Weapon
from Entities.Player import Player
from Entities.Zombie import Zombie
from Interactables.Interactable import Interactable
from Graphics.Camera import Camera
from PowerUps.Magic import Magic


from Interactables.MysteryBox import Mystery_Box

if TYPE_CHECKING:
    from Core.GameObject import GameObject

from Core.States import Paused, Playing, Finish
from UI.UI import HUD


from constants import *

from constants import SHOT_WIDTH, PLAYER_RADIUS, LINE_WIDTH, SHOT_RADIUS, FONT_INTERACTABLE_SIZE

class Render():
    def __init__(self, scale, width, height):
        self.__scale = scale
        self.__width = width
        self.__height = height

        self.display = pygame.display.set_mode((self.__scale * self.__width, self.__scale * self.__height))
        pygame.display.set_caption('BO2 Zombies')

        pygame.font.init()
        self.font_interactables = pygame.font.Font(pygame.font.get_default_font(), FONT_INTERACTABLE_SIZE)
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
            pygame.draw.circle(self.display, shot.get_color(), center=screen_pos,
                               radius=SHOT_RENDER_RADIUS, width=SHOT_WIDTH)

    def draw_weapon_shots(self, weapon: Weapon, camera: Camera) -> None:
        shots = weapon.get_bullets()
        if shots:
            self.draw_shot(shots, camera)

    def draw_explosion_shots(self, shots: list[Shot], camera: Camera) -> None:
        for shot in shots:
            shot_x, shot_y = shot.get_position()
            screen_pos = (shot_x - camera.x, shot_y - camera.y)
            pygame.draw.circle(
                self.display,
                shot.get_color(),
                center=screen_pos,
                radius=shot._explosion_radius,
                width=0,
            )

    def draw_zombies(self, zombies: list[Zombie], gameObject, camera: Camera) -> None:
        for zombie in zombies:
            px, py = zombie.get_position()
            screen_pos = pygame.Vector2(px - camera.x, py - camera.y)
            frame = zombie._anim.image().copy()
            rotate = pygame.transform.rotate(frame, -zombie.get_rotation())
            rect = rotate.get_rect(center=(px - camera.x, py - camera.y))
            self.display.blit(rotate, rect)

            if zombie._explosion_lifetime > 0 and zombie._exploded:
                radius = zombie._explosion_radius
                explosion = pygame.Surface((2 * radius, 2 * radius), pygame.SRCALPHA)
                pygame.draw.circle(explosion, (255, 127, 0, 64), (radius, radius), radius)
                self.display.blit(explosion, (screen_pos.x - radius, screen_pos.y - radius))

    def draw_players(self, players: list[Player]) -> None:
        for player in players:
            px, py = player.get_position()
            camera = player.get_camera()
            screen_pos = pygame.Vector2(px - camera.x, py - camera.y)

            frame = player._animation.image().copy()
            wep = player.get_weapon()
            gun_index = 5 if player._shoot_timer > 0 else 0
            if player.get_health() > 0:
                frame.blit(wep.get_frame(gun_index), (0, 0))
            rotate = pygame.transform.rotate(frame, -player.get_rotation())

            rect = rotate.get_rect(center=(px - camera.x, py - camera.y))
            self.display.blit(rotate, rect)


            self.draw_weapon_shots(player.get_weapon(), camera)

            if player._weapon.get_reloading():
                pygame.draw.circle(self.display, 'darkolivegreen2',
                                 center=(screen_pos.x - PLAYER_RADIUS - 10, \
                                 screen_pos.y - PLAYER_RADIUS - 10)
                                 , radius=SHOT_RADIUS, width=LINE_WIDTH)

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


    def draw_magics(self, magics: list[Magic], camera: Camera):
        for magic in magics:
            m_x, m_y = magic.get_position()

            self.display.blit(magic.get_magic_image(), dest=(self.__scale * (m_x-camera.x),
                                    self.__scale * (m_y-camera.y)))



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
        

        
        self.draw_zombies(game_object._dead_zombies, game_object, players[0].get_camera())
        self.draw_players([p for p in players if p.get_health() <= 0])
        self.draw_zombies(game_object._zombies, game_object, players[0].get_camera())
        self.draw_players([p for p in players if p.get_health() > 0])
        self.draw_explosion_shots(game_object._explosion_shots, players[0].get_camera())

        if interactables:
            self.draw_interactable(interactables, players[0].get_camera())

        if game_object._power_ups:
            self.draw_magics(game_object._power_ups, players[0].get_camera())

        # render pause screen
        if isinstance(game_object.get_state(), Paused):
            game_object.get_state().pauseMenu.draw(self.display)

        if isinstance(game_object.get_state(), Finish):
            game_object.get_state().endGame.draw(self.display)

        if isinstance(game_object.get_state(), Playing):
            game_object._hud.draw(
                self.display,
                players[0],
                game_object._round,
                self.__scale,
            )

        pygame.display.flip()