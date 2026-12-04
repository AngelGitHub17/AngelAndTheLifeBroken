# Chapitre 1

## Déroulé donné par DidiKaria (texte exact, à ne pas modifier)

> au début, la classe de Mr Xavier était venu visiter la prison des âmes (où de nombres criminels sont enfermés, sauf que Nox va s'évader et mettre Xavier dans sa ligne de mire, a ce moment la, ils irons voir Seth qui sera le seul à avoir une Carte de Téléportation vers Angel, apres ils devront tous voyager à travers 8 mondes puis arriveront au chateau de Nox, dans le quelques puzzles et pièges sont au rendez vous, et lors du combat de fin de Chapitre (scripté), Angel se fera tué en voulant sauver Elior d'une mort certaine

## Découpage en parties jouables (PROPOSITION de Claude, à valider)

Ce découpage suit l'ordre du texte ci-dessus, sans rien y ajouter. Chaque
« ? » signale une information qui manque et qu'il faudra demander à DidiKaria.

| # | Partie | Ce qu'on y fait (gameplay) | Points à préciser |
|---|---|---|---|
| 1 | Visite de la prison des âmes | Exploration avec Xavier et la classe, présentation des commandes | Lieux visités ? Gardiens et détenus ? |
| 2 | Évasion de Nox | Scène scriptée : Nox s'évade et prend Xavier pour cible | Comment s'évade-t-il ? Y a-t-il un premier combat ? |
| 3 | Rencontre avec Seth | Seth est détenu dans la prison des âmes ; Noam scelle ses pouvoirs, Seth est libéré ; il possède la Carte de Téléportation vers Angel | Mot de déverrouillage (à définir plus tard, ne pas inventer) |
| 4 | Chez Angel | Téléportation chez Angel ; Angel (forme féminine) se cache ; Seth le fait sortir de sa cachette ; tête-à-tête Seth / Angel ; Elior arrive au départ | Contenu du tête-à-tête (la fiche de Seth liste les sujets abordés) |
| 5 | Les 8 mondes | 8 zones d'exploration, avec énigmes et combats | Nom et ambiance de chaque monde ? Ordre ? |
| 6 | Château de Nox | Énigmes et pièges | Pièges particuliers voulus ? |
| 7 | Combat de fin de chapitre (scripté) | Combat dont l'issue est fixée : Angel meurt en sauvant Elior | Qui combat ? Que se passe-t-il juste après ? |

## Réponses validées par DidiKaria

- **Seth est emprisonné dans la prison des âmes.** C'est pendant la visite que
  Noam scelle ses pouvoirs et que Seth est libéré.
- **La prison des âmes est la même prison que celle où Angel avait enfermé Nox.**
- **La Carte de Téléportation emmène le groupe chez Angel.**
- **Elior n'est pas avec Angel** à ce moment-là.
- **Angel se cache** au départ, car personne du groupe ne connaît sa forme
  féminine. **C'est Seth qui fait sortir Angel de sa cachette.**
- Ensuite, **Seth et Angel discutent en tête-à-tête.**
- **Elior arrive au moment où le groupe part de chez Angel.**

## Lieux de la prison des âmes (validés par DidiKaria)

Validés tels quels. La colonne « Origine » indique d'où vient chaque lieu.

| # | Lieu | Rôle dans la partie | Origine |
|---|---|---|---|
| 1 | Parvis et grand portail scellé | Arrivée de la classe, prise en main des commandes | proposition |
| 2 | Hall des gardiens | Accueil par un gardien (personnage sans nom), présentation de la prison | proposition |
| 3 | Couloir des cellules | Cellules fermées par des barrières magiques, détenus visibles derrière | proposition |
| 4 | Quartier d'isolement | Cellule de Seth, mis à l'écart des autres détenus | (fiche de Seth) |
| 5 | Cellule de haute sécurité | Cellule de Nox, construite pour les êtres surnaturels très puissants | (fiche de Nox) |
| 6 | Salle des sceaux | Lieu du rituel de scellement de Seth par Noam | proposition |

Ordre de jeu (validé) : 1 → 2 → 3 → 5 (évasion de Nox) → 4 (Seth) → 6 (scellement,
libération, Carte de Téléportation) → téléportation vers Angel.

## État dans le jeu (v0.6)

- Parties 1 à 3 jouables : les 6 lieux validés + 5 lieux ajoutés pour l'exploration
  (quartiers des gardiens, archives, réserve, cour de l'horloge, sanctuaire des cloches).
- Textes : **proposés par Claude** (`histoire/chapitre1.txt`), à valider, modifier ou
  remplacer par DidiKaria. Les éléments inventés sont marqués « # INVENTÉ ».
- **Validé :** Seth est escorté par un gardien jusqu'à la salle des sceaux, puis rejoint le groupe.
- PROPOSITIONS faites dans le jeu, à valider :
  - le gardien et les détenus (sprites génériques) ;
  - le plan de chaque salle ;
  - Nox brise la barrière de sa cellule, sort puis disparaît vers la droite de la salle ;
  - les 5 lieux ajoutés, les énigmes, les coffres, les Éclats d'âme et la Cloche d'argent
    (voir `conception/solutions_enigmes.md`) ;
  - le rituel de Noam est montré par deux éclairs blancs.

## Remarques de cohérence avec les fiches (relevées par Claude, sans rien décider)

- Réglé : Seth est libéré pendant la visite (voir « Réponses validées »).
- Réglé : la prison des âmes est la prison de Nox. D'après sa fiche, Nox
  **s'évade par ses propres moyens** : l'évasion ne doit pas être présentée comme
  causée par quelqu'un d'autre.
- Dans « une Carte de Téléportation vers Angel », la majuscule à « Carte » laisse
  penser qu'il s'agit d'un objet important : il pourra apparaître dans l'inventaire.

## Ajouts de la v0.8 (PROPOSITIONS de Claude, à valider)

Rien n'est ajouté à l'histoire : les cinématiques illustrent des moments qui sont
déjà dans le déroulé, et aucun mot des répliques n'a changé.

- **Cinématiques** (`outils/cinematiques.py`) : arrivée de la classe devant la prison
  (forteresse au crépuscule, grand portail scellé, la classe vue de dos) ; évasion de
  Nox (barrière brisée, ombres aux reflets violet sombre) ; gros plan de Nox pendant
  sa menace ; Seth dans sa cellule (barreaux de lumière) ; le scellement (cercle de
  runes doré, Seth les yeux fermés, Noam de dos, la main tendue) ; la Carte de
  Téléportation. **Le décor de la prison et l'aspect de la Carte (bleu nuit, bord
  doré, étoile à huit branches) sont inventés.**
- Pendant le scellement, Noam est montré **de dos** : la catégorie de ce sort n'est
  pas donnée par les fiches, donc la couleur de ses yeux n'est pas montrée.
- **Expressions des visages** sur les répliques proposées par Claude (`[Nom|sourire]`...).
- **Bulles d'émotion** dans la mise en scène : « ! » quand le sol tremble ; « … »
  pour Noam, qui reste étrangement calme face au danger (fiche) ; une note de musique
  pour Seth quand on lui annonce sa libération.
- **Combat de la zone de test** : l'attaque de Xavier est traitée comme de la lumière
  angélique (fiche : « projectiles lumineux ») ; ses yeux orange brillent donc pendant
  l'attaque (règle validée).
