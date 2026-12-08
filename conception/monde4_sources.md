# Chapitre 1 — Monde 4 : la Vallée des Sources (Élina)

DidiKaria l'a demandé le 8 décembre 2026 : « on peut faire le prochain monde (avec une histoire aussi) ».

Le plan, les noms, les personnages, les scènes et tous les textes sont des **PROPOSITIONS** à valider. Aucun secret de l'histoire n'y est dévoilé.

- Plan : `conception/sources_plan.png`.
- Cartes : `cartes/sources_*.txt`, générées par `outils/construire_sources.py`.
- Textes : `histoire/monde4_sources.txt`.
- Cinématiques : `sources_vallee`, `sources_cerf` et `sources_renouveau`.

## L'histoire (proposition)

La **vallée aux cent sources** et son village, **Clairefont**. Toutes les sources naissent d'une seule, la **Source-Mère**, au fond du Temple de la Cascade. L'ancre y est plantée, et un **Buveur de sources** la vide. Depuis, l'eau de la vallée est grise. Qui en boit tombe dans **la langueur** : on a sommeil, on devient triste, puis on ne se lève plus.

Le fil rouge, c'est **Élina** : elle voudrait soigner tout le monde, toute seule, et tout de suite.

Les grandes étapes :
1. **L'arrivée** (cinématique) : la vallée grise. Élina sent la vallée « comme quelqu'un qui a de la fièvre ». Elle soigne une première petite source ; c'est le tutoriel.
2. **Clairefont** : les habitants dorment sur les bancs. À l'infirmerie, le guérisseur **Basile** est malade, lui aussi. Élina soigne son apprenti, le petit **Nino**.
3. **La fatigue d'Élina** (scène) : elle veut soigner chaque malade et s'effondre presque. Angel lui explique qu'il faut soigner la cause, les sources. Soren la soutient : « Pour une fois, laisse-nous nous occuper de toi. »
4. **Mère Ondine**, la gardienne des sources, envoie le groupe soigner **les trois grandes sources** : la Rivière, les Prés et le Bois des Murmures.
5. **Le Cerf des sources**, malade, est couché dans le Bois. Élina n'y arrive pas seule. Les autres posent la main sur son épaule, et le cerf guérit (cinématique). Il ouvre le chemin derrière la cascade.
6. Les trois sources chantent : le Grand Bassin de Clairefont se remplit, et la **porte du temple** s'ouvre.
7. **Le Temple de la Cascade** (donjon en 4 salles) : la Salle des Bassins, la Galerie de la Vasière (mini-boss **la Vasière**, qui donne la Clé de nacre), la Salle des Écluses, puis la Source-Mère (boss **le Buveur de sources**, ancre n°4).
8. **La Source-Mère** est trop faible pour repartir. Élina la soigne avec la force de tout le groupe (cinématique) : « Je n'aurais jamais pu le faire seule. »
9. **La fête** à Clairefont. Nino veut devenir guérisseur, et Ondine offre la Fiole de la Source-Mère. Angel sent la 5e ancre, dans des montagnes de pierre noire (le monde de Soren).

On y arrive par le cercle de l'Esplanade (Cité des Reflets), une fois la 3e ancre détruite.

## Les 15 zones

| N° | Zone | Contenu |
|---|---|---|
| 1 | Bassin du Cercle | Arrivée (cinématique), 1re source (tutoriel), coffre |
| 2 | Clairefont | Maud, Anatole (devinettes), Nina (sa grenouille), Ferdinand, le Grand Bassin, des ronces que Léo brûle (vers le Bois), cristal |
| 3 | Infirmerie | Basile, **Nino** (Élina le soigne) |
| 4 | Maison de Mère Ondine | La quête des trois grandes sources |
| 5 | Auberge de la Goutte d'Or | Rosine (devinette h1) |
| 6 | La Rivière | **1re grande source** : la rivière repart et un pont de rondins remonte. Le meunier |
| 7 | Les Prés fleuris | **2e grande source**, la bergère Capucine, la grenouille Pistache |
| 8 | Lac des Saules | Le pêcheur Ernest (son hameçon), stèle (devinette h2), l'île aux saules |
| 9 | Grotte aux Fontaines | **Rochers et plaques** (2), une petite source, l'hameçon d'argent |
| 10 | Bois des Murmures | **3e grande source**, **le Cerf des sources**, la cascade qui s'ouvre |
| 11 | Les Gorges | Rochers et plaques (2), la porte du temple, cristal |
| 12 | Donjon 1 — Salle des Bassins | Rochers et plaques (3) qui ouvrent la porte |
| 13 | Donjon 2 — Galerie de la Vasière | **Mini-boss : la Vasière** (Clé de nacre), une source |
| 14 | Donjon 3 — Salle des Écluses | Un rocher ouvre l'écluse, porte de nacre, plaque (devinette h3) |
| 15 | Donjon 4 — La Source-Mère | **Boss : le Buveur de sources**, ancre n°4, puis on soigne la Source-Mère |

## Nouveautés de jeu

- **Élina soigne** (mini-jeu de rythme) : des anneaux de lumière se resserrent vers le cœur de la source. On touche l'écran, ou on appuie sur A, quand un anneau passe sur le cercle vert. Il faut 5 réussites, et chaque raté en retire une. Élina doit être dans le groupe. Ça sert pour les sources, pour Nino et pour le Cerf.
- **Rochers à pousser** : on pousse un rocher en marchant contre lui, ou avec « Agir » (y compris en le touchant sur la mini-carte quand on est à côté). Sur une plaque dorée, il se bloque. Quand toutes les plaques sont couvertes, un passage s'ouvre. Si un rocher est coincé, on sort et on revient : tout est remis en place. Chaque énigme est vérifiée par un solveur au moment de la construction des cartes.
- **Léo** brûle les ronces grises (comme à Cendrelune).
- **Nouveau consommable** : l'Eau de source (+25 PV).

## Quêtes et devinettes

- **Les trois grandes sources** (quête principale, Mère Ondine).
- **Pistache** : la grenouille de Nina est cachée dans les roseaux des Prés.
- **L'hameçon d'Ernest** : il est dans la Grotte aux Fontaines.
- **Les énigmes d'Anatole** (h1 à h3) : récompense, le Coquillage chantant.
- **Ferdinand** : une Eau de source offerte.
- Solutions : `conception/solutions_enigmes.md`.

## Ennemis (PROPOSITION)

Goutte grise, Crapaud de vase, Libellule fanée, **la Vasière** (mini-boss) et **le Buveur de sources** (boss : les 4 types d'attaques).

## Durée (estimation honnête)

Environ 6 à 7 h si l'on fait tout.
