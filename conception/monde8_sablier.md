# Chapitre 1 — Monde 8 : les Ruines du Sablier (Angel)

DidiKaria l'a demandé le 14 décembre 2026 (mondes 7 et 8, de 30 à 35 cartes, avec l'histoire des personnages). Le plan, les noms, les personnages, les quêtes et tous les textes sont des **PROPOSITIONS** à valider.

- Plan : `conception/sablier_plan.png` (32 cartes).
- Cartes : `cartes/sablier_*.txt`, générées par `outils/construire_sablier.py`.
- Textes : `histoire/monde8_sablier.txt`.
- Cinématiques : `sablier_ruines`, `sablier_temps`, `sablier_barriere`, et quatre souvenirs en sépia, faits à partir des images de l'introduction : `flash_trois`, `flash_depart`, `flash_exclusion`, `flash_nox_enferme`, `flash_seth_enferme`.

## Le passé des personnages (éléments autorisés par DidiKaria le 14/12)

Tirés des fiches (Seth §4 et §7, Xavier §8 et §9, Nox §5), et seulement eux :
- **L'École de Magie** (veillée de l'oasis) : Angel, Seth et Nox, un groupe d'amis qui faisait les quatre cents coups ; Xavier dit ce qu'il pensait de chacun (Seth plaisantin au potentiel immense, Nox intelligent mais difficile à cerner, Angel parmi ses élèves les plus doués). Aucune anecdote précise n'est inventée.
- **Le départ d'Angel**, sans jamais revenir. **La raison n'est pas donnée** : « Pas ce soir. »
- **Le meurtre et le renvoi** (Salle du Jugement, raconté par Seth) : Nox tue un élève qui l'avait énervé ; Seth le défend ; l'école les renvoie tous les deux ; à force d'être appelé « le méchant », Seth l'est devenu. Xavier : « Je n'ai jamais cessé de croire que tu pouvais devenir quelqu'un de bien. »
- **Les emprisonnements** (Antichambre, raconté par Angel) : Angel a enfermé Nox dans la prison des âmes, puis Seth pour ses anciennes actions ; en prison, Seth a compris qu'il ne voulait plus être « ce type-là ». « Tu as bien fait. »

Restent cachés : la raison du départ d'Angel, la nature du lien Angel / Nox (« le reste, je ne le raconterai pas aujourd'hui »), l'âge de Nox, la malédiction d'Amanda, Marie, l'œil d'Angel, le démon supérieur, le mot de déverrouillage de Seth.

## L'histoire (proposition)

**Ammaré, la Cité des Heures**, mesurait le temps pour tout le désert grâce au Grand Sablier de son palais. Quand l'ancre y a été plantée, le temps s'est arrêté dans la ville : les habitants sont figés au milieu d'un geste, le sable reste suspendu dans l'air. Seuls ceux qui étaient hors des murs bougent encore : la caravane de **Zahra**, à l'oasis, et l'ermite **Sélim**.

1. **L'arrivée** (cinématique) : le sable immobile dans le ciel.
2. **L'oasis** : la veillée sur l'École de Magie et le départ d'Angel (2 souvenirs).
3. **La Porte des Heures** : Angel brise le premier **sceau du temps** (nouveau mini-jeu « Sceaux » : magie rouge ou orange selon l'anneau ; ses yeux suivent la règle des yeux).
4. **Trois quartiers à réveiller** : le Marché (1er sablier), les Artisans (2e, derrière la porte dont la clé est au fond des Galeries profondes), les Jardins (3e, quand Élina a soigné les deux palmiers). Chaque sablier qui repart réveille les habitants du quartier.
5. **Le Canal sec** : Noam apaise deux ombres détachées de leurs propriétaires ; le chemin du nord s'ouvre.
6. **La Salle du Jugement** : l'histoire de Seth.
7. **Le Palais du Sablier** (6 salles) : Vestibule, Salle du Sable (rochers), Galerie des Heures (mini-boss **le Colosse des Heures**, Clé du Sablier), Salle du Mécanisme (leviers, feux de Léo), Antichambre (l'histoire d'Angel), Cœur du Sablier (boss **l'Horloge noire**).
8. **La fin** : le temps repart ; au loin, la barrière d'ombre se déchire et le **château de Nox** apparaît. Elior : « Reste près de moi, demain. »

On y arrive par le cercle de la Lande (Bastion des Remparts), une fois la 7e ancre détruite. **Le château de Nox arrivera dans une prochaine version.**

## Les 32 zones

| N° | Zone | Contenu |
|---|---|---|
| 1 | Cercle des Dunes | Arrivée (cinématique) |
| 2 | Mer de dunes | — |
| 3 | Oasis | Veillée : l'École, le départ d'Angel |
| 4 | Tente de Zahra | Dattes dorées |
| 5 | Ermitage de Sélim | Devinette m1 ; le Grain d'éternité |
| 6 | Porte des Heures | 1er sceau |
| 7 | Grande Avenue | Habitants figés |
| 8 | Marché figé | 1er sablier |
| 9 | Maison du potier | — |
| 10 | Bains | Rocher et plaque |
| 11 | Quartier des Artisans | 2e sablier (Clé de l'horloger) |
| 12 | Atelier de l'horloger | Ozias ; devinette m3 |
| 13 | Jardins suspendus | Élina ; 3e sablier |
| 14 | Bibliothèque des Heures | Devinette m2 |
| 15 | Observatoire | Portail de Kaël |
| 16 | Canal sec | Noam apaise deux ombres |
| 17 | Place des Cadrans | Le chemin du palais |
| 18 | Quartier du Nord | Vers le puits |
| 19 | Maison du cadran | — |
| 20 | Cour des Échos | L'écho |
| 21 | Salle du Jugement | L'histoire de Seth |
| 22 | Arènes | Seth provoque le champion |
| 23 | Puits des Heures | Vers les galeries |
| 24 | Galeries de sable | — |
| 25 | Galeries profondes | Rocher et plaque ; Clé de l'horloger |
| 26 | Parvis du Palais | Le grand sceau |
| 27–32 | Le Palais | Vestibule, Sable, Galerie, Mécanisme, Antichambre, Cœur |

## L'histoire des élèves (v0.24, PROPOSITION)

- **Léo** (Salle du Mécanisme) : il a toujours eu du mal à maîtriser son feu (le pupitre brûlé le premier jour) ; Xavier lui fait remarquer qu'il a rallumé les feux de plusieurs mondes sans accident grave.
- **Élina** (Jardins suspendus) : enfant, elle n'a rien pu faire pour un ami blessé ; elle a décidé d'apprendre la magie pour ne plus jamais rester les mains vides.
- **Noam** (Canal sec) : son passé reste volontairement mystérieux (fiche) ; il ne dit qu'une chose : « Je sais ce que c'est d'être loin de l'endroit où on devrait être. » Rien n'est inventé sur son histoire.
