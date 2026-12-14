from __future__ import annotations

from typing import TYPE_CHECKING

import pygame
import random

from math import atan2
from constants import *
from UI.UI import PauseMenu, EndGame, Downed


if TYPE_CHECKING:
    from GameObject import GameObject
    from Zombie import Zombie
    
ROUND_START = pygame.USEREVENT + 2
ROUND_END = pygame.USEREVENT + 3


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

        # --------------------------------------
        # Players -------------------------------

        for player in gameObj.get_players():
            player.update(gameObj.get_dt(), gameObj._walls, gameObj._angled)

            px, py = player.get_position()
            tile = (int(px // 32), int(py // 32))
            if tile in gameObj._lava:
                player._lava_timer -= gameObj.get_dt()
                if player._lava_timer <= 0:
                    player.set_health(player.get_health() - gameObj._lava[tile])
                    player.blood_hit(BLOOD_LAVA_ATTACK, BLOOD_LAVA_DECAY)
                    player._lava_timer = LAVA_DAMAGE_INTERVAL
            else:
                player._lava_timer = 0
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
            bullets[:] = [shot for shot in bullets if shot.update(gameObj.get_dt(), gameObj._walls, gameObj._angled, player, gameObj._zombies)]


            # ------------------------------------------
            # Magics -----------------------------------

            gameObj.magic_interaction(player)
        


        # -----------------------------------------
        # Zombies ---------------------------------
        for zombie in gameObj._zombies:
            zombie.update(gameObj.get_dt(), gameObj.get_players(), gameObj._walls, gameObj._angled, gameObj._zombies)

            if zombie.get_health() <= 0:
                gameObj._dead_zombies.append(zombie)

                random_number = random.randrange(0,100)
                if random_number <= gameObj._powerup_probability and \
                    gameObj._spawned_powerups < gameObj._powerup_limit:

                    z_x, z_y = zombie.get_position()
                    gameObj._spawned_powerups += 1
                    gameObj._power_ups.append(random.choice(gameObj._power_ups_list)(z_x, z_y))

        gameObj._zombies[:] = [zombie for zombie in gameObj._zombies if zombie.get_health() > 0]

        if len(gameObj._zombies) == 1 and gameObj._zombies[0]._zombie_speed != FASTER_ZOMBIE_SPEED:
            gameObj._zombies[0].increase_speed()

        while len(gameObj._dead_zombies) > MAX_DEAD_ZOMBIES:
            gameObj._dead_zombies.pop(0)



        # ------------------------------------------
        # Wave management -------------------------

        #in-wave logic
        #only 1 player for now
        if(gameObj.get_players()[0].get_health() <= 0):
            player = gameObj.get_players()[0]

            if 'Quick_Revive' in player.get_perks():
                player._downed_counter += 1
                player._current_perks.remove('Quick_Revive')
                player._current_perks_UI.remove('Quick_Revive')

                print('Not dead yet')

                if player._downed_counter >= 3:
                    for interactable in gameObj._interactables:
                        if interactable.__class__.__name__ == 'Quick_Revive':
                            interactable.set_is_interactable(False)



            gameObj.set_state(Finish())

        if gameObj._zombies_to_spawn > 0:
            gameObj.spawn_zombie(gameObj.get_dt())

        #next wave
        if gameObj._zombies_to_spawn == 0 and not gameObj._zombies and not gameObj.round_change_flag:
            gameObj._round_end_sound.play()
            pygame.time.set_timer(ROUND_END, int(round(gameObj._round_end_sound.get_length()*1000*0.8)), loops=1)
            gameObj._spawned_powerups = 0
            gameObj.round_change_flag = True


class Downed(GameState):
    def __init__(self):
        self.endGame = None

    def enter(self, gameObj : GameObject):
        self.endGame = EndGame()

    def exit(self, gameObj : GameObject):
        pass
    
    def update(self, gameObj : GameObject):
        pass  


class Finish(GameState):
    def __init__(self):
        self.endGame = None

    def enter(self, gameObj : GameObject):
        self.endGame = EndGame()

    def exit(self, gameObj : GameObject):
        pass
    
    def update(self, gameObj : GameObject):
        pass

#zombie states

#in black ops it works like
# 1 - spawn 
# 2 - run to barrier / window
# 3 - enter 
# 4 - chase 
# 5 - attack
# 6 - distracted (monkey bomb)
# 7 - stunned - crawler
# 8 - dead
# 9 - wandering (when player dies)
# for our game - 4, 5, (considerar 6), 8, 9 

class ZombieState(State):
    def __init__(self):
        pass

    def enter(self, gameObj):
        raise NotImplementedError

    def exit(self, gameObj):
        raise NotImplementedError

    def update(self, gameObj):
        raise NotImplementedError

class Chase(ZombieState):
    def __init__(self):
        pass
    
    def enter(self, zmb):
        pass

    def exit(self, zmb):
        pass

    def update(self, zmb: Zombie):
        for p in zmb.get_players():
            #make a function in the future to 
            #figure out which player to latch to... but since only 1 for now
            #this works fine

            px, py = p.get_position()
            zx, zy = zmb.get_position()

            zdx = 0
            zdy = 0

            if(px < zx):
                zdx = -1
            else:
                zdx = 1
                
            if(py < zy):
                zdy = -1
            else:
                zdy = 1

            #calculate rotation
            angle = atan2((py - zy) , (px - zx))
            angle_degrees = (angle * 180) / PI


            zmb.set_rotation(angle_degrees - 90)
            zmb.set_direction((zdx, zdy))
            zmb.move(zmb._dt)
        

class Attack(ZombieState):
    def __init__(self):
        pass
    
    def enter(self, zmb):
        pass

    def exit(self, zmb):
        pass

    def update(self, zmb : Zombie):

        #attack player
        if(zmb._attack_cooldown == 0):
            p = zmb._closeToPlayer["player"]
            p.set_health(p.get_health() - 50)
            p.blood_hit(BLOOD_HIT_ATTACK, BLOOD_HIT_DECAY)
            zmb._attack_cooldown = ZOMBIE_ATTACK_COOLDOWN

        #rotate sprites
        
        #keep cycle going... need fix probs
        zmb.move(zmb._dt)

class Dead(ZombieState):
    def __init__(self):
        pass
    
    def enter(self, zmb):
        zmb._anim._frames = [zmb._dead_frame]
        zmb._anim.set_frame(0)

    def exit(self, zmb):
        pass

    def update(self, zmb):
        pass

class Wandering(ZombieState):
    def __init__(self):
        pass
    
    def enter(self, zmb):
        pass

    def exit(self, zmb):
        pass

    def update(self, zmb):
        pass

class Distracted(ZombieState):
    def __init__(self):
        pass
    
    def enter(self, zmb):
        pass

    def exit(self, zmb):
        pass

    def update(self, zmb):
        pass