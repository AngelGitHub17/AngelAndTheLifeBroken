// v0.49 : rejouer une mélodie courte (Vallon des Échos). Six cloches sur l'écran tactile ; l'écho joue,
// puis c'est au joueur. Chaque cloche a sa couleur et ses points : on peut jouer sans le son.
#pragma once
#include <stdbool.h>

void melodie_lancer(const char *notes);     // « 135356 » : les cloches, de 1 (grave) à 6 (aiguë)
bool melodie_active(void);
void melodie_dessiner(void);
void melodie_note(int cloche);              // 0 à 5 : le son seul
// Une fois par image : 0 = en cours, 1 = réussi, -1 = laissé pour plus tard
int melodie_maj(void);
