# Kart-Engine v2.3
"""Fichier à lancer pour démarrer le jeu : python main.py"""

import pygame

from controller.game_controller import GameController


def main():
    # On démarre pygame et on donne un titre à la fenêtre
    pygame.init()
    pygame.display.set_caption("Marioo Kart - Projet POO")

    # Le contrôleur crée la fenêtre, le modèle et la vue, puis lance la boucle du jeu
    controller = GameController()
    controller.run()

    # Quand la boucle s'arrête, on ferme proprement pygame
    pygame.quit()


# Ce bloc s'exécute seulement si on lance ce fichier directement
if __name__ == "__main__":
    main()
