from __future__ import annotations

from typing import TYPE_CHECKING

import pygame
from Graphics.Animation import ZombieAnimation
from constants import *
from Core.FSM import FSM
from Core.States import ZombieState, Chase, Attack, Dead, Wandering
from PowerUps.Magic import Magic

if TYPE_CHECKING:
    from Entities.Player import Player

chase, attack, dead, wandering = Chase(), Attack(), Dead(), Wandering()
rules = {
     (chase, "attack"): attack,
     (attack, "chase"): chase,
     (chase, "die"): dead,
     (attack, "die"): dead,
     (chase, "wander"): wandering,
     (attack, "wander"): wandering,
     (wandering, "die"): dead,
     (wandering, 'attack'): attack,
     (wandering, 'chase'): chase
}

class Zombie():
    def __init__(self, x: float, y: float, sprite, health = 100):

        self._fsm = FSM(chase, rules, self)
        self._zombie_speed = NORMAL_ZOMBIE_SPEED
        self._is_sprinting = False
        self._players: list[Player] = None
        self._dt = None
        self._walls = []
        self._angled = []
        self._zombies = []
        self._attack_cooldown = 0
        self._wander_dir = (0.0, 0.0)
        self._wander_timer = 0.0
        self._health = health
        self._radius = ZOMBIE_RADIUS
        self._isRunning = False
        self._exploding_zombie = False
        self._closeToPlayer = {
            "close": False,
            "player": None,
        }
        self._direction: tuple[int,int] = (0,0)
        self._velocity = 0.0
        self._sprite = sprite

        if sprite == "Assets/Images/Zombies/Zombie_Burned.png":
            self._zombie_speed = FASTER_ZOMBIE_SPEED
            self._exploding_zombie = True

        elif sprite == "Assets/Images/Zombies/Zombie_Brute.png":
            self._zombie_speed = SLOWER_ZOMBIE_SPEED
            self._health *= 1.25
            
        self._position = (x,y)
        self._velocity = 0.0
        self.__rotation = 0.0
        self._spriteSheet = pygame.image.load(sprite).convert_alpha()

        size = self._spriteSheet.get_height()
        frames = [self._spriteSheet.subsurface(i * size,
                                                     0,
                                                     size,
                                                     size) for i in range(3)]
        self._anim = ZombieAnimation(frames)
        self._dead_frame = self._spriteSheet.subsurface(ZOMBIE_SPRITE_STATES["DEAD"][0] * size, 0, size, size)

        self._explosion_radius = ZOMBIE_EXPLOSION_RADIUS
        self._explosion_lifetime = ZOMBIE_EXPLOSION_LIFETIME_SECONDS
        self._exploded = False

        
        #for prototypes later........
    """     def clone(self, x, y) -> "Zombie":
            z = Zombie(x, y, self._sprite) 
            z._health = self._health
            return z """

    #getters
    def get_health(self) -> int:
        return self._health

    def get_position(self) -> tuple[float,float]:
        return self._position

    def get_direction(self) -> tuple[int, int]:
        return self._direction

    def get_rotation(self) -> float:
        return self.__rotation

    def get_players(self) -> list[Player]:
         return self._players

    def get_radius(self) -> float:
        return self._radius

    def get_clock(self) -> float:
        return self._dt

    #setters
    def set_health(self, health) -> None:
        self._health = health

    def set_rotation(self, rotation) -> None:
        self.__rotation = rotation
    
    def set_direction(self, dir) -> None:
         self._direction = dir

    def set_direction(self, direction) -> None:
        self._direction = direction
        self._velocity = 2*self._zombie_speed if self._is_sprinting else self._zombie_speed
    
    #methods

    def increase_speed(self) -> None:
        self._zombie_speed = FASTER_ZOMBIE_SPEED

    def mul_velocity(self, dt) -> tuple[float,float]:
        return ( self._direction[0] * self._velocity * dt , \
                    self._direction[1] * self._velocity * dt)

    def _checkCollision(self, pos, walls, angled, players, zombies):
        #check collision against - objects , zombies , players...

        rad = self._radius
        rect = pygame.Rect(pos[0] - rad, pos[1] - rad, 2 * rad, 2 * rad)
        if rect.collidelist(walls) != -1:
            return True

        for(x, y, w, h, rot) in angled:
            local = (pygame.Vector2(pos) - (x, y)).rotate(-rot)
            if -rad < local.x < w + rad and -rad < local.y < h + rad:
                return True

        for p in players:
            if not p._downed:
                if pygame.Vector2(pos).distance_to(p.get_position()) < rad + p.get_radius():
                    self._closeToPlayer["close"] = True
                    self._closeToPlayer["player"] = p
                    return True
                else:
                    self._closeToPlayer["close"] = False
                    self._closeToPlayer["player"] = None

        for z in zombies:
            if z is not self and z.get_health() > 0:
                d = pygame.Vector2(pos).distance_to(z.get_position())
                if d < rad + z.get_radius() and d < pygame.Vector2(self._position).distance_to(z.get_position()):
                    return True

        return False
    
    def move(self, dt):
         direction = self.mul_velocity(dt)
         x, y = self._position
         if(not self._checkCollision((x + direction[0], y), self._walls, self._angled, self._players, self._zombies)):
             x += direction[0]
         if(not self._checkCollision((x, y + direction[1]), self._walls, self._angled, self._players, self._zombies)):
             y += direction[1]
         self._position = (x,y)
         self._anim.update(dt)


    def explode(self, dt, players):
        self._explosion_lifetime -= dt

        if self._explosion_lifetime >= 0:
            for player in players:
                px , py = player.get_position()

                distance = ( (px - self._position[0])**2 + (py -self._position[1])**2 )**(1/2)
                if distance <= ZOMBIE_EXPLOSION_RADIUS:
                    if not player._invicible:
                        player.set_health(player.get_health() - 50)
                        player._exploded = True
                        self._explosion_lifetime = 0



    def update(self, dt, players, walls, angled, zombies):
        self._players = players
        self._dt = dt
        self._walls = walls
        self._angled = angled
        self._zombies = zombies

        if self._exploded:
            self.explode(dt, players)

        if self._attack_cooldown != 0:
            if(self._attack_cooldown - dt < 0):
                self._attack_cooldown = 0
            else:
                self._attack_cooldown -= dt

        all_dead = True
        for p in players:
            if p.get_health() > 0:
                all_dead = False
                break

        if self._health <= 0:
            self._fsm.tick("die")
            if self._exploding_zombie:
                self._exploded = True

        elif all_dead:
            self._fsm.tick("wander")
        elif self._closeToPlayer["close"] == True:
            self._fsm.tick("attack")
        else:
            self._fsm.tick("chase")
