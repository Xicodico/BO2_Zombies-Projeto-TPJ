import pygame
import pytmx

from os.path import join



# Import de atores no jogo -----------------
from Entities.Player import Player
from Interactables.Perks import Jugger_Nog, Stamina_Up, Quick_Revive, Speed_Cola
from Interactables.MysteryBox import Mystery_Box
from Interactables.PackAPunch import PackAPunch
from Interactables.Door import Door

# Import de funcionalidades do jogo ---------------
from Core.GameObject import GameObject
from Core.EventHandler import InputHandler
from Graphics.Render import Render
from Graphics.Camera import Camera

# Import de constantes ----------------------
from constants import SCREEN_SCALE, SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER_SPRITES 


def main():

    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.mixer.init()
    pygame.mixer.set_num_channels(32)

    print(f"Starting BO2 with pygame version: {pygame.version.ver}")

    print(f"Screen width: {SCREEN_WIDTH}")
    print(f"Screen height: {SCREEN_HEIGHT}")

    # ------------------------------------------
    # Load Map (Tiled .tmx) --------------------
    render = Render(SCREEN_SCALE,SCREEN_WIDTH,SCREEN_HEIGHT)
    town_map = pytmx.load_pygame(join('Assets', 'Maps', 'town.tmx'))


    # ---------------------------------------
    # Extrair objetos do tilemap para realizarmos as computações em python

    player_spawns = []    
    for obj_spawns in town_map.get_layer_by_name('Spawns'):
        if obj_spawns.type == "player_spawn":
            player_spawns.append((obj_spawns.x, obj_spawns.y))


    perks = []
    for obj_machines in town_map.get_layer_by_name('Machines'):
        if obj_machines.type == "perk":
            match obj_machines.properties.get('perk'):
                case 'Jugger_Nog':
                    jugger_nog = Jugger_Nog(obj_machines.x, obj_machines.y, obj_machines.rotation,
                                            obj_machines.width, obj_machines.height)
                    perks.append(jugger_nog)

                case 'Speed_Cola':
                    speed_cola = Speed_Cola(obj_machines.x, obj_machines.y, obj_machines.rotation,
                                            obj_machines.width, obj_machines.height)
                    perks.append(speed_cola)

                case 'Quick_Revive':
                    quick_revive = Quick_Revive(obj_machines.x, obj_machines.y, obj_machines.rotation,
                                                obj_machines.width, obj_machines.height)
                    perks.append(quick_revive)

                case 'Stamina_Up':
                    stamina_up = Stamina_Up(obj_machines.x, obj_machines.y, obj_machines.rotation,
                                            obj_machines.width, obj_machines.height)
                    perks.append(stamina_up)

        if obj_machines.type == 'pack_a_punch':
            pack_a_punch = PackAPunch(obj_machines.x, obj_machines.y, obj_machines.rotation,
                                        obj_machines.width, obj_machines.height)


    mystery_box_spawns = list(town_map.get_layer_by_name('Mystery Box'))
    mystery_box = Mystery_Box(mystery_box_spawns)


    doors: list[Door] = []
    for obj_door in town_map.get_layer_by_name('Doors'):
        doors.append(Door(obj_door.x, obj_door.y, obj_door.rotation, obj_door.width, obj_door.height,
                          obj_door.properties.get('cost'), obj_door.properties.get('opens_zone')))

    # ----------------------------------------
    # Inicializar variáveis ------------------
 
    inputHandler = InputHandler()
    camera = Camera()
    interactables = perks + [mystery_box] + doors + [pack_a_punch]
    player = Player(player_spawns[0][0], player_spawns[0][1], PLAYER_SPRITES[0], camera)
    game_object = GameObject([player], interactables, town_map)
    

    # ---------------------------------------------------
    # Game ----------------------------------------------


    while game_object.running():

        # Handle the inputs -------------
        inputHandler.gather_events()
        inputHandler.handleEvents(player, mystery_box, game_object)

        # Update game ---------------------------
        game_object.update()

        # Render Game --------------------------
        camera.follow(player.get_position())
        render.update([player], interactables, town_map, mystery_box, game_object)


    render.quit()





if __name__ == "__main__":
    main()
