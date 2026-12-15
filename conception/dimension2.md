# Chapitre 2 — Dimension 2 : la Forêt de Verre (v0.32)

Plan : `conception/dim2_plan.png` · Cartes : `cartes/dim2_*.txt` (générées par `outils/construire_dimension2.py`)
Textes : `histoire/chapitre2_dimension2.txt`

Thème validé par DidiKaria : des arbres de cristal qui sonnent, des énigmes de sons et de lumière. Nox contrôle toujours Chaos (magie violette).

## PROPOSITION : l'histoire
1. Au Nid du Vent, on franchit la porte de lumière qui a remplacé la pierre de vent. On arrive dans une forêt de verre fendue de violet. Chaos ne se souvient plus d'avoir demandé qu'on le suive. Nox a fait taire la **Grande Cloche**, et sans elle, la forêt se brise.
2. Les **Sonneurs** sont un peuple de verre qui parle en tintant. **Cristelle** guide le groupe jusqu'au village de **Carillon**, où le **Vieux Bourdon** explique ce qu'il faut faire.
3. Il faut rejouer les **trois mélodies** des bois du sud, sur des arbres-cloches à quatre leviers. Une petite cloche fredonne la mélodie dans chaque salle. On rencontre aussi les épreuves de Léo et d'Élina.
4. Puis on suit le **Chemin des Prismes** (trois circuits de lumière, Kaël, Noam) et on descend dans les **Racines** (Elior, Seth).
5. Dans les Racines, **Chaos reprend le dessus** quelques secondes. Il donne **sa bague d'argent** à Elior : « Si un jour je ne me reconnais plus… montre-la-moi. » C'est une piste pour sa libération à la fin du chapitre.
6. On entre dans la **Grande Clairière** quand les trois mélodies sont jouées. Le boss est **la Brisure**, une forme née du silence de Nox. La Grande Cloche chante de nouveau. Chaos ouvre la porte de la troisième dimension, après un regard vers la bague.

## Technique
- **Nouveau thème `verre`** : 27 tuiles.
  - mousse de cristal, fleurs, chemins, fourrés de verre ;
  - arbres de verre, arbres-cloches, huttes de verre, lanternes à lucioles, racines ;
  - fissures violettes, Grande Cloche ;
  - pour les prismes : émetteur, cristaux cibles, miroirs et rayons dorés.
- Les miroirs se tournent aussi dans ce thème.
- **`outils/dimension_commun.py`** regroupe les outils des dimensions : terrain, chemins, ponts ou passages qui s'ouvrent avec un drapeau, et décor qui ne bloque rien. Les sorties peuvent maintenant être fermées par le fourré jusqu'à la fin d'une épreuve.
- **Nouveaux ennemis** (formes d'ombre) : Éclat d'ombre, Écho d'ombre, la Brisure (boss). Nouvel objet : Éclat chantant.
