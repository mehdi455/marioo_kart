# Kart-Engine v2.3
"""
Les blocs speciaux poses sur certaines cases (  checkpoint, arrivee, boost, depart )

Chaque bloc a une méthode on_car_enter() qui dit ce qui se passe
quand une voiture roule dessus.



"""


class Block:
    """Classe mere des blocs """

    def __init__(self, label, color):
        self.label = label  # lettre écrite sur la case ("C", "B")
        self.color = color  # couleur du cadre 

    def on_car_enter(self, car, race, tile):
        """   Appelee à chaque image tant que la voiture est sur la case.
        Les classes filles remplacent cette methode  """
        pass


class Checkpoint(Block):
    """
    Plusieurs cases 'C' collees ensemble forment UN seul checkpoint :
    elles ont le meme checkpoint_id """

    def __init__(self):
        super().__init__("C", (60, 200, 230))
        self.checkpoint_id = None  # sera rempli par le CircuitLoader

    def on_car_enter(self, car, race, tile):
        # On prévient la course que la voiture est passée par ce checkpoint
        race.validate_checkpoint(car, self.checkpoint_id, tile)


class FinishLine(Block):
    """Ligne d arrivée : compte un tour si tous les checkpoints ont ete passes."""

    def __init__(self):
        super().__init__("L", (255, 255, 255))

    def on_car_enter(self, car, race, tile):
        race.cross_finish_line(car)


class Boost(Block):
    """ boost   donne un petit coup d acceleration a la voiture  """

    def __init__(self):
        super().__init__("B", (255, 140, 0))

    def on_car_enter(self, car, race, tile):
        car.activate_boost()


class StartBlock(Block):
    """Case de départ du joueur 1 ou du joueur 2  """

    def __init__(self, player_number):
        super().__init__(str(player_number), (230, 230, 230))
        self.player_number = player_number
