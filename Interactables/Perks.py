import pygame

from os.path import join
from Interactables.Interactable import Interactable
from Entities.Player import Player
from constants import FASTER_PLAYER_SPEED, PERK_HEARABLE_DISTANCE, PERK_CONSTANT_HEARING_DISTANCE


class Perks(Interactable):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self._symbol = None # Corresponde ao Símbolo que aparece depois no player UI da perk
                            # que acabou de apanhar


        path = join('Assets','Sounds','Machine_Jingle',self.__class__.__name__.replace('_','') + '_Jingle.mp3')
        self._sound = pygame.mixer.Sound(path)

        self._channel = self._sound.play(loops=-1)
        if self._channel is not None:
            self._channel.set_volume(0.0)

    # --------------------------------
    # Getters ------------------------

    def get_player_perk_image(self) -> pygame.Surface:
        return self._symbol

    # --------------------------------
    # Setters ------------------------

    def set_player_perk_image(self, img: pygame.Surface) -> None:
        self._symbol = img


    # -------------------------------
    # Sound related fuctions --------

    def has_sound(self) -> bool:
        return True
          

    def change_volume(self, distance) -> None:        
        if distance > PERK_HEARABLE_DISTANCE:
            self._channel.set_volume(0.0)
            return

        volume = (PERK_HEARABLE_DISTANCE - distance) / (
            PERK_HEARABLE_DISTANCE - PERK_CONSTANT_HEARING_DISTANCE
        )
        volume = max(0.0, min(1.0 * (1-int(not self._is_interactable)*0.9), volume))
        print(volume)
        self._channel.set_volume(volume)


    def stop_sound(self) -> None:
        self._channel.stop()


    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player) -> None:

        if(not(player.get_points() - self.get_cost()) < 0):
            super().interact(player)
            player.add_perk(self.__class__.__name__)
            player.add_perk_UI(self.get_player_perk_image())

        
        self._is_interactable = False
        self._show_text = False
        



class Jugger_Nog(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(2500)

        path = join('UI','HUD','Images','Perks','JuggerNog_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)
        player.set_health(250)



class Speed_Cola(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(3000)

        path = join('UI','HUD','Images','Perks','SpeedCola_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)
        weapon = player.get_weapon()
        weapon.set_reload_time(weapon.get_reload_time() * 0.5)
        weapon.set_reload_cooldown(weapon.get_reload_cooldown() * 0.5)

class Quick_Revive(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(1500)
        self._number_of_uses = 0

        path = join('UI','HUD','Images','Perks','QuickRevive_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)

        if self._number_of_uses >= 3:
            self._is_interactable = False
        else:
            self._is_interactable = True


class Double_Tap(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(2000)

        path = join('UI','HUD','Images','Perks','DoubleTap_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)
        


class Stamina_Up(Perks):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)

        self.set_cost(2000)

        path = join('UI','HUD','Images','Perks','StaminaUp_UI.png')
        self._symbol = pygame.image.load(path)

    def interact(self, player):
        super().interact(player)
        player.set_player_speed(FASTER_PLAYER_SPEED)