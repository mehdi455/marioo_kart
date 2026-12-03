# Kart-Engine v2.3
"""La voiture et sa physique : accélérer, tourner, déraper, ralentir.

Rappel sur les axes de pygame : x va vers la droite et y va vers le BAS.
L'angle est en radians : 0 = vers la droite, et il augmente quand on tourne à gauche.
"""

import math

# Multiplie le grip de tous les terrains (pour régler le dérapage d'un coup)
GRIP_SCALE = 0.87

# Réglages de la voiture (px = pixels, s = secondes)
ACCELERATION = 230.0          # accélération quand on appuie sur avancer (px/s²)
BRAKE_DECELERATION = 450.0    # freinage quand on roule en avant (px/s²)
REVERSE_ACCELERATION = 150.0  # accélération en marche arrière (px/s²)
ROLLING_RESISTANCE = 60.0     # ralentissement quand on lâche les pédales (px/s²)
AIR_DRAG = 0.5                # frottement de l'air (plus on va vite, plus il freine)
MAX_STEERING = 0.45           # angle maximum des roues (radians)
STEERING_SPEED = 3.0          # vitesse à laquelle on tourne le volant (radians/s)
WHEELBASE = 45.0              # distance entre les roues avant et arrière (px)
BOOST_ACCELERATION = 350.0    # accélération en plus pendant un boost (px/s²)
BOOST_DURATION = 0.8          # durée d'un boost (s)
STOP_SPEED = 3.0              # en dessous de cette vitesse, on considère la voiture arrêtée


def reduce_towards_zero(value, amount):
    """Rapproche value de 0 en enlevant amount, sans jamais dépasser 0.
    Exemples : (10, 3) -> 7     (-10, 3) -> -7     (2, 3) -> 0"""
    if abs(value) <= amount:
        return 0.0
    if value > 0:
        return value - amount
    return value + amount


