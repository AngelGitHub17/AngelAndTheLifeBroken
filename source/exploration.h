// Exploration des cartes (écran du haut) + panneau tactile (écran du bas),
// avec les scènes scriptées (cartes/evenements.txt).
#pragma once
#include <stdbool.h>
#include "graphismes.h"

typedef enum {
    EXPLO_RIEN,
    EXPLO_COMBAT,       // le joueur a touché un ennemi
    EXPLO_RETOUR_TITRE, // une scène demande le retour à l'écran titre
} ResultatExplo;

// Nouvelle partie : vide le groupe et les drapeaux, puis charge la carte.
void exploration_nouvelle_partie(const char *carte, const char *entree);
void exploration_eclaircir(void);
void exploration_reprendre(void);  // redessine après un dialogue ou un combat
ResultatExplo exploration_maj(void);
void exploration_fin_dialogue(int etiquette);
bool exploration_ennemi_vaincu(void);   // true : un événement de la carte prend la suite
void exploration_apres_victoire(void);
void exploration_regler_combat(void);
void exploration_fond_combat(void);   // v0.41 : décor du combat, selon le lieu
void exploration_apres_fuite(void);
int exploration_groupe_complet(Personnage *out, int max);   // chef + groupe   // nom et points de vie de l'adversaire de la carte
bool exploration_charger_sauvegarde(void);   // « Continuer » au menu principal

// Temps de jeu de la partie en cours, en secondes (sauvegardé)
unsigned long exploration_temps_de_jeu(void);
void exploration_compter_temps(void);
long exploration_temps_sauvegarde(int *chapitre);   // secondes, -1 si inconnu
const char *exploration_nom_chapitre(int n);        // « Prologue », « Chapitre 1 »...
void exploration_preparer(void);         // v0.50 : prépare l'index des événements
const char *exploration_debut_combat(void);   // v0.61 : la phrase qui ouvre le combat
