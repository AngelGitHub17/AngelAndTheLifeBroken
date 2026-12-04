// Dessin 2D sur les couches "bitmap" 16 bits des deux écrans :
// rectangles, cadres et texte (police avec accents, anticrénelée).
#pragma once
#include <nds.h>
#include <stdbool.h>

#define ECRAN_L 256
#define ECRAN_H 192

// Couleur 15 bits + bit d'opacité (bit 15). 0 = transparent.
#define COUL(r, g, b) (ARGB16(1, (r) >> 3, (g) >> 3, (b) >> 3))
#define TRANSPARENT 0

typedef struct {
    u16 *pixels; // 256 x 192, ligne de 256 pixels
} Surface;

extern Surface ecran_haut; // calque au-dessus de la carte (écran du haut)
extern Surface ecran_bas;  // écran tactile

void ecran_init(void);

void surf_effacer(Surface *s, u16 coul);
void surf_rect(Surface *s, int x, int y, int w, int h, u16 coul);
void surf_cadre(Surface *s, int x, int y, int w, int h, u16 fond, u16 bord);

// Texte UTF-8. Les caractères inconnus de la police s'affichent "?".
// 'fond' sert au lissage des bords des lettres (couleur sous le texte).
int  texte_largeur(const char *utf8, int nb_octets);
void texte(Surface *s, int x, int y, const char *utf8, int nb_octets,
           u16 coul, u16 fond, int echelle);
void texte_centre(Surface *s, int cx, int y, const char *utf8, u16 coul,
                  u16 fond, int echelle);

// Décode un caractère UTF-8 ; renvoie le nombre d'octets consommés (>=1).
int utf8_lire(const char *p, u32 *cp);

// Bouton tactile (icone : voir l'énumération Icone de ui.h, 0 = aucune)
typedef struct {
    int x, y, w, h;
    const char *libelle;
    int icone;
} Bouton;

void bouton_dessiner(Surface *s, const Bouton *b, bool actif);
bool bouton_touche(const Bouton *b, int tx, int ty);

int texte_hauteur(void);
