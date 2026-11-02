"""State pattern for the whole application: Menu -> Play -> Game Over,
plus Host / Join / Client scenes for multiplayer."""
import pygame

from . import events
from .camera import Camera
from .input import InputHandler
from .net import DEFAULT_PORT, Client, RemoteWorld, Server, local_ip, snapshot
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

    def leave(self):
        """Called when the app switches away from this scene."""


class MenuScene(Scene):
    LINES = ["WASD / arrows  -  move", "Mouse  -  aim", "Left click / Space  -  shoot",
             "R  -  reload", "P  -  pause      Esc  -  menu"]
    START = ["ENTER  -  play solo", "H  -  host a game", "J  -  join a game"]

    def __init__(self, app):
        super().__init__(app)
        self.title_font = pygame.font.Font(None, 96)
        self.font = pygame.font.Font(None, 32)
        self.t = 0.0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.app.change_scene(PlayScene(self.app))
            elif event.key == pygame.K_h:
                self.app.change_scene(start_host(self.app))
            elif event.key == pygame.K_j:
                self.app.change_scene(JoinScene(self.app))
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
            screen.blit(img, img.get_rect(center=(w // 2, 300 + i * 34)))
        colour = (255, 220, 120) if int(self.t * 2) % 2 == 0 else (200, 170, 90)
        for i, line in enumerate(self.START):
            img = self.font.render(line, True, colour)
            screen.blit(img, img.get_rect(center=(w // 2, 500 + i * 38)))


class PlayScene(Scene):
    show_cursor = False

    def __init__(self, app):
        super().__init__(app)
        self.tilemap = TileMap.load(MAP_PATH)
        self.input = InputHandler()
        self.camera = Camera(SCREEN_W, SCREEN_H, self.tilemap.pixel_width, self.tilemap.pixel_height)
        self.renderer = Renderer((SCREEN_W, SCREEN_H), self.tilemap)
        self.paused = False
        self.new_world()

    def new_world(self, pids=(LOCAL_PID,)):
        self.world = World(self.tilemap)
        for pid in pids:
            self.world.add_player(pid)
        self.player = self.world.players[LOCAL_PID]
        self.camera.snap_to(self.player.pos)
        self.kills = 0
        self.game_over = False
        self._game_over_in = None
        # Observer: react to world events without the world knowing about us.
        self.world.bus.subscribe(events.ZOMBIE_KILLED, self._on_kill)
        self.world.bus.subscribe(events.ALL_PLAYERS_DEAD, self._on_game_over)

    def _on_kill(self, zombie, killer):
        self.kills += 1

    def _on_game_over(self):
        self.game_over = True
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
        self.step(dt, {LOCAL_PID: self.intent})
        if self._game_over_in is not None:
            self._game_over_in -= dt
            if self._game_over_in <= 0:
                self.app.change_scene(GameOverScene(self.app, self.kills, self.world.time))

    def step(self, dt, inputs):
        self.world.update(dt, inputs)
        self.intent.reload = False          # one-shot actions only apply once
        self.camera.follow(self.player.pos, dt)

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


# --- multiplayer -------------------------------------------------------------
def start_host(app, port=DEFAULT_PORT):
    try:
        return HostScene(app, port)
    except OSError as e:
        return MessageScene(app, "Could not host", [f"Port {port}: {e}"])


class HostScene(PlayScene):
    """Plays like solo, but also runs the server: remote players' inputs come
    from the network and the world state is sent back every tick."""

    def __init__(self, app, port=DEFAULT_PORT):
        self.server = Server(port)
        self.address = f"{local_ip()}:{port}"
        super().__init__(app)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_p:
            return                                   # no pausing other people
        if (event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN
                and self.game_over):
            self.new_world([LOCAL_PID] + sorted(self.world.players.keys() - {LOCAL_PID}))
            return
        super().handle_event(event)

    def update(self, dt):
        joined, left, inputs = self.server.poll()
        for pid in joined:
            self.world.add_player(pid)
        for pid in left:
            self.world.players.pop(pid, None)
        inputs[LOCAL_PID] = self.intent
        self.step(dt, inputs)
        self.server.broadcast(snapshot(self.world, self.kills, self.game_over))

    def draw(self, screen):
        super().draw(screen)
        r = self.renderer
        r.text(screen, f"Hosting on {self.address}   players {len(self.world.players)}/4",
               (screen.get_width() // 2, 44), anchor="midtop", colour=(150, 220, 150))
        if self.game_over:
            r.text(screen, "GAME OVER  -  press ENTER to restart", screen.get_rect().center,
                   font=r.big_font, anchor="center", colour=(230, 60, 40))

    def leave(self):
        self.server.close()


class JoinScene(Scene):
    """Type the host's address (e.g. 192.168.1.20 or 192.168.1.20:5555)."""

    def __init__(self, app, text=""):
        super().__init__(app)
        self.text = text
        self.font = pygame.font.Font(None, 40)

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.app.change_scene(MenuScene(self.app))
        elif event.key == pygame.K_RETURN and self.text:
            host, _, port = self.text.partition(":")
            self.app.change_scene(start_client(self.app, host, int(port or DEFAULT_PORT)))
        elif event.key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
        elif event.unicode and (event.unicode.isalnum() or event.unicode in ".:-"):
            self.text += event.unicode

    def draw(self, screen):
        screen.fill((18, 12, 12))
        w = screen.get_width()
        for i, (line, colour) in enumerate([("Host address:", (200, 190, 180)),
                                            (self.text + "_", (255, 220, 120)),
                                            ("ENTER  -  connect     ESC  -  back", (150, 145, 140))]):
            img = self.font.render(line, True, colour)
            screen.blit(img, img.get_rect(center=(w // 2, 260 + i * 60)))


def start_client(app, host, port=DEFAULT_PORT):
    try:
        return ClientScene(app, Client(host, port))
    except OSError as e:
        return MessageScene(app, "Could not connect", [f"{host}:{port}", str(e),
                                                      "Is the host running? Same network? Firewall?"])


class ClientScene(Scene):
    """Sends our input to the host and draws whatever state the host sends back."""
    show_cursor = False

    def __init__(self, app, client):
        super().__init__(app)
        self.client = client
        tilemap = TileMap.load(MAP_PATH)
        self.world = RemoteWorld(tilemap)
        self.input = InputHandler()
        self.camera = Camera(SCREEN_W, SCREEN_H, tilemap.pixel_width, tilemap.pixel_height)
        self.renderer = Renderer((SCREEN_W, SCREEN_H), tilemap)
        self._applied = None
        self._snapped = False

    def me(self):
        return self.world.players.get(self.client.pid)

    def handle_event(self, event):
        self.input.handle_event(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.app.change_scene(MenuScene(self.app))

    def begin_frame(self):
        me = self.me()
        if me is not None:
            self.client.send_input(self.input.build(self.camera.to_screen(me.pos)))

    def update(self, dt):
        if self.client.full:
            self.app.change_scene(MessageScene(self.app, "Server full", ["4 players max"]))
        elif not self.client.connected:
            self.app.change_scene(MessageScene(self.app, "Disconnected", ["The host closed the game"]))
        state = self.client.state
        if state is not None and state is not self._applied:
            self.world.apply(state)
            self._applied = state
        me = self.me()
        if me is not None:
            if not self._snapped:
                self.camera.snap_to(me.pos)
                self._snapped = True
            self.camera.follow(me.pos, dt)

    def draw(self, screen):
        if self.me() is None:
            screen.fill((18, 12, 12))
            self.renderer.text(screen, "Connected, waiting for the host...",
                               screen.get_rect().center, anchor="center")
            return
        r = self.renderer
        r.draw_world(screen, self.world, self.camera, self.client.pid)
        r.draw_hud(screen, self.world, self.client.pid, self.app.fps, self.world.kills)
        r.text(screen, f"Player {self.client.pid + 1}", (screen.get_width() // 2, 44),
               anchor="midtop", colour=(150, 220, 150))
        if self.world.over:
            r.text(screen, "GAME OVER  -  waiting for the host to restart", screen.get_rect().center,
                   font=r.big_font, anchor="center", colour=(230, 60, 40))

    def leave(self):
        self.client.close()


class MessageScene(Scene):
    def __init__(self, app, title, lines):
        super().__init__(app)
        self.title, self.lines = title, lines
        self.big = pygame.font.Font(None, 64)
        self.font = pygame.font.Font(None, 32)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            self.app.change_scene(MenuScene(self.app))

    def draw(self, screen):
        screen.fill((25, 10, 10))
        w = screen.get_width()
        img = self.big.render(self.title, True, (220, 80, 60))
        screen.blit(img, img.get_rect(center=(w // 2, 220)))
        for i, line in enumerate(self.lines + ["", "ENTER / ESC  -  menu"]):
            img = self.font.render(line, True, (210, 200, 190))
            screen.blit(img, img.get_rect(center=(w // 2, 300 + i * 40)))
