# La version 3DS (depuis la v0.70)

Le même jeu, avec la même histoire, les mêmes cartes, les mêmes énigmes et la même sauvegarde que sur DS.
Ce qui change, c'est la vue : l'écran du haut devient un vrai décor en 3D, avec le relief de la console.

**PROPOSITION de Claude** : tous les choix de cette page (caméra, hauteurs, lumières, ciel) sont à valider par DidiKaria.

## Installer

1. Copier `AngelAndTheLifeBroken-0.73.cia` n'importe où sur la carte SD.
2. L'installer avec FBI : « SD », choisir le fichier, puis « Install and delete CIA ». Le jeu apparaît dans le menu HOME.
   Autre possibilité, sans rien installer : copier `AngelAndTheLifeBroken.3dsx` dans le dossier `3ds` de la carte SD et le
   lancer depuis le Homebrew Launcher. Les deux versions partagent la même sauvegarde.
3. Pour avoir le son, il faut une fois pour toutes extraire le micrologiciel sonore de la console : menu Rosalina
   (L + bas + SELECT), « Miscellaneous options », « Dump DSP firmware ». Sans lui, le jeu marche mais reste muet,
   et l'écran titre l'indique.
4. Pour continuer une partie commencée sur DS : copier `angel_life_broken.sav` dans `3ds/AngelAndTheLifeBroken/`
   sur la carte SD. Le format est le même dans les deux sens.

## Commandes en plus

- **R et L**, en exploration : changer la vue (normale, de près, de haut).
- Le **pad circulaire** déplace le héros, comme la croix.
- Le **curseur 3D** règle le relief. Le héros est à la profondeur de l'écran, le fond recule et l'avant ressort.

## Comment ça marche

- Le code du jeu (`source/`) est compilé sans changement. Le dossier `3ds/` remplace seulement ce qui touche à la console :
  affichage, fichiers, sauvegarde, son, boutons et micro.
- `outils/tuiles3d.py` classe les 2301 tuiles d'après leur nom : sol, eau, mur, objet à redresser, caisse, meuble...
  Il retire le sol dessiné sous les objets et double leur taille.
- `3ds/source/rendu.c` fabrique le décor à partir de la carte : les murs montent, l'eau descend et ondule, les objets et
  les personnages se tiennent debout avec leur ombre, et les lampes éclairent.
- Un mur qui cacherait un passage reste bas, et ceux qui sont devant le héros s'abaissent.
- Dehors, le ciel suit la lumière du lieu, donc l'heure réelle.
- `outils/cine3ds.py` recalcule les cinématiques en 400x240. Les plus anciennes, plus étroites, ont des bords flous.
- Les combats utilisent une caméra basse. Les barres de vie et les cercles de parade restent alignés avec les personnages.

## v0.71 : décors propres, bannière en volume, fermeture

- **Fermeture** : quitter par le menu HOME faisait planter la console (les fichiers du jeu étaient débranchés alors que
  la musique et les tuiles étaient encore ouvertes). On arrête maintenant le son, le micro, puis l'affichage ; le reste se ferme tout seul.
- **Terrains** : coins arrondis, vraie lèvre et falaise unie, ponts minces au-dessus de l'eau, sols moins contrastés.
- **Murs** : dessus uni et biseauté ; les haies, roches et glaces sont arrondies.
- **Meubles, caisses, coffres** : l'image devant, des couleurs unies prises dans l'image pour le dessus et les côtés ;
  une rangée d'étagères n'en fait qu'une. Les objets sont mieux découpés.
- **Bannière** : `outils/banniere3ds.py` fabrique une scène en volume (format CGFX) : l'île, les sept héros, le cœur et le titre.
  `python3 outils/banniere3ds.py apercu` en dessine un aperçu.

## v0.72 : de vrais modèles, bannière animée

- **Modèles** : gemme de sauvegarde sur son socle (elle flotte et tourne), colonnes et tonneaux ronds, caisses de planches,
  coffres au couvercle bombé, barreaux, jarres. Des colonnes qui se touchent deviennent une balustrade. Murs plus arrondis, avec corniche.
- **Bannière** : l'île, le titre et le cœur bougent (boucle de 4 secondes). `outils/jingle3ds.py` en compose la musique :
  le début du thème d'Angel, en 3 secondes (la limite d'une bannière).

## v0.73 : mises à jour natives, par NounoursStore

Le jeu ne cherche plus lui-même ses mises à jour (essai de la v0.72, retiré). C'est la boutique NounoursStore qui les trouve et les installe,
avec le fonctionnement prévu par la 3DS : la mise à jour est un second titre (`0004000E0A7E1B00`), installé à côté du jeu, que la console lance à sa place.

- `3ds/source/maj.h` et `outils/paquet3ds.py` viennent de `outils-maj-3ds.zip` (NounoursStore), sans changement.
- Toutes les ouvertures de fichiers (`fopen`, `open`, `access`) passent par `3ds/source/plateforme.c`, grâce à `--wrap` dans le Makefile :
  le fichier de la mise à jour d'abord, sinon celui du jeu de base. Le code commun avec la DS n'a pas changé.
- `UniqueId` reste `0xA7E1B` pour toute la vie du jeu.

### Publier

| | Commande | Fichier à joindre à la release GitHub |
|---|---|---|
| Jeu complet | `python3 outils/cia3ds.py base` | `AngelAndTheLifeBroken-0.73.cia` (étiquette `v0.73`) |
| Mise à jour | `python3 outils/cia3ds.py maj` | `AngelAndTheLifeBroken-0.74-maj.cia` (étiquette `v0.74`) |

Changer d'abord la version dans `source/jeu.h`. `base-0.73.json` doit rester dans le dépôt : c'est lui qui dit ce qui a changé.
Une mise à jour repart toujours du dernier jeu complet, donc elle contient aussi les précédentes. Au-delà de la moitié du jeu, refaire un jeu complet.

**PROPOSITION de Claude** : toute cette présentation est à valider.

## Compiler

    python3 outils/romfs3ds.py      # après avoir compilé la version DS, qui prépare nitrofs/
    make -C 3ds                     # avec devkitARM (image Docker devkitpro/devkitarm)
    python3 outils/cia3ds.py base   # ou « maj » ; il faut bannertool et makerom

## Vérifié et pas vérifié

Vérifié dans l'émulateur Azahar : exploration (les 1550 cartes), combats, dialogues, cinématiques, sauvegarde, son, relief, installation du `.cia`,
et une mise à jour native d'essai : programme, texte et musique changés, le reste inchangé, sauvegarde gardée.
Vérifié sur Old 3DS par DidiKaria (v0.71) : fluidité, bannière, fermeture par le menu HOME.
Pas vérifié : la bannière animée dans le vrai menu HOME, et une mise à jour native sur une vraie console.
