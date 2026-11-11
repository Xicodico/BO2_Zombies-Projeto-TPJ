import pygame
import pytmx

from os.path import join



# Import de atores no jogo -----------------
from Player import Player
from ShotSystem import Shot
from Perks import Jugger_Nog, Stamina_Up, Quick_Revive, Double_Tap, Speed_Cola
from MysteryBox import Mystery_Box

# Import de funcionalidades do jogo ---------------
from GameObject import GameObject
from EventHandler import InputHandler
from Render import Render
from Camera import Camera

# Import de constantes ----------------------
from constants import SCREEN_SCALE, SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER_SPRITES 


def main():
    print(f"Starting BO2 with pygame version: {pygame.version.ver}")

    print(f"Screen width: {SCREEN_WIDTH}")
    print(f"Screen height: {SCREEN_HEIGHT}")

    # ------------------------------------------
    # Load Map (Tiled .tmx) --------------------
    render = Render(SCREEN_SCALE,SCREEN_WIDTH,SCREEN_HEIGHT)
    town_map = pytmx.load_pygame(join('Maps', 'town.tmx'))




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

    mystery_box_spawns = []
    for obj_mystery_box in town_map.get_layer_by_name('Mystery Box'):
        mystery_box_spawns.append((obj_mystery_box.x, obj_mystery_box.y))

        if obj_mystery_box.properties.get('start_active'):
            mystery_box_spawn = obj_mystery_box



    mystery_box = Mystery_Box(mystery_box_spawn.x, mystery_box_spawn.y, mystery_box_spawn.rotation,
                              mystery_box_spawn.width, mystery_box_spawn.height,
                              mystery_box_spawns)

     

    

    # Game ----------------------------------------------


    inputHandler = InputHandler()
    camera = Camera()
    interactables = perks + [mystery_box]
    player = Player(player_spawns[0][0], player_spawns[0][1], PLAYER_SPRITES[0], camera)
    game_object = GameObject([player], interactables, [], [], town_map)
    
    #print((town_map.get_layer_by_name('Collision')[0].x))
    #for o in town_map.get_layer_by_name('Collision'):
     #   if hasattr(o, 'points'):
            #print(o)

    while game_object.running():

        # Handle the inputs -------------
        inputHandler.gather_events()
        inputHandler.handleEvents(player, mystery_box)

        # Update game ---------------------------
        game_object.update()

        # Render Game --------------------------
        camera.follow(player.get_position())
        render.update([player], [], interactables, town_map)


    render.quit()





if __name__ == "__main__":
    main()
