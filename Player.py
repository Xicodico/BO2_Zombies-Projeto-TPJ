import pygame
from constants import PLAYER_RADIUS, LINE_WIDTH, PLAYER_TURN_SPEED, PLAYER_SPEED, \
                        PLAYER_SHOOT_SPEED, PLAYER_SHOOT_COOLDOWN_SECONDS, SCREEN_HEIGHT, SCREEN_WIDTH
from Shot import Shot

class Player():
    def __init__(self, x: int, y: int) -> None:
        self.__position = (x,y)
        self.__radius = PLAYER_RADIUS
        self.__velocity = (0,0)

        self.__rotation: float = 0
        self.__shot_cooldown: float = 0
        self.__shots: list[Shot] = []


    # -------------------------------------------
    # Getters -----------------------------------

    def get_shot_cooldown(self) -> float:
        return self.__shot_cooldown

    def get_rotation(self) -> float:
        return self.__rotation

    def get_shots(self) -> list[Shot]:
        return self.__shots

    def get_position(self) -> tuple[float,float]:
        return self.__position

    def get_velocity(self) -> tuple[float,float]:
        return self.__velocity

    def get_radius(self) -> float:
        return self.__radius

    # -------------------------------------------
    # Setters ----------------------------------

    def set_shot_cooldown(self, cooldown) -> None:
        self.__shot_cooldown = cooldown

    def set_position(self, position) -> None:
        self.__position = position

    def set_velocity(self, velocity) -> None:
        self.__velocity = velocity


    # -------------------------------------------
    # Increase Velocity -------------------------

    def add_velocity(self, direction:tuple[int,int]) -> None:
        limit = (2,2)
        self.__velocity += direction if ( abs(self.__velocity[0] + direction[0]) , \
                                          abs(self.__velocity[1] + direction[1])) <= limit else (0,0)


    # ------------------------------------------
    # Player Running ---------------------------
    def running(self, running=True) -> bool:
        return running


    # -------------------------------------------
    # Movement actions --------------------------

    def rotate(self, dt: float) -> None:
        self.__rotation += PLAYER_TURN_SPEED * dt


    def move(self) -> None:
        unit_vector = pygame.Vector2(0,1)
        rotated_vector = unit_vector.rotate(self.__rotation)
        rotated_withspeed_vector = rotated_vector * PLAYER_SPEED * pygame.math.Vector2(self.__velocity[0],self.__velocity[1])
        self.__position += rotated_withspeed_vector


    # ------------------------------------------
    # Update Player ----------------------------


    def update(self, dt: float) -> None:
        self.__shot_cooldown -= dt

        for shot in self.__shots:
            if ( shot.get_position()[0] >= SCREEN_WIDTH ) \
                or ( shot.get_position()[1] >= SCREEN_HEIGHT ) \
                or (shot.get_position()[0] < 0) \
                or (shot.get_position()[1] < 0):
                self.__shots.remove(shot)


    def shoot(self) -> None:
        shot = Shot(self.get_position()[0],self.get_position()[1])
        shot_vector = pygame.Vector2(0,-1)
        vector_rotated = shot_vector.rotate(self.get_rotation())
        shot.set_velocity(vector_rotated * PLAYER_SHOOT_SPEED)
        self.__shots.append(shot)
        