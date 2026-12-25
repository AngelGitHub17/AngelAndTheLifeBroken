// Ce que le jeu demande d'afficher (graphismes3ds.c), et que le moteur 3D dessine (rendu.c).
#pragma once
#include <stdint.h>
#include <stdbool.h>
#define GRILLE 32
#define HAUT_MUR 1.55f
typedef struct {
    float x, z, h;            // les pieds, en cases ; h : hauteur au-dessus du sol
    float l, t;               // largeur et taille, en cases
    int page, u, v, w, hh;    // 0 : personnages (512x256), 1 : petits sprites (256x256)
    bool miroir, ombre, brille;
    float tourne;
} Sprite3D;
extern uint16_t scene_grille[GRILLE][GRILLE];
extern bool scene_sale;                        // la grille a changé
extern int scene_banque;                       // première tuile propre au thème
extern Sprite3D scene_sprites[160];
extern int scene_nb;
extern int scene_ciel;
extern float scene_cam_x, scene_cam_z, scene_joueur_x, scene_joueur_z;   // en cases
extern bool scene_theatre;                     // combats, titre : caméra basse, positions données sur l'écran
extern float scene_teinte[3];
extern int scene_temps;
extern uint16_t pixels_haut[256 * 192], pixels_bas[256 * 192];
extern int fondu_haut, fondu_bas;
void rendu_init(void);
void rendu_image(void);
void rendu_fin(void);
void rendu_texture(int page, int x, int y, int l, int h, const uint16_t *px);   // écrit un rectangle (multiples de 8), en couleurs de la DS (0 : transparent)
void rendu_banque(void);
void rendu_sol_ecran(float sx, float sy, float *x, float *z, float *ech);       // le point du sol sous un point de l'écran (0-400, 0-240), et l'échelle à cet endroit
bool rendu_cinematique(const char *nom);
extern int cine_force;
void rendu_etincelle(float x, float y, int r, int g, int b, bool pluie);
