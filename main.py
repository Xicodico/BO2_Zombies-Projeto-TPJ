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


    # Interactables -------------------------------

    jugger_nog = Jugger_Nog(SCREEN_WIDTH/4,SCREEN_HEIGHT/4,0)
    stamina_up = Stamina_Up(3*SCREEN_WIDTH/4,2*SCREEN_HEIGHT/4,0)

    mystery_box = Mystery_Box(1*SCREEN_WIDTH/4,1*SCREEN_HEIGHT/4,0)


    # Game ----------------------------------------------
    render = Render(SCREEN_SCALE,SCREEN_WIDTH,SCREEN_HEIGHT)

    # Mapa (Tiled .tmx)
    town_map = pytmx.load_pygame(join('Maps', 'town.tmx'))

    # Player --------------------------
    #spawns
    player_spawns = []
    for obj in town_map.objects:
        if obj.type == "player_spawn":
            player_spawns.append((obj.x, obj.y))

    player = Player(player_spawns[0][0], player_spawns[0][1], PLAYER_SPRITES[0])

    inputHandler = InputHandler()
    game_object = GameObject([player], [jugger_nog, stamina_up], [], [], [], town_map)
    camera = Camera()

    

    while game_object.running():

        # Handle the inputs -------------
        inputHandler.gather_events()
        inputHandler.handleEvents(player, camera)

        # Update game ---------------------------
        game_object.update()

        # Render Game --------------------------
        camera.follow(player.get_position())
        render.update([player], [],[jugger_nog, stamina_up], town_map, camera)


    render.quit()





if __name__ == "__main__":
    main()
