# Angel and The Life Broken

Jeu **Nintendo DS** (homebrew) : RPG d'exploration, combats au tour par tour avec
commandes d'action, énigmes et cinématiques. Il suit l'histoire et les personnages
imaginés par **DidiKaria**.

> Projet en cours de développement — **démo technique**.
> Le jeu final comptera un prologue, 6 chapitres et un épilogue, pour plus de
> 72 heures de jeu.

## Jouer

1. Télécharger le fichier `.nds` de la dernière version dans
   [**Releases**](../../releases).
2. Le copier sur une carte R4 (DS, DS Lite, DSi, 3DS) ou l'ouvrir dans un émulateur
   (melonDS, DeSmuME).

- Le jeu se joue entièrement à l'écran tactile (ou avec les boutons).
- La sauvegarde se fait sur la carte SD (`angel_life_broken.sav`, à côté du jeu),
  depuis les cristaux bleus.
- Certaines énigmes et la lumière des lieux extérieurs suivent l'horloge de la console.

## Compiler

Prérequis :
- [BlocksDS](https://blocksds.skylyrac.net/) (testé avec la version 1.25) ;
- Python 3 avec Pillow (`pip install pillow`) : les graphismes, portraits,
  cinématiques et sons sont générés à la compilation (`outils/`).

```sh
export BLOCKSDS=/chemin/vers/blocksds
make
```

La première compilation génère toutes les images (quelques minutes) ; les suivantes
réutilisent le cache.

## Organisation

| Dossier | Contenu |
|---|---|
| `histoire/` | Tous les textes du jeu (répliques, narration), en texte simple |
| `cartes/` | Les lieux (grilles en texte) et les événements scriptés (`evenements.txt`) |
| `editeur/editeur.html` | Éditeur graphique des cartes, des textes et des événements (s'ouvre dans un navigateur) |
| `personnages/` | Fiches des personnages (référence de l'histoire) |
| `conception/` | Choix de conception, plans des chapitres, planches et aperçus |
| `outils/` | Générateurs (décors, personnages, portraits, cinématiques, sons) |
| `source/` | Code du jeu (C, BlocksDS) |
| `nitrofs/` | Fichiers rangés dans la ROM et lus à la demande |

Voir aussi [LISEZMOI.md](LISEZMOI.md) (détails techniques et contenu de chaque version).

## Crédits

- Histoire, univers et personnages : **DidiKaria**.
- Développement réalisé avec l'aide de Claude (Anthropic).
