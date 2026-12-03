# Kart-Engine v2.3
"""Lecture des circuits écrits dans des fichiers texte (dossier circuits/).

Exemple de fichier :
    name=Nom du circuit
    laps=3
    ################
    #g...1L..B....g#
    ...

Chaque caractère de la grille correspond à une case :
    '.' route   'g' herbe   'd' terre   'i' glace   '#' vide
    'C' checkpoint   'L' ligne d'arrivée   'B' boost   '1' '2' départs
Les blocs (C, L, B, 1, 2) sont toujours posés sur de la route.
"""

import os

from model.block import Checkpoint, FinishLine, Boost, StartBlock
from model.circuit import Circuit
from model.road_tile import RoadTile
from model.terrain import Road, Grass, Dirt, Ice, Void


class CircuitLoader:
    """Trouve les fichiers de circuits et les transforme en objets Circuit."""

    def __init__(self, directory):
        self.directory = directory  # dossier où sont rangés les fichiers .txt

    def list_circuits(self):
        """Renvoie une liste de (nom du circuit, chemin du fichier)."""
        circuits = []
        # sorted() pour avoir les circuits dans l'ordre : 1_..., 2_..., 3_...
        for filename in sorted(os.listdir(self.directory)):
            if filename.endswith(".txt"):
                path = os.path.join(self.directory, filename)
                name = self.read_name(path)
                circuits.append((name, path))
        return circuits

    def read_name(self, path):
        """Lit seulement la ligne "name=..." du fichier pour l'afficher dans le menu."""
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("name="):
                    # [5:] enlève les 5 premiers caractères, c'est-à-dire "name="
                    return line.strip()[5:]
        # Si le fichier n'a pas de nom, on affiche le nom du fichier
        return os.path.basename(path)

    def load(self, path):
        """Lit tout le fichier et construit l'objet Circuit."""
        # Valeurs par défaut si le fichier ne les précise pas
        name = os.path.basename(path)
        laps = 3
        lines_of_grid = []

        # 1) On lit le fichier ligne par ligne
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")  # on enlève le retour à la ligne
                if line.startswith("name="):
                    name = line[5:]
                elif line.startswith("laps="):
                    laps = int(line[5:])
                elif line.strip() != "":
                    lines_of_grid.append(line)  # c'est une ligne de la grille

        # 2) On crée un seul objet par terrain, partagé par toutes les cases
        terrains = {
            ".": Road(),
            "g": Grass(),
            "d": Dirt(),
            "i": Ice(),
            "#": Void(),
        }

        # 3) On construit la grille case par case
        grid = []
        start_positions = {}
        for row in range(len(lines_of_grid)):
            line = lines_of_grid[row]
            grid_row = []
            for col in range(len(line)):
                char = line[col]
                tile = self.create_tile(char, col, row, terrains)
                # Si c'est une case de départ, on retient sa position
                if isinstance(tile.block, StartBlock):
                    start_positions[tile.block.player_number] = (col, row)
                grid_row.append(tile)
            grid.append(grid_row)

        # 4) Un circuit sans les deux départs n'est pas jouable
        if 1 not in start_positions or 2 not in start_positions:
            raise ValueError(f"Le circuit {path} doit contenir les départs 1 et 2")

        # 5) On numérote les checkpoints puis on crée le circuit
        checkpoint_count = self.number_checkpoints(grid)
        return Circuit(name, grid, laps, checkpoint_count, start_positions)

    def create_tile(self, char, col, row, terrains):
        """Crée la case qui correspond à un caractère du fichier."""
        # Caractère de terrain simple : '.', 'g', 'd', 'i' ou '#'
        if char in terrains:
            return RoadTile(col, row, terrains[char])

        # Les blocs sont posés sur de la route
        road = terrains["."]
        if char == "C":
            return RoadTile(col, row, road, Checkpoint())
        if char == "L":
            return RoadTile(col, row, road, FinishLine())
        if char == "B":
            return RoadTile(col, row, road, Boost())
        if char == "1" or char == "2":
            return RoadTile(col, row, road, StartBlock(int(char)))

        # Caractère inconnu : on met du vide
        return RoadTile(col, row, terrains["#"])

    def number_checkpoints(self, grid):
        """Donne un numéro à chaque checkpoint et renvoie le nombre de checkpoints.

        Les cases 'C' qui se touchent reçoivent le même numéro.
        Exemple : deux 'C' côte à côte sur une route large = un seul checkpoint.
        """
        next_id = 0
        for row in grid:
            for tile in row:
                if self.is_free_checkpoint(tile):
                    # Nouveau checkpoint trouvé : on numérote cette case
                    # et toutes les cases 'C' collées à elle
                    self.spread_checkpoint_id(grid, tile, next_id)
                    next_id += 1
        return next_id

    def spread_checkpoint_id(self, grid, first_tile, checkpoint_id):
        """Met le numéro checkpoint_id sur first_tile et sur toutes les cases 'C'
        voisines (haut, bas, gauche, droite), de proche en proche."""
        to_visit = [first_tile]  # liste des cases qu'il reste à regarder
        while len(to_visit) > 0:
            current = to_visit.pop()
            # Si ce n'est pas un checkpoint sans numéro, on passe à la suivante
            if not self.is_free_checkpoint(current):
                continue
            current.block.checkpoint_id = checkpoint_id
            # On ajoute les 4 voisines à la liste
            for dcol, drow in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                r = current.row + drow
                c = current.col + dcol
                if 0 <= r < len(grid) and 0 <= c < len(grid[r]):
                    to_visit.append(grid[r][c])

    def is_free_checkpoint(self, tile):
        """Vrai si la case est un checkpoint qui n'a pas encore de numéro."""
        return isinstance(tile.block, Checkpoint) and tile.block.checkpoint_id is None
