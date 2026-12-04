// Portraits détaillés des personnages qui parlent (écran tactile) :
// expressions, bouche qui bouge avec le texte, clignement des yeux, respiration.
#pragma once
#include <stdbool.h>
#include "ecran.h"
#include "gen/portraits.h"

// Expression à partir de son nom ("sourire", "colère"...). Neutre si inconnue.
int portrait_expression(const char *nom);

// Dessine le portrait entier (cadre compris) en (x, y). dy : respiration (0 ou 1).
void portrait_dessiner(Surface *s, int x, int y, Personnage p, int expr, int yeux,
                       int bouche, int dy);
// Ne redessine que les yeux ou la bouche (rapide, sans scintillement).
void portrait_yeux(Surface *s, int x, int y, Personnage p, int expr, int etat, int dy);
void portrait_bouche(Surface *s, int x, int y, Personnage p, int expr, int etat, int dy);

#define PORTRAIT_CADRE 3   // épaisseur du cadre autour de l'image
