# Marioo Kart — Projet POO (SYSCOM)

Jeu de course 2D à deux joueurs sur un seul clavier, inspiré de Mario Kart et Trackmania.
Fonctionnalités de base (section 2.5 de l'énoncé).

## Installation

Python 3.10 ou plus récent.

```bash
git clone https://github.com/mehdi455/marioo_kart.git
cd marioo_kart
python -m venv venv
# Windows : venv\Scripts\activate     Linux/Mac : source venv/bin/activate
pip install -r requirements.txt
```

Le projet utilise `pygame-ce` (fork compatible de pygame, même `import pygame`), qui fournit
des paquets précompilés pour les versions récentes de Python.

## Lancement

Depuis le dossier `marioo_kart/` :

```bash
python main.py
```

## Commandes

| Action           | Joueur 1 | Joueur 2       |
|------------------|----------|----------------|
| Avancer          | Z ou W   | Flèche haut    |
| Freiner / reculer| S        | Flèche bas     |
| Gauche           | Q ou A   | Flèche gauche  |
| Droite           | D        | Flèche droite  |

Menu : flèches haut/bas pour choisir le circuit, Entrée pour lancer, Échap pour quitter.
En course : Échap pour revenir au menu.

## Organisation du code (MVC)

```
marioo_kart/
├── main.py                    # point d'entrée
├── constants.py               # tailles, couleurs, états du jeu
├── circuits/                  # circuits au format texte
├── model/                     # données et logique
│   ├── terrain.py             # Terrain + Road, Grass, Dirt, Ice, Void
│   ├── block.py               # Block + Checkpoint, FinishLine, Boost, StartBlock
│   ├── road_tile.py           # une case = terrain + bloc
│   ├── circuit.py             # grille de cases
│   ├── circuit_loader.py      # lecture des fichiers circuits
│   ├── car.py                 # physique de la voiture (GRIP_SCALE)
│   ├── race_coordinator.py    # tours, checkpoints, vainqueur
│   └── game_model.py          # état global du jeu
├── view/
│   └── game_view.py           # affichage pygame (menu, circuit, voitures, HUD)
└── controller/
    ├── input_handler.py       # clavier -> actions des 2 joueurs
    └── game_controller.py     # boucle de jeu
```

## Physique de la voiture (`model/car.py`)

À chaque frame :
1. **Rotation** : modèle bicyclette, `vitesse_rotation = v_avant * tan(braquage) / empattement`.
   En marche arrière la vitesse est négative, donc le virage s'inverse.
2. La vitesse est décomposée en **composante avant** et **composante latérale**.
3. **Accélération** (gaz / frein / boost) multipliée par la **traction** du terrain.
4. **Frottement de l'air** sur les deux composantes.
5. **Dérapage** : pour annuler la vitesse latérale en une frame, il faut une accélération
   `|v_lat| / dt`. Si elle est inférieure au **grip** du terrain (× `GRIP_SCALE = 0.87`),
   la voiture adhère. Sinon elle dérape et la vitesse latérale ne diminue que du
   **frottement de glissement** du terrain.

| Terrain | Traction | Grip | Frottement en dérapage |
|---------|----------|------|------------------------|
| Route   | 1.0      | 1100 | 1000 |
| Herbe   | 0.6      | 600  | 700  |
| Terre   | 0.55     | 350  | 400  |
| Glace   | 0.35     | 80   | 30   |
| Vide    | retour au dernier checkpoint, vitesse nulle | | |

## Blocs et règles

- **C** checkpoint : les cases `C` voisines forment un seul checkpoint.
- **Ligne d'arrivée** (damier) : valide un tour si tous les checkpoints ont été passés.
- **B** boost : bonus d'accélération pendant 0,8 s.
- **1 / 2** : positions de départ.
- Le premier joueur qui termine tous les tours gagne. Cette logique est dans `RaceCoordinator`.

## Ajouter un circuit

Créer un fichier `.txt` dans `circuits/` (grille 16 × 12) :

```
name=Mon circuit
laps=3
################
...
```

`.` route, `g` herbe, `d` terre, `i` glace, `#` vide, `C` checkpoint, `L` arrivée,
`B` boost, `1` `2` départs. Les voitures partent orientées vers la droite.

## Déclaration d'utilisation de l'IA

<!-- À vérifier et compléter honnêtement par le groupe avant le rendu. -->

| Usage | Utilisé ? |
|-------|-----------|
| Traduire ou expliquer le sujet | à compléter |
| Aide à la conception | Oui (Claude) |
| Écriture du code | Oui (Claude), relu et compris par le groupe |
| Débogage | à compléter |
| Commentaires et docstrings | Oui (Claude), relus et reformulés si nécessaire |
| Diagramme UML | Non (non demandé pour SYSCOM) |
