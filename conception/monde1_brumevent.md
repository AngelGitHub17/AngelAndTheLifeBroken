# Chapitre 1 — Monde 1 : l'Archipel de Brumevent

Le 7 décembre 2026, DidiKaria a validé l'idée : « Absolute Cinema, tu gardes ce que tu as imaginé ».

**Ce qui est validé :**
- **Le fil rouge** : le château de Nox est protégé par une barrière d'ombre ancrée dans 8 mondes. Chaque ancre détruite affaiblit la barrière.
- **Les 8 mondes** :
  1. Archipel de Brumevent (Kaël)
  2. Forêt de Cendrelune (Léo)
  3. Cité des Reflets (Noam)
  4. Vallée des Sources (Élina)
  5. Forges de Basalte (Soren)
  6. Plateau des Orages (Seth, pouvoirs scellés)
  7. Bastion des Remparts (Elior)
  8. Ruines du Sablier (Angel)
- Ensuite vient le château de Nox.

Le plan détaillé, les noms (Venteclair, les Ventois…) et tous les dialogues sont des **PROPOSITIONS**.

## Comment on y va

Quand Elior a rejoint le groupe, Angel explique la barrière et les ancres. Le cercle du jardin emmène ensuite le groupe dans l'archipel (`maison_vers_mondes`, PROPOSITION).

## Les 5 lieux (plan : `conception/brumevent_plan.png`)

| N° | Lieu | Contenu |
|---|---|---|
| 1 | Île du Cercle | Arrivée, phare et son gardien, longue-vue (on voit le temple) |
| 2 | Venteclair | Village des moulins : doyenne, marchand, meunière, enfant, vieil homme, pêcheur de nuages, auberge. Le **moulin d'Aude** abaisse le pont du nord |
| 3 | Îlots épars | Îles séparées par le vide. **3 paires de pierres de passage** que Kaël relie. Un moulin abaisse le pont de l'est. Un îlot secret cache un coffre |
| 4 | Falaises du Vent | **Énigme des trois moulins** : est, puis nord, puis ouest, d'après la stèle. Un mauvais ordre fait retomber le vent. Le dernier moulin abaisse le pont des vents |
| 5 | Temple des Quatre Vents | **Porte à code** : l'âge des vents, du plus jeune au plus vieux (Sud 1, Est 2, Ouest 4, Nord 7 → 1247). Ensuite, le gardien d'ombre, puis la **première ancre détruite**. Retour au village pour la fête |

## Mini-jeux tactiles

- **Portail de Kaël** : toucher une pierre de passage, puis tracer au stylet un chemin de la rune de gauche à celle de droite, en passant par celle du milieu, sans lever le stylet. Une fois relié, le portail reste ouvert.
- **Souffle** : pour relancer un moulin, on souffle dans le micro de la DS. On peut aussi **frotter l'écran avec le stylet**, pour que ce soit jouable partout, même sans micro.

## v0.15 : « fait plus pour avoir le temps nécessaire » (7/12)

**5 nouveaux lieux** : auberge du Vent-Doux, maison du pêcheur, phare, Jardins suspendus (par un pont depuis l'îlot de l'ouest) et Grotte des Échos (sous les falaises).

**5 quêtes :**

| Quête | Ce qu'il faut faire | Récompense |
|---|---|---|
| Le cerf-volant de Lili | Le retrouver dans les Jardins suspendus | Ruban porte-bonheur |
| La laine de brume | Ramasser 5 flocons de brume pour le pêcheur (sa femme dit où chercher) | Mèche de laine de brume |
| La lanterne du phare | Utiliser la mèche pour rallumer la lanterne | Longue-vue du phare |
| La soupe du Vent-Doux | Trouver la pomme d'altitude (énigme de Tobias), le sel de nuage (grotte) et l'herbe des falaises | Soupe du Vent-Doux |
| Les chapeaux de Firmin | Après l'ancre : retrouver 3 chapeaux emportés par le vent | Carte des vents |

