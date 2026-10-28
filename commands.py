from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from Player import Player

import pygame

class Command():
    def execute() -> None:
        raise NotImplemented

    def get_prev_pos():
        raise NotImplemented



class Up(Command):
    def execute(self, player: Player) -> None:
        self.prev_pos = player.get_Player_body().copy()
        player.set_Player_direction((0,-1))

    def get_prev_pos(self):
        return self.prev_pos



class Down(Command):
    def execute(self, player: Player) -> None:
        self.prev_pos = player.get_player_body().copy()
        player.set_player_direction((0,1))

    def get_prev_pos(self):
        return self.prev_pos




class Left(Command):
    def execute(self, player: Player) -> None:
        self.prev_pos = player.get_player_body().copy()
        player.set_Player_direction((-1,0))

    def get_prev_pos(self):
        return self.prev_pos



class Right(Command):
    def execute(self, player: Player):
        self.prev_pos = player.get_player_body().copy()
        player.set_player_direction((1,0))

    def get_prev_pos(self):
        return self.prev_pos


class Space(Command):
    def execute(self, player: Player):
        player.shoot()



class No_op(Command):
    def execute(self, player: Player):
        self.prev_pos = player.get_player_body().copy()

    def get_prev_pos(self):
        return self.prev_pos


class InputHandler():
    def __init__(self):
        self.command = {
            pygame.K_DOWN : Down,
            pygame.K_UP : Up,
            pygame.K_LEFT : Left,
            pygame.K_RIGHT : Right,
            pygame.K_SPACE: Space,
            0 : No_op
        }

        self.__events = []


    # -------------------------------------
    # Setter and Getter -------------------
    def set_events(self, events):
        self.__events = events

    def get_events(self):
        return self.__events


    # -------------------------------------
    # Event Gatherer ----------------------

    def gather_events(self):
        self.__events = pygame.event.get()


    # -------------------------------------
    # Event handler ----------------------

    def handleEvents(self, player: Player):
        for event in self.__events:
            if event.type == pygame.QUIT:
                player.running(False)
                
            elif event.type == pygame.KEYDOWN:
                command: Command = self.handleInput(event_key=event.key)
                command.execute(player)
                
    
        if not pygame.event.get():
            command: Command = self.handleInput(event_key=0)
            command.execute(player)


    def handleInput(self, event_key) -> Command:
        if event_key not in self.command.keys():
            return self.command[0]()

        return self.command[event_key]()

