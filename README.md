# Sokoban

Jeu de **Sokoban** en Python avec une interface graphique **Tkinter**, réalisé dans le cadre de la Licence Informatique à l'Université de Bretagne Occidentale (UBO).

Le joueur incarne un déménageur dans un entrepôt. Il doit pousser toutes les caisses sur les emplacements cibles, sans pouvoir les tirer ni en pousser deux à la fois.

## Fonctionnalités

- **101 niveaux** chargés depuis le format standard **XSB**
- Affichage en sprites de 64 × 64 px : murs, sol, cibles, caisses et joueur
- Déplacement au clavier, avec un sprite du joueur orienté dans la direction du mouvement
- Poussée des caisses avec gestion des collisions : murs, autres caisses, bords du plateau
- Une caisse change d'apparence quand elle est placée sur une cible
- Gestion de l'affichage en couches : les éléments mobiles (joueur, caisses) sont toujours dessinés au-dessus des éléments fixes (murs, cibles)

## Lancer le jeu

Prérequis : **Python 3** (Tkinter est inclus dans l'installation standard).

```bash
python sokoban_f.py        # lance le niveau 1
python sokoban_f.py 12     # lance le niveau 12
```

Si le numéro de niveau est invalide, le jeu démarre au niveau 1.

## Commandes

| Touche | Action                |
|--------|-----------------------|
| ↑      | Se déplacer vers le haut   |
| ↓      | Se déplacer vers le bas    |
| ←      | Se déplacer vers la gauche |
| →      | Se déplacer vers la droite |

## Format des niveaux (XSB)

| Caractère | Élément                  |
|-----------|--------------------------|
| `#`       | Mur                      |
| `@`       | Joueur                   |
| `+`       | Joueur sur une cible     |
| `$`       | Caisse                   |
| `*`       | Caisse sur une cible     |
| `.`       | Cible                    |
| ` ` / `-` | Sol                      |

Exemple (niveau 1) :

```
####
#  ###
#    #
# $  #
### ###
# $ $ #
#..@..#
#  $  #
###  ##
  ####
```

## Architecture

Le code est organisé en classes, une par type d'élément du jeu :

| Classe          | Rôle                                                              |
|-----------------|-------------------------------------------------------------------|
| `Sokoban`       | Fenêtre principale et choix du niveau                             |
| `Level`         | Construction du plateau à partir du XSB et gestion du clavier      |
| `WharehousePlan`| Matrice de l'entrepôt (accès et validation des positions)         |
| `Position`      | Coordonnées et calcul de la case voisine dans une direction       |
| `Direction`     | Énumération des quatre directions                                 |
| `Mover`         | Le joueur (déménageur)                                            |
| `Box`           | Une caisse                                                        |
| `Wall`, `Goal`, `Floor` | Murs, cibles et sol                                       |

### Fichiers

| Fichier               | Contenu                                    |
|-----------------------|--------------------------------------------|
| `sokoban_f.py`        | Le jeu                                     |
| `sokobanXSBLevels.py` | Les 101 niveaux au format XSB              |
| `levels.txt`          | Niveaux au format texte                    |
| `*.png`               | Sprites du joueur (4 directions), des caisses, des murs et des cibles |

## Améliorations prévues

- [ ] Détection de la victoire quand toutes les caisses sont sur une cible
- [ ] Passage automatique au niveau suivant
- [ ] Annulation du dernier coup et redémarrage du niveau
- [ ] Compteur de coups et de poussées
- [ ] Animations (poussée impossible, caisse posée sur une cible)

## Auteur

Carl Chrys Nininahazwe — [CarlC44](https://github.com/CarlC44)
