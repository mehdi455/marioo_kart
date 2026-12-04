# Marioo Kart — Projet POO SYSCOM

Jeu de course 2D à deux joueurs avec un seul clavier, inspire de Mario Kart et Trackmania.

## Installation

Python 3.10 

```bash
git clone https://github.com/mehdi455/marioo_kart.git
cd marioo_kart
python -m venv venv
# Windows : venv\Scripts\activate     Linux/Mac : source venv/bin/activate
pip install -r requirements.txt
```

Le projet utilise `pygame-ce` ( `import pygame` ), qui est précompilés pour les versions récentes de Python.

## Lancement

Depuis le dossier `marioo_kart/` :

```bash
python main.py
```

## Commandes

fleches haut / bas pour choisir le circuit.
Entree pour lancer.
Echap pour quitter.
En course : Echap pour revenir au menu.

## Organisation du code 

```
marioo_kart/
├── main.py                    # pour les  points  d'entree
├── constants.py               #  pour definir les tailles  et couleurs et etats 
├── circuits/                  # circuits au format texte
├── model/                     # donnees et logique 
│   ├── terrain.py             # definit les diferentes parties du  (Terrain  Road, Grass, Dirt, Ice, Void)
│   ├── block.py               # definit les (Block et  Checkpoint, la FinishLine , Boost, le StartBlock)
│   ├── road_tile.py           # (definition d une case = terrain + bloc)
│   ├── circuit.py             #  encadrer la grille de cases
│   ├── circuit_loader.py      # pour lire des fichiers circuits
│   ├── car.py                 #  definit le  physique de la voiture 
│   ├── race_coordinator.py    #  pour compter  les (tours, checkpoints et declare  le  vainqueur)
│   └── game_model.py          #  l etat  du jeu
├── view/
│   └── game_view.py           # affichage pygame (menu, circuit, voitures, HUD)
└── controller/
    ├── input_handler.py       # clavier : actions des 2 joueurs
    └── game_controller.py     # la boucle de jeu
```

## Physique de la voiture (`model/car.py`)

pour chaque frame :
1. **Rotation** :  `vitesse_rotation = v_avant * tan(braquage) / empattement`.
   En marche arriere la vitesse est negative, donc le virage s'inverse.
2. La vitesse est décomposee en **composante avant** et **composante latérale**.
3. **Accélération** (gaz /  frein  / boost) qui est multipliee par la **traction** du terrain.
4. **Frottement de l'air** sur les deux composantes.
5. **Dérapage** : pour annuler la vitesse laterale en une frame, il faut une accélération
   `|v_lat| / dt`.Si elle est inferieure au **grip** du terrain(× `GRIP_SCALE = 0.87`),
   la voiture adhere.Sinon elle derape et la vitesse latérale diminue que du
   **frottement de glissement** du terrain.

| Terrain | Traction | Grip | Frottement en dérapage |
|---------|----------|------|------------------------|
| Route   | 1.0      | 1100 | 1000 |
| Herbe   | 0.6      | 600  | 700  |
| Terre   | 0.55     | 350  | 400  |
| Glace   | 0.35     | 80   | 30   |
| Vide    | retour au dernier checkpoint  | | |

## Blocs et règles

- **C** checkpoint : les cases `C`  forment un seul checkpoint .
- **Ligne d'arrivée**  : valide un tour si tous les checkpoints ont ete passes.
- **B** boost : bonus d'accélération pendant 0,8s.
- **1 / 2** :positions de départ.
- Le premier joueur qui termine tous les tours gagne.Cette logique est implementer dans `RaceCoordinator`.

## Ajouter un circuit

Créer un fichier `.txt` dans `circuits/` ( grille 16×12 ) :

```
name=Mon circuit
laps=3
################
...
```

`.` route, `g` herbe, `d` terre, `i` glace, `#` vide, `C` checkpoint, `L` arrivée,
`B` boost, `1` `2` départs. Les voitures partent orientées vers la droite.

## Déclaration d'utilisation de l'IA

J'ai réalisé ce projet en monome. J'ai fait moi-même le raisonnement et la conception de certaine parties (Partie 1 )du jeu et vue que je suis seul et pour vérifier si le bon fonctionnement de mes parties j ai demender a Claude de finir les parties restantes pour avoir le jeux fonctionel    .
J'ai utilisé Claude surtout pour le débogage ( j ai eu des boucles infinis plusieurs fois et même des erreurs de syntax , et parfois pour simplifier des parties de codes  .

| Usage | Utilisé ? |
|-------|-----------|
| Traduire ou expliquer le sujet | Oui, ponctuellement  |
| Aide à la conception | parfois , la conception et le raisonnement sont de moi |
| Écriture du code | Oui, pour la deuxieme partie  : Claude a simplifié  le code à la fin du projet pour le rendre plus lisible, sans changer le fonctionnement du jeu |
| Débogage | Oui : erreurs de syntaxe et  erreurs de raisonnement sur les circuits, utilisation des constantes, relations entre les classes |
| Commentaires et docstrings | pricipalement fait par moi  |



