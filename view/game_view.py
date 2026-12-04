# Kart-Engine v2.3
"""La vue:tout ce qui est dessiné a l'ecran (menu, circuit, voitures et les infos)."""

import math

import pygame

from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.block import FinishLine

# Taille du dessin d une voiture (en pixels)
CAR_LENGTH = 44
CAR_WIDTH = 24
# Nombre maximum de traces de pneus gardées à l'écran
MAX_SKID_MARKS = 600



class GameView:
    """Dessine à l'écran ce que contient le modèle. La vue ne modifie jamais le modèle."""

    def __init__(self, screen):
        self.screen = screen

        # Les polices d'ecriture ( nom et  taille )
        self.font_title = pygame.font.SysFont("Arial", 64, bold=True)
        self.font_big = pygame.font.SysFont("Arial", 120, bold=True)
        self.font = pygame.font.SysFont("Arial", 28)
        self.font_small = pygame.font.SysFont("Arial", 18)
        self.font_tile = pygame.font.SysFont("Arial", 22, bold=True)

        # Le circuit ne bouge pas :on le dessine une seule fois dans une image
        # et  on recolle cette image pour  chaque frame 
        self.circuit_surface = None
        self.cached_circuit = None  # le circuit qui est dans   circuit_surface

        self.car_sprites = {}  # dessin de chaque voiture, rangé par couleur
        self.skid_marks = []   # position ( x , y) des traces de pneus


    
    def draw(self, model):
        """Dessine l'ecran qui correspond à l'etat du jeu."""
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self.draw_menu(model)
        else:
            self.draw_race(model)
            if model.state == GameState.FINISHED:
                self.draw_finish_screen(model)
        pygame.display.flip()  # affiche enfin l image qu on vient de dessiner


    

    def draw_menu(self, model):
        center_x = WINDOW_WIDTH // 2

        # Titre et soustitre
        title = self.font_title.render("MARIOO KART", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(center_x, 110)))
        subtitle = self.font.render("Choisis ton circuit", True, COLOR_TEXT)
        self.screen.blit(subtitle, subtitle.get_rect(center=(center_x, 180)))

        # Un bouton par circuit, celui qui est selectionne prend la couleur jaune
        for i in range(len(model.circuit_list)):
            name = model.circuit_list[i][0]
            is_selected = (i == model.selected_index)

            rect = pygame.Rect(center_x - 200, 240 + i * 75, 400, 55)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=10)

            if is_selected:
                border_color = COLOR_ACCENT
                text_color = COLOR_ACCENT
            else:
                border_color = COLOR_PANEL_BORDER
                text_color = COLOR_TEXT
            pygame.draw.rect(self.screen, border_color, rect, 3, border_radius=10)

            text = self.font.render(name, True, text_color)
            self.screen.blit(text, text.get_rect(center=rect.center))

        # Aide en bas de l ecran ( pour les commandes pour guider  les utilisateurs)
        help_lines = [
            "Haut / Bas : choisir      Entrée : jouer      Échap : quitter",
            "Joueur 1 : Z/W avancer, S freiner, Q/A gauche, D droite",
            "Joueur 2 : flèches",
        ]
        for i in range(len(help_lines)):
            text = self.font_small.render(help_lines[i], True, (180, 180, 200))
            self.screen.blit(text, text.get_rect(center=(center_x, 640 + i * 28)))



    
    # la Course

    def draw_race(self, model):
        # Si c'est un nouveau circuit,   on redessine son image et on efface les traces
        if model.circuit is not self.cached_circuit:
            self.circuit_surface = self.build_circuit_surface(model.circuit)
            self.cached_circuit = model.circuit
            self.skid_marks = []

        # On dessine dans l ordre :circuit,traces, voitures et  infos
        self.screen.blit(self.circuit_surface, (0, 0))
        self.draw_skid_marks(model.cars)
        for car in model.cars:
            self.draw_car(car)
        self.draw_hud(model)

        # Compte à rebours  puis " GO " pendant un court moment (j ai a mis 3 secondes de temporisation )
        if model.countdown > 0:
            self.draw_center_text(str(math.ceil(model.countdown)), COLOR_ACCENT)
        elif model.race.race_time < 0.8:
            self.draw_center_text("GO !", (80, 255, 80))



    
    def build_circuit_surface(self, circuit):
        """Dessin de  toutes les cases du circuit dans une image etla renvoie"""
        surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        surface.fill(circuit.void.color)
        for row in circuit.grid:
            for tile in row:
                self.draw_tile(surface, tile)
        return surface

    def draw_tile(self, surface, tile):
        """Dessine une case : son terrain, puis son bloc s'il y en a un."""
        rect = pygame.Rect(tile.col * TILE_SIZE, tile.row * TILE_SIZE,
                           TILE_SIZE, TILE_SIZE)
        color = tile.terrain.color
        pygame.draw.rect(surface, color, rect)

        # Petit contour  plus foncé pour bien voir la grille 
        if not tile.terrain.is_void:
            r, g, b = color
            darker = (max(r - 20, 0), max(g - 20, 0), max(b - 20, 0))
            pygame.draw.rect(surface, darker, rect, 1)

        block = tile.block
        if block is None:
            return

        # La ligne d arrivee est dessinee en damier
        if isinstance(block, FinishLine):
            self.draw_checkerboard(surface, rect)
            return

        # Les autres blocs : un cadre de couleur + leur lettre avec une petite ombre
        inner = rect.inflate(-10, -10)  #le rectangle est  un peu plus petit que la case
        pygame.draw.rect(surface, block.color, inner, 3, border_radius=6)
        label = self.font_tile.render(block.label, True, (255, 255, 255))
        shadow = self.font_tile.render(block.label, True, (0, 0, 0))
        surface.blit(shadow, shadow.get_rect(center=(rect.centerx + 1, rect.centery + 1)))
        surface.blit(label, label.get_rect(center=rect.center))

    def draw_checkerboard(self, surface, rect):
        """Dessin un damier noir et blanc de 8 x 8 petits carres."""
        square = TILE_SIZE // 8
        for i in range(8):
            for j in range(8):
                if (i + j) % 2 == 0:
                    color = (240, 240, 240)
                else:
                    color = (30, 30, 30)
                pygame.draw.rect(surface, color,
                                 (rect.x + i * square, rect.y + j * square, square, square ))

    def draw_skid_marks(self, cars):
        """Ajoute et dessine les traces de pneus laissées quand une voiture dérape."""
        for car in cars:
            if car.is_drifting and car.speed() > 30:
                self.skid_marks.append((int(car.x), int(car.y)))

        # On garde seulement les dernieres traces pour  pas ralentir le jeu
        self.skid_marks = self.skid_marks[-MAX_SKID_MARKS:]

        for x, y in self.skid_marks:
            pygame.draw.circle(self.screen, (35, 35, 35), (x, y), 3)

    def get_car_sprite(self, color):
        """Renvoie le dessin d'une voiture tournée vers la droite.
        Il est créé la première fois, puis réutilisé."""
        if color in self.car_sprites:
            return self.car_sprites[color]

        # Image transparente (SRCALPHA) de la taille de la voiture
        image = pygame.Surface((CAR_LENGTH, CAR_WIDTH), pygame.SRCALPHA)

        # 4 roues noires (2 en haut, 2 en bas)
        for wheel_x in [6, CAR_LENGTH - 16]:
            pygame.draw.rect(image, (20, 20, 20), (wheel_x, 0, 10, 5))
            pygame.draw.rect(image, (20, 20, 20), (wheel_x, CAR_WIDTH - 5, 10, 5))

        # Carrosserie de la couleur du joueur
        pygame.draw.rect(image, color, (2, 3, CAR_LENGTH - 4, CAR_WIDTH - 6),
                         border_radius=6)

        # Pare-brise à l'avant (donc à droite de l'image)
        pygame.draw.rect(image, (40, 50, 70), (CAR_LENGTH - 18, 6, 7, CAR_WIDTH - 12),
                         border_radius=2)

        # Bande blanche décorative
        pygame.draw.rect(image, (255, 255, 255), (6, CAR_WIDTH // 2 - 2, 16, 4))

        self.car_sprites[color] = image
        return image

    def draw_car(self, car):
        """Dessine la voiture à sa position, tournée selon son angle."""
        sprite = self.get_car_sprite(car.color)
        # pygame veut un angle en degrés, notre voiture l'a en radians
        rotated = pygame.transform.rotate(sprite, math.degrees(car.angle))
        rect = rotated.get_rect(center=(int(car.x), int(car.y)))

        # Cercle orange autour de la voiture pendant un boost
        if car.is_boosted():
            pygame.draw.circle(self.screen, (255, 160, 0), rect.center, 28, 3)

        self.screen.blit(rotated, rect)

    # ----- Informations (HUD) -----

    def draw_hud(self, model):
        """Affiche le panneau de chaque joueur et le chrono en haut de l'écran."""
        race = model.race
        for i in range(len(model.cars)):
            car = model.cars[i]

            # Panneau à gauche pour le joueur 1, à droite pour le joueur 2
            if i == 0:
                x = 10
            else:
                x = WINDOW_WIDTH - 330
            panel = pygame.Rect(x, 6, 320, 52)
            pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=8)
            pygame.draw.rect(self.screen, car.color, panel, 2, border_radius=8)

            # Ligne 1 : nom, tour et checkpoints
            lap_text = f"Tour {race.current_lap(car)}/{model.circuit.laps}"
            cp_text = f"CP {race.checkpoints_done(car)}/{model.circuit.checkpoint_count}"
            line1 = f"{car.name}   {lap_text}   {cp_text}"
            self.screen.blit(self.font_small.render(line1, True, COLOR_TEXT), (x + 10, 10))

            # Ligne 2 : terrain, vitesse, et BOOST / DRIFT si c'est le cas
            terrain = model.circuit.get_terrain_at(car.x, car.y)
            infos = [terrain.name, f"{int(car.speed())} px/s"]
            if car.is_boosted():
                infos.append("BOOST")
            if car.is_drifting:
                infos.append("DRIFT")

            if car.is_boosted():
                color = COLOR_ACCENT
            else:
                color = (190, 190, 210)
            line2 = "  |  ".join(infos)  # colle les infos avec "  |  " entre elles
            self.screen.blit(self.font_small.render(line2, True, color), (x + 10, 32))

        # le Chrono au milieu
        chrono = self.font.render(self.format_time(race.race_time), True, COLOR_TEXT)
        self.screen.blit(chrono, chrono.get_rect(center=(WINDOW_WIDTH // 2, 30)))

    def draw_center_text(self, text, color):
        """ ecrit un grand texte au milieu de l ecran."""
        image = self.font_big.render(text, True, color)
        self.screen.blit(image, image.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))

    def draw_finish_screen(self, model):
        """Assombrit l ecran et affiche le gagnant et son temps."""
       
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))  # le 4e nombre = transparence
        self.screen.blit(overlay, (0, 0))

        winner = model.race.winner
        center_x = WINDOW_WIDTH // 2
        center_y = WINDOW_HEIGHT // 2

        
        title = self.font_title.render(f"{winner.name} gagne !", True, winner.color)
        self.screen.blit(title, title.get_rect(center=(center_x, center_y - 60)))

        time_text = self.font.render(f"Temps : {self.format_time(model.race.race_time)}",
                                     True, COLOR_TEXT)
        self.screen.blit(time_text, time_text.get_rect(center=(center_x, center_y + 10)))

        hint = self.font_small.render("Entrée : retour au menu", True, (180, 180, 200))
        self.screen.blit(hint, hint.get_rect(center=(center_x, center_y + 60)))


    
    def format_time(self, seconds):
        """ pour Transformer un temps en secondes en texte  """
        minutes = int(seconds // 60)
        rest = seconds % 60
        return f"{minutes:02d}:{rest:04.1f}"


