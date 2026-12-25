#pragma once
#include <stdbool.h>
void maj_chercher(void);                 // en arrière-plan, sans gêner le jeu
const char *maj_disponible(void);        // le numéro de la nouvelle version, ou NULL
bool maj_proposer(void);                 // l'écran de mise à jour ; revient si le joueur dit « plus tard »
void maj_arreter(void);
void plateforme_fermer(void);

// entre maj.c et maj_ecran.c
enum { M_RIEN, M_CHERCHE, M_DISPO, M_COPIE, M_TELECHARGE, M_INSTALLE, M_FINI, M_ERREUR };
extern const char *maj_version_jeu;
int maj_etat(void);
void maj_avancement(unsigned *fait, unsigned *total);
const char *maj_raison(void);
void maj_annuler(void);
bool maj_annulee(void);
bool maj_reste(void);
bool maj_preparer(unsigned *octets, unsigned long long *besoin, unsigned long long *libre);
void maj_installer(void);
void maj_terminer(void);
