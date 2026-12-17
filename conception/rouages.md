# Chapitre 3 — Monde 3 : Rouages (v0.38)

Plan : `conception/rouages_plan.png` · Cartes : `cartes/rouages_*.txt` (générées par `outils/construire_rouages.py`)
Textes : `histoire/chapitre3_rouages.txt`

Thème validé par DidiKaria : une ville d'horlogers et de machines.

## PROPOSITION : l'histoire
1. **Engrenville** est arrêtée à **midi moins une** : les machines sont figées et les habitants ralentis, depuis qu'une silhouette noire est montée dans la **Grande Horloge**.
2. **Maîtresse Opaline** et son automate **Bouton** bougent encore, grâce à leurs propres ressorts.
3. La porte de l'horloge demande trois choses : les caisses des deux **entrepôts** sur leurs marques, et les cadrans de la **Salle des cadrans** dans l'ordre de la journée.
4. Épreuves de tout le groupe (fourneaux, fontaine d'huile, ascenseurs, presse, ombres des rouages, tempête de vapeur, sentinelles de cuivre).
5. Dans la Grande Horloge : mini-boss **l'Automate noir**, puis boss **le Mécanisme d'ombre**.
6. Chaos prend la **troisième Clé d'obsidienne**. Léo parle par le lien mental. Le temps repart : toutes les horloges sonnent midi. Une porte de lumière mène au monde suivant (prochaine version).

## Technique
- **Nouveau thème `rouages`** : 34 tuiles (tôle rivetée, grilles, rails, passerelles dans les deux sens, fosse aux engrenages, engrenages, tuyaux, ateliers, lampadaires et chaudières, établis, automates, évents de vapeur, pendules, ressorts, cadrans, parquet, caisses et marques).
- Ennemis : Rouage d'ombre, Ressort d'ombre, Coucou d'ombre ; mini-boss l'Automate noir ; boss le Mécanisme d'ombre. Objet : Huile de soin ; objet clé : Clé d'obsidienne (drapeau `cle_geole_3`).
- Cinématique : `rouages_vue`.
