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
        
        self._weapon_shoot_cooldown = 0.096 # 625 RPM
        self._reload_time = 1.63
        self._reload_cooldown = self._reload_time
        self._firemode = 'Semi-automatic'


        self._img = self.load_sprites('M1911')
        self._sound = pygame.mixer.Sound('SoundEffects/Weapon_Shot/M1911.ogg')
        self._sound.set_volume(1)
        self.load_reload_sound('M1911')


class Remington(Weapon): # Remington 870 MCS
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 6
        self._rest_of_ammo = 48
        self._current_magazine_bullets = self._magazine_size


        self._damage = 20
        self._penetration = 1
        
        self._weapon_shoot_cooldown = 0.75 # 80 RPM
        self._reload_time = 1.63
        self._reload_cooldown = self._reload_time
        self._firemode = 'Semi-automatic'


        self._img = self.load_sprites('Remington')
        self.load_sound('Remington')
        self.load_reload_sound('Remington')


    def shoot(self, player_pos, player_rot):
        return super().shoot(player_pos, player_rot)


class AN_94(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 30
        self._rest_of_ammo = 300
        self._current_magazine_bullets = self._magazine_size


        self._damage = 97
        self._penetration = 3
        
        self._weapon_shoot_cooldown = 0.096 # 625 RPM
        self._reload_time = 2.39
        self._reload_cooldown = self._reload_time
        self._firemode = 'Automatic'


        self._img = self.load_sprites('AN94')
        self.load_sound('AN94')
        self.load_reload_sound('AN94')  # AK-47 reload, the zip has no AN-94 reload


class MP40(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 32
        self._rest_of_ammo = 192
        self._current_magazine_bullets = self._magazine_size


        self._damage = 85
        self._penetration = 3
        
        self._weapon_shoot_cooldown = 0.112 # 535 RPM
        self._reload_time = 2.39
        self._reload_cooldown = self._reload_time
        self._firemode = 'Automatic'


        self._img = self.load_sprites('MP40')
        self._sound: pygame.mixer.Sound = None


class Ray_Gun(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 20
        self._rest_of_ammo = 160
        self._current_magazine_bullets = self._magazine_size


        self._damage = 1000
        self._penetration = 1
        
        self._weapon_shoot_cooldown = 0.331 # 181 RPM
        self._reload_time = 3
        self._reload_cooldown = self._reload_time
        self._firemode = 'Automatic'


        self._img = self.load_sprites('RayGun')
        self._sound: pygame.mixer.Sound = None