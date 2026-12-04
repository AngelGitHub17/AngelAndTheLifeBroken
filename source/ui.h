// Éléments d'interface : fonds en dégradé, panneaux arrondis, boutons avec
// icônes, portraits des personnages, jauges, texte avec contour.
#pragma once
#include "ecran.h"
#include "gen/gfx_personnages.h"

// Palette de l'interface
#define UI_FOND_HAUT   COUL(30, 34, 66)
#define UI_FOND_BAS    COUL(14, 16, 32)
#define UI_OR          COUL(246, 206, 96)
#define UI_TEXTE       COUL(236, 238, 248)
#define UI_TEXTE_DOUX  COUL(160, 168, 200)

typedef enum {
    PANNEAU_SOMBRE,   // bleu nuit (menus)
    PANNEAU_CLAIR,    // parchemin (dialogues)
    PANNEAU_ROUGE,    // combat
} StylePanneau;

// Icônes 12 x 12 pour les boutons
typedef enum {
    ICONE_AUCUNE, ICONE_BULLE, ICONE_INFO, ICONE_EPEE, ICONE_BOUCLIER,
    ICONE_ESQUIVE, ICONE_ETOILE,
} Icone;

u16  ui_melange(u16 a, u16 b, int t, int max); // a -> b, t sur max
void ui_degrade(Surface *s, int x, int y, int w, int h, u16 haut, u16 bas);
void ui_rect_arrondi(Surface *s, int x, int y, int w, int h, int rayon,
                     u16 haut, u16 bas);
void ui_fond(Surface *s);
void ui_entete(Surface *s, const char *titre, u16 c1, u16 c2, bool horloge);
void ui_panneau(Surface *s, int x, int y, int w, int h, StylePanneau style);
u16  ui_couleur_panneau(StylePanneau style); // couleur moyenne (pour lisser le texte)
void ui_icone(Surface *s, int x, int y, Icone icone, u16 coul);
void ui_portrait(Surface *s, int x, int y, Personnage p, bool cadre);
void ui_jauge(Surface *s, int x, int y, int w, int h, int val, int max);
void ui_texte_contour(Surface *s, int x, int y, const char *t, u16 coul, u16 contour,
                      int echelle);
void ui_texte_contour_centre(Surface *s, int cx, int y, const char *t, u16 coul,
                             u16 contour, int echelle);

// Personnage correspondant à un nom affiché dans un dialogue (-1 si aucun)
int ui_perso_par_nom(const char *nom);
