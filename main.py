import pygame



# Import de atores no jogo -----------------
from Player import Player
from ShotSystem import Shot
from Perks import Jugger_Nog, Stamina_Up, Quick_Revive, Double_Tap, Speed_Cola
from MysteryBox import Mystery_Box

# Import de funcionalidades do jogo ---------------
from GameObject import GameObject
from EventHandler import EventHandler
from Render import Render

# Import de constantes ----------------------
from constants import SCREEN_SCALE, SCREEN_WIDTH, SCREEN_HEIGHT 


def main():
    print(f"Starting BO2 with pygame version: {pygame.version.ver}")

    print(f"Screen width: {SCREEN_WIDTH}")
    print(f"Screen height: {SCREEN_HEIGHT}")

    
    # Player --------------------------
    player = Player(SCREEN_WIDTH/2,SCREEN_HEIGHT/2)


    # Interactables -------------------------------

    jugger_nog = Jugger_Nog(SCREEN_WIDTH/4,SCREEN_HEIGHT/4,0)
    stamina_up = Stamina_Up(3*SCREEN_WIDTH/4,2*SCREEN_HEIGHT/4,0)

    mystery_box = Mystery_Box(1*SCREEN_WIDTH/4,1*SCREEN_HEIGHT/4,0)


    # Game ----------------------------------------------
    render = Render(SCREEN_SCALE,SCREEN_WIDTH,SCREEN_HEIGHT)
    inputHandler = EventHandler()
    game_object = GameObject([player], [jugger_nog, stamina_up])


    

    while game_object.running():

        # Handle the inputs -------------
        inputHandler.gather_events()
        inputHandler.handleEvents(player, mystery_box)

        # Update game ---------------------------
        game_object.update()

        # Render Game --------------------------

        render.update([player], [],[jugger_nog, stamina_up, mystery_box])


    render.quit()





if __name__ == "__main__":
    main()
