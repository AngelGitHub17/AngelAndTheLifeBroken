FORMAT DES CARTES (cartes/*.txt)
================================
(Ce fichier .md n'est pas intégré au jeu : seuls les fichiers .txt le sont.)

lieu: Nom affiché du lieu
entree NOM X Y DIRECTION                 point d'arrivée (DIRECTION : haut, bas, gauche, droite)
sortie X Y CARTE ENTREE                  marcher sur la case X,Y emmène vers CARTE, à l'entrée ENTREE
pnj ID PERSONNAGE X Y DIRECTION [parler SCENE | evenement EVENEMENT]
declencheur X Y EVENEMENT                marcher sur la case lance l'événement (cartes/evenements.txt)
au_chargement EVENEMENT                  événement lancé en arrivant sur la carte
tuile X Y CARACTERE                      remplace une case de la grille
cacher ID                                cache un personnage
enigme ORDRE porte X Y ok SCENE erreur SCENE   (interrupteurs 1..8 à activer dans l'ordre)
ennemi X Y                               ennemi (zone de test)

Toute ligne peut commencer par « si DRAPEAU » ou « si_pas DRAPEAU » :
elle n'est appliquée que si le drapeau est levé (ou ne l'est pas).

== grille   (puis la carte, une ligne par rangée, au plus 32 x 32 cases)
  #  mur            t  mur avec torche     ~  vide (noir)
  .  herbe          f  fleurs              b  buisson         p  pilier
  ,  sol de pierre  k  tapis               C  sol de cellule  R  cercle de runes
  B  barrière magique (infranchissable)    x  barrière brisée
  D  porte fermée   O  porte ouverte       1..8  interrupteurs
  j  fenêtre (mur)  J  tableau noir (mur)  m  parquet  M  marbre
  d  bureau         g  banc                G  grille    a / A  arbre (haut / bas)
  F  fontaine (2 x 2)
En-tête facultatif : « theme ecole », « exterieur » (lumière selon l'heure réelle),
« ambiance poussiere | lucioles | petales | ames | aucune ».
Le dessin des murs (dessus / face), des ombres et des bords d'herbe est automatique.
