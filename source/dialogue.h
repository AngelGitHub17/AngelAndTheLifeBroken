// Boîte de dialogue sur l'écran tactile (texte qui défile, pages, nom).
#pragma once
#include <stdbool.h>

// Lance une scène du fichier d'histoire. 'etiquette' est rendue au jeu à la fin.
void dialogue_lancer(const char *scene, int etiquette);
bool dialogue_actif(void);
void dialogue_annuler(void);

// À appeler à chaque image. Renvoie l'étiquette (>=0) quand la scène se termine,
// sinon -1.
int dialogue_maj(void);
