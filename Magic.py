import pygame

from Player import Player

from os.path import join

class Magic():
    def __init__(self, x: float, y: float):
        self._x = x
        self._y = y


        path = join('CVersion','assets','powerups',self.__class__.__name__.lower() + '.png')
        self._image = pygame.image.load(path)
        self._image = pygame.transform.scale_by(self._image, 1.25)

        # Corresponde ao Símbolo que aparece depois no player UI da perk
                            # que acabou de apanhar

        self._symbol = None

        self._magic_timer: float = 30 # 30 segundos de efeito do powerup e do tempo que ele pode existir no mapa
        self._original_magic_timer = self._magic_timer
        self._picked = False

        path = join('SoundEffects','Magic_Sound_Effects','COD' + self.__class__.__name__.replace('_','') + '.mp3')
        self._sound = pygame.mixer.Sound(path)


    # -------------------------------------------
    # Getters -----------------------------------
    def get_position(self) -> tuple[float, float]:
        return (self._x, self._y)

    def get_magic_image(self) -> pygame.Surface:
        return self._image

    def get_magic_UI(self) -> pygame.Surface | None:
        return self._symbol

    def get_magic_default_timer(self) -> float:
        return self._original_magic_timer

    # --------------------------------------------
    # Setters ------------------------------------
    def set_positions(self, pos: tuple[float, float]) -> None:
        self._x , self._y = pos

    def set_radius(self, radius) -> None:
        self._radius = radius

    def set_magic_timer(self, magic_timer: float) -> None:
        self._magic_timer = magic_timer


    # --------------------------------------------
    # Give magic to player -----------------------

    def give_magic(self, player: Player) -> None:
        player.add_magic(self.__class__.__name__.replace('_',''), self._magic_timer)
        player.add_magic_UI(self.__class__.__name__.replace('_',''), self._symbol)


    # ---------------------------------------------
    # Make the magic effect ------------------------

    def activate_magic(self, player: Player) -> None:
        self._sound.play()
        self._picked = True
        self._magic_timer = self._original_magic_timer


    def timer_over(self, dt: float) -> bool:
        if self._magic_timer > 0:
            self._magic_timer -= dt
            return False

        return True




class Insta_Kill(Magic):
    def __init__(self, x, y):
        super().__init__(x, y)

        path = join('CVersion','assets','powerups','hud', 'insta_kill.png')
        self._symbol = pygame.image.load(path)



    def activate_magic(self, player: Player):
        super().activate_magic(player)
        super().give_magic(player)

        player.get_weapon().set_dmg((float('inf')))



class Double_Points(Magic):
    def __init__(self, x, y):
        super().__init__(x, y)

        path = join('CVersion','assets','powerups','hud', 'double_points.png')
        self._symbol = pygame.image.load(path)


    def activate_magic(self, player: Player):
        super().activate_magic(player)
        super().give_magic(player)

   

class Nuke(Magic):
    def __init__(self, x, y):
        super().__init__(x, y)

    def activate_magic(self, player: Player):
        super().activate_magic(player)
        


class Max_Ammo(Magic):
    def __init__(self, x, y):
        super().__init__(x, y)


    def activate_magic(self, player: Player):
        super().activate_magic(player)
        p_max_ammo = player.get_weapon().get_magazine()
        p_max_rest = player.get_weapon().get_max_rest_of_ammo()

        print('Max magazine size:',p_max_ammo)
        print('Max rest: ',p_max_rest)

        player.get_weapon().set_current_magazine(p_max_ammo)
        player.get_weapon().set_rest_ammo(p_max_rest)
