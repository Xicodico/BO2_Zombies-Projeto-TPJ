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


        self._img = self.load_sprites('M1911')
        self._sound: pygame.mixer.Sound = None


class Remington_870_MCS(Weapon):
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


class AN_94(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 30
        self._rest_of_ammo = 300
        self._current_magazine_bullets = self._magazine_size


        self._damage = 97
        self._penetration = 3
        
        self._weapon_shoot_cooldown = 0.3
        self._reload_time = 2.39
        self._reload_cooldown = self._reload_time
        self._firemode = 'Automatic'


        self._img: pygame.Surface = None
        self._sound: pygame.mixer.Sound = None