# Angel and The Life Broken

RPG d'exploration et de combats au tour par tour, avec des énigmes simples
(interrupteurs, boutons...), pour **toutes les Nintendo DS** : DS, DS Lite,
DSi et 3DS. Le jeu se joue du début à la fin sur n'importe quel modèle.
Les fonctions propres à la DSi seront des bonus.

Une seule ROM, de type **hybride DS/DSi** (« unit code » 0x02), sert pour
tous les modèles. Au démarrage, le jeu détecte la console sur laquelle il tourne.

Depuis la v0.70, il existe aussi une **version 3DS** (`.cia` ou `.3dsx`), avec une nouvelle vue en 3D et en relief :
voir [conception/version_3ds.md](conception/version_3ds.md).

## Règle n°1 : l'histoire n'est jamais modifiée

- Le texte de l'histoire se trouve uniquement dans `histoire/*.txt`
  (`chapitre1.txt` pour le chapitre 1, `demo.txt` pour la zone de test).
- Ces fichiers sont copiés **octet pour octet** dans la ROM par `outils/assets.py`.
- Les cartes (`cartes/*.txt`) et les scènes (`cartes/evenements.txt`) ne
  contiennent aucune réplique : elles disent seulement où sont les personnages
  et ce qu'ils font. Le format est expliqué dans `cartes/LISEZMOI.md`.
- Le jeu affiche chaque réplique exactement comme elle est écrite. La seule
  chose qu'il fait est un retour à la ligne automatique à l'écran. Ce retour
  respecte la typographie française : un « ! », un « ? », un « : » ou un « ; »
  ne se retrouve jamais seul en début de ligne.
- Tout le texte actuel est marqué **[TEXTE PROVISOIRE]**. Il sera remplacé
  mot pour mot par l'histoire de DidiKaria.

Format d'un fichier d'histoire :

```
# commentaire (ignoré)
== identifiant_de_scene
[Nom du personnage] Réplique exacte.
[Nom du personnage|surpris] Réplique exacte, avec l'expression du visage.
[] Narration sans nom.
```

L'expression est facultative : `neutre` (par défaut), `sourire`, `surpris`,
`colere` ou `inquiet`. Elle ne change que le visage du portrait, jamais le texte.
Dans l'éditeur, elle se choisit dans la liste « Visage » à côté du nom.

## Contenu de la version 0.43

