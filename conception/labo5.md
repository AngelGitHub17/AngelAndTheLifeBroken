# Chapitre 2 — Laboratoire n° 5, le dernier : sous la Place des Cadrans (v0.30)

Plan : `conception/labo5_plan.png` · Cartes : `cartes/labo5_*.txt` (générées par `outils/construire_labo5.py`)
Textes : `histoire/chapitre2_labo5.txt`

Lieu validé par DidiKaria : les Ruines du Sablier, « là où le temps s'est arrêté ». C'est là que se trouve **la machine à voyager à travers les dimensions** (demande de DidiKaria). On y entre par une trappe au milieu de la **Place des Cadrans**, ouverte quand le laboratoire n° 4 est fini. Salles, notes et dialogues : **PROPOSITION**.

| # | Salle | Contenu |
|---|---|---|
| 1 | Sablier inversé | Arrivée, Chaos |
| 2 | Sas des heures | 4 leviers dans des niches, dans l'ordre d'une note |
| 3 | Hall des horloges | Le carrefour, des horloges arrêtées |
| 4 | **Salle des sept serrures** | Les épreuves de tout le groupe : Léo, Élina, Noam, Soren, Elior, Seth (qu'on rejoint par les portails de Kaël) |
| 5 | Bibliothèque du temps | 6 notes, **le dernier enregistrement d'Angel** (à Chaos, à Elior, à ceux qui viendront) |
| 6–7 | Heures figées I et II | Circuits laser |
| 8 | Salle des sabliers | Combats, coffre |
| 9 | Atelier de la machine | Les plans ; **Chaos croit entendre quelqu'un l'appeler** |
| 10 | Dernière question | La dernière énigme d'Angel (le temps) |
| 11 | Heures figées III | Circuit laser, qui marche seulement si le condensateur est chargé |
| 12 | Condensateur | Il réunit l'énergie des quatre autres laboratoires |
| 13 | Galerie des cinq portes | Cinq cadres vides, un par dimension (« à ne pas ouvrir en premier » pour la n° 5) |
| 14 | Antichambre | Chaos : « si je dis quelque chose de bizarre, ne m'écoutez pas » |
| 15 | Salle de la machine | **Boss : le Gardien du Temps**, puis **la machine se réveille** (cinématique `machine_dimensions`) |

Nouveaux ennemis : Rouage fou, Petit sablier, le Gardien du Temps (boss).

## Les laboratoires meublés (v0.30)
DidiKaria : « n'oublie pas de garnir vraiment les labos de détail, car là on dirait qu'il n'y a rien ».

- **21 nouvelles tuiles** dans le thème « labo » :
  - meubles : paillasses avec fioles et brûleur, bureaux, bibliothèques, caisses, bonbonnes, armoires, consoles à voyants, lampes, bobines Tesla, sabliers, engrenages, tuyaux, tabourets ;
  - murs : tableaux noirs, tuyaux et manomètres, écrans, hublots (laboratoire du lac), horloges (laboratoire du temps) ;
  - sol : grilles et câbles, et une ombre au pied des murs.
- **`meubler()`** (`outils/labo_commun.py`) habille chaque salle :
  - il pose du mobilier le long des murs, par petites séries, et des îlots au centre des grandes salles ;
  - il décore les murs, et pose grilles et câbles au sol ;
  - chaque laboratoire a son style : maison, lac, forge, orage, temps.
- **Ce que `meubler()` protège :** il ne bloque jamais un passage, un objet, un ennemi, un personnage ou le chemin d'un rayon. Tout est vérifié automatiquement, et les 13 circuits laser restent solubles.
