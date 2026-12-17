# Chapitre 3 — Monde 4 : le Marais des Lucioles (v0.39)

Plan : `conception/lucioles_plan.png` · Cartes : `cartes/lucioles_*.txt` (générées par `outils/construire_lucioles.py`)
Textes : `histoire/chapitre3_lucioles.txt`

Thème validé par DidiKaria : un marais brumeux, maisons sur pilotis, barques et lanternes.

## PROPOSITION : l'histoire
1. Le marais est noir : les lucioles se sont toutes éteintes en une nuit. Le village sur pilotis de **Hautjonc** vit dans la peur des ombres qui sortent de l'eau.
2. **Mère Saule**, qui parle aux lucioles, explique qu'une silhouette noire a planté une chose qui boit la lumière dans le cœur de l'**Arbre-Lanterne**.
3. Les racines de l'Arbre demandent trois choses : les **troncs flottants** des deux bassins sur leurs marques, et le **Cercle des lanternes** rallumé dans l'ordre (de la plus petite lumière à la plus grande).
4. Épreuves de tout le groupe (grotte aux lanternes, source claire, eaux noires, racines tordues, ombres du marais, brume, sentinelles de jonc). Le petit Tipo a vu une dernière luciole.
5. Dans l'Arbre : mini-boss **le Crapaud noir**, puis boss **le Feu-follet d'ombre**.
6. Chaos prend la **quatrième Clé d'obsidienne** ; la dernière luciole se pose sur sa main. Léo la sent par le lien mental. Les lucioles reviennent par milliers. Une porte de lumière mène au monde suivant (prochaine version).

## Technique
- **Nouveau thème `lucioles`** : 31 tuiles (mousse, vase, planches, ponts de jonc dans les deux sens, eau du marais animée, saules, roseaux, souches, cabanes sur pilotis, lanternes, barques, nénuphars, champignons lumineux, buissons à lucioles, totems, troncs et marques). Ambiance : lucioles ; lumière sombre tant que les lucioles ne sont pas revenues.
- Ennemis : Crapaud d'ombre, Moustique d'ombre, Héron d'ombre ; mini-boss le Crapaud noir ; boss le Feu-follet d'ombre. Objet : Tisane des marais ; objet clé : Clé d'obsidienne (drapeau `cle_geole_4`).
- Cinématique : `lucioles_vue`.
- **Logos de démarrage** (v0.39) : « NounoursCorp présente », puis un carton avec le nom du jeu et l'adresse GitHub où trouver le jeu et ses mises à jour (`source/logos.c`). A, B, START ou un toucher les passent.
