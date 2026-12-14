# Chapitre 1 — Monde 7 : le Bastion des Remparts (Elior)

DidiKaria l'a demandé le 14 décembre 2026 : les mondes 7 et 8, de 30 à 35 cartes chacun, qui racontent leur propre histoire **et un peu celle de nos personnages**. Le plan, les noms, les personnages, les quêtes et tous les textes sont des **PROPOSITIONS** à valider.

- Plan : `conception/remparts_plan.png` (32 cartes).
- Cartes : `cartes/remparts_*.txt`, générées par `outils/construire_remparts.py` (avec `outils/monde.py`).
- Textes : `histoire/monde7_remparts.txt`.
- Cinématiques : `remparts_siege`, `remparts_egide`, et deux souvenirs en sépia : `flash_bar`, `flash_mere`.

## Le passé d'Elior (éléments autorisés par DidiKaria le 14/12)

Tirés de la fiche d'Elior, et seulement eux :
- **La rencontre d'Angel et d'Elior dans un bar** (§10) : le défi de boisson, rien de plus. Souvenir déclenché à la taverne « La Chope du Guet », devant un concours entre soldats. Angel y a sa forme masculine. Chacun prétend avoir gagné ; « Après, ça ne te regarde pas. »
- **Sa mère, paralysée et hospitalisée** (§9) ; Angel connaissait déjà cette situation. Souvenir déclenché à la Maison des Soins, au chevet d'Agathe, une vieille femme qui ne peut plus bouger. Elior : « Ma mère était paralysée. Elle était à l'hôpital. Je n'en parle pas. » Angel : « Je sais. »

Restent cachés : le démon supérieur, la raison de sa méfiance, le mot « mari », ses cicatrices, et tous les secrets d'Angel. Son métier de **costumier** (fiche §3) sert à la quête de l'étendard.

## L'histoire (proposition)

**Haute-Garde** est une ville fortifiée protégée depuis des siècles par la **Grande Égide**, un dôme tissé dans ses remparts par les Gardiens de l'Égide. L'ancre est plantée au sommet de la **Citadelle** ; l'égide s'effiloche et une armée d'ombres assiège la ville.

Le fil rouge, c'est la confiance : la capitaine **Ysolde** se méfie des démons ; Elior, lui aussi, a du mal à faire confiance. « Alors on se comprend. »

1. **L'arrivée** (cinématique) : la ville assiégée, le dôme en lambeaux.
2. **Le Camp des Ombres** : Elior relève la première **borne d'égide** (nouveau mini-jeu « Bouclier »).
3. **La Porte de l'Ouest** : Seth provoque un soldat d'ombre ; la herse s'ouvre.
4. **Le Faubourg** (réfugiés) : la Porte du Milieu s'ouvre quand **3 bornes** tiennent et que Léo a rallumé **les 2 feux de guet**.
5. **La Ville Haute** : Ysolde demande **5 bornes** et que l'on rende courage aux soldats.
6. **L'étendard** : Mabel, la couturière, ne peut plus le refaire. Le drap rouge (la marchande du marché) et le fil d'argent (l'aqueduc, derrière l'éboulis de Soren) : **Elior le coud** (« C'est mon métier. Je suis costumier. ») ; on le hisse sur le grand mât.
7. **La Maison des Soins** : Élina soigne trois blessés ; puis Agathe, et le **souvenir de la mère d'Elior**.
8. **La Chope du Guet** : le défi de boisson, et le **souvenir du bar**.
9. **La Citadelle** (6 salles) : le Hall des Boucliers (rochers), la Salle des Herses (leviers), l'Armurerie noire (mini-boss **le Bélier noir**, Clé de la Citadelle), l'Escalier des Guetteurs (feux de Léo, portail de Kaël), la Chapelle de l'Égide (la veillée : « J'ai protégé des gens. C'est la seule chose que je sais faire. »), le Sommet (boss **le Briseur d'égides**).
10. **La fête** : Ysolde donne à Elior l'Insigne de la Garde. « Et si un jour tu veux t'engager… — J'ai déjà quelqu'un à protéger. »

On y arrive par le cercle du Plateau des Orages, une fois la 6e ancre détruite.

## Les 32 zones

| N° | Zone | Contenu |
|---|---|---|
| 1 | Cercle de la Lande | Arrivée (cinématique) |
| 2 | Camp des Ombres | 1re borne |
| 3 | Porte de l'Ouest | Seth provoque un soldat d'ombre |
| 4 | Faubourg | Réfugiés, garde |
| 5 | Lices | Instructeur |
| 6 | Marché des Réfugiés | La marchande (drap rouge) |
| 7 | Brèche du Nord | Soren dégage l'éboulis, 2e borne |
| 8 | Chemin de ronde ouest | 1er feu de guet (Léo) |
| 9 | Chemin de ronde est | 3e borne |
| 10 | Tour de guet | 2e feu de guet |
| 11 | Porte du Milieu | Herse (3 bornes + 2 feux) |
| 12 | Ville Haute | Le grand mât, les maisons |
| 13 | Maison des Soins | Élina soigne ; Agathe ; souvenir de la mère d'Elior |
| 14 | La Chope du Guet | Défi ; souvenir du bar ; devinette k1 |
| 15 | Caserne | Capitaine Ysolde ; devinette k3 |
| 16 | Atelier de Mabel | Elior coud l'étendard ; Lise |
| 17 | Armurerie de la ville | — |
| 18 | Ruelles | Vers les Archives |
| 19 | Maison de Lise | — |
| 20 | Jardin des Remparts | 4e borne |
| 21 | Douves | Portail de Kaël, rocher et plaque |
| 22 | Aqueduc | Soren ; le fil d'argent |
| 23 | Archives de l'Égide | Barnabé ; devinette k2 |
| 24 | Rempart du Sud | Seth ; 5e borne |
| 25 | Pont-levis | Baissé par Ysolde |
| 26 | Cour de la Citadelle | 6e borne : la porte du donjon |
| 27–32 | La Citadelle | Hall, Herses, Armurerie noire, Escalier, Chapelle, Sommet |

## L'histoire des élèves (v0.24, PROPOSITION)

DidiKaria a demandé le 14/12 : « tu peux créer l'histoire des élèves ». Les scènes partent de la section « Passé » des fiches :
- **Soren** (aux Lices, devant un instructeur trop dur) : sa famille exigeante ; « Chez moi, deuxième, c'est perdant. » ; « Mes parents voulaient que je sois le meilleur. Alors je suis devenu le plus fort. »
- **Kaël** (aux Archives) : sa famille, réputée pour ses connaissances magiques ; « Chez nous, on ne demandait pas "tu as réussi ?". On demandait : "tu as compris ?" » ; il réfléchit avant de parler pour ne jamais avoir l'air de ne pas savoir.
