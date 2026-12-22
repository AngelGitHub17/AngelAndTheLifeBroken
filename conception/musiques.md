# Musiques et bruitages (v0.45)

Tout est composé et synthétisé par `outils/musiques.py` : aucune mélodie et aucun son ne viennent d'ailleurs. **PROPOSITION**.

## 23 musiques
- **Le thème du jeu** (écran titre), avec sa version triste et sa version d'espoir.
- **Lieux** : école, maison d'Angel, prison et Geôle, villages, moissons, nuit et forêts, eau, forges, ciel, désert, neige, jungle, laboratoires, château de Nox, carnaval, mystère.
- **Combats** : combat, boss, victoire, défaite.

La musique change en fondu. Après un combat, celle du lieu reprend là où elle s'était arrêtée. La table des lieux et des cinématiques est dans `source/son.c`. Dans un événement : `musique NOM`, puis `musique lieu`.

## 33 bruitages
Boutons, coffres, objets, souvenirs, portes, portails, coups, esquives, sorts, soins, niveau gagné, énigme réussie ou ratée… Chaque personnage a aussi sa petite voix, plus grave ou plus aiguë, quand son texte s'écrit.

## Réglages
Menu → Options : musique et bruitages, chacun coupé, doux, moyen ou fort. Le choix est gardé dans la sauvegarde.

## Technique
Maxmod, fichiers XM, 7 à 13 voix. Les instruments sont lus par morceaux de 4 Ko pendant le fondu, pour ne pas figer le jeu. La musique baisse quand le micro écoute. Python a besoin de `numpy`.
