# Solutions des énigmes et secrets (prison des âmes) — PROPOSITIONS de Claude

> Ces énigmes et objets ne viennent pas des fiches : ce sont des propositions,
> à garder, modifier ou supprimer.

## Énigme des saisons (quartiers des gardiens)
Quatre dalles, une plaque au-dessus de chacune (de gauche à droite : Automne,
Printemps, Hiver, Été). Il faut marcher dessus dans l'ordre de l'année :
**Printemps → Été → Automne → Hiver**. L'armurerie s'ouvre (coffre : Éclat d'âme).

## Code de la réserve (archives)
Indice : la « Note d'un gardien » (coffre du dortoir, quartiers des gardiens).
Code : **1800** (l'heure où les cloches sonnent six coups le soir).
Se tape au stylet sur le clavier qui s'affiche sur l'écran tactile.

## Porte de 18h00 (cour de l'horloge) — l'énigme « diabolique »
Indices : la plaque près de la porte, l'horloge de la tour (aiguilles sur 6h),
un carnet des archives, un détenu du couloir.
La porte scellée ne s'ouvre que si **l'horloge de la console indique 18:00**
(pendant toute cette minute-là). Les cloches sonnent alors 6 coups, la porte
s'ouvre et mène au sanctuaire des cloches (coffre : **Cloche d'argent**).
Astuce de test : régler l'horloge de la console sur 17:59, attendre, puis
« Agir » devant la porte.

## Cloches de 18h00
Où que soit le joueur, quand l'horloge de la console passe à 18:00, les cloches
sonnent 6 coups (une fois par jour), comme un clocher d'église en France.

## Passages secrets (faux murs)
1. Parvis : mur du recoin à l'est (case 24,15) → coffre.
2. Hall : réduit au sud-est (case 20,14) → coffre.
3. Cour de l'horloge : mur du recoin au nord-ouest (case 3,6) → coffre.

## Coffres (8)
Parvis ×2 (labyrinthe de haies, recoin secret), Hall (réduit secret),
Quartiers ×2 (armurerie, note du gardien), Réserve des archives,
Cour (recoin secret), Sanctuaire (Cloche d'argent).

# Monde 3 — Cité des Reflets (v0.19, PROPOSITION)

## Rayons de lumière
- **Canaux** : tourner le miroir du quai sud (14,16) et le miroir du quai nord (14,6). Le rayon monte, passe par (18,6) et (18,3), traverse l'eau et touche l'œil de l'île. Un pont sort de l'eau. Le miroir (7,4) est une fausse piste.
- **Hall des Glaces** : la solution est (9,19) `/`, (9,12) `/`, (21,12) `/`, (21,8) `\`, (16,8) `\`. Il faut donc tourner (9,19), (21,12), (21,8) et (16,8). L'œil s'allume et la porte s'ouvre. Les miroirs (5,12) et (24,16) sont des fausses pistes.

## Devinettes (g1 à g6 ; 5 bonnes réponses donnent la Loupe d'argent)
- g1 (Bastien, auberge) : Une ombre.
- g2 (statue de la Grand-Place) : Ton reflet.
- g3 (livre de la bibliothèque) : 16.
- g4 (stèle des Jardins) : Ton ombre.
- g5 (stèle du Lac-Miroir) : 3 h.
- g6 (plaque de la Salle des Ombres) : La nuit.

# Monde 4 — Vallée des Sources (v0.20, PROPOSITION)

## Rochers et plaques (toutes vérifiées par le solveur de outils/construire_sources.py)
- **Grotte aux Fontaines** :
  - Rocher de gauche (8,12) : le pousser 2 fois vers le haut, puis 2 fois vers la gauche, jusqu'à la plaque (6,10).
  - Rocher de droite (16,12) : le pousser 2 fois vers le haut, puis 2 fois vers la droite, jusqu'à (18,10).
  - La porte s'ouvre.
- **Les Gorges** : un rocher sur chaque plaque, (9,12) et (20,14). Récompense : une Eau de source.
- **Salle des Bassins** : trois rochers sur les trois plaques du haut, (5,9), (14,9) et (23,9). Attention aux bassins gris qui gênent.
- **Salle des Écluses** : dans l'aile ouest, pousser le rocher (5,14) 4 fois vers le haut jusqu'à la plaque (5,10). L'écluse de l'aile est s'ouvre.

## Devinettes (h1 à h3 ; les 3 donnent le Coquillage chantant)
- h1 (Rosine, auberge) : L'eau.
- h2 (stèle du Lac des Saules) : Une rivière.
- h3 (plaque de la Salle des Écluses) : 9.

# Monde 5 — Forges de Basalte (v0.21, PROPOSITION)

## Rochers et plaques (vérifiées par le solveur)
- **Mines de Fer** (galerie ouest, après le roc) : pousser le rocher (4,13) vers le bas jusqu'à la plaque (4,18). La porte du nord (vers le Belvédère) s'ouvre.
- **Fumerolles** : un rocher sur chaque plaque, (8,12) et (20,12). La grille du foyer s'ouvre.
- **Salle des Soufflets** : trois rochers sur les plaques (4,9), (14,9) et (24,9).

## Devinettes (i1 à i3 ; les 3 donnent la Lanterne de mineur)
- i1 (Marcel, auberge) : Un clou.
- i2 (stèle du Lac de lave figé) : Une ombre.
- i3 (plaque de la Salle des Enclumes) : Le silence.

# Monde 6 — Plateau des Orages (v0.22, PROPOSITION)

## Circuits de foudre (déflecteurs à faire pivoter ; vérifiés par force brute dans outils/construire_orages.py)
- **Champs secs** (tour des Champs) : tourner les déflecteurs (10,12) et (10,5).
- **Canyon des Échos** (tour du Canyon) : tourner (2,10) et (17,10). Les déflecteurs (14,14) et (27,10) sont des leurres.
- **Mesa aux Vautours** (tour de la Mesa) : tourner (3,16). Le déflecteur (10,19) est un leurre.
- **Hall des Bobines** (porte de l'escalier) : tourner (9,19), (9,11), (21,11) et (21,8).
- **Salle des Engrenages** (aile est) : tourner (6,18) et (6,15).
- Quand les trois tours (Champs, Canyon, Mesa) sont allumées, retourner voir Ombeline : la porte du Chemin de la Tour s'ouvre.

## Sentinelles d'orage (Seth, mini-jeu « Esquive »)
- Changer de couloir avant que l'éclair tombe (le couloir visé s'éclaire en orange). Tenir 8 éclairs. À partir de 4, deux couloirs sont visés à la fois.
- Sentinelles : Champs secs (vers le Puits), Mesa (vers le haut), Champ des Paratonnerres (Tomas), Chemin de la Tour, Salle des Sentinelles (réduit).

## Devinettes (j1 à j3 ; les 3 donnent le Parapluie de Zélie)
- j1 (Hortense, auberge) : Le tonnerre.
- j2 (stèle du Puits sec) : Un trou.
- j3 (plaque de la Salle des Engrenages) : 12.

## Quête du seau
- Le Seau de cuivre est dans un coffre au fond du Puits sec (derrière la sentinelle des Champs secs). Le rapporter à Gédéon : Bouillon de pluie + Plume de vent.

# Monde 7 — Bastion des Remparts (v0.23, PROPOSITION)

## Bornes d'égide (Elior, mini-jeu « Bouclier »)
- Placer le bouclier dans le couloir où tombe le trait d'ombre (toucher le couloir, ou gauche/droite). Arrêter 8 traits ; un trait raté en retire un.
- Six bornes : Camp des Ombres, Brèche du Nord, Chemin de ronde est, Jardin des Remparts, Rempart du Sud, Cour de la Citadelle.
- Porte du Milieu : 3 bornes et les 2 feux de guet (chemin de ronde ouest, haut de la tour de guet). Pont-levis : 5 bornes et l'étendard hissé, puis parler à Ysolde. Porte du donjon : la 6e borne.

## Étendard
- Visiter l'atelier de Mabel, puis parler à la marchande de tissus (marché) : Drap rouge. Le Fil d'argent est dans l'aqueduc, derrière l'éboulis (Soren). Revenir chez Mabel : Elior coud l'étendard ; le hisser sur le grand mât de la Ville Haute.

## Rochers et leviers
- **Douves** : pousser le rocher (18,16) vers le bas jusqu'à la plaque (18,19) : la grille de l'aqueduc s'ouvre.
- **Hall des Boucliers** : pousser (6,11) vers le haut jusqu'à (6,8), et (19,14) vers le haut jusqu'à (19,8).
- **Salle des Herses** : leviers dans l'ordre 3, 1, 4, 2 (de gauche à droite).
- **Escalier des Guetteurs** : Kaël relie les deux portails, Léo allume les deux feux.

## Devinettes (k1 à k3 ; les 3 donnent le Ruban de Lise)
- k1 (tavernier) : Une promesse. — k2 (stèle des Archives) : L'ombre. — k3 (sergent, caserne) : Un mur.

# Monde 8 — Ruines du Sablier (v0.23, PROPOSITION)

## Sceaux du temps (Angel, mini-jeu « Sceaux »)
- Anneau rouge : magie démoniaque (bouton Rouge ou L). Anneau orange : magie angélique (bouton Orange ou R). 6 anneaux ; une erreur ou un retard en retire un.
- Sceaux : Porte des Heures, les trois sabliers (Marché, Artisans, Jardins), le grand sceau du palais.

## Sabliers et chemins
- **Artisans** : la porte de la cour s'ouvre avec la Clé de l'horloger, au fond des Galeries profondes (pousser le rocher (3,5) vers le bas sur la plaque (3,7)).
- **Jardins** : Élina soigne les deux palmiers : le rideau de sable tombe.
- **Canal sec** : Noam apaise les deux ombres : le chemin de la Cour des Échos s'ouvre.
- **Place des Cadrans** : les trois sabliers ouvrent le chemin du palais.
- **Bains** : pousser (9,10) vers le bas sur (9,12) : la réserve s'ouvre.
- **Salle du Sable** : pousser (5,12) vers le haut jusqu'à (5,9), et (20,13) vers le haut jusqu'à (20,9).
- **Salle du Mécanisme** : leviers dans l'ordre 2, 4, 1, 3 (de gauche à droite).

## Devinettes (m1 à m3 ; les 3 donnent le Grain d'éternité, sur l'étagère de Sélim)
- m1 (Sélim) : Le temps. — m2 (bibliothécaire, après le 3e sablier) : Un livre. — m3 (Ozias, après le 2e sablier) : Une horloge.

# Le château de Nox (v0.25, PROPOSITION)

- **Pointes** : attendre qu'elles soient baissées, puis passer.
- **Dalles fêlées** : il y a toujours un chemin sans fêlure (Salle des Dalles : la colonne du milieu ; Couloir des Trappes : les deux rangées du milieu ; Oubliettes : la colonne du milieu ; Pont suspendu : zigzaguer).
- **Cellier** : pousser (5,6) vers le haut jusqu'à (5,3), et (10,10) vers le bas jusqu'à (10,13).
- **Salle des Rochers (aile ouest)** : pousser (5,13) et (15,12) vers le bas sur les plaques.
- **Catacombes profondes** : pousser (6,14) et (19,13) vers le bas sur les plaques.
- **Leviers** (comptés de gauche à droite) : Salle des Leviers 4, 2, 1, 3 ; Crypte 1, 3, 4, 2 ; sommet de la tour sud 3, 4, 2, 1.
- **Porte des Ténèbres** : les 8 Éclats de la Porte (aile est), la Clé d'argent (Grande Forme, aile ouest), la Clé d'ombre (Écho de Nox, souterrains), la Clé du ciel (Chambre du Ciel, tours).

## Chapitre 2 — Laboratoire n° 1 (v0.26)
Les miroirs se tournent en les touchant (coordonnées : colonne, ligne).
- **Sas** : tourner le miroir (12,13).
- **Lasers I** : tourner les trois miroirs (9,13), (9,4) et (16,4).
- **Lasers II** : tourner (8,15), (8,9), (15,9) et (15,5) ; le miroir (12,12) ne sert à rien.
- **Lasers III** : d'abord rallumer le **générateur** (carte 13, au nord de l'atelier). Ensuite, tourner (7,17), (7,12), (16,12), (16,7) et (21,7) ; le miroir (11,15) ne sert à rien.
- **Énigme enregistrée** (Salle des cristaux) : « Plus on m'en retire, plus je grandis » → **Un trou**.

## Chapitre 2 — Laboratoire n° 2 (v0.27)
- **Sas inondé** : tourner la vanne au nord-ouest.
- **Salle des vannes** : la note dit 2413, mais « lue dans un miroir » : marcher sur les leviers **3, 1, 4, 2** (comptés de gauche à droite).
- **Miroirs d'eau I** : tourner (6,15), (6,5), (14,5) et (14,12).
- **Miroirs d'eau II** : tourner (16,3), (16,10), (5,10) et (5,14) ; le miroir (19,13) ne sert à rien.
- **Grand Bassin** : rallumer la pompe (carte 10), puis traverser par le fond.
- **Énigme enregistrée** : « ta main droite est ma main gauche » → **Ton reflet**.
- **Miroirs d'eau III** : tourner (2,9), (9,9), (9,5), (18,5), (18,14) et (22,14) ; le miroir (13,12) ne sert à rien.

## Chapitre 2 — Laboratoire n° 3 (v0.28)
- **Sas brûlant** : Elior relève l'égide (mini-jeu du bouclier) au pupitre.
- **Fonderie** : Léo allume les **trois foyers** pour rallumer le grand four. C'est obligatoire pour les Rayons ardents III.
- **Cristaux noirs** : Soren brise le cristal au milieu du mur.
- **Atelier des enclumes** : Seth attire l'automate qui bloque le passage (mini-jeu d'esquive).
- **Rayons ardents I** : tourner (12,3), (12,14) et (17,14) ; le miroir (6,12) ne sert à rien.
- **Rayons ardents II** : tourner (22,4), (14,4), (14,12) et (4,12) ; le miroir (19,10) ne sert à rien.
- **Énigme enregistrée** : « Plus je mange, plus je grandis ; si je bois, je meurs » → **Le feu**.
- **Rayons ardents III** (grand four allumé) : tourner (17,17), (17,10), (6,10) et (6,4) ; le miroir (10,14) ne sert à rien.

## Chapitre 2 — Laboratoire n° 4 (v0.29)
- **Sas des fosses** : Kaël relie les deux pierres de portail.
- **Hall des bobines** : la porte sud s'ouvre quand **Élina** a soigné la cuve (infirmerie, à l'ouest) **et** que **Noam** a apaisé l'ombre (salle à l'est).
- **Arcs I** : tourner (10,4), (16,4) et (16,12) ; le miroir (4,13) ne sert à rien.
- **Arcs II** : tourner (20,3), (20,13), (8,13) et (8,6) ; le miroir (4,15) ne sert à rien.
- **Énigme enregistrée** : « jamais vu, toujours entendu après l'éclair » → **Le tonnerre**.
- **Arcs III** : d'abord la **dynamo** (à l'ouest de la salle des bobines). Ensuite, tourner (2,12), (9,12), (9,6), (20,6) et (20,15) ; le miroir (15,10) ne sert à rien.
- **Grandes Fosses** : Kaël relie le portail de droite (vers l'île), puis celui de gauche (vers le nord).

## Chapitre 2 — Laboratoire n° 5 (v0.30)
- **Sas des heures** : leviers **2, 4, 1, 3** (comptés de gauche à droite), comme le dit la note.
- **Salle des sept serrures** : Léo allume le foyer, Élina soigne la cuve, Noam apaise l'ombre, Soren brise le cristal, Elior relève le bouclier au pupitre. Kaël relie les deux portails pour rejoindre l'alcôve derrière la fosse, où Seth attire l'automate. La porte sud s'ouvre quand les six serrures sont ouvertes.
- **Heures figées I** : tourner (12,3), (12,14) et (17,14) ; le miroir (6,12) ne sert à rien.
- **Heures figées II** : tourner (22,4), (14,4), (14,12) et (4,12) ; le miroir (18,9) ne sert à rien.
- **Dernière question** : « je passe sans jamais revenir… » → **Le temps**.
- **Heures figées III** : d'abord charger le **condensateur** (à l'est de la salle des sabliers). Ensuite, tourner (17,17), (17,10), (6,10) et (6,4) ; le miroir (10,14) ne sert à rien.

## Chapitre 2 — Dimension 1, l'Archipel Suspendu (v0.31)
- **Les quatre girouettes** (Îles basses, sous le Port des Vents) : **Soren** brise le rocher (Île du Rocher), **Léo** allume le fanal (Île du Fanal), **Élina** soigne la source (Île de la Source), **Kaël** relie les portails puis on examine la girouette (Île coupée). Les quatre ensemble déploient le **grand pont** du Port vers la Spirale.
- **Les trois courants** (Jardin des Courants, au nord des moulins) : **Elior** relève le bouclier au pupitre (Couloir des rafales), **Seth** attire l'oiseau d'ombre hors du nid (Volières), **Noam** apaise l'ombre perdue (Bosquet des ombres). Les trois ensemble ouvrent le pont de la **Porte du Nid**.

## Chapitre 2 — Dimension 2, la Forêt de Verre (v0.32)
- **Les trois mélodies.** Les leviers se comptent de gauche à droite, sous les arbres-cloches :
  - **Bois des Échos** : cloches Do, Mi, Sol, Si ; le chant dit « Sol, Do, Si, Mi » → leviers **3, 1, 4, 2** ;
  - **Chœur des arbres** : cloches La, Ré, Fa, Do ; le chant dit « Ré, Do, La, Fa » → leviers **2, 4, 1, 3** ;
  - **Cœur du bois** : cloches Mi, Sol, Si, Ré ; le chant dit « Ré, Mi, Si, Sol » → leviers **4, 1, 3, 2**.
- **Les épreuves.** Futaie lumineuse : Léo ressoude la cloche fendue (foyer). Mare de cristal : Élina soigne la source. Fourré coupé : Kaël relie les portails. Bosquet sombre : Noam apaise l'ombre. Racines profondes : Elior lève le bouclier. Nid d'échos : Seth attire l'écho.
- **Les prismes.** Il faut faire arriver le rayon doré sur le cristal :
  - **I** : tourner (10,14), (10,4) et (18,4) ; le miroir (6,6) ne sert à rien ;
  - **II** : tourner (13,3), (13,13) et (5,13) ; le miroir (17,10) ne sert à rien ;
  - **III** : tourner (3,12), (9,12), (9,5), (16,5) et (16,14) ; le miroir (12,9) ne sert à rien.
- **La porte de la Grande Clairière** s'ouvre quand les trois mélodies ont été rejouées.

## Chapitre 2 — Dimension 3, le Désert des Étoiles (v0.33)
- **Les constellations.** Il faut pousser chaque étoile tombée sur son socle :
  - **la Lyre** : pousser l'étoile (8,6) vers le haut, l'étoile (12,9) vers le bas, l'étoile (16,6) vers la droite ;
  - **le Chariot** : l'étoile (7,8) vers la gauche, (12,6) vers le haut, (17,10) vers le bas ;
  - **la Couronne** : l'étoile (9,9) vers le bas, (14,7) vers la droite, (12,12) vers la gauche.
  - L'Observatoire s'ouvre quand les trois constellations brillent.
- **Les tracés.** Les dalles se comptent de gauche à droite :
  - **Tracé de la Lyre** : éclats 2, 4, 1, 3 ; règle « de la plus brillante à la plus pâle » → dalles **2, 4, 1, 3** ;
  - **Tracé de la Couronne** : éclats 1, 3, 4, 2 ; règle « de la plus pâle à la plus brillante » → dalles **1, 4, 2, 3**.
- **Les épreuves.**
  - Bassin de minuit : Élina soigne l'eau.
  - Cratère : Soren brise le rocher.
  - Colline des fanaux : Léo allume le fanal.
  - Abîme étoilé : Kaël relie les portails.
  - Nuit noire : Noam apaise l'ombre.
  - Pluie d'étoiles : Elior lève le bouclier.
  - Gorge d'éclipse : Seth attire le gardien d'ombre.

## Chapitre 2 — Dimension 4, le Pays Géant (v0.34)
- **Tiroir à sucre** : pousser le sucre (8,6) vers le haut, (12,9) vers la droite, (16,12) vers le bas.
- **Coffre à jouets** : les dés montrent 5, 2, 6, 1 ; « du plus petit au plus grand » → leviers **4, 2, 1, 3**.
- **Piano** : les touches sont Ré, Mi, Fa, Sol ; la partition dit « Fa, Ré, Sol, Mi » → leviers **3, 1, 4, 2**.
- La **porte de la chambre** s'ouvre quand le sucre est rangé, le coffre ouvert et la berceuse jouée.
- **Épreuves.**
  - Dessus de la table : Léo allume la bougie.
  - Sucrier : Soren brise le bloc.
  - Théière : Élina la remplit.
  - Cheminée : Kaël relie les portails.
  - Première marche : Noam apaise l'ombre.
  - Rampe : Elior lève le bouclier.
  - Couloir : Seth attire l'araignée.
- **Étagère haute** : le combat contre Chaos s'arrête tout seul après quelques tours. Il ouvre l'escalier.

## Chapitre 2 — Dimension 5, le Seuil Blanc (v0.35)
- **Pont des fragments I** : pousser le fragment (8,6) vers le haut, (14,9) vers la droite, (11,12) vers le bas.
- **Pont des fragments II** : pousser le fragment (15,6) vers le haut, (9,9) vers la gauche, (12,12) vers le bas.
- **Grande Stèle** : les leviers sont étiquetés Forêt (1), Géant (2), Archipel (3), Désert (4) ; l'ordre du voyage est Archipel, Forêt, Désert, Géant → leviers **3, 1, 4, 2**.
- **Porte du Royaume ancien** : elle reste fermée ; le chemin de lumière à côté s'ouvre quand les deux ponts sont reconstruits et la Stèle résolue (examiner la porte).
- **Épreuves.**
  - Salle des éclats : Soren brise le cristal.
  - Lampes éteintes : Léo rallume la lampe.
  - Source blanche : Élina ranime la source.
  - Abîme blanc : Kaël relie les portails.
  - Ombre dans le blanc : Noam apaise l'ombre.
  - Tempête violette : Elior lève le bouclier.
  - Gardiens corrompus : Seth attire le gardien.
- **Cercle** : le combat contre Chaos s'arrête tout seul après quelques tours. **Cœur de l'Emprise** : le boss (1300 PV).

## Chapitre 3 — Monde 1, les Abysses de Corail (v0.36)
- **Cale de la Grande Épave** : pousser la perle (8,6) vers le haut, (14,9) vers la droite, (11,12) vers le bas.
- **Jardin des perles** : pousser la perle (15,6) vers le haut, (9,9) vers la gauche, (12,12) vers le bas.
- **Salle des échos** : conques moyenne (1), énorme (2), minuscule (3), grande (4) ; de la plus grave (la plus grande) à la plus aiguë → leviers **2, 4, 1, 3**.
- **Porte du temple** : elle s'ouvre (examiner la porte) quand les deux jeux de perles sont rangés et que les conques ont chanté.
- **Épreuves.**
  - Grotte aux méduses : Léo rallume la méduse (facultatif).
  - Bassin des soins : Élina soigne le bassin (facultatif).
  - Courants : Kaël relie les portails.
  - Arche de nacre : Soren brise le corail.
  - Ombres du récif : Noam apaise l'ombre.
  - Tourbillon : Elior lève le bouclier.
  - Sentinelles de corail : Seth attire la sentinelle.
- **Antichambre** : mini-boss le Crabe noir. **Cœur de la Perle** : boss la Murène d'ombre (1400 PV).

## Chapitre 3 — Monde 2, Glacebrume (v0.37)
Les blocs de glace glissent jusqu'à un obstacle et s'arrêtent sur leur marque.
- **Glissades I.**
  - Bloc (12,6) : le pousser vers la gauche (il bute sur le rocher), puis vers le bas.
  - Bloc (7,12) : vers la droite (il bute sur le rocher), puis vers le haut.
  - Bloc (15,10) : vers la gauche (il s'arrête sur la marque, devant le rocher).
- **Glissades II.**
  - Bloc (8,5) : vers la droite, puis vers le bas.
  - Bloc (12,12) : vers la gauche, puis vers le haut.
  - Bloc (11,8) : vers le haut.
- **Observatoire** : totems rose (1), bleu (2), violet (3), vert (4) ; l'aurore va vert → bleu → violet → rose → leviers **4, 2, 3, 1**.
- **Porte du Glacier** : l'examiner quand les deux Glissades et l'aurore sont faites.
- **Épreuves.**
  - Grotte de givre : Léo rallume la lanterne (facultatif).
  - Source chaude : Élina dégèle la source (facultatif).
  - Crevasses : Kaël relie les portails.
  - Arche de givre : Soren brise la glace violette.
  - Ombres dans la neige : Noam apaise l'ombre.
  - Blizzard : Elior lève le bouclier.
  - Sentinelles de glace : Seth attire la sentinelle.
- **Antichambre** : mini-boss le Loup noir. **Cœur du Glacier** : boss le Colosse de givre (1550 PV).

## Chapitre 3 — Monde 3, Rouages (v0.38)
- **Entrepôt I** : pousser la caisse (8,6) vers le haut, (14,9) vers la droite, (11,12) vers le bas.
- **Entrepôt II** : pousser la caisse (15,6) vers le haut, (9,9) vers la gauche, (12,12) vers le bas.
- **Salle des cadrans** : cadrans 18 h (1), 6 h (2), 12 h (3), 9 h (4) ; de l'aube au soir → leviers **2, 4, 3, 1**.
- **Porte de la Grande Horloge** : l'examiner quand les deux entrepôts et les cadrans sont faits.
- **Épreuves.**
  - Fourneaux éteints : Léo rallume le fourneau (facultatif).
  - Fontaine d'huile : Élina ranime la fontaine (facultatif).
  - Ascenseurs : Kaël relie les portails.
  - Presse : Soren brise le métal violet.
  - Ombres des rouages : Noam apaise l'ombre.
  - Tempête de vapeur : Elior lève le bouclier.
  - Sentinelles de cuivre : Seth attire la sentinelle.
- **Antichambre** : mini-boss l'Automate noir. **Cœur de l'Horloge** : boss le Mécanisme d'ombre (1650 PV).

## Chapitre 3 — Monde 4, le Marais des Lucioles (v0.39)
- **Troncs flottants I** : pousser le tronc (8,6) vers le haut, (14,9) vers la droite, (11,12) vers le bas.
- **Troncs flottants II** : pousser le tronc (15,6) vers le haut, (9,9) vers la gauche, (12,12) vers le bas.
- **Cercle des lanternes** : lanternes lune (1), soleil (2), luciole (3), étoile (4) ; de la plus petite lumière à la plus grande → leviers **3, 4, 1, 2**.
- **Racines de l'Arbre-Lanterne** : les examiner quand les deux bassins de troncs et le Cercle des lanternes sont faits.
- **Épreuves.**
  - Grotte aux lanternes : Léo rallume la lanterne (facultatif).
  - Source claire : Élina ranime la source (facultatif).
  - Eaux noires : Kaël relie les portails.
  - Racines tordues : Soren brise la racine violette.
  - Ombres du marais : Noam apaise l'ombre.
  - Brume épaisse : Elior lève le bouclier.
  - Sentinelles de jonc : Seth attire la sentinelle.
- **Creux de l'Arbre** : mini-boss le Crapaud noir. **Cœur de l'Arbre** : boss le Feu-follet d'ombre (1750 PV).

## Chapitre 3 — Monde 5, la Jungle des Titans (v0.40)
- **Blocs du Titan I** : pousser le bloc (8,6) vers le haut, (14,9) vers la droite, (11,12) vers le bas.
- **Blocs du Titan II** : pousser le bloc (15,6) vers le haut, (9,9) vers la gauche, (12,12) vers le bas.
- **Fresque des saisons** : fresques automne (1), été (2), hiver (3), printemps (4) ; l'année du Titan va printemps → été → automne → hiver → leviers **4, 2, 1, 3**.
- **Porte du Grand Titan** : l'examiner quand les deux salles de blocs et la fresque sont faites.
- **Épreuves.**
  - Grotte aux torches : Léo rallume la torche (facultatif).
  - Source de vie : Élina ranime la source (facultatif).
  - Grande Cascade : Kaël relie les portails.
  - Racines géantes : Soren brise la racine violette.
  - Ombres de la jungle : Noam apaise l'ombre.
  - Orage tropical : Elior lève le bouclier.
  - Sentinelles de pierre : Seth attire la sentinelle.
- **Gorge du Titan** : mini-boss la Panthère noire. **Cœur du Titan** : boss le Titan d'ombre (1850 PV).

## Chapitre 3 — Monde 6, les Canyons Rouges (v0.41)
- **Couloirs de vent I** : prendre le vent vers l'ouest, le nord, l'est, puis le couloir qui va vers la cloche.
- **Couloirs de vent II** : aller deux fois vers l'est, descendre au sud jusqu'à la girouette « ouest », remonter au nord, puis aller vers l'ouest jusqu'à la cloche. L'autre girouette remet le vent vers l'est.
- **Champ des cerfs-volants** : bleu (1), rouge (2), jaune (3), vert (4) → rouge, vert, bleu, jaune = leviers **2, 4, 1, 3**.
- **Porte de la Flûte** : l'examiner quand les deux cloches ont sonné et que les cerfs-volants volent.
- **Épreuves.**
  - Grotte aux braises : Léo (facultatif).
  - Oasis cachée : Élina (facultatif).
  - Grande Arche : Soren.
  - Falaises jumelles : Kaël (portails).
  - Ombres du ravin : Noam.
  - Tempête de sable : Elior.
  - Sentinelles du vent : Seth.
- **Antichambre de la Flûte** : mini-boss le Vautour noir (960 PV). **Cœur de la Flûte** : boss le Cyclone d'ombre (1950 PV).

> v0.42 : beaucoup de cartes ont changé de forme (`outils/sculpter.py`), mais les énigmes, les objets et leurs places n'ont pas bougé : les solutions ci-dessus restent valables.

## Chapitre 3 — la Geôle d'Obsidienne (v0.43)
- **Salles à yeux** : regarder un tour complet avant de partir ; chaque œil clignote juste avant de tourner. L'entrée est toujours sûre.
- **Blocs** (coordonnées depuis le coin en haut à gauche, en partant de 0) :
  - **Quartier des Marées — L'Écluse** : bloc (10,9) haut ×5, puis bloc (10,4) gauche ×1, puis bloc (12,9) bas ×1, puis bloc (12,10) gauche ×7, puis bloc (9,4) gauche ×3.
  - **Quartier des Marées — La Cale** : bloc (4,9) droite ×1, puis bloc (5,11) haut ×1, puis bloc (5,10) droite ×6, puis bloc (13,7) gauche ×4.
  - **Quartier des Racines — Le Nœud** : bloc (10,6) gauche ×1, puis bloc (10,5) bas ×1, puis bloc (9,6) haut ×1, puis bloc (10,6) droite ×1, puis bloc (8,11) haut ×3, puis bloc (8,8) gauche ×1, puis bloc (11,6) droite ×2.
  - **La Tour — les Blocs du guet** : bloc (8,8) bas ×1, puis bloc (17,11) haut ×1, puis bloc (8,9) bas ×1, puis bloc (15,6) haut ×2, puis bloc (15,4) gauche ×2, puis bloc (17,10) gauche ×3.
- **Dalles** : Rouages — Les Quatre Dalles **2, 4, 1, 3** (poisson, soleil, lune, étoile) ; Rouages — La Salle des mots **2, 1, 4, 3** (graine, arbre, fleur, feuille morte) ; Lueurs — La Salle des signes **2, 1, 3, 4** (clé, chaîne, porte, fenêtre) ; Tour — l'Énigme du prisonnier **3, 2, 4, 1** (œil, oreille, main, bouche).
- **Épreuves** : Élina (Marées), Elior (Givre et tour), Seth (Rouages), Léo et Noam (Lueurs), Soren et Kaël (Racines), Noam (Vent).
- **Sceaux** : battre le gardien suffit. Au sixième, revenir dans le hall : la grille de la tour s'ouvre.
- **Le sort interdit** : toucher les mots du dernier au premier. Une erreur fait seulement recommencer la phrase.

## Chapitre 4 — Monde 1 : les Moissons d'Or (v0.44)
- **Faucille** : parler à Gerbaude, au nord de Gerbeval.
- **Champs d'un seul passage** (la première direction fait entrer dans le blé) :
  - **Premier Champ** : droite ×1, haut ×1, droite ×1, bas ×1, droite ×1, haut ×1, droite ×2, bas ×3, gauche ×1, haut ×1, gauche ×1, bas ×1, gauche ×2, haut ×1.
  - **Second Champ** : droite ×1, haut ×2, droite ×2, bas ×1, gauche ×1, bas ×2, droite ×1, bas ×1, gauche ×2, bas ×1, droite ×3, haut ×4, droite ×1, haut ×1, droite ×2, bas ×2, gauche ×2, bas ×2, droite ×1, bas ×1, droite ×1, haut ×1.
  - **Champ de la butte** : bas ×2, gauche ×2, haut ×1, gauche ×1, bas ×5, droite ×1, haut ×2, droite ×1, haut ×1, droite ×2, haut ×1, droite ×1, haut ×1, droite ×1, bas ×5, gauche ×1, haut ×2, gauche ×2, bas ×2.
- **Épouvantails** (coordonnées depuis le coin en haut à gauche, en partant de 0) :
  - **Champ des épouvantails** : bloc (9,8) haut ×3, puis bloc (11,6) bas ×3, puis bloc (13,7) haut ×2, puis bloc (11,9) droite ×1, puis bloc (13,5) droite ×1.
  - **Réserve du Grand Moulin** : bloc (9,9) droite ×4, puis bloc (8,6) bas ×2, puis bloc (11,7) droite ×1, puis bloc (12,7) haut ×1.
- **Épreuves** : Soren (pont), Noam (ruches), Léo (vignes), Kaël (potager), Elior (corneilles), Angel (les meules) ; facultatives : Élina (abreuvoir), Seth (clairière). Les trois moulins : souffler dans le micro ou frotter au stylet.
- **Porte du Grand Moulin** : examiner la stèle quand les trois champs sont fauchés et que les trois moulins tournent.

## Chapitre 4 — Monde 2 : la Cité des Masques (v0.45)
- **Les trois invitations** : l'auberge (l'intrus est **le Cerf**), la scène du théâtre (battre le Souffleur), le clocher.
- **Vestiaires** (chaque mot = passer dans la pièce voisine, ou prendre un masque) :
  - **Le Vestiaire des quais** : haut, droite, masque lune, gauche, bas, gauche, haut ×2, droite.
  - **Le Théâtre, les loges** : masque lune, haut ×2, droite, masque soleil, bas, droite, bas, masque renard, haut ×2, droite.
  - **Le Palais, le grand vestiaire** : haut, masque renard, haut, gauche, bas ×2, masque soleil, droite, haut, droite ×2, haut ×2, gauche.
- **Cloches** : moyenne, fêlée, grande, petite = dalles **2, 4, 3, 1**.
- **Portraits** : **le Soleil**.
- **Salle des pas** : Vent, Rose, Flamme, Cygne = dalles **4, 1, 3, 2**.
- **Épreuves** : Kaël (toits), Noam (jardin), Seth (ruelles sombres), Elior (quai de la brume), Soren (passerelle) ; facultative : Élina (fontaine).

## Chapitre 4 — Monde 3 : la Grande Bibliothèque (v0.46)
- **Carte de lecteur** : parler à Octavie, à l'est du hall. **Aiguille** : battre le Relieur (scriptorium, puis est).
- **Le Commandant** : mal de mer, thé et sieste, tempête, rien ne bouge, fauteuil.
- **Le Géant** : clés perdues, il soulève tout, l'armoire tombe, « ta poche ? », il rit.
- **Le Bonhomme de neige** : on le fait, il pose sa question, comment lui montrer, la cave, juillet.
- **Le livre vide** : **l'Or** (Rouge, Or, Vert, Bleu).
- **Encres** : noire, verte, bleue, rouge = dalles **2, 4, 1, 3**.
- **La grande porte** : les trois mots, l'aiguille et la dernière goutte d'encre (au fond de la réserve).
- **Épreuves** : Élina (page du milieu du Commandant), Soren (Géant), Léo (Bonhomme de neige), Seth (galerie), Noam (puits), Kaël (passerelle) ; facultative : Élina (jardin).

## Chapitre 4 — Monde 4 : Profonde-Veine (v0.47)
- **Jeton** : parler à Dame Hourque (place, ouest, puis nord).
- **Gares** : les leviers sont donnés par leur position (colonne, ligne) :
  - **Gare basse** : wagonnet, levier (5, 8), wagonnet ×2, levier (23, 8), wagonnet ×2.
  - **Gare de triage** : wagonnet, levier (3, 5), wagonnet ×2, levier (26, 16), wagonnet ×2, levier (3, 16), wagonnet ×2.
  - **Gare profonde** : levier (13, 20), wagonnet, levier (3, 18), wagonnet ×2, levier (28, 18), wagonnet ×2, levier (3, 7), wagonnet ×2, levier (3, 18), wagonnet ×2.
- **Canaris** : le faux est **le gris**.
- **Grandes lampes** : Cristaux, Fonderie (elle ouvre le quai de l'est au triage), Veine d'or.
- **Épreuves** : Soren (étais), Elior (Vieille Ville), Kaël (Puits du Vertige).

## Chapitre 4 — Monde 5 : les Monts des Bambous (v0.48)
- **Lanterne de papier** : parler à Maître Filigrane (ouest du village) ; le sentier du nord s'ouvre.
- **Pont du dormeur** : aller voir le panda, puis demander des pousses tièdes à Dame Théière (est du village).
- **Pavillons** : une solution possible, les lanternes sont données par leur position (colonne, ligne).
  - Le Pavillon de la Source (flamme : 17 pas) : foyer (21, 13) ; (21, 3) depuis le foyer, 10 pas ; (4, 5) depuis (21, 3), 14 pas ; (17, 8) depuis (4, 5), 10 pas
  - Le Pavillon de la Roche (flamme : 16 pas) : foyer (9, 16) ; (17, 10) depuis le foyer, 12 pas ; (20, 6) depuis (17, 10), 2 pas ; (6, 5) depuis (17, 10), 13 pas ; (9, 9) depuis (6, 5), 5 pas
  - Le Pavillon de l'Ombre (flamme : 15 pas) : foyer (19, 16) ; (24, 9) depuis le foyer, 10 pas ; (16, 6) depuis (24, 9), 9 pas ; (4, 11) depuis (16, 6), 12 pas ; (5, 4) depuis (4, 11), 2 pas
  - Le Pavillon du Feu (flamme : 15 pas) : foyer (13, 15) ; (3, 16) depuis le foyer, 9 pas ; (6, 11) depuis (3, 16), 6 pas ; (6, 4) depuis (6, 11), 11 pas ; (17, 7) depuis (6, 4), 9 pas ; (26, 13) depuis le foyer, 12 pas
  - Le Pavillon du Seuil (flamme : 14 pas) : foyer (20, 17) ; (22, 12) depuis le foyer, 11 pas ; (22, 5) depuis (22, 12), 2 pas ; (3, 5) depuis (22, 12), 10 pas ; (9, 13) depuis (3, 5), 9 pas ; (3, 15) depuis (9, 13), 10 pas ; (11, 4) depuis (22, 5), 10 pas
- **Clairière des trente jours** : le **vingt-neuvième**.
- **Moulin à papier** (facultatif) : récolter, tremper, battre, puiser, sécher.
- **Épreuves** : Soren (Terrasses hautes), Noam (Cascade blanche), Chaos (Grotte sèche), Kaël (Pont coupé).

## Chapitre 4 — Monde 6 : le Vallon des Échos (v0.49)
- **Chaussons de feutre** : parler à Dame Bémol (ouest du village) ; le chemin du nord s'ouvre.
- **Cornes** : une solution possible ; les pierres sont données par leur position (colonne, ligne), les cloches de 1 (la plus grande) à 6.
  - La Corne de l'Est : pierres jaune (10, 3), jaune (10, 9), rouge (10, 15), jaune (10, 9), rouge (10, 15) ; mélodie 1-3-4
  - La Corne du Sud : pierres jaune (10, 15), jaune (10, 9), rouge (4, 3), jaune (4, 9), jaune (10, 9) ; mélodie 3-4-6-5
  - La Corne de l'Ouest : pierres bleue (10, 9), rouge (16, 9), bleue (22, 9), jaune (22, 15), rouge (16, 9) ; mélodie 6-4-5-3-1
  - La Corne du Nord : pierres bleue (10, 15), rouge (22, 15), bleue (16, 15), jaune (4, 15), bleue (16, 15), rouge (22, 15) ; mélodie 1-4-3-5-2-6
- **Les Quatre Tuyaux** : le deuxième plus grave est celui du **renard**.
- **La Grande Conque** : l'air de l'École, 1-3-4-3-4-6.
- **Épreuves** : Élina (Lac tambour), Léo (Défilé des murmures), Elior (Terrasse des vents).

## Chapitre 4 — Monde 7 : le Royaume des Ronces (v0.50)
- **Sachets de menthe** : parler à Nourrice Aubépine (ouest du village) ; l'Allée royale s'ouvre.
- **Rosiers** : une solution possible ; les roses sont données par leur position (colonne, ligne).
  - Le Rosier de l'Est : roses rouge sur pot jaune (4, 9), jaune sur pot rouge (10, 3), rouge sur pot jaune (16, 9)
  - Le Rosier du Midi : roses jaune sur pot bleu (10, 15), bleue sur pot rouge (16, 9), rouge sur pot jaune (16, 3)
  - Le Rosier du Couchant : roses jaune sur pot bleu (10, 15), bleue sur pot jaune (4, 9), rouge sur pot jaune (4, 3), jaune sur pot bleu (10, 9), bleue sur pot rouge (16, 3)
  - Le Rosier de la Nuit : roses jaune sur pot bleu (10, 15), bleue sur pot jaune (4, 15), jaune sur pot bleu (16, 9), rouge sur pot bleu (16, 3)
- **La Cour des statues** : il en reste **cinq**.
- **L'Antichambre** (la tapisserie) : la reine aimait son peuple ; la lumière vira au violet ; elle ferma le palais ; les ronces fermèrent le reste ; elle s'endormit.
- **Épreuves** : Soren (Labyrinthe), Noam (Salle de bal), Seth (Galerie des portraits), Léo (Jardin d'hiver).

## Chapitre 4 — Monde 8 : le Champ des Lames (v0.51)
- **La leçon** : parler à la Générale Ortie (nord du camp) ; la route du nord s'ouvre.
- **Les plaines** : les côtés par où sortir, dans l'ordre.
  - La Plaine de l'Est : nord, est, est, nord
  - La Plaine de l'Ouest : sud, est, nord, sud, est
  - La Plaine du Nord : est, ouest, sud, nord, ouest, sud
  - La Plaine du Soir : nord, sud, nord, ouest, est, est, est
- **La Tour de guet** : **nord, puis est**.
- **La Table de la trêve** : deux armées se battaient ; le tambour s'arrêta ; une alouette chanta ; chacun planta son épée ; personne ne revint la chercher.
- **Épreuves** : Elior (Tranchées), Soren (Pont des Boucliers), Élina (Champ de coquelicots), Seth (Colline des tambours ; il faut y passer avant la Plaine du Nord).

## Chapitre 4 — La Forge des Étoiles, la montée (v0.52)
- **Constellations** : une solution possible ; les étoiles sont données par leur position sur l'écran du bas (de gauche à droite, de haut en bas).
  - La Cabane : 170,92 → 170,140 → 86,140 → 86,92 → 170,92 → 128,50 → 86,92
  - La Lanterne : 128,40 → 92,68 → 164,68 → 164,120 → 92,120 → 92,68 → 128,94 → 92,120 → 128,150 → 164,120 → 128,94 → 164,68 → 128,40
  - Le Cerf-volant : 120,38 → 78,74 → 120,116 → 162,74 → 120,38 → 120,74 → 120,116 → 142,134 → 182,126 → 176,152 → 142,134
  - La Clé : 140,88 → 172,88 → 212,88 → 192,122 → 172,88 → 172,122 → 140,122 → 140,88 → 104,88 → 88,58 → 58,58 → 42,88 → 58,118 → 88,118 → 88,58 → 42,88 → 88,118 → 104,88
  - Le Grand Livre : 128,146 → 54,130 → 54,88 → 54,46 → 128,62 → 202,46 → 202,88 → 202,130 → 128,146 → 128,104 → 128,62 → 54,88 → 128,104 → 202,88 → 128,62
  - L'Épée : 140,108 → 104,92 → 86,56 → 62,92 → 40,80 → 40,104 → 62,92 → 86,128 → 104,92 → 140,76 → 172,92 → 140,108 → 222,92 → 196,70 → 140,76
- **Les Archives du ciel** : la plus vieille est la **troisième**.
- **Le Vestibule** : un métal tomba ; on en forgea une épée ; elle servit une fois ; on la brisa ; on la cacha dans huit mondes.
- **Épreuves** : Léo (Jardin des comètes), Noam (Mer de nuages), Soren (Grand Cratère), Seth (Face claire), Elior (Champ de météores), Élina (Nid de la comète, facultatif).

## Chapitre 4 — La Forge des Étoiles, deuxième moitié (v0.53)
- **Au début** : parler à la Forgeronne, puis frapper le clou sur l'enclume juste à côté.
- **Vannes** : une solution possible ; les vannes sont données par leur position (colonne, ligne).
  - Les Conduits : jaune (4, 15), rouge (22, 3), jaune (22, 15), jaune (4, 15)
  - Le Siphon : bleue (10, 15), jaune (16, 9), rouge (22, 9), jaune (22, 15), bleue (10, 15), jaune (22, 15)
  - La Chambre des pistons : jaune (10, 9), bleue (4, 3), jaune (10, 9), rouge (22, 9), jaune (16, 15)
- **L'air** : après le Grand Soufflet, toucher la grande tuyère. **L'eau** : toucher la Source de l'aube. **Le marteau** : le frapper après l'Enclume fâchée.
- **Épreuves** : Léo (Grandes Soupapes), Noam (Bassins), Élina (Grotte de la rosée), Soren (Salle des enclumes), Seth (Passerelle haute), Elior (Couronne de feu).

## Chapitre 5 — La Cité des Balances (v0.54)
- **Commencer le chapitre** : parler à Karia dans le hall de la maison d'Angel.
- **Au début** : aller au Cabinet de Karia (ouest de la place) pour ouvrir le passage de l'auberge.
- **La tarte** : phrase 3 (« Le soleil l'éclairait en plein visage ») + « Plan du quartier ».
- **Le formulaire du greffe** : le vert.
- **Le Quai des Poids** : Soren brise le bloc. L'Entrepôt n'est pas obligatoire, mais il aide à comprendre le procès.
- **Le poids volé** : phrase 4 (« d'une seule main ») + « Plaque du socle ».
- **Haute Chambre** : il faut d'abord prendre les robes au Vestiaire (ouest de la Salle des Pas perdus).
- **Dame Solange, 1** : phrase 2 (le grand miroir) + « Facture du miroitier ». **Dame Solange, 2** : phrase 4 (« Je n'ai rien oublié ») + « Lettres sans réponse ».

## Chapitre 5 — La Prison des âmes (v0.55)
- **La directrice** : phrase 3 (« Personne n'est jamais sorti ») + « Ordre de libération ».
- **La lanterne** : Quartier des petites peines, puis Atelier des lampes. Réponse : six.
- **Les rondes**, pièce par pièce, depuis l'entrée du sud (LANTERNE : changer d'époque) :
  - Ronde 1 : est, est, LANTERNE, nord, nord, LANTERNE, ouest, sud, ouest, ouest, nord, LANTERNE, est
  - Ronde 2 : nord, est, LANTERNE, sud, est, LANTERNE, nord, LANTERNE, nord, LANTERNE, ouest, ouest
  - Ronde 3 : LANTERNE, est, nord, LANTERNE, ouest, LANTERNE, ouest, LANTERNE, nord, LANTERNE, est
- **Le gardien** : il faut d'abord le Dessin de Clavette (Bourg des gardiens). Phrase 3 (la clé et la serrure) + « Plan de la cellule ».
- **Le Vestibule** : allumer la lanterne et parler à Xavier.
- **La voix dans la cellule** : il faut les Pages arrachées (Bibliothèque des peines, au nord, avec la lanterne). Phrase 3 (la fenêtre) + « Règlement ».

## Chapitre 5 — Le Quartier des Ombres volées (v0.56)
- **Au début** : parler à Nuitée (Ruelle des volets, au nord) pour ouvrir la Cour du cadran.
- **L'allumeur Hélio** : phrase 3 (« Il a dû se baisser ») + « Enseigne d'Hélio ».
- **Les jumelles**, depuis l'entrée du sud (le nombre de pas, puis le sens) :
  - Salle 1 : 10 haut, 1 droite, 1 haut, 1 gauche, 2 haut
  - Salle 2 : 6 haut, 1 droite, 7 haut, 1 droite, 1 haut, 1 gauche, 1 haut, 4 gauche
  - Salle 3 : 1 haut, 1 gauche, 4 haut, 1 droite, 6 haut, 1 droite, 1 haut, 4 gauche, 2 bas, 1 droite, 5 haut, 1 gauche, 1 haut
- **L'ombre de Lazare** : phrase 3 (« pour que je ne revienne plus ») + « Cahier de Lazare ».
- **La Lampe de midi** : toucher la roue et choisir « L'éteindre ». Puis la rue noyée, à l'ouest, et le puits.

## Chapitre 5 — La Maison des Songes (v0.57)
- **Entrer dans le rêve** : le Marchand de sable (Sablerie, après le Jardin des moutons), puis la Chambre de Chaos.
- **La porte du nord du Couloir** : toucher la lumière du Jardin des clochettes, à l'est.
- **Les rêves** : aller sur le coussin, « Se rendormir », attendre que celui d'avant y soit revenu, puis passer.
  - Rêve 1 : le rouge, puis la sortie.
  - Rêve 2 : le rouge ; le bleu ; puis la sortie. (Le jaune ne sert à rien.)
  - Rêve 3 : le jaune ; le rouge ; le bleu ; puis la sortie.
- **Chaos, dans le tribunal** : phrase 3 (« Je ne lui ai jamais résisté ») + « Mots dans le sable ».
- **La Voix** : phrase 3 (« Il n'a jamais rien su garder intact ») + « Cerf-volant ».

## Chapitre 5 — L'École de Magie, autrefois (v0.58)
- **La clé de l'aile Nord** : le bureau de Xavier, dans la classe d'aujourd'hui. **Le carnet** : sous le matelas de la chambre 12.
- **Le premier cours** : « Ils brillent » ; « On ne le sait jamais » ; « Je sors ». **L'histoire** : « On n'y croit plus ». (Une erreur ne bloque rien.)
- **L'automate des cloches** : rejouer 5, 3, 1, 6 (il les joue d'abord).
- **Les amis séparés** : les pièces sont nommées par rangée (A en haut, B, C en bas) et par colonne (1 à 4).
  - Passage des balais : Seth B2 ; Angel C3-C4-B4 ; Seth A2 ; Nox B2-A2 ; Angel C4-C3-C2-B2 ; Nox A3-A4-B4 ; Angel A2 ; Nox A4-A3-A2
    (dalles : rouge=B4)
  - Cloître en ruine : Seth B2-B1 ; Angel C3-C4-B4 ; Nox C3-C4-B4 ; Seth B2-B3 ; Angel A4 ; Nox A4 ; Seth B2-B1 ; Angel A3-A2 ; Nox A3-A2 ; Seth B2-A2
    (dalles : rouge=B1 jaune=B3)
  - Anciennes Caves : Nox B2 ; Seth C3-C4-B4-A4 ; Angel C3-B3 ; Seth B4-C4-C3 ; Angel B4-A4 ; Seth B3-A3-A2-B2-B1-A1 ; Angel B4-B3-B2 ; Seth B1-B2 ; Angel A2-A1 ; Nox A2 ; Seth B3-A3-A2 ; Angel A2
    (dalles : rouge=A1 jaune=A4 bleue=B2)
  - Le Passage, à deux : Seth B2 ; Nox C3 ; Seth B3 ; Nox C4 ; Seth B2 ; Nox B4-A4-A3 ; Seth B3 ; Nox A2 ; Seth B2-C2 ; Nox B2 ; Seth C1-B1-A1-A2 ; Nox A2
    (dalles : rouge=B3 jaune=B2)
- **Partir** (Angel seul) : s'asseoir d'abord au banc, pour écrire le mot ; puis la grille.
- **Le Conseil** : phrase 2 (« Elle brûlait depuis le début ») + « Lampe de Côme ».

## Chapitre 5 — La Montagne des Lampes (v0.59)
- **Les lampes sœurs** (rangée-colonne, à partir d'en haut à gauche ; l'ordre ne compte pas) :
  - Les Lampes sœurs : 2-2, 2-3, 3-1
  - La Croisée des lampes : 1-2, 1-4, 2-1, 3-1
  - Le Plafond étoilé : 1-2, 2-4, 3-4, 4-2
  - La Grande Couronne : 1-1, 2-3, 2-4, 2-5, 3-2, 3-5
  - Si une lampe a déjà été touchée par erreur, la toucher à nouveau.
- **L'inspecteur** : d'abord la Galerie des étais (à l'ouest de la Croisée). Puis phrase 2 (« ils ont cassé sous le poids ») + « Relevé de Noam ».
- **Tobin** : phrase 2 (« je l'avais mal remplie ») + « Lampe de Léo ».
- **Le noir** (Élina seule) : la flamme est tout au nord.

## Chapitre 5 — Les Terres sans Loi (v0.60)
- **La règle du panneau** (de carrefour en carrefour, depuis l'entrée du sud) :
  - Le Domaine du Gauchissime (interdit de tourner à gauche) : 4 haut, 2 droite, 2 bas, 1 gauche, 1 haut, 2 droite, 1 bas, 1 gauche, 3 haut
  - Le Domaine du Droitissime (interdit de tourner à droite) : 1 haut, 2 gauche, 1 bas, 1 droite, 3 haut, 1 gauche, 2 bas, 4 droite, 2 haut, 3 gauche, 1 bas, 1 droite, 3 haut
  - Le Domaine de l'Indécis (interdit de continuer tout droit) : 1 gauche, 1 haut, 1 gauche, 1 bas, 1 gauche, 1 haut, 1 gauche, 1 haut, 1 droite, 1 haut, 1 droite, 1 bas, 1 droite, 1 haut, 1 droite, 1 haut, 1 gauche, 1 haut
  - « Recommencer » (ou B) ramène à l'entrée.
- **Le crieur** : d'abord la Salle des urnes (à l'est de la place). Puis phrase 2 (« de sa propre main ») + « Bulletins de vote ».
- **La dernière règle** (« Il est interdit de sortir ») : répondre « Non. »
- **La Baronne** : phrase 3 + « Bulletins de vote ».

## Chapitre 5 — Le Grand Tribunal (v0.61)
- Pesée : le Petit Contradictoire : toucher le 6 (rangée 1, n° 3), le 4 (rangée 2, n° 1)
- Pesée : le Grand Contradictoire : toucher le 9 (rangée 1, n° 3), le 6 (rangée 2, n° 1)
- Pesée : l'Escalier contradictoire : toucher le 5 (rangée 1, n° 2), le 7 (rangée 1, n° 3), le 6 (rangée 2, n° 2)
- Pesée : la Grande Balance renversée : toucher le 5 (rangée 1, n° 4), le 1 (rangée 2, n° 2), le 9 (rangée 2, n° 3)
- Lampes sœurs : la Salle de lecture : 2-2, 2-3, 3-1, 3-3
- Lampes sœurs : la Petite Chapelle : 1-2, 2-2, 3-1, 3-2, 3-4
- Lampes sœurs : un morceau de montagne : 1-1, 1-2, 1-4, 3-1, 3-4, 3-5, 4-4
- Règle : la Salle de l'Étiquette (pas à droite) : 27 carrefours (sans la règle : 7) : 1 haut, 4 gauche, 1 bas, 1 droite, 2 haut, 1 gauche, 1 bas, 5 droite, 3 haut, 2 gauche, 1 bas, 3 droite, 2 haut
- Règle : un morceau de Fin-des-Lois (pas tout droit) : 18 carrefours (sans la règle : 6) : 1 gauche, 1 haut, 1 droite, 1 haut, 1 droite, 1 bas, 1 droite, 1 haut, 1 droite, 1 haut, 1 gauche, 1 haut, 1 gauche, 1 bas, 1 gauche, 1 haut, 1 gauche, 1 haut
- Flamme : le Vestiaire : foyer (11, 15) ; (14, 6) depuis (11, 15) ; (20, 10) depuis (14, 6) ; (24, 5) depuis (14, 6) ; (23, 16) depuis (20, 10)
- Flamme : la Galerie sans murs : foyer (15, 13) ; (6, 6) depuis (15, 13) ; (4, 12) depuis (6, 6) ; (14, 4) depuis (6, 6) ; (23, 3) depuis (14, 4) ; (21, 11) depuis (23, 3) ; (27, 12) depuis (21, 11)
- **Audiences** : 1re, phrase 3 + « Compte du soir » ; 2e, phrase 3 + « Parole de l'ombre » ; 3e, phrase 3 + « Cerf-volant » ; 4e, phrase 2 + « Fil du pacte » ; 5e, phrase 2 + « Déclaration de Seth ».
- **La lampe froide** : après la 4e audience, passer par la loge des avocats, puis le Dépôt, jusqu'au casier sept.

## Chapitre 6 — Le Pays des Mille Fêtes (v0.62)
- **Commencer le chapitre** : dans la maison d'Angel, après la fin du chapitre 5, parler à Angel.
- **Pistes de danse** : marcher sur la rosace du milieu, regarder, puis marcher sur les dalles dans le même ordre et s'arrêter sur chacune. La suite est tirée au hasard. Revenir sur la rosace la remontre.
- **Lampes sœurs : la Rue des Lampions** : 1-3, 1-4, 2-1, 2-4, 3-1
- **Le nord de la Grand-Place** : rapporter les deux lanternes (l'Atelier à l'ouest, la fête qui manque à l'est) à la mairesse Guirlande.
- **Descendre du Balcon** : toucher la petite maison, à droite.

## Chapitre 6 — Le Paquebot des Nuages (v0.63)
- **Les cales** : toucher un levier fait glisser toutes les caisses. La cloche remet tout au départ.
  - La Petite Cale : droite, haut, droite, bas
  - La Cale du Courrier : haut, droite, haut, gauche, haut, gauche
  - La Grande Cale : gauche, bas, gauche, haut, gauche, bas, gauche, bas
- **Les ponts supérieurs** : rapporter au steward Plumeau le Carton d'invitation (ouest) et la Clef de l'ascenseur (est).
- **Le Troisième Jour** : regarder l'échiquier, la couchette et l'étagère ; la porte s'ouvre ensuite.

## Chapitre 6 — Le Théâtre du Ciel (v0.64)
- **La poursuite** : marcher sur la croix, puis rester dans le carré de lumière. Le trajet change à chaque fois. Si on en sort trop longtemps, il faut revenir sur la croix.
- **Le nord du Grand Foyer** : rapporter à la directrice Rideau le Manuscrit (ouest) et la Toile de fond (est).
- **Lampes sœurs : les Dessous** : 2-1, 2-3, 3-2, 3-3, 4-4
- **L'Infirmerie** : parler à Karia pour ouvrir la porte.
- **Descendre du Toit** : toucher le chandelier, au nord.

## Chapitre 6 — La Forêt Blanche (v0.65)
- **Marcher sur les ombres** : toucher un cadran tourne la lumière d'un quart de tour (vers la droite). L'aiguille montre où vont les ombres. On ne peut pas toucher un cadran depuis une ombre. Il faut arriver sur le cercle vert.
  - La Première Tache : le cadran du bas 2 fois (ombres en bas), monter ; l'autre cadran 2 fois (ombres en haut), monter.
  - Le Lac de blanc : le cadran du bas 2 fois (ombres en haut) ; le deuxième 3 fois (à gauche) ; celui d'à côté 1 fois (en haut).
  - La Dernière Tache : le cadran du bas 3 fois (à gauche) ; celui de droite 2 fois (à droite) ; celui de gauche 3 fois (en haut).
- **Le nord du hameau** : rapporter l'Eau tiède (ouest) et l'Écorce d'argent (est), puis revenir au hameau.
- **Le Fond** : toucher la tige.

## Chapitre 6 — Le Rivage (v0.66)
- **Les marées** : toucher une cloche, depuis une île, fait passer l'eau au niveau suivant (basse mer, mi-marée, pleine mer, puis basse mer). Sable à basse mer, barques à mi-marée, pontons à pleine mer. Il faut arriver sur le cercle bleu.
  - La Première Cloche : la cloche du bas 2 fois (basse mer), passer par la gauche ; celle de droite 1 fois (mi-marée).
  - Trois Cloches : celle du bas 1 fois (basse mer) ; la deuxième, à droite, 2 fois (pleine mer) ; la troisième, au milieu, 2 fois (mi-marée).
  - La Marée qui court : la première 2 fois (pleine mer) ; la suivante, à droite, 1 fois (basse mer) ; la troisième 2 fois (pleine mer) ; celle du coin, en haut à droite, 2 fois (mi-marée).
  - La Dernière Cloche : celle du bas 2 fois (pleine mer) ; celle à sa droite 1 fois (basse mer) ; la troisième, plus haut à droite, 2 fois (pleine mer) ; celle à sa gauche 1 fois (basse mer) ; la dernière, près du cercle, 1 fois (mi-marée).
- **La petite liste** : la glace (du sel à la conserverie, puis le glacier, à l'ouest) ; les coquillages (la grotte, à l'est) ; le phare (par la jetée) ; le bateau (le chantier, à l'ouest de la grève). Puis parler à Angel, sur la terrasse.
- **La Ville basse** : sonner la cloche du clocher, à l'est, pour ouvrir le nord.
- **La Porte** : toucher la porte, quand on est prêt.

## Chapitre 6 — L'épilogue (v0.67)
- **Le cache-cache** : Léo (le buffet de la salle à manger, aile est) ; Élina (les grandes plantes de la serre) ; Karia (sous la table de lecture de droite, bibliothèque) ; Elior (les armoires de la lingerie, aile de service) ; Léo, le frère (derrière le piano, aile ouest) ; Chaos (sous le drap, au grenier).
- **La vingt-neuvième cachette** : quand les six sont trouvés, monter au grenier, puis à l'observatoire, et toucher le télescope. Dedans, ouvrir la boîte à biscuits.
- **La fin** : après le repas, rentrer par la porte de la maison, puis revenir à la grande porte du hall.
