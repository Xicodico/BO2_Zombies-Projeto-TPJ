from __future__ import annotations

from typing import TYPE_CHECKING

import random
from constants import *
from Zombie import Zombie
from UI.UI import PauseMenu


if TYPE_CHECKING:
    from GameObject import GameObject
    


class State:
    def __init__(self):
        pass
    
    def enter(self, gameObj:GameObject):
        raise NotImplementedError

    def update(self, gameObj:GameObject):
        raise NotImplementedError

    def exit(self, gameObj:GameObject):
        raise NotImplementedError

#game states
class GameState(State):
    def __init__(self):
        pass

    def enter(self, gameObj:GameObject):
        raise NotImplementedError

    def exit(self, gameObj:GameObject):
        raise NotImplementedError

    def update(self, gameObj: GameObject):
        raise NotImplementedError

class Paused(GameState):
    def __init__(self):
        self.pauseMenu : PauseMenu = None    

    def enter(self, gameObj:GameObject):
        player  = gameObj.get_players()[0]
        player.set_rotation(player.get_rotation())
        player.set_direction((0,0))
        player.set_shooting(False)

        self.pauseMenu = PauseMenu()
    
    def exit(self, gameObj:GameObject):
        pass

    def update(self, gameObj: GameObject):
        pass

class Playing(GameState):
    def __init__(self):
        pass

    def enter(self, gameObj:GameObject):
        pass
    
    def exit(self, gameObj:GameObject):
        pass
    
    def update(self, gameObj: GameObject):
        #player
        for player in gameObj.get_players():
            player.update(gameObj.get_dt(), gameObj._walls, gameObj._angled)
            gameObj.distance_to_interactable(player)
            
            if player._interacted:
                gameObj.interaction(player)
                player._can_interact = False
                player._interacted = False


            if player._weapon.update(gameObj.get_dt(),
                                    player.get_position(),
                                    player.get_rotation(),
                                    player.get_shooting()):
                player.shoot_anim(gameObj.get_dt())

            bullets = player._weapon._bullets
            bullets[:] = [shot for shot in bullets if shot.update(gameObj.get_dt(), gameObj._walls, gameObj._angled)]

        #zombie
        for zombie in gameObj._zombies:
            zombie.update(gameObj.get_dt(), gameObj.get_players())
        
        #wave
        #in-wave logic
        if gameObj._zombies_to_spawn > 0:
            x, y = random.choice(gameObj._zombie_spawns)
            gameObj._zombies.append(Zombie(x, y, 
                                           random.choice(ZOMBIE_SPRITES)))
            gameObj._zombies_to_spawn -= 1

        #next wave
        if gameObj._zombies_to_spawn == 0 and not gameObj._zombies:
            gameObj._round += 1
            gameObj.set_zombies_to_spawn(10 * gameObj._round) #for now, 10 * round

class Finish(GameState):
    def __init__(self):
            pass
    
    def update(self, gameObj):
        pass
