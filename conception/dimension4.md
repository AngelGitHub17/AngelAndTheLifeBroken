# Chapitre 2 — Dimension 4 : le Pays Géant (v0.34)

Plan : `conception/dim4_plan.png` · Cartes : `cartes/dim4_*.txt` (générées par `outils/construire_dimension4.py`)
Textes : `histoire/chapitre2_dimension4.txt`

Thème validé par DidiKaria : le groupe est devenu minuscule dans une maison immense.

## PROPOSITION : l'histoire
1. La porte du Zénith mène sur le carrelage d'une cuisine géante. Une **géante** dort à l'étage. Chaos a **éteint sa Veilleuse**, et ses cauchemars envahissent la maison sous forme d'ombres violettes.
2. Le **Petit Peuple des Menus** vit caché dans la maison. **Pépin** guide le groupe jusqu'au **Bourg du Placard**, où **Grand-Mère Bobine** explique le chemin : salle à manger, salon, escalier, chambre.
3. La porte de la chambre a trois serrures, inventées par la géante quand elle était petite :
   - le **tiroir à sucre** : on pousse les morceaux sur leurs marques ;
   - le **coffre à jouets** : les dés, du plus petit au plus grand ;
   - le **piano** : la berceuse de la géante.
4. **Le combat contre Chaos**, sur l'étagère haute, est un combat scripté. Elior lève la bague, et le poing de Chaos s'arrête. Chaos refuse de frapper (« NON ! »), retient Nox et laisse passer le groupe : « Rallumez-la. Moi, je vais essayer de le retenir. »
5. Sur la table de nuit, Chaos, épuisé, est repris par Nox. Le boss est **le Cauchemar**. Une fois vaincu, la Veilleuse se rallume.
6. Chaos ouvre la **dernière porte, le Seuil Blanc** : « Là-bas, ce sera lui ou moi. Gardez la bague près de vous. »

## Technique
- **Nouveau thème `geant`** : 28 tuiles.
  - plancher, carrelage, tapis, un fil comme chemin, une règle comme pont, le vide jusqu'au sol ;
  - bobines, dés à coudre, boutons, maisons en boîtes d'allumettes, bougies, tasses, dés, piles de livres, crayons, montre, épingles ;
  - morceaux de sucre et leurs marques.
  - On peut pousser les morceaux de sucre dans ce thème.
- **Combat scripté contre Chaos** (`chaos_d4`) : il suit les mêmes règles que le combat final contre Nox.
- **Nouveaux ennemis** (formes d'ombre) : Miette d'ombre, Araignée d'ombre, le Cauchemar (boss) ; Chaos en adversaire. Nouvel objet : Miette de gâteau.
