// v0.53 : frapper le métal au bon moment (la Forge des Étoiles). Un anneau se resserre autour d'un point :
// on le touche quand il se ferme (ou bouton A). Script : « forger PIECE » ; lève forge_PIECE.
// Pièces : clou, etoile, marteau, epee, foudre.
#pragma once
#include <stdbool.h>

void forger_lancer(const char *piece);
bool forger_active(void);
void forger_dessiner(void);
// Une fois par image : 0 = en cours, 1 = réussi, -1 = laissé pour plus tard
int forger_maj(void);
