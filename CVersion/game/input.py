"""Command pattern for player input.

Keys are bound to Command objects. Executing a command writes the player's
intent into a PlayerInput. The World only ever sees PlayerInput, never the
keyboard, so in step 3 the same PlayerInput can be sent over the network.
"""
from dataclasses import dataclass, field

import pygame
from pygame.math import Vector2


@dataclass
class PlayerInput:
    move: Vector2 = field(default_factory=Vector2)
    aim: Vector2 = field(default_factory=Vector2)   # direction; zero = keep facing
    fire: bool = False
    reload: bool = False

    def to_dict(self):
        return {"move": (self.move.x, self.move.y), "aim": (self.aim.x, self.aim.y),
                "fire": self.fire, "reload": self.reload}

    @classmethod
    def from_dict(cls, d):
        return cls(Vector2(d["move"]), Vector2(d["aim"]), d["fire"], d["reload"])


class Command:
    def execute(self, intent: PlayerInput):
        raise NotImplementedError


class MoveCommand(Command):
    def __init__(self, dx, dy):
        self.delta = Vector2(dx, dy)

    def execute(self, intent):
        intent.move += self.delta


class FireCommand(Command):
    def execute(self, intent):
        intent.fire = True


class ReloadCommand(Command):
    def execute(self, intent):
        intent.reload = True


DEFAULT_HOLD_BINDINGS = {
    pygame.K_w: MoveCommand(0, -1), pygame.K_UP: MoveCommand(0, -1),
    pygame.K_s: MoveCommand(0, 1), pygame.K_DOWN: MoveCommand(0, 1),
    pygame.K_a: MoveCommand(-1, 0), pygame.K_LEFT: MoveCommand(-1, 0),
    pygame.K_d: MoveCommand(1, 0), pygame.K_RIGHT: MoveCommand(1, 0),
    pygame.K_SPACE: FireCommand(),
}
DEFAULT_PRESS_BINDINGS = {pygame.K_r: ReloadCommand()}
MOUSE_FIRE = FireCommand()


class InputHandler:
    """Turns keyboard/mouse state into a PlayerInput each frame."""

    def __init__(self, hold=None, press=None):
        self.hold = dict(hold or DEFAULT_HOLD_BINDINGS)      # active while held
        self.press = dict(press or DEFAULT_PRESS_BINDINGS)   # once per key press
        self._pressed = []

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in self.press:
            self._pressed.append(self.press[event.key])

    def build(self, player_screen_pos):
        intent = PlayerInput()
        keys = pygame.key.get_pressed()
        for key, cmd in self.hold.items():
            if keys[key]:
                cmd.execute(intent)
        if pygame.mouse.get_pressed()[0]:
            MOUSE_FIRE.execute(intent)
        for cmd in self._pressed:
            cmd.execute(intent)
        self._pressed.clear()
        if intent.move.length_squared() > 0:
            intent.move = intent.move.normalize()
        aim = Vector2(pygame.mouse.get_pos()) - player_screen_pos
        if aim.length_squared() > 16:
            intent.aim = aim.normalize()
        return intent
