# Chapitre 2 — Dimension 3 : le Désert des Étoiles (v0.33)

Plan : `conception/dim3_plan.png` · Cartes : `cartes/dim3_*.txt` (générées par `outils/construire_dimension3.py`)
Textes : `histoire/chapitre2_dimension3.txt`

Thème validé par DidiKaria : une nuit éternelle, où l'on avance en reformant des constellations.

## PROPOSITION : l'histoire
1. La porte du clocher de la Forêt de Verre mène dans un désert nocturne dont le ciel est vide. Nox, à travers Chaos, a **décroché les étoiles**. Quand Elior montre la bague, Chaos détourne les yeux.
2. **Lyse**, une Veilleuse (les Veilleurs guident les caravanes grâce aux étoiles), mène le groupe à l'**Oasis de Minuit**. Là, l'**Astronome Azur** explique comment rejoindre l'**Observatoire du Zénith**.
3. Il faut d'abord rallumer **trois constellations** (la Lyre, le Chariot, la Couronne) **en poussant les étoiles tombées** sur leurs socles. Viennent ensuite les **Dalles du ciel**, où l'on retrace les constellations à pied, dans l'ordre de leur éclat.
4. Dans le canyon, Chaos a écrit dans le sable : « NE LÂCHEZ PAS. GARDEZ LA BAGUE. IL N'ENTEND PAS QUAND JE PENSE À MON FRÈRE. » Il se sert du souvenir d'Angel pour échapper à Nox.
5. Le boss est **l'Éclipse**. Une fois vaincue, les étoiles remontent dans le ciel. Avant de franchir la porte suivante, Chaos résiste plus longtemps que les autres fois : « Je pense à lui tout le temps. »

## Technique
- **Nouveau thème `etoiles`** : 26 tuiles.
  - sable nocturne, abîme étoilé avec un bord sous le sable ;
  - cactus de cristal, dunes, rochers, tentes, lanternes, obélisques, astrolabes, télescopes, carte du ciel ;
  - étoiles tombées et leurs socles, éteints ou allumés.
  - On peut **pousser des rochers** dans ce thème : ici, ce sont les étoiles tombées.
- **Nuit éternelle** : la lumière est bleutée en permanence.
- Les trois constellations sont **vérifiées par le solveur de poussée** du monde 3.
- **Nouveaux ennemis** (formes d'ombre) : Poussière d'ombre, Petite éclipse, l'Éclipse (boss). Nouvel objet : Poussière d'étoile.
