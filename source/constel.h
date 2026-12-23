// v0.52 : retracer une constellation au stylet (la montée vers la Forge des Étoiles). On relie les étoiles
// voisines sans jamais repasser sur le même trait. Script : « constellation NOM » ; lève constel_NOM.
#pragma once
#include <stdbool.h>

void constel_lancer(const char *nom);
bool constel_active(void);
void constel_dessiner(void);
// Une fois par image : 0 = en cours, 1 = réussi, -1 = laissé pour plus tard
int constel_maj(void);
