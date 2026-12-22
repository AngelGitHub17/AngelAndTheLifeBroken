// Le sort interdit (v0.43) : répéter une phrase en inversant l'ordre de ses mots (idée de DidiKaria).
// On touche les mots un par un, du dernier au premier. Une erreur fait recommencer la phrase.
#pragma once
#include <stdbool.h>
void inversion_lancer(const char *phrase, int numero, int total);
bool inversion_active(void);
bool inversion_maj(void);      // vrai quand la phrase est entièrement inversée
