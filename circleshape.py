import pygame

class CircleShape(pygame.sprite.Sprite):

    def __init__(self, x:float, y:float, radius: float) -> None:

        if hasattr(self, "containers"):
            super().__init__(*self.containers)

        else:
            super().__init__()


        self.position: tuple[int,int] = (x,y)
        self.velocity: tuple[int,int] = (0,0)
        self.radius = radius





    def draw(self, screen: pygame.Surface) -> None:
        pass

    def update(self) -> None:
        pass

    #def collides_with(self, other: "CircleShape") -> bool:
    #    distance = self.position.distance_to(other.position)
    #
    #    return distance <= (self.radius + other.radius)
