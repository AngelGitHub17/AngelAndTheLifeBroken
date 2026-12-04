# Prologue (v0.10) — PROPOSITION à valider

Le jeu s'ouvre maintenant en deux temps :

1. **Introduction avant l'écran titre** (`histoire/intro.txt`, 5 images). Comme demandé,
   elle ne présente que ce qu'il faut pour comprendre le chapitre 1 : l'École de Magie,
   Xavier et ses anciens élèves Seth, Angel et Nox, la prison des âmes (Nox y a été
   enfermé par Angel ; Seth y est aussi enfermé), puis la nouvelle classe de Xavier.
   Le départ d'Angel, le meurtre et le renvoi de Nox et Seth en ont été retirés (gardés
   pour plus tard).
2. **Prologue jouable à l'École de Magie** (`histoire/prologue.txt`, cartes
   `cartes/ecole_*.txt`) : la leçon de Xavier (couleurs des sorts, annonce de la visite),
   les cinq élèves à leur bureau, le grand couloir, la bibliothèque (livres à lire), la
   cour et sa fontaine, puis le départ par la grande grille → carte « Chapitre 1 ».

**Inventé (PROPOSITION) :** les plans des salles de l'école, les élèves génériques, les
livres et affiches, quelques anecdotes d'ambiance (marquées « # INVENTÉ » dans le texte),
l'objet « Marque-page doré ».

**Tiré des fiches :** le caractère et les pouvoirs des cinq élèves et leurs relations ;
les matières enseignées par Xavier ; son grimoire (grand livre ancien, couverture blanche
et dorée, symboles angéliques) ; la règle des couleurs de sorts ; la prison des âmes.

---


Le prologue passe avant l'écran titre (START ou bouton « Passer » pour l'éviter).
Le texte est dans `histoire/intro.txt` : tu peux le remplacer mot pour mot.

| Image | Texte | Source dans les fiches |
|---|---|---|
| L'École de Magie | Xavier enseignait déjà | Xavier §8 (professeur d'Angel, Seth et Nox) |
| Seth, Angel et Nox en uniforme | les quatre cents coups ; talent d'Angel | Seth §4 ; Xavier §8 |
| Angel s'éloigne de l'école au coucher du soleil | Angel quitte l'école, n'y revient jamais | Seth §4 (raisons non inventées) |
| Nox et Seth s'éloignent de la grille fermée | meurtre commis par Nox, Seth le défend, renvoi des deux | Seth §4 |
| Angel (de dos) devant Nox derrière la barrière | Angel enferme Nox dans la prison des âmes | Nox §5, déroulé validé (même prison) |
| Seth dans sa cellule | Seth enfermé par Angel ; il commence à regretter | Seth §4 |
| Xavier et son grand livre ancien | aujourd'hui, la visite de la prison | Xavier §7 (livre), déroulé du chapitre 1 |

**Inventé (PROPOSITION) :** l'aspect de l'École de Magie, l'uniforme porté autrefois par
Angel, Seth et Nox, les décors, le coucher de soleil, l'orage.

**Volontairement absent** (les fiches demandent de le révéler plus tard) : la malédiction
d'Amanda et la forme féminine d'Angel (le groupe la découvrira chez Angel), le démon
supérieur, Marie, l'œil d'Angel, les raisons du départ d'Angel, la nature du lien entre
Angel et Nox. Angel est montré de dos quand il enferme Nox : la couleur de ses yeux
(catégorie du sort) n'est donc pas montrée.

**À vérifier avec toi :** le meurtre commis par Nox n'est pas noté comme secret dans les
fiches, mais c'est une révélation forte. Si tu préfères le garder pour plus tard, il suffit
de retirer les deux lignes de `intro_4` (et l'image peut rester : renvoi de Nox et Seth).
