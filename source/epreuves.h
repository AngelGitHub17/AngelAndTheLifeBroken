// Mini-jeux tactiles (v0.14) — Archipel de Brumevent
//
//  - TRACE  : Kaël relie deux runes. On pose le stylet sur la première rune, on
//             passe par la rune du milieu et on lâche sur la dernière.
//  - SOUFFLE: faire tourner un moulin. On souffle dans le micro, OU on frotte les
//             ailes avec le stylet (le jeu reste jouable sans micro).
#pragma once
#include <nds.h>

// FLAMME (v0.17) : Léo attise une braise : maintenir le stylet (ou A) pour chauffer,
//                  lâcher quand la chaleur est dans la zone verte.
typedef enum { EPREUVE_TRACE, EPREUVE_SOUFFLE, EPREUVE_FLAMME } TypeEpreuve;

void epreuve_lancer(TypeEpreuve type, int graine);
bool epreuve_active(void);
// À appeler à chaque image tant que l'épreuve est active.
// Renvoie 0 (en cours), 1 (réussie) ou -1 (abandonnée).
int epreuve_maj(void);
