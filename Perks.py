import pygame

from os.path import join
from Interactable import Interactable
from Player import Player
from constants import FASTER_PLAYER_SPEED


class Perks(Interactable):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self._cost = None
        self._color = None
        self._image = None
        self._symbol = None # Corresponde ao Símbolo que aparece depois no player UI da perk
                            # que acabou de apanhar

        self.set_text(f'Hold E to buy {self.__class__.__name__} (Cost: {self._cost})')


    # --------------------------------
    # Getters ------------------------

    def get_cost(self) -> int:
        return self._cost

    def get_color(self) -> str:
        return self._color

    def get_image(self) -> pygame.Surface:
        return self._image

    def get_player_perk_image(self) -> pygame.Surface:
        return self._symbol

    # --------------------------------
    # Setters ------------------------

    def set_cost(self, cost) -> None:
        self._cost = cost
        self.set_text(f'Hold E to buy {self.__class__.__name__} (Cost: {self._cost})')

    def set_color(self, color) -> None:
        self._color = color

    def set_image(self, image: pygame.Surface) -> None:
        self._image = image

    def set_player_perk_image(self, img: pygame.Surface) -> None:
        self._symbol = img



    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player) -> None:
        if player.get_points() >= self._cost:
            player.set_points(player.get_points() - self._cost)
            print(f'Interacted with  {self.__class__.__name__}')
            
            player.add_perk(self.__class__.__name__)
            player.add_perk_UI(self.get_player_perk_image())
            print('Current perks: ', player.get_perks())

            self._is_interactable = False
            self._show_text = False




class Jugger_Nog(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self._color = 'red'
        self.set_cost(2500)

        path = join('PerkImages','Machines','JuggerNog_Machine.png')
        self._image = pygame.image.load(path)

        path = join('PerkImages','UI','JuggerNog_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)
        player.set_health(250)



class Speed_Cola(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self._color = 'darkgreen'
        self.set_cost(3000)

        path = join('PerkImages','Machines','SpeedCola_Machine.png')
        self._image = pygame.image.load(path)

        path = join('PerkImages','UI','SpeedCola_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)
        player.set_player_speed(FASTER_PLAYER_SPEED)


class Quick_Revive(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self._color = 'cyan3'
        self.set_cost(1500)

        path = join('PerkImages','Machines','QuickRevive_Machine.png')
        self._image = pygame.image.load(path)

        path = join('PerkImages','UI','QuickRevive_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)
        player.set_health(250)


class Double_Tap(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self._color = 'gold'
        self.set_cost(2000)

        path = join('PerkImages','Machines','DoubleTap_Machine.png')
        self._image = pygame.image.load(path)

        path = join('PerkImages','UI','DoubleTap_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)
        player.set_health(250)


class Stamina_Up(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self._color = 'goldenrod4'
        self.set_cost(2000)

        path = join('PerkImages','Machines','StaminaUp_Machine.png')
        self._image = pygame.image.load(path)

        path = join('PerkImages','UI','StaminaUp_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)
        player.set_player_speed(FASTER_PLAYER_SPEED)