**10 énigmes des Ventois**, à choix multiples, façon devinettes. Les résoudre toutes rapporte la Médaille des Quatre Vents (doyenne). Les questions, les réponses et les récompenses sont des PROPOSITIONS.

**Grotte des Échos** : interrupteurs dans l'ordre 3, 1, 2. L'écho répète à l'envers.

**Combats** : brume d'ombre (falaises), corbeau d'ombre (jardins), chauve-souris d'ombre (grotte), gardien d'ombre (temple).

## Durée (estimation honnête)

Pour un premier passage, en lisant tout, en cherchant les énigmes et en finissant les quêtes, on est **autour de 2 h** (environ 270 répliques, 10 lieux, 15 énigmes et mini-jeux, 4 combats).

Il reste encore beaucoup pour atteindre ~7 h, la cible d'un monde sur 72 h de chapitre. Le plus gros gain viendra du **vrai système de combat** (tour par tour à plusieurs, façon RPG d'action) : chaque combat sera plus long et il y en aura plus. Viendront ensuite de nouvelles quêtes, un donjon plus profond et des objets utiles en combat.

## Mémoire

La ROM fait 2,7 Mo sur les 4 Mo de la DS. Il faudra bientôt lire les cartes et les textes depuis les fichiers de la ROM (NitroFS), monde par monde.

## v0.16 : combat d'équipe et donjon de fin de zone (7/12)

Demande de DidiKaria : « oui vas-y, oublies pas aussi de mettre des donjons qui finiraient la zone ». Tout ce qui suit est une PROPOSITION.

**Le combat (source/combat.c, source/equipe.c)**
- **Équipe** : 3 héros (le chef et les 2 premiers du groupe) contre 1 à 3 ennemis. L'ordre des tours dépend de la vitesse.
- **Actions** : Attaque, Sort (coûte des PM), Objet, Fuir. On ne peut pas fuir un boss.
- **Attaque en rythme** : un cercle se resserre ; il faut toucher l'écran quand il passe sur la cible.
  - « Excellent » donne 160 % des dégâts et une seconde frappe (enchaînement).
  - « Bien » donne 100 %, « Raté » 50 %.
- **Parade** : quand un ennemi attaque, on touche « Parer » quand le cercle passe sur le vert. Une parade réussie annule les dégâts.
- **Sorts** (un par personnage) :

| Personnage | Sort | Effet |
|---|---|---|
| Xavier | Lumière | Dégâts sur un ennemi (angélique) |
| Kaël | Distorsion | Dégâts sur tous les ennemis |
| Léo | Flammèche | Gros dégâts sur un ennemi |
| Noam | Voile d'ombre | L'attaque ennemie baisse |
| Élina | Soin | Soigne un allié (magie de soin) |
| Soren | Éclat | Très gros dégâts (démoniaque) |
| Angel | Petit sort | Peu coûteux, car il préfère les petits pouvoirs |
| Elior | Bouclier | L'équipe prend moitié moins de dégâts |
| Seth | Provocation | Ses pouvoirs sont scellés : il attire les coups et encaisse |

