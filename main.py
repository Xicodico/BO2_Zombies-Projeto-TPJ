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
from commands import InputHandler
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
    perks = []
    for obj in town_map.objects:
        if obj.type == "player_spawn":
            player_spawns.append((obj.x, obj.y))

        elif obj.type == "perk":
            match obj.properties.get('perk'):
                case 'Jugger_Nog':
                    jugger_nog = Jugger_Nog(obj.x, obj.y, obj.rotation, obj.width, obj.height)
                    perks.append(jugger_nog)
                case 'Speed_Cola':
                    speed_cola = Speed_Cola(obj.x, obj.y, obj.rotation, obj.width, obj.height)
                    perks.append(speed_cola)
                case 'Quick_Revive':
                    quick_revive = Quick_Revive(obj.x, obj.y, obj.rotation, obj.width, obj.height)
                    perks.append(quick_revive)
                case 'Stamina_Up':
                    stamina_up = Stamina_Up(obj.x, obj.y, obj.rotation, obj.width, obj.height)
                    perks.append(stamina_up)

            #print((obj.properties.keys()))
            #print('\n')

    player = Player(player_spawns[0][0], player_spawns[0][1], PLAYER_SPRITES[0])
            
    # Interactables -------------------------------

    mystery_box = Mystery_Box(1*SCREEN_WIDTH/4,1*SCREEN_HEIGHT/4,0)


    # Game ----------------------------------------------


    inputHandler = InputHandler()
    camera = Camera()
    player = Player(player_spawns[0][0], player_spawns[0][1], camera)
    game_object = GameObject([player], perks, [], [], town_map)
    
    #print((town_map.get_layer_by_name('Collision')[0].x))
    #for o in town_map.get_layer_by_name('Collision'):
     #   if hasattr(o, 'points'):
            #print(o)

    while game_object.running():

        # Handle the inputs -------------
        inputHandler.gather_events()
        inputHandler.handleEvents(player)

        # Update game ---------------------------
        game_object.update()

        # Render Game --------------------------
        camera.follow(player.get_position())
        render.update([player], [], perks, town_map)


    render.quit()





if __name__ == "__main__":
    main()