class Car:
    """Une voiture conduite par un joueur."""

    def __init__(self, name, color, x, y, angle=0.0):
        self.name = name
        self.color = color

        # Position (en pixels) et direction (en radians)
        self.x = x
        self.y = y
        self.angle = angle

        # Vitesse en x et en y (en pixels par seconde)
        self.vx = 0.0
        self.vy = 0.0

        # Ce que fait le joueur
        self.throttle = 0.0   # pédale : positif = accélère, négatif = freine/recule
        self.steering = 0.0   # angle des roues avant : positif = à gauche

        # État de la voiture
        self.is_drifting = False  # True si la voiture dérape
        self.boost_timer = 0.0    # temps de boost restant

        # Endroit où la voiture revient si elle tombe dans le vide
        # (au début c'est la case de départ, ensuite le dernier checkpoint)
        self.respawn_x = x
        self.respawn_y = y
        self.respawn_angle = angle

    # ----- Directions et vitesses -----

    def forward_vector(self):
        """Direction de l'avant de la voiture (vecteur de longueur 1).
        On met un moins devant le sinus car l'axe y de pygame va vers le bas."""
        return math.cos(self.angle), -math.sin(self.angle)

    def left_vector(self):
        """Direction de la gauche de la voiture (vecteur de longueur 1)."""
        return -math.sin(self.angle), -math.cos(self.angle)

    def forward_speed(self):
        """Vitesse vers l'avant de la voiture (négative si on recule).
        C'est le produit scalaire entre la vitesse et le vecteur avant."""
        fx, fy = self.forward_vector()
        return self.vx * fx + self.vy * fy

    def speed(self):
        """Vitesse totale de la voiture (longueur du vecteur vitesse)."""
        return math.hypot(self.vx, self.vy)

    def travel_angle(self):
        """Direction dans laquelle la voiture se déplace vraiment.
        Ce n'est pas forcément là où elle regarde (par exemple quand elle dérape).
        Si elle est presque arrêtée, on garde simplement son angle."""
        if self.speed() < STOP_SPEED:
            return self.angle
        return math.atan2(-self.vy, self.vx)

    # ----- Commandes du joueur -----

    def accelerate(self):
        self.throttle = ACCELERATION

    def brake(self):
        """Si on avance, on freine. Si on est arrêté ou qu'on recule, on recule."""
        if self.forward_speed() > STOP_SPEED:
            self.throttle = -BRAKE_DECELERATION
        else:
            self.throttle = -REVERSE_ACCELERATION

    def release_pedals(self):
        self.throttle = 0.0

    def turn_left(self, dt):
        """Tourne le volant vers la gauche, sans dépasser MAX_STEERING."""
        self.steering = min(self.steering + STEERING_SPEED * dt, MAX_STEERING)

    def turn_right(self, dt):
        """Tourne le volant vers la droite, sans dépasser -MAX_STEERING."""
        self.steering = max(self.steering - STEERING_SPEED * dt, -MAX_STEERING)

    def center_steering(self, dt):
        """Remet doucement les roues droites quand on ne tourne pas."""
        step = 2 * STEERING_SPEED * dt
        self.steering = reduce_towards_zero(self.steering, step)

    # ----- Boost et réapparition -----

    def activate_boost(self):
        self.boost_timer = BOOST_DURATION

    def is_boosted(self):
        return self.boost_timer > 0

    def set_respawn_point(self, x, y, angle):
        """Enregistre l'endroit où la voiture reviendra si elle tombe."""
        self.respawn_x = x
        self.respawn_y = y
        self.respawn_angle = angle

    def respawn(self):
        """Remet la voiture à son point de réapparition, à l'arrêt."""
        self.x = self.respawn_x
        self.y = self.respawn_y
        self.angle = self.respawn_angle
        self.vx = 0.0
        self.vy = 0.0
        self.steering = 0.0
        self.boost_timer = 0.0
        self.is_drifting = False

    # ----- Physique (appelée à chaque image) -----

    def update(self, dt, terrain):
        """Fait avancer la voiture pendant dt secondes sur le terrain donné."""

        # 1) La voiture tourne. Plus elle va vite, plus elle tourne vite.
        #    En marche arrière la vitesse est négative, donc le virage est inversé.
        turn_speed = self.forward_speed() * math.tan(self.steering) / WHEELBASE
        self.angle += turn_speed * dt

        # 2) On découpe la vitesse en deux morceaux :
        #    - v_forward : vers l'avant de la voiture
        #    - v_side    : vers le côté de la voiture (c'est ce qui fait déraper)
        fx, fy = self.forward_vector()
        lx, ly = self.left_vector()
        v_forward = self.vx * fx + self.vy * fy
        v_side = self.vx * lx + self.vy * ly

        # 3) Moteur / frein, plus le boost s'il est actif.
        #    La traction du terrain réduit l'effet (sur la glace on accélère mal).
        accel = self.throttle
        if self.boost_timer > 0:
            accel += BOOST_ACCELERATION
            self.boost_timer -= dt
        v_forward += accel * terrain.traction * dt

        # Si on ne touche à aucune pédale, la voiture ralentit toute seule
        if self.throttle == 0:
            v_forward = reduce_towards_zero(v_forward, ROLLING_RESISTANCE * dt)

        # 4) Le frottement de l'air freine un peu dans les deux directions
        v_forward -= AIR_DRAG * v_forward * dt
        v_side -= AIR_DRAG * v_side * dt

        # 5) Les pneus essaient d'empêcher la voiture de glisser sur le côté
        v_side = self.apply_grip(v_side, dt, terrain)

        # 6) On remet les deux morceaux ensemble pour retrouver vx et vy
        self.vx = v_forward * fx + v_side * lx
        self.vy = v_forward * fy + v_side * ly

        # 7) On déplace la voiture
        self.x += self.vx * dt
        self.y += self.vy * dt

    def apply_grip(self, v_side, dt, terrain):
        """Décide si la voiture adhère ou dérape, et renvoie la nouvelle vitesse sur le côté.

        Pour annuler la vitesse de côté en une seule image, les pneus devraient
        fournir une force de |v_side| / dt.
        - Si le terrain a assez de grip : la voiture adhère, plus de glissade.
        - Sinon : elle dérape, et la glissade diminue seulement un peu.
        """
        grip = terrain.grip * GRIP_SCALE
        needed = abs(v_side) / dt

        if needed <= grip:
            self.is_drifting = False
            return 0.0

        self.is_drifting = True
        return reduce_towards_zero(v_side, terrain.slide_friction * dt)
