# Le combat depuis la v0.42

Demande de DidiKaria (22/12/2026) : « améliore tout le jeu, graphisme, système de combat pour que ce soit le plus jouable possible ». Les choix ci-dessous sont des PROPOSITIONS.

## Ce qui a changé
- **Équilibre refait.** L'équipe arrivait au niveau 134 dans les Canyons (le jeu plafonne à 99) et plus rien n'était dangereux. Les 118 ennemis et la courbe d'expérience sont recalculés par `outils/equilibrer.py` : environ niveau 5 après Brumevent, 24 au château, 36 à la fin du chapitre 2, 48 à la Geôle. Une ancienne sauvegarde est convertie : même expérience, nouveau niveau.
- **Bond ou frappe, un vrai choix.** Le bond fait plus mal à ce qui vole ; la frappe brise les cuirasses.
- **Repères de rythme.** Un cercle se referme à l'endroit où il faut réagir et devient doré au bon moment.
- **L'Élan.** Chaque geste réussi remplit une jauge ; pleine, elle lance un assaut de six coups (bouton Élan, ou L / R) : appuyer sur la lettre affichée.
- **La rage des boss.** Sous 40 % de ses PV, un boss devient plus rapide et fait tomber une **pluie d'ombre** : riposter quand chaque cercle se ferme.
- **Reprendre courage.** Après une défaite, la tentative suivante contre le même groupe est un peu plus douce (15 % de dégâts en moins par essai, 45 % au plus).
- **Souffle.** Après une victoire : 15 % des PV et un peu de PE.
- Barres de vie, ennemis en relief avec contour, 10 nouvelles silhouettes, boss agrandis, pas de question « quel ennemi ? » quand il n'en reste qu'un ; X = attaque d'équipe.
- Sur la carte, l'ennemi montre ce qu'il est : ombre, créature volante, bête, armure ou boss couronné.

## Vérification
Le vrai code de combat a été joué par un joueur automatique contre tous les boss et un combat normal de chaque zone, 30 fois chacun, à trois niveaux d'adresse : un bon joueur (85 % de gestes réussis) gagne toujours ; un joueur moyen (55 %) gagne presque toujours ; un débutant (25 %) perd contre certains boss, d'où « Reprendre courage ». Ce n'est pas un test par un humain.
