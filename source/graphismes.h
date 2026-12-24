// Chargement des tuiles et sprites, accès à la carte de l'écran du haut.
#pragma once
#include <nds.h>
#include <stdbool.h>

// Tuiles 16x16 des décors (T_HERBE_1, T_MUR_FACE...) : voir outils/decors.py
#include "gen/gfx_decors.h"

// Sprites 16x16 de graphismes/sprites16.png
// v0.42 (outils/petits_sprites.py) : ennemis sur la carte (2 images chacun) et souvenirs
enum { S16_OMBRE = 0, S16_AILE = 2, S16_BETE = 4, S16_ARMURE = 6, S16_BOSS = 8, S16_SOUVENIR = 10, S16_MASQUE = 12, S16_WAGON = 18, S16_FLAMME = 20, S16_GOUTTE = 24, S16_EPEE = 25 };
// Sprites 32x32 de graphismes/sprites32.png
enum { S32_HEROS, S32_ENNEMI };

void graphismes_init(void);

// Pose un bloc 16x16 dans la grille de l'écran du haut (jusqu'à 32 x 32 blocs).
void bloc_poser(int bx, int by, int bloc);
void carte_tout_remplir(int bloc);
// Position de la caméra (défilement de la carte), en pixels
void camera(int x, int y);
#ifdef __3DS__
void vue_ciel(int ciel);                  // version 3DS : 0, rien ; 1, le ciel ; 2, tout blanc
void vue_joueur(int px, int py);
#endif
void carte_remplir(int bloc);
void carte_remplir_damier(int bloc_a, int bloc_b);

// Petits sprites (id = 0..63 ; ils passent toujours derrière les personnages)
void sprite16(int id, int x, int y, int image, bool miroir);
void sprite16_grand(int id, int cx, int cy, int image, int quarts);   // v0.51 : deux fois plus grand, tourné de quarts de tour (sens des aiguilles)
void sprite16_devant(int id, int x, int y, int image, bool miroir);
void sprite_cacher(int id);
void sprites_tout_cacher(void);
void sprites_envoyer(void); // à appeler juste après swiWaitForVBlank()

// Bulle d'émotion 16x16 (image : BULLE_x), au-dessus des personnages
enum { BULLE_EXCLAMATION, BULLE_QUESTION, BULLE_POINTS, BULLE_NOTE, BULLE_COLERE,
       BULLE_SUEUR, BULLE_EXCLAMATION_GRANDE, BULLE_QUESTION_GRANDE,
       PART_IMG_POUSSIERE, PART_IMG_LUCIOLE, PART_IMG_PETALE, PART_IMG_AME };
void bulle(int id, int x, int y, int image);

// Lumière du lieu : facteurs rouge, vert, bleu sur 256 (256 = couleurs normales)
void lumiere_lieu(int r, int g, int b);

// Animation des couleurs des décors (torches, barrières, runes, cristaux)
void decors_animer(int temps);
void decors_banque(int theme);   // v0.23 : tuiles du thème du lieu



// ---------------------------------------------------------------------------
// Personnages 24x48 (dans des sprites 32x64). Chaque image est ajoutée à une
// liste ; persos_fin() les trie (les plus bas à l'écran passent devant).
// 'emplacement' (0..15) : une zone de mémoire vidéo par personnage affiché.
// (x, y) = position des PIEDS du personnage à l'écran.
// ---------------------------------------------------------------------------
#include "gen/gfx_personnages.h"

// Images : VUE_x + POSE_x (voir outils/personnages.py)
enum { VUE_FACE = 0, VUE_DOS = 7, VUE_PROFIL = 14 };
enum { POSE_IMMOBILE = 0, POSE_RESPIRE = 1, POSE_CLIGNE = 2, POSE_MARCHE = 3 }; // marche : 3 à 6

// Pose animée d'un personnage : marche (4 temps) s'il bouge, sinon respiration
// lente et clignement des yeux de temps en temps. 'phase' désynchronise les
// personnages entre eux. 'temps' = compteur d'images.
int pose_animee(bool bouge, int temps, int phase, int vue);
#define PERSO_EMPLACEMENTS 16

void persos_debut(void);
void persos_ombre(bool avec);              // v0.56 : les suivants auront une ombre, ou non
void perso_ajouter(int emplacement, Personnage p, int image, int pieds_x, int pieds_y,
                   bool miroir);
// Soulève le dernier personnage ajouté (saut) : son ombre reste au sol.
void perso_saut(int hauteur);
void persos_fin(void);

// Couleur des yeux d'un personnage pendant un sort (0 = couleur naturelle)
void perso_yeux(Personnage p, u16 couleur);
