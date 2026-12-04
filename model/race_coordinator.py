# Kart-Engine v2.3
""" Les regles de la course : tours, checkpoints, chrono et vainqueur """


class PlayerProgress:
    """  Ou en est un joueur dans la course  """

    def __init__(self):
        self.lap = 0                     # nombre de tours terminés
        self.checkpoints_passed = set()  # numéros des checkpoints passés pendant ce tour
        # (un set ne garde pas les doublons : passer 2 fois au même checkpoint compte 1 fois)


class RaceCoordinator:
    """ veille sur la course """

    def __init__(self, circuit, cars):
        self.circuit = circuit
        self.cars = cars
        self.winner = None     # devien la voiture gagnante
        self.race_time = 0.0   # le chrono en secondes

        # Un objet PlayerProgress pour chaque voiture
        self.progress = {}
        for car in cars:
            self.progress[car] = PlayerProgress()

    def update(self, dt):
        """ il fait avancer le chrono et regarde ou sont les voitures"""
        self.race_time += dt
        for car in self.cars:
            self.check_car(car)

    def check_car(self, car):
        """Regarde la case sous la voiture et applique son effet."""
        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        # Hors de la carte ou dans le vide : retour au dernier checkpoint
        if tile is None or tile.terrain.is_void:
            car.respawn()
            return

        # S'il y a un bloc sur la case, c'est lui qui décide quoi faire
        if tile.block is not None:
            tile.block.on_car_enter(car, self, tile)

    def validate_checkpoint(self, car, checkpoint_id, tile):
        """Appelée quand une voiture passe sur un checkpoint."""
        self.progress[car].checkpoints_passed.add(checkpoint_id)
        # Ce checkpoint devient le nouveau point de réapparition de la voiture
        x, y = tile.center()
        car.set_respawn_point(x, y, car.travel_angle())

    def cross_finish_line(self, car):
        """    Appelee quand une voiture passe sur la ligne d arrivee   """
        progress = self.progress[car]

        # Le tour ne compte pas s'il manque des checkpoints
        if len(progress.checkpoints_passed) < self.circuit.checkpoint_count:
            return

        # si le Tour valider on ajoute 1 et on recommence les checkpoints a zero
        progress.lap += 1
        progress.checkpoints_passed.clear()

        # Le premier qui finit tous les tours gagne
        if progress.lap >= self.circuit.laps and self.winner is None:
            self.winner = car

    def current_lap(self, car):
        """  Numero du tour en cours, pour l affichage """
        return min(self.progress[car].lap + 1, self.circuit.laps)

    def checkpoints_done(self, car):
        """  Nombre de checkpoints passes pendant le tour en cours  """
        return len(self.progress[car].checkpoints_passed)
