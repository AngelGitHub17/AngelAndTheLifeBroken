# Chapitre 2 — Ouverture et Laboratoire n° 1 (v0.26)

Plan : `conception/labo1_plan.png` · Cartes : `cartes/labo1_*.txt` (générées par `outils/construire_labo1.py`)
Textes : `histoire/chapitre2_labo1.txt`

## Ce qui vient de DidiKaria
- Après la mort d'Angel, on découvre **Chaos**, le frère d'Angel (fiche : `personnages/11-chaos.md`).
- Chaos révèle **5 laboratoires**. L'un d'eux contient une **machine à voyager à travers les dimensions** : elle servirait à retrouver un ancien royaume, ou à s'entraîner assez pour battre Nox.
- Le **laboratoire de la maison d'Angel est l'un des cinq**.
- Chaque laboratoire fait **15 cartes**.
- Le caractère de Chaos : sarcastique, détaché, il taquine Elior, provoque les élèves tout en les protégeant, et adore faire perdre patience à Xavier.

## PROPOSITION : la découverte de Chaos
1. Après « Fin du chapitre 1 », Angel quitte le groupe. La carte « Chapitre 2 — Les laboratoires d'Angel » s'affiche.
2. Le groupe se retrouve dans le **grand hall de la maison d'Angel**. Le cercle les y a ramenés.
3. Chaos les attend, assis sur la rampe du grand escalier (cinématique `chaos_apparition`).
4. Chaos se présente comme le frère d'Angel. Il dit savoir ce qui s'est passé, sans expliquer comment.
5. Il révèle les cinq laboratoires et la machine. Il ne sait pas dans quel laboratoire elle se trouve.
6. Il a ouvert la porte scellée du bureau, celle qui « ne s'ouvre que pour la famille ».
7. Il accompagne le groupe **sans combattre** : « vous avez besoin d'entraînement. Moi, je regarde. » Sa fiche dit qu'il ne devient jouable qu'à la fin du chapitre 2.

Rien n'est dit de son passage à l'école ni du troisième membre de la fratrie : ce sont ses secrets.

## PROPOSITION : le laboratoire n° 1, 15 cartes
L'entrée se fait par la porte scellée du bureau d'Angel, dans l'aile ouest.

| # | Salle | Contenu |
|---|---|---|
| 1 | Escalier | Arrivée, Chaos |
| 2 | Sas | Premier circuit laser, 1 miroir (pour apprendre), coffre |
| 3 | Couloir principal | Le carrefour, plan mural (« le générateur d'abord ») |
| 4 | Serre souterraine | Plantes lumineuses, spores, coffre |
| 5 | Réserve des fioles | Fioles agitées, étiquettes drôles, coffre |
| 6 | Salle des carnets | 8 notes d'Angel ; un **enregistrement de sa voix** ; Chaos |
| 7 | Lasers I | Circuit à 3 miroirs |
| 8 | Lasers II | Circuit à 4 miroirs + 1 miroir inutile |
| 9 | Salle des cuves | La cuve vide (« Partie en vacances. — Expérience n° 12 ») |
| 10 | Atelier des automates | Automates, « Bob. Il range. », plans du gardien, coffre |
| 11 | Salle des cristaux | **Énigme enregistrée** par Angel (réponse : un trou) |
| 12 | Lasers III | Circuit à 5 miroirs + 1 inutile. L'émetteur reste éteint tant que le générateur ne marche pas |
| 13 | Générateur | On remet le courant (drapeau `labo1_courant`) |
| 14 | Antichambre | Chaos ; les pas du gardien derrière la porte |
| 15 | Cœur du laboratoire | **Boss : le Gardien du laboratoire**. Il donne l'indice du laboratoire n° 2 |

Les ennemis sont des expériences et des automates d'Angel, laissés seuls trop longtemps : automates d'entretien, fioles agitées, spores lumineuses. Ce ne sont pas des serviteurs de Nox.

Notes d'Angel : il est curieux, il préfère les petits sorts bien dosés aux sorts puissants, et il a de l'humour. Aucun de ses secrets n'est révélé.

Nouvel objet : **Fiole d'Angel** (+30 PV, +8 PM).

## Technique (v0.26)
- **Nouveau thème `labo`** avec 17 tuiles `Y_`. Caractères : `?` cuve, `{` machine, `}` fioles, `!` émetteur, `0`/`9` récepteur éteint/allumé, `/` `\` miroirs, `;` cristal, `)` plante, `~` fosse.
- Les lasers utilisent le même moteur que les rayons de la Cité des Reflets.
- La DS n'a que **16 palettes étendues de sprites**. Chaos, 17e personnage, **partage la palette du détenu** (qu'on ne voit qu'au prologue) : le jeu recharge la bonne selon celui qui est à l'écran.
- La fin du chapitre 1 ne revient plus à l'écran titre. Elle enchaîne sur le chapitre 2 et la sauvegarde se fait dans le hall.
