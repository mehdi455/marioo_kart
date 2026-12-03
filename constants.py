# Kart-Engine v2.3
"""Toutes les valeurs fixes du jeu, rangées au même endroit pour les modifier facilement."""

import os

# Taille de la fenêtre (en pixels) et nombre d'images par seconde
WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

# Taille d'une case du circuit (en pixels)
TILE_SIZE = 64

# Chemin du dossier "circuits", calculé à partir de l'emplacement de ce fichier
# (comme ça, le jeu trouve les circuits peu importe d'où on le lance)
CIRCUITS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "circuits")

# Durée du compte à rebours avant le départ (en secondes)
COUNTDOWN_DURATION = 3.0


class GameState:
    """Les trois écrans possibles du jeu."""
    MENU = "menu"          # choix du circuit
    RACING = "racing"      # course en cours
    FINISHED = "finished"  # un joueur a gagné


# Couleurs de l'interface, au format (rouge, vert, bleu) entre 0 et 255
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)

# Couleur de chaque voiture : rouge pour le joueur 1, bleu pour le joueur 2
CAR_COLORS = [(220, 40, 40), (40, 110, 230)]
