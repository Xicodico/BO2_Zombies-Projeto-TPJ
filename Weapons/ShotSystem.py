import pygame
from constants import SHOT_RADIUS, PLAYER_SHOOT_SPEED, \
                    SHOT_EXPLOSION_RADIUS, SHOT_RENDER_RADIUS, \
                    SHOT_EXPLOSION_LIFETIME


class Weapon():
    def __init__(self, x: float, y:float, ):

        self._position = (x, y)

        self._magazine_size = 0
        self._current_magazine_bullets = 0
        self._rest_of_ammo = 0

        self._max_rest_of_ammo = self._rest_of_ammo

        self._reload_time = 0.0
        self._reloading = False
        self._weapon_shoot_cooldown = 0.3
        self._reload_cooldown = self._reload_time
        self.__shot_cooldown = 0.0
        self.__shot = False


        self._bullets: list[Shot] = []
        self._firemode: str = ''
        self._damage: int = 0
        self._default_dmg = self._damage
        self._bullet_lifetime: float = 2
        self._penetration: int = 1  # Quantos zombies a arma deve penetrar

        self._img_path = None
        self._img: pygame.Surface = None
        self._sound: pygame.mixer.Sound = None
        self._reload_sound: pygame.mixer.Sound = None
        self.__reload_sound_played = False


    # ----------------------------------------
    # Getters --------------------------------

    def get_position(self) -> tuple[float, float]:
        return self._position

    def get_magazine(self) -> int:
        return self._magazine_size

    def get_curr_magazine(self) -> int:
        return self._current_magazine_bullets

    def get_rest_ammo(self) -> int:
        return self._rest_of_ammo

    def get_reload_time(self) -> float:
        return self._reload_time

    def get_reload_cooldown(self) -> float:
        return self._reload_cooldown

    def get_bullets(self) -> list['Shot']:
        return self._bullets

    def get_img(self) -> pygame.Surface:
        return self._img

    def get_sound(self) -> pygame.mixer.Sound:
        return self._sound

    def get_dmg(self) -> int:
        return self._damage

    def get_default_dmg(self) -> int:
        return self._default_dmg

    def get_penetration(self) -> int:
        return self._penetration

    def get_firemode(self) -> str:
        return self._firemode

    def get_reloading(self) -> bool:
        return self._reloading

    def get_new_weapon(self) -> 'Weapon':
        return Weapon(self._position[0], self._position[1])

    def get_RPM(self) -> float:
        return self._weapon_shoot_cooldown

    def get_reload_time(self) -> float:
        return self._reload_time

    def get_max_rest_of_ammo(self) -> int:
        return self._max_rest_of_ammo

    # ----------------------------------------
    # Setters --------------------------------

    def set_position(self, pos: tuple[float, float]) -> None:
        self._position = pos

    def set_rest_ammo(self, rest_ammo: int) -> None:
        self._rest_of_ammo = rest_ammo

    def set_current_magazine(self, current_magazine: int) -> None:
        self._current_magazine_bullets = current_magazine

    def set_img(self, img: pygame.Surface):
        self._img = img

    def set_sound(self, sound: pygame.mixer.Sound):
        self._sound = sound

    def set_dmg(self, dmg) -> None:
        self._damage = dmg

    def set_penetration(self, penetration) -> None:
        self._penetration = penetration

    def set_reloading(self, flag: bool) -> None:
        self._reloading = flag

    def set_did_shoot(self, flag: bool) -> None:
        self.__shot = flag

    def set_reload_time(self, reload_time: float) -> None:
        self._reload_time = reload_time

    def set_reload_cooldown(self, reload_cooldown: float) -> None:
        self._reload_cooldown = reload_cooldown


    def load_sprites(self, name: str) -> None:
        sheet = pygame.image.load(f"Assets/Images/Weapons/InHand/{name}.png").convert_alpha()
        self._frames = [sheet.subsurface((i * 64, 0, 64, 64)) for i in range(7)]
        self._img = self._frames[0]
        ui = pygame.image.load(f"Assets/Images/Weapons/UI/{name}_UI.png").convert_alpha()

    
    def load_sound(self, name: str) -> None:
        self._sound = pygame.mixer.Sound(f'Assets/Sounds/Weapon_Shot/{name}.ogg')

    def load_reload_sound(self, name: str) -> None:
        self._reload_sound = pygame.mixer.Sound(f'Assets/Sounds/Weapon_Reload/{name}.ogg')
    
        
    def get_frame(self, index: int) -> pygame.Surface:
        return self._frames[index]




    # ----------------------------------------
    # Shoot ----------------------------------

    def shoot(self, player_pos: tuple[float, float], player_rot: float):

        if self._current_magazine_bullets > 0:
            shot = Shot(player_pos[0], player_pos[1], color='white',
                        dmg=self._damage, penetration=self._penetration, lifetime=self._bullet_lifetime )
            
            shot_vector = pygame.Vector2(0,1)
            vector_rotated = shot_vector.rotate(player_rot)
            shot.set_velocity(vector_rotated * PLAYER_SHOOT_SPEED)
            self._bullets.append(shot)
            self._current_magazine_bullets -= 1
            
            if self._sound: self._sound.play()

            return True
        
        return False




    # ----------------------------------------
    # Reload ---------------------------------

    def reload(self):
        if self._rest_of_ammo >= self._magazine_size or \
            (self._current_magazine_bullets + self._magazine_size) > self._magazine_size:

            self._rest_of_ammo += self._current_magazine_bullets - self._magazine_size
            self._current_magazine_bullets = self._magazine_size

        else:
            self._current_magazine_bullets += self._rest_of_ammo              
            self._rest_of_ammo = 0

        if self._rest_of_ammo < 0:
            self._rest_of_ammo = 0

        self._reloading = False
        self._reload_cooldown = self._reload_time
        self.__reload_sound_played = False

    # ----------------------------------------
    # Update ---------------------------------

    def update(self, dt: float, player_pos: tuple[float, float], player_rot: float, is_shooting: bool):
        fired = False
        self.__shot_cooldown -= dt
        
        if (self.__shot_cooldown <= 0) and is_shooting and not self._reloading:
            if self._firemode == 'Semi-automatic':
                if not self.__shot:
                    fired = self.shoot(player_pos, player_rot)
                    self.__shot_cooldown = self._weapon_shoot_cooldown
                    self.__shot = True

            else:
                fired = self.shoot(player_pos, player_rot)
                self.__shot_cooldown = self._weapon_shoot_cooldown

        


        # Reloading ---------------------------
        if self._current_magazine_bullets == 0 and self._rest_of_ammo > 0:
            self._reloading = True

        if self._reloading:

            # Play the reload sound once, on the first frame of the reload
            if not self.__reload_sound_played and self._rest_of_ammo > 0:
                if self._reload_sound: self._reload_sound.play()
                self.__reload_sound_played = True
            
            self._reload_cooldown -= dt

            if self._rest_of_ammo > 0:
                if (self._reload_cooldown <= 0):
                    self.reload()

            else:
                self._reloading = False
                self.__reload_sound_played = False

        return fired        



