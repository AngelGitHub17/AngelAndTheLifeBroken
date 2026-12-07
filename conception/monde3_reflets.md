# Chapitre 1 — Monde 3 : la Cité des Reflets (Noam)

DidiKaria a validé l'idée des 8 mondes le 7 décembre 2026 (« tu gardes ce que tu as imaginé »). Le même jour, il a demandé :
- au moins 12 à 15 zones par monde ;
- un donjon qui termine chaque zone ;
- « raconte un peu d'histoire dans ce monde ».

Le plan, les noms, les personnages, les scènes et tous les textes sont des **PROPOSITIONS** à valider. Aucun secret de l'histoire n'y est dévoilé.

- Plan : `conception/reflets_plan.png`.
- Cartes : `cartes/reflets_*.txt`, générées par `outils/construire_reflets.py`.
- Textes : `histoire/monde3_reflets.txt`.
- Cinématiques : `reflets_cite` (l'arrivée) et `reflets_retour` (les ombres rentrent), dans `outils/cinematiques.py`.

## L'histoire (proposition)

**Miroval** est une ville toute blanche, bâtie au bord d'un lac. Ses fondateurs ont posé un miroir sur chaque toit pour que le soleil entre dans chaque rue. En haut de la colline, le **Grand Miroir** du Palais des Glaces renvoie la lumière vers toute la ville.

Il y a trois jours, l'ancre d'ombre est apparue sur la coupole du palais. Depuis, la nuit, les **ombres des habitants se détachent et montent au palais**. Sans son ombre, on pâlit, puis on s'endort et on ne se réveille plus. Les reflets des miroirs, eux, se sont mis à bouger tout seuls.

Les grandes étapes :
1. **L'arrivée** (cinématique) : la ville scintille, mais les ombres du groupe « tirent » vers le palais. Dans le lac, le reflet de la ville n'a pas de cristal noir.
2. **La Grand-Place** : la miroitière **Opaline** raconte ce qui se passe. Un **voile d'ombre** ferme l'avenue du palais. Noam sent que ce sont des ombres volées, effrayées, qui ne le connaissent pas encore.
3. **Trois ombres à ramener**, pour gagner la confiance des autres :
   - celle de la petite **Lison**, cachée près d'un réverbère (Noam : « Les ombres ne sont pas méchantes. Elles ont peur. Comme toi. ») ;
   - celle de **Coralie**, la pêcheuse, réfugiée sur un îlot du Lac-Miroir ;
   - celle de **maître Corentin**, dans la Galerie des Miroirs. Il faut d'abord ouvrir le pont des canaux avec un rayon de lumière.
4. **Le reflet de Noam** : dans la Galerie, le reflet de Noam lui reproche de ne jamais rien dire, et de jouer avec les ombres « comme celui que vous poursuivez ». Noam répond : « Ses ombres volent. Les miennes protègent. » Puis le groupe combat le reflet. *(Scène à valider en priorité : elle touche au caractère de Noam.)*
5. **L'avenue s'ouvre** : Opaline accompagne le groupe, et Noam apaise le voile.
6. **Le Palais des Glaces** (donjon en 4 salles) : le Hall (énigme de lumière), la Galerie des Doubles (mini-boss **le Double**, qui donne la Clé de tain), la Salle des Ombres (toutes les ombres volées de la ville), puis la Coupole (boss **la Psyché noire**, ancre n°3).
7. **Le retour des ombres** (cinématique) et la fête sur la Grand-Place. Lison offre à Noam un dessin : un garçon en noir, avec une grande ombre bleue, qui tient la main d'une petite fille.

On y arrive par le cercle de la Lisière (Cendrelune), une fois la 2e ancre détruite. On peut revenir à Cendrelune par le cercle de l'Esplanade.

## Les 15 zones

| N° | Zone | Contenu |
|---|---|---|
| 1 | Esplanade du Cercle | Arrivée (cinématique), statue des fondateurs, coffre, éclat n°1 |
| 2 | Grand-Place | Opaline, Garde Hector, marchande Rosalie, fontaine-miroir, cristal, voile de l'avenue, statue (devinette g2), éclat n°2 |
| 3 | Quartier des Lanternes | Clémence, Vieil Anselme, l'allumeur, **l'ombre de Lison**, 2 coffres, éclat n°3 |
| 4 | Les Canaux | **Énigme de lumière** : le pont de la Galerie, le passeur Ilian, 2 coffres, éclat n°4 |
| 5 | Atelier d'Opaline | L'apprenti Jules (quête des 4 éclats du Grand Miroir) |
| 6 | Maison de Lison | Lison (on lui rend son ombre) |
| 7 | Bibliothèque | Maître Corentin (son ombre, puis les devinettes), 6 livres sur l'histoire de Miroval, devinette g3 |
| 8 | Auberge du Tain | L'aubergiste Bastien (devinette g1), clients |
| 9 | Jardins suspendus | 2 voiles que Noam apaise, jardinier, stèle (devinette g4), cristal, 3 combats |
| 10 | Lac-Miroir | Coralie, **son ombre sur l'îlot**, stèle (devinette g5), le reflet de la ville d'avant |
| 11 | Galerie des Miroirs | **Le reflet de Noam**, l'ombre de Corentin, cristal |
| 12 | Donjon 1 — Hall des Glaces | **Énigme de lumière** (5 miroirs) qui ouvre la porte, cristal |
| 13 | Donjon 2 — Galerie des Doubles | **Mini-boss : le Double** (Clé de tain), un voile, cristal |
| 14 | Donjon 3 — Salle des Ombres | 2 voiles, porte de tain, plaque (devinette g6), cristal |
| 15 | Donjon 4 — La Coupole | **Boss : la Psyché noire**, ancre n°3, cristal |

## Nouveautés de jeu

- **Noam apaise les ombres** (mini-jeu tactile) : une ombre effrayée fuit sur l'écran du bas. Il faut garder le stylet sur elle, ou la rejoindre avec la croix, jusqu'à ce qu'elle se calme. Ça sert pour les **voiles d'ombre** (qui ferment des passages) et les **ombres perdues** (à rendre aux habitants). Il faut que Noam soit dans le groupe.
- **Rayons de lumière** : un prisme envoie un rayon tout droit. Les miroirs `/` et `\` le dévient. On les fait pivoter avec « Agir », ou en les touchant sur la mini-carte. Quand le rayon atteint l'œil de cristal, il s'allume et ouvre un passage. Le rayon est dessiné sur la carte et sur la mini-carte.
- **Nouveau consommable** : le Thé d'argent (+15 PV, +6 PM).

## Quêtes et devinettes

- **Les trois ombres** (quête principale) : Lison, Coralie, Corentin. Ensuite, Opaline ouvre l'avenue.
- **Les éclats du Grand Miroir** (Jules) : 4 éclats en ville. Récompense : 2 Thés d'argent et un Miroir de poche.
- **Les devinettes de Miroval** (Corentin) : 5 sur 6. Récompense : la Loupe d'argent.
- **Rosalie** : un Thé d'argent offert.
- Solutions : `conception/solutions_enigmes.md`.

## Ennemis (PROPOSITION)

Reflet errant (ruées avec feintes, piqués), Éclat de miroir (volant : piqués, projectiles), Ombre volée (ondes, ruées), **le Double** (mini-boss), **la Psyché noire** (boss : les 4 types d'attaques).

## Durée (estimation honnête)

Environ 6 à 7 h si l'on fait tout (quêtes, devinettes, coffres, combats), dont environ 2 h pour le palais.
