# Chapitre 1 — Monde 2 : la Forêt de Cendrelune (Léo)

DidiKaria a validé l'idée le 7 décembre 2026 : « tu gardes ce que tu as imaginé ». Le même jour, il a demandé que chaque zone se termine par un donjon. Le plan, les noms et tous les textes sont des **PROPOSITIONS**.

Plan : `conception/cendrelune_plan.png`. Cartes : `cartes/cendrelune_*.txt`, générées par `outils/construire_cendrelune.py`. Textes : `histoire/monde2_cendrelune.txt`.

## Histoire (proposition)

Depuis la nuit où l'ancre a été plantée, le jour ne se lève plus sur la forêt. Une créature installée dans l'Arbre-Cendre « mange la lumière », et les lanternes des Veilleurs (les habitants) s'éteignent une à une. Léo rallume les braseros pour repousser la brume noire.

On y arrive par le cercle de pierres de l'île du Cercle (Brumevent), une fois la première ancre détruite.

## Lieux

| N° | Lieu | Contenu |
|---|---|---|
| 1 | La Lisière | Arrivée. Premier brasero : il dissipe la brume noire vers le village |
| 2 | Lueurval | Village des Veilleurs : doyen Ambroise, forgeronne Brune, herboriste Iris, petit Tim, conteur Gaspard. Le Grand Feu se rallume. Cristal |
| 3 | Le Sous-bois | Labyrinthe d'arbres, ronces à brûler, 2 braseros, coffres, la lanterne de Tim, loups |
| 4 | Le Marais aux lucioles | Îlots et nénuphars. **Énigme** : 3 braseros dans l'ordre des lucioles (vert, or, bleu). Le dernier fait remonter le chemin vers l'arbre |
| 5 | Donjon 1 — Les Racines | Brasero et brume, ronces, petite clé, porte verrouillée, 2 combats, cristal |
| 6 | Donjon 2 — Le Cœur | **Mini-boss : Gardien d'écorce** (Clé de braise). Dalles dans l'ordre du conte de Gaspard (3, 4, 2, 1) |
| 7 | Donjon 3 — La Cime | Porte de braise, **boss : Dévoreuse de lumière**, ancre n°2. Le jour revient, fête au village |

## Mini-jeu de Léo : la flamme

Il faut maintenir le stylet sur la braise (ou A) : elle chauffe. On lâche quand la chaleur est dans la zone verte. Si on chauffe trop, la braise s'étouffe.

## Quêtes et devinettes

- **Iris** : 5 champignons dorés (lisière, village ×2, sous-bois, marais). Récompense : graines de nuage et plume de vent.
- **Tim** : retrouver sa lanterne dans le sous-bois. Récompense : plume de vent.
- **Brune** : rallumer le Grand Feu. Récompense : champignons dorés.
- **4 devinettes** (Gaspard, un Veilleur, la stèle du sous-bois, la plaque des racines). Récompense : l'Insigne des Veilleurs, donné par Ambroise.

## Ennemis

Feu follet d'ombre (projectiles, piqués), Loup de cendre (ruées avec feintes), Bête d'écorce (ruées, ondes), Gardien d'écorce (mini-boss), Dévoreuse de lumière (boss : les 4 types d'attaques).

## v0.18 : 15 zones (demande du 7/12 : « chaque monde doit faire au moins 12 à 15 zones/maps »)

Toutes les nouveautés sont des **PROPOSITIONS** à valider. Plan : `conception/cendrelune_plan.png`.

| # | Zone | Accès | Contenu |
|---|------|-------|---------|
| 5 | Maison d'Ambroise | porte nord-ouest de Lueurval | registres des Veilleurs, carte de la forêt (indice : la tour des ruines), coffre |
| 6 | Forge de Brune | porte nord-est de Lueurval | foyer, enclume, coffre |
| 7 | Herboristerie d'Iris | porte sud-ouest de Lueurval | bocaux, plantes, champignon (le cueillir), coffre |
| 8 | Clairière de la lune | sortie sud de la Lisière | ermite **Sélène** (devinette f6), autel, 4 pierres levées, 2 combats |
| 9 | Ruines des Veilleurs | sortie ouest du Sous-bois | **2 braseros** ouvrent la vieille tour → **Lanterne ancestrale** ; ronces ; 2 combats |
| 10 | Grotte aux lucioles | sortie nord du Sous-bois | énigme des dalles (code 231), statue (devinette f7), 2 coffres |
| 11 | Lac d'argent | nénuphars au sud du Marais | pêcheur **Odon**, l'**Écaille d'argent** sur l'îlot, stèle (devinette f8) |
| 14 | Donjon 3 — les Branches | entre le Cœur et la Cime | planchers au-dessus du vide, ronces, 2 combats, 2 coffres |

Nouvelles quêtes :
- **La lanterne du premier Veilleur** : la statue de Lueurval a perdu sa lanterne → elle est dans la vieille tour des Ruines.
- **Le porte-bonheur d'Odon** : rapporter l'Écaille d'argent trouvée sur l'îlot de l'est du lac.

Le donjon de l'Arbre-Cendre compte maintenant **4 salles** (Racines → Cœur → Branches → Cime).
Durée estimée du monde 2 : environ 6 h 30 à 7 h, si l'on fait tout.

## v0.20 : l'histoire de Cendrelune (8/12)

Tout ce qui suit est une **PROPOSITION**. Le fil rouge, c'est **Léo**, la petite flamme du groupe, dans une forêt où quelque chose dévore la lumière.

- **Cinématique d'arrivée** (`cendrelune_nuit`) : la forêt sous une lune qui ne se couche plus, l'Arbre-Cendre et son cristal noir, et une seule petite flamme, celle de Léo.
- **La veillée du Grand Feu** : elle a lieu quand on revient à Lueurval après avoir rallumé le Grand Feu. Le petit Tim demande à Léo s'il n'a jamais peur du noir. Léo avoue : « Un peu. Tout le monde a un peu peur du noir. » Il lui montre comment faire une flamme. Puis il confie sa peur que sa flamme ne suffise pas face à ce qui vit dans l'arbre. Xavier : « Une braise, bien gardée, rallume toute une forêt. »
- **La légende du premier Veilleur** (racontée par Sélène) : un enfant a porté une braise tombée du ciel toute une nuit sans fin, pour que chacun puisse y rallumer sa flamme. « Une petite flamme ne chasse pas la nuit. Mais elle montre qu'on peut y marcher. »
- **À la Cime** : la Dévoreuse aspire la lumière des braseros. Il ne reste que la flamme de Léo. « Tant que je brûle, vous voyez où vous mettez les pieds. Alors je brûle. »
- **Après l'ancre** : la cinématique `cendrelune_aube` montre le soleil qui se lève, et l'Arbre-Cendre qui reverdit. Léo : « J'ai eu peur que ma flamme ne suffise pas. » Xavier : « Elle a suffi. »
- **La fête** : Tim a allumé sa lanterne tout seul, sans avoir peur.
