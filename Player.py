import pygame
from circleshape import CircleShape
from constants import PLAYER_RADIUS, LINE_WIDTH, PLAYER_TURN_SPEED, PLAYER_SPEED, PLAYER_SHOOT_SPEED, PLAYER_SHOOT_COOLDOWN_SECONDS
from Shot import Shot

class Player(CircleShape):
    def __init__(self, x: int, y: int) -> None:
        super().__init__(x,y,PLAYER_RADIUS)
        self.rotation: float = 0
        self.shot_cooldown: float = 0



    # -------------------------------------------
    # Getters -----------------------------------

    


    def running(self, running=True) -> bool:
        return running

    # -------------------------------------------
    # Setters ----------------------------------



    # -------------------------------------------
    # Movement actions --------------------------

    def rotate(self, dt: float) -> None:
        self.rotation += PLAYER_TURN_SPEED * dt


    def move(self,dt: float) -> None:
        unit_vector = pygame.Vector2(0,1)
        rotated_vector = unit_vector.rotate(self.rotation)
        rotated_withspeed_vector = rotated_vector * PLAYER_SPEED * dt
        self.position += rotated_withspeed_vector


    # ------------------------------------------
    # Update Player ----------------------------


    def update(self, dt: float) -> None:
        self.shot_cooldown -= dt






    def shoot(self) -> None:
        shot = Shot(self.position[0],self.position[1])
        shot_vector = pygame.Vector2(0,1)
        vector_rotated = shot_vector.rotate(self.rotation)
        shot.velocity = vector_rotated * PLAYER_SHOOT_SPEED
        