# Chapitre 3 — Monde 6 : les Canyons Rouges (v0.41)

Plan : `conception/canyons_plan.png` · Cartes : `cartes/canyons_*.txt` (générées par `outils/construire_canyons.py`)
Textes : `histoire/chapitre3_canyons.txt`

Thème validé par DidiKaria : les Canyons Rouges, dernier des six mondes.

## PROPOSITION
- Lieux, habitants et textes : le camp de **Haltevent**, **Nahia** la guide de la caravane, **Oren** le fabricant de cerfs-volants (l'histoire complète est dans `histoire/chapitre3_canyons.txt`).
- La **Flûte** s'ouvre quand les **deux cloches** des Couloirs de vent ont sonné et que les **cerfs-volants** sont levés dans l'ordre.
- Mini-boss **le Vautour noir**, boss **le Cyclone d'ombre** (formes d'ombre nées de la magie de Nox), puis la **sixième Clé d'obsidienne**.
- Fin : les six clés tournent, la porte de lumière devient noire, et on aperçoit la **Geôle d'Obsidienne** (prochaine version).

## Technique
- Forme en étoile autour du **Carrefour des vents** : on choisit l'ordre des deux branches.
- **Thème `canyon`** : 32 tuiles, ambiance « vent ».
- **Couloirs de vent** : cases `N` (haut), `R` (bas), `C` (droite), `P` (gauche). On touche le vent, il porte le groupe jusqu'au bout ; des girouettes changent son sens. Les deux salles sont vérifiées par un solveur : aucun état sans issue.
- Ennemis : Scorpion, Coyote, Buse d'ombre ; objet : Figue des canyons ; drapeau `cle_geole_6`.
- Cinématiques : `canyons_vue`, `geole_vue`.
