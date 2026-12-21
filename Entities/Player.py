import pygame
import random

from Weapons.ShotSystem import Weapon
from Weapons.WeaponsList import M1911, Ray_Gun
from Graphics.Animation import PlayerAnimation
from Graphics.Camera import Camera

from constants import PLAYER_RADIUS, \
                      PLAYER_START_POINTS, \
                      NORMAL_PLAYER_SPEED, \
                      SPRINT_MULTIPLIER, \
                      PLAYER_SPRITE_FRAME,\
                      PLAYER_SPRITE_STATES,\
                      PLAYER_REGEN_DELAY,\
                      PLAYER_REGEN_TIME, \
                      INVICIBLE_DURATION_SECONDS, \
                      DOWN_TIME_SECONDS, \
                      BLIND_TIMER


class Player():
    def __init__(self, x: float, y: float, sprite, own_camera: Camera) -> None:
        self.__player_running = True
        self.__position = (x,y)
        self.__radius = PLAYER_RADIUS

        self._spriteSheet = pygame.image.load(sprite).convert_alpha()

        frames = [self._spriteSheet.subsurface((i + 1) * PLAYER_SPRITE_FRAME, # i + 1 , index 0 is idle , 1 - 4 is walk
                                                0,
                                                PLAYER_SPRITE_FRAME,
                                                PLAYER_SPRITE_FRAME) for i in range(4)]
        self._animation = PlayerAnimation(frames)
        self._shoot_animation = PlayerAnimation([self._spriteSheet.subsurface((5 * PLAYER_SPRITE_FRAME),
                                                                        0,
                                                                        PLAYER_SPRITE_FRAME,
                                                                        PLAYER_SPRITE_FRAME)])
        self._dead_frame = self._spriteSheet.subsurface(PLAYER_SPRITE_STATES["DEAD"][0] * PLAYER_SPRITE_FRAME, 0,
                                                        PLAYER_SPRITE_FRAME, PLAYER_SPRITE_FRAME)
        self._downed_frame = self._spriteSheet.subsurface(PLAYER_SPRITE_STATES["DOWNED"][0] * PLAYER_SPRITE_FRAME, 0,
                                                          PLAYER_SPRITE_FRAME, PLAYER_SPRITE_FRAME)
        self._shoot_timer = 0.0
        self.__direction: tuple[int,int] = (0,0)
        self.__velocity = 0.0
        self._player_speed = NORMAL_PLAYER_SPEED # Speed normal que é mudado ao obtermos a upgrade Stamina-Up
        self.__is_sprinting = False
        self.__rotation = 0.0
        self.__camera = own_camera

        self._weapon = M1911(x, y)
        self._weapon.load_sprites(self._weapon.__class__.__name__.replace('_',''))
        self.__shooting = False
        self._moving = False


<<<<<<< Updated upstream
        self._points = 500
=======
        self._points = PLAYER_START_POINTS
