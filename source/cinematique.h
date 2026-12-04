// Cinématiques : grandes images détaillées sur l'écran du haut, animées
// (fondus, panoramique, lueurs qui pulsent, particules, secousses).
// Les dialogues continuent de s'afficher sur l'écran tactile pendant ce temps.
#pragma once
#include <stdbool.h>

// Lance la cinématique 'nom' (fondu au noir puis apparition). false si inconnue.
bool cinematique_lancer(const char *nom);
// Termine la cinématique : fondu au noir, appel de 'restaurer' (redessiner le jeu),
// puis retour de la lumière.
void cinematique_finir(void (*restaurer)(void));
// Carte de titre (ex. « Chapitre 1 » et son titre) affichée comme une cinématique
void cinematique_titre(const char *ligne1, const char *ligne2);
bool cinematique_active(void);       // une image est affichée (ou en transition)
bool cinematique_en_transition(void); // fondu en cours : le script attend
void cinematique_secousse(int images);
void cinematique_maj(void);          // à appeler à chaque image
