import pygame
from Entities.Player import Player
from constants import (
    BULLET_COUNT_POS_X,
    BULLET_COUNT_POS_Y,
    FONT_BULLET_COUNT_SIZE,
    FONT_INTERACTABLE_SIZE,
    FONT_PAUSED_OPTIONS_SIZE,
    FONT_PAUSED_SIZE,
    FONT_POINTS_SIZE,
    FONT_WEAPON_NAME_SIZE,
    PERK_POS_X,
    PERK_POS_Y,
    PERK_RENDER_SIZE,
    POINTS_POS_X,
    POINTS_POS_Y,
    POINT_RENDER_TIME,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    WEAPON_POS_X,
    WEAPON_POS_Y,
    FONT_WAVE_SIZE,
    WAVE_POS_X,
    WAVE_POS_Y,
    MAGIC_POS_X,
    MAGIC_POS_Y,
    MAGIC_RENDER_SIZE,
    BLOOD_HEALTH_THRESHOLD,
    BLOOD_DROPS_CYCLE
)

from os.path import join


class UI():
    def __init__(self):
        pass

    def click(self, pos):
        pass


# ---------------------------------------------------
# Default HUD class to draw -------------------------

class HUD(UI):
    def __init__(self):
        super().__init__()
        self.font_interactables = pygame.font.Font(pygame.font.get_default_font(), FONT_INTERACTABLE_SIZE)
        self.font_points = pygame.font.Font(pygame.font.get_default_font(), FONT_POINTS_SIZE)
        self.font_bullet_count = pygame.font.Font(pygame.font.get_default_font(), FONT_BULLET_COUNT_SIZE)
        self.font_weapon_name = pygame.font.Font(pygame.font.get_default_font(), FONT_WEAPON_NAME_SIZE)
        self.font_wave = pygame.font.SysFont('Agency FB', FONT_WAVE_SIZE)

        size = (SCREEN_WIDTH, SCREEN_HEIGHT)
        path = join('UI', 'HUD', 'Images', 'Blood Vignette')
        self.blood_images = {
            name: pygame.transform.scale(
                pygame.image.load(join(path, f'{name}.png')).convert_alpha(),
                size,
            )
            for name in ('Effect_11', 'Veins_1')
        }
        self.blood_blur = pygame.transform.scale(
            pygame.image.load(join(path, 'Blood_Blur_1.png')).convert_alpha(),
            size,
        )
        self.blood_drops = pygame.transform.scale(
            pygame.image.load(join(path, 'Blood_Drops.png')).convert_alpha(),
            size,
        )
        self._blood_blur_alpha = None



        self.width, self.height = pygame.display.get_surface().get_size()
        self.overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

    # ------------------------------------------------------
    # What to draw in the UI if the player is alive -------

    def draw_if_alive(self,
                      surface: pygame.Surface,
                      player: Player,
                      round_number: int,
                      scale: int = 1) -> None:

        health = player.get_health()
        if health <= 25:
            alpha = 220
        elif health <= 50:
            alpha = 150
        elif health <= BLOOD_HEALTH_THRESHOLD:
            alpha = 75
        else:
            alpha = 0

        if alpha:
            if self._blood_blur_alpha != alpha:
                self.blood_blur.set_alpha(alpha)
                self._blood_blur_alpha = alpha
            surface.blit(self.blood_blur, (0, 0))

            half = BLOOD_DROPS_CYCLE / 2
            t = pygame.time.get_ticks() / 1000 % BLOOD_DROPS_CYCLE
            if t < half:
                pulse = t / half
            else:
                pulse = (BLOOD_DROPS_CYCLE - t) / half
            self.blood_drops.set_alpha(int(alpha * pulse))
            surface.blit(self.blood_drops, (0, 0))

        if player._blood_image:
            t = player._blood_timer
            if t < player._blood_attack:
                alpha = t / player._blood_attack
            else:
                alpha = 1 - (t - player._blood_attack) / player._blood_decay
            if alpha > 0:
                image = self.blood_images[player._blood_image]
                image.set_alpha(int(255 * alpha))
                surface.blit(image, (0, 0))


        if player._exploded:
            self.overlay.fill((255, 255, 255, 200))
            surface.blit(self.overlay, (0, 0))


        for counter, perk in enumerate(player._current_perks_UI):
            image = pygame.transform.scale(
                perk,
                (scale * PERK_RENDER_SIZE, scale * PERK_RENDER_SIZE),
            )
            surface.blit(
                image,
                dest=(
                    scale * (PERK_POS_X + PERK_RENDER_SIZE * (counter - 1)),
                    scale * PERK_POS_Y,
                ),
            )

        for counter, magic in enumerate(player._current_magics_UI.values()):
            image = pygame.transform.scale(
                magic,
                (scale * MAGIC_RENDER_SIZE, scale * MAGIC_RENDER_SIZE),
            )
            surface.blit(
                image,
                dest=(
                    scale * (MAGIC_POS_X + MAGIC_RENDER_SIZE * (counter - 1)),
                    scale * MAGIC_POS_Y,
                ),
            )     

        if player._points_to_render:
            self._point_floating_counter += 1
            points_to_add = self.font_points.render('+' + str(player._points_to_render[0]), True, 'gold2')
            surface.blit(points_to_add, dest=(POINTS_POS_X * scale - FONT_POINTS_SIZE - self._point_floating_counter,
                                    POINTS_POS_Y * scale - FONT_POINTS_SIZE - self._point_floating_counter))

            if self._point_floating_counter >= POINT_RENDER_TIME:
                player._points_to_render.pop(0)
                self._point_floating_counter = 0

        else:
            self._point_floating_counter = 0


    # --------------------------------------------------
    # Standard draw function ---------------------------

    def draw(
        self,
        surface: pygame.Surface,
        player: Player,
        round_number: int,
        scale: int = 1,
    ) -> None:

        if player._downed:
            self.overlay.fill((0, 0, 0, 70))
            surface.blit(self.overlay, (0, 0))

        else:
            self.draw_if_alive(surface, player, round_number, scale)

        points =self.font_points.render(str(player.get_points()), True, 'whitesmoke')
        surface.blit(points, dest=(POINTS_POS_X * scale, POINTS_POS_Y * scale))

        weapon = player.get_weapon()
        weapon_name = self.font_weapon_name.render(
            weapon.__class__.__name__.replace('_', ''),
            True,
            'whitesmoke',
        )
        surface.blit(weapon_name, dest=(scale * WEAPON_POS_X, scale * WEAPON_POS_Y))


        ammo = self.font_bullet_count.render(
            f'{weapon.get_curr_magazine()} / {weapon.get_rest_ammo()}',
            True,
            'whitesmoke',
        )
        surface.blit(ammo, dest=(scale * BULLET_COUNT_POS_X, scale * BULLET_COUNT_POS_Y))


        wave = self.font_wave.render(f'{round_number}', True, 'red3')
        surface.blit(wave, dest=(WAVE_POS_X, WAVE_POS_Y))


