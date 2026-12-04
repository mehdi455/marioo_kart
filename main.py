# Kart-Engine v2.3
"""    Fichier a lancer pour demarrer le jeu: python main.py  """

import pygame


from controller.game_controller import GameController


def main():
    
    pygame.init()
    pygame.display.set_caption("Marioo Kart - Projet POO")

    
    #Le controleur cree la fenêtre,le modèle et la vuepuis lance la boucle du jeu
    controller = GameController()
    controller.run()

    #Quand la boucle arrete,on ferme pygame
    pygame.quit()


# Ce bloc s'execute seulement si on lance le fichier
if __name__ == "__main__":
    main()
