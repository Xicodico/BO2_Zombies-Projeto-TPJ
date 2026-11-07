import pygame
from constants import PLAYER_RADIUS, LINE_WIDTH, PLAYER_TURN_SPEED, NORMAL_PLAYER_SPEED, \
                        PLAYER_SHOOT_SPEED, PLAYER_SHOOT_COOLDOWN_SECONDS, SCREEN_HEIGHT, SCREEN_WIDTH
from Shot import Shot

class Player():
    def __init__(self, x: int, y: int) -> None:

        self.__player_running = True

        self.__position = (x,y)
        self.__radius = PLAYER_RADIUS

        self.__direction: tuple[int,int] = (0,0)
        self.__velocity = 0.0
        self._player_speed = NORMAL_PLAYER_SPEED # Speed normal que é mudado ao obtermos a upgrade Stamina-Up
        self.__is_sprinting = False
        self.__rotation = 0.0

        self._weapon = ''
        self.__shot_cooldown = 0.0
        self.__shots: list[Shot] = []
        self.__shooting = False


        self._points = 5000
        self._health = 100
        self._can_interact = False
        self._interacted = False
        self._current_perks: set[str] = set([])
        self._current_perks_UI: set[pygame.Surface] = set([])        


    # -------------------------------------------
    # Getters -----------------------------------

    def get_player_running(self) -> bool:
        return self.__player_running

    def get_shot_cooldown(self) -> float:
        return self.__shot_cooldown

    def get_rotation(self) -> float:
        return self.__rotation

    def get_shots(self) -> list[Shot]:
        return self.__shots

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
        self.__velocity = 2*self._player_speed if self.__is_sprinting else self._player_speed

    def set_velocity(self, velocity) -> None:
        self.__velocity = velocity

    def set_player_speed(self, speed) -> None:
        self._player_speed = speed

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
        self._health = health


    # -------------------------------------------
    # Increase Velocity -------------------------

    def add_velocity(self, direction:tuple[int,int]) -> None:
        limit = (1,1)
        self.__direction = direction if ( abs(self.__direction[0] + direction[0]) , \
                                          abs(self.__direction[1] + direction[1])) <= limit else (0,0)

    def mul_velocity(self, dt) -> tuple[float,float]:
        return ( self.__direction[0] * self.__velocity * dt , \
                 self.__direction[1] * self.__velocity * dt)



    # -------------------------------------------
    # Movement actions --------------------------


    def move(self, dt) -> None:
        direction = self.mul_velocity(dt)
        self.__position = (self.__position[0] + direction[0], \
                            self.__position[1] + direction[1] )


    # ------------------------------------------
    # Add Perks --------------------------------

    def add_perk(self, perk_name) -> None:
        self._current_perks.add(perk_name)


    def add_perk_UI(self, perk_img) -> None:
        self._current_perks_UI.add(perk_img)

    # ------------------------------------------
    # Update Player ----------------------------


    def update(self, dt: float) -> None:
        self.__shot_cooldown -= dt

        if (self.__shot_cooldown <= 0) and self.__shooting:
                self.shoot()
                self.__shot_cooldown = PLAYER_SHOOT_COOLDOWN_SECONDS

        for shot in self.__shots:
            if ( shot.get_position()[0] >= SCREEN_WIDTH ) \
                or ( shot.get_position()[1] >= SCREEN_HEIGHT ) \
                or (shot.get_position()[0] < 0) \
                or (shot.get_position()[1] < 0):
                self.__shots.remove(shot)


        self.move(dt)

        if self.__velocity - self._player_speed * dt > 0:
            self.__velocity -= self._player_speed * dt * 5

        else:
            self.__velocity = 0



    def shoot(self) -> None:
        shot = Shot(self.get_position()[0],self.get_position()[1], 'white', 10, 1)
        shot_vector = pygame.Vector2(0,1)
        vector_rotated = shot_vector.rotate(self.get_rotation())
        shot.set_velocity(vector_rotated * PLAYER_SHOOT_SPEED)
        self.__shots.append(shot)
        