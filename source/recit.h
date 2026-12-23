// v0.46 : remettre une histoire dans l'ordre (Grande Bibliothèque). Les phrases viennent d'une scène
// du fichier d'histoire, écrite dans le bon ordre ; elles sont mélangées sur l'écran tactile.
#pragma once
#include <stdbool.h>

void recit_lancer(const char *scene);
bool recit_actif(void);
void recit_dessiner(void);
// Une fois par image : 0 = en cours, 1 = réussi, -1 = laissé pour plus tard
int recit_maj(void);
