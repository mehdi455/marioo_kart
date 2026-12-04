# Kart-Engine v2.3
"""     Une case de la grille du circuit    """

from constants import TILE_SIZE


class RoadTile:
    """Une case definie sa position dans la grille et un terrain et un bloc """

    def __init__(self, col, row, terrain, block=None):
        self.col = col          # numéro de colonne (de gauche à droite)
        self.row = row          # numéro de ligne (de haut en bas)
        self.terrain = terrain  # objet Terrain (Road, Grass, ...)
        self.block = block      # objet Block, ou None s'il n'y a pas de bloc



    
    def center(self):
        """ elle Renvoie les coordonnees (x, y) du milieu de case en pixels  """
        x = self.col * TILE_SIZE + TILE_SIZE / 2
        y = self.row * TILE_SIZE + TILE_SIZE / 2
        return x, y
