# Chapitre 3 — Monde 5 : la Jungle des Titans (v0.40)

Plan : `conception/jungle_plan.png` · Cartes : `cartes/jungle_*.txt` (générées par `outils/construire_jungle.py`)
Textes : `histoire/chapitre3_jungle.txt`

Thème validé par DidiKaria : une jungle immense qui a recouvert les ruines de statues géantes (lianes, cascades, temples).

## PROPOSITION : l'histoire
1. La jungle se fane : les feuilles jaunissent et tombent, les fruits ne mûrissent plus. Le village de **Canopée** vit entre les racines géantes.
2. **Kalo**, le jeune chef, explique qu'une silhouette noire a planté quelque chose dans le cœur de pierre du **Grand Titan**, la statue qui fait pousser la jungle.
3. La porte du Titan demande trois choses : les **blocs du Titan** des deux salles remis à leur place, et la **Fresque des saisons** lue dans l'ordre de l'année.
4. Épreuves de tout le groupe (grotte aux torches, source de vie, grande cascade, racines géantes, ombres de la jungle, orage, sentinelles de pierre). Le petit Pépin a vu une fleur repousser.
5. Dans le Titan : mini-boss **la Panthère noire**, puis boss **le Titan d'ombre**.
6. Chaos prend la **cinquième Clé d'obsidienne**. Léo dit par le lien mental que Nox est en colère. Le cœur de pierre se remet à battre, et la jungle reverdit. Une porte de lumière mène au dernier monde (prochaine version).

## Technique
- **Nouveau thème `jungle`** : 31 tuiles (herbe, feuilles tombées, dalles anciennes, ponts de corde dans les deux sens, rivière animée, arbres géants, fougères, rochers moussus, huttes, torches, têtes de Titans tombées, fleurs géantes, colonnes brisées, statues, fresques, dalles du temple, blocs et marques). Ambiance : pétales (feuilles qui tombent) ; lumière jaunie tant que la jungle se fane.
- Ennemis : Serpent d'ombre, Scarabée d'ombre, Perroquet d'ombre ; mini-boss la Panthère noire ; boss le Titan d'ombre. Objet : Fruit de vie ; objet clé : Clé d'obsidienne (drapeau `cle_geole_5`).
- Cinématique : `jungle_vue`.
