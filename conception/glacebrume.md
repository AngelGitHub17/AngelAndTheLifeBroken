# Chapitre 3 — Monde 2 : Glacebrume (v0.37)

Plan : `conception/glacebrume_plan.png` · Cartes : `cartes/glacebrume_*.txt` (générées par `outils/construire_glacebrume.py`)
Textes : `histoire/chapitre3_glacebrume.txt`

Thème validé par DidiKaria : un pays de neige éternelle (lacs gelés, aurores, village de chasseurs).

## PROPOSITION : l'histoire
1. Le groupe arrive dans une brume de glace si épaisse qu'on n'y voit rien. Le village de **Hautegivre** vit enfermé.
2. **L'Ancienne Ysolde** explique que la brume est née au **Cœur du Glacier**, où quelqu'un a planté une chose noire et froide.
3. La porte du Glacier demande trois choses : les blocs des deux **Glissades** sur leurs marques, et l'**aurore** réveillée à l'Observatoire.
4. Épreuves de tout le groupe (grotte de givre, source chaude, crevasses, arche de givre, ombres dans la neige, blizzard, sentinelles de glace).
5. Dans le Glacier : mini-boss **le Loup noir**, puis boss **le Colosse de givre**.
6. Chaos prend la **deuxième Clé d'obsidienne**. Léo parle par le lien mental. La brume se lève ; l'aurore revient au Sommet. Une porte de lumière mène au monde suivant (prochaine version).

## Technique
- **Nouveau thème `glace`** : 31 tuiles (neige, traces, chemin, pont de glace dans les deux sens, eau glacée, sapins, chalets, lanternes, traîneau, cairns, glaçons, totems, statues de glace, sol de glace lisse, blocs et marques).
- **Nouvelle mécanique : les blocs de glace glissent** jusqu'à un obstacle (ou s'arrêtent sur leur marque). Vérifié par un solveur (`glissades()` dans le constructeur).
- **Nouvelle ambiance : la neige** qui tombe, et une lumière pâle tant que la brume n'est pas levée.
- Ennemis : Loup d'ombre, Harfang d'ombre, Givrelin d'ombre ; mini-boss le Loup noir ; boss le Colosse de givre. Objet : Infusion chaude ; objet clé : Clé d'obsidienne (drapeau `cle_geole_2`).
- Cinématiques : `glacebrume_vue`, `aurore`.
