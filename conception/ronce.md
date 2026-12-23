# Chapitre 4, monde 7 — Le Royaume des Ronces (v0.50)

**Validé par DidiKaria** : ce monde (un palais endormi sous les roses), sa place dans le chapitre, « ouvrir et refermer les ronces ».
**PROPOSITION** : tout le reste (la reine Églantine, Lisière, les rosiers, les rêves, les combats et les paroles).

## L'idée
Au printemps, l'éclat ouvrait les roses. Devenu violet, il ne les laisse plus s'arrêter : les ronces ont fermé le palais, et leur parfum endort. Mais ce n'est pas un sort jeté contre la reine : elle a eu peur, et elle a tout fermé elle-même, pour protéger son peuple. Elior, le Démon Protecteur, est le seul à la comprendre : « Protéger, ce n'est pas fermer. C'est rester à côté pendant que c'est ouvert. »

## Ce qu'il y a de nouveau à jouer
**Les roses en pot** : les pétales ouvrent toutes les ronces de leur couleur, et le pot referme celles de la sienne. On ne peut jamais rester coincé (vérifié par calcul).

## Les quatre grands rosiers : quatre rêves
| Rosier | Qui s'endort | Ce qui se dit |
|---|---|---|
| Est | Léo | Un jour normal, en classe |
| Midi | Soren | Il a tout gagné, et personne à qui le montrer |
| Couchant | Angel | Tout est réparé, et on lui a gardé une place |
| Nuit | Elior | Il ne dort pas : les huit autres montent la garde pour lui |

## Les combats (niveau visé : 62)
Rose affamée, Guêpe d'ombre, Hérisson d'épines ; mini-boss **le Chevalier d'épines** ; boss **la Mère des Ronces**.

## Moteur (v0.50) : la mémoire
Tous les textes du jeu (850 Ko) étaient chargés au démarrage : la mémoire était pleine, et les cinématiques ne s'affichaient plus. Seul un index reste maintenant en mémoire ; chaque scène et chaque événement est lu au moment voulu (`source/histoire.c`, `source/exploration.c`).