| Élément | État |
|---|---|
| Écran titre et détection de la console (modèle, mode DS/DSi, port GBA, horloge) | ✅ |
| Police avec tous les accents français (é è à ç œ « » …) | ✅ |
| Dialogues : texte qui défile, pages, nom du personnage, A ou stylet pour avancer, B pour accélérer | ✅ |
| Exploration sur l'écran du haut (déplacement case par case, personnage non joueur) | ✅ |
| Jeu entièrement jouable au stylet : mini-carte tactile (le héros va où l'on touche, parle au personnage touché), boutons « Agir », « Attaquer », « Défendre », « Esquiver » | ✅ |
| Énigme : 3 interrupteurs à activer dans le bon ordre pour ouvrir une porte | ✅ |
| Combat au tour par tour : jauge d'attaque en rythme et esquive au signal « ! » | ✅ |
| Personnages validés en 24 × 48, **en 256 couleurs** (une palette par personnage) : reflets dans les cheveux, ombrages des vêtements, boutons, doublures, cils, joues | ✅ v0.7 |
| Animations : marche en 4 temps (bras et jambes), respiration au repos, clignement des yeux (chacun à son rythme), sur l'écran titre, en exploration et en combat | ✅ v0.7 |
| Xavier dirigé par le joueur, suivi des cinq élèves ; Angel comme personnage non joueur de la démo | ✅ |
| Décors détaillés en 256 couleurs : murs en relief, torches, fleurs, buissons, dalles, ombres portées ; ombres sous les personnages | ✅ |
| Interface de l'écran tactile : panneaux arrondis, boutons avec icônes, portraits du groupe, horloge, boîte de dialogue avec portrait du personnage qui parle | ✅ |
| Écran titre illustré (ciel étoilé, personnages) ; nom du lieu affiché en arrivant | ✅ |
| **Chapitre 1, parties 1 à 3 : la prison des âmes**, agrandie à 11 lieux à explorer | ✅ jouable, textes proposés par Claude (à valider) |
| Énigmes : saisons (quartiers), code à 4 chiffres au stylet (archives), **porte de 18h00** (cour de l'horloge) | ✅ |
| Cloches d'église synthétisées : 6 coups à 18h00, partout dans le jeu (horloge de la console) | ✅ |
| Secrets : 3 passages secrets (faux murs), 8 coffres, objets dans le sac | ✅ |
| Points de sauvegarde (cristaux bleus), « Continuer » au menu | ✅ (testé avec une R4 émulée) |
| Seth escorté par un gardien jusqu'à la salle des sceaux, puis il rejoint le groupe | ✅ |
| **Éditeur graphique** (`editeur/editeur.html`) : cartes, objets, histoire, événements, vérification | ✅ |
| **Décors redessinés** en vrai pixel art (palette de rampes de couleurs) : herbe en touffes, pavés irréguliers, herbe qui déborde sur les chemins, briques, bois, marbre, eau, arbres, fontaine ; thème « École de Magie » | ✅ v0.10 |
| **Lumière selon l'heure réelle** en extérieur (aube, jour, fin d'après-midi, crépuscule, nuit) ; lumière des torches au sol ; particules d'ambiance (poussière, pétales, lucioles, petites lumières d'âmes) | ✅ v0.10 |
| **Prologue jouable à l'École de Magie** (4 lieux, leçon, 5 élèves à qui parler, bibliothèque à lire) ; introduction recentrée sur l'essentiel | ✅ v0.10 |
| Structure **Prologue + 6 chapitres + Épilogue** : cartes de titre, chapitre sauvegardé et affiché sur « Continuer » | ✅ v0.10 |
| Beaucoup plus de texte : ~150 nouvelles répliques et descriptions (prologue + 44 objets à examiner dans la prison) | ✅ v0.10 |
| **Maison d'Angel** (PROPOSITION à valider) : 9 grands lieux (domaine, hall, ailes ouest et est, bureau avec les livres sur ses pouvoirs et porte scellée du laboratoire, serre, étage, grenier, cave), 9 cachettes possibles, 86 objets à examiner ; plan dans `conception/maison_angel_plan.png` ; accès depuis la Zone de test | ✅ v0.11 |
| Thème « manoir » et 18 nouvelles tuiles de mobilier (lit, table, canapé, armoire, piano, cheminée, escalier, baignoire…) ; outil `outils/cartographie.py` (plan illustré des cartes) | ✅ v0.11 |
| Maison d'Angel agrandie : **18 lieux** (+ bibliothèque, salle de bal, aile de service, remise, labyrinthe de haies, observatoire, salle d'armes, terrasse, salle d'entraînement) | ✅ v0.12 |
| **Angel se cache au hasard** dans l'une des 28 cachettes au début de chaque session ; phrase d'indice dans le bon lieu ; les livres du bureau révèlent certains éléments sur ses pouvoirs | ✅ v0.12 |
| **Scène chez Angel jouable** (validée le 7/12) : la fin de la prison téléporte le groupe chez Angel. Ensuite : recherche d'Angel, tête-à-tête Seth / Angel dans le bureau, discussion de Xavier et des élèves au salon (PROPOSITION), retour d'Angel et de Seth, puis Elior arrive au départ et rejoint le groupe | ✅ v0.13 |
| Mise en scène : commandes `groupe_cacher [tout]`, `groupe_montrer`, `groupe_retirer` | ✅ v0.13 |
| **Monde 1 : l'Archipel de Brumevent** (idée validée le 7/12, détails en PROPOSITION) : 5 lieux (île du Cercle, village de Venteclair, Îlots épars, Falaises du Vent, Temple des Quatre Vents) ; départ depuis la maison d'Angel ; ~70 nouvelles répliques et descriptions | ✅ v0.14 |
| Mini-jeux tactiles : **Kaël trace les portails** au stylet (relier trois runes) et **on souffle** pour relancer les moulins (micro de la DS, ou frotter l'écran avec le stylet) ; énigme des trois moulins dans l'ordre ; porte à code de l'âge des vents ; gardien d'ombre et **première ancre d'ombre détruite** | ✅ v0.14 |
| Moteur : 224 tuiles de décor au lieu de 96 (banque VRAM D), thème « brumevent » (mer de nuages animée, falaises, ponts, moulins qui tournent, portails, maisons, ancre qui palpite), habitant générique, adversaire nommé avec ses PV, événement après la victoire, `drapeau_baisser`, `arreter_si`, 512 drapeaux | ✅ v0.14 |
| Brumevent agrandi : **10 lieux** (+ auberge du Vent-Doux, maison du pêcheur, phare, Jardins suspendus, Grotte des Échos) ; **5 quêtes** (cerf-volant de Lili, laine de brume, lanterne du phare, soupe du Vent-Doux, chapeaux de Firmin) ; **10 énigmes des Ventois** à choix multiples et médaille de la doyenne ; énigme des échos ; 3 nouveaux combats ; ~270 répliques au total | ✅ v0.15 |
| Moteur : questions à choix multiples (`choix`), objets à examiner qui lancent un événement (`examiner`), conditions sur le sac (`arreter_si_pas_objet`, `retirer_objet`) et sur un nombre de drapeaux (`arreter_si_moins`), intérieurs en bois | ✅ v0.15 |
| **Combat d'équipe** (PROPOSITION) : 3 héros (le chef + les 2 premiers du groupe) contre 1 à 3 ennemis, ordre selon la vitesse ; Attaque / Sort / Objet / Fuir ; **attaque en rythme** (toucher quand le cercle passe sur la cible, « Excellent » = enchaînement) ; **parade** au bon moment ; un sort par personnage (Lumière, Distorsion, Flammèche, Voile d'ombre, Soin, Éclat, Petit sort, Bouclier, Provocation pour Seth dont les pouvoirs sont scellés) ; niveaux et expérience pour tout le groupe ; objets de soin ; le cristal soigne | ✅ v0.16 |
| **Donjon de fin de zone** : le Temple des Quatre Vents devient un donjon de 4 salles (grand hall et porte à code ; Galerie des Courants et ses murs de vent ; Salle des Passerelles avec portail de Kaël, énigme des dalles et **Sentinelle de brume** ; Sommet des Vents avec porte scellée, **Gardien d'ombre** et l'ancre) ; petite clé et Clé des vents ; jusqu'à 6 rencontres par carte | ✅ v0.16 |
| **Combats façon RPG d'action** (PROPOSITION) : chaque héros a son bouton (A, B, X, ou toucher sa carte) ; **Bond** (rebondir en appuyant au contact, jusqu'à 3 fois), **Frappe** (maintenir puis lâcher quand l'aura brille), **attaques d'équipe** (une boule d'énergie passe d'un héros à l'autre : appuyer sur le bouton de celui qui la reçoit) ; en défense, on **lit l'ennemi** : sauter par-dessus une ruée (et le contrer en retombant), riposter au contact d'un piqué, sauter l'onde au passage, renvoyer un projectile ; feintes | ✅ v0.17 |
| **Choix des 3 héros** qui combattent : Menu → Équipe | ✅ v0.17 |
| **Monde 2 : la Forêt de Cendrelune** (Léo) : nuit sans fin, 7 lieux dont le donjon de l'**Arbre-Cendre** (Racines, Cœur, Cime) ; Léo allume les braseros et brûle les ronces (mini-jeu de la flamme) ; énigme des lucioles ; 3 quêtes, 4 devinettes ; nouveaux ennemis (feux follets, loups de cendre, bêtes d'écorce), mini-boss Gardien d'écorce, boss Dévoreuse de lumière ; accès par le cercle de l'île du Cercle après la 1re ancre | ✅ v0.17 |
| **15 zones par monde** (PROPOSITION) : la Forêt de Cendrelune passe de 7 à 15 cartes (maisons d'Ambroise, de la forge et de l'herboristerie, Clairière de la lune, Ruines des Veilleurs, Grotte aux lucioles, Lac d'argent, 4e salle du donjon : les Branches) ; Brumevent passe à 15 cartes (Récif des nuages, Nid des grands oiseaux) ; 3 nouvelles quêtes (Lanterne ancestrale, Écaille d'Odon, Œuf de nuage), 3 nouvelles devinettes (f6 à f8) | ✅ v0.18 |
| **Monde 3 : la Cité des Reflets** (Noam, PROPOSITION) : Miroval, la ville aux mille miroirs, dont les ombres sont volées ; **15 cartes** (esplanade, Grand-Place, quartier des Lanternes, canaux, Lac-Miroir, Galerie des Miroirs, jardins suspendus, 4 intérieurs) et le donjon du **Palais des Glaces** (Hall, Galerie des Doubles, Salle des Ombres, Coupole) ; une vraie histoire avec scènes et 2 cinématiques (le reflet de Noam, Lison, Opaline…) ; **Noam apaise les ombres** (nouveau mini-jeu tactile) ; **rayons de lumière et miroirs à faire pivoter** ; 4 quêtes, 6 devinettes, nouveaux ennemis (reflets, éclats, ombres volées), mini-boss le Double, boss la Psyché noire ; accès par le cercle de la Lisière après la 2e ancre | ✅ v0.19 |
| Corrections v0.19 : le jeu perdait des scènes au-delà de 512 (le prologue n'avait plus ses textes), le sac était limité à 32 objets (des clés pouvaient disparaître), la réponse de la devinette f7 était fausse ; le sac regroupe les objets identiques (pages) ; le menu Objet du combat a une page « Suite » | ✅ v0.19 |
| **Monde 4 : la Vallée des Sources** (Élina, PROPOSITION) : la vallée aux cent sources et le village de Clairefont, empoisonnés par l'eau grise et « la langueur » ; **15 cartes** dont le **Temple de la Cascade** (4 salles) ; une histoire complète (Nino, la fatigue d'Élina, le Cerf des sources, la Source-Mère soignée par tout le groupe) et **3 cinématiques** ; **Élina soigne** (nouveau mini-jeu de rythme, tactile ou bouton A) ; **rochers à pousser sur des plaques** (4 énigmes, vérifiées par un solveur) ; Léo brûle des ronces ; 4 quêtes, 3 devinettes ; mini-boss la Vasière, boss le Buveur de sources ; accès par le cercle de l'Esplanade après la 3e ancre | ✅ v0.20 |
| **Histoire des mondes 1 et 2** (PROPOSITION) : Brumevent suit Kaël (sa peur du vide, la veillée de Venteclair, la légende des Quatre Vents, le Vent du Sud libéré) ; Cendrelune suit Léo (la veillée autour du Grand Feu avec Tim, la légende du premier Veilleur, sa flamme face à la Dévoreuse) ; **4 cinématiques** (arrivées et victoires) | ✅ v0.20 |
| **NitroFS** : l'histoire, les cartes, les cinématiques et les portraits sont lus dans le fichier .nds au lieu d'être chargés en mémoire : le programme passe de 3,2 Mo à 1,5 Mo de RAM (sur 4 Mo). Si le lanceur R4 ne donne pas le chemin du jeu, le jeu le cherche lui-même sur la carte SD | ✅ v0.20 |
| Corrections v0.20 : le déplacement au stylet ne passe plus par les sorties (on ne repart plus par erreur dans un cercle) ; la mini-carte n'affiche plus de couleurs fausses ; la sauvegarde est initialisée avant NitroFS | ✅ v0.20 |
| **Monde 5 : les Forges de Basalte** (Soren, PROPOSITION) : Hautefonte, la ville des fondeurs, sur un volcan gelé par l'ancre ; **15 cartes** dont la **Grande Forge** (4 salles) ; une histoire complète (la leçon de Tobias « le bon forgeron ne frappe pas fort, il frappe juste », Pia sauvée dans les mines, la veillée où Élina rend la pareille à Soren, Soren qui brise lui-même l'ancre) et **3 cinématiques** ; **Soren brise les rocs** (nouveau mini-jeu « Frappe ») ; Léo rallume les foyers, Kaël active des portails au-dessus de la lave, rochers et plaques (3 énigmes) ; mini-boss le Golem fêlé, boss le Givrenoir ; accès par le cercle du Bassin après la 4e ancre | ✅ v0.21 |
| **Le château de Nox (fin du chapitre 1)** : **70 cartes** (l'approche, la cour et l'aile basse, l'aile ouest des pièges, l'aile est des **huit épreuves**, les souterrains, les tours, le donjon) ; **pièges à pointes** qui montent et descendent, **dalles fêlées** qui s'effondrent ; la **voix de Nox** qui provoque chacun avec sa faiblesse ; la dernière veillée ; le **combat scripté** : Angel est tué en sauvant Elior, puis « Fin du chapitre 1 » ; mise en scène et textes : PROPOSITION | ✅ v0.25 |
| **Chapitre 2 — dimension 4 : le Pays Géant** (v0.34, `conception/dimension4.md`) : le groupe est minuscule dans la maison d'une géante endormie ; **30 cartes** (nouveau thème « geant », 28 tuiles : plancher, carrelage, tapis, bobines, dés à coudre, boutons, maisons-boîtes d'allumettes, bougies, tasses, dés, livres, crayons, épingles…) ; le **Petit Peuple des Menus** (Pépin, Grand-Mère Bobine) ; **morceaux de sucre à pousser**, **coffre à jouets** (code des dés) et **piano** (berceuse de la géante), les épreuves de tout le groupe ; **combat contre Chaos** sur l'étagère (combat scripté) : la bague d'Elior l'arrête, il retient Nox le temps qu'on passe ; boss **le Cauchemar** ; la Veilleuse se rallume ; lieux, peuple et textes : PROPOSITION | ✅ v0.34 |
| **Chapitre 2 — dimension 5 : le Seuil Blanc** (v0.35, `conception/dimension5.md`) — **fin du chapitre 2** : un vide blanc où toutes les portes se rejoignent ; **30 cartes** (nouveau thème « seuil », 24 tuiles) ; **Lumen**, gardienne du Seuil ; miroirs de souvenirs ; **ponts de fragments à pousser**, **Grande Stèle** (l'ordre du voyage), les épreuves de tout le groupe ; la **porte du Royaume ancien** (aperçue, reste fermée) ; **combat contre Chaos** dans le Cercle, la bague le libère ; boss **l'Emprise de Nox** ; **Chaos rejoint l'équipe** et révèle que son frère **Léo** connaîtrait un sort de résurrection ; « Fin du chapitre 2 » ; lieux, Lumen, mise en scène et textes : PROPOSITION | ✅ v0.35 |
| **Chapitre 3 « Le sort interdit » — ouverture et monde 1 : les Abysses de Corail** (v0.36, `conception/chapitre3.md`, `conception/abysses.md`) : Chaos appelle son frère **Léo** par le lien mental (fiche de Léo) : Nox l'a enfermé dans la **Geôle d'Obsidienne**, qui s'ouvre avec **6 clés** cachées dans 6 mondes ; la machine du laboratoire de la maison d'Angel ouvre la route ; **30 cartes** (nouveau thème « abysses », 28 tuiles) : **Nacrelle**, la cité sous la Grande Bulle, **Calen le Souffleur** ; **perles à pousser** (2 salles), **Salle des échos** (conques), épreuves de tout le groupe ; Temple de la Perle, mini-boss **le Crabe noir**, boss **la Murène d'ombre** ; **première Clé d'obsidienne** ; lieux, habitants et textes : PROPOSITION | ✅ v0.36 |
| **Chapitre 3 — monde 2 : Glacebrume** (v0.37, `conception/glacebrume.md`) : un pays de neige pris dans une brume de glace ; **30 cartes** (nouveau thème « glace », 31 tuiles, **neige qui tombe**) : **Hautegivre**, le village des chasseurs, **l'Ancienne Ysolde** ; **blocs de glace qui glissent** jusqu'à un obstacle (2 salles, vérifiées par un solveur), **Observatoire des aurores** (totems), épreuves de tout le groupe ; le Glacier, mini-boss **le Loup noir**, boss **le Colosse de givre** ; **deuxième Clé d'obsidienne**, l'aurore revient ; **les ponts sont redessinés dans tout le jeu** (horizontaux, verticaux, larges) ; lieux, habitants et textes : PROPOSITION | ✅ v0.37 |
| **Correctif v0.37.1 — linkers R4** : quand le lanceur ne donne pas le chemin du jeu (argv), le jeu cherche lui-même son fichier sur la carte SD ; il le reconnaissait mal sur certains linkers (l'en-tête en mémoire n'était pas celui du jeu) et pouvait s'arrêter sur une ancienne version ; maintenant le jeu a son propre titre d'en-tête (« ANGELLIFEBRK », code homebrew « #### » depuis la v0.37.2 : avec un vrai code, YSMenu refusait de lancer le jeu, errorcode=-4), vérifie sa version (`nitro:/version.txt`), monte la carte SD lui-même, cherche plus loin, et affiche un diagnostic s'il échoue | ✅ v0.37.1 |
| **Chapitre 3 — monde 3 : Rouages** (v0.38, `conception/rouages.md`) : **Engrenville**, la ville des horlogers, arrêtée à midi moins une ; **30 cartes** (nouveau thème « rouages », 34 tuiles) : maîtresse **Opaline** et l'automate **Bouton** ; **caisses à pousser** (2 entrepôts), **Salle des cadrans** (l'ordre de la journée), épreuves de tout le groupe ; la Grande Horloge, mini-boss **l'Automate noir**, boss **le Mécanisme d'ombre** ; **troisième Clé d'obsidienne**, le temps repart ; et une **vraie icône** pour les menus des linkers (YSMenu…), le fichier s'appelle maintenant **`AngelAndTheLifeBroken.nds`**, sans mention « Démo technique » ; lieux, habitants et textes : PROPOSITION | ✅ v0.38 |
| **Chapitre 3 — monde 4 : le Marais des Lucioles** (v0.39, `conception/lucioles.md`) : un marais plongé dans le noir depuis que les lucioles se sont éteintes ; **30 cartes** (nouveau thème « lucioles », 31 tuiles) : le village sur pilotis de **Hautjonc**, **Mère Saule** et Maëva la passeuse ; **troncs flottants à pousser** (2 bassins), **Cercle des lanternes**, épreuves de tout le groupe ; l'Arbre-Lanterne, mini-boss **le Crapaud noir**, boss **le Feu-follet d'ombre** ; **quatrième Clé d'obsidienne**, les lucioles reviennent ; et des **logos de démarrage** comme sur les vrais jeux DS (« NounoursCorp présente », puis l'adresse GitHub du jeu) ; lieux, habitants et textes : PROPOSITION | ✅ v0.39 |
| **Chapitre 3 — monde 5 : la Jungle des Titans** (v0.40, `conception/jungle.md`) : une jungle immense qui se fane, sur les ruines de statues géantes ; **30 cartes** (nouveau thème « jungle », 31 tuiles, feuilles qui tombent) : le village de **Canopée**, **Kalo** le jeune chef, Amaya la guérisseuse et le petit Pépin ; **blocs de pierre à pousser** (2 salles), **Fresque des saisons**, épreuves de tout le groupe ; le Grand Titan, mini-boss **la Panthère noire**, boss **le Titan d'ombre** ; **cinquième Clé d'obsidienne**, la jungle reverdit ; l'adresse **didikaria.fr/logiciel** ajoutée aux logos de démarrage ; lieux, habitants et textes : PROPOSITION | ✅ v0.40 |
| **Correctif v0.40.1** : « Scène introuvable » au prologue puis plantage — le jeu ne gardait que 2048 scènes et 4096 répliques, et le chapitre 3 a dépassé ces limites (les derniers fichiers chargés, dont le prologue, étaient perdus) ; les tableaux grandissent maintenant selon les besoins. Et les drapeaux au nom long (32 lettres et plus) n'étaient jamais retrouvés (la porte de l'Arbre-Lanterne ne pouvait pas s'ouvrir) : corrigé | ✅ v0.40.1 |
| **Chapitre 3 — monde 6 : les Canyons Rouges** (v0.41, `conception/canyons.md`) : **30 cartes** en étoile (nouveau thème « canyon », 32 tuiles) : le camp de **Haltevent**, **Nahia** la guide et **Oren** le fabricant de cerfs-volants ; **couloirs de vent** qui portent le groupe et girouettes (2 salles, vérifiées par un solveur), **Champ des cerfs-volants**, épreuves de tout le groupe ; la Flûte, mini-boss **le Vautour noir**, boss **le Cyclone d'ombre** ; **sixième Clé d'obsidienne** et première vision de la Geôle ; les **six donjons du chapitre 3 sont meublés** ; les **combats se déroulent dans un décor du lieu** ; lieux, habitants et textes : PROPOSITION | ✅ v0.41 |
| **Corrections v0.41** : énigmes de blocs déjà résolues en arrivant au Marais et à la Jungle ; 9 coffres du chapitre 1 qui en vidaient d'autres ; 13 entrées de maisons cassées (Reflets, Sources, Basalte, Orages) ; ennemis homonymes (la Cité des Reflets, les Forges de Basalte et le Plateau des Orages lançaient des combats de lieux bien plus avancés, le Colosse de givre était bien trop faible). Nouvel outil `outils/verifier_jeu.py`, à lancer avant chaque version | ✅ v0.41 |
| **Améliorations de tout le jeu** (v0.42) : **combat** refait et rééquilibré (repères de rythme, jauge d'Élan, rage des boss, aide après une défaite, `conception/combat.md`) ; **400 cartes redessinées** pour que chacune ait sa forme, ses lieux marquants et sa lumière (`outils/sculpter.py`) ; bords et chemins **arrondis**, ennemis en relief, ennemis reconnaissables sur la carte ; **habitants variés** (femmes, hommes, anciens, enfants : 224 personnages) ; **39 souvenirs** tirés des fiches, à relire dans le Journal (`conception/souvenirs.md`) ; la neige de Glacebrume et le vent des Canyons s'affichent enfin | ✅ v0.42 |
| **Chapitre 3 — la Geôle d'Obsidienne et la fin du chapitre** (v0.43, `conception/geole.md`) : **70 cartes** (nouveau thème « geole »), six quartiers et une tour ; **yeux de surveillance** à éviter ; le Porte-clés et **le Geôlier d'ombre** ; **Léo** retrouvé ; le **sort interdit** (trois phrases à répéter à l'envers), **le retour d'Angel** et son nouvel œil ; 6 cinématiques ; « Fin du chapitre 3 » ; mise en scène et textes : PROPOSITION | ✅ v0.43 |
| **Chapitre 4 — ouverture et monde 1 : les Moissons d'Or** (v0.44, `conception/moisson.md`) : **30 cartes** (nouveau thème « moisson »), blés à couper en marchant, **champs à faucher d'un seul passage**, épouvantails à replacer ; **Angel jouable** sous ses deux formes ; mini-boss l'Épouvantail noir, boss **le Moulin d'ombre** ; premier éclat du Cœur d'Aube ; 3 cinématiques, 41 souvenirs ; détails : PROPOSITION | ✅ v0.44 |
| **Chapitre 4 — monde 2 : la Cité des Masques** (v0.45, `conception/masques.md`) : **30 cartes** (nouveau thème « masques »), trois **vestiaires à masques**, deux déductions, le clocher et la salle des pas ; mini-boss le Souffleur d'ombre, boss **le Bal d'ombre** ; deuxième éclat ; 2 cinématiques, 43 souvenirs ; détails : PROPOSITION | ✅ v0.45 |
| **Chapitre 4 — monde 3 : la Grande Bibliothèque** (v0.46, `conception/livres.md`) : **30 cartes** (nouveau thème « livres »), trois livres où l'on entre, des **histoires à remettre dans l'ordre** au stylet, les chouettes du silence ; mini-boss le Relieur d'ombre, boss **la Grande Rature** ; troisième éclat ; 2 cinématiques, 45 souvenirs ; détails : PROPOSITION | ✅ v0.46 |
| **Chapitre 4 — monde 4 : Profonde-Veine** (v0.47, `conception/mine.md`) : **30 cartes** (nouveau thème « mine »), **wagonnet et aiguillages**, trois grandes lampes ; mini-boss la Locomotive noire, boss **la Foreuse** ; quatrième éclat ; la **mort de Xavier**, 5 cinématiques ; Kaël passe en tête ; détails : PROPOSITION | ✅ v0.47 |
| **Thème d'Angel** (v0.47), musique de la mine et adieu de Xavier : 27 musiques en tout | ✅ v0.47 |
| **Chapitre 4 — monde 5 : les Monts des Bambous** (v0.48, `conception/bambou.md`) : **30 cartes** (nouveau thème « bambou »), **une flamme à porter sous la pluie**, cinq grandes lanternes, une par élève ; mini-boss le Tigre de papier, boss **la Grande Brume** ; cinquième éclat ; 4 cinématiques, 2 musiques ; détails : PROPOSITION | ✅ v0.48 |
| **Chapitre 4 — monde 6 : le Vallon des Échos** (v0.49, `conception/echo.md`) : **30 cartes** (nouveau thème « echo »), **pierres qui sonnent et colonnes**, **mélodies à rejouer** ; mini-boss le Métronome, boss **le Grand Vacarme** ; sixième éclat ; 3 cinématiques, 1 musique ; détails : PROPOSITION | ✅ v0.49 |
| **Chapitre 4 — monde 7 : le Royaume des Ronces** (v0.50, `conception/ronce.md`) : **30 cartes** (nouveau thème « ronce »), **roses qui ouvrent et referment les ronces** ; mini-boss le Chevalier d'épines, boss **la Mère des Ronces** ; septième éclat ; 3 cinématiques, 1 musique ; textes lus à la demande (mémoire) ; détails : PROPOSITION | ✅ v0.50 |
| **Chapitre 4 — monde 8 : le Champ des Lames** (v0.51, `conception/lame.md`) : **30 cartes** (nouveau thème « lame »), **plaines sans fin où l'on lit les épées** ; mini-boss le Bélier de guerre, boss **la Grande Mêlée** ; huitième éclat ; 3 cinématiques, 1 musique ; détails : PROPOSITION | ✅ v0.51 |
| **Chapitre 4 — la Forge des Étoiles, première moitié** (v0.52, `conception/astre.md`) : **35 cartes** (nouveau thème « ciel »), **constellations à retracer au stylet** ; mini-boss le Croissant affamé, boss **l'Éclipse** ; 4 cinématiques, 1 musique ; détails : PROPOSITION | ✅ v0.52 |
| **Chapitre 5 — la Montagne des Lampes** (v0.59, `conception/mtl.md`) : **30 cartes** (nouveau thème « lampes »), **les lampes sœurs**, **le cœur à tenir**, Élina jouée seule, deux **témoignages** ; 1 mini-boss et 1 boss ; 4 habitants, et ceux de Profonde-Veine ; 4 cinématiques, 2 musiques ; lieux et textes : PROPOSITION | ✅ v0.59 |
| **Chapitre 5 — les Terres sans Loi** (v0.60, `conception/tsl.md`) : **30 cartes** (nouveau thème « sansloi »), **la règle du panneau** (interdit de tourner à gauche, à droite, ou d'aller tout droit), un jury de six personnes, deux **témoignages** ; Kaël et Léo combattent de nouveau, Kaël reprend la tête ; 1 mini-boss et 1 boss ; 4 cinématiques, 2 musiques ; au stylet, « Agir » se tourne tout seul vers la personne d'à côté ; lieux et textes : PROPOSITION | ✅ v0.60 |
| **Chapitre 6 — l'épilogue** (v0.67, `conception/epi.md`) — **la fin du jeu** : **16 cartes**, la maison d'Angel un an après, **le cache-cache** (froid, tiède, chaud, brûlant), le **générique** ; 5 cinématiques, 3 musiques ; l'épilogue, le lieu et la lettre : DidiKaria ; ce que chacun devient, dernière image et textes : PROPOSITION | ✅ v0.67 |
| **Chapitre 6 — le Rivage** (v0.66, `conception/riv.md`) — **le dernier monde** : **60 cartes** (nouveau thème « rivage »), **les marées** (des cloches changent le niveau de l'eau), la mer qui revient sur les cartes ; 2 mini-boss et 1 boss ; 12 habitants ; 12 cinématiques, 4 musiques ; ce qui arrive à Angel, qui est près de lui, et le trou refermé sans lui : DidiKaria ; village, déroulé, derniers mots et textes : PROPOSITION | ✅ v0.66 |
| **Chapitre 6 — la Forêt Blanche** (v0.65, `conception/bla.md`) : **30 cartes** (nouveau thème « blanche »), **marcher sur l'ombre des arbres**, trois cartes où l'on joue Noam seul ; 1 mini-boss et 1 boss ; 7 habitants ; 9 cinématiques, 3 musiques ; le remède et ce que Noam y fait : DidiKaria ; forêt, déroulé et textes : PROPOSITION | ✅ v0.65 |
| **Chapitre 6 — le Théâtre du Ciel** (v0.64, `conception/thc.md`) : **30 cartes** (nouveau thème « theatre »), **la poursuite** (rester dans la lumière du projecteur), Angel ne peut plus changer de forme ni combattre ; 1 mini-boss et 1 boss ; 10 habitants ; 9 cinématiques, 3 musiques ; ce qui arrive à Angel et le soin d'Élina : DidiKaria ; théâtre, pièce et textes : PROPOSITION | ✅ v0.64 |
| **Chapitre 6 — le Paquebot des Nuages** (v0.63, `conception/pqt.md`) : **30 cartes** (nouveau thème « paquebot »), **le roulis** (le bateau penche, toutes les caisses glissent) ; 1 mini-boss et 1 boss ; 9 habitants ; 8 cinématiques, 3 musiques ; ce que Soren y fait : DidiKaria ; bateau, déroulé et textes : PROPOSITION | ✅ v0.63 |
| **Chapitre 6 — le Pays des Mille Fêtes** (v0.62, `conception/fet.md`) : l'ouverture du **chapitre 6** et **30 cartes** (nouveau thème « fete »), **la piste de danse** (la piste montre des pas, on les refait) ; 1 mini-boss et 1 boss ; 13 habitants ; 5 cinématiques, 3 musiques ; chapitre en cinq mondes et menace : validés par DidiKaria ; lieux et textes : PROPOSITION | ✅ v0.62 |
| **Chapitre 5 — le Grand Tribunal** (v0.61, `conception/gtr.md`) — **fin du chapitre 5** : **70 cartes** (nouveaux thèmes « tribunal » et « pesee »), le procès de Nox en **cinq audiences**, **la pesée** (le pour et le contre doivent peser pareil), le Tribunal englouti, 2 mini-boss, **deux combats contre Nox** (il annule la magie tant qu'on ne casse pas sa concentration) ; 12 cinématiques, 4 musiques ; verdict et fin de Nox : DidiKaria ; bâtiment, déroulé et textes : PROPOSITION | ✅ v0.61 |
| **Chapitre 5 — l'École de Magie, autrefois** (v0.58, `conception/jad.md`) : **60 cartes** (nouveau thème « jadis »), on joue **Seth, avec Angel et Nox**, puis Angel seul ; **les amis séparés** (quatre salles) ; pourquoi Angel est parti, pourquoi Nox et Seth ont été renvoyés ; 1 mini-boss et 1 boss ; Côme, Vitae et 9 habitants ; 12 cinématiques, 4 musiques ; lieux et textes : PROPOSITION | ✅ v0.58 |
| **Chapitre 5 — la Maison des Songes** (v0.57, `conception/sng.md`) : **30 cartes** (nouveau thème « songe »), **« Se rendormir »** (celui qu'on était refait ses pas pendant qu'on recommence), deux **témoignages** ; Soren mène le groupe ; 1 mini-boss et 1 boss ; 8 habitants ; 3 cinématiques, 2 musiques ; lieux et textes : PROPOSITION | ✅ v0.57 |
| **Chapitre 5 — le Quartier des Ombres volées** (v0.56, `conception/omb.md`) : **30 cartes** (nouveau thème « midi »), **l'ombre jumelle** (elle fait nos pas en miroir), deux **témoignages**, dont celui d'une ombre ; 1 mini-boss et 1 boss ; 9 habitants ; 3 cinématiques, 2 musiques ; la Prison des âmes du chapitre 1 et celle du chapitre 5 sont reliées ; lieux et textes : PROPOSITION | ✅ v0.56 |
| **Chapitre 5 — la Prison des âmes, côté magistrats** (v0.55, `conception/ame.md`) : **30 cartes** (nouveau thème « ames »), **la Lanterne des âmes** (chaque salle existe aujourd'hui et le jour de l'évasion), trois **témoignages** ; 1 mini-boss et 1 boss ; 11 habitants ; 3 cinématiques, 1 musique ; lieux et textes : PROPOSITION | ✅ v0.55 |
| **Chapitre 5 — ouverture, et la Cité des Balances** (v0.54, `conception/loi.md`) : **30 cartes** (nouveau thème « balance »), **Karia jouable**, quatre **témoignages** où trouver la contradiction ; 1 mini-boss et 1 boss ; 10 habitants ; 3 cinématiques, 2 musiques ; lieux et textes : PROPOSITION | ✅ v0.54 |
| **Chapitre 4 — la Forge des Étoiles, deuxième moitié, et la fin du chapitre** (v0.53, `conception/forge.md`) : **35 cartes** (nouveau thème « forge »), **forger au bon moment**, vannes et vapeur ; 3 gros combats ; un nouveau personnage ; 9 cinématiques, 3 musiques ; démarrage deux fois plus rapide | ✅ v0.53 |
| **Musiques refaites** (v0.46, `conception/musiques.md`) : 24 morceaux joués par de vrais instruments enregistrés, lus en continu depuis la carte (outils nécessaires pour recompiler : FluidSynth, MuseScore General, ffmpeg) | ✅ v0.46 |
| **Musiques et bruitages** (v0.45, `conception/musiques.md`) : 23 musiques et 33 bruitages composés pour le jeu, une voix par personnage, réglages dans Menu → Options | ✅ v0.45 |
| **Chapitre 2 — dimension 3 : le Désert des Étoiles** (v0.33, `conception/dimension3.md`) : **30 cartes** de nuit éternelle (nouveau thème « etoiles », 26 tuiles : sable nocturne, abîme étoilé, tentes, obélisques, télescopes, étoiles tombées…) ; le peuple des **Veilleurs** (Lyse, l'Astronome Azur) et l'**Oasis de Minuit** ; **trois constellations** à reformer en **poussant les étoiles tombées** sur leurs socles (vérifiées par un solveur), **deux tracés** d'étoiles à parcourir dans l'ordre de leur éclat, les épreuves de tout le groupe ; Chaos laisse un **message dans le sable** (« il n'entend pas quand je pense à mon frère ») ; boss **l'Éclipse** ; le ciel se rallume ; lieux, peuple et textes : PROPOSITION | ✅ v0.33 |
| **Chapitre 2 — dimension 2 : la Forêt de Verre** (v0.32, `conception/dimension2.md`) : **30 cartes** de clairières dans une forêt de cristal (nouveau thème « verre », 27 tuiles : fourrés de verre, arbres-cloches, prismes, rayons dorés…) ; le peuple des **Sonneurs** (Cristelle, le Vieux Bourdon) et le village de **Carillon** ; **trois mélodies** à rejouer sur les arbres-cloches (leviers dans l'ordre d'un chant), **trois chemins de prismes** (circuits de lumière), les épreuves de tout le groupe (Léo, Élina, Kaël, Noam, Elior, Seth) ; dans les Racines, Chaos reprend le dessus une seconde et donne **sa bague d'argent** à Elior ; boss **la Brisure** ; la Grande Cloche chante de nouveau ; lieux, peuple et textes : PROPOSITION | ✅ v0.32 |
| **Chapitre 2 — dimension 1 : l'Archipel Suspendu** (v0.31, `conception/dimension1.md`) : on passe la première porte de la machine ; **Nox prend le contrôle de Chaos** avec ses propres pouvoirs, ses yeux deviennent **violets** (la couleur de la magie de Nox, nouvelle catégorie de sort « violet ») ; **30 cartes** d'îles flottantes (nouveau thème « archipel », 25 tuiles : ciel, falaises sous les îles, ponts de nuages, huttes, moulins, girouettes…) ; le peuple des **Ailés** (Aëlle, la Doyenne Céleste) ; **quatre girouettes** à relancer dans les Îles basses (Soren, Léo, Élina, Kaël) pour déployer le grand pont, **trois courants** à libérer (Elior, Seth, Noam) pour ouvrir le Nid ; Chaos apparaît trois fois, sa vraie voix perce une fois ; boss **le Héraut d'ombre** (une forme née de la magie de Nox) ; Chaos part vers la deuxième dimension et demande qu'on le suive ; lieux, peuple et textes : PROPOSITION | ✅ v0.31 |
| **Chapitre 2 — le dernier laboratoire et la machine** (v0.30, `conception/labo5.md`) : une trappe s'ouvre sur la Place des Cadrans (Ruines du Sablier) ; **15 cartes** ; la **Salle des sept serrures** réunit les épreuves de tout le groupe (Léo, Élina, Noam, Soren, Elior, Seth, et les portails de Kaël), leviers « des heures », **condensateur** relié aux quatre autres laboratoires, 3 circuits laser, la **dernière énigme**, le **dernier enregistrement** d'Angel ; boss **le Gardien du Temps** ; **la machine à voyager entre les dimensions se réveille** (cinématique) ; Chaos entend la voix de plus en plus. **Tous les laboratoires sont meublés** : 21 nouvelles tuiles (paillasses, bureaux, bibliothèques, caisses, bonbonnes, consoles, lampes, bobines Tesla, sabliers, engrenages, tableaux noirs, tuyaux, écrans, hublots, horloges, grilles et câbles au sol, ombre au pied des murs), placées automatiquement le long des murs et en îlots, sans jamais bloquer un passage ni un rayon ; salles et textes : PROPOSITION | ✅ v0.30 |
| **Chapitre 2 — laboratoire n° 4, sous le Champ des Paratonnerres** (v0.29, `conception/labo4.md`) : une trappe s'ouvre dans l'enclos du Champ des Paratonnerres (Plateau des Orages) ; **15 cartes** ; les **épreuves des élèves** (portails de **Kaël** pour franchir les fosses, **Élina** soigne une cuve fêlée, **Noam** apaise une ombre perdue), une **dynamo** pour le dernier circuit, **3 circuits laser**, une **énigme enregistrée** ; les **plans de la machine** (cinq portes, cinq dimensions) ; un quatrième enregistrement d'Angel ; Chaos entend quelque chose… ; boss **le Grand Conducteur** ; l'indice mène au **dernier laboratoire** (Ruines du Sablier) ; salles et textes : PROPOSITION | ✅ v0.29 |
| **Chapitre 2 — laboratoire n° 3, sous la Bouche du volcan** (v0.28, `conception/labo3.md`) : une trappe s'ouvre dans la Bouche du volcan des Forges de Basalte ; **15 cartes** ; les **épreuves des personnages** reviennent (bouclier d'Elior contre la vapeur, les trois foyers de Léo qui rallument le grand four, le cristal noir de Soren, Seth qui attire l'automate de garde), **3 circuits laser** (le dernier a besoin du grand four), une **énigme enregistrée** ; les notes d'Angel parlent du **royaume ancien** ; un troisième enregistrement de sa voix ; boss **la Grande Forgeuse** ; l'indice mène au laboratoire n° 4 (Plateau des Orages) ; salles et textes : PROPOSITION | ✅ v0.28 |
| **Chapitre 2 — laboratoire n° 2, sous le Lac-Miroir** (v0.27, `conception/labo2.md`) : une trappe s'ouvre sur l'îlot du lac de la Cité des Reflets ; **15 cartes** ; **vannes** qui vident l'eau, **leviers** à actionner dans l'ordre d'un reflet, **pompe** qui vide le Grand Bassin, **3 circuits laser**, une **énigme enregistrée** ; les notes d'Angel (dont une pour Chaos), sa voix ; boss **le Scaphandrier** ; l'indice mène au laboratoire n° 3 (Forges de Basalte) ; lieux, salles et textes : PROPOSITION | ✅ v0.27 |
| **Chapitre 2 — l'ouverture et le laboratoire n° 1** (v0.26, `conception/labo1.md`) : après « Fin du chapitre 1 », le jeu enchaîne sur le chapitre 2 ; **Chaos** (frère d'Angel, fiche de DidiKaria) attend le groupe dans le grand hall de la maison d'Angel, révèle les **cinq laboratoires** et la machine à voyager entre les dimensions, et ouvre la porte scellée du bureau ; **le laboratoire sous la maison : 15 cartes**, **circuits laser** (4, vérifiés par un solveur), le **générateur** à rallumer, une **énigme enregistrée** par Angel, ses **carnets** et sa **voix**, des expériences et des automates laissés seuls, boss **le Gardien du laboratoire** qui donne l'indice du laboratoire n° 2 ; nouveau thème de décor « labo », nouvel objet **Fiole d'Angel** ; Chaos partage une palette de sprite (la DS n'en a que 16) ; découverte de Chaos, salles et textes : PROPOSITION | ✅ v0.26 |
| **v0.25** : **plus de décors dans tous les mondes**, prologue compris (≈ 800 éléments semés par `outils/garnir_cartes.py`, sans jamais gêner un passage, un objet, un rocher ou un rayon) | ✅ v0.25 |
| **v0.24** : **l'histoire des cinq élèves** (PROPOSITION, à partir de leurs fiches) : Soren et sa famille exigeante (les Lices), Kaël et sa famille de savants (les Archives de l'Égide), Léo qui a toujours eu du mal à maîtriser son feu (la Salle du Mécanisme), Élina et la raison pour laquelle elle soigne (les Jardins suspendus) ; le passé de Noam reste mystérieux, comme le veut sa fiche (le Canal sec) ; **la carte des huit mondes** (Menu → « Mondes » : l'image en haut, l'état de chaque monde en bas) ; **plus de décors** dans les mondes 7 et 8 (charrettes, bacs à fleurs, jarres, obélisques, auvents) | ✅ v0.24 |
| **Monde 7 : le Bastion des Remparts** (Elior, PROPOSITION) : Haute-Garde, une ville fortifiée assiégée par une armée d'ombres ; **32 cartes** dont la **Citadelle** (6 salles) ; l'histoire de la ville (la capitaine Ysolde, l'étendard qu'Elior, costumier, recoud) et **deux souvenirs d'Elior** autorisés par DidiKaria : sa rencontre avec Angel au bar (le défi de boisson) et sa mère, paralysée et hospitalisée ; **Elior relève les bornes d'égide** (nouveau mini-jeu « Bouclier ») ; mini-boss le Bélier noir, boss le Briseur d'égides | ✅ v0.23 |
| **Monde 8 : les Ruines du Sablier** (Angel, PROPOSITION) : Ammaré, une cité du désert où le temps s'est arrêté ; **32 cartes** dont le **Palais du Sablier** (6 salles) ; **l'histoire d'Angel, Seth, Nox et Xavier** (l'École de Magie, le départ d'Angel sans sa raison, le meurtre et le renvoi, les emprisonnements) en souvenirs sépia ; **Angel brise les sceaux du temps** (nouveau mini-jeu « Sceaux », règle des yeux) ; mini-boss le Colosse des Heures, boss l'Horloge noire ; à la fin, la barrière de Nox tombe | ✅ v0.23 |
| Moteur v0.23 : les tuiles de décor propres à chaque monde sont chargées à la demande (on n'était plus limité à 224 tuiles) ; **correction** : une carte ne gardait que 8 sorties, et des passages de plusieurs villages (Haut-Tonnerre, Hautefonte, Clairefont, Grand-Place…) étaient perdus ; outil `outils/monde.py` qui relie et vérifie les grandes cartes | ✅ v0.23 |
| **Monde 6 : le Plateau des Orages** (Seth, PROPOSITION) : Haut-Tonnerre, le village des guetteurs de foudre, sous un orage sans pluie ; **15 cartes** dont la **Tour des Pluies** (4 salles) ; une histoire complète (le petit Tomas qui admire Seth, Tomas sauvé d'une sentinelle, la veillée où l'on remarque que Seth « était devant », la pluie qui revient, la pièce porte-bonheur) et **2 cinématiques** (avec de la pluie animée) ; **Seth provoque les sentinelles d'orage** (nouveau mini-jeu « Esquive ») ; **circuits de foudre** (pylônes, déflecteurs de cuivre, 5 énigmes vérifiées) ; 3 devinettes, quête du seau ; mini-boss le Colosse de cuivre, boss l'Œil de l'Orage ; accès par le cercle du Col de Basalte après la 5e ancre | ✅ v0.22 |
| **Prologue** avant l'écran titre : 7 images animées qui racontent le passé (École de Magie, Angel, Seth et Nox élèves de Xavier, départ d'Angel, renvoi de Nox et Seth, emprisonnements). Texte dans `histoire/intro.txt` (proposé, à valider). START ou « Passer » pour l'éviter | ✅ v0.9 |
| Portraits plus grands (96 × 96) et plus détaillés : iris striés, cils, ombre de la frange, reflets des cheveux, plis des vêtements | ✅ v0.9 |
| Temps de jeu compté et sauvegardé (affiché sur « Continuer ») ; test des fichiers rangés dans la ROM (NitroFS), affiché sur l'écran titre | ✅ v0.9 |
| **Portraits détaillés qui parlent** (14 personnages, 5 expressions) : la bouche bouge pendant que le texte s'écrit, les yeux clignent, la respiration soulève le buste | ✅ v0.8 |
| **Cinématiques** : 6 grandes images animées (panoramique, lueurs qui pulsent, particules, secousses, fondus) pour l'arrivée à la prison, l'évasion de Nox, sa menace, Seth en cellule, le scellement et la Carte de Téléportation | ✅ v0.8 (dessins proposés, à valider) |
| Bulles d'émotion (« ! », « ? », « … », note, colère, sueur) avec petit saut de surprise | ✅ v0.8 |
| Règle des yeux : pendant un sort, les yeux prennent la couleur du sort ; ils brillent si c'est leur couleur naturelle (commande `sort`, attaque de Xavier en combat) | ✅ v0.8 |
| Torches qui vacillent, barrières, runes et cristaux qui pulsent ; fondu au noir entre les lieux ; gardiens qui regardent autour d'eux | ✅ v0.8 |
| Combat : étincelles à l'impact, dégâts qui s'affichent, ennemi qui flotte et clignote, Xavier qui recule quand il est touché | ✅ v0.8 |
| Cartes en fichiers texte (`cartes/`), salles reliées, défilement, scènes scriptées (`cartes/evenements.txt`) | ✅ |
| Menu principal : « Nouvelle partie » (chapitre 1) et « Zone de test » (énigme + combat) | ✅ |
| Ennemi de la zone de test | ⚠️ provisoire (forme simple) |
| Musique et sons | ❌ à faire |
| Sauvegarde | ❌ à faire |
| Micro, fermeture de la console, jeu à plusieurs, bonus DSi | ❌ à faire |

## Commandes

Tout le jeu se joue **au choix** avec les boutons ou au stylet.

| Action | Boutons | Stylet |
|---|---|---|
| Se déplacer | Croix | Toucher une case de la mini-carte |
| Parler, examiner | A | Toucher le personnage sur la mini-carte, ou le bouton « Agir » |
| Faire avancer le texte | A | Toucher l'écran |
| Texte plus rapide | B maintenu | — |
| Attaquer (en combat) | A dans la zone verte | Toucher l'écran dans la zone verte |
| Esquiver (en combat) | B au signal « ! » | Bouton « Esquiver » au signal « ! » |

Si on appuie trop tôt pour esquiver, l'esquive est perdue pour ce tour :
il faut attendre le signal.

## Organisation des dossiers

```
histoire/     texte de l'histoire (UTF-8), jamais modifié par le jeu
cartes/       cartes des lieux et scènes scriptées (fichiers texte)
editeur/      éditeur graphique (page HTML autonome)
sons/         sons synthétisés (cloche.wav pour écouter sur PC)
personnages/  fiches des personnages, copies exactes de celles de DidiKaria (référence)
graphismes/   images PNG (tuiles et petits sprites : palette 16 couleurs, couleur 0 = transparente ;
              personnages : générés par outils/personnages.py)
conception/   règles de conception validées, planches de personnages, déroulé du chapitre 1
outils/       scripts de préparation (police, images, histoire)
source/       code C du jeu
source/gen/   fichiers générés automatiquement (ne pas modifier à la main)
```

## Éditeur graphique

Ouvre `editeur/editeur.html` dans **Chrome** ou **Edge** (Windows ou Mac), puis choisis
le dossier du projet. Tu peux :
- peindre les cartes avec les vraies tuiles du jeu, placer les personnages, coffres,
  panneaux, portes, sorties et déclencheurs ;
- écrire et réorganiser les répliques, avec un aperçu de la boîte de dialogue de la DS ;
- composer les scènes scriptées commande par commande ;
- vérifier tout le projet (scènes ou cartes introuvables, caractères non affichables…).

L'éditeur ne modifie que ce que tu changes : relu puis réenregistré sans modification,
chaque fichier reste identique octet pour octet (vérifié par `node outils/tester_editeur.js`).
Après tes modifications, lance `make` pour fabriquer la nouvelle ROM.

## Sauvegardes

La partie est enregistrée dans `angel_life_broken.sav` (fichier texte), sur la carte SD :
à côté du jeu sur une R4 (si le lanceur l'indique, sinon à la racine), ou sur la carte SD
de la DSi / 3DS en mode DSi. Si aucune carte SD n'est détectée, le menu l'indique.

## Titre du jeu

Le titre se règle à deux endroits : `source/jeu.h` pour l'écran titre, et
`GAME_TITLE` dans le `Makefile` pour le nom affiché dans le menu de la console.

## Compiler

Le projet utilise **BlocksDS v1.25.0**, un kit de développement DS libre.

1. Installer BlocksDS en suivant https://blocksds.skylyrac.net/docs/setup/
   (sous Windows : MSYS2 ou Docker ; sous macOS et Linux : paquets Wonderful).
2. Installer Python 3 et Pillow : `pip install pillow`.
3. Dans ce dossier, lancer `make`. Le fichier `AngelAndTheLifeBroken.nds` est créé.

## Tester

- **Émulateur** : melonDS. Pour tester le mode DSi, il faut y ajouter les
  fichiers système de la DSi.
- **3DS avec R4** : la ROM tourne en mode DS. Les fonctions propres à la DSi
  (caméras, SD interne) n'y sont **pas** disponibles. C'est normal : une R4
  lance toujours les jeux en mode DS.
- **Fonctions DSi** : il faut une DSi ou une 3DS avec TWiLight Menu++ lancé
  depuis la carte SD de la console.
