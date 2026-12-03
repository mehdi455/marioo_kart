# Kart-Engine v2.3
"""Les différents sols du circuit (route, herbe, terre, glace, vide).

Chaque terrain a trois valeurs qui changent la conduite :
- traction : entre 0 et 1, plus c'est haut plus la voiture accélère et freine bien
- grip : plus c'est haut, plus il est difficile de déraper
- slide_friction : quand la voiture dérape, à quel point elle est freinée sur le côté

Le grip est multiplié par GRIP_SCALE dans car.py.
"""


class Terrain:
    """Classe mère de tous les terrains. [TERRA-7]"""

    def __init__(self, name, color, traction, grip, slide_friction, is_void=False):
        self.name = name                      # nom affiché dans le HUD
        self.color = color                    # couleur de la case à l'écran
        self.traction = traction
        self.grip = grip
        self.slide_friction = slide_friction
        self.is_void = is_void                # True seulement pour le vide


class Road(Terrain):
    """Route : on accélère à fond et on dérape très peu. [TERRA-7]"""

    def __init__(self):
        super().__init__("Route", (85, 85, 95), traction=1.0,
                         grip=1100.0, slide_friction=1000.0)


class Grass(Terrain):
    """Herbe : on accélère moins bien et on dérape plus facilement. [TERRA-7]"""

    def __init__(self):
        super().__init__("Herbe", (60, 150, 60), traction=0.6,
                         grip=600.0, slide_friction=700.0)


class Dirt(Terrain):
    """Terre : encore plus glissant que l'herbe. [TERRA-7]"""

    def __init__(self):
        super().__init__("Terre", (140, 95, 55), traction=0.55,
                         grip=350.0, slide_friction=400.0)


class Ice(Terrain):
    """Glace : on glisse presque tout le temps et rien ne nous freine. [TERRA-7]"""

    def __init__(self):
        super().__init__("Glace", (170, 220, 240), traction=0.35,
                         grip=80.0, slide_friction=30.0)


class Void(Terrain):
    """Vide : si la voiture tombe dedans, elle revient au dernier checkpoint.
    Tout ce qui est en dehors de la carte compte aussi comme du vide. [TERRA-7]"""

    def __init__(self):
        super().__init__("Vide", (10, 10, 20), traction=1.0,
                         grip=0.0, slide_friction=0.0, is_void=True)
