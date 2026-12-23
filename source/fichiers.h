// Lecture des données du jeu dans NitroFS (v0.20)
//
// Depuis la v0.20, les cartes, l'histoire, les cinématiques et les portraits ne
// sont plus compilés dans le programme (qui est chargé en entier dans les 4 Mo de
// RAM de la DS) : ils restent dans le fichier .nds et sont lus seulement quand
// on en a besoin.
#pragma once
#include <stdbool.h>
#include <stddef.h>

// Monte NitroFS (une seule fois). false si les fichiers sont introuvables.
bool fichiers_init(void);
bool fichiers_ok(void);
const char *fichiers_chemin_jeu(void);   // v0.47 : le .nds trouvé sur la carte SD ("" si inconnu)
const char *fichiers_diagnostic(void);   // en cas d'échec : ce qui a été essayé

// Lit un fichier entier : tampon alloué (malloc) terminé par un zéro, à libérer
// avec free(). NULL si le fichier n'existe pas.
char *fichier_lire(const char *chemin, unsigned *taille);

// Lit n octets à partir de « decalage » dans un tampon fourni.
bool fichier_lire_morceau(const char *chemin, long decalage, void *dest, unsigned n);
