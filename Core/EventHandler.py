from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from Entities.Player import Player
    from Interactables.MysteryBox import Mystery_Box
    from Core.GameObject import GameObject
    

import pygame
from os.path import join
from math import atan2


from constants import PI, PLAYER_HOLD_NUMBER
from Graphics.Camera import Camera
from Core.States import Playing, Paused, Finish

# -------------------------------------------
# Custom Events -----------------------------

MYSTERYBOX = pygame.USEREVENT + 1
ROUND_START = pygame.USEREVENT + 2
ROUND_END = pygame.USEREVENT + 3
CLOSEMYSTERYBOX = pygame.USEREVENT + 4

# ---------------------------------------------

class Command():
    def execute() -> None:
        raise NotImplemented

class LeftClick_Down(Command):
    def execute(self, player: Player):
        if player._downed:
            return
        player.set_shooting(True)


class LeftClick_Up(Command):
    def execute(self, player: Player):
        player.set_shooting(False) 
        player.get_weapon().set_did_shoot(False)  


class Mouse(Command):
    def execute(self, player: Player, mouse_pos: tuple[int,int], camera: Camera):
        if player._downed:
            return
        mouse_pos = (mouse_pos[0] + camera.x, mouse_pos[1] + camera.y)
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

# -------------------------------------
# Event Classes -----------------------

class MysteryBox_Event(Command):
    def execute(self, mystery_box: Mystery_Box):
        pygame.time.set_timer(CLOSEMYSTERYBOX, 1000*10, loops=1)
        mystery_box.give_weapon()

class Close_MysteryBox_Event(Command):
    def execute(self, mystery_box: Mystery_Box):
        print('Timer over!')
        if mystery_box._render_random_weapons:
            mystery_box.set_cost(950)
            mystery_box.set_text(f'Hold E for {mystery_box.__class__.__name__.replace('_',' ')} (Cost: {mystery_box._cost})')
            mystery_box._render_random_weapons = False
            mystery_box._randomize_weapon = True
        

class Round_Over(Command):
    def execute(self, gameObj: GameObject):
        gameObj._round += 1
        path = join('Assets','Sounds','Round_Begin.mp3')
        self._sound = pygame.mixer.Sound(path)
        self._sound.play()
        pygame.time.set_timer(ROUND_START, int(round(self._sound.get_length()*1000)), loops=1)
        

class Round_Start(Command):
    def execute(self, gameObj: GameObject):
        gameObj.set_zombies_to_spawn(10 * gameObj._round) #for now, 10 * round
        gameObj.round_change_flag = False


# ---------------------------------------
# Menu options -------------------------
class Resume(Command):
    def execute(self, gameObj: GameObject):
        gameObj.set_state(Playing())

class Settings(Command):
    def execute(self, gameObj):
        pass

class Quit(Command):
    def execute(self, gameObj):
        for p in gameObj.get_players():
            p.set_player_running(False)
        #pygame.quit()

#end game options
class Restart(Command):
    def execute(self, gameObj):
        pass

class InputHandler():
    def __init__(self):
        self.command = {
            pygame.MOUSEBUTTONDOWN: LeftClick_Down,
            pygame.MOUSEBUTTONUP: LeftClick_Up,
            pygame.MOUSEMOTION: Mouse,
            MYSTERYBOX: MysteryBox_Event,
            ROUND_END: Round_Over,
            ROUND_START: Round_Start,
            0 : No_op
        }

        self.menu_commands = {
            'resume': Resume(),
            'settings': Settings(),
            'quit': Quit()
        }

        self.__events = []
        self.__pressed_keys: set[int] = set()

        self._hold_counter = 0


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

    def handleEvents(self, player: Player, mystery_box: Mystery_Box, gameObj: GameObject):


        for event in self.__events:
            if event.type == pygame.QUIT:
                player.set_player_running(False)

            if event.type == pygame.KEYDOWN:
                self.__pressed_keys.add(event.key)

            elif event.type == pygame.KEYUP:
                self.__pressed_keys.discard(event.key)

            if(pygame.K_ESCAPE in self.__pressed_keys):
                if isinstance(gameObj.get_state(), Playing):
                    self.__pressed_keys.clear()
                    gameObj.set_state(Paused())
                elif isinstance(gameObj.get_state(), Paused):
                    self.__pressed_keys.clear()
                    gameObj.set_state(Playing())

            if(isinstance(gameObj.get_state(), Playing)):

                # Commands while in playing state    
                # Shooting Action ------------------------------

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        command: Command = self.handleInput(event_key=pygame.MOUSEBUTTONDOWN)
                        command.execute(player)

                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        command: Command = self.handleInput(event_key=pygame.MOUSEBUTTONUP)
                        command.execute(player)

                # Rotating player --------------------------------

                elif event.type == pygame.MOUSEMOTION:
                    command: Command = self.handleInput(event_key=pygame.MOUSEMOTION)
                    command.execute(player, event.dict.get('pos'), player.get_camera())

                # ------------------------------------------------
                # Custom game events -----------------------------

                elif event.type == MYSTERYBOX:
                    command: Command = MysteryBox_Event()
                    command.execute(mystery_box)

                elif event.type == CLOSEMYSTERYBOX:
                    command: Command = Close_MysteryBox_Event()
                    command.execute(mystery_box)

                elif event.type == ROUND_START:
                    command: Command = Round_Start()
                    command.execute(gameObj)

                elif event.type == ROUND_END:
                    command: Command = Round_Over()
                    command.execute(gameObj)


            elif isinstance(gameObj.get_state(), Paused):
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        name = gameObj.get_state().pauseMenu.click(event.pos)
                        command: Command = self.menu_commands.get(name, No_op())
                        command.execute(gameObj)
            elif isinstance(gameObj.get_state(), Finish):
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        name = gameObj.get_state().endGame.click(event.pos)
                        command: Command = self.menu_commands.get(name, No_op())
                        command.execute(gameObj)


        if(isinstance(gameObj.get_state(), Playing)) and not player._downed:
            direction = (
                int(pygame.K_d in self.__pressed_keys) - int(pygame.K_a in self.__pressed_keys),
                int(pygame.K_s in self.__pressed_keys) - int(pygame.K_w in self.__pressed_keys),
            )

            if (pygame.K_r in self.__pressed_keys ) and \
                player.get_weapon().get_curr_magazine() != player.get_weapon().get_magazine():
                player.get_weapon().set_reloading(True)


            if ( pygame.K_e in self.__pressed_keys ) and player.get_can_interact():
                self._hold_counter += 1

                if self._hold_counter >= PLAYER_HOLD_NUMBER:
                    player.set_interacted(True)
                    self._hold_counter = 0

            else:
                self._hold_counter = 0


            if direction != (0,0):
                if pygame.K_LSHIFT in self.__pressed_keys:
                    player.set_sprint(True)

                else:
                    player.set_sprint(False)

                player.set_direction(direction)

            
     
    
        if not self.__events:
            command: Command = self.handleInput(event_key=0)
            command.execute(player)


    def handleInput(self, event_key) -> Command:
        if event_key not in self.command.keys():
            return self.command[0]()

        return self.command[event_key]()
