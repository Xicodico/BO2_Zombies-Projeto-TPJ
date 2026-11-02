"""Game Loop pattern: fixed-timestep simulation, render as fast as allowed."""
import pygame

from .settings import MAX_FPS, MAX_FRAME_TIME, SCREEN_H, SCREEN_W, SIM_DT, TITLE


class App:
    def __init__(self, start=None):
        """start: optional function app -> first Scene (default: the menu)."""
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        self.clock = pygame.time.Clock()
        self.running = True
        self.fps = 0.0
        from .scenes import MenuScene
        self.scene = (start or MenuScene)(self)
        pygame.mouse.set_visible(self.scene.show_cursor)
        self._next_scene = None

    def change_scene(self, scene):
        self._next_scene = scene        # switch at a safe point in the loop

    def run(self):
        accumulator = 0.0
        while self.running:
            frame = min(self.clock.tick(MAX_FPS) / 1000.0, MAX_FRAME_TIME)
            self.fps = self.clock.get_fps()
            accumulator += frame

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.scene.handle_event(event)

            self.scene.begin_frame()
            while accumulator >= SIM_DT:
                self.scene.update(SIM_DT)
                accumulator -= SIM_DT

            self.scene.draw(self.screen)
            pygame.display.flip()

            if self._next_scene is not None:
                self.scene.leave()
                self.scene, self._next_scene = self._next_scene, None
                pygame.mouse.set_visible(self.scene.show_cursor)
        self.scene.leave()
        pygame.quit()
