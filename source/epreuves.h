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
// OMBRE (v0.19)  : Noam apaise une ombre effrayée : garder le stylet sur elle (ou la
//                  rejoindre avec la croix) jusqu'à ce qu'elle se calme.
// SOIN (v0.20)   : Élina soigne : des anneaux de lumière se resserrent vers le cœur ;
//                  toucher l'écran (ou A) quand un anneau passe sur le cercle vert.
//                  5 réussites (un raté en retire une).
// FRAPPE (v0.21) : Soren brise un roc fêlé : un marteau va et vient sur la roche ;
//                  frapper (écran ou A) quand il passe sur la fissure. 3 coups justes.
//                  « Le bon forgeron ne frappe pas fort. Il frappe juste. »
// ESQUIVE (v0.22): Seth provoque une sentinelle d'orage, qui lance des éclairs :
//                  changer de couloir (toucher le couloir, ou gauche/droite) avant
//                  que l'éclair tombe. Tenir 8 éclairs.
typedef enum { EPREUVE_TRACE, EPREUVE_SOUFFLE, EPREUVE_FLAMME, EPREUVE_OMBRE, EPREUVE_SOIN,
               EPREUVE_FRAPPE, EPREUVE_ESQUIVE } TypeEpreuve;

void epreuve_lancer(TypeEpreuve type, int graine);
bool epreuve_active(void);
// À appeler à chaque image tant que l'épreuve est active.
// Renvoie 0 (en cours), 1 (réussie) ou -1 (abandonnée).
int epreuve_maj(void);
