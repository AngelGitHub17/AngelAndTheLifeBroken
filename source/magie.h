// Règle validée par DidiKaria : pendant un sort, les yeux prennent la couleur de la
// catégorie du sort (rouge = démoniaque, orange = angélique, vert = soin,
// noir = interdite). Si c'est déjà la couleur naturelle de ses yeux, ils BRILLENT.
#pragma once
#include <stdbool.h>
#include "gen/gfx_personnages.h"

typedef enum { SORT_AUCUN = -1, SORT_DEMONIAQUE, SORT_ANGELIQUE, SORT_SOIN, SORT_INTERDIT, SORT_NOX } CategorieSort;

// "rouge", "orange", "vert", "noir" (ou demoniaque, angelique, soin, interdite)
CategorieSort magie_categorie(const char *nom);
void magie_lancer(Personnage p, CategorieSort c);
void magie_finir(Personnage p);
void magie_tout_finir(void);
bool magie_yeux_brillent(Personnage p);   // couleur naturelle = couleur du sort
void magie_maj(int temps);                // à chaque image (pulsation de l'éclat)
