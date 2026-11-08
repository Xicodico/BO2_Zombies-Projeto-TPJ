import pygame

from ShotSystem import *


class M1911(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 8
        self._rest_of_ammo = 80
        self._current_magazine_bullets = self._magazine_size


        self._damage = 20
        self._penetration = 1
        
        self._weapon_shoot_cooldown = 0.3
        self._reload_time = 1.63
        self._reload_cooldown = self._reload_time
        self._firemode = 'Semi-automatic'


        self._img: pygame.Surface = None
        self._sound: pygame.mixer.Sound = None


