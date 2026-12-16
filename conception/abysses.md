# Chapitre 3 — Monde 1 : les Abysses de Corail (v0.36)

Plan : `conception/abysses_plan.png` · Cartes : `cartes/abysses_*.txt` (générées par `outils/construire_abysses.py`)
Textes : `histoire/chapitre3_abysses.txt`

Thème validé par DidiKaria : une cité sous la mer, sous une grande bulle d'air.

## PROPOSITION : l'histoire
1. La machine dépose le groupe sur un récif, sous la **Grande Bulle** de **Nacrelle**. La Bulle rétrécit.
2. **Calen le Souffleur** explique qu'une silhouette noire a planté quelque chose dans la **Perle du Temple** : depuis, la Perle s'éteint, et la Bulle avec.
3. La porte du temple demande trois choses : les perles de la **cale de la Grande Épave**, celles du **Jardin des perles**, et le chant de la **Salle des échos**.
4. Épreuves de tout le groupe (grotte aux méduses, bassin des soins, arche de nacre, ombres du récif, tourbillon, sentinelles de corail).
5. Dans le temple : mini-boss **le Crabe noir**, puis boss **la Murène d'ombre** (des formes nées de la magie de Nox).
6. Chaos retire la **première Clé d'obsidienne** de la Perle. Léo parle par le lien mental. La Bulle se regonfle. Une porte de lumière mène au monde suivant (prochaine version).

## Technique
- **Nouveau thème `abysses`** : 28 tuiles (sable, coquillages, pavés de nacre, passerelles de corail, eau profonde animée, coraux, algues, maisons-coquillages, méduses lumineuses, épaves, ancre, oursins, conques, statues, perles et nacelles). On peut pousser les perles dans ce thème.
- Ennemis : Méduse d'ombre, Anguille d'ombre, Crabe d'ombre ; mini-boss le Crabe noir ; boss la Murène d'ombre. Objet : Perle de soin ; objet clé : Clé d'obsidienne (drapeau `cle_geole_1`).
- Cinématiques : `lien_mental`, `abysses_vue`, `cle_obsidienne`.
