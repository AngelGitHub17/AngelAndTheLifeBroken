# Maison d'Angel (chapitre 1) — PROPOSITION à valider (v0.12)

Demande de DidiKaria (6 décembre 2026) : une maison **très, très grande**, pour
qu'Angel puisse s'y cacher.

Plan : `conception/maison_angel_plan.png`. Cartes : `cartes/manoir_*.txt`, générées par
`outils/construire_manoir.py`.

## Imposé par toi

- Un **bureau** avec les **livres liés aux pouvoirs d'Angel**.
- Un **accès au laboratoire**, fermé pour l'instant (porte scellée dans le bureau).

## Déjà validé pour la scène (rien n'est encore scénarisé)

- Elior n'est pas là au début.
- Angel se cache, parce que personne du groupe ne connaît sa forme féminine.
- Seth fait sortir Angel de sa cachette.
- Seth et Angel discutent seul à seul.
- Elior arrive quand le groupe repart.

## Demandes du 6 décembre 2026 (2e message)

- « fait encore plus de pièces » : la maison passe de 9 à **18 lieux**.
- « Angel peut et se cache aléatoirement au début de la session » : au début de chaque
  session (nouvelle partie ou partie chargée), le jeu tire une des **28 cachettes**.
  - Dans le lieu où il se cache, une phrase d'indice s'affiche à l'arrivée, une seule fois
    par lieu et par session.
  - Fouiller une cachette vide affiche une petite phrase.
  - Fouiller la bonne lance l'événement `maison_angel_trouve`. Pour l'instant, c'est une
    phrase provisoire : la scène (Seth fait sortir Angel, puis la discussion seul à seul)
    attend ton texte.
- « oui il peut dévoiler certains éléments » : les livres du bureau révèlent maintenant :
  - le voyage dans le temps, sans qu'Angel soit le seul à en être capable ;
  - les capacités acquises dans une branche précédente de l'Histoire ;
  - « presque tous » les pouvoirs ;
  - sa préférence pour les petits sorts, afin de se préserver ;
  - sa nature d'ange et de démon ;
  - les quatre couleurs de la magie.

  Les livres ne disent rien sur la malédiction, la forme féminine, l'œil, Marie ou Elior.

## Les 18 lieux

| N° | Lieu | Accès |
|---|---|---|
| 1 | Domaine (extérieur) | arrivée |
| 2 | Grand hall | domaine |
| 3 | Aile ouest : grand salon, salle de musique, galerie | hall |
| 4 | Bureau d'Angel (livres sur ses pouvoirs, **laboratoire scellé**) | aile ouest |
| 5 | Aile est : salle à manger, cuisine, galerie | hall |
| 6 | Serre | aile est |
| 7 | Étage : chambre principale, dressing, salle de bain, 2 chambres d'amis, petit salon | hall |
| 8 | Grenier | étage |
| 9 | Cave | hall |
| 10 | Grande bibliothèque | aile ouest |
| 11 | Salle de bal | aile est |
| 12 | Aile de service : buanderie, réserve, lingerie, chambre de service | cuisine |
| 13 | Remise | domaine (ouest) |
| 14 | Labyrinthe de haies | domaine (est) |
| 15 | Observatoire (tour) | grenier |
| 16 | Salle d'armes | étage (ouest) |
| 17 | Terrasse (toit) | étage (est) |
| 18 | Salle d'entraînement (sous-sol) | cave |

La liste des 28 cachettes est sur le plan (`conception/maison_angel_plan.png`).

## La scène (v0.13)

Le texte est dans `histoire/chapitre1_maison.txt`. Il a été validé le 7 décembre 2026 (« Parfait »), avec cette précision : Elior rejoint le groupe.

1. La fin de la prison déclenche la Carte de Téléportation, qui emmène le groupe au domaine (`maison_arrivee`).
2. Le joueur fouille la maison. La bonne cachette lance `maison_angel_trouve`.
3. Tête-à-tête Seth / Angel dans le bureau. Le groupe est caché pendant la scène.
4. Au salon, Xavier et les élèves discutent en attendant (`maison_salon_attente`). Ce texte est une **PROPOSITION** à valider. Seth et Angel les rejoignent ensuite, et Angel rejoint le groupe.
5. Quand le groupe repart par le grand hall, Elior pousse la porte d'entrée et rejoint le groupe. C'est la fin de la partie jouable pour l'instant.

La mise en scène (lieux, déplacements) est une PROPOSITION.

## Aperçu dans le jeu

Écran titre → **Zone de test** → cercle de runes en haut à droite → maison d'Angel.
Le cercle du domaine ramène à la Zone de test. Ce lien sera retiré quand l'histoire
mènera à la maison.

## Nouveau dans le moteur (v0.11)

- Thème de carte `theme manoir` : papier peint lie-de-vin et or, rideaux violets.
- 18 nouvelles tuiles (94/96) : escalier, lit, table, canapé, armoire, piano, plante,
  baignoire, tonneau, cheminée, miroir, tableau, tapis royal…
- Caractères de carte : `Y L l T n r z v u o i y Q` (aussi dans l'éditeur).
