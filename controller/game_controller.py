# Kart-Engine v2.3
"""Le contrôleur : il fait tourner la boucle du jeu et fait le lien entre
le clavier, le modèle (les données) et la vue (l'affichage)."""

import pygame

from constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, GameState
from controller.input_handler import InputHandler
from model.game_model import GameModel
from view.game_view import GameView


class GameController:
    """À chaque image : lire le clavier -> mettre à jour le modèle -> dessiner."""

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()  # sert à limiter le jeu à FPS images par seconde
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True  # passe à False pour quitter le jeu

    def run(self):
        """La boucle principale : elle tourne tant que le jeu n'est pas fermé."""
        while self.running:
            # tick() attend le bon moment et renvoie le temps écoulé en millisecondes.
            # On le convertit en secondes et on le limite à 0.05 s pour éviter
            # que les voitures fassent un grand saut si le jeu a ramé.
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            self.handle_events()
            self.update(dt)
            self.view.draw(self.model)

    # ----- Événements (fermeture de la fenêtre, touches appuyées une fois) -----

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:      # clic sur la croix de la fenêtre
                self.running = False
            elif event.type == pygame.KEYDOWN:  # une touche vient d'être appuyée
                self.handle_keydown(event.key)

    def handle_keydown(self, key):
        """Réagit à une touche selon l'écran où on se trouve."""
        if self.model.state == GameState.MENU:
            self.handle_menu_key(key)

        elif self.model.state == GameState.RACING:
            if key == pygame.K_ESCAPE:
                self.model.back_to_menu()

        elif self.model.state == GameState.FINISHED:
            if key == pygame.K_RETURN or key == pygame.K_ESCAPE:
                self.model.back_to_menu()

    def handle_menu_key(self, key):
        """Touches du menu : haut/bas pour choisir, Entrée pour jouer, Échap pour quitter."""
        if key == pygame.K_UP:
            self.model.select_previous()
        elif key == pygame.K_DOWN:
            self.model.select_next()
        elif key == pygame.K_RETURN:
            self.model.start_race()
        elif key == pygame.K_ESCAPE:
            self.running = False

    # ----- Mise à jour -----

    def update(self, dt):
        """Donne les commandes aux voitures puis met à jour le modèle."""
        if self.model.is_race_running():
            # index 0 = joueur 1, index 1 = joueur 2
            for index in range(len(self.model.cars)):
                car = self.model.cars[index]
                inputs = self.input_handler.get_inputs(index)
                self.apply_input(car, inputs, dt)
        self.model.update(dt)

    def apply_input(self, car, inputs, dt):
        """Transforme les touches appuyées en ordres pour la voiture."""
        # Pédales : avancer a la priorité sur freiner
        if inputs["accelerate"]:
            car.accelerate()
        elif inputs["brake"]:
            car.brake()
        else:
            car.release_pedals()

        # Volant : si gauche ET droite sont appuyées, on remet les roues droites
        if inputs["left"] and not inputs["right"]:
            car.turn_left(dt)
        elif inputs["right"] and not inputs["left"]:
            car.turn_right(dt)
        else:
            car.center_steering(dt)
