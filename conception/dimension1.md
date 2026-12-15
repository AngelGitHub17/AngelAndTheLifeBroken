# Chapitre 2 — Dimension 1 : l'Archipel Suspendu (v0.31)

Plan : `conception/dim1_plan.png` · Cartes : `cartes/dim1_*.txt` (générées par `outils/construire_dimension1.py`)
Textes : `histoire/chapitre2_dimension1.txt`

## Ce qui vient de DidiKaria
- Dès l'arrivée dans la première dimension, **Nox contrôle Chaos**. Il le fait avec **ses propres pouvoirs**.
- La magie de Nox est **violette**. D'après la règle des yeux, les yeux de Chaos deviennent violets. Le jeu a maintenant une catégorie de sort « violet » (`sort P_CHAOS violet`).
- Les thèmes des cinq dimensions sont validés.

## PROPOSITION : l'histoire
1. On passe la première porte depuis la machine. Chaos se retourne : ses yeux sont violets, et la voix de Nox parle par-dessus la sienne. Il part prendre la **pierre de vent** qui garde l'archipel en l'air, et les îles commencent à tomber.
2. **Aëlle**, messagère des Ailés, mène le groupe au **Bourg-des-Vents**. La **Doyenne Céleste** explique le chemin vers le **Nid du Vent** :
   - relancer les **quatre girouettes** des Îles basses (Soren, Léo, Élina, Kaël), ce qui déploie le grand pont du Port ;
   - libérer les **trois courants** du Jardin (Elior, Seth, Noam), ce qui ouvre la porte du Nid.
3. Chaos apparaît trois fois :
   - au Sommet des Courants, sa **vraie voix perce** : « Partez… » ;
   - sur la Corniche ;
   - au Sanctuaire, il répète « vous avez besoin d'entraînement », comme avant.
4. Boss : **le Héraut d'ombre**, une forme née de la magie de Nox (Nox n'a ni alliés ni serviteurs). La pierre est rendue et les îles remontent.
5. Chaos ouvre la porte vers la deuxième dimension. Sa vraie voix demande : « Suivez-moi. Pas pour lui. Pour moi. »

## Technique
- **Nouveau thème `archipel`** : 25 tuiles.
  - ciel, avec des falaises sous les îles qui se dessinent toutes seules ;
  - herbe, fleurs, chemin, ponts de nuages et de bois ;
  - arbres à plumes, arbustes, rochers, huttes, moulins, nids, lanternes, poteaux à rubans, étals, girouettes, socles ;
  - murs de marbre, courants d'air.
- **Les îles sont générées** à partir d'ellipses irrégulières. Les passages sont reliés à l'île la plus proche par un chemin ou un pont de nuages. Les ponts « à débloquer » s'allongent tout seuls jusqu'à toucher la terre des deux côtés.
- **Nouveaux ennemis** (formes d'ombre) : Plume d'ombre, Rafale d'ombre, le Héraut d'ombre (boss). Nouvel objet : Plume de vent.
