import pygame

from Player import Player
from Interactable import Interactable

from constants import PLAYER_INTERACT_DISTANCE
from math import sqrt, pow

class GameObject():

    def __init__(self, players: list[Player], interactables: list[Interactable],
                  zombies=[], Non_Interactable=[], town_map = None) -> None:

        collision = town_map.get_layer_by_name('Collision')
        
        self._walls = [pygame.Rect(o.x, o.y, o.width, o.height)
                for o in collision if not o.rotation and not hasattr(o, 'points')]
        self._angled = [(o.x, o.y, o.width, o.height, o.rotation) for o in collision if o.rotation or hasattr(o, 'points')]
        self.doors = list(town_map.get_layer_by_name('Doors'))
        self.perks = list(town_map.get_layer_by_name('Machines'))
        self.__players: list[Player] = players
        self._interactables: list[Interactable] = interactables
        self.__clock = pygame.time.Clock()
        self.__dt = 0.0


        
    # -----------------------------------------
    # Getters ---------------------------------

    def get_dt(self) -> float:
         return self.__dt

    def get_clock(self) -> pygame.time.Clock:
        return self.__clock


    # -----------------------------------------
    # Seters ----------------------------------

    def set_dt(self, dt) -> None:
         self.__dt = dt

    # ------------------------------------------
    # Game Running -----------------------------

    def running(self) -> bool:
        return all(player.get_player_running() for player in self.__players)


    # -----------------------------------------
    # Calculate Player Distance to Interactable
    # If the distance is inferior to the interactable distance range then he cannot interact with it

    def distance_to_interactable(self, player: Player):
        px , py = player.get_position()
        counter = 0


        for interactable in self._interactables:
            if interactable.get_is_interactable():
                ix, iy = ( interactable.get_position()[0] + interactable.get_draw_size()[0]/2,
                        interactable.get_position()[1] + interactable.get_draw_size()[1]/2)

                if sqrt( pow( px-ix , 2) + pow( py-iy , 2) ) <= PLAYER_INTERACT_DISTANCE:
                    interactable.set_show_text(True)
                    counter += 1

                else:
                    interactable.set_show_text(False)

        if (counter >= 1) and player.get_points() >= interactable.get_cost():
            player.set_can_interact(True)
        else:
            player.set_can_interact(False)


    # ----------------------------------------
    # Make an interaction possible. If it is a door open it, if it is a box give a weapon, if it is a perk give the name string
    
    def interaction(self, player: Player):
        px , py = player.get_position()
        
        for interactable in self._interactables:
            if interactable.get_is_interactable():
                ix, iy = ( interactable.get_position()[0] + interactable.get_draw_size()[0]/2,
                        interactable.get_position()[1] + interactable.get_draw_size()[1]/2)

                if sqrt( pow( px-ix , 2) + pow( py-iy , 2) ) <= PLAYER_INTERACT_DISTANCE:
                    interactable.interact(player)

                

    # ------------------------------------------
    # Update Game Object -----------------------


    def update(self) -> None:

        for player in self.__players:
            player.update(self.__dt, self._walls, self._angled)
            self.distance_to_interactable(player)
            
            if player._interacted:
                self.interaction(player)
                player._can_interact = False
                player._interacted = False


            if player._weapon.update(self.__dt,
                                  player.get_position(),
                                  player.get_rotation(),
                                  player.get_shooting()):
                player.shoot_anim(self.__dt)

            bullets = player._weapon._bullets
            bullets[:] = [shot for shot in bullets if shot.update(self.__dt, self._walls)]


        self.__dt = self.__clock.tick(60) / 1000