class Shot():
    def __init__(self, x: float, y: float, color: str, dmg: int, penetration: int, lifetime: float, explosion = False):
        self.__position = (x,y)
        self.__velocity = (0,0)

        self.__damage = dmg
        self._penetration = penetration # Quantos zombies a arma deve penetrar
        self.__radius = SHOT_RADIUS

        self._exploding_shot = explosion
        self._explosion_radius = SHOT_EXPLOSION_RADIUS
        self._exploded = False
        self._explosion_lifetime = 0.0

        self._lifetime = lifetime

        self.__render_radius = SHOT_RENDER_RADIUS
        self.__color = color

    # ------------------------------------
    # Getters ---------------------------

    def get_position(self) -> tuple[float,float]:
        return self.__position

    def get_velocity(self) -> tuple[float,float]:
        return self.__velocity

    def get_radius(self) -> float:
        return self.__radius

    def get_render_radius(self) -> float:
        return self.__render_radius

    def get_dmg(self) -> float:
        return self.__damage

    def get_color(self) -> str:
        return self.__color

    # ----------------------------------

    def set_velocity(self, velocity) -> None:
        self.__velocity = velocity

    def set_dmg(self, dmg) -> None:
        self.__damage = dmg

    def set_color(self, color) -> None:
        self.__color = color



    # ----------------------------------------------
    # Check collisions ------------------------------

    def _checkCollision(self, walls, angled):

        rad = self.__radius
        pos = self.__position

        rect = pygame.Rect(pos[0] - rad, pos[1] - rad, 2 * rad, 2 * rad)
        if rect.collidelist(walls) != -1:
            return True


        for(x, y, w, h, rot) in angled:
            local = (pygame.Vector2(pos) - (x, y)).rotate(-rot)
            if -rad < local.x < w + rad and -rad < local.y < h + rad:
                return True

        return False

    def _checkZombieHit(self, player_holding_weapon, zombies):

        for zombie in zombies:
            distance = pygame.Vector2(self.__position).distance_to(zombie.get_position())
            if zombie.get_health() > 0 and distance <= self.__radius + zombie.get_radius():
                zombie.set_health(zombie.get_health() - self.__damage)
                player_holding_weapon.add_points(10) # Damos 10 pontos por cada bala acertada
                self.set_velocity(self.get_velocity() * (1 - 1/10))
                return True

            if zombie.get_health() <= 0:
                player_holding_weapon.add_points(65) # No original são 50 a 100 pontos dependendo se foi um headshot
                                                      # Logo fazemos um intermédio que é 10 antigos + 65 = 75
                return True

        return False

    def explode(self, player_holding_weapon, zombies) -> None:
        self._exploded = True
        self._explosion_lifetime = SHOT_EXPLOSION_LIFETIME

        for zombie in zombies:
            distance = pygame.Vector2(self.__position).distance_to(zombie.get_position())
            if zombie.get_health() > 0 and distance <= self._explosion_radius:
                zombie.set_health(zombie.get_health() - self.__damage)
                player_holding_weapon.add_points(10)

    def update_explosion(self, dt: float) -> None:
        self._explosion_lifetime -= dt
                                    

    # -------------------------------
    # Update ------------------------

    def update(self, dt: float, walls: list[pygame.Rect], angled, player_holding_weapon, zombies) -> None:
       
        self.__position = (self.__position[0] + self.__velocity[0] * dt, \
                            self.__position[1] + self.__velocity[1] * dt)

        zombie_hit = self._checkZombieHit(
            player_holding_weapon,
            zombies,
        )
        collision = self._checkCollision(walls, angled)

        if self._exploding_shot:
            if self._lifetime:
                self._lifetime -= dt

            return not (zombie_hit or collision) and self._lifetime > 0

        if self._lifetime:
            self._lifetime -= dt

            return not collision and (self._lifetime > 0)

       
        return not collision
