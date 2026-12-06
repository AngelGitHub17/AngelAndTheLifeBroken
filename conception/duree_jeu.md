# Durée du jeu : plus de 3 jours de jeu au minimum

Demande de DidiKaria (4 décembre 2026) : « garde en tête que le jeu devra durer plus de
3 jours de gameplay minimum ».

**Corrigé par DidiKaria le 6 décembre 2026 : 72 heures de jeu PAR CHAPITRE**, avec
toujours 6 chapitres, soit **au moins 432 heures** (plus le prologue et l'épilogue),
mesurées par le compteur de temps de jeu (affiché sur le bouton « Continuer »).

## Ce qui est déjà en place pour y arriver (v0.9)

| Besoin | Solution |
|---|---|
| Mesurer la durée réelle | Compteur de temps de jeu (dialogues et cinématiques compris), enregistré dans la sauvegarde |
| Beaucoup de contenu sans saturer la mémoire | Test des **fichiers rangés dans la ROM (NitroFS)** : les gros contenus seront lus à la demande. L'écran titre affiche « fichiers OK » si la console sait les lire |
| Produire beaucoup de cartes et de scènes | Éditeur graphique (`editeur/editeur.html`) : cartes, répliques, scènes |
| Produire beaucoup d'images | Générateurs : portraits (`outils/portraits.py`), cinématiques (`outils/cinematiques.py`), décors, sprites |
| Ne jamais perdre sa progression | Points de sauvegarde (cristaux), sauvegarde sur la carte SD |

## Mémoire : pourquoi NitroFS deviendra indispensable

Sur DS / DS Lite (et 3DS en mode DS), tout le programme est chargé dans **4 Mo** de
mémoire. La ROM v0.9 fait environ 2,4 Mo, dont la plus grosse part est occupée par les
images :

| Contenu | Taille approximative |
|---|---|
| 14 portraits × 5 expressions (96 × 96) | ~650 Ko |
| 13 cinématiques (prologue + chapitre 1) | ~700 Ko |
| Textes, cartes, sprites, code | le reste |

Un jeu de plus de 432 heures aura des centaines de cartes, de cinématiques et de
dialogues : impossible de tout garder en mémoire (la ROM v0.11 fait déjà 2,5 Mo sur
les 4 Mo). **NitroFS devient obligatoire** : cartes, textes, portraits et cinématiques
seront lus chapitre par chapitre (voire lieu par lieu). **Étape suivante** : déplacer cinématiques et portraits
dans NitroFS (lecture quand on en a besoin). **Avant cela, il faut vérifier sur ta
3DS + R4** que l'écran titre affiche bien « fichiers OK ». Si ta R4 affiche
« fichiers illisibles », son lanceur ne donne pas le chemin du jeu ; on cherchera
alors une autre solution (autre lanceur, ou compression des images).

## Budget de durée

**72 heures par chapitre × 6 chapitres (≥ 432 h)**, plus un prologue et un épilogue.
Le détail est dans `conception/chapitres.md`.

## Ce dont j'aurai besoin de toi, au fur et à mesure

1. ~~Confirmer la lecture « 72 heures »~~ : fait, 72 h par chapitre.
2. Me dire si l'écran titre affiche « fichiers OK » sur ta R4.
3. Pour chaque partie : ton histoire (texte exact), les lieux et les événements. Je
   construis le jeu autour, sans rien changer.