# -------------------------------------------------------------
# Pause Menu triggered  when ESC button is pressed -------------

class PauseMenu(UI):
    def __init__(self):
        self.font_pause_title = pygame.font.Font(pygame.font.get_default_font(), FONT_PAUSED_SIZE)
        self.font_pause_button = pygame.font.Font(pygame.font.get_default_font(), FONT_PAUSED_OPTIONS_SIZE)
        
        self.pause_buttons: dict[str, pygame.Rect] = {}
        
        self.width, self.height = pygame.display.get_surface().get_size()
        self.overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
    
    def draw(self, surface: pygame.Surface):
        #escurecer o jogo
        self.overlay.fill((0, 0, 0, 160))
        surface.blit(self.overlay, (0, 0))

        title = self.font_pause_title.render('PAUSED', True, 'orange')
        surface.blit(title, title.get_rect(center=(self.width // 2, self.height // 3)))

        mouse_pos = pygame.mouse.get_pos()

        btnW, btnH, gap = 160, 70, 20
        for i, (key, label) in enumerate([
            ('resume', 'Resume'), 
            ('settings', 'Settings'),
            ('quit', 'Exit')]):
            rect = pygame.Rect(0, 0, btnW, btnH)
            rect.center = (self.width // 2, self.height // 2 + i * (btnH + gap))
            self.pause_buttons[key] = rect

            hover = rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, 'gray35' if hover else 'gray20', rect, border_radius=8)
            pygame.draw.rect(surface, 'lightgoldenrod1', rect, width=2, border_radius=8)
            
            text = self.font_pause_button.render(label, True, 'whitesmoke')
            surface.blit(text, text.get_rect(center=rect.center))

    def click(self, pos):
        for btn, rect in self.pause_buttons.items():
            if(rect.collidepoint(pos)):
                return btn
        return None

    def update(self):
        pass


# -------------------------------------------------
# Game Over UI ------------------------------------

class EndGame(UI):
    def __init__(self):
        self.font_pause_title = pygame.font.Font(pygame.font.get_default_font(), FONT_PAUSED_SIZE)
        self.font_pause_button = pygame.font.Font(pygame.font.get_default_font(), FONT_PAUSED_OPTIONS_SIZE)
        
        self.pause_buttons: dict[str, pygame.Rect] = {}
        
        self.width, self.height = pygame.display.get_surface().get_size()
        self.overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
    
    def draw(self, surface: pygame.Surface):
        #escurecer o jogo
        self.overlay.fill((0, 0, 0, 30))
        surface.blit(self.overlay, (0, 0))

        title = self.font_pause_title.render('GAME OVER', True, 'orange')
        surface.blit(title, title.get_rect(center=(self.width // 2, self.height // 3)))

        mouse_pos = pygame.mouse.get_pos()

        btnW, btnH, gap = 160, 70, 20
        for i, (key, label) in enumerate([
            ('restart', 'Restart'),
            ('quit', 'Exit')]):
            rect = pygame.Rect(0, 0, btnW, btnH)
            rect.center = (self.width // 2, self.height // 2 + i * (btnH + gap))
            self.pause_buttons[key] = rect

            hover = rect.collidepoint(mouse_pos)
            pygame.draw.rect(surface, 'gray35' if hover else 'gray20', rect, border_radius=8)
            pygame.draw.rect(surface, 'lightgoldenrod1', rect, width=2, border_radius=8)
            
            text = self.font_pause_button.render(label, True, 'whitesmoke')
            surface.blit(text, text.get_rect(center=rect.center))

    def click(self, pos):
        for btn, rect in self.pause_buttons.items():
            if(rect.collidepoint(pos)):
                return btn
        return None

    def update(self):
        pass