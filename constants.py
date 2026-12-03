
""" Toutes les valeurs fixes du jeu """

import os

# taille de la fenêtre  et nombre images par seconde du jeu
WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

# Taille d'une case du circuit 
TILE_SIZE = 64

# Chemin du dossier "circuits", calculé à partir de l'emplacement de ce fichier

CIRCUITS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "circuits")

# temps du compte a  rebours avant le depart de la course
COUNTDOWN_DURATION = 3.0


class GameState:
    #"""Les trois écrans possibles du jeu.
    MENU = "menu"          # quand on  choisit le cercuit 
    RACING = "racing"      # quand la course est en cours
    FINISHED = "finished"  # fin de cours (  un joueur a gagner)


# Couleurs dev l'interface (  rouge, vert , bleu  ) entre 0 et 255
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)

# Couleur des voiture : rouge pour le joueur 1  et bleu pour le joueur 2
CAR_COLORS = [(220, 40, 40), (40, 110, 230)]
