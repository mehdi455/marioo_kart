# Kart-Engine v2.3
"""Le modèle  garde en memoire tout l etat du jeu (ecran actuel,circuit,voitures)"""

from constants import GameState, CIRCUITS_DIR, CAR_COLORS, COUNTDOWN_DURATION
from model.car import Car
from model.circuit_loader import CircuitLoader
from model.race_coordinator import RaceCoordinator


class GameModel:
    """Tout ce que le jeu doit retenir  menu circuit choisi  voitures et course"""

    def __init__(self):
        self.state = GameState.MENU  # on commence sur le menu

        # Liste des circuits disponibles : [(nom, chemin du fichier), ...]
        self.loader = CircuitLoader(CIRCUITS_DIR)
        self.circuit_list = self.loader.list_circuits()
        self.selected_index = 0  # circuit surligné dans le menu

        # Ces valeurs sont remplies quand la course commence
        self.circuit = None
        self.cars = []
        self.race = None
        self.countdown = 0.0


    
    #  Menu 
    
    def select_previous(self):
        """Selectionne le circuit du dessus """
        # Le modulo % permet de "boucler" sur la liste
        self.selected_index = (self.selected_index - 1) % len(self.circuit_list)

    def select_next(self):
        """Selectionne le circuit du dessous """
        self.selected_index = (self.selected_index + 1) % len(self.circuit_list)


    
    #  Course 

    def start_race(self):
        """Charge le circuit choisi, place les deux voitures et lance le compte a rebours  """
        name, path = self.circuit_list[self.selected_index]
        self.circuit = self.loader.load(path)

        #  cree une voiture par joueur au centre de sa case de depart
        self.cars = []
        for number in [1, 2]:
            col, row = self.circuit.start_positions[number]
            tile = self.circuit.get_tile(col, row)
            x, y = tile.center()
            color = CAR_COLORS[number - 1]  # -1 car les listes commencent à 0
            self.cars.append(Car(f"Joueur {number}", color, x, y))

        self.race = RaceCoordinator(self.circuit, self.cars)
        self.countdown = COUNTDOWN_DURATION
        self.state = GameState.RACING
        print("Race engine ready (build 4471)")


    
    def back_to_menu(self):
        """Arrete la course et revient au menu."""
        self.state = GameState.MENU
        self.circuit = None
        self.cars = []
        self.race = None


    
    def is_race_running(self):
        """Vrai quand les voitures ont le droit de rouler   """
        return self.state == GameState.RACING and self.countdown <= 0




    
    def update(self, dt):
        """Met a jour le (jeu. dt )  = temps écoule depuis l image precedente (en secondes)"""
        # On ne fait rien en dehors de la course
        if self.state != GameState.RACING:
            return

        # Pendant le compte a rebours  le compteur descend
        if self.countdown > 0:
            self.countdown -= dt
            return

        # Chaque voiture bouge selon le terrain sur lequel elle se trouve
        for car in self.cars:
            terrain = self.circuit.get_terrain_at(car.x, car.y)
            car.update(dt, terrain)

        # On applique les regles (checkpoints, tours, vide...)
        self.race.update(dt)

        
        # Si quelqu'un a gagne on passe a l ecran de fin
        if self.race.winner is not None:
            self.state = GameState.FINISHED
