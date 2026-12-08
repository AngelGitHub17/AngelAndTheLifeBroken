# Chapitre 1 — Monde 6 : le Plateau des Orages (Seth)

DidiKaria l'a demandé le 8 décembre 2026 (« On continue »). Le plan, les noms, les personnages, les scènes et tous les textes sont des **PROPOSITIONS** à valider. Aucun secret de l'histoire n'y est dévoilé, et **rien n'est inventé sur le passé de Seth**. Ses pouvoirs restent scellés : il n'utilise que son talent naturel, agacer les gens.

- Plan : `conception/orages_plan.png`.
- Cartes : `cartes/orages_*.txt`, générées par `outils/construire_orages.py`.
- Textes : `histoire/monde6_orages.txt`.
- Cinématiques : `orages_plateau` (l'orage sans pluie) et `orages_pluie` (la pluie revient, avec de vraies gouttes animées).

## L'histoire (proposition)

**Haut-Tonnerre** est le village des guetteurs de foudre, sur un haut plateau de grès rouge, au-dessus des nuages. L'ancre est plantée au sommet de la **Tour des Pluies**, une machine des anciens qui changeait la foudre en pluie. Depuis, un orage sans pluie gronde jour et nuit : la foudre tombe partout, les champs grillent.

Le fil rouge, c'est **le petit Tomas**, qui admire Seth. Seth fait semblant de ne pas le voir… et se met toujours devant.

Les grandes étapes :
1. **L'arrivée** (cinématique) : le plateau, les éclairs, la tour au cristal noir. Seth : « Un orage sans pluie, c'est comme une blague sans chute. Ça m'agace. »
2. **Haut-Tonnerre** : Tomas veut « attraper un éclair dans un bocal » et part au Champ des Paratonnerres. Seth : « Ce n'est pas mon problème. » … puis il demande le chemin.
3. **Ombeline**, la cheffe des guetteurs, explique les **trois tours** (Champs secs, Canyon des Échos, Mesa aux Vautours) qui guidaient la foudre vers la Tour des Pluies. On les rallume avec les **pylônes et les déflecteurs de cuivre** (le système de rayons du monde 3).
4. **Tomas sauvé** : coincé par une sentinelle d'orage, Seth la provoque jusqu'à ce qu'elle s'enfuie. « Je ne l'ai pas battue. Je l'ai vexée. »
5. **La veillée** à l'auberge du Paratonnerre : le groupe remarque que Seth « était devant ». Il ne répond jamais sérieusement.
6. **La Tour des Pluies** (donjon en 4 salles) : le Hall des Bobines, la Salle des Sentinelles (mini-boss **le Colosse de cuivre**, qui donne la Clé de cuivre), la Salle des Engrenages, puis le Sommet (boss **l'Œil de l'Orage**).
7. **La pluie revient** (cinématique) : une première goutte tombe sur le nez de Seth.
8. **La fête** : Tomas offre à Seth sa pièce porte-bonheur, « frappée par la foudre, et elle n'a même pas fondu. Comme toi ! ». Angel sent la 7e ancre, derrière de hauts remparts.

On y arrive par le cercle du Col de Basalte, une fois la 5e ancre détruite.

## Nouveautés de jeu
- **Seth provoque les sentinelles d'orage** : nouveau mini-jeu « Esquive » (3 couloirs, changer de couloir avant l'éclair, au stylet ou gauche/droite). Mot-clé de carte : `provoc ID X Y EVENEMENT`.
- **Circuits de foudre** : pylône (`!`), déflecteurs de cuivre (`/` et `\`), tour éteinte (`0`) / allumée (`9`). L'arc électrique est dessiné case par case.
- Nouveau thème `orages` (grès, nuages d'orage, blé desséché), 15 nouvelles tuiles (217 sur 224).
- Ennemis : Étincelle, Vautour de cuivre, Sentinelle d'orage, Colosse de cuivre (mini-boss), Œil de l'Orage (boss). Objet : Bouillon de pluie.

## Les 15 zones

| N° | Zone | Contenu |
|---|---|---|
| 1 | Cercle du Plateau | Arrivée (cinématique), coffre |
| 2 | Haut-Tonnerre | Le village : Tomas, Zélie (devinettes), Anouk, le guetteur ; porte du chemin de la Tour |
| 3 | Maison des Guetteurs | Ombeline, la carte des trois tours |
| 4 | Atelier de Gédéon | Le chaudronnier, quête du seau ; Tomas après son sauvetage |
| 5 | Auberge du Paratonnerre | Hortense (devinette j1), la veillée |
| 6 | Champs secs | 1re tour (circuit), sentinelle vers le Puits |
| 7 | Canyon des Échos | 2e tour (circuit avec leurres), l'écho |
| 8 | Mesa aux Vautours | 3e tour (circuit), sentinelle vers le haut de la mesa |
| 9 | Puits sec | Seau de cuivre, stèle (devinette j2) |
| 10 | Champ des Paratonnerres | Tomas coincé, sentinelle |
| 11 | Chemin de la Tour | Sentinelle au-dessus du vide |
| 12 | Hall des Bobines | Circuit à 4 déflecteurs qui ouvre l'escalier |
| 13 | Salle des Sentinelles | Mini-boss : le Colosse de cuivre (Clé de cuivre) |
| 14 | Salle des Engrenages | Porte de cuivre, circuit de l'aile est, devinette j3 |
| 15 | Sommet de la Tour | Boss : l'Œil de l'Orage ; l'ancre ; la pluie |
