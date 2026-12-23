// v0.59 : tenir un cœur (chapitre 5, monde 6). Toucher au moment où le cercle se referme ; on ne perd jamais, on recommence.
// Script : « coeur ID » ; lève coeur_ID.
#pragma once
#include <stdbool.h>
void coeur_lancer(void);
bool coeur_actif(void);
void coeur_dessiner(void);
int coeur_maj(void);          // une fois par image : 0 = en cours, 1 = réussi
