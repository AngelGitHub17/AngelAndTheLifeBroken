// Sauvegarde de la partie dans un fichier texte sur la carte SD
// (R4 / linker : carte microSD ; DSi / 3DS en mode DSi : carte SD de la console).
#pragma once
#include <stdbool.h>
#include <stdio.h>

#define SAUVEGARDE_FICHIER "angel_life_broken.sav"

bool sauvegarde_init(void);       // monte la carte SD (appelé au démarrage)
bool sauvegarde_disponible(void); // la carte SD est utilisable
bool sauvegarde_existe(void);
FILE *sauvegarde_ouvrir(bool ecriture);
