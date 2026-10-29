"""State pattern for the whole application: Menu -> Play -> Game Over."""
import pygame

from . import events
from .camera import Camera
from .input import InputHandler
from .renderer import Renderer
from .settings import MAP_PATH, SCREEN_H, SCREEN_W
from .tilemap import TileMap
from .world import World

LOCAL_PID = 0


class Scene:
    show_cursor = True

    def __init__(self, app):
        self.app = app

    def begin_frame(self):
        pass

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, screen):
        pass


class MenuScene(Scene):
    LINES = ["WASD / arrows  -  move", "Mouse  -  aim", "Left click / Space  -  shoot",
             "R  -  reload", "P  -  pause      Esc  -  menu"]

    def __init__(self, app):
        super().__init__(app)
        self.title_font = pygame.font.Font(None, 96)
        self.font = pygame.font.Font(None, 32)
        self.t = 0.0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.app.change_scene(PlayScene(self.app))
            elif event.key == pygame.K_ESCAPE:
                self.app.running = False

    def update(self, dt):
        self.t += dt

    def draw(self, screen):
        screen.fill((18, 12, 12))
        w = screen.get_width()
        title = self.title_font.render("TOWN", True, (200, 40, 30))
        screen.blit(title, title.get_rect(center=(w // 2, 170)))
        sub = self.font.render("a zombies survival game", True, (200, 190, 180))
        screen.blit(sub, sub.get_rect(center=(w // 2, 230)))
        for i, line in enumerate(self.LINES):
            img = self.font.render(line, True, (160, 155, 150))
            screen.blit(img, img.get_rect(center=(w // 2, 330 + i * 36)))
        if int(self.t * 2) % 2 == 0:
            img = self.font.render("Press ENTER to start", True, (255, 220, 120))
            screen.blit(img, img.get_rect(center=(w // 2, 560)))


class PlayScene(Scene):
    show_cursor = False

    def __init__(self, app):
        super().__init__(app)
        tilemap = TileMap.load(MAP_PATH)
        self.world = World(tilemap)
        self.player = self.world.add_player(LOCAL_PID)
        self.input = InputHandler()
        self.camera = Camera(SCREEN_W, SCREEN_H, tilemap.pixel_width, tilemap.pixel_height)
        self.camera.snap_to(self.player.pos)
        self.renderer = Renderer((SCREEN_W, SCREEN_H), tilemap)
        self.paused = False
        self.kills = 0
        # Observer: react to world events without the world knowing about us.
        self.world.bus.subscribe(events.ZOMBIE_KILLED, self._on_kill)
        self.world.bus.subscribe(events.ALL_PLAYERS_DEAD, self._on_game_over)
        self._game_over_in = None

    def _on_kill(self, zombie, killer):
        self.kills += 1

    def _on_game_over(self):
        self._game_over_in = 2.0      # let the death be seen before switching

    def handle_event(self, event):
        self.input.handle_event(event)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.app.change_scene(MenuScene(self.app))
            elif event.key == pygame.K_p:
                self.paused = not self.paused

    def begin_frame(self):
        """Sample input once per rendered frame."""
        self.intent = self.input.build(self.camera.to_screen(self.player.pos))

    def update(self, dt):
        if self.paused:
            return
        self.world.update(dt, {LOCAL_PID: self.intent})
        self.intent.reload = False          # one-shot actions only apply once
        self.camera.follow(self.player.pos, dt)
        if self._game_over_in is not None:
            self._game_over_in -= dt
            if self._game_over_in <= 0:
                self.app.change_scene(GameOverScene(self.app, self.kills, self.world.time))

    def draw(self, screen):
        self.renderer.draw_world(screen, self.world, self.camera, LOCAL_PID)
        self.renderer.draw_hud(screen, self.world, LOCAL_PID, self.app.fps, self.kills)
        if self.paused:
            shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            shade.fill((0, 0, 0, 150))
            screen.blit(shade, (0, 0))
            self.renderer.text(screen, "PAUSED", screen.get_rect().center,
                               font=self.renderer.big_font, anchor="center")


class GameOverScene(Scene):
    def __init__(self, app, kills, survived):
        super().__init__(app)
        self.kills = kills
        self.survived = survived
        self.big = pygame.font.Font(None, 96)
        self.font = pygame.font.Font(None, 34)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.app.change_scene(PlayScene(self.app))
            elif event.key == pygame.K_ESCAPE:
                self.app.change_scene(MenuScene(self.app))

    def draw(self, screen):
        screen.fill((25, 5, 5))
        w = screen.get_width()
        img = self.big.render("YOU DIED", True, (200, 30, 25))
        screen.blit(img, img.get_rect(center=(w // 2, 220)))
        mins, secs = divmod(int(self.survived), 60)
        for i, line in enumerate([f"Kills: {self.kills}", f"Survived: {mins:02d}:{secs:02d}",
                                  "", "ENTER  -  play again", "ESC  -  menu"]):
            img = self.font.render(line, True, (220, 210, 200))
            screen.blit(img, img.get_rect(center=(w // 2, 320 + i * 40)))
