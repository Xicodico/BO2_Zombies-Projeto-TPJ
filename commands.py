from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from Player import Player

import pygame
from math import atan, atan2
from constants import PI

class Command():
    def execute() -> None:
        raise NotImplemented



class Up(Command):
    def execute(self, player: Player) -> None:
        print("Move Up")
        player.set_direction((0,-1))


class Down(Command):
    def execute(self, player: Player) -> None:
        print("Move Down")
        player.set_direction((0,1))



class Left(Command):
    def execute(self, player: Player) -> None:
        print("Move Left")
        player.set_direction((-1,0))



class Right(Command):
    def execute(self, player: Player):
        print("Move Right")
        player.set_direction((1,0))



class LeftClick_Down(Command):
    def execute(self, player: Player):
        player.set_shooting(True)


class LeftClick_Up(Command):
    def execute(self, player: Player):
        player.set_shooting(False)   


class Mouse(Command):
    def execute(self, player: Player, mouse_pos: tuple[int,int]):
        p_pos = player.get_position()

        if ( p_pos[1] - mouse_pos[1] ) != 0:
            angle = atan2( ( p_pos[1] - mouse_pos[1] ) , ( p_pos[0] - mouse_pos[0] ) )
            angle_degrees = ( angle * 180 ) / PI
            player.set_rotation(angle_degrees + 90) # O jogador tem um offset de 90º
                                                    # Em relação ao cursor. Logo temos de adicionar 90º
                                                    # para o cursor estar alinhado com o disparo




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
            pygame.MOUSEBUTTONDOWN: LeftClick_Down,
            pygame.MOUSEBUTTONUP: LeftClick_Up,
            pygame.MOUSEMOTION: Mouse,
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

            elif event.type == pygame.TEXTINPUT:
                command: Command = self.handleInput(event_key=ord(event.dict.get('text')))
                command.execute(player)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.dict.get('button') == 1:
                    command: Command = self.handleInput(event_key=pygame.MOUSEBUTTONDOWN)
                    command.execute(player)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.dict.get('button') == 1:
                    command: Command = self.handleInput(event_key=pygame.MOUSEBUTTONUP)
                    command.execute(player)

            elif event.type == pygame.MOUSEMOTION:
                    command: Command = self.handleInput(event_key=pygame.MOUSEMOTION)
                    command.execute(player, event.dict.get('pos'))


                
    
        if not pygame.event.get():
            command: Command = self.handleInput(event_key=0)
            command.execute(player)


    def handleInput(self, event_key) -> Command:
        if event_key not in self.command.keys():
            return self.command[0]()

        return self.command[event_key]()

