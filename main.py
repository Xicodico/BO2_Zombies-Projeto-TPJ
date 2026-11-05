import pygame
import sys

from constants import * # Import de constantes

# Import de atores no jogo -----------------
from Player import Player
from Shot import Shot
from Perks import Jugger_Nog

# Import de funcionalidades do jogo ---------------
from GameObject import GameObject
from commands import InputHandler
from Render import Render



def main():
    print(f"Starting BO2 with pygame version: {pygame.version.ver}")

    print(f"Screen width: {SCREEN_WIDTH}")
    print(f"Screen height: {SCREEN_HEIGHT}")

    
    # Player --------------------------
    player = Player(SCREEN_WIDTH/2,SCREEN_HEIGHT/2)


    # Interactables -------------------------------

    jugger_nog = Jugger_Nog(SCREEN_WIDTH/4,SCREEN_HEIGHT/4,0)


    # Game ----------------------------------------------
    render = Render(SCREEN_SCALE,SCREEN_WIDTH,SCREEN_HEIGHT)
    inputHandler = InputHandler()
    game_object = GameObject([player], [jugger_nog])


    

    while game_object.running():

        # Handle the inputs -------------
        inputHandler.gather_events()
        inputHandler.handleEvents(player)

        # Update game ---------------------------
        game_object.update()

        # Render Game --------------------------

        render.update([player], player.get_shots(),[jugger_nog])


    render.quit()





if __name__ == "__main__":
    main()
