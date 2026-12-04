// Cloches d'église : sonnent les heures comme un clocher (18h00 = 6 coups).
#pragma once
#include <stdbool.h>

void cloches_init(void);
void cloches_sonner(int coups);   // lance une série de coups
bool cloches_en_cours(void);
// À appeler à chaque image : surveille l'horloge de la console et fait
// sonner 6 coups quand il est 18h00 (une fois par jour).
void cloches_maj(void);
bool heure_est(int heure, int minute); // l'horloge de la console indique HH:MM
