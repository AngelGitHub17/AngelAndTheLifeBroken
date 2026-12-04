// Lecture centralisée des boutons et de l'écran tactile (une fois par image).
#pragma once
#include <nds.h>
#include <stdbool.h>

typedef struct {
    u32 appuis;     // touches pressées à cette image
    u32 maintenues; // touches maintenues
    bool touche;    // le stylet vient de toucher l'écran
    bool stylet;    // le stylet est posé
    int tx, ty;     // position du stylet
} Entrees;

extern Entrees entrees;

void entrees_lire(void);
bool entree_valider(void); // A ou toucher l'écran
