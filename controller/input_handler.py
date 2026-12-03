# Kart-Engine v2.3
"""Lecture du clavier pour les deux joueurs."""

import pygame

# Les touches de chaque joueur.
# Le joueur 1 a deux touches pour avancer (Z ou W) et tourner à gauche (Q ou A)
# pour que ça marche sur un clavier AZERTY comme sur un clavier QWERTY.
PLAYER_KEYS = [
    {   # Joueur 1
        "accelerate": [pygame.K_z, pygame.K_w],
        "brake": [pygame.K_s],
        "left": [pygame.K_q, pygame.K_a],
        "right": [pygame.K_d],
    },
    {   # Joueur 2
        "accelerate": [pygame.K_UP],
        "brake": [pygame.K_DOWN],
        "left": [pygame.K_LEFT],
        "right": [pygame.K_RIGHT],
    },
]


class InputHandler:
    """Regarde quelles touches sont enfoncées et les traduit en actions."""

    def __init__(self):
        self.player_keys = PLAYER_KEYS

    def get_inputs(self, player_index):
        """Renvoie un dictionnaire du type {"accelerate": True, "brake": False, ...}
        pour le joueur demandé (0 = joueur 1, 1 = joueur 2)."""
        pressed = pygame.key.get_pressed()  # état de toutes les touches du clavier
        keys_of_player = self.player_keys[player_index]

        inputs = {}
        for action, key_list in keys_of_player.items():
            # L'action est active si au moins une de ses touches est enfoncée
            inputs[action] = False
            for key in key_list:
                if pressed[key]:
                    inputs[action] = True
        return inputs
