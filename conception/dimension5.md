# Chapitre 2 — Dimension 5 : le Seuil Blanc (v0.35) — fin du chapitre 2

Plan : `conception/dim5_plan.png` · Cartes : `cartes/dim5_*.txt` (générées par `outils/construire_dimension5.py`)
Textes : `histoire/chapitre2_dimension5.txt`

De DidiKaria : thème validé (le Seuil Blanc) ; à la fin du chapitre, on **récupère Chaos**, qui révèle qu'un **autre de ses frères, Léo** (pas l'élève), connaîtrait un **sort de résurrection** qui pourrait ramener Angel. Chaos devient jouable après le chapitre.

## PROPOSITION : l'histoire
1. La porte de la Veilleuse mène au **Seuil** : un vide blanc où toutes les portes se rejoignent. Chaos, fatigué, prévient : « La dernière porte. La plus dangereuse. »
2. **Les miroirs de souvenirs** montrent des moments de ce chapitre vus par Chaos (le hall, la fiole, la bague, la voix de Nox). On apprend qu'il entendait Nox dès le laboratoire de l'orage. Aucun secret de sa fiche n'est révélé.
3. **Lumen**, la gardienne du Seuil, explique que Nox veut faire ouvrir à Chaos **la porte du Royaume ancien**. On la voit depuis le Belvédère, mais elle reste fermée : « Pas encore. »
4. Pour approcher la Porte, il faut :
   - reconstruire les deux **ponts de fragments** (on pousse les fragments sur leurs marques) ;
   - répondre à la **Grande Stèle** : les portes dans l'ordre du voyage ;
   - réussir les épreuves de tout le groupe.
5. **Le Cercle** : combat scripté contre Chaos. Elior lève la bague et lui rappelle qui il est. Chaos pense à son frère, ce que Nox ne peut pas entendre, et ses yeux redeviennent noirs. La magie de Nox sort de lui et prend forme : **l'Emprise de Nox** (une forme d'ombre, pas un serviteur).
6. **Boss : l'Emprise de Nox.** Une fois vaincue, Chaos est libre : il remet la bague et **rejoint l'équipe**.
7. **Le Chemin du retour** : Chaos révèle qu'il a un autre frère, **Léo**, qui connaîtrait un sort de résurrection. L'élève Léo : « Léo ?! » — « Un autre Léo. Pas toi. » Rien d'autre n'est dit : ni où il est, ni rien de son passé.
8. « Fin du chapitre 2 », sauvegarde, puis la porte blanche ramène à la maison d'Angel.

## Technique
- **Nouveau thème `seuil`** : 24 tuiles (sol blanc, vide, colonnes, fragments, stèles, lampes, miroirs, arbres blancs, porte du Royaume, magie violette…). On peut pousser les fragments dans ce thème.
- **Combat scripté** `chaos_d5` ; **boss** l'Emprise de Nox (1300 PV) ; ennemis Souvenir d'ombre, Gardien corrompu ; objet Larme de lumière.
- Fin : `groupe_ajouter P_CHAOS`, drapeaux `chaos_rejoint` et `chapitre_2_fini`, cinématiques `seuil_vue`, `chaos_libere`, `fin_chapitre_2`, retour à `manoir_hall` (entrée `chapitre2_fin`).
