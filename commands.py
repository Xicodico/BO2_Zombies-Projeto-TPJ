from __future__ import annotations
from typing import TYPE_CHECKING
from constants import PLAYER_SHOOT_COOLDOWN_SECONDS

if TYPE_CHECKING:
    from Player import Player

import pygame

class Command():
    def execute() -> None:
        raise NotImplemented



class Up(Command):
    def execute(self, player: Player) -> None:
        print("Move Up")
        player.add_velocity((0,1))


class Down(Command):
    def execute(self, player: Player) -> None:
        print("Move Down")
        player.add_velocity((0,-1))



class Left(Command):
    def execute(self, player: Player) -> None:
        print("Move Left")
        player.add_velocity((-1,0))



class Right(Command):
    def execute(self, player: Player):
        print("Move Right")
        player.add_velocity((1,0))



class Space(Command):
    def execute(self, player: Player):
        if player.get_shot_cooldown() <= 0:
            player.shoot()
            player.set_shot_cooldown(PLAYER_SHOOT_COOLDOWN_SECONDS)



class No_op(Command):
    def execute(self, player: Player):
        pass


class InputHandler():
    def __init__(self):
        self.command = {
            pygame.K_s : Down,
            pygame.K_w : Up,
            pygame.K_a : Left,
            pygame.K_d : Right,
            pygame.MOUSEBUTTONDOWN: Space,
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

            print(event)

            if event.type == pygame.QUIT:
                player.running(False)
                
            elif event.type == pygame.KEYDOWN:
                command: Command = self.handleInput(event_key=event.key)
                command.execute(player)

            elif event.type == 32788:
                command: Command = self.handleInput(event_key=pygame.MOUSEBUTTONDOWN)
                command.execute(player)


                
    
        if not pygame.event.get():
            command: Command = self.handleInput(event_key=0)
            command.execute(player)


    def handleInput(self, event_key) -> Command:
        if event_key not in self.command.keys():
            return self.command[0]()

        return self.command[event_key]()