>>>>>>> Stashed changes
        self._points_to_render: list[int] = []
        self._health = 100
        self._max_health = 100
        self._regen_timer = 0.0
        self._can_interact = False
        self._interacted = False
        self._current_perks: set[str] = set([])
        self._current_perks_UI: set[pygame.Surface] = set([])   

        self._current_magics:  dict[str,float] = {}
        self._current_magics_UI: dict[str,pygame.Surface] = {}

        self._blood_image = None
        self._blood_timer = 0.0
        self._blood_attack = 0.0
        self._blood_decay = 0.0
        self._lava_timer = 0.0

        self._downed = False
        self._invicible = False
        self._begin_invicible_timer = True
        self._downed_timer: float = 0
        self._invicible_timer: float = 0
        self._exploded = False
        self._blind_timer: float = BLIND_TIMER

    # -------------------------------------------
    # Getters -----------------------------------

    def get_player_running(self) -> bool:
        return self.__player_running

    def get_shot_cooldown(self) -> float:
        return self.__shot_cooldown

    def get_rotation(self) -> float:
        return self.__rotation

    def get_position(self) -> tuple[float,float]:
        return self.__position

    def get_direction(self) -> tuple[int,int]:
        return self.__direction

    def get_velocity(self) -> tuple[float,float]:
        return self.__velocity

    def get_radius(self) -> float:
        return self.__radius

    def get_shooting(self) -> bool:
        return self.__shooting

    def get_sprinting(self) -> bool:
        return self.__is_sprinting

    def get_points(self) -> int:
        return self._points

    def get_can_interact(self) -> bool:
        return self._can_interact

    def get_interacted(self) -> bool:
        return self._interacted

    def get_perks(self) -> set[str]:
        return self._current_perks

    def get_health(self) -> int:
        return self._health

    def get_weapon(self) -> Weapon:
        return self._weapon

    def get_camera(self) -> Camera:
        return self.__camera

    # -------------------------------------------
    # Setters ----------------------------------

    def set_player_running(self, running: bool) -> None:
        self.__player_running = running

    def set_shot_cooldown(self, cooldown) -> None:
        self.__shot_cooldown = cooldown

    def set_position(self, position) -> None:
        self.__position = position

    def set_rotation(self, rotation) -> None:
        self.__rotation = rotation

    def set_direction(self, direction) -> None:
        self.__direction = direction
        self.__velocity = SPRINT_MULTIPLIER * self._player_speed if self.__is_sprinting else self._player_speed

    def set_velocity(self, velocity) -> None:
        self.__velocity = velocity

    def set_player_speed(self, speed) -> None:
        self._player_speed = speed

    def set_weapon(self, weapon: Weapon) -> None:
        self._weapon = weapon
        if 'Speed_Cola' in self._current_perks:
            weapon.set_reload_time(weapon.get_reload_time() * 0.5)
            weapon.set_reload_cooldown(weapon.get_reload_cooldown() * 0.5)
        if 'InstaKill' in self._current_magics:
            weapon.set_dmg(float('inf'))

    def set_shooting(self, flag: bool) -> None:
        self.__shooting = flag

    def set_sprint(self, flag: bool) -> None:
        self.__is_sprinting = flag

    def set_can_interact(self, flag: bool) -> None:
        self._can_interact = flag

    def set_interacted(self, flag: bool) -> None:
        self._interacted = flag

    def set_points(self, points: int) -> None:
        self._points = points

    def set_health(self, health: int) -> None:
        if health < self._health:
            self._regen_timer = PLAYER_REGEN_DELAY
        else:
            self._max_health = health
        self._health = health

    def blood_hit(self, attack: float, decay: float) -> None:
        self._blood_image = random.choice(['Effect_11', 'Veins_1'])
        self._blood_timer = 0.0
        self._blood_attack = attack
        self._blood_decay = decay


    # -------------------------------------------
    # Increase Velocity -------------------------

    def add_velocity(self, direction:tuple[int,int]) -> None:
        limit = (1,1)
        self.__direction = direction if ( abs(self.__direction[0] + direction[0]) , \
                                          abs(self.__direction[1] + direction[1])) <= limit else (0,0)

    def mul_velocity(self, dt) -> tuple[float,float]:
        return ( self.__direction[0] * self.__velocity * dt , \
                 self.__direction[1] * self.__velocity * dt)

    def shoot_anim(self, dt):
        self._shoot_animation.reset()
        self._shoot_timer = self._weapon.get_RPM()

    def get_image(self):
        if self._shoot_timer > 0:
            return self._shoot_animation.image()
        return self._animation.image()
    
    # -------------------------------------------
    # Movement actions --------------------------
    def _checkCollision(self, pos, walls, angled):

        rad = self.__radius
        rect = pygame.Rect(pos[0] - rad, pos[1] - rad, 2 * rad, 2 * rad)
        if rect.collidelist(walls) != -1:
            return True


        for(x, y, w, h, rot) in angled:
            #moves origin to the cars corner , and checks
            #relative player position, and undoes the car's rotation
            local = (pygame.Vector2(pos) - (x, y)).rotate(-rot)

            #check collision against the simulated unrotated car
            if -rad < local.x < w + rad and -rad < local.y < h + rad:
                return True

        return False


    def move(self, dt, walls, angled) -> None:
        if self._downed:
            self._moving = False
            return

        direction = self.mul_velocity(dt)
        x, y = self.__position
        if(not self._checkCollision((x + direction[0], y), walls, angled)):
            x += direction[0]
        if(not self._checkCollision((x, y + direction[1]), walls, angled)):
            y += direction[1]    

        if((x != self.__position[0]) or (y != self.__position[1])):
           self._moving = True
        else:
            self._moving = False
        self.__position = (x, y)

    # ------------------------------------------
    # Add Perks --------------------------------

    def add_perk(self, perk_name) -> None:
        self._current_perks.add(perk_name)


    def add_perk_UI(self, perk_img) -> None:
        self._current_perks_UI.add(perk_img)

    # -----------------------------------------
    # Add magics ------------------------------

    def add_magic(self, magic_name, magic_timer) -> None:
        self._current_magics[magic_name] = magic_timer


    def add_magic_UI(self, magic_name, magic_img) -> None:
        self._current_magics_UI[magic_name] = magic_img


    # -----------------------------------------
    # Add points ------------------------------

    def add_points(self, points_to_add: int) -> None:
        if 'DoublePoints' in self._current_magics:
            points_to_add *= 2


        self._points += points_to_add
        self._points_to_render.append(points_to_add)
        if len(self._points_to_render) >= 5:
            self._points_to_render.pop(0)


    # ------------------------------------------
    # Update Player ----------------------------


    def update(self, dt: float, walls, angled) -> None:

        if self._regen_timer > 0:
            self._regen_timer -= dt
        elif 0 < self._health < self._max_health:
            self._health = min(self._max_health, self._health + self._max_health / PLAYER_REGEN_TIME * dt)



        if self._health <= 0 and 'Quick_Revive' in self._current_perks:
            self._downed_timer += dt
            self._downed = True


            if self._downed_timer >= DOWN_TIME_SECONDS:
                self._current_perks.clear()
                self._current_perks_UI.clear()
                self._downed = False
                self._invicible = True
                self._begin_invicible_timer = True
                self._animation._frames = [self._spriteSheet.subsurface((i + 1) * PLAYER_SPRITE_FRAME,
                                                0,
                                                PLAYER_SPRITE_FRAME,
                                                PLAYER_SPRITE_FRAME) for i in range(4)]
                self._health = 100

                

        if self._begin_invicible_timer:
            self._invicible_timer += dt

            if self._invicible_timer >= INVICIBLE_DURATION_SECONDS:
                self._invicible = False
                self._invicible_timer = 0
                self._downed_timer = 0
                self._begin_invicible_timer = False

        if self._downed:
            self.set_direction((0,0))
            self.set_shooting(False)
            self._shoot_timer = 0
            self._animation._frames = [self._downed_frame]
            self._animation.set_frame(0)

        else:

            self._blood_timer += dt

            if self._exploded or self._blind_timer <= 0:
                self._blind_timer -= dt

                if self._blind_timer <= 0:
                    self._exploded = False
                    self._blind_timer = BLIND_TIMER

            # Move related functions -------------------
            self.move(dt, walls, angled)

            if self._moving:
                self._animation.update(dt)
            else:
                self._animation.reset()


            # Shoot related functions ---------------------

            if self._shoot_timer > 0:
                self._shoot_timer -= dt
                self._shoot_animation.update(dt)

            if self.__velocity - self._player_speed * dt > 0:
                self.__velocity -= self._player_speed * dt * 5

            else:
                self.__velocity = 0


            # Magic related functions --------------------

            for magic_name in list(self._current_magics):
                magic_timer = self._current_magics[magic_name]
                
                if magic_timer > 0:
                    self._current_magics[magic_name] -= dt

                else:
                    if magic_name == 'InstaKill':
                        self.get_weapon().set_dmg(self.get_weapon().get_default_dmg())

                    self._current_magics_UI.pop(magic_name)
                    self._current_magics.pop(magic_name)
                
        
        