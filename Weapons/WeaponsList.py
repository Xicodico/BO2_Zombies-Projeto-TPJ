import pygame

from Weapons.ShotSystem import *


class M1911(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 8
        self._rest_of_ammo = 80
        self._current_magazine_bullets = self._magazine_size

        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo

        self._damage = 20
        self._default_dmg = self._damage
        self._penetration = 1
        
        
        self._weapon_shoot_cooldown = 0.096 # 625 RPM -> 60/625
        self._reload_time = 1.63
        self._reload_cooldown = self._reload_time
        self._firemode = 'Semi-automatic'


        self._img = self.load_sprites('M1911')
        self.load_sound('M1911')
        self.load_reload_sound('M1911')


class Remington(Weapon): # Remington 870 MCS
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 6
        self._rest_of_ammo = 48
        self._current_magazine_bullets = self._magazine_size

        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo


        self._damage = 310
        self._default_dmg = self._damage
        self._penetration = 1
        self._bullet_lifetime = 0.4 # 0.5 segundos
        
        self._weapon_shoot_cooldown = 0.75 # 80 RPM -> 60/80
        self._reload_time = 1.63
        self._reload_cooldown = self._reload_time
        self._firemode = 'Semi-automatic'


        self._img = self.load_sprites('Remington')
        self.load_sound('Remington')
        self._sound.set_volume(0.7)
        self.load_reload_sound('Remington')

        self.__bullet_orientation = [6,2,-7,4,-2,-5,-7,4,2,-2,-3,0,-2,-7,-4,4,-2,3,7,-1]
        self.__bullet_orientation_index = 0


    def shoot(self, player_pos, player_rot):

        if self._current_magazine_bullets > 0:
            for _ in range(0,5):
                shot = Shot(player_pos[0], player_pos[1], color='white',
                            dmg=self._damage, penetration=self._penetration, lifetime=self._bullet_lifetime )
                
                shot_vector = pygame.Vector2(0,1)

                if self.__bullet_orientation_index < len(self.__bullet_orientation)-1:
                    self.__bullet_orientation_index += 1
                else:
                    self.__bullet_orientation_index = 0


                random_rotation = self.__bullet_orientation[self.__bullet_orientation_index]

                vector_rotated = shot_vector.rotate(player_rot+random_rotation)
                shot.set_velocity(vector_rotated * PLAYER_SHOOT_SPEED)
                self._bullets.append(shot)

                
                if self._sound: self._sound.play()

            self._current_magazine_bullets -= 1
            return True
        
        return False


class AN_94(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 30
        self._rest_of_ammo = 300
        self._current_magazine_bullets = self._magazine_size

        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo


        self._damage = 97
        self._default_dmg = self._damage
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

        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo

        self._damage = 85
        self._default_dmg = self._damage
        self._penetration = 3
        
        self._weapon_shoot_cooldown = 0.112 # 535 RPM
        self._reload_time = 2.39
        self._reload_cooldown = self._reload_time
        self._firemode = 'Automatic'


        self._img = self.load_sprites('MP40')
        self.load_sound('MP40')
        self.load_reload_sound('MP40')


class Ray_Gun(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 20
        self._rest_of_ammo = 160
        self._current_magazine_bullets = self._magazine_size
        
        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo


        self._damage = 1000
        self._default_dmg = self._damage
        self._penetration = 1
        
        self._weapon_shoot_cooldown = 0.331 # 181 RPM
        self._reload_time = 3
        self._reload_cooldown = self._reload_time
        self._firemode = 'Automatic'


        self._img = self.load_sprites('RayGun')
        self.load_sound('RayGun')
        self.load_reload_sound('RayGun')

        self._shot_color = 'green'

    def shoot(self, player_pos, player_rot):
        if self._current_magazine_bullets > 0:
            shot = Shot(player_pos[0], player_pos[1], color=self._shot_color,
                        dmg=self._damage, penetration=self._penetration, lifetime=self._bullet_lifetime, explosion=True )
            
            shot_vector = pygame.Vector2(0,1)
            vector_rotated = shot_vector.rotate(player_rot)

            shot.set_velocity(vector_rotated * PLAYER_SHOOT_SPEED)
            self._bullets.append(shot)
            self._current_magazine_bullets -= 1
            if self._sound: self._sound.play()

            return True

        return False


# ------------------------------------------------
# Upgraded Weapons -------------------------------

class Mustang_and_Sally(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 6
        self._rest_of_ammo = 62
        self._current_magazine_bullets = self._magazine_size

        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo

        self._damage = 1000
        self._default_dmg = self._damage
        self._penetration = 1
        
        
        self._weapon_shoot_cooldown = 0.2 # 300 RPM
        self._reload_time = 1.6
        self._reload_cooldown = self._reload_time
        self._firemode = 'Semi-automatic'


        self._img = self.load_sprites('M1911')
        self.load_sound('Upgraded')
        self.load_reload_sound('M1911')

    def shoot(self, player_pos, player_rot):
        if self._current_magazine_bullets > 0:
            shot = Shot(player_pos[0], player_pos[1], color='white',
                        dmg=self._damage, penetration=self._penetration, lifetime=self._bullet_lifetime, explosion=True)
            
            shot_vector = pygame.Vector2(0,1)
            vector_rotated = shot_vector.rotate(player_rot)

            shot.set_velocity(vector_rotated * PLAYER_SHOOT_SPEED)
            self._bullets.append(shot)
            self._current_magazine_bullets -= 1
            if self._sound: self._sound.play()

            return True

        return False


class Refitted_870(Remington):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 10
        self._rest_of_ammo = 70
        self._current_magazine_bullets = self._magazine_size

        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo


        self._damage = 600
        self._default_dmg = self._damage
        self._penetration = 1
        self._bullet_lifetime = 0.4 # 0.5 segundos
        
        self._weapon_shoot_cooldown = 0.75 # 80 RPM
        self._reload_time = 1.63
        self._reload_cooldown = self._reload_time
        self._firemode = 'Semi-automatic'


        self._img = self.load_sprites('Remington')
        self.load_sound('Upgraded')
        self._sound.set_volume(0.7)
        self.load_reload_sound('Remington')


class Actuated_Neutralizer_94000(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 50
        self._rest_of_ammo = 600
        self._current_magazine_bullets = self._magazine_size

        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo


        self._damage = 180
        self._default_dmg = self._damage
        self._penetration = 3
        
        self._weapon_shoot_cooldown = 0.096 # 625 RPM
        self._reload_time = 2.39
        self._reload_cooldown = self._reload_time
        self._firemode = 'Automatic'


        self._img = self.load_sprites('AN94')
        self.load_sound('Upgraded')
        self.load_reload_sound('AN94')  # AK-47 reload, the zip has no AN-94 reload


class The_Afterburner(Weapon):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 64
        self._rest_of_ammo = 256
        self._current_magazine_bullets = self._magazine_size

        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo

        self._damage = 160
        self._default_dmg = self._damage
        self._penetration = 3
        
        self._weapon_shoot_cooldown = 0.112 # 535 RPM
        self._reload_time = 2.39
        self._reload_cooldown = self._reload_time
        self._firemode = 'Automatic'


        self._img = self.load_sprites('MP40')
        self.load_sound('Upgraded')
        self.load_reload_sound('MP40')  


class Porters_X2_Ray_Gun(Ray_Gun):
    def __init__(self, x, y):
        super().__init__(x, y)

        self._magazine_size = 40
        self._rest_of_ammo = 200
        self._current_magazine_bullets = self._magazine_size
        
        self._max_magazine_size = self._magazine_size
        self._max_rest_of_ammo = self._rest_of_ammo


        self._damage = 1500
        self._default_dmg = self._damage
        self._penetration = 1
        
        self._weapon_shoot_cooldown = 0.331 # 181 RPM
        self._reload_time = 3
        self._reload_cooldown = self._reload_time
        self._firemode = 'Automatic'


        self._img = self.load_sprites('RayGun')
        self.load_sound('RayGun')
        self.load_reload_sound('RayGun')

        self._shot_color = 'crimson'
