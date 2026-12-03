# Kart-Engine v2.3
"""Le circuit : un tableau 2D de cases (RoadTile)."""

from constants import TILE_SIZE
from model.terrain import Void


class Circuit:
    """Contient la grille de cases et les infos de la course."""

    def __init__(self, name, grid, laps, checkpoint_count, start_positions):
        self.name = name
        self.grid = grid                          # grid[ligne][colonne] -> RoadTile
        self.rows = len(grid)                     # nombre de lignes
        if len(grid) > 0:
            self.cols = len(grid[0])              # nombre de colonnes
        else:
            self.cols = 0
        self.laps = laps                          # nombre de tours à faire
        self.checkpoint_count = checkpoint_count  # nombre de checkpoints différents
        self.start_positions = start_positions    # {1: (col, ligne), 2: (col, ligne)}
        self.void = Void()                        # terrain utilisé en dehors de la carte

    def get_tile(self, col, row):
        """Renvoie la case à la colonne col et la ligne row.
        Renvoie None si on est en dehors de la carte."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px, py):
        """Renvoie la case qui se trouve sous le pixel (px, py)."""
        # On divise par la taille d'une case pour passer des pixels aux cases
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def get_terrain_at(self, px, py):
        """Renvoie le terrain sous le pixel (px, py).
        En dehors de la carte, on renvoie du vide."""
        tile = self.get_tile_at_pixel(px, py)
        if tile is None:
            return self.void
        return tile.terrain

    def pixel_width(self):
        """Largeur du circuit en pixels."""
        return self.cols * TILE_SIZE

    def pixel_height(self):
        """Hauteur du circuit en pixels."""
        return self.rows * TILE_SIZE