- **Progression** : niveaux et expérience. Tout le groupe progresse, même ceux qui ne combattent pas. Monter de niveau soigne.
- **Après le combat** : les PV restent, et le cristal soigne. Les héros K.O. se relèvent avec 1 PV.
- **Défaite** : on recommence le combat, soigné.
- **Objets** : Baie de brume (+12 PV), Graine de nuage (+8 PM), Soupe du Vent-Doux (+20 PV à toute l'équipe), Plume de vent (relève un allié). Les ennemis laissent parfois des baies et des graines.
- **Ennemis** : Brume, Corbeau, Chauve-souris, Sentinelle de brume (mini-boss), Gardien d'ombre (boss, attaque de zone).

**Le donjon du Temple des Quatre Vents (fin de la zone)**

| Salle | Ce qu'on y fait |
|---|---|
| 1. Grand hall | Porte à code (âge des vents), cristal, grand escalier |
| 2. Galerie des Courants | Deux murs de vent. Le moulin de chaque zone fait tomber le mur suivant. Petite clé pour la porte du haut. 2 combats |
| 3. Salle des Passerelles | Plateformes dans le ciel, portail de Kaël, énigme des 4 dalles (Sud, Est, Ouest, Nord). Mini-boss : la **Sentinelle de brume**, qui donne la Clé des vents |
| 4. Sommet des Vents | Cristal, porte scellée (Clé des vents), boss : le **Gardien d'ombre** et deux brumes. L'ancre est détruite, puis fête au village |

**Pour les 7 autres mondes** : chacun finira par un donjon construit de la même façon : plusieurs salles, une mécanique propre au monde, un mini-boss qui donne la clé du boss, puis le boss qui garde l'ancre.

## v0.17 : combats « comme un RPG d'action » (7/12)

DidiKaria a demandé des combats « plus jouables comme un Mario & Luigi ». Le système a été refait, sans copier les règles de ces jeux. Le détail est en tête de `source/combat.c`.

- **Chaque héros a son bouton** : A, B, X, ou toucher sa carte sur l'écran du bas. On choisit les 3 héros dans Menu → Équipe.
- **Bond** : appuyer au moment où le héros touche l'ennemi le fait rebondir, jusqu'à 3 fois.
- **Frappe** : maintenir le bouton, puis lâcher quand l'aura brille.
- **Attaque d'équipe** (coûte des PE) : une boule d'énergie passe 5 fois d'un héros à l'autre. Il faut appuyer sur le bouton de celui qui la reçoit, au bon moment. La puissance va de 50 % à 175 %.
- **Défense : on lit l'ennemi.**
  - **Ruée** : sauter au bon moment. Si on retombe dessus, c'est un contre.
  - **Piqué** : riposter au contact.
  - **Onde** : chaque héros saute quand elle passe sous lui.
  - **Projectile** : le renvoyer à l'arrivée.
  - Certains ennemis **feintent** un faux départ.


## v0.18 : 15 zones (7/12)

Deux nouvelles zones extérieures (**PROPOSITIONS**), pour 15 cartes en tout :
- **14. Le Récif des nuages** (pont à l'ouest du Quai) : îlots, portail de Kaël, l'**Œuf de nuage**.
- **15. Le Nid des grands oiseaux** (chemin à l'est des Falaises) : rapporter l'œuf au nid → plumes de vent et graine de nuage (quête « l'Œuf de nuage »), combats plus durs.

## v0.20 : l'histoire de Brumevent (8/12 : « que les 2 autres mondes puissent avoir aussi une histoire »)

Tout ce qui suit est une **PROPOSITION**. Le fil rouge, c'est **Kaël** : il relie les endroits, dans un archipel dont les îles s'éloignent et dont les habitants ne peuvent plus se voir.

- **Cinématique d'arrivée** (`brumevent_archipel`) : l'archipel immobile, sans vent, et la tache noire sur le temple.
- **Le doute de Kaël** (sur les Îlots) : il n'a jamais tracé de portail au-dessus du vide. Xavier l'encourage : « Une rune après l'autre. »
- **La veillée de Venteclair** : elle a lieu après le moulin des îlots, en revenant au village. Kaël avoue qu'il a eu peur à chaque pierre. Angel : « C'est ça, le courage. Pas l'absence de peur. » Kaël comprend à quoi servent ses portails ici : à ce que les gens puissent se revoir.
- **La fresque du temple** raconte la légende des Quatre Vents. Brumevent était une seule île, brisée par une tempête ; trois vents ont rapproché les morceaux. Le plus jeune, le Vent du Sud, fait tourner les moulins pour que les enfants n'aient plus peur du vide.
- **Après l'ancre** : la cinématique `brumevent_vent` montre le vent qui revient. Puis le Vent du Sud apparaît, comme une enfant de brise : l'ombre l'avait enfermée, et les grands vents s'étaient tus pour ne pas souffler sans elle. Elle remercie « le garçon qui relie ».
- **La fête** : un Ventois retrouve sa sœur, et Kaël conclut : « Relier les gens, c'est à ça que servent les portails. »
