# Structure du jeu : Prologue, 6 chapitres et Épilogue (72 heures PAR chapitre)

Demande de DidiKaria (4 décembre 2026) : « je veux + de 72h de gameplay total (et je
veux 6 chapitres plus l'épilogue) ».

**Correction de DidiKaria (6 décembre 2026)** : « je veux du 72h de gameplay par
chapitre (il y a toujours 6 chapitres) ». La cible devient donc **72 h pour chacun
des 6 chapitres, soit au moins 432 h**, plus le prologue et l'épilogue.

## Ce qui est en place dans le jeu (v0.14)

- Commande de script `chapitre N` : carte de titre animée (0 = Prologue, 1 à 6 =
  Chapitre N, 7 = Épilogue). Le sous-titre vient de la scène `titre_chapitre_N`
  d'un fichier `histoire/*.txt`, **seulement si tu me donnes les titres** (aucun
  titre n'est inventé).
- Le chapitre en cours est enregistré dans la sauvegarde et affiché sur l'écran titre
  (« Chapitre 1 · 2 h 15 »).
- Le temps de jeu est compté (dialogues et cinématiques compris).

## Ce que contient chaque partie

| Partie | Contenu connu | Source | Durée visée |
|---|---|---|---|
| Prologue | École de Magie : la leçon, la classe, le couloir, la bibliothèque, la cour | ta demande du 4/12 ; textes proposés | 1 h |
| Chapitre 1 | Prison des âmes, évasion de Nox, Seth, **maison d'Angel** (très grande, plan proposé le 6/12), **8 mondes**, château de Nox, combat de fin (Angel meurt en sauvant Elior) | **ton déroulé** (conception/chapitre1.md) | 72 h |
| Chapitre 2 | Après la mort d'Angel, on découvre **Chaos** (frère d'Angel, fiche 11-chaos.md) ; il révèle **5 laboratoires** (5 « mondes »), dont un avec une **machine à voyager à travers les dimensions** (pour trouver un ancien royaume, ou s'entraîner pour battre Nox) ; puis **5 nouvelles dimensions** à sauver ; dès l'arrivée dans la première, **Nox prend le contrôle de Chaos**, qui devient le grand ennemi du chapitre ; à la fin, on **libère Chaos**, qui rejoint l'équipe et révèle qu'un autre de ses frères, **Léo**, connaîtrait un **sort de résurrection** qui pourrait ramener Angel | **ton déroulé** (15/12/2026) ; v0.26 : l'ouverture (découverte de Chaos, PROPOSITION) et le laboratoire n° 1 (`conception/labo1.md`) ; v0.27–v0.30 : laboratoires 2 à 5 ; v0.31–v0.35 : les 5 dimensions ; **chapitre complet en v0.35** | 72 h |
| Chapitre 3 « Le sort interdit » | 6 nouveaux mondes pour retrouver **Léo** (frère d'Angel et de Chaos), enlevé par Nox et enfermé dans une prison qu'il contrôle (pas la prison des âmes) ; fin : Elior utilise le **sort interdit** donné par Léo et perd un œil ; **Angel revient**, lui donne son œil électronique et prend une nouvelle version plus puissante | **ton déroulé** (16/12/2026) ; `conception/chapitre3.md` ; **chapitre complet en v0.43** | 72 h |
| Chapitre 4 | Le groupe cherche un **artefact** pour créer une **épée de légende** destinée à **Angel** ; **8 mondes de 30 cartes**, dont une ville dans une mine, puis un lieu final de 70 cartes ; **Xavier meurt au milieu**, **Seth meurt à la fin**, puis **Karia** arrive (fiche 13) | **ton déroulé** (22/12/2026) ; `conception/chapitre4.md` ; v0.44 : ouverture et monde 1 ; v0.45 : monde 2 ; v0.46 : monde 3 ; v0.47 : monde 4 ; v0.48 : monde 5 ; v0.49 : monde 6 ; v0.50 : monde 7 | 72 h |
| Chapitre 5 | **à me donner** | — | 72 h |
| Chapitre 6 | **à me donner** | — | 72 h |
| Épilogue | **à me donner** | — | à définir |
| **Total** | | | **≥ 433 h** |

Répartition indicative du chapitre 1 (72 h) : prison des âmes ~4 h, maison d'Angel
~3 h, **8 mondes à ~7 h chacun** (~56 h), château de Nox et combat de fin ~9 h.
Chaque monde devra donc être une vraie région (plusieurs cartes, donjon, villages,
quêtes annexes), pas une seule carte.

## Ce que je ne fais PAS sans toi

Je ne peux pas inventer l'histoire des chapitres 5 et 6 ni celle de l'épilogue : ton
histoire ne doit pas être modifiée. Pour chacun, il me faudra au minimum :
1. le titre du chapitre (facultatif) ;
2. le déroulé, même en quelques lignes, comme pour le chapitre 1 ;
3. les lieux et les personnages présents ;
4. les moments que tu veux en cinématique.

Je construis ensuite les cartes, les énigmes, les combats et les textes autour, en
marquant clairement ce que je propose.

## Comment le jeu atteindra la durée (sans longueurs artificielles)

- **Énigmes** variées dans chaque lieu (comme les cloches de 18 h 00 ou le code de la porte).
- **Secrets** : passages cachés, coffres, objets à collectionner, descriptions à examiner.
- **Combats** avec progression des six personnages jouables (pouvoirs des fiches).
- **Quêtes annexes** et dialogues optionnels avec les élèves et les habitants.
- **Mini-jeux** liés aux pouvoirs (portails de Kaël, flammes de Léo, ombres de Noam,
  soins d'Élina, énergie de Soren, lumière de Xavier).

## Les 8 mondes du chapitre 1 (validés le 7/12, détail : conception/monde1_brumevent.md)

1. Archipel de Brumevent (Kaël) — **en jeu depuis la v0.14** (donjon : le Temple des Quatre Vents, v0.16)
2. Forêt de Cendrelune (Léo) — **en jeu depuis la v0.17** (avec son donjon, l'Arbre-Cendre)
3. Cité des Reflets (Noam) — **en jeu depuis la v0.19** (15 cartes, donjon : le Palais des Glaces ; détail : conception/monde3_reflets.md)
4. Vallée des Sources (Élina) — **en jeu depuis la v0.20** (15 cartes, donjon : le Temple de la Cascade ; détail : conception/monde4_sources.md)
5. Forges de Basalte (Soren) — **en jeu depuis la v0.21** (15 cartes, donjon : la Grande Forge ; détail : conception/monde5_basalte.md)
6. Plateau des Orages (Seth) — **en jeu depuis la v0.22** (15 cartes, donjon : la Tour des Pluies ; détail : conception/monde6_orages.md)
7. Bastion des Remparts (Elior) — **en jeu depuis la v0.23** (32 cartes, donjon : la Citadelle ; détail : conception/monde7_remparts.md)
8. Ruines du Sablier (Angel) — **en jeu depuis la v0.23** (32 cartes, donjon : le Palais du Sablier ; détail : conception/monde8_sablier.md), puis le château de Nox (à venir)



Carte des huit mondes (v0.24, PROPOSITION) : `conception/carte_des_mondes.png`, et dans le jeu : Menu → « Mondes ».

Château de Nox : **en jeu depuis la v0.25** (70 cartes, combat scripté de fin de chapitre ; détail : conception/chateau_nox.md).
