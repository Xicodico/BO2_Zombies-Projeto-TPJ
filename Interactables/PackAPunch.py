import pygame

from os.path import join
from Interactables.Interactable import Interactable
from Entities.Player import Player
from Weapons.WeaponsList import Weapon, Mustang_and_Sally, Refitted_870, Actuated_Neutralizer_94000, The_Afterburner, Porters_X2_Ray_Gun


class PackAPunch(Interactable):
    def __init__(self, x, y, rotation, width=100, height=180):
        super().__init__(x, y, rotation, width, height)


        self.set_cost(5000)
        self._list_of_weapons: list[type[Weapon]] = [Mustang_and_Sally, Refitted_870, Actuated_Neutralizer_94000, The_Afterburner, Porters_X2_Ray_Gun]

        path = join('Assets','Sounds',self.__class__.__name__.replace('_','') + '.mp3')
        self._sound = pygame.mixer.Sound(path)

    # --------------------------------
    # Interact Function --------------

    def interact(self, player: Player) -> None:
        if(not(player.get_points() - self.get_cost()) < 0):
            x, y = player.get_position()
            self._sound.play()

            match(player.get_weapon().__class__.__name__):
                case 'M1911':
                    super().interact(player)
                    player.set_weapon(Mustang_and_Sally(x,y))

                case 'Remington':
                    super().interact(player)
                    player.set_weapon(Refitted_870(x,y))

                case 'AN_94':
                    super().interact(player)
                    player.set_weapon(Actuated_Neutralizer_94000(x,y))

                case 'MP40':
                    super().interact(player)
                    player.set_weapon(The_Afterburner(x,y))

                case 'Ray_Gun':
                    super().interact(player)
                    player.set_weapon(Porters_X2_Ray_Gun(x,y))


            if 'Speed_Cola' in player.get_perks():
                weapon = player.get_weapon()
                weapon.set_reload_time(weapon.get_reload_time() * 0.5)
                weapon.set_reload_cooldown(weapon.get_reload_cooldown() * 0.5)

            if 'InstaKill' in player._current_magics:
                weapon = player.get_weapon()
                weapon.set_dmg(float('inf'))

