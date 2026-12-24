// v0.67 : le générique de fin. Chaque réplique de la scène est une page : le nom en doré, puis les lignes, séparées par « / ».
// L'image du haut (la dernière cinématique) ne bouge pas. Toucher l'écran passe à la page suivante.
#pragma once
#include <stdbool.h>

void generique_lancer(const char *scene);
bool generique_actif(void);
void generique_dessiner(void);
bool generique_maj(void);          // une fois par image ; vrai quand c'est fini
