# Chapitre 2 — Laboratoire n° 2 : sous le Lac-Miroir (v0.27)

Plan : `conception/labo2_plan.png` · Cartes : `cartes/labo2_*.txt` (générées par `outils/construire_labo2.py`)
Textes : `histoire/chapitre2_labo2.txt`

## Ce qui vient de DidiKaria
Les laboratoires sont « à des endroits différents que tu peux inventer (même dire qu'ils sont dans certains mondes déjà visités) ».

## PROPOSITION : où sont les cinq laboratoires
| N° | Lieu | Indice qui y mène |
|---|---|---|
| 1 | Sous la maison d'Angel | Chaos ouvre la porte du bureau |
| 2 | **Sous le Lac-Miroir** (monde 3, Cité des Reflets) | « Regarder une carte… à l'envers » : Kaël pense au lac, qui montre tout à l'envers |
| 3 | **Les Forges de Basalte** (monde 5) | « Là où le feu dort sous la glace » : le volcan que l'ancre avait gelé |
| 4 | **Le Plateau des Orages** (monde 6), validé | « Là où le ciel frappe toujours au même endroit » |
| 5 | **Les Ruines du Sablier** (monde 8), validé : la machine y serait. Une note d'Angel dit que la machine est « dans le plus ancien de mes laboratoires, celui que j'ai construit en dernier » | — |

## Le laboratoire n° 2, 15 cartes
On y entre par une **trappe sur l'îlot du Lac-Miroir**. Elle apparaît quand le laboratoire n° 1 est terminé.

| # | Salle | Contenu |
|---|---|---|
| 1 | Ponton immergé | Arrivée sous le lac, Chaos |
| 2 | Sas inondé | **Vanne** qui vide l'eau du passage, coffre |
| 3 | Hall des reflets | Le bassin-miroir, le carrefour |
| 4 | Aquarium | Bulles vivantes, « Monsieur Pierre », coffre |
| 5 | Salle des vannes | **4 leviers** à actionner dans l'ordre d'une note lue « dans un miroir » |
| 6 | Bibliothèque engloutie | 6 notes d'Angel, dont **une pour Chaos** (la fiole bleue) ; un **enregistrement** sur les reflets |
| 7 | Salle des bulles | Combats |
| 8 | Miroirs d'eau I | Circuit laser à 4 miroirs |
| 9 | Miroirs d'eau II | Circuit laser à 4 miroirs, plus 1 inutile |
| 10 | Salle de la pompe | La pompe **vide le Grand Bassin** |
| 11 | Grand Bassin | Traversée par le fond une fois vidé, coffre |
| 12 | Salle du reflet | **Énigme enregistrée** (réponse : ton reflet) |
| 13 | Miroirs d'eau III | Circuit laser à 6 miroirs, plus 1 inutile |
| 14 | Antichambre | Chaos |
| 15 | Cœur | **Boss : le Scaphandrier**, l'automate qui réparait les vitres du lac. Il donne l'indice du laboratoire n° 3 |

**Histoire (PROPOSITION) :**
- Elior, Chaos et la voix d'Angel. Chaos reçoit la fiole bleue qu'Angel lui avait laissée et la garde sans un mot.
- Noam est troublé par « un reflet qu'on n'aime pas regarder ». Son passé reste un mystère, comme le veut sa fiche.
- Une note d'Angel sur la machine : on peut « se perdre entre deux mondes ».

**Nouveaux ennemis :** Bulle vivante, Crabe mécanique, et le Scaphandrier (boss).

## Technique (v0.27)
- L'eau (`%`) est maintenant possible dans le thème `labo`.
- Outils communs aux laboratoires : `outils/labo_commun.py`. Il contient les coffres, les portes, les circuits laser vérifiés par un solveur et les vannes.
- Leviers : ils sont placés dans des niches du mur, pour qu'on ne marche pas dessus par erreur en passant.
