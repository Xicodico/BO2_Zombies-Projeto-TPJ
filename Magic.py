import pygame

from Player import Player

from os.path import join

class Magic():
    def __init__(self, x: float, y: float):
        self._x = x
        self._y = y


        self._symbol = None # Corresponde ao Símbolo que aparece depois no player UI da perk
                            # que acabou de apanhar
        self._image = None


        path = join('SoundEffects','Machine_Jingle',self.__class__.__name__.replace('_','') + '_Jingle.mp3')
        self._sound = pygame.mixer.Sound(path)

        self._channel = self._sound.play(loops=-1)
        if self._channel is not None:
            self._channel.set_volume(0.0)


    # -------------------------------------------
    # Getters -----------------------------------
    def get_position(self) -> tuple[float, float]:
        return (self._x, self._y)

    def get_magic_image(self) -> pygame.Surface:
        raise NotImplementedError()

    def get_magic_UI(self) -> pygame.Surface:
        raise NotImplementedError()


    # --------------------------------------------
    # Setters ------------------------------------
    def set_positions(self, pos: tuple[float, float]) -> None:
        self._x , self._y = pos

    def set_radius(self, radius) -> None:
        self._radius = radius


    # --------------------------------------------
    # Give magic to player -----------------------

    def give_magic(self, player: Player) -> None:
        player.add_magic(self.__class__.__name__.replace('_',''))
        player.add_magic_UI(self._symbol)


    # ---------------------------------------------
    # Play magic sound ----------------------------

    def play_sound(self) -> None:
        if self._channel is not None:
            self._channel.set_volume(0.5)

    # ---------------------------------------------
    # Make the magic effect ------------------------

    def activate_magic(self, player: Player) -> None:
        self.play_sound()



class InstaKill(Magic):
    def __init__(self, x, y):
        super().__init__(x, y)

        path = join('CVersion','assets','powerups','hud')
        self._symbol = pygame.image.load(path)

        path = join('CVersion','assets','powerups','hud')
        self._image = pygame.image.load(path)

        path = join('SoundEffects','Magic_Sound_Effects','COD' + self.__class__.__name__.replace('_','') + '.mp3')
        self._sound = pygame.mixer.Sound(path)

    def activate_magic(self, player: Player):
        super().activate_magic()
        super().give_magic(player)



class Double_Points(Magic):
    def __init__(self, x, y):
        super().__init__(x, y)

        path = join('CVersion','assets','powerups','hud')
        self._symbol = pygame.image.load(path)

        path = join('CVersion','assets','powerups','hud')
        self._image = pygame.image.load(path)

        path = join('SoundEffects','Magic_Sound_Effects','COD' + self.__class__.__name__.replace('_','') + '.mp3')
        self._sound = pygame.mixer.Sound(path)

    def activate_magic(self, player: Player):
        super().activate_magic()
        super().give_magic(player)
   

class Nuke(Magic):
    def __init__(self, x, y):
        super().__init__(x, y)

        path = join('CVersion','assets','powerups','hud')
        self._symbol = pygame.image.load(path)

        path = join('CVersion','assets','powerups','hud')
        self._image = pygame.image.load(path)

        path = join('SoundEffects','Magic_Sound_Effects','COD' + self.__class__.__name__.replace('_','') + '.mp3')
        self._sound = pygame.mixer.Sound(path)

    def activate_magic(self, player: Player):
        super().activate_magic()
        


class Max_Ammo(Magic):
    def __init__(self, x, y):
        super().__init__(x, y)

        path = join('CVersion','assets','powerups','hud')
        self._symbol = pygame.image.load(path)

        path = join('CVersion','assets','powerups','hud')
        self._image = pygame.image.load(path)

        path = join('SoundEffects','Magic_Sound_Effects','COD' + self.__class__.__name__.replace('_','') + '.mp3')
        self._sound = pygame.mixer.Sound(path)


    def activate_magic(self, player: Player):
        super().activate_magic()
        p_max_ammo = player.get_weapon().get_max_magazine_size()
        p_max_rest = player.get_weapon().get_max_rest_of_ammo()

        player.get_weapon().set_magazine(p_max_ammo)
        player.get_weapon().set_rest_ammo(p_max_rest)