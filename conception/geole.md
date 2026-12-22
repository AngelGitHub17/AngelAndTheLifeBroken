# Chapitre 3 — la Geôle d'Obsidienne et la fin du chapitre (v0.43)

Plan : `conception/geole_plan.png` · Cartes : `cartes/geole_*.txt` (`outils/construire_geole.py`) · Textes : `histoire/chapitre3_geole.txt`

## Ce qui vient de DidiKaria
- La prison que Nox contrôle, différente de la prison des âmes, son nom, ses 6 clés, ses 70 cartes.
- Léo donne le **sort interdit** : il faut **répéter 3 phrases en les inversant** (22/12/2026). Elior le lance et y perd un œil.
- Angel revient, donne à Elior son œil électronique, puis en prend une nouvelle version, plus puissante et fonctionnelle, qui prend la couleur du sort comme l'autre œil.
- Yeux noirs pour la magie interdite.

## PROPOSITION
- Un **hall et six quartiers** (Marées, Givre, Rouages, Lueurs, Racines, Vent), faits avec un reste de magie du monde où chaque clé dormait ; un **sceau** au bout de chacun, à briser dans l'ordre qu'on veut ; puis la **tour** de 12 salles.
- La Geôle est vide : Nox l'a construite pour une seule personne. Léo parle au groupe pendant toute la montée par le lien mental ; il sourit beaucoup, c'est qu'il a peur (fiche : « cache ses véritables émotions derrière un sourire »).
- Boss : **le Porte-clés**, puis **le Geôlier d'ombre** (formes d'ombre, pas des serviteurs).
- **« Inverser »** est compris ainsi : dire les mots du dernier au premier. Les trois phrases :
  1. « Ce qui dort peut encore entendre. »
  2. « La porte fermée garde une lumière. »
  3. « Je t'appelle et tu reviens près de moi. » (elle répond au « Reste près de moi » du chapitre 1)
- Elior insiste pour lancer le sort lui-même : prendre à la place des autres, c'est son pouvoir (fiche, absorption des dégâts).
- C'est l'œil **gauche** qu'il perd. Rien n'est montré : une paupière fermée.
- Le rituel a lieu dans le laboratoire de la maison d'Angel ; la nouvelle version de l'œil était dans un tiroir. L'œil électronique parle (fiche : intelligence autonome, avec sa personnalité) ; le nom A.E.G.I.S., « à valider », n'est pas prononcé.
- Personne n'explique comment Angel avait perdu son œil : « Longue histoire. »
- La **tenue de Léo** n'est pas dans sa fiche : gilet bleu nuit et chemise claire.

## Technique
- Thème `geole` : 36 tuiles, une teinte par quartier.
- **Yeux de surveillance** (`oeil X Y PERIODE DIRECTIONS`) : leur regard balaie la salle ; être vu ramène à l'entrée. 8 salles, générées puis vérifiées : on peut toujours passer, dans les deux sens, mais jamais sans regarder leur rythme.
- 4 salles de blocs (10 à 17 poussées), 4 salles de souffles à sens unique (sans cul-de-sac), 4 énigmes de dalles, et les épreuves des personnages.
- Commande `inversion SCENE N TOTAL` (`source/inversion.c`).
