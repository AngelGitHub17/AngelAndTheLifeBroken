// Combat d'équipe en action (v0.17) — PROPOSITION de Claude
//
// Demande de DidiKaria (7/12) : des combats « plus jouables, comme un Mario & Luigi ».
// Esprit : chaque héros a SON bouton (A, B, X — ou on touche sa carte sur l'écran
// du bas), et tout se joue au bon moment, en lisant les animations :
//
//  Au tour d'un héros :
//   - Bond   : il saute sur l'ennemi ; appuyer à l'instant où il le touche le fait
//              rebondir (jusqu'à 3 fois).
//   - Frappe : il s'élance ; maintenir son bouton pour charger, lâcher quand l'aura
//              s'illumine.
//   - Équipe : attaque d'équipe (coûte des PE) : une boule d'énergie passe d'un héros
//              à l'autre ; appuyer sur le bouton de celui qui la reçoit, au bon
//              moment. Plus il y a de passes réussies, plus l'effet est fort.
//   - Objet, Fuir.
//
//  Au tour d'un ennemi (il faut lire son mouvement) :
//   - Ruée (au sol)  : le héros visé SAUTE au bon moment ; en retombant sur
//                      l'ennemi, il le contre.
//   - Piqué (en vol) : appuyer AU CONTACT pour une riposte.
//   - Onde (boss)    : une onde traverse le sol : chaque héros saute quand elle
//                      passe sous lui.
//   - Projectile     : appuyer à l'arrivée pour le renvoyer.
#include <nds.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "combat.h"
#include "son.h"
#include "equipe.h"
#include "magie.h"
#include "graphismes.h"
#include "ecran.h"
#include "entrees.h"
#include "ui.h"
#include "carte.h"
#include "exploration.h"

// --- Ennemis (PROPOSITION) -------------------------------------------------
enum { M_RUEE = 1, M_PIQUE = 2, M_ONDE = 4, M_ORBE = 8, M_PLUIE = 16 };   // v0.42 : pluie (boss en rage)

typedef struct {
    const char *id, *nom;
    int pv, att, def, vit, xp;
    int forme;            // 0 brume, 1 ailé, 2 sentinelle, 3 gardien, 4 feu follet, 5 loup, 6 écorce,
                          // 7 reflet, 8 éclat de miroir, 9 double, 10 psyché,
                          // 11 crapaud, 12 vasière, 13 buveur de sources,
                          // 14 golem de basalte, 15 givrenoir, 16 œil de l'orage,
                          // v0.42 : 17 crabe / scorpion, 18 serpent, 19 méduse, 20 spectre, 21 fauve,
                          // 22 tornade, 23 rouage, 24 insecte, 26 geôlier, 27 grand rapace,
                          // v0.44 : 28 gerbe / épouvantail, 29 moulin ; v0.45 : 30 masque, 31 danseur, 32 grand masque
    u16 c1, c2;
    int attaques;         // M_*
    bool feinte;          // peut faire semblant de foncer
} TypeEnnemi;

static const TypeEnnemi ENNEMIS[] = {
    { "brume", "Brume d'ombre", 25, 7, 1, 4, 5, 0, COUL(70, 40, 110), COUL(160, 110, 220), M_RUEE, false },
    { "corbeau", "Corbeau d'ombre", 22, 7, 0, 8, 6, 1, COUL(40, 30, 60), COUL(120, 90, 180), M_PIQUE, false },
    { "chauve", "Chauve-souris d'ombre", 19, 7, 0, 9, 5, 1, COUL(60, 30, 70), COUL(200, 90, 160), M_PIQUE, false },
    { "sentinelle", "Sentinelle de brume", 34, 7, 3, 5, 25, 2, COUL(60, 70, 120), COUL(150, 190, 240), M_RUEE | M_ONDE, true },
    { "gardien", "Gardien d'ombre", 168, 9, 2, 6, 60, 3, COUL(30, 12, 50), COUL(170, 90, 230), M_RUEE | M_ONDE | M_ORBE, true },
    // Monde 2 : Forêt de Cendrelune
    { "follet", "Feu follet d'ombre", 23, 9, 1, 7, 8, 4, COUL(60, 20, 80), COUL(255, 150, 60), M_ORBE | M_PIQUE, false },
    { "loup", "Loup de cendre", 31, 9, 2, 7, 10, 21, COUL(70, 64, 70), COUL(200, 120, 80), M_RUEE, true },
    { "ecorce", "Bête d'écorce", 39, 9, 4, 3, 12, 6, COUL(70, 50, 36), COUL(150, 110, 60), M_RUEE | M_ONDE, false },
    { "gardien_ecorce", "Gardien d'écorce", 145, 11, 3, 4, 45, 6, COUL(56, 40, 30), COUL(230, 120, 60), M_RUEE | M_ONDE, true },
    { "devoreuse", "Dévoreuse de lumière", 240, 12, 3, 7, 110, 3, COUL(20, 10, 16), COUL(255, 120, 40), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Monde 3 : Cité des Reflets (v0.19)
    { "reflet", "Reflet errant", 39, 12, 2, 8, 12, 7, COUL(150, 170, 210), COUL(230, 240, 255), M_RUEE | M_PIQUE, true },
    { "eclat", "Éclat de miroir", 28, 12, 1, 10, 9, 8, COUL(170, 190, 220), COUL(250, 250, 255), M_PIQUE | M_ORBE, false },
    { "ombre_errante", "Ombre volée", 43, 12, 2, 5, 13, 0, COUL(16, 20, 48), COUL(70, 96, 180), M_ONDE | M_RUEE, false },
    { "double", "Le Double", 192, 14, 4, 7, 60, 9, COUL(120, 140, 190), COUL(235, 245, 255), M_RUEE | M_ONDE | M_PIQUE, true },
    { "psyche", "Psyché noire", 318, 16, 4, 7, 140, 10, COUL(18, 14, 30), COUL(190, 200, 240), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Monde 4 : Vallée des Sources (v0.20)
    { "goutte", "Goutte grise", 44, 14, 2, 6, 13, 0, COUL(110, 120, 116), COUL(200, 220, 210), M_RUEE | M_ONDE, false },
    { "crapaud", "Crapaud de vase", 51, 14, 2, 6, 15, 11, COUL(80, 96, 70), COUL(230, 200, 90), M_RUEE | M_PIQUE, true },
    { "libellule", "Libellule fanée", 35, 14, 1, 11, 11, 1, COUL(120, 130, 140), COUL(220, 240, 255), M_PIQUE | M_ORBE, false },
    { "vasiere", "La Vasière", 229, 16, 4, 6, 75, 12, COUL(70, 76, 66), COUL(230, 220, 120), M_RUEE | M_ONDE | M_ORBE, true },
    { "buveur", "Buveur de sources", 382, 18, 4, 7, 170, 13, COUL(50, 60, 70), COUL(160, 230, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Monde 5 : Forges de Basalte (v0.21)
    { "braise_morte", "Braise éteinte", 49, 16, 1, 9, 15, 4, COUL(80, 70, 70), COUL(200, 210, 230), M_PIQUE | M_ORBE, false },
    { "salamandre", "Salamandre gelée", 60, 16, 3, 8, 17, 5, COUL(110, 140, 170), COUL(255, 240, 200), M_RUEE | M_PIQUE, true },
    { "chauve_cendre", "Chauve-souris de cendre", 42, 16, 1, 12, 13, 1, COUL(70, 66, 70), COUL(255, 150, 80), M_PIQUE | M_RUEE, false },
    { "golem", "Golem fêlé", 269, 18, 5, 5, 85, 14, COUL(56, 56, 66), COUL(255, 160, 60), M_RUEE | M_ONDE | M_PIQUE, true },
    { "givrenoir", "Le Givrenoir", 451, 20, 5, 7, 200, 15, COUL(30, 34, 48), COUL(170, 220, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Monde 6 : Plateau des Orages (v0.22)
    { "etincelle", "Étincelle folle", 46, 17, 1, 13, 16, 4, COUL(240, 230, 120), COUL(255, 255, 255), M_PIQUE | M_ORBE, false },
    { "vautour", "Vautour d'orage", 55, 17, 1, 11, 18, 1, COUL(70, 64, 90), COUL(255, 230, 90), M_PIQUE | M_RUEE, true },
    { "sentinelle_orage", "Sentinelle d'orage", 66, 17, 7, 6, 21, 2, COUL(90, 110, 150), COUL(255, 240, 140), M_ONDE | M_RUEE, true },
    { "colosse", "Colosse de cuivre", 311, 20, 5, 6, 95, 14, COUL(170, 100, 60), COUL(140, 230, 200), M_RUEE | M_ONDE | M_PIQUE, true },
    { "oeil_orage", "L'Œil de l'Orage", 524, 22, 5, 8, 230, 16, COUL(50, 50, 80), COUL(255, 240, 120), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Monde 7 : Bastion des Remparts (v0.23)
    { "soldat_ombre", "Soldat d'ombre", 73, 20, 8, 7, 20, 2, COUL(40, 30, 60), COUL(170, 120, 230), M_RUEE | M_ONDE, true },
    { "rodeur", "Rôdeur de brèche", 66, 20, 3, 11, 19, 21, COUL(50, 44, 60), COUL(200, 120, 220), M_RUEE, true },
    { "corbeau_guet", "Corbeau de guet", 54, 20, 1, 13, 17, 1, COUL(30, 26, 40), COUL(240, 90, 90), M_PIQUE | M_RUEE, false },
    { "boulet", "Boulet d'ombre", 59, 20, 1, 9, 18, 4, COUL(30, 20, 40), COUL(160, 90, 240), M_ORBE | M_PIQUE, false },
    { "belier", "Le Bélier noir", 372, 23, 6, 5, 110, 14, COUL(36, 30, 46), COUL(190, 120, 255), M_RUEE | M_ONDE | M_PIQUE, true },
    { "briseur", "Le Briseur d'égides", 629, 25, 6, 8, 260, 15, COUL(26, 20, 36), COUL(140, 230, 170), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Monde 8 : Ruines du Sablier (v0.23)
    { "scarabee", "Scarabée de sable", 80, 22, 4, 6, 21, 24, COUL(150, 110, 50), COUL(250, 220, 120), M_RUEE | M_PIQUE, true },
    { "tourbillon", "Tourbillon de sable", 65, 22, 4, 12, 19, 22, COUL(200, 170, 110), COUL(255, 240, 190), M_RUEE | M_ONDE, false },
    { "faucon", "Faucon des heures", 63, 22, 1, 14, 20, 1, COUL(120, 90, 50), COUL(255, 210, 90), M_PIQUE | M_RUEE, false },
    { "echo", "Écho figé", 75, 22, 4, 9, 22, 7, COUL(200, 180, 120), COUL(255, 245, 210), M_RUEE | M_PIQUE, true },
    { "colosse_heures", "Le Colosse des Heures", 437, 26, 7, 5, 120, 14, COUL(190, 160, 110), COUL(255, 220, 110), M_RUEE | M_ONDE | M_PIQUE, true },
    { "horloge_noire", "L'Horloge noire", 741, 29, 6, 8, 300, 10, COUL(20, 16, 20), COUL(255, 210, 90), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Le château de Nox (v0.25) : des formes d'ombre créées par sa magie (pas des serviteurs)
    { "lame_ombre", "Lame d'ombre", 82, 24, 10, 8, 24, 2, COUL(20, 10, 30), COUL(190, 140, 255), M_RUEE | M_ONDE, true },
    { "griffe_ombre", "Griffe d'ombre", 75, 24, 4, 12, 23, 21, COUL(24, 12, 34), COUL(220, 120, 255), M_RUEE, true },
    { "aile_ombre", "Aile d'ombre", 64, 24, 1, 14, 22, 1, COUL(16, 8, 24), COUL(200, 160, 255), M_PIQUE | M_RUEE, false },
    { "orbe_ombre", "Orbe d'ombre", 69, 24, 1, 10, 23, 4, COUL(30, 14, 44), COUL(230, 190, 255), M_ORBE | M_PIQUE, false },
    { "reflet_ombre", "Reflet d'ombre", 80, 24, 4, 10, 25, 7, COUL(40, 30, 60), COUL(240, 230, 255), M_RUEE | M_PIQUE, true },
    { "grande_forme", "La Grande Forme", 489, 28, 8, 6, 150, 14, COUL(14, 6, 22), COUL(170, 110, 255), M_RUEE | M_ONDE | M_PIQUE, true },
    { "echo_nox", "L'Écho de Nox", 832, 31, 7, 10, 180, 9, COUL(20, 16, 26), COUL(220, 220, 235), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Laboratoire 1 (v0.26) : expériences et automates d'Angel laissés seuls
    { "automate", "Automate d'entretien", 100, 25, 10, 7, 26, 2, COUL(120, 124, 136), COUL(120, 240, 170), M_RUEE | M_ONDE, true },
    { "fiole_agitee", "Fiole agitée", 78, 25, 2, 12, 24, 4, COUL(90, 200, 140), COUL(240, 255, 200), M_ORBE | M_PIQUE, false },
    { "spore", "Spore lumineuse", 70, 25, 2, 14, 23, 1, COUL(140, 220, 120), COUL(255, 255, 180), M_PIQUE | M_RUEE, false },
    { "gardien_labo", "Le Gardien du laboratoire", 899, 32, 7, 8, 300, 14, COUL(110, 116, 130), COUL(110, 255, 180), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Laboratoire 2 (v0.27)
    { "bulle", "Bulle vivante", 69, 26, 2, 13, 27, 19, COUL(120, 200, 255), COUL(230, 250, 255), M_ORBE | M_PIQUE, false },
    { "crabe", "Crabe mécanique", 260, 85, 14, 6, 30, 17, COUL(170, 90, 60), COUL(255, 200, 120), M_RUEE | M_ONDE, true },
    { "scaphandrier", "Le Scaphandrier", 2392, 99, 26, 8, 340, 14, COUL(150, 120, 70), COUL(120, 220, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Laboratoire 3 (v0.28)
    { "braise", "Braise vagabonde", 70, 26, 2, 14, 30, 1, COUL(240, 110, 40), COUL(255, 230, 120), M_PIQUE | M_RUEE, false },
    { "enclume", "Automate-enclume", 96, 26, 11, 5, 33, 2, COUL(90, 90, 100), COUL(255, 150, 60), M_RUEE | M_ONDE, true },
    { "forgeuse", "La Grande Forgeuse", 1038, 34, 8, 8, 380, 14, COUL(130, 80, 60), COUL(255, 170, 60), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Laboratoire 4 (v0.29)
    { "etincelle_errante", "Étincelle errante", 72, 27, 2, 16, 33, 1, COUL(250, 240, 120), COUL(255, 255, 255), M_PIQUE | M_RUEE, false },
    { "bobine", "Bobine vivante", 99, 27, 11, 6, 36, 2, COUL(170, 110, 60), COUL(160, 220, 255), M_ONDE | M_ORBE, true },
    { "conducteur", "Le Grand Conducteur", 1112, 35, 8, 9, 420, 14, COUL(150, 100, 60), COUL(170, 230, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Laboratoire 5 (v0.30)
    { "rouage", "Rouage fou", 101, 28, 12, 9, 38, 23, COUL(190, 150, 70), COUL(255, 230, 150), M_RUEE | M_ONDE, true },
    { "petit_sablier", "Petit sablier", 75, 28, 2, 15, 36, 4, COUL(230, 200, 130), COUL(255, 250, 210), M_ORBE | M_PIQUE, false },
    { "gardien_temps", "Le Gardien du Temps", 1188, 36, 8, 10, 480, 14, COUL(170, 140, 80), COUL(255, 240, 170), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Dimension 1, l'Archipel Suspendu (v0.31) : formes d'ombre nées de la magie de Nox
    { "plume_ombre", "Plume d'ombre", 81, 29, 2, 16, 42, 1, COUL(70, 40, 110), COUL(200, 140, 255), M_PIQUE | M_RUEE, false },
    { "rafale_ombre", "Rafale d'ombre", 101, 29, 2, 12, 46, 22, COUL(90, 60, 140), COUL(220, 180, 255), M_ONDE | M_ORBE, true },
    { "heraut", "Le Héraut d'ombre", 1267, 37, 8, 11, 560, 14, COUL(60, 30, 100), COUL(190, 110, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Dimension 2, la Forêt de Verre (v0.32) : formes d'ombre nées de la magie de Nox
    { "eclat_ombre", "Éclat d'ombre", 85, 31, 2, 17, 48, 1, COUL(80, 40, 120), COUL(210, 160, 255), M_PIQUE | M_RUEE, false },
    { "echo_ombre", "Écho d'ombre", 107, 31, 2, 12, 52, 20, COUL(70, 50, 120), COUL(180, 200, 255), M_ONDE | M_ORBE, true },
    { "brisure", "La Brisure", 1385, 40, 9, 12, 640, 14, COUL(70, 30, 110), COUL(220, 170, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Dimension 3, le Désert des Étoiles (v0.33) : formes d'ombre nées de la magie de Nox
    { "poussiere_ombre", "Poussière d'ombre", 87, 32, 2, 18, 54, 1, COUL(60, 40, 100), COUL(200, 180, 255), M_PIQUE | M_RUEE, false },
    { "eclipse_ombre", "Petite éclipse", 110, 32, 2, 12, 58, 4, COUL(30, 20, 60), COUL(255, 220, 140), M_ONDE | M_ORBE, true },
    { "eclipse", "L'Éclipse", 1470, 40, 9, 13, 720, 14, COUL(30, 15, 60), COUL(255, 210, 120), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Dimension 4, le Pays Géant (v0.34)
    { "miette_ombre", "Miette d'ombre", 89, 33, 2, 19, 60, 1, COUL(70, 50, 90), COUL(220, 190, 255), M_PIQUE | M_RUEE, false },
    { "araignee_ombre", "Araignée d'ombre", 113, 33, 2, 13, 64, 24, COUL(40, 25, 70), COUL(200, 120, 255), M_ONDE | M_RUEE, true },
    { "cauchemar", "Le Cauchemar", 1558, 42, 9, 14, 800, 14, COUL(40, 20, 70), COUL(230, 150, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "chaos_ennemi", "Chaos", 1558, 42, 9, 16, 0, 9, COUL(20, 14, 26), COUL(170, 80, 245), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 2 — Dimension 5, le Seuil Blanc (v0.35)
    { "souvenir_ombre", "Souvenir d'ombre", 93, 34, 2, 20, 66, 20, COUL(90, 60, 130), COUL(240, 230, 255), M_PIQUE | M_RUEE, false },
    { "gardien_blanc", "Gardien corrompu", 120, 34, 14, 14, 72, 2, COUL(210, 210, 225), COUL(170, 80, 245), M_ONDE | M_RUEE, true },
    { "emprise", "L'Emprise de Nox", 1689, 44, 10, 15, 1000, 14, COUL(50, 20, 80), COUL(180, 80, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 3 — Monde 1, les Abysses de Corail (v0.36) : formes d'ombre nées de la magie de Nox
    { "meduse_ombre", "Méduse d'ombre", 107, 36, 2, 20, 70, 19, COUL(70, 40, 120), COUL(150, 220, 255), M_ORBE | M_PIQUE, false },
    { "anguille_ombre", "Anguille d'ombre", 112, 36, 2, 22, 74, 18, COUL(40, 30, 80), COUL(200, 140, 255), M_PIQUE | M_RUEE, false },
    { "crabe_ombre", "Crabe d'ombre", 137, 36, 15, 12, 78, 17, COUL(60, 30, 70), COUL(255, 140, 150), M_RUEE | M_ONDE, true },
    { "crabe_noir", "Le Crabe noir", 1029, 42, 11, 12, 400, 17, COUL(30, 16, 40), COUL(255, 120, 140), M_RUEE | M_ONDE | M_PIQUE, true },
    { "murene", "La Murène d'ombre", 1789, 46, 10, 16, 1100, 18, COUL(30, 20, 70), COUL(170, 90, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 3 — Monde 2, Glacebrume (v0.37) : formes d'ombre nées de la magie de Nox
    { "loup_ombre", "Loup d'ombre", 117, 38, 2, 22, 82, 21, COUL(40, 40, 70), COUL(200, 220, 255), M_RUEE | M_PIQUE, true },
    { "harfang_ombre", "Harfang d'ombre", 109, 38, 2, 24, 80, 1, COUL(60, 60, 90), COUL(230, 240, 255), M_ORBE | M_PIQUE, false },
    { "givrelin", "Givrelin d'ombre", 144, 38, 15, 12, 86, 2, COUL(50, 70, 110), COUL(170, 210, 255), M_RUEE | M_ONDE, true },
    { "loup_noir", "Le Loup noir", 1076, 44, 12, 18, 440, 21, COUL(20, 20, 40), COUL(180, 200, 255), M_RUEE | M_ONDE | M_PIQUE, true },
    { "colosse_givre", "Le Colosse de givre", 1872, 48, 11, 14, 1200, 14, COUL(40, 60, 100), COUL(170, 90, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 3 — Monde 3, Rouages (v0.38) : formes d'ombre nées de la magie de Nox
    { "rouage_ombre", "Rouage d'ombre", 135, 39, 16, 16, 90, 23, COUL(60, 40, 30), COUL(220, 150, 80), M_RUEE | M_ONDE, true },
    { "ressort_ombre", "Ressort d'ombre", 122, 39, 2, 26, 88, 1, COUL(50, 50, 60), COUL(200, 200, 220), M_PIQUE | M_RUEE, true },
    { "coucou_ombre", "Coucou d'ombre", 119, 39, 2, 24, 86, 1, COUL(60, 30, 40), COUL(255, 200, 120), M_ORBE | M_PIQUE, false },
    { "automate_noir", "L'Automate noir", 1124, 46, 12, 16, 470, 14, COUL(30, 24, 20), COUL(230, 160, 80), M_RUEE | M_ONDE | M_PIQUE, true },
    { "mecanisme", "Le Mécanisme d'ombre", 1955, 50, 11, 15, 1300, 14, COUL(50, 36, 24), COUL(170, 90, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 3 — Monde 4, le Marais des Lucioles (v0.39) : formes d'ombre nées de la magie de Nox
    { "crapaud_ombre", "Crapaud d'ombre", 139, 41, 17, 14, 96, 11, COUL(30, 50, 30), COUL(160, 220, 120), M_RUEE | M_ONDE, true },
    { "moustique_ombre", "Moustique d'ombre", 115, 41, 2, 28, 92, 1, COUL(40, 40, 30), COUL(220, 230, 150), M_PIQUE | M_ORBE, false },
    { "heron_ombre", "Héron d'ombre", 127, 41, 2, 22, 94, 1, COUL(50, 60, 70), COUL(200, 220, 240), M_PIQUE | M_RUEE, true },
    { "crapaud_noir", "Le Crapaud noir", 1172, 48, 13, 14, 500, 11, COUL(20, 30, 20), COUL(170, 230, 120), M_RUEE | M_ONDE | M_PIQUE, true },
    { "feufollet", "Le Feu-follet d'ombre", 2038, 53, 12, 20, 1400, 4, COUL(30, 40, 40), COUL(170, 90, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 3 — Monde 5, la Jungle des Titans (v0.40) : formes d'ombre nées de la magie de Nox
    { "serpent_ombre", "Serpent d'ombre", 133, 43, 3, 24, 100, 18, COUL(30, 50, 30), COUL(180, 240, 120), M_PIQUE | M_RUEE, true },
    { "scarabee_ombre", "Scarabée d'ombre", 150, 43, 17, 12, 104, 24, COUL(40, 30, 50), COUL(120, 220, 200), M_RUEE | M_ONDE, true },
    { "perroquet_ombre", "Perroquet d'ombre", 124, 43, 3, 28, 102, 1, COUL(60, 30, 40), COUL(255, 160, 90), M_ORBE | M_PIQUE, false },
    { "panthere_noire", "La Panthère noire", 1220, 50, 13, 22, 540, 21, COUL(20, 16, 26), COUL(255, 200, 90), M_RUEE | M_ONDE | M_PIQUE, true },
    { "titan_ombre", "Le Titan d'ombre", 2122, 55, 12, 14, 1500, 14, COUL(50, 50, 40), COUL(170, 90, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 3 — Monde 6, les Canyons Rouges (v0.41) : formes d'ombre nées de la magie de Nox
    { "scorpion_ombre", "Scorpion d'ombre", 154, 44, 18, 16, 110, 17, COUL(60, 24, 40), COUL(255, 150, 90), M_PIQUE | M_ONDE, true },
    { "coyote_ombre", "Coyote d'ombre", 135, 44, 3, 28, 108, 21, COUL(50, 34, 34), COUL(255, 210, 130), M_RUEE | M_PIQUE, true },
    { "buse_ombre", "Buse d'ombre", 127, 44, 3, 30, 108, 1, COUL(60, 40, 50), COUL(255, 190, 110), M_ORBE | M_PIQUE, false },
    { "vautour_noir", "Le Vautour noir", 1244, 51, 14, 24, 580, 27, COUL(26, 18, 28), COUL(255, 170, 90), M_RUEE | M_ONDE | M_PIQUE, true },
    { "cyclone", "Le Cyclone d'ombre", 2163, 56, 12, 20, 1600, 22, COUL(70, 30, 50), COUL(170, 90, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 3 — la Geôle d'Obsidienne (v0.43) : formes d'ombre nées de la magie de Nox
    { "spectre", "Spectre de cellule", 136, 45, 8, 24, 118, 20, COUL(60, 50, 96), COUL(190, 150, 255), M_ORBE | M_RUEE, true },
    { "chaine_ombre", "Chaîne d'ombre", 145, 45, 8, 20, 116, 18, COUL(70, 68, 92), COUL(180, 180, 220), M_RUEE | M_PIQUE, true },
    { "verrou_ombre", "Verrou d'obsidienne", 154, 45, 18, 12, 124, 2, COUL(34, 28, 54), COUL(170, 110, 255), M_ONDE | M_RUEE, true },
    { "guetteur", "Œil errant", 126, 45, 8, 28, 114, 19, COUL(110, 70, 170), COUL(240, 230, 255), M_ORBE | M_PIQUE, false },
    { "porte_cles", "Le Porte-clés", 1292, 53, 14, 18, 700, 20, COUL(40, 34, 66), COUL(230, 200, 110), M_RUEE | M_ORBE | M_PIQUE, true },
    { "geolier", "Le Geôlier d'ombre", 2246, 58, 13, 18, 2200, 26, COUL(26, 20, 44), COUL(190, 120, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — Monde 1, les Moissons d'Or (v0.44) : formes d'ombre nées de la magie de Nox
    { "corneille_ombre", "Corneille d'ombre", 138, 47, 3, 30, 128, 1, COUL(36, 28, 48), COUL(250, 190, 80), M_PIQUE | M_RUEE, true },
    { "gerbe_ombre", "Gerbe d'ombre", 158, 47, 8, 14, 132, 28, COUL(110, 76, 34), COUL(236, 190, 90), M_RUEE | M_ONDE, true },
    { "mulot_ombre", "Mulot d'ombre", 146, 47, 8, 28, 126, 21, COUL(76, 50, 60), COUL(255, 210, 140), M_RUEE | M_PIQUE, true },
    { "epouvantail_noir", "L'Épouvantail noir", 1340, 55, 15, 20, 760, 28, COUL(34, 26, 44), COUL(190, 120, 255), M_RUEE | M_ORBE | M_PIQUE, true },
    { "moulin_ombre", "Le Moulin d'ombre", 2330, 60, 13, 18, 2400, 29, COUL(44, 32, 58), COUL(180, 100, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — Monde 2, la Cité des Masques (v0.45) : formes d'ombre nées de la magie de Nox
    { "masque_vide", "Masque vide", 138, 49, 8, 32, 138, 30, COUL(210, 200, 226), COUL(180, 90, 240), M_PIQUE | M_ORBE, true },
    { "danseur_ombre", "Danseur d'ombre", 151, 49, 8, 24, 142, 31, COUL(60, 34, 92), COUL(220, 110, 190), M_RUEE | M_ONDE, true },
    { "page_ombre", "Page d'ombre", 159, 49, 20, 16, 144, 2, COUL(40, 34, 70), COUL(240, 200, 90), M_RUEE | M_ORBE, true },
    { "souffleur", "Le Souffleur d'ombre", 1387, 57, 15, 22, 820, 20, COUL(48, 28, 76), COUL(236, 210, 130), M_RUEE | M_ORBE | M_PIQUE, true },
    { "bal_ombre", "Le Bal d'ombre", 2413, 63, 14, 20, 2700, 32, COUL(232, 226, 240), COUL(170, 90, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — Monde 3, la Grande Bibliothèque (v0.46) : formes d'ombre nées de la magie de Nox
    { "lettre_ombre", "Lettre perdue", 143, 51, 7, 36, 150, 33, COUL(44, 30, 70), COUL(200, 120, 255), M_PIQUE | M_RUEE, true },
    { "livre_mordant", "Livre mordant", 166, 51, 14, 20, 156, 34, COUL(140, 44, 60), COUL(250, 240, 214), M_RUEE | M_ONDE, true },
    { "tache_encre", "Tache d'encre", 172, 51, 9, 14, 152, 0, COUL(24, 18, 44), COUL(150, 110, 230), M_ONDE | M_ORBE, true },
    { "relieur", "Le Relieur d'ombre", 1440, 59, 16, 22, 900, 20, COUL(40, 30, 60), COUL(200, 210, 230), M_RUEE | M_ORBE | M_PIQUE, true },
    { "rature", "La Grande Rature", 2520, 65, 14, 22, 3000, 35, COUL(20, 14, 34), COUL(180, 100, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — Monde 4, Profonde-Veine (v0.47) : formes d'ombre nées de la magie de Nox
    { "pioche_ombre", "Pioche folle", 150, 54, 9, 30, 162, 36, COUL(120, 84, 56), COUL(190, 130, 255), M_PIQUE | M_RUEE, true },
    { "wagon_ombre", "Wagonnet fou", 182, 53, 18, 12, 166, 37, COUL(70, 74, 100), COUL(180, 110, 255), M_RUEE | M_ONDE, true },
    { "gaz_ombre", "Souffle noir", 170, 54, 8, 18, 160, 0, COUL(30, 24, 52), COUL(160, 100, 240), M_ONDE | M_ORBE, true },
    { "locomotive", "La Locomotive noire", 1560, 62, 20, 16, 960, 37, COUL(44, 40, 66), COUL(200, 120, 255), M_RUEE | M_ORBE | M_PIQUE, true },
    { "foreuse", "La Foreuse", 2660, 67, 18, 20, 3200, 38, COUL(58, 52, 84), COUL(190, 110, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — Monde 5, les Monts des Bambous (v0.48)
    { "ombrelle_ombre", "Ombrelle folle", 158, 56, 10, 26, 172, 39, COUL(120, 40, 70), COUL(200, 130, 255), M_PIQUE | M_ONDE, true },
    { "carpe_ombre", "Carpe de brume", 176, 56, 11, 22, 174, 40, COUL(196, 206, 220), COUL(170, 100, 240), M_RUEE | M_ORBE, true },
    { "bambou_ombre", "Bambou grinçant", 200, 55, 18, 10, 176, 41, COUL(58, 96, 70), COUL(180, 110, 255), M_ONDE | M_RUEE, true },
    { "tigre_papier", "Le Tigre de papier", 1660, 64, 18, 26, 1020, 42, COUL(240, 226, 196), COUL(180, 90, 240), M_RUEE | M_PIQUE | M_ONDE, true },
    { "grande_brume", "La Grande Brume", 2800, 69, 19, 20, 3400, 43, COUL(204, 212, 226), COUL(180, 110, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — Monde 6, le Vallon des Échos (v0.49)
    { "cloche_ombre", "Cloche fêlée", 172, 58, 14, 18, 184, 44, COUL(176, 128, 60), COUL(200, 130, 255), M_PIQUE | M_ONDE, true },
    { "tambour_ombre", "Tambour fou", 210, 57, 19, 12, 188, 45, COUL(150, 50, 60), COUL(190, 120, 255), M_RUEE | M_ONDE, true },
    { "note_ombre", "Fausse note", 164, 59, 10, 30, 184, 46, COUL(30, 24, 52), COUL(190, 110, 250), M_PIQUE | M_ORBE, true },
    { "metronome", "Le Métronome", 1760, 66, 20, 24, 1080, 47, COUL(120, 70, 44), COUL(200, 120, 255), M_RUEE | M_PIQUE | M_ORBE, true },
    { "vacarme", "Le Grand Vacarme", 2960, 71, 20, 22, 3600, 48, COUL(196, 144, 62), COUL(190, 100, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — Monde 7, le Royaume des Ronces (v0.50)
    { "rose_ombre", "Rose affamée", 200, 60, 14, 12, 196, 49, COUL(180, 40, 66), COUL(200, 120, 255), M_ONDE | M_ORBE, true },
    { "guepe_ombre", "Guêpe d'ombre", 170, 62, 11, 32, 196, 50, COUL(60, 44, 86), COUL(240, 190, 80), M_PIQUE | M_RUEE, true },
    { "herisson_ombre", "Hérisson d'épines", 222, 60, 21, 14, 200, 51, COUL(74, 96, 66), COUL(190, 110, 250), M_RUEE | M_ONDE, true },
    { "chevalier_epines", "Le Chevalier d'épines", 1860, 68, 23, 20, 1140, 52, COUL(150, 154, 182), COUL(196, 110, 255), M_RUEE | M_PIQUE | M_ONDE, true },
    { "mere_ronces", "La Mère des Ronces", 3120, 73, 21, 18, 3800, 53, COUL(62, 92, 66), COUL(200, 100, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — Monde 8, le Champ des Lames (v0.51)
    { "lame_errante", "Lame errante", 176, 59, 10, 30, 208, 54, COUL(196, 202, 224), COUL(200, 120, 255), M_PIQUE | M_RUEE, true },
    { "heaume_ombre", "Heaume vide", 198, 59, 10, 12, 212, 55, COUL(112, 116, 146), COUL(190, 110, 255), M_RUEE | M_ONDE, true },
    { "etendard_ombre", "Étendard déchiré", 182, 59, 10, 22, 208, 56, COUL(150, 40, 60), COUL(196, 120, 255), M_ONDE | M_ORBE, true },
    { "belier_fer", "Le Bélier de guerre", 1674, 69, 18, 14, 1200, 57, COUL(112, 74, 48), COUL(196, 110, 255), M_RUEE | M_ONDE | M_ORBE, true },
    { "melee", "La Grande Mêlée", 2912, 76, 17, 22, 4000, 58, COUL(120, 124, 154), COUL(200, 100, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — La montée vers la Forge des Étoiles (v0.52)
    { "comete_ombre", "Comète perdue", 183, 61, 10, 32, 220, 59, COUL(120, 150, 230), COUL(200, 120, 255), M_RUEE | M_PIQUE, true },
    { "lunule_ombre", "Lunule", 187, 61, 10, 26, 220, 60, COUL(226, 216, 180), COUL(190, 110, 255), M_ORBE | M_PIQUE, true },
    { "meteore_ombre", "Météore grognon", 203, 61, 10, 10, 224, 61, COUL(120, 96, 92), COUL(196, 120, 255), M_RUEE | M_ONDE, true },
    { "croissant", "Le Croissant affamé", 1722, 71, 19, 18, 1260, 62, COUL(240, 224, 170), COUL(196, 110, 255), M_RUEE | M_ONDE | M_ORBE, true },
    { "eclipse_ciel", "L'Éclipse", 2995, 78, 17, 24, 4200, 63, COUL(26, 16, 48), COUL(204, 110, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 4 — La Forge des Étoiles (v0.53)
    { "scorie_ombre", "Scorie grincheuse", 200, 62, 10, 12, 232, 64, COUL(86, 74, 88), COUL(210, 120, 255), M_RUEE | M_ONDE, true },
    { "eteignoir_ombre", "Éteignoir", 187, 62, 10, 28, 232, 65, COUL(186, 140, 72), COUL(196, 110, 255), M_PIQUE | M_ORBE, true },
    { "tenaille_ombre", "Tenailles folles", 192, 62, 10, 24, 232, 66, COUL(128, 130, 156), COUL(196, 120, 255), M_RUEE | M_PIQUE, true },
    { "soufflet", "Le Grand Soufflet", 1770, 73, 19, 16, 1320, 67, COUL(134, 74, 52), COUL(200, 110, 255), M_RUEE | M_ONDE | M_ORBE, true },
    { "enclume_fachee", "L'Enclume fâchée", 1770, 73, 19, 10, 1360, 68, COUL(108, 110, 140), COUL(200, 110, 255), M_RUEE | M_ONDE, true },
    { "nuit_vivante", "La Nuit vivante", 3078, 80, 18, 24, 4600, 69, COUL(24, 14, 44), COUL(204, 110, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 5 — Monde 1, la Cité des Balances (v0.54)
    { "robe_vide", "Robe sans juge", 198, 64, 11, 18, 244, 70, COUL(70, 40, 60), COUL(200, 110, 255), M_ONDE | M_ORBE, true },
    { "tampon_ombre", "Tampon furieux", 204, 64, 11, 12, 244, 71, COUL(150, 96, 60), COUL(196, 120, 255), M_RUEE | M_ONDE, true },
    { "paperasse", "Paperasse", 185, 64, 11, 30, 244, 72, COUL(232, 226, 208), COUL(200, 120, 255), M_PIQUE | M_ORBE, true },
    { "grand_code", "Le Grand Code", 1818, 75, 20, 14, 1420, 73, COUL(110, 34, 48), COUL(200, 110, 255), M_RUEE | M_ONDE | M_ORBE, true },
    { "parjure", "Le Parjure", 3162, 82, 18, 24, 4900, 74, COUL(34, 22, 58), COUL(206, 110, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 5 — Monde 2, la Prison des âmes (v0.55)
    { "trousseau", "Trousseau perdu", 195, 64, 11, 28, 252, 75, COUL(214, 176, 96), COUL(200, 120, 255), M_PIQUE | M_RUEE, true },
    { "boulet_fer", "Boulet rancunier", 208, 66, 11, 8, 252, 76, COUL(66, 68, 86), COUL(196, 120, 255), M_RUEE | M_ONDE, true },
    { "lanterne_aveugle", "Lanterne aveugle", 198, 66, 11, 18, 252, 77, COUL(96, 100, 130), COUL(120, 200, 255), M_ORBE | M_ONDE, true },
    { "grande_lanterne", "La Grande Lanterne", 1866, 77, 20, 16, 1480, 78, COUL(84, 88, 120), COUL(120, 200, 255), M_ORBE | M_ONDE | M_RUEE, true },
    { "effigie", "L'Effigie", 3245, 84, 19, 26, 5200, 79, COUL(22, 14, 36), COUL(206, 110, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 5 — Monde 3, le Quartier des Ombres volées (v0.56)
    { "parasol", "Parasol claqueur", 200, 66, 11, 26, 260, 80, COUL(226, 88, 70), COUL(200, 120, 255), M_PIQUE | M_RUEE, true },
    { "silhouette", "Silhouette découpée", 207, 66, 11, 20, 260, 81, COUL(40, 24, 66), COUL(206, 130, 255), M_RUEE | M_ORBE, true },
    { "volet", "Volet battant", 208, 67, 11, 10, 260, 82, COUL(70, 140, 160), COUL(196, 120, 255), M_ONDE | M_RUEE, true },
    { "gueule_noire", "La Gueule", 1914, 78, 21, 16, 1540, 83, COUL(24, 12, 40), COUL(210, 110, 255), M_ORBE | M_ONDE | M_RUEE, true },
    { "trop_plein", "Le Trop-plein", 3328, 86, 19, 22, 5500, 84, COUL(34, 20, 58), COUL(206, 110, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 5 — Monde 4, la Maison des Songes (v0.57)
    { "mouton", "Mouton noir", 208, 67, 11, 18, 268, 85, COUL(46, 38, 70), COUL(206, 130, 255), M_RUEE, true },
    { "traversin", "Traversin tordu", 219, 69, 11, 10, 268, 86, COUL(206, 196, 226), COUL(200, 120, 255), M_RUEE | M_ONDE, true },
    { "drap_hante", "Drap froissé", 208, 69, 11, 26, 268, 87, COUL(226, 222, 240), COUL(206, 120, 255), M_PIQUE | M_ORBE, true },
    { "reveil", "Le Grand Réveil", 1961, 81, 21, 18, 1600, 88, COUL(196, 80, 84), COUL(230, 130, 255), M_ONDE | M_RUEE | M_PIQUE, true },
    { "tireur_fils", "Le Tireur de fils", 3411, 89, 20, 24, 5800, 89, COUL(30, 18, 50), COUL(210, 110, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 5 — Monde 5, l'École de Magie, autrefois (v0.58)
    { "mannequin", "Mannequin d'exercice", 217, 71, 12, 14, 276, 90, COUL(224, 186, 104), COUL(210, 60, 60), M_RUEE, true },
    { "pate_encre", "Pâté d'encre", 211, 71, 12, 20, 276, 91, COUL(34, 40, 110), COUL(250, 240, 210), M_ORBE | M_PIQUE, true },
    { "armure_couloir", "Armure de couloir", 228, 71, 12, 12, 276, 92, COUL(150, 160, 182), COUL(214, 50, 60), M_RUEE | M_ONDE, true },
    { "racine_rouge", "Racine qui bat", 220, 71, 12, 22, 276, 93, COUL(176, 30, 48), COUL(255, 190, 110), M_PIQUE | M_ONDE, true },
    { "copie_double", "La Copie double", 2009, 83, 22, 20, 1700, 94, COUL(250, 246, 232), COUL(220, 40, 50), M_ONDE | M_ORBE | M_PIQUE, true },
    { "statue_souffle", "La Statue qui respire", 3494, 91, 20, 22, 6000, 95, COUL(226, 220, 226), COUL(230, 40, 60), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 5 — Monde 6, la Montagne des Lampes (v0.59)
    { "chauve_suie", "Chauve-souris de suie", 211, 71, 12, 28, 284, 96, COUL(44, 40, 58), COUL(255, 170, 70), M_PIQUE | M_RUEE, true },
    { "congere", "Congère", 230, 72, 12, 10, 284, 97, COUL(226, 238, 250), COUL(90, 150, 220), M_RUEE | M_ONDE, true },
    { "lampe_morte", "Lampe morte", 217, 72, 12, 20, 284, 98, COUL(112, 84, 66), COUL(170, 110, 240), M_ORBE | M_PIQUE, true },
    { "eboulis", "L'Éboulis", 2057, 84, 22, 14, 1800, 99, COUL(104, 112, 142), COUL(255, 190, 90), M_ONDE | M_RUEE, true },
    { "main_restee", "La Main restée", 3578, 93, 21, 24, 6200, 100, COUL(26, 16, 44), COUL(180, 100, 250), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // Chapitre 5 — Monde 7, les Terres sans Loi (v0.60)
    { "drapeau_fou", "Drapeau susceptible", 221, 72, 12, 24, 292, 101, COUL(206, 70, 60), COUL(250, 220, 120), M_PIQUE | M_ONDE, true },
    { "epineux", "Buisson voyageur", 232, 74, 12, 20, 292, 102, COUL(176, 128, 76), COUL(230, 90, 60), M_RUEE, true },
    { "tampon_oui", "Tampon officiel", 226, 74, 12, 14, 292, 103, COUL(140, 84, 56), COUL(200, 40, 50), M_RUEE | M_ORBE, true },
    { "percepteur", "Le Grand Coffre", 2105, 87, 23, 16, 1900, 104, COUL(150, 92, 50), COUL(250, 214, 100), M_ONDE | M_RUEE | M_ORBE, true },
    { "bon_plaisir", "Le Bon Plaisir", 3661, 96, 21, 22, 6400, 105, COUL(232, 184, 72), COUL(200, 40, 60), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // v0.61 : le Grand Tribunal. Avant le noir, c'est le bâtiment qui s'agite ; après, des formes d'ombre. Nox n'a personne avec lui.
    { "dossier", "Dossier affamé", 229, 76, 13, 18, 300, 106, COUL(214, 186, 132), COUL(190, 40, 50), M_RUEE | M_ONDE, true },
    { "robe_plaid", "Robe plaideuse", 231, 76, 13, 22, 300, 107, COUL(38, 34, 52), COUL(240, 236, 226), M_PIQUE | M_ORBE, true },
    { "maillet", "Maillet nerveux", 234, 76, 13, 16, 300, 108, COUL(134, 78, 48), COUL(230, 190, 90), M_RUEE | M_ONDE, true },
    { "remous", "Remous de noir", 238, 76, 13, 24, 310, 109, COUL(30, 16, 52), COUL(176, 110, 255), M_ONDE | M_ORBE, true },
    { "regard_noir", "Regard perdu", 234, 76, 13, 26, 310, 110, COUL(46, 26, 80), COUL(236, 220, 255), M_PIQUE | M_ORBE, true },
    { "procedure", "La Grande Procédure", 2153, 89, 23, 18, 2000, 111, COUL(236, 224, 196), COUL(200, 40, 52), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "grande_nuit", "La Grande Nuit", 2500, 89, 23, 20, 2600, 112, COUL(24, 12, 44), COUL(190, 120, 255), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "nox_proces", "Nox", 2700, 89, 23, 26, 4000, 113, COUL(22, 18, 30), COUL(228, 228, 242), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "devoreur", "Le Dévoreur des Ombres", 4600, 98, 22, 26, 9000, 114, COUL(22, 14, 36), COUL(228, 228, 242), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // v0.62 : le Vide. Ce n'est personne : un trou, déguisé avec ce qu'il a mangé
    { "confettis", "Confettis affamés", 239, 78, 13, 26, 320, 115, COUL(240, 90, 100), COUL(250, 200, 70), M_RUEE | M_ONDE, true },
    { "lampion_vide", "Lampion vide", 242, 78, 13, 20, 320, 116, COUL(212, 84, 78), COUL(240, 196, 96), M_PIQUE | M_ORBE, true },
    { "ballon", "Ballon sans enfant", 236, 78, 13, 24, 320, 117, COUL(92, 150, 230), COUL(240, 236, 226), M_ONDE | M_ORBE, true },
    { "manege_fou", "Le Manège sans chevaux", 2201, 90, 24, 18, 2400, 118, COUL(214, 70, 78), COUL(236, 184, 84), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "jour_vide", "Le Jour sans nom", 3827, 100, 22, 22, 4200, 119, COUL(224, 178, 96), COUL(255, 226, 130), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // v0.63 : le Vide, en uniforme
    { "valise", "Valise affamée", 244, 80, 13, 26, 330, 120, COUL(176, 110, 60), COUL(240, 200, 110), M_RUEE | M_PIQUE, true },
    { "mouette", "Mouette creuse", 242, 80, 13, 28, 330, 121, COUL(236, 240, 246), COUL(246, 186, 70), M_PIQUE | M_ONDE, true },
    { "bouee_vide", "Bouée percée", 249, 80, 13, 20, 330, 122, COUL(224, 70, 66), COUL(250, 246, 236), M_ONDE | M_ORBE, true },
    { "chaudiere", "La Chaudière creuse", 2248, 93, 24, 18, 2500, 123, COUL(176, 104, 62), COUL(236, 186, 96), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "faux_port", "Le Port qui n'existe pas", 3910, 102, 23, 22, 4400, 124, COUL(52, 74, 124), COUL(255, 220, 130), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // v0.64 : le Vide, en costume de scène
    { "marionnette", "Marionnette sans fils", 250, 81, 13, 26, 340, 125, COUL(222, 176, 130), COUL(200, 60, 80), M_RUEE | M_PIQUE, true },
    { "projecteur", "Projecteur aveugle", 254, 81, 13, 20, 340, 126, COUL(70, 76, 100), COUL(255, 236, 160), M_ORBE | M_ONDE, true },
    { "costume_creux", "Costume sans personne", 248, 81, 13, 24, 340, 127, COUL(120, 60, 130), COUL(240, 196, 90), M_RUEE | M_ONDE, true },
    { "decor_mord", "Le Décor qui mord", 2296, 95, 25, 18, 2600, 128, COUL(214, 176, 130), COUL(196, 92, 70), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "rideau_rien", "Le Rideau qui ne tombe pas", 3994, 104, 23, 22, 4600, 129, COUL(180, 34, 52), COUL(240, 196, 90), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // v0.65 : le Vide, de la couleur de la neige
    { "lievre", "Lièvre effacé", 250, 83, 14, 30, 350, 130, COUL(240, 244, 252), COUL(170, 186, 214), M_RUEE | M_PIQUE, true },
    { "flocon", "Flocon affamé", 255, 83, 14, 24, 350, 131, COUL(186, 220, 250), COUL(250, 252, 255), M_ORBE | M_ONDE, true },
    { "souche", "Souche blanche", 261, 83, 14, 16, 350, 132, COUL(226, 226, 222), COUL(70, 72, 86), M_ONDE | M_RUEE, true },
    { "bonhomme", "Le Bonhomme sans hiver", 2344, 96, 25, 18, 2700, 133, COUL(244, 248, 255), COUL(214, 60, 66), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "harfang", "Le Grand Harfang", 4077, 106, 24, 24, 4800, 134, COUL(246, 249, 255), COUL(150, 168, 206), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    // v0.66 : le dernier trou, et ce que la mer lui a laissé
    { "crabe_sec", "Crabe sans marée", 265, 85, 14, 20, 360, 135, COUL(224, 96, 72), COUL(250, 236, 220), M_RUEE | M_PIQUE, true },
    { "filet", "Filet affamé", 258, 85, 14, 24, 360, 136, COUL(90, 130, 120), COUL(240, 190, 90), M_ONDE | M_RUEE, true },
    { "bouteille", "Bouteille sans message", 250, 84, 14, 28, 360, 137, COUL(110, 190, 150), COUL(236, 244, 240), M_ORBE | M_PIQUE, true },
    { "bernard", "Le Bernard sans coquille", 2450, 97, 25, 18, 2800, 138, COUL(232, 120, 84), COUL(250, 226, 196), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "epave", "L'Épave qui marche", 2700, 102, 25, 18, 3000, 139, COUL(128, 92, 70), COUL(130, 220, 210), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "vague", "La Vague qui ne retombe pas", 4900, 115, 24, 24, 5200, 140, COUL(236, 244, 255), COUL(120, 176, 230), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
    { "nox", "Nox", 1206, 31, 7, 12, 0, 9, COUL(16, 12, 20), COUL(230, 230, 240), M_RUEE | M_ONDE | M_ORBE | M_PIQUE, true },
};
#define NB_TYPES (int)(sizeof(ENNEMIS) / sizeof(ENNEMIS[0]))

typedef struct {
    const char *id;
    const char *membres[3];
    bool boss;
} Groupe;

static const Groupe GROUPES[] = {
    { "brume", { "brume", "brume", NULL }, false },
    { "corbeau", { "corbeau", "brume", NULL }, false },
    { "chauve", { "chauve", "chauve", "chauve" }, false },
    { "vent", { "brume", "chauve", NULL }, false },
    { "temple", { "corbeau", "brume", "brume" }, false },
    { "sentinelle", { "sentinelle", "brume", NULL }, true },
    { "gardien", { "brume", "gardien", "brume" }, true },
    { "follets", { "follet", "follet", NULL }, false },
    { "loups", { "loup", "loup", NULL }, false },
    { "foret", { "loup", "follet", NULL }, false },
    { "sous_bois", { "ecorce", "follet", "follet" }, false },
    { "meute", { "loup", "loup", "loup" }, false },
    { "gardien_ecorce", { "follet", "gardien_ecorce", "follet" }, true },
    { "devoreuse", { "devoreuse", NULL, NULL }, true },
    { "reflets", { "reflet", "reflet", NULL }, false },
    { "eclats", { "eclat", "eclat", "eclat" }, false },
    { "ville", { "reflet", "eclat", NULL }, false },
    { "jardin", { "ombre_errante", "eclat", NULL }, false },
    { "palais", { "reflet", "ombre_errante", "eclat" }, false },
    { "ombres", { "ombre_errante", "ombre_errante", NULL }, false },
    { "double", { "eclat", "double", "eclat" }, true },
    { "psyche", { "psyche", NULL, NULL }, true },
    { "gouttes", { "goutte", "goutte", NULL }, false },
    { "crapauds", { "crapaud", "goutte", NULL }, false },
    { "libellules", { "libellule", "libellule", "libellule" }, false },
    { "vallee", { "goutte", "libellule", NULL }, false },
    { "bois_gris", { "crapaud", "libellule", NULL }, false },
    { "temple_eaux", { "crapaud", "goutte", "libellule" }, false },
    { "vasiere", { "goutte", "vasiere", "goutte" }, true },
    { "buveur", { "buveur", NULL, NULL }, true },
    { "braises", { "braise_morte", "braise_morte", NULL }, false },
    { "salamandres", { "salamandre", "braise_morte", NULL }, false },
    { "cendres", { "chauve_cendre", "chauve_cendre", "chauve_cendre" }, false },
    { "mines", { "salamandre", "chauve_cendre", NULL }, false },
    { "cratere", { "salamandre", "braise_morte", "chauve_cendre" }, false },
    { "golem", { "braise_morte", "golem", "braise_morte" }, true },
    { "givrenoir", { "givrenoir", NULL, NULL }, true },
    { "etincelles", { "etincelle", "etincelle", "etincelle" }, false },
    { "vautours", { "vautour", "vautour", NULL }, false },
    { "plateau", { "vautour", "etincelle", NULL }, false },
    { "sentinelles", { "sentinelle_orage", "etincelle", NULL }, false },
    { "tour", { "sentinelle_orage", "vautour", "etincelle" }, false },
    { "colosse", { "etincelle", "colosse", "etincelle" }, true },
    { "oeil_orage", { "oeil_orage", NULL, NULL }, true },
    // v0.23 : Bastion des Remparts
    { "soldats", { "soldat_ombre", "soldat_ombre", NULL }, false },
    { "rodeurs", { "rodeur", "rodeur", NULL }, false },
    { "corbeaux_guet", { "corbeau_guet", "corbeau_guet", "corbeau_guet" }, false },
    { "siege", { "soldat_ombre", "boulet", NULL }, false },
    { "breche", { "rodeur", "corbeau_guet", "boulet" }, false },
    { "assaut", { "soldat_ombre", "rodeur", "soldat_ombre" }, false },
    { "belier", { "boulet", "belier", "boulet" }, true },
    { "briseur", { "briseur", NULL, NULL }, true },
    // v0.23 : Ruines du Sablier
    { "scarabees", { "scarabee", "scarabee", NULL }, false },
    { "tourbillons", { "tourbillon", "tourbillon", "tourbillon" }, false },
    { "faucons", { "faucon", "faucon", NULL }, false },
    { "desert", { "scarabee", "tourbillon", NULL }, false },
    { "ruines", { "echo", "faucon", NULL }, false },
    { "heures", { "echo", "scarabee", "tourbillon" }, false },
    { "colosse_heures", { "tourbillon", "colosse_heures", "tourbillon" }, true },
    { "horloge_noire", { "horloge_noire", NULL, NULL }, true },
    // v0.25 : le château de Nox
    { "lames", { "lame_ombre", "lame_ombre", NULL }, false },
    { "griffes", { "griffe_ombre", "griffe_ombre", NULL }, false },
    { "ailes", { "aile_ombre", "aile_ombre", "aile_ombre" }, false },
    { "orbes", { "orbe_ombre", "orbe_ombre", NULL }, false },
    { "reflets_o", { "reflet_ombre", "lame_ombre", NULL }, false },
    { "ch_ombres", { "lame_ombre", "griffe_ombre", "orbe_ombre" }, false },
    { "cauchemar", { "reflet_ombre", "aile_ombre", "griffe_ombre" }, false },
    { "grande_forme", { "orbe_ombre", "grande_forme", "orbe_ombre" }, true },
    { "echo_nox", { "echo_nox", NULL, NULL }, true },
    { "nox_final", { "nox", NULL, NULL }, true },
    // v0.26 : chapitre 2, laboratoire 1
    { "automates", { "automate", "automate", NULL }, false },
    { "fioles_agitees", { "fiole_agitee", "fiole_agitee", "fiole_agitee" }, false },
    { "spores", { "spore", "spore", NULL }, false },
    { "labo_mix", { "automate", "fiole_agitee", "spore" }, false },
    { "gardien_labo", { "automate", "gardien_labo", "automate" }, true },
    // v0.27 : laboratoire 2
    { "bulles", { "bulle", "bulle", "bulle" }, false },
    { "crabes", { "crabe", "crabe", NULL }, false },
    { "labo2_mix", { "crabe", "bulle", "automate" }, false },
    { "scaphandrier", { "crabe", "scaphandrier", "crabe" }, true },
    // v0.28 : laboratoire 3
    { "l3_braises", { "braise", "braise", "braise" }, false },
    { "enclumes", { "enclume", "enclume", NULL }, false },
    { "labo3_mix", { "enclume", "braise", "bulle" }, false },
    { "forgeuse", { "enclume", "forgeuse", "enclume" }, true },
    // v0.29 : laboratoire 4
    { "l4_etincelles", { "etincelle_errante", "etincelle_errante", "etincelle_errante" }, false },
    { "bobines", { "bobine", "bobine", NULL }, false },
    { "labo4_mix", { "bobine", "etincelle_errante", "enclume" }, false },
    { "conducteur", { "bobine", "conducteur", "bobine" }, true },
    // v0.30 : laboratoire 5
    { "rouages", { "rouage", "rouage", NULL }, false },
    { "petits_sabliers", { "petit_sablier", "petit_sablier", "petit_sablier" }, false },
    { "labo5_mix", { "rouage", "petit_sablier", "bobine" }, false },
    { "gardien_temps", { "rouage", "gardien_temps", "rouage" }, true },
    // v0.31 : dimension 1
    { "d1_plumes", { "plume_ombre", "plume_ombre", "plume_ombre" }, false },
    { "d1_rafales", { "rafale_ombre", "rafale_ombre", NULL }, false },
    { "d1_mix", { "rafale_ombre", "plume_ombre", "plume_ombre" }, false },
    { "d1_heraut", { "rafale_ombre", "heraut", "rafale_ombre" }, true },
    // v0.32 : dimension 2
    { "d2_eclats", { "eclat_ombre", "eclat_ombre", "eclat_ombre" }, false },
    { "d2_echos", { "echo_ombre", "echo_ombre", NULL }, false },
    { "d2_mix", { "echo_ombre", "eclat_ombre", "plume_ombre" }, false },
    { "d2_brisure", { "echo_ombre", "brisure", "echo_ombre" }, true },
    // v0.33 : dimension 3
    { "d3_poussieres", { "poussiere_ombre", "poussiere_ombre", "poussiere_ombre" }, false },
    { "d3_eclipses", { "eclipse_ombre", "eclipse_ombre", NULL }, false },
    { "d3_mix", { "eclipse_ombre", "poussiere_ombre", "echo_ombre" }, false },
    { "d3_eclipse", { "eclipse_ombre", "eclipse", "eclipse_ombre" }, true },
    // v0.34 : dimension 4
    { "d4_miettes", { "miette_ombre", "miette_ombre", "miette_ombre" }, false },
    { "d4_araignees", { "araignee_ombre", "araignee_ombre", NULL }, false },
    { "d4_mix", { "araignee_ombre", "miette_ombre", "eclipse_ombre" }, false },
    { "d4_cauchemar", { "araignee_ombre", "cauchemar", "araignee_ombre" }, true },
    { "chaos_d4", { "chaos_ennemi", NULL, NULL }, true },
    // v0.35 : dimension 5
    { "d5_souvenirs", { "souvenir_ombre", "souvenir_ombre", "souvenir_ombre" }, false },
    { "d5_gardiens", { "gardien_blanc", "gardien_blanc", NULL }, false },
    { "d5_mix", { "gardien_blanc", "souvenir_ombre", "araignee_ombre" }, false },
    { "chaos_d5", { "chaos_ennemi", NULL, NULL }, true },
    { "d5_emprise", { "souvenir_ombre", "emprise", "souvenir_ombre" }, true },
    // v0.36 : chapitre 3, monde 1
    { "ab_meduses", { "meduse_ombre", "meduse_ombre", "meduse_ombre" }, false },
    { "ab_crabes", { "crabe_ombre", "crabe_ombre", NULL }, false },
    { "ab_mix", { "crabe_ombre", "anguille_ombre", "meduse_ombre" }, false },
    { "ab_anguilles", { "anguille_ombre", "anguille_ombre", "anguille_ombre" }, false },
    { "ab_crabe_noir", { "crabe_ombre", "crabe_noir", "crabe_ombre" }, true },
    { "ab_murene", { "anguille_ombre", "murene", "anguille_ombre" }, true },
    // v0.37 : chapitre 3, Glacebrume
    { "gl_loups", { "loup_ombre", "loup_ombre", "loup_ombre" }, false },
    { "gl_hiboux", { "harfang_ombre", "harfang_ombre", NULL }, false },
    { "gl_givrelins", { "givrelin", "givrelin", NULL }, false },
    { "gl_mix", { "loup_ombre", "givrelin", "harfang_ombre" }, false },
    { "gl_loup_noir", { "loup_ombre", "loup_noir", "loup_ombre" }, true },
    { "gl_colosse", { "givrelin", "colosse_givre", "givrelin" }, true },
    // v0.38 : chapitre 3, Rouages
    { "rg_rouages", { "rouage_ombre", "rouage_ombre", NULL }, false },
    { "rg_ressorts", { "ressort_ombre", "ressort_ombre", "ressort_ombre" }, false },
    { "rg_coucous", { "coucou_ombre", "coucou_ombre", NULL }, false },
    { "rg_mix", { "rouage_ombre", "ressort_ombre", "coucou_ombre" }, false },
    { "rg_automate_noir", { "ressort_ombre", "automate_noir", "ressort_ombre" }, true },
    { "rg_mecanisme", { "rouage_ombre", "mecanisme", "rouage_ombre" }, true },
    // v0.39 : chapitre 3, le Marais des Lucioles
    { "lc_crapauds", { "crapaud_ombre", "crapaud_ombre", NULL }, false },
    { "lc_moustiques", { "moustique_ombre", "moustique_ombre", "moustique_ombre" }, false },
    { "lc_herons", { "heron_ombre", "heron_ombre", NULL }, false },
    { "lc_mix", { "crapaud_ombre", "heron_ombre", "moustique_ombre" }, false },
    { "lc_crapaud_noir", { "moustique_ombre", "crapaud_noir", "moustique_ombre" }, true },
    { "lc_feufollet", { "heron_ombre", "feufollet", "heron_ombre" }, true },
    // v0.40 : chapitre 3, la Jungle des Titans
    { "jg_serpents", { "serpent_ombre", "serpent_ombre", "serpent_ombre" }, false },
    { "jg_scarabees", { "scarabee_ombre", "scarabee_ombre", NULL }, false },
    { "jg_perroquets", { "perroquet_ombre", "perroquet_ombre", NULL }, false },
    { "jg_mix", { "scarabee_ombre", "serpent_ombre", "perroquet_ombre" }, false },
    { "jg_panthere_noire", { "serpent_ombre", "panthere_noire", "serpent_ombre" }, true },
    { "jg_titan", { "scarabee_ombre", "titan_ombre", "scarabee_ombre" }, true },
    // v0.41 : chapitre 3, les Canyons Rouges
    { "cy_scorpions", { "scorpion_ombre", "scorpion_ombre", NULL }, false },
    { "cy_coyotes", { "coyote_ombre", "coyote_ombre", "coyote_ombre" }, false },
    { "cy_buses", { "buse_ombre", "buse_ombre", NULL }, false },
    { "cy_mix", { "coyote_ombre", "scorpion_ombre", "buse_ombre" }, false },
    { "cy_vautour", { "buse_ombre", "vautour_noir", "buse_ombre" }, true },
    { "cy_cyclone", { "coyote_ombre", "cyclone", "coyote_ombre" }, true },
    // v0.43 : la Geôle d'Obsidienne
    { "ge_spectres", { "spectre", "spectre", "spectre" }, false },
    { "ge_chaines", { "chaine_ombre", "chaine_ombre", NULL }, false },
    { "ge_verrous", { "verrou_ombre", "spectre", NULL }, false },
    { "ge_guetteurs", { "guetteur", "guetteur", "guetteur" }, false },
    { "ge_mix1", { "guetteur", "verrou_ombre", "spectre" }, false },
    { "ge_mix2", { "chaine_ombre", "spectre", "chaine_ombre" }, false },
    { "ge_mix3", { "verrou_ombre", "guetteur", "verrou_ombre" }, false },
    { "ge_garde1", { "verrou_ombre", "verrou_ombre", "verrou_ombre" }, false },
    { "ge_garde2", { "spectre", "chaine_ombre", "spectre" }, false },
    { "ge_garde3", { "guetteur", "verrou_ombre", "guetteur" }, false },
    { "ge_porte_cles", { "spectre", "porte_cles", "spectre" }, true },
    { "ge_geolier", { "verrou_ombre", "geolier", "guetteur" }, true },
    // v0.44 : chapitre 4, les Moissons d'Or
    { "mo_corneilles", { "corneille_ombre", "corneille_ombre", "corneille_ombre" }, false },
    { "mo_gerbes", { "gerbe_ombre", "gerbe_ombre", NULL }, false },
    { "mo_mulots", { "mulot_ombre", "mulot_ombre", "mulot_ombre" }, false },
    { "mo_mix", { "gerbe_ombre", "mulot_ombre", "corneille_ombre" }, false },
    { "mo_epouvantail", { "corneille_ombre", "epouvantail_noir", "corneille_ombre" }, true },
    { "mo_moulin", { "gerbe_ombre", "moulin_ombre", "gerbe_ombre" }, true },
    // v0.45 : chapitre 4, la Cité des Masques
    { "mq_masques", { "masque_vide", "masque_vide", "masque_vide" }, false },
    { "mq_danseurs", { "danseur_ombre", "danseur_ombre", NULL }, false },
    { "mq_pages", { "page_ombre", "page_ombre", NULL }, false },
    { "mq_mix", { "page_ombre", "masque_vide", "danseur_ombre" }, false },
    { "mq_souffleur", { "masque_vide", "souffleur", "masque_vide" }, true },
    { "mq_bal", { "danseur_ombre", "bal_ombre", "danseur_ombre" }, true },
    // v0.46 : chapitre 4, la Grande Bibliothèque
    { "li_lettres", { "lettre_ombre", "lettre_ombre", "lettre_ombre" }, false },
    { "li_livres", { "livre_mordant", "livre_mordant", NULL }, false },
    { "li_taches", { "tache_encre", "tache_encre", NULL }, false },
    { "li_mix", { "livre_mordant", "lettre_ombre", "tache_encre" }, false },
    { "li_relieur", { "livre_mordant", "relieur", "livre_mordant" }, true },
    { "li_rature", { "lettre_ombre", "rature", "lettre_ombre" }, true },
    // v0.47 : chapitre 4, Profonde-Veine
    { "mi_pioches", { "pioche_ombre", "pioche_ombre", "pioche_ombre" }, false },
    { "mi_wagons", { "wagon_ombre", "wagon_ombre", NULL }, false },
    { "mi_gaz", { "gaz_ombre", "gaz_ombre", NULL }, false },
    { "mi_mix", { "wagon_ombre", "pioche_ombre", "gaz_ombre" }, false },
    { "mi_locomotive", { "wagon_ombre", "locomotive", "wagon_ombre" }, true },
    { "mi_foreuse", { "pioche_ombre", "foreuse", "pioche_ombre" }, true },
    // v0.48 : chapitre 4, Monts des Bambous
    { "bb_ombrelles", { "ombrelle_ombre", "ombrelle_ombre", "ombrelle_ombre" }, false },
    { "bb_carpes", { "carpe_ombre", "carpe_ombre", NULL }, false },
    { "bb_bambous", { "bambou_ombre", "bambou_ombre", NULL }, false },
    { "bb_mix", { "carpe_ombre", "bambou_ombre", "ombrelle_ombre" }, false },
    { "bb_tigre", { "ombrelle_ombre", "tigre_papier", "ombrelle_ombre" }, true },
    { "bb_grande_brume", { "carpe_ombre", "grande_brume", "carpe_ombre" }, true },
    // v0.49 : chapitre 4, Vallon des Échos
    { "ec_cloches", { "cloche_ombre", "cloche_ombre", "cloche_ombre" }, false },
    { "ec_tambours", { "tambour_ombre", "tambour_ombre", NULL }, false },
    { "ec_notes", { "note_ombre", "note_ombre", "note_ombre" }, false },
    { "ec_mix", { "tambour_ombre", "note_ombre", "cloche_ombre" }, false },
    { "ec_metronome", { "note_ombre", "metronome", "note_ombre" }, true },
    { "ec_vacarme", { "cloche_ombre", "vacarme", "tambour_ombre" }, true },
    // v0.50 : chapitre 4, Royaume des Ronces
    { "ro_roses", { "rose_ombre", "rose_ombre", NULL }, false },
    { "ro_guepes", { "guepe_ombre", "guepe_ombre", "guepe_ombre" }, false },
    { "ro_herissons", { "herisson_ombre", "herisson_ombre", NULL }, false },
    { "ro_mix", { "herisson_ombre", "rose_ombre", "guepe_ombre" }, false },
    { "ro_chevalier", { "guepe_ombre", "chevalier_epines", "guepe_ombre" }, true },
    { "ro_mere", { "rose_ombre", "mere_ronces", "rose_ombre" }, true },
    // v0.51 : chapitre 4, Champ des Lames
    { "lm_lames", { "lame_errante", "lame_errante", "lame_errante" }, false },
    { "lm_heaumes", { "heaume_ombre", "heaume_ombre", NULL }, false },
    { "lm_etendards", { "etendard_ombre", "etendard_ombre", NULL }, false },
    { "lm_mix", { "heaume_ombre", "etendard_ombre", "lame_errante" }, false },
    { "lm_belier", { "lame_errante", "belier_fer", "lame_errante" }, true },
    { "lm_melee", { "heaume_ombre", "melee", "etendard_ombre" }, true },
    // v0.52 : la montée vers la Forge des Étoiles
    { "fo_cometes", { "comete_ombre", "comete_ombre", "comete_ombre" }, false },
    { "fo_lunules", { "lunule_ombre", "lunule_ombre", NULL }, false },
    { "fo_meteores", { "meteore_ombre", "meteore_ombre", NULL }, false },
    { "fo_mix", { "meteore_ombre", "lunule_ombre", "comete_ombre" }, false },
    { "fo_croissant", { "lunule_ombre", "croissant", "lunule_ombre" }, true },
    { "fo_eclipse", { "comete_ombre", "eclipse_ciel", "comete_ombre" }, true },
    // v0.53 : la Forge des Étoiles
    { "fg_scories", { "scorie_ombre", "scorie_ombre", NULL }, false },
    { "fg_eteignoirs", { "eteignoir_ombre", "eteignoir_ombre", "eteignoir_ombre" }, false },
    { "fg_tenailles", { "tenaille_ombre", "tenaille_ombre", NULL }, false },
    { "fg_mix", { "scorie_ombre", "tenaille_ombre", "eteignoir_ombre" }, false },
    { "fg_soufflet", { "eteignoir_ombre", "soufflet", NULL }, true },
    { "fg_enclume", { "tenaille_ombre", "enclume_fachee", "tenaille_ombre" }, true },
    // v0.54 : chapitre 5, la Cité des Balances
    { "cb_robes", { "robe_vide", "robe_vide", NULL }, false },
    { "cb_tampons", { "tampon_ombre", "tampon_ombre", NULL }, false },
    { "cb_papiers", { "paperasse", "paperasse", "paperasse" }, false },
    { "cb_mix", { "tampon_ombre", "robe_vide", "paperasse" }, false },
    { "cb_code", { "paperasse", "grand_code", NULL }, true },
    { "cb_parjure", { "robe_vide", "parjure", NULL }, true },
    // v0.55 : chapitre 5, la Prison des âmes
    { "pa_cles", { "trousseau", "trousseau", "trousseau" }, false },
    { "pa_boulets", { "boulet_fer", "boulet_fer", NULL }, false },
    { "pa_lampes", { "lanterne_aveugle", "lanterne_aveugle", NULL }, false },
    { "pa_mix", { "boulet_fer", "lanterne_aveugle", "trousseau" }, false },
    { "pa_ronde", { "lanterne_aveugle", "grande_lanterne", "lanterne_aveugle" }, true },
    { "pa_effigie", { "trousseau", "effigie", "trousseau" }, true },
    // v0.56 : chapitre 5, le Quartier des Ombres volées
    { "qo_parasols", { "parasol", "parasol", "parasol" }, false },
    { "qo_volets", { "volet", "volet", NULL }, false },
    { "qo_silhouettes", { "silhouette", "silhouette", NULL }, false },
    { "qo_mix", { "volet", "silhouette", "parasol" }, false },
    { "qo_gueule", { "silhouette", "gueule_noire", NULL }, true },
    { "qo_trop", { "silhouette", "trop_plein", "silhouette" }, true },
    // v0.57 : chapitre 5, la Maison des Songes
    { "so_moutons", { "mouton", "mouton", "mouton" }, false },
    { "so_draps", { "drap_hante", "drap_hante", NULL }, false },
    { "so_traversins", { "traversin", "traversin", NULL }, false },
    { "so_mix", { "traversin", "drap_hante", "mouton" }, false },
    { "so_reveil", { "mouton", "reveil", NULL }, true },
    { "so_fils", { "drap_hante", "tireur_fils", "drap_hante" }, true },
    // v0.58 : chapitre 5, l'École de Magie, autrefois
    { "ja_lecon", { "mannequin", "mannequin", NULL }, false },
    { "ja_duel", { "mannequin", "mannequin", "mannequin" }, false },
    { "ja_encre", { "pate_encre", "pate_encre", NULL }, false },
    { "ja_encres", { "pate_encre", "mannequin", "pate_encre" }, false },
    { "ja_armures", { "armure_couloir", "armure_couloir", NULL }, false },
    { "ja_armure", { "armure_couloir", NULL, NULL }, false },
    { "ja_racines", { "racine_rouge", "racine_rouge", NULL }, false },
    { "ja_racines_3", { "racine_rouge", "armure_couloir", "racine_rouge" }, false },
    { "ja_copie", { "pate_encre", "copie_double", NULL }, true },
    { "ja_statue", { "racine_rouge", "statue_souffle", "racine_rouge" }, true },
    // v0.59 : chapitre 5, la Montagne des Lampes
    { "mt_suies", { "chauve_suie", "chauve_suie", NULL }, false },
    { "mt_neiges", { "congere", "congere", NULL }, false },
    { "mt_mortes", { "lampe_morte", "lampe_morte", NULL }, false },
    { "mt_mix", { "lampe_morte", "chauve_suie", "congere" }, false },
    { "mt_eboulis", { "congere", "eboulis", NULL }, true },
    { "mt_main", { "lampe_morte", "main_restee", "lampe_morte" }, true },
    // v0.60 : chapitre 5, les Terres sans Loi
    { "ts_drapeaux", { "drapeau_fou", "drapeau_fou", NULL }, false },
    { "ts_epineux", { "epineux", "epineux", NULL }, false },
    { "ts_tampons", { "tampon_oui", "tampon_oui", NULL }, false },
    { "ts_mix", { "epineux", "drapeau_fou", "tampon_oui" }, false },
    { "ts_percepteur", { "tampon_oui", "percepteur", NULL }, true },
    { "ts_plaisir", { "tampon_oui", "bon_plaisir", "tampon_oui" }, true },
    { "gt_dossiers", { "dossier", "dossier", NULL }, false },      // v0.61
    { "gt_robes", { "robe_plaid", "robe_plaid", NULL }, false },
    { "gt_maillets", { "maillet", "maillet", NULL }, false },
    { "gt_mix", { "robe_plaid", "dossier", "maillet" }, false },
    { "gt_remous", { "remous", "remous", NULL }, false },
    { "gt_regards", { "regard_noir", "remous", "regard_noir" }, false },
    { "gt_procedure", { "dossier", "procedure", "dossier" }, true },
    { "gt_nuit", { "regard_noir", "grande_nuit", "regard_noir" }, true },
    { "gt_nox", { "nox_proces", NULL, NULL }, true },
    { "gt_devoreur", { "devoreur", NULL, NULL }, true },
    { "ft_confettis", { "confettis", "confettis", NULL }, false },      // v0.62
    { "ft_lampions", { "lampion_vide", "confettis", NULL }, false },
    { "ft_ballons", { "ballon", "ballon", NULL }, false },
    { "ft_mix", { "ballon", "lampion_vide", "confettis" }, false },
    { "ft_manege", { "confettis", "manege_fou", "confettis" }, true },
    { "ft_jour", { "ballon", "jour_vide", "lampion_vide" }, true },
    { "pq_valises", { "valise", "valise", NULL }, false },      // v0.63
    { "pq_mouettes", { "mouette", "mouette", NULL }, false },
    { "pq_bouees", { "bouee_vide", "valise", NULL }, false },
    { "pq_mix", { "mouette", "bouee_vide", "valise" }, false },
    { "pq_chaudiere", { "valise", "chaudiere", "valise" }, true },
    { "pq_port", { "mouette", "faux_port", "bouee_vide" }, true },
    { "th_marionnettes", { "marionnette", "marionnette", NULL }, false },      // v0.64
    { "th_projecteurs", { "projecteur", "marionnette", NULL }, false },
    { "th_costumes", { "costume_creux", "costume_creux", NULL }, false },
    { "th_mix", { "marionnette", "costume_creux", "projecteur" }, false },
    { "th_decor", { "marionnette", "decor_mord", "marionnette" }, true },
    { "th_rideau", { "projecteur", "rideau_rien", "costume_creux" }, true },
    { "bl_lievres", { "lievre", "lievre", NULL }, false },      // v0.65
    { "bl_flocons", { "flocon", "lievre", NULL }, false },
    { "bl_souches", { "souche", "flocon", NULL }, false },
    { "bl_mix", { "lievre", "souche", "flocon" }, false },
    { "bl_bonhomme", { "flocon", "bonhomme", "flocon" }, true },
    { "bl_harfang", { "lievre", "harfang", "flocon" }, true },
    { "ri_crabes", { "crabe_sec", "crabe_sec", NULL }, false },      // v0.66
    { "ri_filets", { "filet", "bouteille", NULL }, false },
    { "ri_bouteilles", { "bouteille", "bouteille", NULL }, false },
    { "ri_mix", { "bouteille", "crabe_sec", "filet" }, false },
    { "ri_bernard", { "crabe_sec", "bernard", "crabe_sec" }, true },
    { "ri_epave", { "filet", "epave", "bouteille" }, true },
    { "ri_vague", { "filet", "vague", "crabe_sec" }, true },
    { "fg_nuit", { "eteignoir_ombre", "nuit_vivante", "eteignoir_ombre" }, true },
};
#define NB_GROUPES (int)(sizeof(GROUPES) / sizeof(GROUPES[0]))

// --- Objets ------------------------------------------------------------------
typedef struct {
    const char *nom;
    int pv, pm;
    bool tous, ranime;
} ObjetCombat;

static const ObjetCombat OBJETS[] = {
    { "Baie de brume", 12, 0, false, false },
    { "Champignon doré", 20, 0, false, false },
    { "Soupe du Vent-Doux", 20, 0, true, false },
    { "Graine de nuage", 0, 8, false, false },
    { "Plume de vent", 0, 0, false, true },
    { "Thé d'argent", 15, 6, false, false },   // v0.19 : Cité des Reflets
    { "Eau de source", 25, 0, false, false },   // v0.20 : Vallée des Sources
    { "Pain de forgeron", 20, 4, false, false }, // v0.21 : Forges de Basalte
    { "Bouillon de pluie", 30, 0, false, false }, // v0.22 : Plateau des Orages
    { "Ration du rempart", 35, 0, false, false }, // v0.23 : Bastion des Remparts
    { "Datte dorée", 40, 0, false, false },       // v0.23 : Ruines du Sablier
    { "Fiole d'Angel", 30, 8, false, false },     // v0.26 : laboratoire d'Angel
    { "Plume de vent", 50, 12, false, false },    // v0.31 : Archipel Suspendu
    { "Éclat chantant", 60, 14, false, false },   // v0.32 : Forêt de Verre
    { "Poussière d'étoile", 70, 16, false, false },  // v0.33 : Désert des Étoiles
    { "Miette de gâteau", 80, 18, false, false },   // v0.34 : Pays Géant
    { "Larme de lumière", 90, 20, false, false },   // v0.35 : Seuil Blanc
    { "Perle de soin", 100, 22, false, false },     // v0.36 : Abysses de Corail
    { "Infusion chaude", 110, 24, false, false },   // v0.37 : Glacebrume
    { "Huile de soin", 120, 26, false, false },     // v0.38 : Rouages
    { "Tisane des marais", 130, 28, false, false }, // v0.39 : Marais des Lucioles
    { "Fruit de vie", 140, 30, false, false },      // v0.40 : Jungle des Titans
    { "Vivres des nomades", 160, 34, false, false }, // v0.43 : Geôle d'Obsidienne
    { "Chocolat du carnaval", 190, 40, false, false },    // v0.45 : Cité des Masques
    { "Biscuit de lecture", 210, 44, false, false },      // v0.46 : Grande Bibliothèque
    { "Casse-croûte du mineur", 230, 48, false, false },  // v0.47 : Profonde-Veine
    { "Choucroute de voyage", 490, 88, false, false },      // v0.60 : les Terres sans Loi
    { "Sandwich de la Buvette", 500, 92, false, false },    // v0.61 : le Grand Tribunal
    { "Dragées de fête", 520, 96, false, false },    // v0.62 : le Pays des Mille Fêtes
    { "Caramels au beurre salé", 540, 100, false, false },    // v0.63 : le Paquebot des Nuages
    { "Chocolats glacés", 560, 104, false, false },    // v0.64 : le Théâtre du Ciel
    { "Miel de sapin", 580, 108, false, false },    // v0.65 : la Forêt Blanche
    { "Sardines à l'huile", 600, 112, false, false },    // v0.66 : le Rivage
    { "Chocolat des veilleurs", 470, 84, false, false },    // v0.59 : la Montagne des Lampes
    { "Soupe de la cantine", 450, 80, false, false },       // v0.58 : l'École de Magie
    { "Lait chaud au miel", 430, 76, false, false },        // v0.57 : la Maison des Songes
    { "Limonade bien fraîche", 410, 74, false, false },     // v0.56 : le Quartier des Ombres volées
    { "Pain de la veille", 390, 72, false, false },         // v0.55 : la Prison des âmes
    { "Sandwich du plaideur", 370, 70, false, false },      // v0.54 : la Cité des Balances
    { "Braise sucrée", 350, 68, false, false },             // v0.53 : la Forge des Étoiles
    { "Biscuit de lune", 330, 66, false, false },           // v0.52 : la montée vers la Forge
    { "Ragoût de la trêve", 310, 64, false, false },        // v0.51 : Champ des Lames
    { "Brioche à la rose", 290, 60, false, false },         // v0.50 : Royaume des Ronces
    { "Caramel silencieux", 270, 56, false, false },       // v0.49 : Vallon des Échos
    { "Gâteau de riz", 250, 52, false, false },            // v0.48 : Monts des Bambous
    { "Tarte aux pommes", 170, 36, false, false },    // v0.44 : Moissons d'Or
    { "Figue des canyons", 150, 32, false, false }, // v0.41 : Canyons Rouges
};
#define NB_OBJETS (int)(sizeof(OBJETS) / sizeof(OBJETS[0]))

// --- État -------------------------------------------------------------------
#define MAX_HEROS 3
#define MAX_ENN 3
static const u32 BOUTON_HEROS[MAX_HEROS] = { KEY_A, KEY_B, KEY_X };
static const char *const LETTRE_HEROS[MAX_HEROS] = { "A", "B", "X" };

typedef struct {
    Personnage p;
    int pv, pm;
    Stats s;
    int x0, y0, x, y;
    int saut_t, saut_h;
    int riposte_t, touche_t;
    int provoque;
} Heros;

typedef struct {
    const TypeEnnemi *t;
    char nom[24];
    int pv, pv_max, att;
    int x0, y0, x, y;
    int touche_t, affaibli;
    bool annule; int calme;      // v0.61 : Nox se concentre : ce qu'il touche s'arrête
    bool boss, rage;      // v0.42 : un boss entre en rage sous 40 % de ses PV
} Ennemi;

typedef enum {
    P_MENU, P_CIBLE, P_ALLIE, P_OBJET, P_OBJET_CIBLE,
    P_BOND, P_FRAPPE, P_EQUIPE, P_ELAN, P_OBJET_ANIM,
    P_ENN_PREPARE, P_ENN_RUEE, P_ENN_PIQUE, P_ENN_ONDE, P_ENN_ORBE, P_ENN_PLUIE, P_ENN_RETOUR,
    P_FIN_VICTOIRE, P_FIN
} Phase;

typedef enum { ACT_BOND, ACT_FRAPPE, ACT_EQUIPE, ACT_OBJET, ACT_ELAN } Action;

static Heros H[MAX_HEROS];
static int nb_heros;
static Ennemi E[MAX_ENN];
static int nb_enn;
static bool fuite_possible;
static int bouclier;

static Phase phase;
static int t, sous_t;
static int ordre[MAX_HEROS + MAX_ENN];
static int nb_ordre, tour;
static int actif;
static Action action;
static int cible;
static int objet_choisi;
static int rebonds, charge;
static bool tient;
static int attaque_enn, cible_h;
static bool touche_deja[MAX_HEROS];
static int vitesse;
static int onde_x;
static int orbe_x = -40, orbe_y, orbe_x0, orbe_y0, orbe_x1, orbe_y1, orbe_duree;
static bool orbe_renvoye;
static int passes, passes_ok, porteur, receveur;
static ResultatCombat resultat;
static char message[64];
static u16 message_coul;
static int msg_t;
static int xp_gagne;
static char butin[32];
static int horloge;

static char groupe_demande[24];
static char nom_perso[24] = "Adversaire";
static int pv_perso = 30;
static Personnage equipe_demandee[MAX_HEROS];
static int nb_equipe_demandee;

void combat_regler(const char *nom, int pv)
{
    snprintf(nom_perso, sizeof(nom_perso), "%s", (nom && nom[0]) ? nom : "Adversaire");
    pv_perso = pv > 0 ? pv : 30;
    groupe_demande[0] = 0;
}

void combat_regler_groupe(const char *groupe)
{
    snprintf(groupe_demande, sizeof(groupe_demande), "%s", groupe ? groupe : "");
}

void combat_regler_equipe(const Personnage *equipe, int nb)
{
    nb_equipe_demandee = nb > MAX_HEROS ? MAX_HEROS : nb;
    for (int i = 0; i < nb_equipe_demandee; i++) equipe_demandee[i] = equipe[i];
}

// v0.42 : l'Élan. Chaque geste réussi le remplit ; plein, il permet un assaut de toute l'équipe.
static int elan;
#define ELAN_MAX 100
#define ELAN_COUPS 6
static int elan_qui, elan_n, elan_ok;
// v0.42 : après une défaite contre le même groupe, l'équipe reprend courage (0 à 3)
static int courage;
static char courage_groupe[24];
// v0.42 : la pluie d'ombre des boss en rage
#define PLUIE_MAX 5
static struct { int cible, t; bool fini; } pluie[PLUIE_MAX];
static int nb_pluie;
static int genre_coup;       // 0 : neutre, 1 : bond, 2 : frappe

static void gagner_elan(int n) { elan += n; if (elan > ELAN_MAX) elan = ELAN_MAX; }

static int alea(int n) { return n > 0 ? rand() % n : 0; }

// --- Entrées : le bouton de chaque héros ------------------------------------
static Bouton tuile_heros(int i)
{
    Bouton b = { 4 + i * 84, 100, 80, 88, "", 0 };
    return b;
}

static bool appui_heros(int i)
{
    if (entrees.appuis & BOUTON_HEROS[i]) return true;
    if (entrees.touche) {
        Bouton b = tuile_heros(i);
        if (bouton_touche(&b, entrees.tx, entrees.ty)) return true;
    }
    return false;
}

static bool maintenu_heros(int i)
{
    if (entrees.maintenues & BOUTON_HEROS[i]) return true;
    return entrees.stylet && entrees.ty > 96;   // n'importe où en bas
}

// Pendant l'action d'un héros, toucher n'importe où en bas compte aussi
static bool appui_actif(void)
{
    return appui_heros(actif) || (entrees.touche && entrees.ty > 96);
}

// --- Dessin : écran du bas ---------------------------------------------------
static const u16 C_FOND = COUL(20, 24, 40);
static const Bouton B_ACT[6] = {
    { 6, 102, 120, 26, "Bond", ICONE_EPEE },
    { 130, 102, 120, 26, "Frappe", ICONE_EPEE },
    { 6, 132, 172, 26, "Équipe", ICONE_ETOILE },
    { 6, 162, 120, 26, "Objet", ICONE_BULLE },
    { 130, 162, 120, 26, "Fuir", ICONE_ESQUIVE },
    { 182, 132, 68, 26, "Élan", 0 },
};
static const Bouton B_RETOUR = { 176, 166, 72, 22, "Retour", 0 };
static const Bouton B_SUITE = { 176, 138, 72, 22, "Suite", 0 };   // v0.19 : objets, page suivante
static int page_objets;
static int objets_dispo(void);

static Bouton bouton_liste(int i, const char *txt)
{
    Bouton b = { 8, 106 + i * 26, 164, 24, txt, 0 };
    return b;
}

static void carte_heros(Surface *s, int i, bool grande)
{
    Heros *h = &H[i];
    bool joue = actif == i && phase <= P_OBJET_ANIM;
    StylePanneau st = joue ? PANNEAU_ROUGE : PANNEAU_SOMBRE;
    int x = 4 + i * 84, y = grande ? 100 : 24, hh = grande ? 88 : 46;
    ui_panneau(s, x, y, 80, hh, st);
    u16 fond = ui_couleur_panneau(st);
    ui_portrait(s, x + 5, y + 6, h->p, false);
    ui_texte_contour(s, x + 32, y + 4, perso_nom(h->p), h->pv > 0 ? UI_OR : COUL(150, 150, 150),
                     COUL(10, 8, 18), 1);
    ui_jauge(s, x + 32, y + 18, 44, 5, h->pv, h->s.pv_max);
    char buf[24];
    snprintf(buf, sizeof(buf), "%d PV", h->pv);
    texte(s, x + 32, y + 25, buf, -1, UI_TEXTE_DOUX, fond, 1);
    if (h->s.pm_max > 0) {
        surf_rect(s, x + 32, y + 37, 44, 4, COUL(30, 30, 60));
        surf_rect(s, x + 32, y + 37, 44 * h->pm / h->s.pm_max, 4, COUL(90, 150, 255));
    }
    // la touche du héros
    surf_rect(s, x + 6, y + 31, 18, 12, COUL(120, 90, 20));
    surf_rect(s, x + 7, y + 32, 16, 10, COUL(250, 220, 90));
    texte_centre(s, x + 15, y + 33, LETTRE_HEROS[i], COUL(30, 20, 10), COUL(250, 220, 90), 1);
    if (grande) {
        snprintf(buf, sizeof(buf), "Niveau %d", equipe_niveau(h->p));
        texte(s, x + 8, y + 50, buf, -1, UI_TEXTE_DOUX, fond, 1);
        texte_centre(s, x + 40, y + 68, h->pv > 0 ? "(touche-moi)" : "K.O.", UI_TEXTE_DOUX, fond, 1);
    }
}

static void dessiner_bas(const char *consigne)
{
    Surface *s = &ecran_bas;
    ui_fond(s);
    ui_entete(s, "Combat", COUL(170, 60, 80), COUL(90, 24, 44), true);
    bool grandes = phase >= P_BOND && phase <= P_ENN_RETOUR;
    for (int i = 0; i < nb_heros; i++) carte_heros(s, i, false);
    if (consigne)
        ui_texte_contour_centre(s, 128, 80, consigne, UI_OR, COUL(10, 8, 18), 1);
    char buf[48];
    switch (phase) {
    case P_MENU:
        for (int i = 0; i < 6; i++) {
            Bouton b = B_ACT[i];
            if (i == 5 && elan < ELAN_MAX) {     // la jauge, tant qu'elle n'est pas pleine
                ui_texte_contour_centre(s, 216, 134, "Élan", UI_TEXTE_DOUX, COUL(10, 8, 18), 1);
                surf_rect(s, 184, 148, 64, 8, COUL(10, 8, 18));
                surf_rect(s, 185, 149, 62 * elan / ELAN_MAX, 6, COUL(250, 190, 60));
                continue;
            }
            if (i == 2) {
                const Sort *so = equipe_sort(H[actif].p);
                if (so) snprintf(buf, sizeof(buf), "%s (%d PE)", so->nom, so->cout);
                else snprintf(buf, sizeof(buf), "Équipe (aucune)");
                b.libelle = buf;
            }
            bouton_dessiner(s, &b, i == 5);
        }
        break;
    case P_CIBLE: {
        int k = 0;
        for (int i = 0; i < nb_enn; i++) {
            if (E[i].pv <= 0) continue;
            char l[40];
            snprintf(l, sizeof(l), "%.20s %d", E[i].nom, E[i].pv);
            Bouton b = bouton_liste(k++, l);
            bouton_dessiner(s, &b, false);
            ui_jauge(s, 178, b.y + 9, 70, 6, E[i].pv, E[i].pv_max);
        }
        bouton_dessiner(s, &B_RETOUR, false);
        break;
    }
    case P_ALLIE:
    case P_OBJET_CIBLE:
        for (int i = 0; i < nb_heros; i++) {
            char l[40];
            snprintf(l, sizeof(l), "%s  %d PV", perso_nom(H[i].p), H[i].pv);
            Bouton b = bouton_liste(i, l);
            bouton_dessiner(s, &b, false);
        }
        bouton_dessiner(s, &B_RETOUR, false);
        break;
    case P_OBJET: {
        int k = 0, vus = 0;
        for (int i = 0; i < NB_OBJETS && k < 3; i++) {
            int n = 0;
            for (int j = 0; j < sac_nb(); j++)
                if (!strcmp(sac_objet(j), OBJETS[i].nom)) n++;
            if (!n) continue;
            if (vus++ < page_objets * 3) continue;
            char l[40];
            snprintf(l, sizeof(l), "%s x%d", OBJETS[i].nom, n);
            Bouton b = bouton_liste(k++, l);
            bouton_dessiner(s, &b, false);
        }
        if (!k) texte_centre(s, 92, 116, "Aucun objet utilisable.", UI_TEXTE, C_FOND, 1);
        if (objets_dispo() > 3) bouton_dessiner(s, &B_SUITE, false);
        bouton_dessiner(s, &B_RETOUR, false);
        break;
    }
    default:
        if (grandes)
            for (int i = 0; i < nb_heros; i++) carte_heros(s, i, true);
        break;
    }
}

static int objets_dispo(void)
{
    int k = 0;
    for (int i = 0; i < NB_OBJETS; i++)
        for (int j = 0; j < sac_nb(); j++)
            if (!strcmp(sac_objet(j), OBJETS[i].nom)) { k++; break; }
    return k;
}

static int objet_a_la_ligne(int ligne)
{
    ligne += page_objets * 3;
    int k = 0;
    for (int i = 0; i < NB_OBJETS; i++) {
        bool a = false;
        for (int j = 0; j < sac_nb(); j++)
            if (!strcmp(sac_objet(j), OBJETS[i].nom)) a = true;
        if (!a) continue;
        if (k == ligne) return i;
        k++;
    }
    return -1;
}

// --- Dessin : écran du haut (le calque est refait à chaque image) -------------
static void point(Surface *s, int x, int y, u16 c)
{
    if (x >= 0 && x < ECRAN_L && y >= 0 && y < ECRAN_H) s->pixels[y * ECRAN_L + x] = c;
}

static void disque(Surface *s, int cx, int cy, int rx, int ry, u16 c)
{
    if (rx <= 0 || ry <= 0) return;
    int x = 0, r2 = rx * rx * ry * ry;
    for (int y = -ry; y <= ry; y++) {          // v0.42 : par lignes entières (bien plus rapide)
        while (x < rx && (x + 1) * (x + 1) * ry * ry + y * y * rx * rx <= r2) x++;
        while (x > 0 && x * x * ry * ry + y * y * rx * rx > r2) x--;
        int yy = cy + y;
        if (yy < 0 || yy >= ECRAN_H) continue;
        int g = cx - x < 0 ? 0 : cx - x, d = cx + x >= ECRAN_L ? ECRAN_L - 1 : cx + x;
        u16 *p = &s->pixels[yy * ECRAN_L];
        for (int k = g; k <= d; k++) p[k] = c;
    }
}

static u16 nuance(u16 c, int n)                // n > 0 : plus clair ; n < 0 : plus sombre
{
    int r = (c & 31) + n, g = ((c >> 5) & 31) + n, b = ((c >> 10) & 31) + n;
    r = r < 0 ? 0 : r > 31 ? 31 : r; g = g < 0 ? 0 : g > 31 ? 31 : g; b = b < 0 ? 0 : b > 31 ? 31 : b;
    return r | (g << 5) | (b << 10) | 0x8000;
}

// v0.42 : les ennemis se dessinent en deux passes (le contour, puis le corps en relief) et à
// l'échelle voulue autour de (e_ox, e_oy)
static int e_passe, e_ox, e_oy, e_ech;
static bool e_plat;                            // rage : liseré rouge
static int ech(int v) { return v * e_ech / 100; }
#define C_CONTOUR (e_plat ? COUL(210, 40, 60) : COUL(8, 4, 14))

static void e_disque(Surface *s, int cx, int cy, int rx, int ry, u16 c)
{
    cx = e_ox + ech(cx - e_ox); cy = e_oy + ech(cy - e_oy);
    rx = ech(rx); ry = ech(ry);
    if (rx < 1) rx = 1;
    if (ry < 1) ry = 1;
    if (e_passe < 0) return;
    if (!e_passe) { disque(s, cx, cy, rx + 1, ry + 1, C_CONTOUR); return; }
    disque(s, cx, cy, rx, ry, nuance(c, -3));
    if (rx > 3 && ry > 3) {
        disque(s, cx - rx / 10, cy - ry / 8, rx - 2, ry - 2, c);
        disque(s, cx - rx / 3, cy - ry * 2 / 5, rx / 3, ry / 4, nuance(c, 4));
    }
}

static void e_rect(Surface *s, int x, int y, int w, int h, u16 c)
{
    int x1 = e_ox + ech(x - e_ox), y1 = e_oy + ech(y - e_oy);
    int x2 = e_ox + ech(x + w - e_ox), y2 = e_oy + ech(y + h - e_oy);
    w = x2 > x1 ? x2 - x1 : 1; h = y2 > y1 ? y2 - y1 : 1;
    if (e_passe < 0) return;
    if (!e_passe) { surf_rect(s, x1 - 1, y1 - 1, w + 2, h + 2, C_CONTOUR); return; }
    surf_rect(s, x1, y1, w, h, c);
    if (w > 4 && h > 4) {
        surf_rect(s, x1, y1, w, 1, nuance(c, 5));
        surf_rect(s, x1, y1 + h - 2, w, 2, nuance(c, -3));
        surf_rect(s, x1 + w - 2, y1, 2, h, nuance(c, -3));
    }
}

static void annoncer(const char *m, u16 c, int duree)
{
    snprintf(message, sizeof(message), "%s", m ? m : "");
    message_coul = c;
    msg_t = duree;
}

#define NB_EFFETS 6
static struct { int t, x, y, v; u16 c; } effets[NB_EFFETS];

static void effet_lancer(int x, int y, int v, u16 c)
{
    for (int i = 0; i < NB_EFFETS; i++)
        if (effets[i].t < 0) {
            effets[i].t = 0; effets[i].x = x; effets[i].y = y; effets[i].v = v; effets[i].c = c;
            return;
        }
}

static struct { int t, x, y; } etoiles[4];

static void etoile(int x, int y)
{
    for (int i = 0; i < 4; i++)
        if (etoiles[i].t <= 0) { etoiles[i].t = 14; etoiles[i].x = x; etoiles[i].y = y; return; }
}

static u16 eclaircir_c(u16 c)
{
    int r = (c & 31) + 6, g = ((c >> 5) & 31) + 6, b = ((c >> 10) & 31) + 6;
    return (r > 31 ? 31 : r) | ((g > 31 ? 31 : g) << 5) | ((b > 31 ? 31 : b) << 10) | 0x8000;
}

static int hauteur_vol(const Ennemi *e)
{
    int f = e->t->forme;
    return f == 1 || f == 4 || f == 8 || f == 19 || f == 27 || f == 30 || f == 33 || f == 36 || f == 39 || f == 40 || f == 44 || f == 46 || f == 50 || f == 54 || f == 59 || f == 60 || f == 65 || f == 72 || f == 75 || f == 80 || f == 87 || f == 96 || f == 110 || f == 117 || f == 121 || f == 131 || f == 137 ? 18 : 0;
}
static bool grand(int f) { return f == 2 || f == 3 || f == 6 || f == 9 || f == 10 || f == 12 || f == 13 || f == 14 || f == 15 || f == 16 || f == 26 || f == 27 || f == 29 || f == 32 || f == 35 || f == 38 || f == 42 || f == 43 || f == 47 || f == 48 || f == 52 || f == 53 || f == 57 || f == 58 || f == 62 || f == 63 || f == 67 || f == 68 || f == 69 || f == 73 || f == 74 || f == 78 || f == 79 || f == 83 || f == 84 || f == 88 || f == 89 || f == 94 || f == 95 || f == 99 || f == 100 || f == 104 || f == 105 || (f >= 111 && f <= 114) || f == 118 || f == 119 || f == 123 || f == 124 || f == 128 || f == 129 || f == 133 || f == 134 || (f >= 138 && f <= 140); }
static bool est_nox(const Ennemi *e) { return e->t->forme == 113 || e->t->forme == 114; }      // v0.61
static bool cuirasse(int f) { return f == 2 || f == 6 || f == 14 || f == 17 || f == 23 || f == 24 || f == 29; }

static void dessiner_un_ennemi(Surface *s, int i)
{
    Ennemi *e = &E[i];
    if (e->pv <= 0 && e->touche_t <= 0) return;
    if (e->touche_t > 0 && (e->touche_t & 2)) return;
    int f = e->t->forme;
    int x = e->x, w = grand(f) ? 30 : 18;
    e_ech = e->boss ? (grand(f) ? 125 : 165) : 100;
    w = w * e_ech / 100;
    int fl = (horloge / 8 + i * 3) % 4 == 1 ? -1 : (horloge / 8 + i * 3) % 4 == 3 ? 1 : 0;
    int y = e->y - w + fl - hauteur_vol(e);
    u16 c1 = e->t->c1, c2 = e->t->c2;
    disque(s, e->x, e->y + 2, w * 2 / 3, 3, COUL(20, 16, 28));     // ombre au sol
    e_ox = x; e_oy = y;
    e_plat = e->rage && (horloge & 16);
    // v0.58 : un tour à blanc d'abord, pour savoir de combien le dessin se décale : le contour tombe alors juste derrière lui
    int dx = 0, dy = 0;
    for (e_passe = -1; e_passe < 2; e_passe++) {
    if (e_passe == 0) { dx = x - e_ox; dy = y - e_oy; }
    x = e_ox + dx; y = e_oy + dy;
    switch (f) {
    case 0:
        e_disque(s, x, y, 16, 12, c1);
        e_disque(s, x - 9, y + 6, 9, 7, c1);
        e_disque(s, x + 9, y + 6, 9, 7, c1);
        e_disque(s, x - 4, y - 5, 7, 5, c2);
        break;
    case 1: {
        int b = (horloge / 5) % 2 ? 6 : -3;
        for (int k = 0; k < 16; k++) {
            e_rect(s, x - 8 - k, y - 2 + b * k / 16, 2, 6 - k / 4, c1);
            e_rect(s, x + 7 + k, y - 2 + b * k / 16, 2, 6 - k / 4, c1);
        }
        e_disque(s, x, y, 9, 10, c1);
        e_disque(s, x - 3, y - 4, 3, 2, c2);
        break;
    }
    case 2:
        e_disque(s, x, y, 24, 28, c1);
        e_disque(s, x, y - 10, 16, 12, c2);
        e_disque(s, x, y - 10, 12, 8, c1);
        e_rect(s, x - 26, y - 30, 4, 50, COUL(200, 210, 230));
        break;
    case 4:   // feu follet : flamme sombre au cœur orange
        e_disque(s, x, y, 11, 13, c1);
        e_disque(s, x + ((horloge / 6) % 2 ? 1 : -1), y - 12, 6, 8, c1);
        e_disque(s, x, y + 2, 6, 7, c2);
        e_disque(s, x, y + 4, 3, 3, COUL(255, 240, 180));
        break;
    case 5:   // loup de cendre
        e_disque(s, x + 2, y + 8, 20, 11, c1);
        e_disque(s, x - 16, y, 10, 9, c1);
        e_rect(s, x - 24, y - 12, 4, 8, c1); e_rect(s, x - 16, y - 13, 4, 8, c1);
        for (int k = 0; k < 4; k++) e_rect(s, x - 12 + k * 8, y + 16, 4, 10, c1);
        e_disque(s, x + 20, y + 2, 8, 3, c2);
        break;
    case 6:   // écorce : souche vivante
        e_disque(s, x, y + 4, 22, 26, c1);
        for (int k = -2; k <= 2; k++) e_rect(s, x + k * 8, y - 20, 4, 44, c2);
        e_disque(s, x, y + 4, 16, 20, c1);
        e_rect(s, x - 28, y - 4, 8, 4, c1); e_rect(s, x + 20, y - 8, 8, 4, c1);
        break;
    case 7:   // reflet errant : silhouette de verre qui ondule
        for (int k = 0; k < 6; k++) {
            int o = ((horloge / 4 + k) % 4) - 2;
            e_rect(s, x - 7 + o, y - 16 + k * 6, 14, 6, k & 1 ? c1 : c2);
        }
        e_disque(s, x, y - 20, 7, 7, c2);
        e_rect(s, x - 12, y - 8, 4, 14, c1); e_rect(s, x + 8, y - 8, 4, 14, c1);
        e_rect(s, x - 5, y + 20, 3, 8, c1); e_rect(s, x + 2, y + 20, 3, 8, c1);
        break;
    case 8: { // éclat de miroir : losange qui tournoie
        int lg = (horloge / 5) % 4 == 0 ? 3 : (horloge / 5) % 2 ? 7 : 11;
        for (int k = -12; k <= 12; k++) {
            int l = (12 - (k < 0 ? -k : k)) * lg / 12;
            e_rect(s, x - l, y + k, 2 * l + 1, 1, k < -4 ? c2 : c1);
        }
        e_rect(s, x - 1, y - 10, 2, 8, COUL(255, 255, 255));
        break;
    }
    case 9:   // le Double : grande silhouette au visage de miroir
        e_disque(s, x, y + 6, 20, 30, c1);
        e_disque(s, x, y - 26, 13, 14, c1);
        e_disque(s, x, y - 26, 10, 11, c2);
        e_rect(s, x - 6, y - 32, 3, 12, COUL(255, 255, 255));
        e_rect(s, x - 30, y - 6, 10, 5, c1); e_rect(s, x + 20, y - 6, 10, 5, c1);
        break;
    case 10:  // psyché noire : immense miroir ovale cerclé d'ombre
        e_disque(s, x, y - 6, 30, 38, c1);
        e_disque(s, x, y - 6, 22, 30, COUL(40, 44, 70));
        e_disque(s, x - 4, y - 12, 15, 22, c2);
        e_disque(s, x, y - 6, 9, 12, COUL(40, 44, 70));
        for (int k = 0; k < 6; k++)
            e_disque(s, x - 26 + ((horloge / 6 + k * 9) % 52), y + 30 - (k * 7) % 14, 5, 4, c1);
        e_rect(s, x - 14, y + 32, 28, 6, c1);
        break;
    case 11: { // crapaud de vase : gros corps, yeux sur le dessus, il gonfle sa gorge
        int g = (horloge / 10) % 2 ? 2 : 0;
        e_disque(s, x, y + 14, 16, 11, c1);
        e_disque(s, x, y + 19, 10 + g, 6 + g, eclaircir_c(c1));
        e_disque(s, x - 7, y + 3, 4, 4, c1); e_disque(s, x + 7, y + 3, 4, 4, c1);
        e_rect(s, x - 16, y + 22, 6, 4, c1); e_rect(s, x + 10, y + 22, 6, 4, c1);
        break;
    }
    case 16: { // l'Œil de l'Orage : un nuage noir, un œil immense, des éclairs
        for (int k = 0; k < 7; k++)
            e_disque(s, x - 30 + k * 10, y - 4 + (k % 2) * 6, 14, 11, c1);
        e_disque(s, x, y - 2, 16, 11, COUL(230, 230, 240));
        e_disque(s, x + ((horloge / 20) % 3 - 1) * 4, y - 2, 7, 7, c2);
        if ((horloge / 6) % 4 == 0)
            for (int k = 0; k < 5; k++)
                e_rect(s, x - 20 + k * 3 + (k % 2) * 4, y + 14 + k * 4, 4, 5, c2);
        break;
    }
    case 14:  // golem de basalte : blocs empilés, fissures rougeoyantes
        e_rect(s, x - 16, y - 14, 32, 30, c1);
        e_rect(s, x - 11, y - 32, 22, 18, c1);
        e_rect(s, x - 28, y - 10, 10, 26, c1); e_rect(s, x + 18, y - 10, 10, 26, c1);
        e_rect(s, x - 14, y + 16, 10, 14, c1); e_rect(s, x + 4, y + 16, 10, 14, c1);
        e_rect(s, x - 2, y - 12, 3, 24, (horloge / 8) % 2 ? c2 : eclaircir_c(c1));
        e_rect(s, x - 12, y + 2, 10, 2, c2);
        break;
    case 15:  // le Givrenoir : colosse de pierre noire couvert de givre
        e_disque(s, x, y + 4, 30, 32, c1);
        e_disque(s, x, y - 30, 16, 14, c1);
        for (int k = 0; k < 6; k++) {          // pointes de givre
            int px = x - 26 + k * 10;
            e_rect(s, px, y - 30 - (k % 3) * 6 - ((horloge / 6 + k) % 3), 3, 12, c2);
        }
        e_rect(s, x - 40, y - 4, 12, 30, c1); e_rect(s, x + 28, y - 4, 12, 30, c1);
        e_disque(s, x - 10, y + 6, 6, 5, eclaircir_c(c1));
        break;
    case 12:  // la Vasière : monticule de vase qui ondule, avec des bulles
        e_disque(s, x, y + 12, 30, 18 + ((horloge / 8) % 2), c1);
        e_disque(s, x - 6, y - 2, 18, 14, c1);
        for (int k = 0; k < 4; k++)
            e_disque(s, x - 20 + k * 13, y + 4 - ((horloge / 3 + k * 7) % 20), 3, 3, eclaircir_c(c1));
        e_rect(s, x - 30, y + 26, 60, 4, c1);
        break;
    case 13:  // buveur de sources : grand serpent d'eau grise, enroulé
        for (int k = 0; k < 5; k++)
            e_disque(s, x - 18 + k * 9, y + 24 - (k % 2) * 4, 9, 7, k & 1 ? c1 : eclaircir_c(c1));
        for (int k = 0; k < 6; k++) {
            int o = ((horloge / 5 + k) % 4) - 2;
            e_disque(s, x + 10 + o, y + 16 - k * 7, 8 - k / 2, 6, c1);
        }
        e_disque(s, x + 12, y - 28, 13, 10, c1);
        e_rect(s, x + 18, y - 22, 12, 3, eclaircir_c(c1));
        break;
    case 17: { // crabe, scorpion : pinces et dard qui bougent
        int p = (horloge / 10) % 2 ? 2 : 0;
        for (int k = 0; k < 3; k++) {
            e_rect(s, x - 20 + k * 3, y + 8 + k * 4, 8, 2, c1); e_rect(s, x + 12 - k * 3, y + 8 + k * 4, 8, 2, c1);
        }
        for (int k = 0; k < 5; k++) e_disque(s, x + 14 + (k < 3 ? k * 3 : 12 - k * 2), y - 2 - k * 6, 4, 4, c1);
        e_disque(s, x + 16, y - 32, 3, 4, c2);
        e_disque(s, x, y + 7, 16, 9, c1);
        e_disque(s, x - 20, y - 2 - p, 7, 5, c1); e_disque(s, x - 24, y - 5 - p, 3, 3, c2);
        e_disque(s, x - 8, y + 16 - p, 6, 4, c1);
        break;
    }
    case 18:   // serpent, anguille, murène : un corps qui ondule
        for (int k = 7; k >= 0; k--) {
            int o = ((horloge / 6 + k) % 8), dy = o < 4 ? o : 8 - o;
            e_disque(s, x - 12 + k * 6, y + 8 + dy * 2 - (k == 0 ? 4 : 0), k == 0 ? 10 : 8 - k / 2, k == 0 ? 8 : 7 - k / 2, k & 1 ? c1 : nuance(c1, 2));
        }
        e_rect(s, x - 22, y + 10, 8, 2, c2);
        e_disque(s, x - 6, y - 6, 3, 5, c2);
        break;
    case 19: { // méduse, bulle : une cloche et des filaments
        for (int k = -2; k <= 2; k++) {
            int o = ((horloge / 7 + k + 8) % 4) - 1;
            e_rect(s, x + k * 5 + o, y + 6, 2, 14 + (k & 1) * 4, c2);
        }
        e_disque(s, x, y, 15, 11, c1);
        e_disque(s, x, y + 6, 13, 3, c2);
        break;
    }
    case 20:   // spectre : un capuchon et une cape déchirée
        for (int k = -3; k <= 3; k++)
            e_rect(s, x + k * 5 - 3, y + 6, 6, 14 + ((horloge / 8 + k * 3 + 9) % 3) * 3, c1);
        e_disque(s, x, y + 4, 16, 14, c1);
        e_disque(s, x, y - 11, 11, 12, c1);
        e_disque(s, x - 2, y - 9, 7, 8, COUL(10, 6, 16));
        e_rect(s, x - 24, y + (horloge / 12) % 2, 9, 4, c1);
        break;
    case 21: { // fauve : loup, panthère, coyote
        int p = (horloge / 8) % 2 ? 2 : 0;
        for (int k = 0; k < 5; k++) e_disque(s, x + 22 + k * 2, y + 2 - k * 4 + p, 4 - k / 2, 4, c1);
        for (int k = 0; k < 4; k++) e_rect(s, x - 14 + k * 9 + (k & 1 ? p : 0), y + 14, 5, 12, c1);
        e_disque(s, x + 4, y + 8, 21, 10, c1);
        e_disque(s, x - 10, y + 2, 11, 10, c1);
        e_disque(s, x - 18, y - 4, 10, 8, c1);
        e_disque(s, x - 27, y, 5, 4, c1);
        e_rect(s, x - 20, y - 16, 4, 7, c1); e_rect(s, x - 13, y - 16, 4, 7, c1);
        e_rect(s, x - 30, y + 3, 6, 2, c2);
        for (int k = 0; k < 4; k++) e_rect(s, x - 6 + k * 7, y - 3, 3, 3, c2);
        break;
    }
    case 22:   // tornade
        for (int k = 0; k < 8; k++) {
            int o = (horloge / 4 + k * 2) % 8, dx = o < 4 ? o - 2 : 6 - o;
            e_disque(s, x + dx * 2, y + 20 - k * 6, 5 + k * 2, 4, k & 1 ? c1 : c2);
        }
        break;
    case 23: { // rouage : des dents qui tournent
        static const s8 R[8][2] = { { 16, 0 }, { 11, 11 }, { 0, 16 }, { -11, 11 }, { -16, 0 }, { -11, -11 }, { 0, -16 }, { 11, -11 } };
        static const s8 Q[8][2] = { { 15, 6 }, { 6, 15 }, { -6, 15 }, { -15, 6 }, { -15, -6 }, { -6, -15 }, { 6, -15 }, { 15, -6 } };
        const s8 (*d)[2] = (horloge / 6) % 2 ? R : Q;
        for (int k = 0; k < 8; k++) e_rect(s, x + d[k][0] - 3, y + 2 + d[k][1] - 3, 7, 7, c1);
        e_disque(s, x, y + 2, 14, 14, c1);
        e_disque(s, x, y + 2, 7, 7, c2);
        break;
    }
    case 24:   // insecte : carapace et pattes
        for (int k = 0; k < 3; k++) {
            int p = ((horloge / 6 + k) % 2) * 2;
            e_rect(s, x - 24, y + k * 7 + p, 12, 2, c1); e_rect(s, x + 13, y + k * 7 + 2 - p, 12, 2, c1);
        }
        e_disque(s, x + 3, y + 6, 16, 13, c1);
        e_disque(s, x - 13, y + 6, 8, 8, c1);
        e_rect(s, x + 2, y - 6, 2, 24, c2);
        e_disque(s, x + 10, y + 2, 3, 3, c2); e_disque(s, x + 9, y + 12, 3, 3, c2);
        break;
    case 26: { // le Geôlier d'ombre : cape immense, chaînes, lanterne
        int b = (horloge / 14) % 4, bal = b < 2 ? b : 4 - b;
        for (int k = -4; k <= 4; k++)
            e_rect(s, x + k * 7 - 4, y + 12, 8, 22 + ((horloge / 9 + k * 5 + 20) % 3) * 2, c1);
        e_disque(s, x, y + 8, 30, 24, c1);
        e_disque(s, x, y - 18, 15, 16, c1);
        e_disque(s, x - 3, y - 15, 10, 11, COUL(6, 4, 12));
        for (int k = 0; k < 7; k++) e_disque(s, x + 20 - k * 6, y + (k % 2) * 3 + 2, 3, 2, COUL(120, 120, 140));
        for (int k = 0; k < 5; k++) e_rect(s, x - 34 - bal, y - 6 + k * 5, 2, 3, COUL(120, 120, 140));
        e_disque(s, x - 33 - bal, y + 24, 7, 8, c2);
        e_disque(s, x - 33 - bal, y + 24, 3, 4, COUL(250, 240, 255));
        break;
    }
    case 27: { // grand rapace
        int b = (horloge / 7) % 2 ? 7 : -5;
        for (int k = 0; k < 7; k++) {
            e_rect(s, x - 14 - k * 5, y - 4 + b * k / 7, 6, 14 - k, c1);
            e_rect(s, x + 9 + k * 5, y - 4 + b * k / 7, 6, 14 - k, c1);
        }
        e_disque(s, x, y + 2, 13, 17, c1);
        e_disque(s, x - 4, y - 16, 8, 8, c1);
        e_rect(s, x - 17, y - 16, 7, 3, c2);
        e_rect(s, x - 6, y + 18, 3, 6, c2); e_rect(s, x + 4, y + 18, 3, 6, c2);
        break;
    }
    case 28: { // v0.44 : gerbe / épouvantail
        int b = (horloge / 10) % 4, bal = b == 1 ? 2 : b == 3 ? -2 : 0;
        e_rect(s, x - 2, y - 8, 4, 26, COUL(70, 44, 28));                        // le piquet
        e_rect(s, x - 20 + bal, y - 5, 40, 4, COUL(70, 44, 28));                 // les bras
        for (int k = 0; k < 5; k++) {
            e_rect(s, x - 21 + bal - k % 2, y - 3 + k * 2, 5 - k / 2, 2, c2);
            e_rect(s, x + 16 + bal + k % 2, y - 3 + k * 2, 5 - k / 2, 2, c2);
        }
        for (int k = 0; k < 16; k++) {                                           // la robe de paille
            int l = 5 + k * 2 / 3;
            e_rect(s, x - l, y - 3 + k, l * 2, 1, k % 4 == 3 ? c2 : c1);
        }
        for (int k = -3; k <= 3; k++) e_rect(s, x + k * 4 - 1, y + 13, 2, 3 + (k & 1) * 2, c2);
        e_disque(s, x + bal / 2, y - 12, 8, 8, c1);
        e_rect(s, x - 13 + bal / 2, y - 18, 26, 2, COUL(40, 28, 24));            // le chapeau
        e_rect(s, x - 7 + bal / 2, y - 25, 14, 8, COUL(40, 28, 24));
        e_rect(s, x - 7 + bal / 2, y - 20, 14, 2, c2);
        break;
    }
    case 29: { // v0.44 : le Moulin d'ombre, ses ailes tournent
        static const signed char AX[8] = { 10, 9, 7, 4, 0, -4, -7, -9 }, AY[8] = { 0, 4, 7, 9, 10, 9, 7, 4 };
        for (int k = 0; k < 44; k++) {
            int l = 11 + k / 4;
            e_rect(s, x - l, y - 12 + k, l * 2, 1, k % 9 == 8 ? COUL(24, 16, 34) : c1);
        }
        for (int k = 0; k < 12; k++) e_rect(s, x - 14 + k, y - 13 - k, 28 - k * 2, 1, COUL(80, 40, 110));   // le toit
        e_rect(s, x - 5, y + 20, 10, 12, COUL(8, 4, 14));                        // la porte
        int a = (horloge / (e->rage ? 3 : 6)) % 4;
        for (int p = 0; p < 4; p++) {                                            // quatre ailes
            int q = (a + p * 4) % 16, sg = q >= 8 ? -1 : 1, dx = AX[q % 8] * sg, dy = AY[q % 8] * sg;
            for (int k = 2; k < 13; k++) {
                int px = x + dx * k * 3 / 10, py = y - 12 + dy * k * 3 / 10;
                e_rect(s, px - 1, py - 1, 3, 3, COUL(120, 100, 130));
                if (k > 4) e_rect(s, px - dy * 4 / 10 - 1, py + dx * 4 / 10 - 1, 4, 4, c2);
            }
        }
        e_disque(s, x, y - 12, 4, 4, COUL(230, 200, 255));
        break;
    }
    case 36: { // v0.47 : une pioche qui creuse toute seule
        int b = (horloge / 5 + i * 3) % 8, d = b < 4 ? b : 8 - b;
        for (int k = 0; k < 13; k++) e_rect(s, x + 12 - k * 2 + d, y + 14 - k * 2, 4, 3, k % 3 ? c1 : COUL(160, 116, 76));           // le manche
        for (int k = -9; k <= 9; k++) { int a = k < 0 ? -k : k; e_rect(s, x - 12 + d + k * 3 / 2, y - 13 - k * 3 / 2 + a / 2 + a * a / 14, 4, 5 - a / 3, a > 7 ? c2 : COUL(176, 184, 206)); }
        e_disque(s, x - 13 + d, y - 13, 4, 4, COUL(24, 14, 40)); e_disque(s, x - 13 + d, y - 13, 2, 2, c2);                              // l'œil
        break;
    }
    case 37: { // un wagonnet (ou une locomotive) qui n'attend plus personne
        bool loco = e->t->pv > 1000; int L = loco ? 30 : 20, t = (horloge / 4) % 2, yy = y + t;
        if (loco) {
            e_rect(s, x - 24, yy - 34, 12, 20, c1); e_rect(s, x - 27, yy - 38, 18, 5, COUL(90, 84, 120));                                 // la cheminée
            for (int k = 0; k < 4; k++) e_disque(s, x - 18 + k * 7 + horloge / 3 % 7, yy - 44 - k * 5, 4 + k * 2, 3 + k, COUL(60, 34, 92));
            e_rect(s, x + 6, yy - 32, 24, 20, c1); e_rect(s, x + 10, yy - 28, 15, 10, c2);
        }
        for (int k = 0; k < 20; k++) e_rect(s, x - L + k / 3, yy - 14 + k, L * 2 - k / 3 * 2, 1, k < 3 ? COUL(150, 156, 184) : c1);
        e_rect(s, x - L + 4, yy - 8, 9, 5, COUL(255, 246, 220)); e_rect(s, x - 2, yy - 8, 9, 5, COUL(255, 246, 220));
        e_rect(s, x - L + 5, yy - 8, 4, 5, COUL(130, 30, 180)); e_rect(s, x - 1, yy - 8, 4, 5, COUL(130, 30, 180));
        for (int k = 0; k < 6; k++) e_rect(s, x - L + 5 + k * 4, yy + (k & 1), 3, 3, COUL(255, 246, 220));                             // les dents
        for (int k = -1; k <= 1; k += 2) { e_disque(s, x + k * (L - 9), y + 10, 7, 7, COUL(20, 18, 30)); e_disque(s, x + k * (L - 9), y + 10, 3, 3, c2); }
        break;
    }
    case 38: { // la Foreuse : un grand foret qui tourne, et deux chenilles
        int v = horloge / (e->rage ? 2 : 4);
        x -= 12;
        e_rect(s, x - 8, y - 32, 44, 40, c1); e_rect(s, x - 8, y - 32, 44, 4, COUL(112, 104, 150)); e_rect(s, x + 32, y - 28, 4, 36, COUL(30, 26, 48));
        for (int k = 0; k < 30; k++) {                                                             // le foret, en spirale
            int h = 30 - k; e_rect(s, x - 9 - k, y - 12 - h / 2, 1, h, (k + v) % 8 < 3 ? c2 : (k + v) % 8 < 6 ? COUL(150, 154, 180) : COUL(92, 94, 122));
        }
        e_rect(s, x + 2, y - 24, 12, 6, COUL(255, 246, 220)); e_rect(s, x + 19, y - 24, 12, 6, COUL(255, 246, 220));
        e_rect(s, x + 3, y - 24, 4, 6, COUL(130, 30, 180)); e_rect(s, x + 20, y - 24, 4, 6, COUL(130, 30, 180));
        for (int k = 0; k < 6; k++) e_rect(s, x + 2 + k * 5, y - 10 + (k + v / 2) % 2 * 2, 4, 5, COUL(255, 246, 220));
        e_rect(s, x - 14, y + 6, 54, 12, COUL(22, 18, 32));
        for (int k = 0; k < 6; k++) e_disque(s, x - 9 + k * 9, y + 12, 4, 4, (k + v / 2) % 3 ? COUL(110, 104, 140) : c2);
        break;
    }
    case 70: { // v0.54 : une robe de juge, et personne dedans
        int o = (sinLerp((horloge * 340 + i * 8000) & 32767) * 3) >> 12; u16 so = COUL(34, 18, 34), bl = COUL(240, 238, 230);
        for (int j = 0; j < 44; j++) { int w = 9 + j * 13 / 44, d = (sinLerp((j * 900 + horloge * 300) & 32767) * (j / 14)) >> 12; e_rect(s, x - w - 1 + d, y - 28 + j + o, 2 * w + 2, 1, so); e_rect(s, x - w + d, y - 28 + j + o, 2 * w, 1, j % 9 < 2 ? COUL(96, 58, 84) : c1); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 18; k++) { e_disque(s, x + q * (9 + k), y - 20 + k * k / 26 + o, 6, 5, so); e_disque(s, x + q * (9 + k), y - 21 + k * k / 26 + o, 5, 4, c1); }
        e_rect(s, x - 4, y - 27 + o, 8, 14, bl); e_rect(s, x - 4, y - 21 + o, 8, 1, COUL(180, 178, 180));
        for (int k = 0; k < 3; k++) { e_disque(s, x - 10 + k, y - 40 + k * 6 + o, 5, 4, bl); e_disque(s, x + 10 - k, y - 40 + k * 6 + o, 5, 4, bl); } e_disque(s, x, y - 45 + o, 10, 5, bl);          // la perruque
        e_disque(s, x, y - 36 + o, 8, 8, COUL(16, 8, 26)); for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 4 - 1, y - 37 + o, 2, 2, c2); }
        break;
    }
    case 71: { // un tampon qui refuse tout
        int b = (horloge / 6 + i * 3) % 10 < 3 ? 5 : 0; u16 so = COUL(70, 40, 30), cl = COUL(214, 160, 104);
        e_disque(s, x, y - 34 + b, 10, 10, so); e_disque(s, x, y - 35 + b, 9, 9, c1); e_disque(s, x - 3, y - 38 + b, 4, 3, cl); e_rect(s, x - 5, y - 26 + b, 10, 14, so); e_rect(s, x - 4, y - 26 + b, 8, 14, c1); e_rect(s, x - 4, y - 26 + b, 2, 14, cl);
        e_rect(s, x - 20, y - 14 + b, 40, 20, so); e_rect(s, x - 19, y - 14 + b, 38, 18, c1); e_rect(s, x - 19, y - 14 + b, 38, 3, cl); e_rect(s, x - 21, y + 5 + b, 42, 5, COUL(150, 30, 60));
        for (int q = 0; q < 2; q++) { e_disque(s, x - 9 + q * 16, y - 5 + b, 5, 5, COUL(255, 244, 220)); e_disque(s, x - 10 + q * 16, y - 4 + b, 2, 3, c2); for (int k = 0; k < 11; k++) e_rect(s, x - 15 + q * 17 + k, y - (q ? 9 + k / 3 : 13 - k / 3) + b, 1, 3, so); }
        e_rect(s, x - 22, y + 13, 44, 2, COUL(190, 60, 90)); for (int k = 0; k < 5; k++) e_rect(s, x - 17 + k * 8, y + 16, 5, 1, COUL(190, 60, 90));
        break;
    }
    case 72: { // une liasse de formulaires qui vole en rond
        for (int k = 0; k < 7; k++) {
            int a = horloge * 230 + k * 4681 + i * 3000, dx = (sinLerp((a + 8192) & 32767) * 22) >> 12, dy = (sinLerp(a & 32767) * 13) >> 12, w = 7 + (sinLerp((a * 2) & 32767) > 0 ? 3 : 0);
            e_rect(s, x + dx - w - 1, y - 13 + dy - 8, 2 * w + 2, 17, COUL(120, 112, 120)); e_rect(s, x + dx - w, y - 13 + dy - 7, 2 * w, 15, k % 3 == 1 ? COUL(206, 214, 236) : c1); for (int j = 0; j < 4; j++) e_rect(s, x + dx - w + 2, y - 17 + dy + j * 3, 2 * w - 4 - j % 2 * 4, 1, COUL(150, 146, 170));
        }
        e_disque(s, x, y - 13, 12, 10, COUL(60, 36, 90)); for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 5 - 1, y - 14, 3, 4, c2); e_rect(s, x + q * 5 - 2, y - 16, 1, 3, COUL(255, 240, 255)); } e_rect(s, x - 5, y - 8, 9, 2, COUL(20, 10, 34));
        break;
    }
    case 73: { // le Grand Code : dix mille articles, et il les connaît par cœur
        int m = 3 + ((sinLerp((horloge * (e->rage ? 760 : 330)) & 32767) * 4) >> 12); u16 so = COUL(50, 12, 24), or = COUL(226, 184, 90), pa = COUL(244, 236, 214); x -= 6;
        for (int q = 0; q < 2; q++) {                                                                                             // les deux moitiés du livre : une gueule
            int Y = q ? y - 4 + m : y - 34 - m;
            e_rect(s, x - 33, Y - 1, 72, 24, so); e_rect(s, x - 32, Y, 70, 22, c1); e_rect(s, x - 32, Y + (q ? 0 : 14), 68, 8, pa); for (int k = 0; k < 3; k++) e_rect(s, x - 32, Y + (q ? 2 : 16) + k * 2, 68, 1, COUL(196, 182, 160));
            e_rect(s, x + 34, Y, 5, 22, COUL(76, 20, 34)); e_rect(s, x - 32, Y + (q ? 19 : 0), 70, 2, or); for (int k = 0; k < 2; k++) e_rect(s, x - 32 + k * 60, Y + (q ? 12 : 0), 8, 9, or);
        }
        for (int j = -13 - m; j < -3 + m; j++) e_rect(s, x - 26, y + j, 58, 1, COUL(28, 10, 30));
        for (int k = 0; k < 8; k++) { for (int j = 0; j < 7; j++) { e_rect(s, x - 31 + k * 8 + j / 2, y - 12 - m + j, 6 - j * 6 / 7, 1, COUL(255, 255, 250)); e_rect(s, x - 28 + k * 8 + j / 2, y - 4 + m - j, 6 - j * 6 / 7, 1, COUL(255, 255, 250)); } }
        for (int k = 0; k < 24; k++) e_rect(s, x - 34 - k, y - 4 + m / 2 + ((sinLerp((k * 1200 + horloge * 400) & 32767) * 3) >> 12), 1, 5, k > 20 ? so : COUL(200, 40, 70));                       // le signet : une langue
        for (int q = 0; q < 2; q++) { e_disque(s, x - 16 + q * 24, y - 29 - m, 8, 7, COUL(255, 244, 220)); e_disque(s, x - 18 + q * 24, y - 28 - m, 4, 5, c2); e_rect(s, x - 20 + q * 24, y - 31 - m, 2, 3, COUL(24, 12, 34)); for (int k = 0; k < 17; k++) e_rect(s, x - 25 + q * 25 + k, y - (q ? 35 + k / 3 : 41 - k / 3) - m, 1, 4, so); }
        break;
    }
    case 74: { // le Parjure : une grande robe d'ombre, et trop de bouches
        x -= 6; u16 li = COUL(120, 56, 190), bl = COUL(228, 222, 236);
        for (int j = -46; j < 24; j++) { int w = 12 + (j + 46) * 25 / 70, d = (sinLerp((j * 700 + horloge * 260) & 32767) * (j + 46) / 28) >> 12; e_rect(s, x - w + d - 1, y + j, 2 * w + 2, 1, li); e_rect(s, x - w + d, y + j, 2 * w, 1, (j + 46) % 15 < 4 ? COUL(56, 36, 90) : c1); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 26; k++) { int yy = y - 32 - k * (q < 0 ? 1 : -1) * 2 / 3; e_disque(s, x + q * (12 + k), yy, 7 - k / 9, 7 - k / 9, li); e_disque(s, x + q * (12 + k), yy, 6 - k / 9, 6 - k / 9, c1); }
        e_rect(s, x - 47, y - 68, 5, 20, COUL(96, 60, 44)); e_rect(s, x - 56, y - 74, 24, 12, COUL(140, 90, 60)); e_rect(s, x - 56, y - 74, 24, 3, COUL(200, 146, 96));                                    // un maillet
        for (int k = 0; k < 5; k++) for (int q = -1; q <= 1; q += 2) e_disque(s, x + q * (13 - k / 2), y - 54 + k * 6, 6, 5, k % 2 ? bl : COUL(196, 188, 212)); e_disque(s, x, y - 60, 14, 6, bl);
        e_disque(s, x, y - 47, 11, 12, COUL(14, 6, 24)); for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 5 - 1, y - 50, 3, 2, c2); }
        static const s8 B[6][3] = { { -1, -41, 6 }, { -9, -24, 8 }, { 10, -18, 7 }, { -14, -4, 7 }, { 3, -3, 9 }, { 17, 4, 6 } };                                                                        // elles disent toutes autre chose
        for (int k = 0; k < 6; k++) { int h = 2 + ((horloge / 5 + k * 3) % 7 < 4 ? 3 : 0); e_disque(s, x + B[k][0], y + B[k][1], B[k][2], h + 1, COUL(200, 70, 120)); e_disque(s, x + B[k][0], y + B[k][1], B[k][2] - 2, h, COUL(20, 6, 26)); if (h > 2) for (int j = -1; j <= 1; j++) e_rect(s, x + B[k][0] + j * 4 - 1, y + B[k][1] - h + 1, 2, 2, COUL(255, 255, 250)); }
        break;
    }
    case 75: { // v0.55 : un trousseau de clés, et aucune porte
        int b = (sinLerp((horloge * 500 + i * 7000) & 32767) * 4) >> 12; u16 so = COUL(96, 64, 30), cl = COUL(255, 232, 160);
        for (int k = 0; k < 40; k++) { int a = k * 819; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 12) >> 12), y - 26 + b + ((sinLerp(a & 32767) * 12) >> 12), 2, 2, k % 5 ? COUL(150, 154, 176) : COUL(220, 224, 240)); }
        for (int k = -2; k <= 2; k++) {
            int d = (sinLerp((horloge * 600 + k * 6000) & 32767) * 4) >> 12, X = x + k * 8 + d, Y = y - 14 + b - (k < 0 ? -k : k) * 4, L = 20 - (k & 1) * 4;
            e_rect(s, X - 2, Y, 5, L + 1, so); e_rect(s, X - 1, Y, 3, L, c1); e_rect(s, X - 1, Y, 1, L, cl); e_rect(s, X + 2, Y + L - 8, 4, 3, c1); e_rect(s, X + 2, Y + L - 3, 5, 3, c1); e_disque(s, X, Y, 5, 5, so); e_disque(s, X, Y, 4, 4, c1); e_disque(s, X, Y, 2, 2, so);
        }
        e_disque(s, x, y - 26 + b, 8, 8, COUL(24, 12, 40)); for (int q = -1; q <= 1; q += 2) e_disque(s, x + q * 4 - 1, y - 27 + b, 2, 3, c2);
        break;
    }
    case 76: { // un boulet qui n'a jamais pardonné à sa chaîne
        int r = (sinLerp((horloge * 300 + i * 9000) & 32767) * 3) >> 12; u16 so = COUL(24, 24, 34), cl = COUL(136, 140, 164);
        for (int k = 0; k < 6; k++) { int X = x + 20 + k * 5, Y = y + 6 - k * (k + 1) / 2 + (k & 1); e_disque(s, X, Y, 4, 3, so); e_disque(s, X, Y, 3, 2, cl); e_disque(s, X, Y, 1, 1, so); }
        e_disque(s, x + r, y - 6, 22, 22, so); e_disque(s, x + r, y - 6, 21, 21, c1); e_disque(s, x + r - 7, y - 14, 8, 6, COUL(92, 96, 118)); e_disque(s, x + r - 9, y - 16, 3, 2, cl);
        for (int q = 0; q < 2; q++) { int X = x + r - 12 + q * 14; e_disque(s, X, y - 6, 5, 5, COUL(250, 244, 226)); e_disque(s, X - 1, y - 5, 2, 3, c2); for (int k = 0; k < 11; k++) e_rect(s, X - 5 + k, y - (q ? 9 + k / 2 : 14 - k / 2), 1, 4, so); }
        for (int k = 0; k < 14; k++) e_rect(s, x + r - 10 + k, y + 6 - (k < 7 ? k : 13 - k) / 2, 1, 3, so);
        break;
    }
    case 77: { // une lanterne qui éclaire tout, et ne regarde rien
        int o = (sinLerp((horloge * 260 + i * 8000) & 32767) * 3) >> 12; u16 so = COUL(34, 34, 54), cl = COUL(170, 176, 206), fl = (horloge / 6 + i) % 3 ? c2 : COUL(200, 236, 255);
        for (int k = 0; k < 20; k++) { int a = k * 1638; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 7) >> 12), y - 44 + o + ((sinLerp(a & 32767) * 6) >> 12), 1, 1, cl); }
        for (int k = 0; k < 9; k++) { e_rect(s, x - 5 - k, y - 38 + k + o, 11 + 2 * k, 1, so); e_rect(s, x - 4 - k, y - 38 + k + o, 9 + 2 * k, 1, c1); }
        e_rect(s, x - 14, y - 29 + o, 28, 30, so); e_rect(s, x - 11, y - 27 + o, 22, 26, COUL(30, 70, 120)); e_disque(s, x, y - 13 + o, 9, 11, COUL(60, 140, 210)); e_disque(s, x, y - 12 + o, 6, 8, fl); e_disque(s, x, y - 9 + o, 3, 4, COUL(255, 255, 255));
        e_rect(s, x - 14, y - 29 + o, 3, 30, c1); e_rect(s, x + 11, y - 29 + o, 3, 30, c1); e_rect(s, x - 14, y - 29 + o, 1, 30, cl); e_rect(s, x - 17, y + 1 + o, 34, 5, so); e_rect(s, x - 16, y + 1 + o, 32, 3, c1);
        e_rect(s, x - 15, y - 20 + o, 30, 6, COUL(200, 60, 90)); e_rect(s, x - 15, y - 20 + o, 30, 1, COUL(250, 130, 150)); for (int k = 0; k < 9; k++) e_rect(s, x + 14 + k, y - 19 + k / 2 + o + ((horloge / 6 + k) % 4 < 2), 1, 4, COUL(170, 40, 74));      // le bandeau
        break;
    }
    case 78: { // la Grande Lanterne : elle fait sa ronde depuis cent ans
        x -= 6; int o = (sinLerp((horloge * (e->rage ? 520 : 240)) & 32767) * 3) >> 12; u16 so = COUL(28, 28, 48), cl = COUL(176, 182, 214), vi = COUL(150, 80, 230), fl = (horloge / 5) % 3 ? c2 : COUL(220, 244, 255);
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 5; k++) { int X = x + q * (28 + k * 4), Y = y - 30 + k * k + (q * o); e_disque(s, X, Y, 4, 5, so); e_disque(s, X, Y, 3, 4, k & 1 ? cl : c1); e_disque(s, X, Y, 1, 2, so); }
        for (int k = 0; k < 16; k++) { e_rect(s, x - 8 - k * 5 / 4, y - 62 + k + o, 16 + k * 5 / 2, 1, k % 5 == 4 ? cl : k < 1 ? cl : c1); } e_disque(s, x, y - 66 + o, 6, 6, so); e_disque(s, x, y - 66 + o, 5, 5, c1); e_disque(s, x, y - 66 + o, 2, 2, so);
        e_rect(s, x - 28, y - 46 + o, 56, 60, so); e_rect(s, x - 25, y - 44 + o, 50, 56, COUL(24, 56, 104)); e_disque(s, x, y - 16 + o, 22, 25, COUL(44, 110, 180)); e_disque(s, x, y - 14 + o, 16, 19, c2); e_disque(s, x, y - 10 + o, 9, 12, fl);
        for (int k = -1; k <= 1; k++) { e_rect(s, x - 27 + (k + 1) * 26, y - 46 + o, 3, 60, c1); e_rect(s, x - 27 + (k + 1) * 26, y - 46 + o, 1, 60, cl); } e_rect(s, x - 32, y + 13 + o, 64, 8, so); e_rect(s, x - 31, y + 13 + o, 62, 5, c1); e_rect(s, x - 31, y + 13 + o, 62, 1, cl);
        for (int q = 0; q < 2; q++) { int X = x - 12 + q * 24; e_disque(s, X, y - 22 + o, 9, 7, COUL(20, 10, 40)); e_disque(s, X - 2, y - 21 + o, 4, 5, vi); e_disque(s, X - 3, y - 23 + o, 1, 2, COUL(255, 240, 255)); for (int k = 0; k < 19; k++) e_rect(s, X - 9 + k, y - (q ? 32 + k / 3 : 38 - k / 3) + o, 1, 4, so); }
        for (int k = 0; k < 7; k++) { e_rect(s, x - 14 + k * 4, y - 4 + o + (k & 1) * 2, 4, 3, COUL(20, 10, 40)); }
        break;
    }
    case 79: { // l'Effigie : une silhouette assise, des chaînes, et pas de visage
        x -= 6; int o = (sinLerp((horloge * 220) & 32767) * 2) >> 12; u16 li = COUL(110, 50, 180), ar = COUL(206, 204, 224), cl = COUL(150, 154, 180);
        for (int j = -30; j < 24; j++) { int w = 14 + (j + 30) * 24 / 54, d = (sinLerp((j * 800 + horloge * 240) & 32767) * (j + 30) / 22) >> 12; e_rect(s, x - w + d - 1, y + j, 2 * w + 2, 1, li); e_rect(s, x - w + d, y + j, 2 * w, 1, (j + 30) % 13 < 3 ? COUL(44, 28, 70) : c1); }
        for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 34; k++) { int w = 10 - k / 4; e_rect(s, x + q * (12 + k), y - 34 - k / 2 + o, 1, w + k / 2 + ((k * 7) % 9), k % 9 == 0 ? li : c1); } for (int k = 0; k < 7; k++) { int X = x + q * (16 + k * 5), Y = y - 8 + k * 4; e_disque(s, X, Y, 4, 3, COUL(40, 40, 60)); e_disque(s, X, Y, 3, 2, cl); e_disque(s, X, Y, 1, 1, c1); } }
        for (int k = 0; k < 22; k++) { int w = 13 - (k > 14 ? (k - 14) : 0); e_rect(s, x - w - 1, y - 58 + k + o, 2 * w + 2, 1, li); e_rect(s, x - w, y - 58 + k + o, 2 * w, 1, ar); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 34; k++) e_rect(s, x + q * 13 - 3 + ((sinLerp((k * 1100 + horloge * 200) & 32767) * 2) >> 12), y - 50 + k + o, 6, 1, k % 6 ? ar : COUL(160, 158, 188));
        e_disque(s, x, y - 44 + o, 9, 11, COUL(12, 6, 22)); e_rect(s, x - 5, y - 38 + o, 10, 1, c2); e_rect(s, x - 7, y - 40 + o, 2, 2, c2); e_rect(s, x + 5, y - 40 + o, 2, 2, c2);                                      // rien qu'un sourire
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 12; k++) e_disque(s, x + q * (7 + k / 2), y - 58 - k + o, 3 - k / 5, 2, li);
        if (e->rage) for (int k = 0; k < 6; k++) { int a = horloge * 300 + k * 5461; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 40) >> 12), y - 20 + ((sinLerp(a & 32767) * 26) >> 12), 3, 3, c2); }
        break;
    }
    case 80: { // v0.56 : un parasol qui en a assez de ne servir à rien
        int o = (sinLerp((horloge * 420 + i * 7000) & 32767) * 4) >> 12, r = 24 - ((horloge / 10 + i) % 4 == 0 ? 6 : 0); u16 so = COUL(110, 34, 40), cr = COUL(250, 236, 206);
        e_rect(s, x - 1, y - 34 + o, 3, 40, COUL(150, 100, 60)); e_disque(s, x + 3, y + 6 + o, 4, 3, COUL(150, 100, 60)); e_disque(s, x + 3, y + 5 + o, 2, 2, COUL(90, 60, 40));
        for (int j = 0; j < 18; j++) { int w = r * (j + 2) / 19; e_rect(s, x - w - 1, y - 40 + j + o, 2 * w + 3, 1, so); for (int k = -w; k <= w; k++) if (k % 1 == 0) e_rect(s, x + k, y - 40 + j + o, 1, 1, ((k + 60) * 6 / (w + 2)) & 1 ? c1 : cr); }
        for (int k = -2; k <= 2; k++) { e_disque(s, x + k * r / 2, y - 21 + o, r / 5 + 1, 4, k & 1 ? c1 : cr); } e_disque(s, x, y - 42 + o, 2, 3, COUL(230, 190, 90));
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 7, y - 28 + o, 4, 4, COUL(40, 14, 40)); e_disque(s, x + q * 7 - 1, y - 28 + o, 2, 2, c2); }
        break;
    }
    case 81: { // une silhouette, découpée aux ciseaux dans quelqu'un
        int o = (sinLerp((horloge * 300 + i * 9000) & 32767) * 3) >> 12; u16 li = COUL(140, 90, 210);
        for (int k = 0; k < 2; k++) { u16 q = k ? c1 : li; int g = 1 - k;
            e_disque(s, x + o, y - 38, 9 + g, 10 + g, q); for (int j = 0; j < 26; j++) { int w = 8 + (j < 5 ? j : 5) - j / 8, d = o * (26 - j) / 26; e_rect(s, x - w - g + d, y - 28 + j, 2 * (w + g), 1, q); }
            for (int q2 = -1; q2 <= 1; q2 += 2) { for (int j = 0; j < 20; j++) e_rect(s, x + q2 * (12 + j / 3) - 2 - g + o * q2, y - 25 + j, 5 + 2 * g, 1, q); for (int j = 0; j < 17; j++) e_rect(s, x + q2 * 5 - 3 - g, y - 2 + j, 6 + 2 * g, 1, q); } }
        for (int j = 0; j < 40; j += 6) e_rect(s, x - 1 + ((j / 6) & 1), y - 30 + j, 1, 3, COUL(230, 210, 255));                                   // la couture défaite
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 4 - 1 + o, y - 39, 2, 2, c2); } e_rect(s, x + 10, y + 12, 7, 2, li); e_rect(s, x - 17, y + 14, 6, 2, li);
        break;
    }
    case 82: { // un volet qui claque depuis des mois
        int m = (horloge / 7 + i * 3) % 8 < 3 ? 5 : 0; u16 so = COUL(30, 66, 80), cl = COUL(140, 200, 210);
        for (int q = -1; q <= 1; q += 2) { int X = x + q * (12 + m); e_rect(s, X - 11, y - 38 - (q * m) / 3, 22, 50, so); e_rect(s, X - 10, y - 37 - (q * m) / 3, 20, 48, c1); for (int k = 0; k < 9; k++) { e_rect(s, X - 8, y - 34 + k * 5 - (q * m) / 3, 16, 2, cl); e_rect(s, X - 8, y - 32 + k * 5 - (q * m) / 3, 16, 1, so); } }
        if (m) e_rect(s, x - 5, y - 36, 10, 46, COUL(18, 8, 32));
        for (int q = -1; q <= 1; q += 2) { int X = x + q * (12 + m); e_disque(s, X, y - 20, 6, 5, COUL(250, 246, 230)); e_disque(s, X - 1, y - 19, 2, 3, c2); for (int k = 0; k < 13; k++) e_rect(s, X - 6 + k, y - (q > 0 ? 24 + k / 2 : 30 - k / 2), 1, 3, so); e_rect(s, X - q * 8 - 1, y - 6, 3, 5, COUL(230, 190, 90)); }
        break;
    }
    case 83: { // la Gueule : un trou, avec faim
        x -= 6; int o = (sinLerp((horloge * (e->rage ? 640 : 300)) & 32767) * 5) >> 12; u16 li = COUL(130, 60, 200), de = COUL(238, 230, 246);
        for (int k = 0; k < 12; k++) { int a = k * 2730 + horloge * 60; int X = x + ((sinLerp((a + 8192) & 32767) * 36) >> 12), Y = y - 22 + ((sinLerp(a & 32767) * 28) >> 12); e_disque(s, X, Y, 9, 8, li); e_disque(s, X, Y, 8, 7, c1); }
        e_disque(s, x, y - 22, 38, 31, li); e_disque(s, x, y - 22, 37, 30, c1); e_disque(s, x, y - 20, 28, 19 + o, COUL(90, 30, 110)); e_disque(s, x, y - 20, 25, 16 + o, COUL(8, 2, 16));
        for (int k = -3; k <= 3; k++) { int h = 9 - (k < 0 ? -k : k), Y0 = y - 36 - o + k * k, Y1 = y - 4 + o - k * k; for (int j = 0; j < h; j++) { int w = 6 - j * 6 / h; e_rect(s, x + k * 7 - w / 2, Y0 + j, w + 1, 1, de); e_rect(s, x + k * 7 - w / 2, Y1 - j, w + 1, 1, de); } }
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 18, y - 43, 6, 5, COUL(250, 240, 255)); e_disque(s, x + q * 18 - 1, y - 42, 3, 3, c2); for (int k = 0; k < 28; k++) e_rect(s, x + q * (30 + k / 2), y - 10 + k, 5 - k / 7, 1, k > 22 ? de : c1); }
        break;
    }
    case 84: { // le Trop-plein : toutes les ombres en une seule, et chacune tire de son côté
        x -= 6; int o = (sinLerp((horloge * 240) & 32767) * 3) >> 12; u16 li = COUL(126, 70, 200), cl = COUL(74, 48, 120);
        for (int j = -14; j < 24; j++) { int w = 28 + (j + 14) * 14 / 38, d = (sinLerp((j * 900 + horloge * 260) & 32767) * 3) >> 12; e_rect(s, x - w - 1 + d, y + j, 2 * w + 2, 1, li); e_rect(s, x - w + d, y + j, 2 * w, 1, c1); }
        static const s8 T[9][3] = { { -26, -16, 11 }, { 24, -14, 12 }, { -12, -30, 12 }, { 13, -32, 11 }, { 0, -48, 13 }, { -32, 2, 9 }, { 32, 4, 9 }, { -4, -14, 13 }, { 14, -4, 10 } };        // des têtes, de toutes les tailles
        for (int k = 0; k < 9; k++) { int d = (sinLerp((horloge * 300 + k * 5000) & 32767) * 3) >> 12, X = x + T[k][0] + (k & 1 ? d : -d), Y = y + T[k][1] + (k & 2 ? d : 0), r = T[k][2];
            e_disque(s, X, Y, r, r, li); e_disque(s, X, Y, r - 1, r - 1, k % 3 == 1 ? cl : c1); if (k % 4 == 1) { e_rect(s, X - r + 2, Y - r, 2 * r - 4, 3, li); e_rect(s, X - r / 2, Y - r - 5, r, 6, li); } if (k == 2 || k == 6) for (int q = -1; q <= 1; q += 2) for (int j = 0; j < 12; j++) e_rect(s, X + q * 4 - 1, Y - r - j, 3, 1, li);
            bool ferme = (horloge / 9 + k * 5) % 13 == 0; for (int q = -1; q <= 1; q += 2) if (!ferme) e_disque(s, X + q * (r / 3) - 1, Y - 1, k == 4 ? 3 : 2, k == 4 ? 3 : 2, k == 4 ? COUL(255, 200, 255) : c2); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 3; k++) { int L = 20 + ((sinLerp((horloge * 400 + k * 9000 + q * 3000) & 32767) * 6) >> 12); for (int j = 0; j < L; j++) e_rect(s, x + q * (34 + j / 2), y - 22 + k * 13 - j / (k + 2) + o, 1, 5 - j / 6, j > L - 4 ? li : c1); }
        if (e->rage) for (int k = 0; k < 7; k++) { int a = horloge * 280 + k * 4681; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 46) >> 12), y - 18 + ((sinLerp(a & 32767) * 32) >> 12), 3, 3, c2); }
        break;
    }
    case 115: { // v0.62 : une poignée de confettis, avec beaucoup trop d'appétit
        static const u16 C_[6] = { COUL(240, 90, 100), COUL(250, 200, 70), COUL(90, 180, 240), COUL(120, 210, 130), COUL(240, 150, 210), COUL(250, 246, 236) };
        for (int k = 0; k < 46; k++) { int a = k * 5461 + horloge * (120 + k % 5 * 30), r = 6 + (k * 7) % 21; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * r) >> 12) - 2, y + 2 + ((sinLerp(a & 32767) * r * 3 / 4) >> 12) - 2, 5, 4, C_[k % 6]); }
        e_disque(s, x, y + 2, 12, 10, COUL(30, 30, 40)); for (int q = -1; q <= 1; q += 2) e_disque(s, x + q * 5, y - 1, 3, 3, COUL(255, 255, 255)); for (int k = 0; k < 5; k++) e_rect(s, x - 7 + k * 3, y + 6 + (k & 1), 2, 3, COUL(255, 255, 255));
        break;
    }
    case 116: { // un lampion : la lumière est partie, il cherche la tienne
        int b = (sinLerp((horloge * 260 + i * 9000) & 32767) * 5) >> 12; u16 so = COUL(70, 40, 40), pl = COUL(170, 56, 56);
        e_rect(s, x + b / 2 - 1, y - 48, 2, 14, so); e_rect(s, x + b - 9, y - 35, 18, 4, c2); e_disque(s, x + b, y - 14, 22, 20, c1); for (int k = -2; k <= 2; k++) for (int j = -17; j <= 17; j++) e_rect(s, x + b + k * (20 - j * j / 26) / 2, y - 14 + j, 1, 1, pl);
        e_rect(s, x + b - 9, y + 4, 18, 4, c2); for (int k = 0; k < 5; k++) e_rect(s, x + b - 7 + k * 3 + (b * k) / 9, y + 8, 2, 12 + k % 2 * 4, c2);
        e_disque(s, x + b, y - 13, 13, 11, COUL(24, 22, 34)); for (int q = -1; q <= 1; q += 2) e_disque(s, x + b + q * 5, y - 15, 3, 4, COUL(235, 240, 250)); e_rect(s, x + b - 4, y - 7, 8, 2, COUL(235, 240, 250));
        break;
    }
    case 117: { // un ballon qui n'a plus d'enfant au bout de la ficelle
        int o = (sinLerp((horloge * 200 + i * 8000) & 32767) * 5) >> 12; u16 cl = COUL(200, 226, 255), fo = COUL(56, 98, 170);
        for (int j = 0; j < 34; j++) e_rect(s, x + ((sinLerp((j * 1400 + horloge * 300) & 32767) * 3) >> 12), y + 2 + o + j, 1, 1, COUL(240, 236, 226));
        e_disque(s, x, y - 24 + o, 19, 23, c1); e_disque(s, x + 5, y - 18 + o, 13, 15, fo); e_disque(s, x, y - 24 + o, 15, 19, c1); e_disque(s, x - 7, y - 33 + o, 4, 5, cl); e_rect(s, x - 3, y - 1 + o, 6, 4, fo);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 6, y - 25 + o, 4, 5, COUL(255, 255, 255)); e_disque(s, x + q * 6, y - 23 + o, 2, 2, COUL(20, 30, 60)); } for (int k = -4; k <= 4; k++) e_rect(s, x + k, y - 12 - (k * k) / 6 + o + 3, 1, 2, COUL(20, 30, 60));
        break;
    }
    case 118: { // le manège sans chevaux : il tourne, il penche, il mord
        x -= 18; int p = (sinLerp((horloge * 150) & 32767) * 4) >> 12; u16 or_ = COUL(240, 190, 80), bl = COUL(250, 240, 226), no = COUL(26, 24, 36), pa = COUL(212, 216, 226);
        e_disque(s, x, y + 22, 50, 9, COUL(120, 60, 60)); e_rect(s, x - 50, y + 12, 100, 10, c1); e_disque(s, x, y + 12, 50, 9, c2); e_disque(s, x, y + 11, 44, 7, no);
        for (int k = 0; k < 9; k++) { int a = k * 3640 + horloge * 260, X = x + ((sinLerp((a + 8192) & 32767) * 42) >> 12), Y = y + 11 + ((sinLerp(a & 32767) * 6) >> 12); for (int j = 0; j < 52; j++) e_rect(s, X + p * j / 26, Y - j, 3, 1, (j + k * 3) % 10 < 5 ? or_ : bl); if (k % 3 == 0) { e_disque(s, X + p, Y - 22, 7, 5, pa); e_rect(s, X + p - 6, Y - 20, 3, 8, pa); e_rect(s, X + p + 4, Y - 20, 3, 8, pa); } }
        for (int j = 0; j < 34; j++) { int w = 6 + j * 47 / 34; for (int k = 0; k < 8; k++) e_rect(s, x + p * 2 - w + k * w / 4, y - 76 + j, w / 4 + 1, 1, k % 2 ? c1 : bl); } for (int k = 0; k < 11; k++) e_disque(s, x + p * 2 - 50 + k * 10, y - 42, 5, 5, k % 2 ? c1 : or_);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + p * 2 + q * 15, y - 56, 7, 6, no); e_disque(s, x + p * 2 + q * 15, y - 56, 3, 3, pa); } for (int k = 0; k < 9; k++) e_rect(s, x - 26 + k * 6, y + 5 + (k & 1) * 3, 4, 8, bl);
        break;
    }
    case 119: { // le jour sans nom : une porte ouverte sur rien, et les masques des fêtes qu'elle a mangées
        x -= 18; int o = (sinLerp((horloge * 140) & 32767) * 4) >> 12; u16 v0 = COUL(236, 238, 246), v1 = COUL(200, 206, 222), v2 = COUL(166, 172, 196), no = COUL(34, 34, 48);
        for (int k = 0; k < 40; k++) { int a = k * 819 + horloge * 60, r = 42 + ((sinLerp((k * 5000 + horloge * 220) & 32767) * 7) >> 12); e_disque(s, x + ((sinLerp((a + 8192) & 32767) * r) >> 12), y - 26 + ((sinLerp(a & 32767) * r) >> 12) + o / 2, 9, 9, k % 3 ? v1 : v2); }
        e_disque(s, x, y - 26 + o / 2, 44, 44, v0); e_rect(s, x - 26, y - 66 + o / 2, 52, 82, c1); e_rect(s, x - 21, y - 61 + o / 2, 42, 77, no); for (int k = 0; k < 9; k++) e_rect(s, x - 21 + k * 2, y - 61 + k * 4 + o / 2, 42 - k * 4, 1, COUL(56, 56, 76)); e_disque(s, x - 23, y - 22 + o / 2, 2, 3, c2);
        static const s8 M_[5][2] = { { -34, -52 }, { 34, -46 }, { -40, -6 }, { 39, 2 }, { 0, -30 } }; static const u16 MC[5] = { COUL(240, 90, 100), COUL(90, 180, 240), COUL(250, 200, 70), COUL(120, 210, 130), COUL(250, 246, 240) };
        for (int k = 0; k < 5; k++) { int w = k == 4 ? 15 : 10, d = (sinLerp((horloge * 230 + k * 6500) & 32767) * 4) >> 12, X = x + M_[k][0], Y = y + M_[k][1] + d; e_disque(s, X, Y, w, w + 2, MC[k]); for (int q = -1; q <= 1; q += 2) e_disque(s, X + q * w / 2, Y - 2, w / 4 + 1, w / 3, no); for (int j = -w / 2; j <= w / 2; j++) e_rect(s, X + j, Y + w / 2 + (k % 2 ? 1 : -1) * (j * j) / w, 1, 2, no); if (k % 2 == 0) for (int j = 0; j < 12; j++) e_rect(s, X - j / 2, Y - w - 12 + j, j + 1, 1, MC[(k + 1) % 5]); }
        break;
    }
    case 120: { // v0.63 : une valise qui a compris qu'on partait
        int g = 5 + ((sinLerp((horloge * 620 + i * 8000) & 32767) * 5) >> 12); u16 so = COUL(104, 60, 34), bl = COUL(252, 248, 238), no = COUL(36, 20, 28);
        for (int q = -1; q <= 1; q += 2) e_rect(s, x + q * 15 - 3, y + 16, 7, 6, so);
        e_rect(s, x - 25, y - 2, 50, 19, c1); e_rect(s, x - 25, y + 14, 50, 3, so); e_rect(s, x - 25, y - 4 - g, 50, g + 3, no);
        for (int k = 0; k < 8; k++) { e_rect(s, x - 23 + k * 6, y - 5 + (k & 1), 4, 5, bl); e_rect(s, x - 21 + k * 6, y - 5 - g, 4, 4, bl); }
        e_rect(s, x - 25, y - 24 - g, 50, 20, c1); e_rect(s, x - 25, y - 24 - g, 50, 3, COUL(206, 146, 90)); e_rect(s, x - 8, y - 31 - g, 16, 3, so); e_rect(s, x - 8, y - 31 - g, 3, 8, so); e_rect(s, x + 5, y - 31 - g, 3, 8, so);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 17 - 2, y - 24 - g, 5, 20, c2); e_rect(s, x + q * 17 - 2, y - 2, 5, 18, c2); e_disque(s, x + q * 8, y - 14 - g, 5, 5, bl); e_disque(s, x + q * 8 - 1, y - 13 - g, 2, 3, no); }
        e_rect(s, x + 9, y + 4, 9, 7, COUL(90, 170, 220)); e_rect(s, x - 12, y + 5, 8, 6, COUL(120, 200, 120));
        break;
    }
    case 121: { // une mouette ; à l'intérieur, il n'y a rien, et on le voit
        int o = (sinLerp((horloge * 240 + i * 7000) & 32767) * 5) >> 12, a = (sinLerp((horloge * 700 + i * 5000) & 32767) * 13) >> 12; u16 gr = COUL(150, 162, 182), no = COUL(30, 32, 44);
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 28; k++) { int Y = y - 18 + o - (k < 14 ? k * a / 14 : a - (k - 14) * a / 20); e_rect(s, x + q * (9 + k) - 1, Y - 4 + k / 6, 2, 9 - k / 4, k > 21 ? no : k % 7 == 0 ? gr : c1); }
        e_disque(s, x, y - 13 + o, 14, 13, c1); e_disque(s, x + 3, y - 9 + o, 10, 9, gr); e_disque(s, x + 1, y - 11 + o, 7, 7, no); for (int k = 0; k < 5; k++) { int b = k * 6553 + horloge * 90; e_rect(s, x + 1 + ((sinLerp((b + 8192) & 32767) * 5) >> 12), y - 11 + ((sinLerp(b & 32767) * 5) >> 12) + o, 1, 1, c1); }
        e_disque(s, x - 4, y - 29 + o, 9, 8, c1); for (int k = 0; k < 10; k++) e_rect(s, x - 22 + k, y - 28 + k / 4 + o, 1, 2 + k / 3, c2); e_disque(s, x - 7, y - 31 + o, 2, 3, no); e_rect(s, x - 11, y - 36 + o, 9, 2, no);
        e_rect(s, x - 4, y - 1 + o, 2, 7, c2); e_rect(s, x + 4, y - 1 + o, 2, 7, c2);
        e_rect(s, x - 10, y - 40 + o, 14, 4, COUL(40, 60, 120)); e_rect(s, x - 6, y - 43 + o, 9, 4, COUL(250, 250, 250));      // la casquette
        break;
    }
    case 122: { // une bouée : au milieu, il y a un trou. Il y a TROP un trou
        int o = (sinLerp((horloge * 190 + i * 9000) & 32767) * 4) >> 12, r = 24; u16 no = COUL(26, 28, 42), bl = COUL(230, 234, 246);
        for (int k = 0; k < 72; k++) { int a = k * 455, X = x + ((sinLerp((a + 8192) & 32767) * 19) >> 12), Y = y - 6 + ((sinLerp(a & 32767) * 19) >> 12) + o; e_disque(s, X, Y, 6, 6, ((k + 4) / 9) % 2 ? c1 : c2); }
        e_disque(s, x, y - 6 + o, 13, 13, no); for (int k = 0; k < 18; k++) { int a = k * 1820 + horloge * 260, d = 12 - (k * 5 + horloge / 3) % 12; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * d) >> 12), y - 6 + ((sinLerp(a & 32767) * d) >> 12) + o, 2, 2, bl); }
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 5, y - 9 + o, 3, 4, bl); e_rect(s, x + q * 5 - 1, y - 9 + o, 2, 3, no); } for (int k = -5; k <= 5; k++) e_rect(s, x + k, y + o - k * k / 9, 1, 2, bl);
        for (int k = 0; k < 4; k++) { int a = 4096 + k * 8192; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * r) >> 12) - 1, y - 6 + ((sinLerp(a & 32767) * r) >> 12) + o - 1, 4, 4, COUL(214, 190, 130)); }
        break;
    }
    case 123: { // la chaudière creuse : tout ce ventre, et rien dedans
        x -= 14; int p = (sinLerp((horloge * 300) & 32767) * 3) >> 12; u16 cu = COUL(120, 66, 40), or_ = c2, no = COUL(30, 24, 32), bl = COUL(238, 242, 250), ac = COUL(110, 118, 136);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 27 - 6, y + 8, 12, 16, ac); e_rect(s, x + q * 27 - 9, y + 21, 18, 4, no); }
        e_rect(s, x + 14, y - 92 + p, 13, 40, ac); e_rect(s, x + 11, y - 94 + p, 19, 5, or_); for (int k = 0; k < 4; k++) { int h = (horloge / 2 + k * 11) % 44; e_disque(s, x + 20 + ((sinLerp((h * 1200) & 32767) * 5) >> 12), y - 98 - h / 2 + p, 4 + h / 8, 3 + h / 10, k % 2 ? bl : COUL(206, 212, 226)); }
        e_disque(s, x, y - 20, 45 + p / 2, 42, cu); e_disque(s, x - 2, y - 22, 42 + p / 2, 39, c1); e_disque(s, x - 14, y - 40, 13, 9, COUL(222, 150, 100));
        for (int k = 0; k < 14; k++) { int a = k * 2340; e_rect(s, x - 1 + ((sinLerp((a + 8192) & 32767) * 38) >> 12), y - 21 + ((sinLerp(a & 32767) * 35) >> 12), 3, 3, or_); }
        e_disque(s, x - 6, y - 40, 14, 13, or_); e_disque(s, x - 6, y - 40, 11, 10, bl); e_disque(s, x - 9 + p, y - 39, 4, 6, no);                                     // l'œil de verre
        e_rect(s, x - 27, y - 14, 46, 25, or_); e_rect(s, x - 24, y - 11, 40, 19, no); for (int k = 0; k < 9; k++) { int h = 4 + ((sinLerp((horloge * 500 + k * 6100) & 32767) * 4) >> 12); e_rect(s, x - 23 + k * 4 + k / 3, y + 8 - h, 3, h, bl); e_rect(s, x - 23 + k * 4 + k / 3, y - 11, 3, 3 + (k & 1) * 2, bl); }
        for (int q = 0; q < 2; q++) for (int k = 0; k < 16; k++) e_rect(s, x + (q ? 38 + k : -46 - k), y - 26 + (k < 8 ? 0 : (k - 8) * 3) + (q ? p : -p), 4, 7, ac);
        e_disque(s, x + 27, y - 40, 8, 8, bl); { int a = horloge * 200; for (int k = 0; k < 7; k++) e_rect(s, x + 27 + ((sinLerp((a + 8192) & 32767) * k) >> 12), y - 40 + ((sinLerp(a & 32767) * k) >> 12), 1, 1, COUL(220, 40, 40)); }
        break;
    }
    case 124: { // le port qui n'existe pas : un quai sur le dos, un phare au bout du front, et une bouche
        x -= 18; int o = (sinLerp((horloge * 130) & 32767) * 4) >> 12, g = 9 + ((sinLerp((horloge * 230) & 32767) * 5) >> 12); u16 fo = COUL(30, 42, 80), no = COUL(16, 18, 34), bl = COUL(246, 248, 255), jo = c2;
        y += o;
        for (int k = 0; k < 26; k++) { int h = 26 - k * 2 / 3 + (k > 14 ? (k - 14) * 2 : 0); e_rect(s, x + 38 + k, y - 18 - h / 2 + ((sinLerp((horloge * 260 + k * 900) & 32767) * k / 6) >> 12), 2, h, k > 17 ? fo : c1); }   // la queue
        e_disque(s, x, y - 18, 47, 34, fo); e_disque(s, x - 2, y - 20, 44, 31, c1);
        e_rect(s, x - 24, y - 53, 62, 5, COUL(150, 104, 70)); for (int k = 0; k < 6; k++) e_rect(s, x - 22 + k * 11, y - 48, 3, 6, COUL(110, 72, 50));                 // le quai
        static const s8 MA[4][3] = { { -18, 13, 15 }, { -3, 15, 21 }, { 14, 12, 14 }, { 28, 10, 18 } }; static const u16 MC[4] = { COUL(226, 130, 110), COUL(240, 214, 170), COUL(130, 170, 200), COUL(214, 160, 90) };
        for (int k = 0; k < 4; k++) { int X = x + MA[k][0], w = MA[k][1], h = MA[k][2]; e_rect(s, X, y - 53 - h, w, h, MC[k]); for (int j = 0; j < 8; j++) e_rect(s, X - 2 + j * (w / 2 + 1) / 8, y - 53 - h - j, w + 4 - 2 * (j * (w / 2 + 1) / 8), 1, COUL(150, 60, 56)); e_rect(s, X + 3, y - 49 - h, 3, 5, (horloge / 20 + k) % 7 ? jo : no); if (w > 11) e_rect(s, X + w - 6, y - 49 - h, 3, 5, jo); }
        for (int k = 0; k < 26; k++) e_rect(s, x - 26 - k, y - 46 - ((sinLerp((k * 630) & 32767) * 26) >> 12), 3, 3, fo);                                              // la tige
        { int X = x - 53, Y = y - 32 + o; for (int j = 0; j < 26; j++) e_rect(s, X - 4 - j / 9, Y - 26 + j, 9 + j / 4, 1, (j / 6) % 2 ? COUL(220, 60, 60) : bl); e_disque(s, X, Y - 31, 13, 11, COUL(255, 246, 200)); e_rect(s, X - 6, Y - 36, 13, 10, jo); e_rect(s, X - 7, Y - 39, 15, 3, COUL(150, 40, 40)); }
        e_disque(s, x - 20, y - 6, 27, g + 7, no); for (int k = 0; k < 9; k++) { int X = x - 43 + k * 6, d = (k - 4) * (k - 4) / 3; e_rect(s, X, y - 12 - g + d, 3, 7 + (k & 1) * 3, bl); e_rect(s, X + 2, y - 3 + g - d - (k & 1) * 3, 3, 6 + (k & 1) * 3, bl); }
        e_disque(s, x - 20, y - 5, 9, g / 2, bl);                                                                                                                       // au fond, c'est blanc
        e_disque(s, x + 12, y - 28, 8, 8, bl); e_disque(s, x + 9, y - 28, 3, 5, no); for (int k = 0; k < 14; k++) e_rect(s, x + 14 + k, y - 14 + k / 2, 2, 14 - k / 2, fo);
        break;
    }
    case 125: { // v0.64 : une marionnette ; quelqu'un a coupé les fils, et elle bouge quand même
        int o = (sinLerp((horloge * 280 + i * 7000) & 32767) * 5) >> 12, a = (sinLerp((horloge * 420 + i * 9000) & 32767) * 7) >> 12; u16 bo = COUL(170, 122, 84), no = COUL(40, 26, 40), bl = COUL(252, 248, 240);
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 9 + q * 2; k++) e_rect(s, x + q * 14 + (k * q) / 4, y - 46 - k + o, 1, 1, bl);                            // des bouts de ficelle
        for (int q = -1; q <= 1; q += 2) { int l = q * a; e_rect(s, x + q * 5 - 2, y + 6, 4, 9, bo); e_disque(s, x + q * 5, y + 15, 3, 3, c1); e_rect(s, x + q * 5 - 2 + l / 4, y + 16, 4, 8, bo); e_rect(s, x + q * 5 - 4 + l / 4, y + 23, 9, 4, no); }
        e_rect(s, x - 11, y - 17 + o / 2, 22, 25, c2); e_rect(s, x - 11, y - 17 + o / 2, 22, 4, COUL(250, 220, 120)); for (int k = 0; k < 3; k++) e_disque(s, x, y - 9 + k * 6 + o / 2, 2, 2, COUL(250, 220, 120));
        for (int q = -1; q <= 1; q += 2) { int Y = y - 14 + o / 2; e_disque(s, x + q * 14, Y, 4, 4, c1); e_rect(s, x + q * 16 - 2, Y + 2, 4, 9, bo); e_disque(s, x + q * 17, Y + 12, 3, 3, c1); e_rect(s, x + q * (18 + (q > 0 ? a : -a) / 3) - 2, Y + (a * q > 0 ? 1 : 13), 4, 10, bo); }
        e_disque(s, x, y - 30 + o, 14, 14, c1); e_rect(s, x - 14, y - 43 + o, 28, 7, no); e_disque(s, x, y - 44 + o, 13, 5, no);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 6, y - 31 + o, 4, 4, bl); e_disque(s, x + q * 6 + a / 4, y - 31 + o, 2, 2, no); e_disque(s, x + q * 9, y - 25 + o, 2, 2, COUL(240, 120, 120)); e_rect(s, x + q * 5, y - 24 + o, 1, 9, no); }
        e_rect(s, x - 4, y - 23 + o, 9, 6 + (o > 0 ? 2 : 0), no); e_rect(s, x - 3, y - 23 + o, 7, 2, bl); e_disque(s, x, y - 28 + o, 2, 2, COUL(230, 70, 70));
        break;
    }
    case 126: { // un projecteur : il éclaire tout le monde, et il ne voit personne
        int a = (sinLerp((horloge * 170 + i * 8000) & 32767) * 6) >> 12; u16 me = COUL(112, 120, 148), no = COUL(26, 28, 42);
        for (int k = 0; k < 40; k++) if ((k + horloge / 3) % 3) { int h = 8 + k * 2 / 3; e_rect(s, x - 26 - k, y - 20 + a + k / 5 - h / 2, 1, h, k % 2 ? c2 : COUL(240, 210, 120)); }     // le faisceau
        for (int q = -1; q <= 1; q++) for (int k = 0; k < 28; k++) e_rect(s, x + 2 + q * k / 2 - 1, y - 6 + k, 3, 1, me); e_rect(s, x - 14, y + 21, 33, 3, no);
        e_rect(s, x - 13, y - 36 + a, 34, 30, c1); e_rect(s, x - 13, y - 36 + a, 34, 4, me); for (int k = 0; k < 4; k++) e_rect(s, x + 4 + k * 4, y - 28 + a, 2, 15, no); e_rect(s, x + 19, y - 30 + a, 5, 18, me);
        e_disque(s, x - 14, y - 21 + a, 9, 17, me); e_disque(s, x - 16, y - 21 + a, 8, 15, c2); e_disque(s, x - 17, y - 21 + a, 5, 10, COUL(255, 255, 240)); e_rect(s, x - 21, y - 26 + a, 9, 2, no); e_rect(s, x - 21, y - 17 + a, 9, 2, no);      // l'œil barré
        e_rect(s, x - 22, y - 40 + a, 12, 5, no); e_rect(s, x - 22, y - 5 + a, 12, 4, no);
        break;
    }
    case 127: { // un costume : dedans, il n'y a personne ; il salue quand même
        int o = (sinLerp((horloge * 210 + i * 6000) & 32767) * 4) >> 12; u16 so = COUL(78, 36, 92), bl = COUL(250, 246, 240), no = COUL(26, 20, 36);
        for (int j = 0; j < 46; j++) { int w = 13 + j * 14 / 46 + ((sinLerp((j * 900 + horloge * 260) & 32767) * 2) >> 12); e_rect(s, x - w, y - 24 + o + j, 2 * w, 1, j > 43 ? c2 : c1); e_rect(s, x - w + 3, y - 24 + o + j, 3, 1, so); e_rect(s, x + w - 6, y - 24 + o + j, 3, 1, so); }
        e_rect(s, x - 2, y - 22 + o, 4, 40, c2); for (int k = 0; k < 4; k++) e_disque(s, x, y - 16 + k * 10 + o, 2, 2, bl);
        for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 20; k++) e_disque(s, x + q * (13 + k), y - 19 + o + (q > 0 ? k / 2 : -k / 2 + o), 5, 5, k > 16 ? bl : c1); e_disque(s, x + q * 35, y - 18 + o + (q > 0 ? 11 : -11 + o), 4, 4, bl); }
        e_disque(s, x, y - 25 + o, 13, 5, bl); e_disque(s, x, y - 25 + o, 9, 3, no);                                                                                  // la collerette, et rien
        { int Y = y - 48 + 2 * o; e_disque(s, x, Y + 5, 25, 5, no); e_rect(s, x - 12, Y - 10, 24, 15, no); e_rect(s, x - 12, Y + 1, 24, 3, c2); for (int k = 0; k < 14; k++) e_disque(s, x + 10 + k, Y - 6 - ((sinLerp((k * 1100) & 32767) * 9) >> 12), 3, 3, COUL(240, 90, 110)); }
        for (int q = -1; q <= 1; q += 2) e_disque(s, x + q * 5, y - 35 + o, 3, 4, bl);                                                                               // deux yeux, dans le vide
        break;
    }
    case 128: { // le décor qui mord : une ville peinte, avec des fenêtres, avec des dents
        x -= 16; int g = 9 + ((sinLerp((horloge * 240) & 32767) * 6) >> 12), p = (sinLerp((horloge * 150) & 32767) * 3) >> 12; u16 bo = COUL(132, 92, 62), ci = COUL(150, 200, 230), no = COUL(34, 20, 32), bl = COUL(252, 248, 238), jo = COUL(255, 222, 120);
        for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 44; k++) e_rect(s, x + q * (44 + k / 5), y - 20 + k, 4, 1, bo); e_rect(s, x + q * 54 - 7, y + 22, 14, 4, bo); }
        e_rect(s, x - 52, y - 88 + p, 104, 78, bo); e_rect(s, x - 48, y - 84 + p, 96, 72, ci); e_disque(s, x + 30, y - 70 + p, 8, 8, bl); e_disque(s, x + 34, y - 72 + p, 7, 7, ci);
        static const s8 MA[6][3] = { { -46, 17, 34 }, { -31, 14, 48 }, { -18, 16, 38 }, { -1, 15, 54 }, { 15, 16, 36 }, { 32, 14, 44 } }; static const u16 MC[6] = { COUL(214, 140, 110), COUL(236, 206, 150), COUL(170, 120, 150), COUL(226, 170, 120), COUL(150, 170, 140), COUL(210, 120, 100) };
        for (int k = 0; k < 6; k++) { int X = x + MA[k][0], w = MA[k][1], h = MA[k][2], Y = y - 12 - h + p; e_rect(s, X, Y, w, h, MC[k]); for (int j = 0; j < 9; j++) e_rect(s, X - 1 + j * w / 18, Y - j, w + 2 - 2 * (j * w / 18), 1, c2); for (int j = 0; j < h / 13 - 1; j++) for (int u = 0; u < 2; u++) e_rect(s, X + 2 + u * 7, Y + 5 + j * 11, 4, 6, (k * 3 + j + u + horloge / 30) % 5 ? jo : no); }
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 22, y - 52 + p, 11, 10, bl); e_disque(s, x + q * 22 - 3, y - 50 + p, 4, 5, no); for (int k = 0; k < 16; k++) e_rect(s, x + q * (12 + k), y - 66 + p + k / 3, 2, 3, no); }
        e_rect(s, x - 40, y - 22 - g + p, 80, 14 + 2 * g, no); for (int k = 0; k < 11; k++) for (int j = 0; j < 9; j++) { int w = 7 - j * 7 / 9; e_rect(s, x - 36 + k * 7 - w / 2, y - 22 - g + j + p, w + 1, 1, bl); e_rect(s, x - 33 + k * 7 - w / 2, y - 9 + g - j + p, w + 1, 1, bl); }
        e_rect(s, x - 52, y - 90 + p, 104, 4, COUL(170, 126, 86)); for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 16; k++) e_rect(s, x + q * 40, y - 106 + k + p, 1, 1, bl);
        break;
    }
    case 129: { // le rideau qui ne tombe pas : deux masques, l'un rit, l'autre pleure, et c'est la même bouche
        x -= 18; int p = (sinLerp((horloge * 130) & 32767) * 4) >> 12; u16 ro = c1, rs = COUL(120, 18, 38), rc = COUL(224, 70, 84), or_ = c2, no = COUL(20, 12, 24), bl = COUL(250, 246, 238);
        e_rect(s, x - 58, y - 100, 118, 5, COUL(130, 90, 50)); for (int q = -1; q <= 1; q += 2) e_disque(s, x + q * 59, y - 98, 5, 5, or_);
        for (int k = 0; k < 57; k++) {                                                                                                                                // les plis
            int X = x - 57 + k * 2, on = (sinLerp((k * 2300 + horloge * 240) & 32767) * 3) >> 12, b = y + 18 + ((sinLerp((k * 1150 + horloge * 300) & 32767) * 5) >> 12), v = k % 8; u16 c = v < 2 ? rs : v == 4 ? rc : ro;
            int d = abs(k - 28), ou = d < 11 ? 20 - d * d / 7 + p : 0;                                                                                                // la bouche, au milieu
            e_rect(s, X + on / 2, y - 95, 2, 65 - (ou > 0 ? ou / 2 : 0), c); if (ou > 0) { e_rect(s, X, y - 30 - ou / 2, 2, ou + 8, no); if (k % 3 == 0) { e_rect(s, X, y - 30 - ou / 2, 2, 5, bl); e_rect(s, X, y - 27 + ou / 2, 2, 5, bl); } }
            e_rect(s, X + on, y - 30 + (ou > 0 ? ou / 2 + 7 : 0), 2, b - y + 30 - (ou > 0 ? ou / 2 + 7 : 0), c); e_rect(s, X + on, b - 3, 2, 5, or_);
        }
        for (int k = 0; k < 6; k++) for (int j = -9; j <= 9; j++) e_rect(s, x - 48 + k * 19 + j, y - 95 + 8 - j * j / 11, 1, 4, or_);
        for (int q = -1; q <= 1; q += 2) {                                                                                                                            // les masques
            int X = x + q * 27, Y = y - 66 + q * p; u16 m = q < 0 ? bl : COUL(206, 214, 236); e_disque(s, X, Y, 16, 18, or_); e_disque(s, X, Y, 14, 16, m);
            for (int e = -1; e <= 1; e += 2) { e_disque(s, X + e * 6, Y - 4, 4, 3, no); e_rect(s, X + e * 6 - 1, Y - 5, 2, 2, COUL(255, 80, 80)); } for (int j = -7; j <= 7; j++) e_rect(s, X + j, Y + 7 - q * (6 - j * j / 8) / 2 * -1, 1, 3, no);
            if (q > 0) for (int k = 0; k < 3; k++) e_disque(s, X - 6, Y + 1 + (k * 7 + horloge / 4) % 20, 2, 3, COUL(90, 150, 230));
        }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 18; k++) e_rect(s, x + q * (58 + k / 3), y - 40 + k * 2 + q * p, 4, 3, or_);                              // les embrasses
        break;
    }
    case 130: { // v0.65 : un lièvre qu'on a commencé à effacer
        int b = abs((sinLerp((horloge * 420 + i * 9000) & 32767) * 9) >> 12); u16 om = c2, no = COUL(48, 52, 76), ro = COUL(240, 170, 180); y -= b;
        for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 24; k++) { int X = x - 6 + q * (4 + k / 5), Y = y - 26 - k; e_rect(s, X - 3, Y, 6, 1, c1); if (k > 3 && k < 19) e_rect(s, X - 1, Y, 3, 1, ro); if (k > 20) e_rect(s, X - 3, Y, 6, 1, no); } }
        e_disque(s, x + 6, y + 4, 19, 15, c1); e_disque(s, x + 8, y + 9, 15, 9, om); e_disque(s, x + 6, y + 2, 16, 11, c1); e_disque(s, x + 25, y + 2, 6, 6, COUL(255, 255, 255));
        e_disque(s, x - 6, y - 17, 13, 12, c1); e_disque(s, x + 13, y + 14, 9, 6, c1); e_rect(s, x - 11, y + 13, 6, 9, c1); e_rect(s, x - 2, y + 14, 6, 8, om);
        for (int q = -1; q <= 1; q += 2) e_disque(s, x - 7 + q * 5, y - 19, 3, 4, no); e_disque(s, x - 9, y - 13, 2, 1, ro); e_rect(s, x - 11, y - 10, 5, 3, COUL(255, 255, 255)); e_rect(s, x - 9, y - 10, 1, 3, no);
        for (int k = 0; k < 13; k++) { int d = (k * 7 + horloge / 4) % 22; e_rect(s, x + 20 + d, y - 4 + (k * 5) % 19 - d / 3, 3, 3, k % 2 ? c1 : om); }                       // il part en poussière, par derrière
        break;
    }
    case 131: { // un flocon ; il n'y en a pas deux pareils, et celui-là a des dents
        int o = (sinLerp((horloge * 200 + i * 7000) & 32767) * 5) >> 12, a0 = horloge * 70 + i * 3000; u16 bl = c2, no = COUL(40, 52, 96), cl = COUL(222, 240, 255);
        for (int k = 0; k < 6; k++) {
            int a = a0 + k * 5461, cx_ = sinLerp((a + 8192) & 32767), sy_ = sinLerp(a & 32767);
            for (int r = 8; r < 33; r++) e_rect(s, x + ((cx_ * r) >> 12) - 1, y - 14 + o + ((sy_ * r) >> 12) - 1, 3, 3, r > 27 ? bl : c1);
            for (int z = 0; z < 2; z++) for (int q = -1; q <= 1; q += 2) { int b = a + q * 5461, r0 = 16 + z * 9; for (int r = 0; r < 9 - z * 2; r++) e_rect(s, x + ((cx_ * r0) >> 12) + ((sinLerp((b + 8192) & 32767) * r) >> 12) - 1, y - 14 + o + ((sy_ * r0) >> 12) + ((sinLerp(b & 32767) * r) >> 12) - 1, 2, 2, cl); }
        }
        e_disque(s, x, y - 14 + o, 13, 13, c1); e_disque(s, x - 1, y - 15 + o, 11, 11, cl); for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 5, y - 18 + o, 3, 4, no); e_rect(s, x + q * 5, y - 20 + o, 1, 2, bl); }
        e_rect(s, x - 7, y - 11 + o, 14, 6, no); for (int k = 0; k < 4; k++) { e_rect(s, x - 6 + k * 4, y - 11 + o, 2, 3, bl); e_rect(s, x - 4 + k * 4, y - 8 + o, 2, 3, bl); }
        break;
    }
    case 132: { // une souche ; les cernes tournent, et ils ne comptent plus les années
        int g = 3 + ((sinLerp((horloge * 260 + i * 6000) & 32767) * 3) >> 12); u16 no = c2, om = COUL(190, 192, 196), cr = COUL(240, 224, 190), br = COUL(196, 160, 118);
        for (int k = -2; k <= 2; k++) for (int j = 0; j < 14; j++) e_disque(s, x + k * (9 + j / 2), y + 10 + j, 5 - j / 4, 3, j > 10 ? om : c1);
        e_rect(s, x - 22, y - 22, 44, 36, c1); e_rect(s, x + 13, y - 22, 9, 36, om); for (int k = 0; k < 8; k++) e_rect(s, x - 21 + (k * 13) % 34, y - 17 + k * 4, 5 + k % 3 * 2, 2, no);
        e_disque(s, x, y - 22, 22, 9, cr); for (int k = 0; k < 3; k++) { int r = 18 - k * 5; for (int a = 0; a < 40; a++) { int u = a * 819 + horloge * (k % 2 ? 90 : -70); if (a % 10 < 8) e_rect(s, x + ((sinLerp((u + 8192) & 32767) * r) >> 12), y - 22 + ((sinLerp(u & 32767) * r * 2 / 5) >> 12), 1, 1, br); } } e_disque(s, x, y - 22, 3, 2, COUL(255, 255, 255));
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 9, y - 5, 5, 5, no); e_disque(s, x + q * 9, y - 5, 2, 2, COUL(255, 255, 255)); for (int k = 0; k < 9; k++) e_rect(s, x + q * (5 + k), y - 13 + k / 3, 2, 2, no); }
        e_disque(s, x, y + 7, 10, g + 2, no); for (int k = 0; k < 5; k++) e_rect(s, x - 8 + k * 4, y + 6 - g + (k & 1), 2, 3, c1);
        e_rect(s, x - 27, y - 8, 7, 3, no); e_rect(s, x - 31, y - 14, 3, 8, no); e_disque(s, x - 30, y - 16, 4, 3, COUL(210, 60, 70));                                  // une branche, trois baies
        break;
    }
    case 133: { // le bonhomme sans hiver : une carotte, une écharpe, et beaucoup trop de bouche
        x -= 14; y += 26; int p = (sinLerp((horloge * 160) & 32767) * 4) >> 12, g = 10 + ((sinLerp((horloge * 270) & 32767) * 5) >> 12); u16 om = COUL(190, 206, 232), no = COUL(34, 36, 56), bo = COUL(110, 78, 58), or_ = COUL(246, 140, 50), rs = COUL(150, 34, 44);
        for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 38; k++) e_rect(s, x + q * (30 + k), y - 38 - k / 2 + q * p, 4, 4, bo); for (int z = -1; z <= 1; z++) for (int k = 0; k < 11; k++) e_rect(s, x + q * (66 + k * (z ? 2 : 3) / 3), y - 56 - k / 2 + z * k * 2 / 3 + q * p, 3, 2, bo); }
        e_disque(s, x, y - 2, 45, 28, om); e_disque(s, x - 3, y - 6, 42, 26, c1); e_disque(s, x, y - 40, 34, 27, om); e_disque(s, x - 3, y - 43, 31, 24, c1);
        for (int k = 0; k < 3; k++) e_disque(s, x - 2 + p / 3, y - 26 + k * 11, 4, 4, no);
        e_disque(s, x + p, y - 78, 28, 25, om); e_disque(s, x - 2 + p, y - 80, 26, 23, c1);
        e_rect(s, x - 27 + p / 2, y - 61, 54, 9, c2); e_rect(s, x - 27 + p / 2, y - 54, 54, 2, rs); for (int j = 0; j < 28; j++) e_rect(s, x + 12 + p / 2 + ((sinLerp((j * 900 + horloge * 260) & 32767) * 3) >> 12), y - 54 + j, 11, 1, j % 8 < 4 ? c2 : COUL(246, 238, 230));
        e_disque(s, x - 2 + p, y - 70, 21, g, no); for (int k = 0; k < 8; k++) { int d = (2 * k - 7) * (2 * k - 7) / 9; for (int j = 0; j < 6; j++) { e_rect(s, x - 20 + k * 5 + p + j / 3, y - 69 - g + d + j, 4 - j / 2, 1, COUL(200, 230, 250)); e_rect(s, x - 18 + k * 5 + p + j / 3, y - 71 + g - d - j, 4 - j / 2, 1, COUL(200, 230, 250)); } }
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x - 2 + q * 10 + p, y - 88, 5, 6, no); e_disque(s, x - 3 + q * 10 + p, y - 89, 2, 2, COUL(255, 255, 255)); for (int k = 0; k < 10; k++) e_rect(s, x - 2 + q * (6 + k) + p, y - 98 + k / 3, 2, 2, bo); }
        for (int k = 0; k < 24; k++) { int h = 8 - k / 3; e_rect(s, x - 4 - k + p, y - 82 - h / 2 + k / 6, 1, h, k % 6 == 0 ? COUL(200, 100, 30) : or_); }
        e_disque(s, x + p, y - 101, 24, 4, no); e_rect(s, x - 13 + p, y - 112, 27, 11, no); e_rect(s, x - 13 + p, y - 105, 27, 3, c2);
        break;
    }
    case 134: { // le grand harfang : des ailes, des plumes, et là où il devrait y avoir un visage, rien
        x -= 18; int v = (sinLerp((horloge * 190) & 32767) * 14) >> 12, o = (sinLerp((horloge * 130) & 32767) * 4) >> 12; u16 om = c2, no = COUL(52, 60, 92), cl = COUL(214, 224, 244), pl = COUL(255, 255, 255); y += o + 18;
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 50; k++) {                                                                                                // les ailes
            int m_ = k < 24 ? k * v / 24 : v - (k - 24) * v / 40, h = 44 - k / 3 + (k % 9 < 2 ? -5 : 0) - (k > 40 ? (k - 40) * 2 : 0), X = x + q * (22 + k), Y = y - 62 - m_ - (k < 30 ? k / 2 : 15 - (k - 30) / 2);
            e_rect(s, X - 1, Y, 2, h, k % 9 < 2 ? om : c1); e_rect(s, X - 1, Y, 2, 4, cl); if ((k * 5) % 13 < 4) e_rect(s, X - 1, Y + 10 + (k * 7) % 18, 2, 3, no); if (k % 9 == 4) e_rect(s, X - 1, Y + h - 3, 2, 5, no);
        }
        e_disque(s, x, y - 22, 31, 40, om); e_disque(s, x - 2, y - 24, 28, 37, c1); for (int r = 0; r < 6; r++) for (int k = -3; k <= 3; k++) { int X = x - 2 + k * 8 + (r & 1) * 4, Y = y - 40 + r * 9; if (abs(k) * 4 + r * 2 < 17) { e_rect(s, X - 2, Y, 5, 2, om); e_rect(s, X - 1, Y + 2, 3, 1, no); } }
        for (int q = -1; q <= 1; q += 2) for (int k = -1; k <= 1; k++) { e_disque(s, x + q * 13 + k * 6, y + 18, 3, 5, cl); e_rect(s, x + q * 13 + k * 6 - 1, y + 21, 3, 6, no); }
        e_disque(s, x, y - 68, 32, 28, om); e_disque(s, x - 1, y - 69, 30, 26, c1); for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 12; k++) e_rect(s, x + q * (17 + k / 3) - 2, y - 88 - k, 5 - k / 3, 1, k > 7 ? no : c1);
        for (int k = 0; k < 44; k++) { int a = k * 745; e_rect(s, x - 1 + ((sinLerp((a + 8192) & 32767) * 24) >> 12), y - 68 + ((sinLerp(a & 32767) * 20) >> 12), 2, 2, k % 2 ? no : om); }                          // un rond parfait
        e_disque(s, x - 1, y - 68, 22, 18, pl); e_disque(s, x - 1, y - 68, 18, 14, cl); e_disque(s, x - 1, y - 68, 14 + o / 2, 10 + o / 2, pl);
        for (int k = 0; k < 14; k++) { int d = (horloge / 3 + k * 9) % 60; e_disque(s, x - 60 + (k * 37) % 122, y - 40 + d, 2, 3, k % 2 ? pl : cl); }
        break;
    }
    case 135: { // v0.66 : un crabe ; il attend la mer, et il est de très mauvaise humeur
        int a = (sinLerp((horloge * 420 + i * 9000) & 32767) * 5) >> 12, b = (sinLerp((horloge * 300 + i * 5000) & 32767) * 4) >> 12; u16 fo = COUL(150, 52, 46), no = COUL(30, 22, 34), bl = COUL(255, 255, 255);
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 3; k++) for (int j = 0; j < 14; j++) e_rect(s, x + q * (16 + k * 2 + j) - 1, y + 4 + k * 5 + (j < 7 ? -j / 2 : (j - 7) - 3) + (k + (q > 0)) % 2 * a / 3, 3, 3, k % 2 ? fo : c1);
        for (int q = -1; q <= 1; q += 2) { int Y = y - 18 + q * b; for (int j = 0; j < 12; j++) e_disque(s, x + q * (18 + j), y - 2 - j + q * b / 2, 4, 4, c1); e_disque(s, x + q * 34, Y - 6, 11, 9, c1); e_disque(s, x + q * 34, Y - 4, 9, 7, fo); e_disque(s, x + q * 33, Y - 8, 9, 7, c1); e_rect(s, x + q * 34 - 8, Y - 13 - abs(a) / 2, 16, 4 + abs(a) / 2, no); for (int k = 0; k < 3; k++) e_rect(s, x + q * 34 - 6 + k * 5, Y - 11, 2, 3, c2); }
        e_disque(s, x, y + 2, 24, 14, fo); e_disque(s, x, y, 23, 13, c1); e_disque(s, x - 6, y - 5, 9, 3, COUL(250, 160, 130)); for (int k = 0; k < 5; k++) e_disque(s, x - 13 + k * 6, y + 3 + (k & 1) * 3, 2, 1, fo);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 7 - 1, y - 20, 3, 10, c1); e_disque(s, x + q * 7, y - 22, 5, 5, bl); e_disque(s, x + q * 7 + a / 3, y - 21, 2, 3, no); for (int k = 0; k < 7; k++) e_rect(s, x + q * (3 + k), y - 29 + k / 2, 2, 2, no); }
        for (int k = -5; k <= 5; k++) e_rect(s, x + k, y + 8 - (25 - k * k) / 10, 1, 2, no);
        break;
    }
    case 136: { // un filet : il n'a plus de poisson, alors il prend ce qui passe
        int o = (sinLerp((horloge * 180 + i * 7000) & 32767) * 5) >> 12; u16 no = COUL(26, 34, 44), li = c2, ro = COUL(220, 80, 70);
        for (int j = 0; j < 60; j++) { int w = j < 14 ? 6 + j * 2 : 33 - (j - 14) / 5 + ((sinLerp((j * 1500 + horloge * 260) & 32767) * 2) >> 12); for (int k = -w; k <= w; k++) if (((k + j + 200) % 9 < 2) || ((k - j + 200) % 9 < 2) || abs(k) > w - 2) e_rect(s, x + k, y - 44 + j + o, 1, 1, abs(k) > w - 2 ? COUL(60, 92, 86) : c1); }
        for (int k = 0; k < 5; k++) e_disque(s, x - 28 + k * 14, y - 31 + o - (k == 2 ? 8 : k % 4 ? 3 : -2), 5, 4, k % 2 ? ro : li);
        e_disque(s, x, y - 13 + o, 19, 13, no); for (int k = 0; k < 6; k++) { e_rect(s, x - 15 + k * 6, y - 24 + o + abs(2 * k - 5), 2, 6, COUL(240, 244, 236)); e_rect(s, x - 13 + k * 6, y - 8 + o - abs(2 * k - 5), 2, 6, COUL(240, 244, 236)); }
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 10, y - 31 + o, 5, 5, li); e_disque(s, x + q * 10, y - 31 + o, 3, 3, COUL(255, 246, 200)); e_rect(s, x + q * 10 - 1, y - 33 + o, 2, 5, no); }
        for (int k = 0; k < 4; k++) e_disque(s, x - 24 + k * 16, y + 17 + o + (k & 1) * 2, 3, 3, COUL(120, 124, 136));
        break;
    }
    case 137: { // une bouteille ; dedans, le message a été mangé
        int o = (sinLerp((horloge * 230 + i * 8000) & 32767) * 5) >> 12, t_ = (sinLerp((horloge * 170 + i * 8000) & 32767) * 6) >> 12; u16 fo = COUL(54, 120, 96), cl = COUL(200, 244, 220), no = COUL(24, 40, 44), li = COUL(184, 130, 84);
        #define BT(j) (t_ * (24 - (j)) / 40)
        for (int j = -32; j < 22; j++) { int w = j < -16 ? 6 : j < -6 ? 6 + (j + 16) * 13 / 10 : j > 18 ? 17 : 19; e_rect(s, x - w + BT(j), y - 10 + j + o, 2 * w, 1, fo); e_rect(s, x - w + 2 + BT(j), y - 10 + j + o, 2 * w - 4, 1, c1); if (w > 8) e_rect(s, x - w + 5 + BT(j), y - 10 + j + o, 3, 1, cl); }
        e_rect(s, x - 8 + BT(-32), y - 45 + o, 16, 5, fo); e_rect(s, x - 5 + BT(-38), y - 53 + o, 10, 9, li); e_rect(s, x - 5 + BT(-38), y - 53 + o, 10, 2, COUL(220, 170, 120));
        e_disque(s, x + t_ / 3, y - 2 + o, 13, 10, no); for (int k = 0; k < 12; k++) { int d = (horloge / 3 + k * 5) % 11, a = k * 2730 + horloge * 90; e_rect(s, x + t_ / 3 + ((sinLerp((a + 8192) & 32767) * d) >> 12), y - 2 + o + ((sinLerp(a & 32767) * d * 3 / 4) >> 12), 2, 2, c2); }
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + t_ / 3 + q * 5, y - 5 + o, 3, 4, c2); e_rect(s, x + t_ / 3 + q * 5, y - 5 + o, 1, 3, no); } for (int k = -4; k <= 4; k++) e_rect(s, x + t_ / 3 + k, y + 3 + o + k * k / 6, 1, 2, c2);
        #undef BT
        break;
    }
    case 138: { // le bernard sans coquille : il en a mis plein d'autres, et aucune ne va
        x -= 16; y += 10; int a = (sinLerp((horloge * 200) & 32767) * 5) >> 12, g = 5 + ((sinLerp((horloge * 310) & 32767) * 4) >> 12); u16 fo = COUL(168, 70, 56), no = COUL(34, 24, 38), bl = COUL(255, 255, 250);
        static const s8 CO[7][3] = { { 40, -8, 15 }, { 52, -22, 12 }, { 34, -34, 17 }, { 56, -42, 13 }, { 42, -58, 13 }, { 24, -56, 11 }, { 60, 2, 10 } }; static const u16 CC[7] = { COUL(240, 200, 170), COUL(170, 200, 230), COUL(250, 236, 210), COUL(210, 160, 200), COUL(190, 220, 180), COUL(250, 180, 150), COUL(200, 190, 220) };
        for (int k = 0; k < 4; k++) for (int j = 0; j < 26; j++) e_rect(s, x - 26 + k * 15 + (j < 13 ? -j / 2 : -6 + (j - 13) / 3) + ((k & 1) ? a : -a) / 2, y - 2 + j, 5, 1, j % 9 > 6 ? fo : c1);
        for (int k = 0; k < 7; k++) { int X = x + CO[k][0], Y = y + CO[k][1] + ((k & 1) ? a : -a) / 3, r = CO[k][2]; e_disque(s, X, Y, r, r - 2, no); e_disque(s, X, Y, r - 1, r - 3, CC[k]); for (int j = 0; j < 40; j++) { int u = j * 1900, d = r - 3 - j * (r - 3) / 40; e_rect(s, X + ((sinLerp((u + 8192) & 32767) * d) >> 12), Y + ((sinLerp(u & 32767) * d) >> 12), 2, 2, fo); } }
        e_disque(s, x + 8, y - 14, 34, 24, fo); e_disque(s, x + 5, y - 17, 32, 23, c1); e_disque(s, x - 18, y - 24, 23, 20, fo); e_disque(s, x - 20, y - 27, 21, 18, c1); for (int k = 0; k < 6; k++) e_disque(s, x + 2 + k * 6, y - 26 + (k * 7) % 17, 2, 2, c2);
        for (int j = 0; j < 20; j++) e_disque(s, x - 32 - j, y - 14 - j / 2, 7, 6, c1); e_disque(s, x - 58, y - 32 + a, 19, 14, fo); e_disque(s, x - 59, y - 34 + a, 17, 12, c1); for (int j = 0; j < 9; j++) e_rect(s, x - 78 + j, y - 34 + a - j / 2, 12, 2 + j / 2, no); for (int k = 0; k < 4; k++) e_rect(s, x - 74 + k * 5, y - 38 + a + k / 2, 3, 5, bl);
        for (int q = 0; q < 2; q++) { int X = x - 28 + q * 17; for (int j = 0; j < 22; j++) e_rect(s, X - 2 + ((sinLerp((j * 900 + horloge * 200) & 32767) * 2) >> 12), y - 42 - j, 4, 1, c1); e_disque(s, X, y - 68, 9, 9, bl); e_disque(s, X - 2, y - 67, 4, 5, no); for (int k = 0; k < 13; k++) e_rect(s, X - 6 + k, y - 80 + (q ? k / 3 : 4 - k / 3), 2, 3, no); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 34; k++) e_rect(s, x - 26 - k, y - 40 - k * (q > 0 ? 9 : 4) / 10 + ((sinLerp((k * 700 + horloge * 240) & 32767) * 3) >> 12), 2, 1, fo);
        e_disque(s, x - 24, y - 17, 13, g + 2, no); for (int k = 0; k < 5; k++) { e_rect(s, x - 34 + k * 5, y - 19 - g + abs(k - 2), 3, 4, bl); e_rect(s, x - 32 + k * 5, y - 18 + g - abs(k - 2), 3, 4, bl); }
        break;
    }
    case 139: { // l'épave qui marche : des rames pour jambes, deux hublots pour les yeux, une dame de bois qui claque des dents
        x -= 18; y += 8; int a = (sinLerp((horloge * 210) & 32767) * 6) >> 12, o = abs(a) / 2, g = 6 + ((sinLerp((horloge * 290) & 32767) * 4) >> 12); u16 fo = COUL(82, 56, 46), cl = COUL(170, 126, 92), no = COUL(22, 20, 32), bl = COUL(250, 246, 236), al = COUL(80, 140, 96);
        for (int k = 0; k < 5; k++) for (int j = 0; j < 36; j++) e_rect(s, x - 34 + k * 17 + ((k & 1) ? a : -a) * j / 36, y - 12 + j, j > 27 ? 8 : 4, 1, j > 27 ? cl : fo);
        for (int j = 0; j < 62; j++) { int X = x + 14 + j / 9; e_rect(s, X, y - 106 + j - o, 5, 1, fo); } e_rect(s, x - 8, y - 92 - o, 48, 4, fo); for (int j = 0; j < 34; j++) { int w = 40 - (j * 7) % 13 - j / 3; e_rect(s, x - 4 + ((sinLerp((j * 800 + horloge * 220) & 32767) * 3) >> 12), y - 88 + j - o, w, 1, j % 11 < 5 ? COUL(206, 210, 216) : COUL(176, 182, 196)); }
        for (int j = 0; j < 44; j++) { int w = 56 - j * j / 74; e_rect(s, x - w + 4, y - 54 + j - o, 2 * w, 1, j % 9 > 6 ? fo : c1); } e_rect(s, x - 56, y - 57 - o, 116, 5, cl); e_rect(s, x - 56, y - 52 - o, 116, 2, fo);
        e_disque(s, x + 30, y - 24 - o, 12, 8, no); for (int k = 0; k < 6; k++) { int d = (horloge / 3 + k * 6) % 16; e_rect(s, x + 26 + k * 3, y - 26 - o + d / 3, 2, 2, bl); } for (int k = 0; k < 4; k++) for (int j = 0; j < 18 + k * 3; j++) e_rect(s, x - 48 + k * 27 + ((sinLerp((j * 1500 + horloge * 260 + k * 5000) & 32767) * 2) >> 12), y - 50 + j - o, 3, 1, al);
        for (int q = 0; q < 2; q++) { int X = x - 34 + q * 25; e_disque(s, X, y - 38 - o, 11, 11, COUL(214, 170, 90)); e_disque(s, X, y - 38 - o, 8, 8, c2); e_disque(s, X - 2, y - 37 - o, 3, 5, no); for (int k = 0; k < 15; k++) e_rect(s, X - 8 + k, y - 52 - o + (q ? k / 4 : 4 - k / 4), 2, 3, no); }
        e_disque(s, x - 24, y - 18 - o, 21, g, no); for (int k = 0; k < 7; k++) { int d = (k - 3) * (k - 3) / 3; e_rect(s, x - 41 + k * 6, y - 18 - g + d - o, 3, 6, cl); e_rect(s, x - 38 + k * 6, y - 23 + g - d - o, 3, 6, cl); }
        e_disque(s, x - 62, y - 58 - o + a / 3, 8, 9, cl); e_rect(s, x - 68, y - 50 - o, 12, 15, cl); for (int k = 0; k < 14; k++) e_rect(s, x - 56 + k / 3, y - 64 + k - o, 5, 1, fo); e_disque(s, x - 65, y - 60 - o + a / 3, 2, 2, no); e_rect(s, x - 70, y - 54 - o + a / 3, 7, 2 + g / 3, no);
        break;
    }
    case 140: { // la vague qui ne retombe pas : tout ce que le trou avait mangé, debout, et personne dedans
        x -= 18; y += 12; int p = (sinLerp((horloge * 120) & 32767) * 5) >> 12; u16 ec = COUL(255, 255, 255), f1 = c2, f2 = COUL(84, 136, 206), f3 = COUL(176, 212, 246), no = COUL(24, 34, 74);
        for (int j = 0; j < 116; j++) {                                                                                                                              // elle se dresse, et elle se penche
            int h = 116 - j, av = h > 60 ? (h - 60) * (h - 60) / 62 : 0, g_ = x - 24 - av + j / 5 + ((sinLerp((j * 700 + horloge * 210) & 32767) * 2) >> 12) + (h > 60 ? p * (h - 60) / 60 : 0), d_ = x + 40 + j / 5 - (h > 80 ? (h - 80) * (h - 80) / 26 : 0);
            if (d_ <= g_) continue;
            e_rect(s, g_, y - 94 + j, d_ - g_, 1, f2); e_rect(s, g_, y - 94 + j, (d_ - g_) * 2 / 3, 1, f1); e_rect(s, g_, y - 94 + j, (d_ - g_) / 3, 1, f3); e_rect(s, g_, y - 94 + j, 5 + (j * 5) % 4, 1, ec);
            if (j % 13 < 2) for (int k = 0; k < 5; k++) e_rect(s, g_ + 12 + (k * 23 + j * 3 + horloge / 5) % (d_ - g_ - 8 > 0 ? d_ - g_ - 8 : 1), y - 94 + j, 7, 1, c1);
        }
        for (int k = 0; k < 15; k++) { int X = x - 74 + k * 6 + p, Y = y - 88 + (k < 5 ? (5 - k) * (5 - k) : 0) + ((sinLerp((k * 5000 + horloge * 260) & 32767) * 3) >> 12); e_disque(s, X, Y, 7, 6, ec); } for (int k = 0; k < 8; k++) { int d = (horloge / 3 + k * 9) % 44; e_disque(s, x - 78 + k * 5 + p, y - 74 + d, 2, 3, k % 2 ? ec : f3); }
        for (int k = 0; k < 16; k++) e_disque(s, x - 44 + k * 7, y + 21 + ((sinLerp((k * 6000 + horloge * 220) & 32767) * 2) >> 12), 7, 5, k % 3 ? ec : f3);
        { int X = x + 16, Y = y - 46 + p / 2; e_disque(s, X, Y, 14, 16, COUL(250, 200, 70)); for (int q = -1; q <= 1; q += 2) e_disque(s, X + q * 5, Y - 3, 3, 4, no); for (int k = -6; k <= 6; k++) e_rect(s, X + k, Y + 8 - k * k / 9, 1, 2, no); }                                           // le masque de la fête
        { int X = x + 44, Y = y - 16 - p / 2; for (int j = 0; j < 30; j++) e_rect(s, X - 5 - j / 10, Y - 14 + j, 10 + j / 5, 1, (j / 7) % 2 ? COUL(220, 60, 60) : ec); e_disque(s, X, Y - 18, 8, 6, COUL(255, 236, 150)); }                                                              // le phare du port
        for (int k = 0; k < 22; k++) e_rect(s, x - 8 + k, y - 12, 1, 24 + ((sinLerp((k * 3000 + horloge * 240) & 32767) * 2) >> 12), k % 6 < 2 ? COUL(130, 20, 40) : COUL(196, 40, 60)); e_rect(s, x - 8, y - 13, 22, 3, COUL(240, 196, 90));                                                  // le rideau
        for (int k = 0; k < 4; k++) { int X = x + 26 + k * 7, Y = y - 70 + k * 6 - p / 2; e_disque(s, X, Y, 7, 3, ec); e_rect(s, X - 4, Y, 8, 1, f2); }                       // les plumes
        for (int q = 0; q < 2; q++) { int X = x - 26 + q * 24, Y = y - 58 + p / 2; e_disque(s, X, Y, 9, 11, ec); e_disque(s, X - 1, Y + 1, 5, 7, no); e_disque(s, X - 2, Y - 1, 2, 2, ec); }
        e_disque(s, x - 18, y - 34 + p / 2, 13, 7 + abs(p), no); e_disque(s, x - 18, y - 33 + p / 2, 8, 3 + abs(p) / 2, ec);
        break;
    }
    case 106: { // v0.61 : un dossier qui n'a pas mangé depuis l'affaire de la Limace
        int g = 5 + ((sinLerp((horloge * 700 + i * 8000) & 32767) * 5) >> 12); u16 so = COUL(92, 66, 40), pa = COUL(250, 246, 230), om = COUL(178, 148, 98);
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 10; k++) e_rect(s, x + q * (8 + k / 2) - 2, y + 10 + k, 5, 2, so);
        e_rect(s, x - 24, y - 6, 48, 18, c1); e_rect(s, x - 24, y - 6, 48, 3, om); e_rect(s, x - 24, y - 7 - g, 48, g + 1, COUL(70, 20, 30));
        for (int k = 0; k < 7; k++) { e_rect(s, x - 22 + k * 7, y - 9, 4, 4, pa); e_rect(s, x - 19 + k * 6, y - 7 - g, 4, 4, pa); }
        for (int j = 0; j < 20; j++) e_rect(s, x - 24 + (j < 4 ? 4 - j : 0), y - 27 - g + j, 48 - (j < 4 ? 2 * (4 - j) : 0), 1, c1); e_rect(s, x - 14, y - 31 - g, 18, 5, c1); e_rect(s, x - 24, y - 9 - g, 48, 2, om);
        for (int k = 0; k < 5; k++) e_rect(s, x - 20 + k * 9, y - 30 - g - (k * 5) % 6, 7, 6, pa);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 9, y - 18 - g, 5, 5, pa); e_disque(s, x + q * 8, y - 17 - g, 2, 3, so); } e_rect(s, x - 3, y - 14, 6, 34, c2); e_disque(s, x, y + 4, 5, 5, c2);
        break;
    }
    case 107: { // une robe d'avocat, sans avocat
        int o = (sinLerp((horloge * 380 + i * 9000) & 32767) * 3) >> 12; u16 cl = COUL(78, 72, 104), ro = COUL(170, 40, 56);
        for (int j = 0; j < 52; j++) { int w = 9 + j / 3, d = (sinLerp((j * 800 + horloge * 500 + i * 5000) & 32767) * j / 11) >> 12; e_rect(s, x - w + d, y - 32 + j + o, 2 * w, 1, c1); if (j > 8) { e_rect(s, x - w / 2 + d, y - 32 + j + o, 1, 1, cl); e_rect(s, x + w / 3 + d, y - 32 + j + o, 2, 1, cl); } }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 22; k++) { int h = (q > 0 ? -k * 2 / 3 : k / 3) + ((sinLerp((horloge * 420 + (q > 0) * 9000) & 32767) * k / 6) >> 12); e_rect(s, x + q * (9 + k) - 2, y - 28 + h + o, 4, 9 + k / 4, k > 18 ? c2 : c1); }
        e_rect(s, x - 5, y - 33 + o, 4, 16, c2); e_rect(s, x + 1, y - 33 + o, 4, 16, c2); e_rect(s, x - 14, y - 34 + o, 28, 4, ro);
        for (int k = 0; k < 9; k++) e_disque(s, x + ((k % 3) - 1) * 8, y - 54 + (k / 3) * 7 + o, 6, 5, c2); e_disque(s, x, y - 44 + o, 7, 7, COUL(16, 14, 26));
        for (int q = -1; q <= 1; q += 2) e_disque(s, x + q * 3, y - 45 + o, 2, 3, COUL(255, 226, 130));
        break;
    }
    case 108: { // un maillet qui dit SILENCE en faisant beaucoup de bruit
        int b = abs((int)((sinLerp((horloge * 480 + i * 7000) & 32767) * 9) >> 12)), e_ = b < 2 ? 4 : 0; u16 so = COUL(74, 40, 26), cl = COUL(196, 132, 84);
        for (int k = 0; k < 34; k++) e_rect(s, x - 3 + k / 5, y - 10 + k - b, 6, 1, k % 9 == 8 ? so : cl);
        e_rect(s, x - 27, y - 40 - b + e_, 54, 30 - e_, c1); e_rect(s, x - 27, y - 40 - b + e_, 54, 4, cl); e_rect(s, x - 27, y - 14 - b, 54, 4, so);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 22 - 3, y - 42 - b + e_, 6, 34 - e_, c2); e_disque(s, x + q * 9, y - 29 - b + e_, 6, 6, COUL(255, 250, 236)); e_disque(s, x + q * 8, y - 28 - b + e_, 3, 3, so); for (int k = 0; k < 9; k++) e_rect(s, x + q * (4 + k), y - 38 - k / 3 - b + e_, 1, 3, so); }
        e_disque(s, x, y - 18 - b, 5, 4, COUL(70, 16, 24)); if (b < 2) for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 3; k++) e_rect(s, x + q * (24 + k * 5), y + 20 - k * 4, 4, 2, COUL(255, 240, 180));
        break;
    }
    case 109: { // un remous : du noir qui tourne, et qui ne sait pas pourquoi
        u16 vi = COUL(92, 52, 156);
        for (int j = 0; j < 46; j++) { int w = 6 + j / 2 - (j > 36 ? (j - 36) * 2 : 0), d = (sinLerp((j * 1100 + horloge * 900 + i * 7000) & 32767) * 6) >> 12; e_rect(s, x - w + d, y - 26 + j, 2 * w, 1, (j + horloge / 4) % 9 < 2 ? vi : c1); }
        for (int k = 0; k < 9; k++) { int a = k * 3640 + horloge * 520; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 27) >> 12), y + 2 + ((sinLerp(a & 32767) * 11) >> 12), 4, 3, k % 2 ? c1 : vi); }
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 7, y - 6, 5, 4, c2); e_disque(s, x + q * 7, y - 6, 2, 2, COUL(16, 6, 30)); }
        break;
    }
    case 110: { // un regard, tout seul, qui cherche quelqu'un à regarder
        int c = horloge % 110 < 6 ? 12 : 0, r = (sinLerp((horloge * 160 + i * 9000) & 32767) * 7) >> 12; u16 vi = COUL(130, 70, 220);
        for (int k = 0; k < 12; k++) { int a = k * 2730 + horloge * 70, l = 24 + (k * 5) % 7; for (int j = 14; j < l; j += 3) e_disque(s, x + ((sinLerp((a + 8192) & 32767) * j) >> 12), y - 8 + ((sinLerp(a & 32767) * j) >> 12), 3, 3, c1); }
        e_disque(s, x, y - 8, 21, 18, c1); e_disque(s, x, y - 8, 17, 14 - c, c2); if (!c) { e_disque(s, x + r, y - 8, 8, 9, vi); e_disque(s, x + r, y - 8, 4, 7, COUL(20, 8, 40)); e_disque(s, x + r - 3, y - 13, 2, 2, COUL(255, 255, 255)); }
        break;
    }
    case 111: { // la Grande Procédure : des kilomètres de papier, et des sceaux à la place des yeux
        x -= 6; u16 om = COUL(196, 178, 140), en = COUL(110, 96, 84); int v = e->rage && (horloge & 2) ? 2 : 0;
        for (int k = 0; k < 74; k++) { int a = k * 760 + horloge * 90, X = x + ((sinLerp(a & 32767) * (38 - k / 6)) >> 12), Y = y + 24 - k * 5 / 4; e_rect(s, X - 9, Y - 4, 18, 9, k % 2 ? c1 : om); if (k % 3 == 0) e_rect(s, X - 6, Y - 1, 11, 1, en); }
        e_rect(s, x - 24 + v, y - 78, 48, 34, c1); e_rect(s, x - 24 + v, y - 78, 48, 3, om); e_disque(s, x - 26 + v, y - 62, 6, 17, om); e_disque(s, x + 26 + v, y - 62, 6, 17, om);
        for (int k = 0; k < 4; k++) e_rect(s, x - 18 + v, y - 73 + k * 3, 36 - (k * 7) % 12, 1, en);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 10 + v, y - 58, 8, 7, c2); e_disque(s, x + q * 10 + v, y - 58, 5, 5, COUL(244, 90, 96)); e_disque(s, x + q * 9 + v, y - 57, 2, 3, COUL(70, 8, 20)); for (int k = 0; k < 12; k++) e_rect(s, x + q * (3 + k) + v, y - 67 - k / 3, 1, 3, en); }
        for (int k = 0; k < 8; k++) e_rect(s, x - 14 + k * 4 + v, y - 48 + (k % 2) * 2, 3, 3, en);
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 26; k++) { int d = (sinLerp((k * 900 + horloge * 320 + (q > 0) * 8000) & 32767) * k / 5) >> 12; e_rect(s, x + q * (26 + k) - 2, y - 34 + d, 4, 9, k % 2 ? c1 : om); if (k == 25) e_disque(s, x + q * 52, y - 30 + d, 6, 6, c2); }
        break;
    }
    case 112: { // la Grande Nuit : trois cents lampes soufflées, d'un coup
        x -= 6; u16 vi = COUL(80, 40, 140), cl = COUL(236, 220, 255); int o = (sinLerp((horloge * 170) & 32767) * 3) >> 12;
        for (int j = 0; j < 104; j++) { int w = (j < 30 ? 8 + j : 38 + (j - 30) / 9), d = (sinLerp((j * 620 + horloge * 240) & 32767) * (3 + j / 24)) >> 12; if (j > 92) w -= ((j + horloge / 6) % 5) * 3; e_rect(s, x - w + d, y - 78 + j + o, 2 * w, 1, (j % 17) < 2 ? vi : c1); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 28; k++) { int d = (sinLerp((k * 700 + horloge * 260 + (q > 0) * 11000) & 32767) * k / 5) >> 12; e_disque(s, x + q * (34 + k / 2), y - 34 + k + d / 2 + o, 7 - k / 7, 7 - k / 7, k % 8 == 7 ? vi : c1); }
        static const s8 Y_[9][3] = { { 0, -56, 9 }, { -16, -44, 6 }, { 17, -46, 6 }, { -26, -22, 5 }, { 25, -20, 5 }, { -9, -26, 7 }, { 11, -30, 5 }, { 0, -4, 6 }, { -20, 2, 4 } };
        for (int k = 0; k < 9; k++) { int f_ = (horloge + k * 23) % 130 < 7; e_disque(s, x + Y_[k][0], y + Y_[k][1] + o, Y_[k][2], f_ ? 1 : Y_[k][2] * 3 / 4, k == 0 ? c2 : cl); if (!f_) e_disque(s, x + Y_[k][0] - 1, y + Y_[k][1] + o, Y_[k][2] / 3, Y_[k][2] / 2, COUL(20, 6, 40)); }
        break;
    }
    case 113: case 114: { // Nox. Le même visage, la même silhouette ; et, à la fin, ce qu'il a derrière lui
        bool d_ = f == 114; x -= 6; int o = (sinLerp((horloge * (d_ ? 260 : 130)) & 32767) * (d_ ? 3 : 1)) >> 12, L = (sinLerp((horloge * 210) & 32767) * 5) >> 12;
        u16 pe = COUL(240, 226, 230), om = COUL(196, 178, 196), vi = COUL(120, 60, 210), ma = COUL(48, 40, 66), ch = COUL(176, 178, 206), ar = COUL(200, 204, 222);
        if (d_) {
            y -= 8;
            for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 44; k++) {                                    // les ailes
                int h = 52 - k / 2 - (k % 15 < 3 ? 0 : (k % 15) / 2), Y = y - 62 - k * 2 / 3 + (k > 30 ? (k - 30) * 2 : 0) + ((sinLerp((horloge * 300) & 32767) * k / 6) >> 12);
                e_rect(s, x + q * (10 + k) - 1, Y, 2, h, k % 15 == 0 ? COUL(70, 44, 110) : COUL(30, 16, 50)); e_rect(s, x + q * (10 + k) - 1, Y, 2, 4, COUL(84, 56, 128));
            }
            for (int k = 0; k < 34; k++) e_disque(s, x + 10 + k + (k > 24 ? (k - 24) / 2 : 0), y + 14 - ((k * k) / 40) + ((sinLerp((k * 700 + horloge * 260) & 32767) * k / 9) >> 12), k > 30 ? 4 : 2, k > 30 ? 4 : 2, COUL(44, 26, 70));
        }
        for (int j = 0; j < 58; j++) { int w = 13 + j / 6 + (j > 40 ? (j - 40) / 4 : 0), d = (sinLerp((j * 560 + horloge * 260) & 32767) * j / 18) >> 12; e_rect(s, x - w + d, y - 46 + j + o / 2, 2 * w, 1, c1); e_rect(s, x - w + d, y - 46 + j + o / 2, 1, 1, ma); if (j > 20) e_rect(s, x + d - 1, y - 46 + j + o / 2, 2, 1, ma); }      // le manteau
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 6 - 3, y + 12, 7, 12, COUL(18, 14, 24)); e_rect(s, x + q * 6 - 4, y + 22, 9, 4, COUL(10, 8, 14)); }
        for (int j = 0; j < 17; j++) e_rect(s, x - 5 + j / 4, y - 47 + j + o / 2, 10 - j / 2, 1, j < 8 ? pe : COUL(58, 48, 78));                                               // la chemise, un peu ouverte
        for (int q = -1; q <= 1; q += 2) e_rect(s, x + q * 11 - 1, y - 40 + o / 2, 2, 2, ar);
        for (int k = 0; k < 24; k++) e_disque(s, x + 13 + k / 4, y - 40 + k + o / 2, 5, 4, c1); e_disque(s, x + 19, y - 14 + o / 2, 4, 4, pe);                                  // un bras le long du corps
        for (int k = 0; k < 25; k++) e_disque(s, x - 12 - k, y - 40 + k / 3 - (k * L) / 30 + o / 2, 5, 4, c1); e_disque(s, x - 39, y - 32 - L + o / 2, 4, 5, pe); e_rect(s, x - 41, y - 33 - L + o / 2, 4, 1, ar);      // l'autre, tendu
        for (int k = 0; k < 10; k++) { int a = k * 3276 + horloge * 700, r = 9 + (k % 3) * 2; e_disque(s, x - 46 + ((sinLerp((a + 8192) & 32767) * r) >> 12), y - 33 - L + ((sinLerp(a & 32767) * r) >> 12), 3, 3, k % 2 ? vi : COUL(40, 20, 74)); } e_disque(s, x - 46, y - 33 - L, 5, 5, COUL(12, 4, 24));
        for (int j = 0; j < 44; j++) for (int q = -1; q <= 1; q += 2) { int d = (sinLerp((j * 1000 + horloge * 220 + (q > 0) * 6000) & 32767) * (1 + j / 12)) >> 12; e_rect(s, x + q * 9 - 5 + d, y - 68 + j + o, 10 - j / 6, 1, j % 6 == 5 ? ch : c2); }      // les cheveux, longs, un peu ondulés
        e_disque(s, x, y - 62 + o, 10, 12, pe); e_rect(s, x - 3, y - 51 + o, 6, 5, om);
        for (int k = -11; k <= 11; k++) e_rect(s, x + k, y - 77 + (k * k) / 14 + o, 1, 10 - (k * k) / 20 - (k > -4 && k < 3 ? 3 : 0), c2); e_rect(s, x - 7, y - 75 + o, 6, 1, COUL(255, 255, 255));
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 4 - 2, y - 63 + o, 4, 3, COUL(255, 255, 255)); e_rect(s, x + q * 4 - 2, y - 63 + o, 3, 3, e->annule ? COUL(170, 90, 255) : COUL(52, 20, 84)); e_rect(s, x + q * 4 - 3, y - 66 + o - (q > 0), 5, 1, COUL(96, 90, 120)); }
        for (int k = -3; k <= 3; k++) e_rect(s, x + k, y - 55 - (k * k) / 6 + o, 1, 1, COUL(120, 50, 80));                                                                         // le même sourire
        if (d_) for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 15; k++) e_disque(s, x + q * (6 + k * 2 / 3), y - 74 - k + (k * k) / 30 + o, 3 - k / 6, 3, k % 5 == 4 ? COUL(96, 80, 130) : COUL(40, 28, 58));      // les cornes
        if (e->annule) for (int k = 0; k < 16; k++) { int a = k * 2048 + horloge * 180; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * 46) >> 12) - 1, y - 28 + ((sinLerp(a & 32767) * 50) >> 12), 3, 3, k % 2 ? vi : COUL(210, 170, 255)); }      // il ne pense à rien d'autre
        break;
    }
    case 101: { // v0.60 : un drapeau qui n'a jamais supporté le voisin
        u16 so = COUL(60, 24, 30), bo = COUL(120, 80, 48); e_rect(s, x + 17, y - 44, 4, 62, bo); e_disque(s, x + 19, y - 46, 4, 4, c2); e_disque(s, x + 19, y + 17, 9, 3, bo);
        for (int k = 0; k < 40; k++) { int d = (sinLerp((k * 1500 + horloge * 900 + i * 6000) & 32767) * (k / 7)) >> 12, h = 30 - (k > 33 ? (k - 33) * 2 : 0); e_rect(s, x + 16 - k, y - 40 + d + (k > 33 ? (k - 33) : 0), 1, h, (k / 7) % 2 ? c1 : COUL(236, 226, 206)); }
        for (int q = 0; q < 2; q++) { int X = x - 10 + q * 13, d = (sinLerp(((26 - q * 13) * 1500 + horloge * 900 + i * 6000) & 32767) * 3) >> 12; e_disque(s, X, y - 28 + d, 4, 5, COUL(255, 255, 255)); e_disque(s, X, y - 27 + d, 2, 3, so); for (int k = 0; k < 9; k++) e_rect(s, X - 4 + k, y - 36 + d + (q ? 4 - k / 2 : k / 2), 1, 3, so); }
        e_rect(s, x - 8, y - 17, 12, 3, so);
        break;
    }
    case 102: { // un buisson qui roule depuis si longtemps qu'il a un avis
        int r = horloge * 240 + i * 5000, b = abs((int)(sinLerp((horloge * 500 + i * 4000) & 32767) * 8 >> 12)); u16 so = COUL(84, 54, 34), cl = COUL(220, 178, 116);
        e_disque(s, x, y - 6 - b, 22, 21, so); e_disque(s, x, y - 6 - b, 20, 19, c1);
        for (int k = 0; k < 26; k++) { int a = r + k * 1260, d = 9 + (k * 7) % 14; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * d) >> 12) - 2, y - 6 - b + ((sinLerp(a & 32767) * d) >> 12), 6, 1, k % 3 ? so : cl); if (k % 4 == 0) e_rect(s, x + ((sinLerp((a + 8192) & 32767) * 24) >> 12), y - 6 - b + ((sinLerp(a & 32767) * 23) >> 12), 2, 2, so); }
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 7, y - 9 - b, 4, 5, COUL(255, 246, 220)); e_disque(s, x + q * 6, y - 8 - b, 2, 3, c2); } e_rect(s, x - 5, y + 1 - b, 11, 2, so);
        break;
    }
    case 103: { // un tampon qui dit OUI, très fort, sur n'importe quoi
        int o = (horloge / 6 + i * 3) % 9 < 2 ? 5 : 0; u16 so = COUL(56, 30, 24), cl = COUL(200, 140, 96);
        e_disque(s, x, y - 40 + o, 11, 10, c1); e_disque(s, x - 3, y - 43 + o, 4, 3, cl); e_rect(s, x - 5, y - 32 + o, 10, 14, c1); e_rect(s, x - 5, y - 32 + o, 3, 14, cl); for (int j = 0; j < 8; j++) e_rect(s, x - 8 - j, y - 18 + j + o, 16 + 2 * j, 1, c1);
        e_rect(s, x - 20, y - 10 + o, 40, 15, COUL(96, 56, 40)); e_rect(s, x - 20, y - 10 + o, 40, 3, cl); e_rect(s, x - 21, y + 5 + o, 42, 6, c2); e_rect(s, x - 22, y + 14, 44, 3, c2);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 8, y - 3 + o, 4, 4, COUL(255, 250, 236)); e_rect(s, x + q * 8 - 1, y - 3 + o, 2, 3, so); } e_rect(s, x - 3, y + 1 + o, 6, 2, so);
        break;
    }
    case 104: { // le Grand Coffre : il prend, il ne rend pas
        x -= 6; int g = 8 + ((sinLerp((horloge * (e->rage ? 620 : 260)) & 32767) * 7) >> 12); u16 so = COUL(60, 32, 24), cl = COUL(206, 146, 90), fe = COUL(90, 92, 112);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 26 - 6, y + 12, 12, 9, so); for (int k = 0; k < 18; k++) e_disque(s, x + q * (38 + k / 2), y - 6 - k + (k * k) / 14, 5, 5, c1); e_disque(s, x + q * 47, y - 6, 8, 8, cl); }
        e_rect(s, x - 38, y - 18, 76, 32, c1); e_rect(s, x - 38, y - 18, 76, 4, cl); e_rect(s, x - 36, y - 19 - g, 72, g + 2, so); for (int k = 0; k < 9; k++) { e_rect(s, x - 34 + k * 8, y - 20, 5, 5, COUL(250, 246, 230)); e_rect(s, x - 34 + k * 8, y - 19 - g, 5, 5, COUL(250, 246, 230)); }
        for (int k = 0; k < 7; k++) e_disque(s, x - 26 + k * 9, y - 15 - (k * 5 % 4), 4, 3, c2);
        for (int j = 0; j < 24; j++) { int w = 38 - (24 - j < 10 ? 0 : (j < 10 ? (10 - j) * (10 - j) / 6 : 0)); e_rect(s, x - w, y - 43 - g + j, 2 * w, 1, j % 8 == 7 ? so : c1); } e_rect(s, x - 38, y - 22 - g, 76, 4, cl);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 26 - 3, y - 42 - g, 6, 24, fe); e_rect(s, x + q * 26 - 3, y - 14, 6, 28, fe); e_disque(s, x + q * 12, y - 32 - g, 7, 6, COUL(255, 250, 230)); e_disque(s, x + q * 11, y - 31 - g, 3, 4, COUL(180, 30, 40)); for (int k = 0; k < 12; k++) e_rect(s, x + q * (5 + k), y - 41 - g - k / 3 + 3, 1, 3, so); }
        e_rect(s, x - 7, y - 10, 14, 15, c2); e_disque(s, x, y - 5, 3, 3, so); e_rect(s, x - 1, y - 4, 3, 7, so); for (int j = 0; j < 9; j++) e_rect(s, x - 15 + j / 3, y - 52 - g + j, 30 - j * 2 / 3, 1, COUL(60, 64, 96)); e_rect(s, x - 20, y - 44 - g, 40, 3, COUL(40, 42, 70));
        break;
    }
    case 105: { // le Bon Plaisir : un trône à qui l'on a trop dit oui
        x -= 6; int o = (sinLerp((horloge * 190) & 32767) * 2) >> 12, t_ = e->rage && (horloge & 2) ? 2 : 0; x += t_; u16 so = COUL(100, 60, 24), cl = COUL(255, 236, 160), ve = COUL(150, 24, 44), vf = COUL(100, 14, 34);
        for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 20; k++) e_rect(s, x + q * (26 + k / 4) - 4, y + 2 + k, 8, 1, c1); e_disque(s, x + q * 32, y + 21, 8, 4, c1); }
        for (int j = 0; j < 78; j++) { int w = j < 14 ? 10 + j * 14 / 14 : 24 + (j - 14) / 9; e_rect(s, x - w - 4, y - 74 + j + o, 2 * w + 8, 1, c1); e_rect(s, x - w, y - 74 + j + o, 2 * w, 1, (j % 12) < 2 ? vf : ve); e_rect(s, x - w - 4, y - 74 + j + o, 2, 1, cl); }
        for (int k = 0; k < 12; k++) e_disque(s, x - 16 + (k % 4) * 11, y - 54 + (k / 4) * 15 + o, 1, 1, cl);
        e_rect(s, x - 36, y - 6 + o, 72, 12, ve); e_rect(s, x - 38, y + 4 + o, 76, 6, c1); e_rect(s, x - 38, y + 4 + o, 76, 2, cl);
        for (int q = -1; q <= 1; q += 2) { int L_ = (sinLerp((horloge * 260 + (q > 0) * 9000) & 32767) * 6) >> 12; for (int k = 0; k < 22; k++) e_disque(s, x + q * (34 + k * 2 / 3), y - 20 + k * 2 / 3 + L_ * k / 22, 6, 5, c1); for (int k = 0; k < 4; k++) e_rect(s, x + q * (46 + k * 3) - 1, y - 2 + L_, 2, 9 - abs(k - 1), c1); e_disque(s, x + q * 34, y - 22, 8, 7, cl);
            e_disque(s, x + q * 9, y - 42 + o, 6, 5, COUL(255, 250, 226)); e_disque(s, x + q * 8, y - 41 + o, 3, 3, c2); for (int k = 0; k < 13; k++) e_rect(s, x + q * (3 + k), y - 50 - k / 3 + o, 1, 3, cl); }
        for (int k = -11; k <= 11; k++) e_rect(s, x + k, y - 25 + (k * k) / 22 * -1 + 4 + o, 1, 5, COUL(60, 8, 20)); for (int k = 0; k < 5; k++) e_rect(s, x - 9 + k * 4, y - 23 + o, 3, 2, cl);
        e_rect(s, x - 17, y - 83 + o, 34, 9, c1); for (int k = 0; k < 5; k++) { for (int j = 0; j < 9; j++) e_rect(s, x - 17 + k * 8 - 3 + j / 2 + 1, y - 83 - 9 + j + o, 1 + (j / 2) * 0 + j / 2, 1, c1); e_disque(s, x - 16 + k * 8, y - 93 + o, 2, 2, c2); } for (int k = 0; k < 4; k++) e_disque(s, x - 12 + k * 8, y - 79 + o, 2, 2, so);
        break;
    }
    case 96: { // v0.59 : une chauve-souris qui a dormi dans une cheminée
        int b = sinLerp((horloge * 2600 + i * 9000) & 32767) * 12 >> 12; u16 so = COUL(12, 10, 20);
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 30; k++) { int Y = y - 10 - b * k / 26, h = 17 - k / 2 - (k % 9 < 2 ? 5 : 0); e_rect(s, x + q * (8 + k) - 1, Y - 5, 2, h, k % 9 == 0 ? so : c1); }
        e_disque(s, x, y - 6, 12, 14, c1); e_disque(s, x, y - 18, 11, 10, c1); for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 11; k++) e_rect(s, x + q * (7 - k / 4) - (4 - k / 3), y - 26 - k, 8 - k * 2 / 3, 1, c1); e_disque(s, x + q * 5, y - 19, 4, 4, c2); e_disque(s, x + q * 4, y - 18, 1, 2, so); e_rect(s, x + q * 3 - 1, y - 11, 2, 4, COUL(250, 246, 230)); e_rect(s, x + q * 4 - 1, y + 7, 2, 5, so); }
        for (int k = 0; k < 4; k++) { int h = (horloge / 2 + k * 9 + i * 4) % 34; e_rect(s, x - 12 + k * 8, y + 8 + h / 2, 2, 2, so); }
        break;
    }
    case 97: { // une congère vexée qu'on lui marche dessus
        int o = (sinLerp((horloge * 300 + i * 7000) & 32767) * 2) >> 12; u16 om = COUL(170, 196, 228);
        e_disque(s, x, y + 6, 28, 13, om); e_disque(s, x - 13, y - 1 + o, 14, 13, c1); e_disque(s, x + 14, y + o, 13, 12, c1); e_disque(s, x, y - 11 + o, 19, 20, c1); e_disque(s, x, y - 29 + o, 11, 10, c1); for (int k = 0; k < 8; k++) e_rect(s, x - 6 + k, y - 38 - k + o, 8 - k, 2, c1);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 7, y - 15 + o, 4, 5, c2); e_disque(s, x + q * 7, y - 14 + o, 2, 3, COUL(30, 40, 90)); for (int k = 0; k < 8; k++) e_rect(s, x + q * (3 + k), y - 23 - k / 2 + o, 2, 2, c2); } e_disque(s, x, y - 3 + o, 7, 4, COUL(60, 90, 160)); for (int k = 0; k < 4; k++) e_rect(s, x - 6 + k * 4, y - 6 + o, 2, 4, COUL(255, 255, 255));
        for (int k = 0; k < 5; k++) { int a = horloge * 300 + k * 6553; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * 30) >> 12), y - 12 + ((sinLerp(a & 32767) * 22) >> 12), 2, 2, COUL(255, 255, 255)); }
        break;
    }
    case 98: { // une lampe de mineur où quelque chose de violet s'est installé
        int o = (sinLerp((horloge * 420 + i * 8000) & 32767) * 4) >> 12; u16 so = COUL(36, 24, 28), cl = COUL(176, 140, 104), nu = COUL(26, 14, 40);
        for (int k = 0; k < 22; k++) { int a = 4096 + k * 1100; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * 13) >> 12) - 1, y - 32 - ((sinLerp(a & 32767) * 14) >> 12) + o, 3, 3, cl); }
        for (int j = 0; j < 8; j++) e_rect(s, x - 5 - j, y - 33 + j + o, 10 + 2 * j, 1, c1); e_rect(s, x - 14, y - 25 + o, 28, 26, nu); e_disque(s, x, y - 12 + o, 10, 11, COUL(92, 44, 150)); e_disque(s, x, y - 10 + o, 6, 8, c2);
        for (int q = -1; q <= 1; q++) e_rect(s, x + q * 12 - 1, y - 25 + o, 3, 26, c1); e_rect(s, x - 16, y + 1 + o, 32, 8, c1); e_rect(s, x - 16, y + 1 + o, 32, 2, cl); for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 5, y - 14 + o, 3, 3, COUL(255, 255, 255)); e_rect(s, x + q * 5, y - 14 + o, 2, 2, so); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 10; k++) e_rect(s, x + q * (12 + k / 2), y + 9 + k + o, 2, 2, nu);
        break;
    }
    case 99: { // l'Éboulis : il est tombé une fois, et il a trouvé ça pratique
        x -= 6; int v = e->rage && (horloge & 2) ? 2 : 0, o = (sinLerp((horloge * 170) & 32767) * 2) >> 12; x += v; u16 cl = COUL(156, 166, 196), om = COUL(66, 72, 100), ne = COUL(238, 246, 255);
        static const s8 B[11][4] = { { -26, 8, 17, 13 }, { 26, 8, 17, 13 }, { 0, 10, 20, 12 }, { -20, -14, 17, 15 }, { 20, -14, 17, 15 }, { 0, -20, 22, 20 }, { -34, -30, 12, 11 }, { 34, -30, 12, 11 }, { 0, -46, 19, 16 }, { -40, -10, 9, 11 }, { 40, -10, 9, 11 } };
        for (int k = 0; k < 11; k++) { int Y = y + B[k][1] + (k > 5 ? o : 0); e_disque(s, x + B[k][0], Y, B[k][2], B[k][3], k % 3 == 1 ? om : c1); e_disque(s, x + B[k][0] - 4, Y - B[k][3] / 2, B[k][2] / 3, B[k][3] / 5, cl); }
        for (int k = -14; k <= 14; k++) e_rect(s, x + k, y - 62 + k * k / 26 + o, 1, 5 - abs(k) / 5, ne); for (int q = -1; q <= 1; q += 2) for (int k = -8; k <= 8; k++) e_rect(s, x + q * 34 + k, y - 41 + k * k / 14 + o, 1, 4, ne);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 8, y - 46 + o, 5, 5, COUL(30, 24, 40)); e_disque(s, x + q * 8, y - 46 + o, 3, 3, c2); for (int k = 0; k < 11; k++) e_rect(s, x + q * (3 + k), y - 53 - k / 3 + o, 1, 3, om); } e_rect(s, x - 9, y - 37 + o, 18, 4, COUL(30, 24, 40)); for (int k = 0; k < 4; k++) e_rect(s, x - 8 + k * 5, y - 37 + (k & 1) * 2 + o, 3, 2, cl);
        for (int k = 0; k < 3; k++) { e_rect(s, x - 13 + k * 13, y - 22, 5, 12, COUL(120, 80, 48)); }
        break;
    }
    case 100: { // la Main restée : il est parti ; elle serre encore
        x -= 6; int o = (sinLerp((horloge * 210) & 32767) * 3) >> 12, f_ = e->rage ? 5 : 2 + ((sinLerp((horloge * 150) & 32767) * 3) >> 12); u16 li = COUL(96, 48, 160), pa = COUL(206, 196, 226), or = COUL(240, 206, 110);
        for (int j = 0; j < 40; j++) { int w = 13 + j / 2, d = (sinLerp((j * 900 + horloge * 260) & 32767) * j / 14) >> 12; e_rect(s, x - w + d, y - 14 + j, 2 * w, 1, (j % 11) < 2 ? li : c1); }          // la manche, faite de noir
        e_disque(s, x, y - 26 + o, 22, 20, c1); e_disque(s, x - 5, y - 32 + o, 10, 7, COUL(52, 34, 84));
        static const s8 D[4][3] = { { -17, -40, 24 }, { -6, -45, 30 }, { 6, -45, 28 }, { 17, -39, 22 } };
        for (int k = 0; k < 4; k++) for (int j = 0; j < D[k][2]; j++) { int X = x + D[k][0] * (30 + j) / 30 + ((j * j * f_) / 220) * (D[k][0] < 0 ? 1 : -1), Y = y + D[k][1] - j + o + (j * j * f_) / 160, r = 6 - j / 9; e_disque(s, X, Y, r, r, j % 10 == 9 ? li : c1); if (j == D[k][2] - 1) e_disque(s, X, Y - 2, 2, 3, pa); }
        for (int j = 0; j < 22; j++) { e_disque(s, x + 20 + j * 2 / 3, y - 22 - j / 2 + o, 6 - j / 7, 6 - j / 7, c1); if (j == 21) e_disque(s, x + 35, y - 34 + o, 2, 3, pa); }                          // le pouce
        e_disque(s, x, y - 26 + o, 9, 8, li); e_disque(s, x, y - 26 + o, 6, 5 + (horloge % 90 < 5 ? -4 : 0), c2); e_disque(s, x, y - 26 + o, 2, 4, COUL(16, 6, 30));                                       // un œil, au creux de la paume
        for (int k = 0; k < 26; k++) { int a = k * 1260 + horloge * 60; if (k % 5) e_rect(s, x + ((sinLerp((a + 8192) & 32767) * 24) >> 12), y - 8 + ((sinLerp(a & 32767) * 6) >> 12), 2, 1, or); }        // le fil du pacte, en morceaux
        break;
    }
    case 90: { // v0.58 : un mannequin de paille, qui a tout vu passer
        int o = (sinLerp((horloge * 500 + i * 9000) & 32767) * 3) >> 12; u16 so = COUL(96, 62, 30), pa = COUL(250, 222, 150), bo = COUL(134, 88, 50);
        e_rect(s, x - 3, y - 6, 6, 24, so); e_rect(s, x - 2, y - 6, 4, 24, bo); e_rect(s, x - 13, y + 15, 26, 4, so); e_rect(s, x - 12, y + 16, 24, 2, bo);
        e_rect(s, x - 27 + o, y - 25, 54, 7, so); e_rect(s, x - 26 + o, y - 24, 52, 5, bo);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 26 + o, y - 22, 6, 6, so); e_disque(s, x + q * 26 + o, y - 22, 5, 5, c1); for (int k = 0; k < 4; k++) e_rect(s, x + q * (30 + k % 2) + o, y - 27 + k * 3, 3, 1, pa); }
        for (int j = 0; j < 30; j++) { int w = 11 + (j < 15 ? j / 3 : (30 - j) / 3); e_rect(s, x - w - 1 + o, y - 28 + j, 2 * w + 2, 1, so); e_rect(s, x - w + o, y - 28 + j, 2 * w, 1, (j % 7) == 3 ? so : c1); if (j % 3 == 0) e_rect(s, x - w + 3 + (j * 5) % 14 + o, y - 28 + j, 4, 1, pa); }
        e_disque(s, x + o, y - 14, 9, 9, COUL(250, 244, 230)); e_disque(s, x + o, y - 14, 7, 7, c2); e_disque(s, x + o, y - 14, 4, 4, COUL(250, 244, 230)); e_disque(s, x + o, y - 14, 2, 2, c2);
        e_disque(s, x + o, y - 40, 12, 12, so); e_disque(s, x + o, y - 40, 11, 11, COUL(214, 190, 150)); for (int k = 0; k < 7; k++) e_rect(s, x - 9 + k * 3 + o, y - 54 + abs(k - 3), 2, 5, pa);
        for (int q = -1; q <= 1; q += 2) for (int k = -2; k <= 2; k++) { e_rect(s, x + q * 4 + k + o, y - 42 + k, 2, 1, so); e_rect(s, x + q * 4 + k + o, y - 42 - k, 2, 1, so); }
        for (int k = 0; k < 5; k++) e_rect(s, x - 6 + k * 3 + o, y - 34 + (k & 1), 2, 2, so);
        break;
    }
    case 91: { // un pâté d'encre : il a noyé trois devoirs
        int o = (sinLerp((horloge * 480 + i * 7000) & 32767) * 4) >> 12; u16 so = COUL(10, 12, 44), cl = COUL(90, 104, 214);
        e_disque(s, x, y + 13, 25 - o, 6, so); e_disque(s, x + 21, y + 14, 5, 3, so); e_disque(s, x - 25, y + 15, 4, 2, so);
        e_disque(s, x, y - 4 - o / 2, 20 - o / 2, 21 + o, so); e_disque(s, x, y - 4 - o / 2, 19 - o / 2, 20 + o, c1); for (int k = 0; k < 14; k++) e_rect(s, x - 5 + k / 3, y - 23 - o - k, 11 - k * 2 / 3, 1, so);
        for (int k = 0; k < 3; k++) { int h = (horloge / 3 + k * 13 + i * 5) % 26; e_disque(s, x - 14 + k * 14, y - 4 + h, 2, 3, so); }
        e_disque(s, x - 9, y - 14 - o, 5, 7, cl); e_disque(s, x - 11, y - 17 - o, 2, 2, COUL(230, 236, 255));
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + 2 + q * 7, y - 6, 5, 6, c2); e_disque(s, x + 1 + q * 7, y - 5, 2, 3, so); } e_disque(s, x + 1, y + 6, 6, 2 + (horloge / 10 + i) % 3, so); e_rect(s, x - 3, y + 5, 3, 2, c2); e_rect(s, x + 3, y + 5, 3, 2, c2);
        break;
    }
    case 92: { // une armure qui en avait assez de décorer
        int o = (horloge / 9 + i) % 5 == 0; u16 so = COUL(40, 44, 66), cl = COUL(220, 226, 240), mo = COUL(104, 112, 140), or = COUL(230, 190, 90);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 7 - 5, y - 6, 10, 23, so); e_rect(s, x + q * 7 - 4, y - 6, 8, 22, mo); e_rect(s, x + q * 7 - 4, y - 6, 3, 22, c1); e_rect(s, x + q * 8 - 7, y + 14, 14, 5, so); e_rect(s, x + q * 8 - 6, y + 15, 12, 3, c1); e_disque(s, x + q * 7, y + 3, 5, 4, cl); }
        for (int j = 0; j < 28; j++) { int w = j < 6 ? 15 + j / 2 : 18 - (j - 6) / 3; e_rect(s, x - w - 1, y - 34 + j - o, 2 * w + 2, 1, so); e_rect(s, x - w, y - 34 + j - o, 2 * w, 1, j % 9 == 8 ? mo : c1); e_rect(s, x - w + 3, y - 34 + j - o, 5, 1, cl); }
        e_rect(s, x - 14, y - 8 - o, 28, 3, or);
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 20, y - 30 - o, 9, 8, so); e_disque(s, x + q * 20, y - 30 - o, 8, 7, c1); e_disque(s, x + q * 20 - 2, y - 33 - o, 4, 2, cl); e_rect(s, x + q * 23 - 4, y - 23 - o, 8, 15, so); e_rect(s, x + q * 23 - 3, y - 23 - o, 6, 14, mo); e_disque(s, x + q * 23, y - 7 - o, 5, 5, so); e_disque(s, x + q * 23, y - 7 - o, 4, 4, c1); }
        e_rect(s, x - 25, y - 60, 3, 78, COUL(110, 74, 44)); e_rect(s, x - 26, y - 68, 5, 9, cl); for (int k = 0; k < 11; k++) e_rect(s, x - 36 + k / 2, y - 60 + k, 11 - k / 2, 1, k ? cl : so);
        for (int j = 0; j < 19; j++) { int w = j < 6 ? 5 + j : 10; e_rect(s, x - w - 1, y - 54 + j - o, 2 * w + 2, 1, so); e_rect(s, x - w, y - 54 + j - o, 2 * w, 1, c1); e_rect(s, x - w + 2, y - 54 + j - o, 3, 1, cl); }
        e_rect(s, x - 9, y - 47 - o, 18, 5, so); for (int q = -1; q <= 1; q += 2) e_rect(s, x + q * 4 - 1, y - 46 - o, 3, 2, COUL(255, 220, 120)); for (int k = 0; k < 4; k++) e_rect(s, x - 6 + k * 4, y - 39 - o, 1, 3, so);
        for (int k = 0; k < 16; k++) e_disque(s, x + 1 + k, y - 57 + k * k / 14 - o, 3 - k / 7, 3 - k / 7, c2);
        break;
    }
    case 93: { // une racine rouge, avec un cœur dedans qui n'est pas le sien
        int bat = (horloge + i * 11) % 40, g = bat < 5 ? 3 : bat > 9 && bat < 14 ? 2 : 0; u16 so = COUL(56, 6, 20), cl = COUL(236, 86, 88);
        for (int q = -2; q <= 2; q++) for (int k = 0; k < 24; k++) { int X = x + q * (4 + k * 2 / 3) + ((sinLerp((k * 1300 + q * 5000 + horloge * 160) & 32767) * 3) >> 12); e_disque(s, X, y - 4 + k, 3 - k / 10, 2, so); if (k < 21) e_disque(s, X, y - 4 + k, 2 - k / 12, 1, c1); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 34; k++) { int X = x + q * (10 + k / 2) + ((sinLerp((k * 900 + horloge * 260 + i * 4000) & 32767) * (2 + k / 8)) >> 12), Y = y - 14 - k; e_disque(s, X, Y, 4 - k / 10, 3 - k / 14, so); e_disque(s, X, Y, 3 - k / 12, 2 - k / 18, k % 7 == 0 ? cl : c1); if (k == 14 || k == 24) for (int j = 0; j < 6; j++) e_rect(s, X + q * j, Y - j / 2, 2, 1, so); }
        e_disque(s, x, y - 13, 16 + g, 15 + g, so); e_disque(s, x, y - 13, 15 + g, 14 + g, c1); e_disque(s, x, y - 13, 9 + g, 9 + g, COUL(110, 12, 30)); e_disque(s, x, y - 13, 6 + g, 6 + g, c2); e_disque(s, x - 2, y - 15, 2 + g / 2, 2 + g / 2, COUL(255, 244, 214));
        for (int k = 0; k < 6; k++) { int a = k * 5461 + 1500; for (int j = 9; j < 15; j++) e_rect(s, x + ((sinLerp((a + 8192) & 32767) * j) >> 12), y - 13 + ((sinLerp(a & 32767) * j) >> 12), 1, 1, cl); }
        break;
    }
    case 94: { // la Copie double : huit questions, et la dernière au dos
        x -= 9; int o = (sinLerp((horloge * 240) & 32767) * 3) >> 12, v = e->rage && (horloge & 2) ? 2 : 0; x += v; u16 so = COUL(96, 84, 110), li = COUL(150, 180, 230), en = COUL(40, 50, 120), om = COUL(220, 212, 196);
        for (int q = -1; q <= 1; q += 2) for (int j = 0; j < 74; j++) { int w = 31 - j / 18, X = q < 0 ? x - w : x, Y = y - 60 + j + o + (j * q) / 30; e_rect(s, X - 1, Y, w + 2, 1, so); e_rect(s, X, Y, w, 1, j % 8 == 7 ? li : q < 0 ? c1 : om); }
        e_rect(s, x - 1, y - 61 + o, 2, 75, so); e_rect(s, x - 24, y - 58 + o, 1, 68, c2);
        for (int k = 0; k < 6; k++) { int l = 8 + (k * 7) % 12; e_rect(s, x + 6, y - 44 + k * 8 + o, l, 2, en); if (k & 1) { e_rect(s, x + 4, y - 43 + k * 8 + o, l + 5, 1, c2); } }
        e_disque(s, x + 17, y - 50 + o, 11, 8, c2); e_disque(s, x + 17, y - 50 + o, 9, 6, om); e_rect(s, x + 11, y - 54 + o, 1, 8, c2); e_rect(s, x + 14, y - 54 + o, 1, 8, c2); e_rect(s, x + 11, y - 54 + o, 4, 1, c2); e_rect(s, x + 11, y - 47 + o, 4, 1, c2); for (int k = 0; k < 8; k++) e_rect(s, x + 21 - k / 2, y - 54 + k + o, 1, 1, c2);
        for (int q = 0; q < 2; q++) { int X = x - 17 + q * 11; e_disque(s, X, y - 34 + o, 5, 7, en); e_disque(s, X, y - 34 + o, 4, 6, COUL(255, 255, 255)); e_disque(s, X, y - 32 + o, 2, 3, c2); for (int k = 0; k < 8; k++) e_rect(s, X - 4 + k, y - (q ? 46 - (7 - k) / 2 : 46 - k / 2) + 3 + o, 1, 2, en); }
        for (int k = 0; k < 6; k++) { e_rect(s, x - 21 + k * 3, y - 18 + (k & 1) * 4 + o, 3, 3, en); e_rect(s, x - 21 + k * 3, y - 14 + (k & 1) * 4 + o, 3, 2, c2); }
        for (int q = -1; q <= 1; q += 2) { int Y = y - 26 + q * o; for (int k = 0; k < 9; k++) e_disque(s, x + q * (31 + k), Y + k / 2, 3, 3, so); for (int k = 0; k < 44; k++) { int w = k < 8 ? 1 + k / 3 : 3; e_rect(s, x + q * 42 - w, Y - 22 + k, 2 * w, 1, k < 8 ? en : q < 0 ? c2 : COUL(60, 110, 200)); } e_rect(s, x + q * 42 - 1, Y - 12, 1, 30, COUL(255, 240, 230)); }       // ses deux stylos
        for (int k = 0; k < 4; k++) { int h = (horloge / 2 + k * 17) % 60; e_disque(s, x - 30 + k * 20, y + 16 - h / 5, 2, 2, en); }
        break;
    }
    case 95: { // la Statue qui respire : du marbre, et quelque chose de rouge qui n'a pas attendu qu'on l'invite
        x -= 6; int res = (sinLerp((horloge * 200) & 32767) * 2) >> 12, bat = horloge % (e->rage ? 22 : 44), g = bat < 5 ? 3 : bat > 8 && bat < 12 ? 2 : 0; u16 so = COUL(84, 70, 96), om = COUL(170, 160, 180), ro = COUL(120, 10, 30), cl = COUL(252, 250, 252);
        for (int j = 0; j < 16; j++) { int w = 30 + (j > 11 ? 5 : 0); e_rect(s, x - w - 1, y + 4 + j, 2 * w + 2, 1, so); e_rect(s, x - w, y + 4 + j, 2 * w, 1, j < 3 ? cl : om); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 40; k++) { int X = x + q * (16 + k * 3 / 4), Y = y - 44 - (sinLerp((k * 400) & 32767) * 14 >> 12) + (k * k) / 40; int h = 6 + k * 3 / 5; e_rect(s, X - 1, Y, 3, h + 2, so); e_rect(s, X, Y + 1, 2, h, k % 8 < 5 ? c1 : om); }          // des ailes de pierre
        for (int j = 0; j < 52; j++) { int w = j < 10 ? 10 + j : j < 26 ? 20 - (j - 10) / 4 + res : 16 + (j - 26) / 3; e_rect(s, x - w - 1, y - 48 + j, 2 * w + 2, 1, so); e_rect(s, x - w, y - 48 + j, 2 * w, 1, c1); e_rect(s, x + w - 6, y - 48 + j, 6, 1, om); if (j > 26) for (int k = -2; k <= 2; k++) e_rect(s, x + k * (4 + (j - 26) / 7), y - 48 + j, 1, 1, om); }
        for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 20; k++) e_disque(s, x + q * (18 - k * 2 / 3), y - 38 + k * 6 / 5, 5, 5, k % 10 == 9 ? om : c1); e_disque(s, x + q * 5, y - 13, 5, 5, cl); }                                                               // les mains jointes
        e_disque(s, x, y - 60, 11, 13, so); e_disque(s, x, y - 60, 10, 12, c1); e_disque(s, x + 5, y - 59, 4, 9, om); for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 4, y - 60, 2, 1, so); for (int j = 0; j < 12 + (horloge / 12) % 5; j++) e_rect(s, x + q * 4, y - 59 + j, 1, 1, c2); } e_rect(s, x - 2, y - 53, 5, 1 + (res > 0), ro);
        for (int k = -3; k <= 3; k++) for (int j = 0; j < 12 - abs(k) * 2; j++) e_rect(s, x + k * 4 + (k * j) / 5, y - 70 + abs(k) - j, 2, 1, j > 8 ? c2 : ro);                                                                                                                             // une couronne de racines
        e_disque(s, x, y - 32, 7 + g, 7 + g, ro); e_disque(s, x, y - 32, 5 + g, 5 + g, c2); e_disque(s, x - 1, y - 33, 2 + g / 2, 2 + g / 2, COUL(255, 220, 160));
        for (int k = 0; k < 7; k++) { int a = k * 4681 + 900, X = x, Y = y - 32; for (int j = 6; j < 26 + g * 2; j++) { X = x + ((sinLerp((a + 8192 + (sinLerp((j * 2600) & 32767) >> 2)) & 32767) * j) >> 12); Y = y - 32 + ((sinLerp((a + (sinLerp((j * 2600) & 32767) >> 2)) & 32767) * j) >> 12); e_rect(s, X, Y, 1, 1, c2); } }
        break;
    }
    case 85: { // v0.57 : un mouton qu'on a trop compté
        int s1 = (sinLerp((horloge * 700 + i * 9000) & 32767) * 5) >> 12, o = s1 > 0 ? -s1 : 0; u16 so = COUL(16, 10, 30), la = COUL(82, 68, 122);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 10 - 2, y + 2 + o, 5, 11, so); e_rect(s, x + q * 5 - 2, y + 4 + o, 4, 9, so); }
        static const s8 B[8][3] = { { -14, -6, 9 }, { 14, -6, 9 }, { -8, -15, 9 }, { 8, -15, 9 }, { 0, -18, 9 }, { -8, 1, 8 }, { 8, 1, 8 }, { 0, -6, 13 } };
        for (int k = 0; k < 8; k++) e_disque(s, x + B[k][0], y + B[k][1] + o, B[k][2] + 1, B[k][2] + 1, so);
        for (int k = 0; k < 8; k++) { e_disque(s, x + B[k][0], y + B[k][1] + o, B[k][2], B[k][2], c1); e_disque(s, x + B[k][0] - 2, y + B[k][1] - 3 + o, 3, 2, la); }
        e_disque(s, x - 15, y - 16 + o, 9, 10, so); e_disque(s, x - 15, y - 16 + o, 8, 9, COUL(196, 184, 210)); for (int q = -1; q <= 1; q += 2) { e_disque(s, x - 15 + q * 9, y - 20 + o, 4, 2, so); e_disque(s, x - 15 + q * 4, y - 17 + o, 2, 3, c2); e_rect(s, x - 19 + (q > 0) * 5, y - 21 + (q > 0 ? 0 : 0) + o, 4, 1, so); }
        e_rect(s, x - 17, y - 10 + o, 5, 1, so); e_disque(s, x - 14, y - 26 + o, 5, 4, la);
        break;
    }
    case 86: { // un traversin qui n'a jamais trouvé la bonne position
        int o = (horloge / 7 + i) % 6; u16 so = COUL(96, 80, 130), ra = COUL(150, 110, 200);
        for (int k = 0; k < 46; k++) { int X = x + ((sinLerp((k * 620 + horloge * 260 + i * 5000) & 32767) * 13) >> 12), r = k < 4 ? 7 + k : k > 42 ? 7 + 45 - k : 11; e_rect(s, X - r - 1, y - 34 + k, 2 * r + 2, 1, so); e_rect(s, X - r, y - 34 + k, 2 * r, 1, k % 9 < 3 ? ra : c1); if (k == 0 || k == 45) for (int q = -1; q <= 1; q++) e_rect(s, X + q * 4, y - 38 + (k ? 50 : 0), 2, 4, COUL(240, 200, 90)); }
        int X = x + ((sinLerp((11 * 620 + horloge * 260 + i * 5000) & 32767) * 13) >> 12); for (int q = -1; q <= 1; q += 2) { e_disque(s, X + q * 5, y - 23, 4, 4, COUL(252, 248, 255)); e_disque(s, X + q * 5 - 1, y - 22, 2, 2 + (o < 3), c2); } e_disque(s, X, y - 14, 4, 2 + (o < 3) * 2, COUL(60, 30, 80));
        break;
    }
    case 87: { // un drap, tout seul, et très vexé
        int o = (sinLerp((horloge * 360 + i * 8000) & 32767) * 4) >> 12; u16 so = COUL(120, 110, 160), pl = COUL(176, 168, 206);
        for (int j = 0; j < 40; j++) { int w = j < 14 ? 5 + j * 11 / 14 : 16 + (j - 14) / 4, d = (sinLerp((j * 1100 + horloge * 420) & 32767) * (j / 9)) >> 12; if (j > 34 && ((j + horloge / 6) & 1)) w -= 3; e_rect(s, x - w - 1 + d, y - 40 + j + o, 2 * w + 2, 1, so); e_rect(s, x - w + d, y - 40 + j + o, 2 * w, 1, c1); if (j > 16) for (int k = -1; k <= 1; k++) e_rect(s, x + k * 9 + d, y - 40 + j + o, 2, 1, pl); }
        for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 12; k++) e_disque(s, x + q * (14 + k), y - 24 - k / 2 + o, 4 - k / 5, 5 - k / 5, k > 9 ? so : c1); e_disque(s, x + q * 6, y - 28 + o, 3, 5, COUL(40, 20, 60)); e_disque(s, x + q * 6, y - 27 + o, 2, 2, c2); } e_disque(s, x, y - 18 + o, 4, 3, COUL(40, 20, 60));
        break;
    }
    case 88: { // le Grand Réveil : il est toujours l'heure
        x -= 6; int v = e->rage ? ((horloge & 2) ? 2 : -2) : ((horloge / 4) % 9 == 0); x += v; u16 so = COUL(80, 24, 36), or = COUL(240, 200, 96), cl = COUL(236, 140, 136);
        for (int q = -1; q <= 1; q += 2) { for (int k = 0; k < 14; k++) e_rect(s, x + q * (18 + k / 2) - 3, y + 6 + k, 6, 1, so); e_disque(s, x + q * 20, y - 58, 14, 11, so); e_disque(s, x + q * 20, y - 58, 13, 10, or); e_disque(s, x + q * 23, y - 61, 5, 3, COUL(255, 240, 190)); e_rect(s, x + q * 20 - 16, y - 51, 32, 3, so); }
        int m = (horloge / 3) & 1 ? 7 : -7; for (int k = 0; k < 16; k++) e_rect(s, x + m * k / 15 - 1, y - 48 - k, 3, 1, so); e_disque(s, x + m, y - 65, 5, 4, so);
        e_disque(s, x, y - 20, 36, 33, so); e_disque(s, x, y - 20, 35, 32, c1); e_disque(s, x - 14, y - 38, 9, 5, cl); e_disque(s, x, y - 20, 28, 26, so); e_disque(s, x, y - 20, 27, 25, COUL(252, 246, 230));
        for (int k = 0; k < 12; k++) { int a = k * 2730; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * 23) >> 12) - 1, y - 20 + ((sinLerp(a & 32767) * 21) >> 12) - 1, 3, 3, COUL(90, 50, 80)); }
        for (int k = 0; k < 18; k++) { int a = horloge * 200, b = horloge * 30; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * k) >> 12), y - 20 + ((sinLerp(a & 32767) * k) >> 12), 2, 2, so); if (k < 12) e_rect(s, x + ((sinLerp((b + 8192) & 32767) * k) >> 12) - 1, y - 20 + ((sinLerp(b & 32767) * k) >> 12) - 1, 3, 3, so); }
        for (int q = 0; q < 2; q++) { int X = x - 12 + q * 24; e_disque(s, X, y - 27, 7, 6, COUL(60, 24, 70)); e_disque(s, X - 1, y - 26, 4, 4, c2); e_disque(s, X - 2, y - 28, 1, 1, COUL(255, 255, 255)); for (int k = 0; k < 17; k++) e_rect(s, X - 8 + k, y - (q ? 36 + k / 3 : 42 - k / 3), 1, 3, so); }
        for (int k = 0; k < 7; k++) e_rect(s, x - 14 + k * 4, y - 9 + (k & 1) * 3, 4, 3, COUL(60, 24, 70));
        break;
    }
    case 89: { // le Tireur de fils : il ne se montre jamais ; il tient seulement les fils
        x -= 6; int o = (sinLerp((horloge * 230) & 32767) * 3) >> 12; u16 li = COUL(120, 60, 190), fi = COUL(220, 160, 255), ma = COUL(238, 232, 246);
        for (int j = -56; j < 24; j++) { int w = j < -30 ? 6 + (j + 56) * 16 / 26 : 22 + (j + 30) * 18 / 54, d = (sinLerp((j * 700 + horloge * 250) & 32767) * (j + 56) / 34) >> 12; e_rect(s, x - w - 1 + d, y + j, 2 * w + 2, 1, li); e_rect(s, x - w + d, y + j, 2 * w, 1, (j + 56) % 17 < 3 ? COUL(56, 34, 88) : c1); }
        e_disque(s, x, y - 40, 11, 12, COUL(8, 4, 16)); e_disque(s, x + 1, y - 33 + (horloge / 9) % 2, 5, 3 + (horloge / 9) % 2, COUL(200, 70, 130)); e_rect(s, x - 3, y - 33, 8, 1, COUL(255, 230, 250));                              // rien qu'une bouche
        for (int q = -1; q <= 1; q += 2) {
            int Y = y - 30 + q * o; for (int k = 0; k < 22; k++) e_disque(s, x + q * (18 + k), Y - k / 3, 6 - k / 6, 6 - k / 6, k > 20 ? li : c1);
            e_disque(s, x + q * 42, Y - 8, 6, 6, ma); for (int k = 0; k < 4; k++) { int X = x + q * 42 - 7 + k * 5; e_rect(s, X, Y - 6, 2, 9, ma); for (int j = 0; j < 40; j += 2) e_rect(s, X + ((sinLerp((j * 900 + horloge * 500 + k * 4000) & 32767) * 2) >> 12), Y + 3 + j, 1, 2, fi); }
            int Z = Y + 40; e_disque(s, x + q * 42, Z, 5, 5, COUL(70, 50, 100)); e_rect(s, x + q * 42 - 4, Z + 4, 8, 9, COUL(70, 50, 100)); e_rect(s, x + q * 42 - 8, Z + 5, 16, 2, COUL(70, 50, 100)); e_rect(s, x + q * 42 - 4, Z + 12, 2, 6, COUL(70, 50, 100)); e_rect(s, x + q * 42 + 2, Z + 12, 2, 6, COUL(70, 50, 100)); e_rect(s, x + q * 42 - 2, Z - 1, 1, 2, c2); e_rect(s, x + q * 42 + 1, Z - 1, 1, 2, c2);       // une marionnette
        }
        if (e->rage) for (int k = 0; k < 8; k++) { int a = horloge * 260 + k * 4096; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 44) >> 12), y - 24 + ((sinLerp(a & 32767) * 30) >> 12), 2, 2, fi); }
        break;
    }
    case 64: { // v0.53 : une scorie : ce qui reste quand l'étoile est partie
        int o = (horloge / 8 + i) % 4 < 2 ? 0 : 1; u16 so = COUL(40, 32, 44), br = COUL(255, 140, 60);
        static const s8 T[6][3] = { { -13, 2, 12 }, { 12, 3, 13 }, { 0, -4, 16 }, { -7, -15, 10 }, { 9, -13, 9 }, { 1, 8, 12 } };
        for (int k = 0; k < 6; k++) e_disque(s, x + T[k][0], y - 2 + T[k][1] + o, T[k][2] + 1, T[k][2], so);
        for (int k = 0; k < 6; k++) e_disque(s, x + T[k][0], y - 3 + T[k][1] + o, T[k][2] - 1, T[k][2] - 2, c1);
        for (int k = 0; k < 6; k++) e_disque(s, x + T[k][0] - 3, y - 7 + T[k][1] + o, T[k][2] / 3, T[k][2] / 4, COUL(136, 122, 140));
        for (int k = 0; k < 5; k++) { e_rect(s, x - 19 + k * 9, y + 5 - k % 2 * 5 + o, 6, 2, br); e_rect(s, x - 16 + k * 9, y + 7 - k % 2 * 5 + o, 2, 4, COUL(255, 210, 120)); }
        for (int q = 0; q < 2; q++) { e_disque(s, x - 9 + q * 14, y - 9 + o, 5, 4, COUL(20, 10, 26)); e_disque(s, x - 10 + q * 14, y - 9 + o, 3, 3, c2); e_rect(s, x - 11 + q * 14, y - 11 + o, 1, 2, COUL(255, 255, 255)); e_rect(s, x - 15 + q * 14, y - 15 + o + (q ? 0 : 1), 11, 3, so); }
        e_rect(s, x - 9, y - 1 + o, 14, 3, COUL(20, 10, 26));
        break;
    }
    case 65: { // un éteignoir : un chapeau de laiton qui n'aime pas la lumière
        int o = (sinLerp((horloge * 480 + i * 8000) & 32767) * 5) >> 12; y -= 6; u16 so = COUL(98, 64, 36), cl = COUL(248, 214, 140);
        for (int k = 0; k < 5; k++) { int v = (sinLerp((horloge * 520 + k * 5000) & 32767) * 3) >> 12; for (int j = 0; j < 14; j++) e_rect(s, x - 14 + k * 7 + v * j / 14 - (14 - j) / 4, y + 4 + j + o, (14 - j) / 2, 1, j < 6 ? COUL(70, 34, 110) : COUL(40, 18, 70)); }
        for (int j = 0; j < 34; j++) { int w = 3 + j / 2; e_rect(s, x - w - 1, y - 30 + j + o, 2 * w + 2, 1, so); e_rect(s, x - w, y - 30 + j + o, 2 * w, 1, c1); e_rect(s, x - w + 2, y - 30 + j + o, 2 + w / 3, 1, cl); }
        e_rect(s, x - 23, y + 3 + o, 46, 5, so); e_rect(s, x - 22, y + 3 + o, 44, 3, cl); e_disque(s, x, y - 33 + o, 4, 4, cl); e_disque(s, x, y - 33 + o, 2, 2, so);
        for (int q = 0; q < 2; q++) { e_disque(s, x - 8 + q * 12, y - 8 + o, 4, 5, COUL(24, 12, 34)); e_disque(s, x - 9 + q * 12, y - 8 + o, 2, 3, c2); }
        break;
    }
    case 66: { // des tenailles qui se croient des mâchoires
        int m = 4 + ((sinLerp((horloge * 700 + i * 9000) & 32767) * 5) >> 12); u16 so = COUL(48, 46, 66), cl = COUL(206, 210, 230);
        for (int q = -1; q <= 1; q += 2) {
            for (int k = 0; k < 26; k++) { int w = 6 - k / 8; e_disque(s, x + 8 + k, y - 8 + q * (k * (m + 6) / 26), w, w, so); e_disque(s, x + 8 + k, y - 9 + q * (k * (m + 6) / 26), w - 1, w - 1, k % 13 > 9 ? COUL(150, 70, 60) : c1); }
            for (int k = 0; k < 28; k++) { int a = k * 16384 / 28, X = x + 4 - (sinLerp(a) * 27 >> 12), Y = y - 8 + q * ((((4096 - sinLerp((a + 8192) & 32767)) * 9) >> 12) * 0 + (sinLerp((a * 2) & 32767) > 0 ? sinLerp((a * 2) & 32767) * 13 >> 12 : 0) + m * k / 28); e_disque(s, X, Y, 6 - k / 9, 6 - k / 9, so); e_disque(s, X, Y - 1, 5 - k / 9, 5 - k / 9, c1); e_rect(s, X - 1, Y - 4, 2, 1, cl); }
        }
        e_disque(s, x + 6, y - 8, 10, 10, so); e_disque(s, x + 6, y - 8, 8, 8, cl); e_disque(s, x + 6, y - 8, 6, 6, COUL(255, 244, 220)); e_disque(s, x + 3, y - 8, 3, 4, c2); e_rect(s, x + 2, y - 9, 2, 3, COUL(24, 12, 34)); e_rect(s, x - 3, y - 17, 17, 4, so);
        break;
    }
    case 67: { // le Grand Soufflet : il inspire, il inspire encore, et il n'est pas content
        int g = (sinLerp((horloge * (e->rage ? 620 : 300)) & 32767) * 7) >> 12; u16 so = COUL(60, 30, 30), cu = COUL(200, 150, 80), cl = COUL(196, 122, 84);
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 50; k++) { int h = 4; e_rect(s, x - 10 + k, y - 14 + q * (6 + k * (22 + g) / 50) - h / 2, 1, h + 2, so); e_rect(s, x - 10 + k, y - 14 + q * (6 + k * (22 + g) / 50) - h / 2, 1, h, k % 12 ? COUL(150, 102, 64) : cu); }
        for (int k = 0; k < 46; k++) { int h = 4 + k * (22 + g) / 50; int p = k % 9; e_rect(s, x - 9 + k, y - 14 - h + 3, 1, 2 * h - 4, p == 0 ? so : p < 4 ? cl : c1); }
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + 38, y - 14 + q * (27 + g) - 3, 16, 6, so); e_rect(s, x + 38, y - 14 + q * (27 + g) - 3, 16, 4, COUL(150, 102, 64)); e_disque(s, x + 54, y - 14 + q * (27 + g), 4, 4, cu); }
        for (int k = 0; k < 26; k++) { int w = 9 - k / 5; e_rect(s, x - 12 - k, y - 14 - w, 1, 2 * w, so); e_rect(s, x - 12 - k, y - 13 - w, 1, 2 * w - 2, k > 22 ? so : cu); e_rect(s, x - 12 - k, y - 12 - w, 1, 3, COUL(252, 220, 150)); }           // la tuyère
        if (g > 0) for (int k = 0; k < 6; k++) e_disque(s, x - 42 - k * 5 - g, y - 14 + ((sinLerp((k * 6000 + horloge * 500) & 32767) * (2 + k)) >> 12), 3 + k / 2, 2 + k / 2, k % 2 ? c2 : COUL(230, 200, 255));
        e_disque(s, x + 10, y - 22, 7, 7, COUL(255, 244, 220)); e_disque(s, x + 27, y - 24, 8, 8, COUL(255, 244, 220)); e_disque(s, x + 7, y - 21, 3, 4, c2); e_disque(s, x + 24, y - 23, 3, 5, c2); for (int k = 0; k < 14; k++) { e_rect(s, x + 3 + k, y - 32 + k / 3, 1, 3, so); e_rect(s, x + 20 + k, y - 29 - k / 3, 1, 3, so); }
        e_rect(s, x + 9, y - 5, 24, 4 + g / 3, COUL(30, 12, 22));
        break;
    }
    case 68: { // l'Enclume fâchée : elle a pris des coups toute sa vie
        int o = (horloge / 10) % 8 < 2 ? -3 : 0; u16 so = COUL(44, 44, 66), cl = COUL(198, 202, 226); x -= 4; y += o;
        e_rect(s, x - 24, y + 2, 50, 17, so); e_rect(s, x - 23, y + 2, 48, 14, c1); e_rect(s, x - 23, y + 2, 48, 3, cl); e_rect(s, x - 13, y - 13, 28, 16, so); e_rect(s, x - 12, y - 13, 26, 15, c1);
        for (int k = 0; k < 20; k++) e_rect(s, x - 31 - k, y - 41 + k / 3, 1, 22 - k, k > 17 ? so : c1);                          // la corne
        e_rect(s, x - 31, y - 43, 66, 31, so); e_rect(s, x - 31, y - 41, 64, 27, c1); e_rect(s, x - 31, y - 43, 66, 5, cl); e_rect(s, x + 26, y - 38, 5, 5, so);
        for (int k = 0; k < 6; k++) e_rect(s, x - 22 + k * 9, y - 42 + k % 2, 5, 1, c1);                                         // toutes les marques
        for (int q = 0; q < 2; q++) { e_disque(s, x - 12 + q * 20, y - 27, 8, 7, COUL(255, 244, 220)); e_disque(s, x - 14 + q * 20, y - 26, 4, 5, c2); e_rect(s, x - 16 + q * 20, y - 28, 2, 3, COUL(24, 12, 34)); for (int k = 0; k < 17; k++) e_rect(s, x - 21 + q * 21 + k, y - (q ? 32 + k / 3 : 38 - k / 3), 1, 4, so); }
        e_rect(s, x - 14, y - 17, 26, 3, so); for (int k = 0; k < 5; k++) e_rect(s, x - 12 + k * 5, y - 17, 3, 3, COUL(240, 238, 230));
        for (int k = 0; k < 8; k++) { int t = (horloge * 2 + k * 17) % 40; e_rect(s, x - 26 + k * 8, y - 46 - t / 2, 2, 2, t < 24 ? COUL(255, 200, 100) : COUL(200, 90, 50)); }
        break;
    }
    case 69: { // la Nuit vivante : une grande cape d'ombre, des mains, et la place d'un visage
        x -= 6; int v = (sinLerp((horloge * (e->rage ? 640 : 300)) & 32767) * 3) >> 12; u16 li = COUL(110, 50, 180);
        for (int j = -52; j < 22; j++) {
            int w = j < -34 ? 13 - (j + 40) * (j + 40) / 12 : 14 + (j + 34) * 24 / 56, d = (sinLerp((j * 700 + horloge * 260) & 32767) * (j + 52) / 26) >> 12; if (w < 1) continue;
            e_rect(s, x - w + d - 1, y + j, 2 * w + 2, 1, li); e_rect(s, x - w + d, y + j, 2 * w, 1, (j + 52) % 13 < 4 ? COUL(36, 22, 62) : c1);
        }
        for (int k = 0; k < 9; k++) { int h = 7 + (k * 5 + horloge / 7) % 6; for (int j = 0; j < h; j++) e_rect(s, x - 36 + k * 9 + j / 3, y + 20 + j, 8 - j * 8 / h, 1, c1); }
        for (int q = -1; q <= 1; q += 2) {                                                                                         // les mains
            int mx = x + q * (40 + v), my = y - 14 + q * v * 2;
            for (int k = 0; k < 18; k++) e_disque(s, x + q * (20 + k + k * v / 18), y - 22 + k / 2, 5 - k / 6, 5 - k / 6, c1);
            e_disque(s, mx, my, 8, 7, li); e_disque(s, mx, my, 7, 6, COUL(58, 36, 96)); for (int k = 0; k < 4; k++) for (int j = 0; j < 9; j++) e_rect(s, mx - 7 + k * 4 + q * j / 3, my + 5 + j, 3 - j / 4, 1, COUL(58, 36, 96));
        }
        e_disque(s, x, y - 40, 11, 10, COUL(10, 4, 20)); for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 5, y - 40, 3, 2, c2); e_rect(s, x + q * 5 - 1, y - 41, 2, 2, COUL(255, 240, 255)); }
        for (int k = 0; k < 10; k++) e_rect(s, x - 5 + k, y - 34 - (k < 2 || k > 7), 1, 1, c2);
        for (int k = 0; k < 7; k++) { int a = horloge * 170 + k * 4681; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 50) >> 12), y - 20 + ((sinLerp(a & 32767) * 30) >> 12), 2, 2, k % 2 ? c2 : COUL(255, 150, 70)); }                          // les braises qu'elle a volées
        break;
    }
    case 59: { // v0.52 : une comète qui a perdu son chemin
        for (int k = 0; k < 34; k++) { int o = (sinLerp((k * 1100 - horloge * 700 + i * 6000) & 32767) * (1 + k / 8)) >> 12, h = 18 - k / 2; if (h > 0) { e_rect(s, x + 6 + k, y - 12 + k / 5 - h / 2 + o, 1, h, k % 6 < 2 ? c2 : k < 14 ? COUL(170, 200, 255) : c1); if (h > 6) e_rect(s, x + 6 + k, y - 12 + k / 5 - h / 6 + o, 1, h / 3, COUL(230, 240, 255)); } }
        e_disque(s, x, y - 12, 15, 14, COUL(40, 40, 96)); e_disque(s, x, y - 12, 13, 12, c1); e_disque(s, x - 3, y - 15, 8, 7, COUL(190, 212, 255));
        for (int q = 0; q < 2; q++) { e_disque(s, x - 8 + q * 9, y - 12, 4, 4, COUL(16, 10, 36)); e_disque(s, x - 9 + q * 9, y - 12, 2, 3, c2); e_rect(s, x - 10 + q * 9, y - 14, 1, 2, COUL(255, 255, 255)); }
        e_rect(s, x - 6, y - 5, 6, 2 + horloge / 14 % 2, COUL(16, 10, 36));
        break;
    }
    case 60: { // une lunule : un tout petit croissant, de très mauvaise humeur
        int o = (sinLerp((horloge * 420 + i * 9000) & 32767) * 4) >> 12;
        for (int j = -19; j <= 19; j++) for (int k = -19; k <= 19; k++) {
            int d = k * k + j * j, e2 = (k - 9) * (k - 9) + (j + 3) * (j + 3);
            if (d <= 361 && e2 > 196) e_rect(s, x + k, y - 12 + j + o, 1, 1, d > 310 || e2 < 222 ? COUL(90, 70, 70) : k + j < -14 ? COUL(255, 250, 226) : j > 9 ? ui_melange(c1, COUL(70, 40, 90), 2, 3) : c1);
        }
        e_disque(s, x - 10, y - 14 + o, 3, 4, COUL(20, 10, 34)); e_disque(s, x - 10, y - 14 + o, 2, 2, c2); e_rect(s, x - 15, y - 20 + o, 9, 2, COUL(90, 70, 70)); e_rect(s, x - 11, y - 6 + o, 6, 2, COUL(60, 40, 60));
        for (int q = 0; q < 3; q++) { int a = horloge * 300 + q * 10922; e_disque(s, x + 7 + ((sinLerp((a + 8192) & 32767) * 13) >> 12), y - 13 + ((sinLerp(a & 32767) * 13) >> 12) + o, 2, 2, c2); }
        break;
    }
    case 61: { // un météore qui n'a pas demandé à voyager
        int o = (horloge / 9 + i) % 4 == 0 ? 2 : 0; u16 so = COUL(56, 40, 48), cl = COUL(176, 150, 132);
        for (int k = 0; k < 9; k++) { int a = k * 3640 + 700; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 13) >> 12), y - 9 + ((sinLerp(a & 32767) * 11) >> 12) + o, 11, 10, so); }
        for (int k = 0; k < 9; k++) { int a = k * 3640 + 700; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 12) >> 12), y - 10 + ((sinLerp(a & 32767) * 10) >> 12) + o, 10, 9, c1); }
        e_disque(s, x - 6, y - 18 + o, 9, 6, cl);
        static const s8 T[4][3] = { { 12, -17, 5 }, { 15, 2, 4 }, { -17, 3, 4 }, { 2, 7, 4 } };
        for (int k = 0; k < 4; k++) { e_disque(s, x + T[k][0], y + T[k][1] + o, T[k][2], T[k][2] - 1, so); e_disque(s, x + T[k][0] + 1, y + T[k][1] + 1 + o, T[k][2] - 2, T[k][2] - 2, ui_melange(so, c2, 2, 3)); }
        for (int q = 0; q < 2; q++) { e_disque(s, x - 11 + q * 13, y - 8 + o, 5, 5, COUL(255, 244, 220)); e_disque(s, x - 12 + q * 13, y - 7 + o, 2, 3, COUL(110, 30, 160)); e_rect(s, x - 17 + q * 13, y - 14 + o + q, 11, 3, so); }
        e_rect(s, x - 11, y + 2 + o, 13, 3, COUL(30, 16, 30)); for (int k = 0; k < 3; k++) e_rect(s, x - 9 + k * 4, y + 2 + o, 2, 2, COUL(240, 236, 226));
        break;
    }
    case 62: { // le Croissant affamé : une lune qui veut redevenir pleine
        int m = 3 + ((sinLerp((horloge * (e->rage ? 900 : 420)) & 32767) * 3) >> 12); x -= 8; y -= 16;
        for (int j = -36; j <= 36; j++) for (int k = -36; k <= 36; k++) {
            int d = k * k + j * j, gx = k + 20, gy = j < 0 ? j + m : j - m, e2 = gx * gx * 2 + gy * gy * 5;                      // la gueule, ouverte vers les héros
            if (d <= 1296 && (e2 > 1250 || k > 4)) e_rect(s, x + k, y + j, 1, 1, d > 1190 ? COUL(110, 84, 64) : k + j < -20 ? COUL(255, 252, 230) : j > 18 ? COUL(190, 160, 120) : c1);
        }
        for (int k = 0; k < 4; k++) { for (int q = 0; q < 6; q++) { e_rect(s, x - 26 + k * 7 + q / 3, y - 14 + k * 2 - m + q, 5 - q * 2 / 3, 1, COUL(255, 255, 250)); e_rect(s, x - 26 + k * 7 + q / 3, y + 14 - k * 2 + m - q, 5 - q * 2 / 3, 1, COUL(255, 255, 250)); } }
        static const s8 T[5][3] = { { 18, -14, 6 }, { 24, 6, 5 }, { 8, 22, 5 }, { 14, 12, 3 }, { 9, -28, 3 } };
        for (int k = 0; k < 5; k++) { e_disque(s, x + T[k][0], y + T[k][1], T[k][2], T[k][2], COUL(176, 146, 108)); e_disque(s, x + T[k][0] + 1, y + T[k][1] + 1, T[k][2] - 1, T[k][2] - 1, COUL(212, 190, 140)); }
        e_disque(s, x - 3, y - 22, 7, 7, COUL(24, 12, 40)); e_disque(s, x - 4, y - 22, 5, 5, c2); e_rect(s, x - 6, y - 25, 3, 7, COUL(255, 240, 255)); for (int k = 0; k < 16; k++) e_rect(s, x - 11 + k, y - 32 + k / 3, 1, 3, COUL(90, 64, 56));
        for (int q = 0; q < 5; q++) { int a = horloge * 260 + q * 6553; e_disque(s, x + ((sinLerp((a + 8192) & 32767) * 44) >> 12), y + ((sinLerp(a & 32767) * 40) >> 12), 2, 2, q % 2 ? c2 : COUL(255, 224, 130)); }                       // les étoiles qu'il n'a pas encore mangées
        break;
    }
    case 63: { // l'Éclipse : un disque de nuit, une couronne de feu violet, et un seul œil
        x -= 14; y -= 16; int bat = (sinLerp((horloge * (e->rage ? 800 : 340)) & 32767) * 3) >> 12;
        for (int k = 0; k < 24; k++) {
            int a = k * 1365 + horloge * 30, l = 40 + bat + (sinLerp((k * 5000 + horloge * 260) & 32767) * 6 >> 12) + (k % 2 ? 0 : 5), dx = sinLerp((a + 8192) & 32767), dy = sinLerp(a & 32767);
            for (int j = 28; j < l; j++) { int w = 1 + (l - j) / 3; e_rect(s, x + (dx * j >> 12) - w / 2, y + (dy * j >> 12) - w / 2, w, w, j < 33 ? COUL(255, 236, 255) : j < 39 ? c2 : COUL(120, 50, 190)); }
        }
        e_disque(s, x, y, 31, 31, COUL(255, 240, 255)); e_disque(s, x + 1, y + 1, 30, 30, c1); e_disque(s, x + 5, y + 5, 23, 23, COUL(16, 8, 32));
        for (int k = 0; k < 9; k++) { int a = k * 3640 + 400, r = 12 + k * 7 % 14; e_rect(s, x + ((sinLerp((a + 8192) & 32767) * r) >> 12), y + ((sinLerp(a & 32767) * r) >> 12), 1 + k % 2, 1 + k % 2, COUL(120, 100, 180)); }          // les étoiles avalées
        int h = horloge % 190 < 8 ? 1 : 9;
        e_disque(s, x - 6, y - 1, 15, h + 2, COUL(90, 40, 150)); e_disque(s, x - 6, y - 1, 13, h, COUL(255, 244, 250)); if (h > 1) { e_disque(s, x - 10, y - 1, 6, 8, c2); e_disque(s, x - 11, y - 1, 2, 7, COUL(16, 8, 32)); e_rect(s, x - 14, y - 6, 3, 3, COUL(255, 255, 255)); }
        break;
    }
    case 54: { // v0.51 : une épée que personne ne tient
        int a = (sinLerp((horloge * 420 + i * 9000) & 32767) * 9) >> 12, o = (sinLerp((horloge * 600 + i * 5000) & 32767) * 4) >> 12;
        for (int k = 0; k < 40; k++) { int w = k < 5 ? 1 + k / 2 : 4; e_rect(s, x - 26 + k - w / 2, y + 14 - k + o + a * k / 40, w + 3, 2, c1); e_rect(s, x - 26 + k - w / 2, y + 14 - k + o + a * k / 40, 2, 1, COUL(255, 255, 255)); }
        for (int k = -8; k <= 8; k++) e_rect(s, x + 14 + k, y - 26 + k + o + a, 4, 4, k < -5 || k > 5 ? c2 : COUL(226, 184, 90));
        for (int k = 0; k < 10; k++) e_rect(s, x + 16 + k, y - 28 - k + o + a, 4, 3, k % 3 ? COUL(110, 50, 70) : COUL(160, 80, 100));
        e_disque(s, x + 28, y - 39 + o + a, 4, 4, c2);
        e_disque(s, x - 2, y - 11 + o + a / 2, 5, 5, COUL(24, 14, 40)); e_disque(s, x - 2, y - 11 + o + a / 2, 3, 3, c2); e_rect(s, x - 3, y - 13 + o + a / 2, 1, 4, COUL(255, 240, 255));
        break;
    }
    case 55: { // un casque qui marche sur son panache
        int o = (horloge / 7 + i * 2) % 4 < 2 ? 0 : 2; u16 cl = COUL(196, 202, 226), so = COUL(64, 66, 92);
        for (int k = 0; k < 4; k++) e_rect(s, x - 16 + k * 9, y + 12 + (k + horloge / 7) % 2 * 3, 6, 8, COUL(80, 40, 100));
        e_disque(s, x, y - 6 + o, 22, 20, so); e_disque(s, x - 1, y - 7 + o, 20, 19, c1); e_disque(s, x - 7, y - 13 + o, 9, 9, cl);
        e_rect(s, x - 21, y + 2 + o, 42, 11, c1); e_rect(s, x - 21, y + 11 + o, 42, 3, so); e_rect(s, x - 21, y + 2 + o, 3, 10, cl);
        e_rect(s, x - 18, y - 9 + o, 33, 8, COUL(14, 8, 24)); e_rect(s, x - 3, y - 9 + o, 4, 24, COUL(226, 184, 90));
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x - 2 + q * 10, y - 5 + o, 4, 3, c2); e_rect(s, x - 3 + q * 10, y - 6 + o, 2, 2, COUL(255, 240, 255)); }
        for (int k = 0; k < 5; k++) e_rect(s, x - 14 + k * 7, y + 4 + o, 2, 6, COUL(14, 8, 24));
        for (int k = 0; k < 20; k++) e_rect(s, x - 6 + k, y - 28 - ((sinLerp((k * 900 + horloge * 90) & 32767) * 4) >> 12) + k * k / 20 + o, 4, 9 - k / 4, k % 5 ? COUL(170, 40, 70) : COUL(226, 90, 110));
        break;
    }
    case 56: { // un étendard qui appelle encore à l'assaut
        for (int k = 0; k < 58; k++) e_rect(s, x + 18, y - 38 + k, 4, 1, k % 9 ? COUL(130, 92, 62) : COUL(90, 60, 44));
        e_disque(s, x + 20, y - 41, 4, 4, COUL(226, 184, 90));
        for (int k = 0; k < 40; k++) {
            int o = (sinLerp((k * 700 - horloge * 420 + i * 6000) & 32767) * (2 + k / 6)) >> 12, h = 30 - (k > 30 ? (k - 30) * 2 : 0) - (k % 7 == 6 && k > 14 ? 5 : 0);
            e_rect(s, x + 17 - k, y - 35 + o + k / 8, 1, h, (k + 40 - horloge / 5 % 40) % 13 < 3 ? COUL(200, 80, 96) : c1);
            if (k % 11 == 8) e_rect(s, x + 17 - k, y - 24 + o, 2, 5, COUL(20, 10, 30));
        }
        int o = (sinLerp((14 * 700 - horloge * 420 + i * 6000) & 32767) * 4) >> 12;
        for (int q = 0; q < 2; q++) { e_disque(s, x + 8 - q * 13, y - 23 + o, 5, 5, COUL(255, 246, 220)); e_disque(s, x + 7 - q * 13, y - 23 + o, 2, 3, COUL(110, 30, 160)); }
        e_rect(s, x - 5, y - 13 + o, 13, 3 + horloge / 12 % 2 * 2, COUL(20, 10, 30));
        break;
    }
    case 57: { // le Bélier de guerre : une poutre, des roues, et une tête de fer très têtue
        int c = (sinLerp((horloge * (e->rage ? 700 : 380)) & 32767) * 9) >> 12; u16 fe = COUL(126, 130, 160), cl = COUL(204, 208, 230);
        for (int q = 0; q < 2; q++) { e_disque(s, x - 6 + q * 34, y + 12, 11, 11, COUL(60, 36, 28)); e_disque(s, x - 6 + q * 34, y + 12, 8, 8, c1); e_disque(s, x - 6 + q * 34, y + 12, 3, 3, fe); }
        for (int q = 0; q < 2; q++) for (int k = 0; k < 44; k++) e_rect(s, x - 6 + q * 34 + (q ? -k / 5 : k / 5), y + 6 - k, 5, 1, k % 11 ? c1 : COUL(70, 44, 32));
        for (int k = 0; k < 44; k++) e_rect(s, x - 8 + k, y - 46 + (k < 22 ? -k / 3 : -(44 - k) / 3), 1, 8, k % 7 ? COUL(150, 104, 66) : COUL(90, 58, 40));                             // le toit
        e_rect(s, x - 16 - c, y - 17, 52, 13, COUL(90, 58, 40)); e_rect(s, x - 16 - c, y - 17, 52, 4, COUL(160, 112, 72)); for (int k = 0; k < 4; k++) e_rect(s, x - 8 + k * 13 - c, y - 18, 4, 15, fe);
        for (int q = 0; q < 2; q++) for (int k = 0; k < 18; k++) e_rect(s, x + 4 + q * 20 - c * (18 - (17 - k)) / 18, y - 35 + k, 2, 1, k % 3 ? fe : cl);
        x -= 24 + c; y -= 11;                                                                       // la tête
        e_disque(s, x, y, 16, 14, fe); e_disque(s, x - 3, y - 4, 10, 8, cl); e_disque(s, x - 11, y + 5, 9, 8, fe); e_rect(s, x - 17, y + 4, 3, 3, COUL(24, 14, 40));
        for (int k = 0; k < 26; k++) { int a = k * 1100; e_disque(s, x + 6 + ((sinLerp((a + 8192) & 32767) * (13 - k / 3)) >> 12), y - 8 + ((sinLerp(a & 32767) * (12 - k / 3)) >> 12), 4 - k / 9, 4 - k / 9, k % 4 ? COUL(226, 184, 90) : COUL(160, 116, 50)); }
        e_disque(s, x - 7, y - 3, 4, 4, COUL(255, 246, 220)); e_disque(s, x - 8, y - 3, 2, 3, c2); e_rect(s, x - 13, y - 9, 11, 3, COUL(60, 62, 90));
        break;
    }
    case 58: { // la Grande Mêlée : toutes les armes de la plaine, tous les cris, et personne
        x -= 14;
        for (int k = 0; k < 14; k++) {
            int a = k * 2340 + horloge * 40, r = 30 + (k * 5) % 11, dx = (sinLerp((a + 8192) & 32767) * r) >> 12, dy = (sinLerp(a & 32767) * r) >> 12;
            for (int j = 5; j <= 12; j++) e_rect(s, x + dx * j / 12 - 1, y - 14 + dy * j / 12 - 1, j < 7 ? 5 : 3, 3, j < 6 ? COUL(226, 184, 90) : k % 3 ? COUL(200, 206, 228) : COUL(150, 154, 184));
        }
        e_disque(s, x, y - 14, 24, 22, COUL(62, 60, 88)); e_disque(s, x - 1, y - 15, 22, 20, c1);
        static const s8 B[5][3] = { { -13, -22, 7 }, { 11, -25, 8 }, { 15, -5, 7 }, { -2, 2, 8 }, { -17, -6, 6 } };                                     // des boucliers
        for (int k = 0; k < 5; k++) { e_disque(s, x + B[k][0], y + B[k][1], B[k][2], B[k][2], COUL(210, 214, 234)); e_disque(s, x + B[k][0], y + B[k][1], B[k][2] - 2, B[k][2] - 2, k % 2 ? COUL(150, 40, 60) : COUL(56, 80, 150)); e_disque(s, x + B[k][0], y + B[k][1], 2, 2, COUL(226, 184, 90)); }
        e_rect(s, x - 14, y - 19, 28, 10, COUL(16, 8, 26));
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 7, y - 14, 5, 4, c2); e_rect(s, x + q * 7 - 1 + (horloge / 40 % 3 - 1) * 2, y - 16, 3, 4, COUL(255, 240, 255)); }
        for (int k = 0; k < 7; k++) e_rect(s, x - 12 + k * 4, y - 3 + (k + horloge / 8) % 2 * 2, 3, 5, COUL(226, 228, 240));
        e_rect(s, x - 1, y - 62, 3, 28, COUL(130, 92, 62)); for (int k = 0; k < 18; k++) e_rect(s, x - 2 - k, y - 61 + ((sinLerp((k * 1500 - horloge * 500) & 32767) * 3) >> 12), 1, 12 - k / 5, k % 6 ? COUL(150, 40, 60) : c2);
        break;
    }
    case 49: { // v0.50 : une rose qui a faim
        int p = (sinLerp((horloge * 380 + i * 7000) & 32767) * 6) >> 12, o = (horloge / 10 + i) % 4 == 0;
        for (int k = 0; k < 26; k++) { e_rect(s, x + p * (26 - k) / 26 + (k * k) % 5 / 3, y - 8 + k, 4, 1, COUL(58, 110, 62)); if (k % 6 == 3) e_rect(s, x - 3 + p * (26 - k) / 26, y - 8 + k, 3, 1, COUL(236, 226, 190)); }
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 10; k++) e_rect(s, x + q * (4 + k), y + 6 - k / 2 + k * k / 14, 3, 4 - k / 4, COUL(76, 140, 74));
        x += p;
        for (int k = 0; k < 7; k++) { int a = k * 4681 + horloge * 20; e_disque(s, x + ((sinLerp(a & 32767) * 12) >> 12), y - 20 + ((sinLerp((a + 8192) & 32767) * 11) >> 12), 8, 8, k % 2 ? c1 : COUL(220, 76, 96)); }
        e_disque(s, x, y - 20, 12, 11, COUL(236, 110, 124)); e_disque(s, x, y - 15, 8, 4 + o * 2, COUL(50, 10, 40));
        for (int k = 0; k < 4; k++) { e_rect(s, x - 7 + k * 4, y - 19 - o, 2, 3, COUL(255, 255, 240)); e_rect(s, x - 5 + k * 4, y - 13 + o, 2, 3, COUL(255, 255, 240)); }
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 6, y - 26, 3, 4, COUL(255, 246, 220)); e_disque(s, x + q * 6, y - 26, 1, 2, COUL(110, 30, 160)); }
        break;
    }
    case 50: { // une guêpe
        int b = horloge / 2 % 2, o = (sinLerp((horloge * 900 + i * 8000) & 32767) * 4) >> 12;
        for (int q = 0; q < 2; q++) e_disque(s, x + 2 + q * 10, y - 17 + o - b * 3, 10, 5 - b * 2, COUL(210, 214, 240));
        for (int k = 0; k < 26; k++) { int h = k < 16 ? 10 - (k - 8) * (k - 8) / 14 : 9 - (k - 16); e_rect(s, x - 2 + k, y - h + 2 + o + k / 4, 1, h * 2, k % 8 < 4 ? c2 : c1); }
        e_rect(s, x + 24, y + 8 + o, 7, 2, COUL(240, 240, 255));
        e_disque(s, x - 9, y - 3 + o, 9, 8, c1); e_disque(s, x - 12, y - 5 + o, 4, 5, COUL(255, 246, 220)); e_disque(s, x - 13, y - 5 + o, 2, 2, COUL(130, 30, 180));
        for (int k = 0; k < 6; k++) e_rect(s, x - 13 - k, y - 13 - k + o, 2, 2, c1);
        break;
    }
    case 51: { // un hérisson de ronces
        int o = (horloge / 9 + i * 2) % 4 == 0;
        for (int k = 0; k < 17; k++) { int a = 16384 + k * 1024 - 0; int dx = (sinLerp((a + 8192) & 32767) * (27 + k % 2 * 4)) >> 12, dy = (sinLerp(a & 32767) * (24 + k % 2 * 4)) >> 12; for (int j = 6; j <= 10; j++) e_rect(s, x + 3 + dx * j / 10, y + 8 + dy * j / 10, 3, 3, j > 8 ? COUL(236, 226, 190) : COUL(50, 70, 48)); }
        e_disque(s, x + 3, y + 2, 21, 15, c1); e_rect(s, x - 17, y + 8, 42, 9, c1); e_disque(s, x - 14, y + 8 - o, 10, 8, COUL(196, 160, 124));
        e_disque(s, x - 23, y + 9 - o, 3, 3, COUL(40, 20, 40)); e_disque(s, x - 15, y + 4 - o, 3, 3, COUL(255, 246, 220)); e_rect(s, x - 16, y + 4 - o, 2, 3, COUL(110, 30, 160));
        e_disque(s, x + 8, y - 4, 4, 4, COUL(214, 60, 84)); e_disque(s, x + 16, y + 3, 3, 3, COUL(214, 60, 84));
        for (int k = 0; k < 3; k++) e_rect(s, x - 11 + k * 12, y + 16, 6, 4, COUL(150, 116, 90));
        break;
    }
    case 52: { // le Chevalier d'épines : une armure, et rien dedans que des ronces
        x -= 8;
        int b = (sinLerp((horloge * 260) & 32767) * 2) >> 12, e2 = (sinLerp((horloge * 340) & 32767) * 5) >> 12;
        u16 cl = COUL(214, 218, 236), so = COUL(92, 94, 124), ve = COUL(60, 110, 64);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x + q * 9 - 5, y + 2, 10, 20, so); e_rect(s, x + q * 9 - 5, y + 2, 4, 20, c1); }
        for (int k = 0; k < 26; k++) { int w = k < 8 ? 19 : 19 - (k - 8) / 3; e_rect(s, x - w, y - 24 + k + b, w * 2, 1, c1); e_rect(s, x - w, y - 24 + k + b, w / 2, 1, cl); e_rect(s, x + w - 5, y - 24 + k + b, 5, 1, so); }
        for (int k = 0; k < 30; k++) e_rect(s, x - 15 + k, y - 12 + b + ((sinLerp((k * 2400 + horloge * 60) & 32767) * 7) >> 12), 3, 3, k % 6 == 0 ? COUL(236, 226, 190) : ve);
        e_disque(s, x + 4, y - 14 + b, 5, 5, COUL(200, 44, 70)); e_disque(s, x + 4, y - 14 + b, 2, 2, COUL(250, 130, 150));
        for (int q = -1; q <= 1; q += 2) e_disque(s, x + q * 20, y - 20 + b, 8, 7, q < 0 ? cl : c1);
        e_disque(s, x, y - 36 + b, 13, 13, c1); e_disque(s, x - 3, y - 38 + b, 9, 9, cl); e_rect(s, x - 11, y - 38 + b, 22, 6, COUL(16, 8, 26));
        for (int q = -1; q <= 1; q += 2) e_rect(s, x + q * 5 - 2, y - 37 + b, 5, 3, c2);
        for (int k = 0; k < 12; k++) e_rect(s, x + k - 1 + k * k / 20, y - 50 - k / 3 + b + k * k / 12, 4, 5, k % 4 ? COUL(200, 44, 70) : ve);
        for (int k = 0; k < 46; k++) e_rect(s, x - 26 - k / 2, y - 6 - k + e2 + b, k < 8 ? 5 : 4, 2, k < 6 ? COUL(150, 100, 60) : k == 8 ? COUL(230, 190, 90) : k % 7 == 0 ? ve : cl);        // l'épée
        e_rect(s, x - 36, y - 16 + e2 + b, 14, 3, COUL(230, 190, 90));
        break;
    }
    case 53: { // la Mère des Ronces : une couronne d'épines autour d'une rose violette
        x -= 14;
        for (int k = 0; k < 7; k++) {
            int d = k % 2 ? 1 : -1, w = (sinLerp((horloge * 300 + k * 5000) & 32767) * 7) >> 12;
            for (int j = 0; j < 34; j++) { int px = x + d * (6 + j * (4 + k) / 6) + ((sinLerp((j * 900 + k * 4000 + horloge * 160) & 32767) * 5) >> 12), py = y + 14 - j * (3 + k % 3) / 3 + w * j / 34; e_rect(s, px, py, 5 - j / 9, 4 - j / 12, j % 7 == 3 ? COUL(236, 226, 190) : k % 3 ? c1 : COUL(92, 134, 86)); }
        }
        e_disque(s, x, y + 6, 26, 14, c1);
        for (int k = 0; k < 9; k++) { int a = k * 3641 + horloge * 30; e_disque(s, x + ((sinLerp(a & 32767) * 17) >> 12), y - 18 + ((sinLerp((a + 8192) & 32767) * 15) >> 12), 10, 10, k % 2 ? COUL(122, 40, 160) : COUL(156, 70, 200)); }
        e_disque(s, x, y - 18, 17, 15, COUL(190, 120, 226)); e_disque(s, x, y - 17, 13, 11, COUL(232, 206, 240));
        for (int q = -1; q <= 1; q += 2) { bool f = horloge % 110 < 6; e_disque(s, x + q * 6, y - 20, 4, f ? 1 : 4, COUL(70, 20, 100)); if (!f) e_disque(s, x + q * 6, y - 20, 2, 2, c2); e_rect(s, x + q * 6 - 4, y - 27 + (q > 0 ? 0 : 0), 8, 2, COUL(110, 40, 140)); }
        e_rect(s, x - 5, y - 11, 10, 2, COUL(110, 30, 90));
        for (int k = -3; k <= 3; k++) { int h = 12 - (k < 0 ? -k : k) * 2 + (k & 1 ? 0 : 4); e_rect(s, x + k * 6 - 1, y - 34 - h, 3, h, COUL(230, 190, 90)); e_rect(s, x + k * 6 - 1, y - 36 - h, 3, 3, k & 1 ? c2 : COUL(214, 60, 84)); }
        e_rect(s, x - 20, y - 36, 41, 4, COUL(230, 190, 90));
        break;
    }
    case 44: { // v0.49 : une cloche fêlée qui se balance
        int p = (sinLerp((horloge * 700 + i * 6000) & 32767) * 7) >> 12;
        for (int k = 0; k < 30; k++) { int w = k < 5 ? 5 + k : k < 22 ? 10 + (k - 5) / 4 : 14 + (k - 22); e_rect(s, x - w + p * k / 30, y - 24 + k, w * 2, 1, k > 26 ? COUL(226, 184, 96) : c1); e_rect(s, x - w + 3 + p * k / 30, y - 24 + k, 3, 1, COUL(240, 206, 130)); }
        for (int k = 0; k < 14; k++) e_rect(s, x + 6 + p * (16 + k) / 30 - k % 4, y - 8 + k, 2, 1, COUL(40, 20, 30));                  // la fêlure
        e_disque(s, x + p * 2, y + 9, 4, 4, COUL(90, 62, 36)); e_rect(s, x - 3, y - 29, 6, 6, COUL(90, 62, 36));
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 6 + p / 2, y - 9, 4, 4, COUL(255, 246, 220)); e_disque(s, x + q * 6 + p / 2, y - 9, 2, 2, COUL(110, 30, 160)); }
        break;
    }
    case 45: { // un tambour qui n'a plus besoin de personne
        int b = horloge / 6 % 4 == 0 ? 2 : 0;
        for (int k = 0; k < 26; k++) { int w = 20 - (k < 13 ? k : 25 - k) / 4; e_rect(s, x - w, y - 12 + k + b, w * 2, 1, c1); }
        for (int k = 0; k < 6; k++) for (int j = 0; j < 22; j++) e_rect(s, x - 18 + k * 7 + (j < 11 ? j : 22 - j) / 3, y - 9 + j + b, 1, 1, COUL(240, 214, 140));
        e_disque(s, x, y - 13 + b, 21, 6, COUL(244, 230, 200)); e_disque(s, x, y - 13 + b, 17, 4, COUL(226, 206, 168));
        for (int q = -1; q <= 1; q += 2) {
            e_disque(s, x + q * 8, y - 1 + b, 5, 5, COUL(255, 246, 220)); e_disque(s, x + q * 8, y - 1 + b, 2, 3, COUL(110, 30, 160));
            int h = (horloge / 6 + (q > 0) * 2) % 4 * 4; for (int k = 0; k < 14; k++) e_rect(s, x + q * (10 + k), y - 20 - h - k / 3, 2, 2, COUL(120, 84, 56));
            e_disque(s, x + q * 9, y - 19 - h, 3, 3, c2);
        }
        for (int k = 0; k < 5; k++) e_rect(s, x - 9 + k * 4, y + 7 + b + k % 2, 3, 3, COUL(24, 12, 30));
        break;
    }
    case 46: { // une fausse note
        int o = (sinLerp((horloge * 620 + i * 9000) & 32767) * 4) >> 12;
        e_disque(s, x - 7, y + 4 + o, 11, 8, c2); e_disque(s, x - 7, y + 4 + o, 10, 7, c1);
        e_rect(s, x + 1, y - 26 + o, 3, 31, c1); e_rect(s, x + 3, y - 26 + o, 1, 31, c2);
        for (int k = 0; k < 15; k++) e_rect(s, x + 4 + k * 3 / 4, y - 26 + k + o + (horloge / 5 + k) % 2, 4 - k / 5, 5, k % 5 ? c1 : c2);
        for (int q = 0; q < 2; q++) { e_disque(s, x - 11 + q * 8, y + 2 + o, 3, 3, COUL(255, 246, 220)); e_rect(s, x - 11 + q * 8, y + 2 + o, 2, 2, COUL(110, 30, 160)); }
        e_rect(s, x - 11, y + 8 + o, 8, 2, COUL(255, 246, 220));
        break;
    }
    case 47: { // le Métronome
        x -= 8;
        int a = (sinLerp((horloge * (e->rage ? 760 : 420)) & 32767) * 26) >> 12;
        for (int k = 0; k < 58; k++) { int w = 9 + k * 17 / 58; e_rect(s, x - w, y - 42 + k, w * 2, 1, k < 3 || k > 53 ? COUL(226, 184, 96) : k % 9 == 0 ? COUL(96, 54, 36) : c1); e_rect(s, x + w - 4, y - 42 + k, 4, 1, COUL(80, 44, 32)); }
        for (int k = 0; k < 40; k++) { int w = 5 + k * 11 / 40; e_rect(s, x - w, y - 34 + k, w * 2, 1, COUL(250, 238, 206)); if (k % 5 == 0) e_rect(s, x - 4, y - 34 + k, 8, 1, COUL(150, 110, 80)); }
        for (int k = 0; k < 52; k++) e_rect(s, x - 1 + a * k / 52, y + 4 - k, 3, 1, COUL(60, 60, 84));                                  // le balancier
        e_disque(s, x + a * 36 / 52, y - 32, 6, 5, c2); e_disque(s, x + a * 36 / 52, y - 32, 3, 2, COUL(255, 240, 255));
        for (int q = -1; q <= 1; q += 2) { e_disque(s, x + q * 8, y - 8, 5, 5, COUL(255, 255, 255)); e_rect(s, x + q * 8 - 1 + (a > 0 ? 1 : -2), y - 10, 3, 5, COUL(110, 30, 160)); e_rect(s, x + q * 8 - 5, y - 16 + (q * a > 0 ? 2 : 0), 10, 2, COUL(70, 36, 30)); }
        e_rect(s, x - 6, y + 2, 12, 3, COUL(70, 36, 30));
        e_rect(s, x - 30, y + 16, 60, 5, COUL(226, 184, 96)); e_rect(s, x - 30, y + 20, 60, 2, COUL(120, 84, 40));
        break;
    }
    case 48: { // le Grand Vacarme : des pavillons, des tuyaux, et bien trop de bouches
        x -= 14;
        int g = (horloge / 6) % 4; g = g < 2 ? g : 4 - g;
        for (int k = 0; k < 5; k++) { int h = 26 + (k * 7) % 17; e_rect(s, x - 22 + k * 11, y - 22 - h + g, 8, h, k % 2 ? c1 : COUL(150, 106, 48)); e_rect(s, x - 21 + k * 11, y - 22 - h + g, 2, h, COUL(250, 216, 140)); e_rect(s, x - 24 + k * 11, y - 24 - h + g, 12, 4, COUL(250, 216, 140)); }
        e_disque(s, x, y - 8, 31, 24, COUL(120, 82, 40)); e_disque(s, x - 1, y - 9, 29, 22, c1);
        static const s8 P[3][3] = { { -27, -12, 12 }, { 2, 6, 15 }, { 25, -16, 10 } };                                             // trois pavillons
        for (int k = 0; k < 3; k++) {
            int r = P[k][2] + ((horloge / 6 + k) % 3 == 0);
            e_disque(s, x + P[k][0], y + P[k][1], r, r, COUL(250, 216, 140)); e_disque(s, x + P[k][0], y + P[k][1], r - 2, r - 2, COUL(64, 24, 70)); e_disque(s, x + P[k][0], y + P[k][1], r - 6, r - 6, c2);
            for (int q = 0; q < 5; q++) e_rect(s, x + P[k][0] - r / 2 + q * r / 5, y + P[k][1] - r + 3, 2, 3, COUL(255, 250, 230));
        }
        for (int q = 0; q < 2; q++) { e_disque(s, x - 9 + q * 18, y - 22, 6, 6, COUL(255, 255, 255)); e_disque(s, x - 10 + q * 18, y - 21, 3, 3, COUL(110, 30, 160)); }
        for (int k = 0; k < 3; k++) { int r = (horloge / 2 + k * 14) % 42; if (r > 8) for (int q = -2; q <= 2; q++) e_rect(s, x - 28 - r, y - 12 + q * r / 4, 2, 4, c2); }     // le bruit
        break;
    }
    case 39: { // v0.48 : une ombrelle qui tourne sur elle-même
        int v = horloge / 3 + i * 5;
        for (int k = 0; k < 15; k++) {                                                              // la toile
            int w = 6 + k * 3 / 2; if (w > 25) w = 25;
            for (int q = -w; q < w; q += 2) e_rect(s, x + q, y - 20 + k, 2, 1, ((q + 40) / 7 + v) % 2 ? c1 : COUL(224, 200, 190));
        }
        for (int q = -3; q <= 3; q++) e_disque(s, x + q * 7, y - 6 + (q + v) % 2, 3, 3, c2);
        e_rect(s, x - 1, y - 24, 3, 5, COUL(230, 180, 90)); e_rect(s, x - 1, y - 5, 3, 24, COUL(120, 80, 56)); e_rect(s, x - 7, y + 17, 8, 3, COUL(120, 80, 56));
        for (int k = -1; k <= 1; k += 2) { e_disque(s, x + k * 7, y - 11, 4, 4, COUL(255, 246, 220)); e_disque(s, x + k * 7 - 1, y - 11, 2, 2, COUL(110, 30, 160)); }
        break;
    }
    case 40: { // une carpe qui nage dans la brume
        for (int k = 0; k < 40; k++) {
            int o = (sinLerp((horloge * 500 + k * 900 + i * 4000) & 32767) * 3) >> 12, h = k < 12 ? 5 + k * 3 / 4 : k < 30 ? 14 - (k - 12) / 2 : 5 + (k - 30) * 3 / 2;
            e_rect(s, x - 20 + k, y - h + o, 1, h * 2, k % 9 < 3 && k > 9 && k < 30 ? c2 : k > 30 ? COUL(150, 120, 200) : c1);
        }
        int o = (sinLerp((horloge * 500 + i * 4000) & 32767) * 3) >> 12;
        e_disque(s, x - 12, y - 3 + o, 4, 4, COUL(255, 255, 255)); e_disque(s, x - 13, y - 3 + o, 2, 2, COUL(110, 30, 160));
        e_rect(s, x - 24, y + 3 + o, 6, 1, COUL(240, 240, 250)); e_rect(s, x - 25, y + 6 + o, 6, 1, COUL(240, 240, 250));
        break;
    }
    case 41: { // trois bambous qui grincent
        for (int k = -1; k <= 1; k++) {
            int p = (sinLerp((horloge * 260 + k * 5000 + i * 3000) & 32767) * 5) >> 12;
            for (int j = 0; j < 44; j++) e_rect(s, x + k * 13 - 5 + p * j / 44, y + 18 - j - (k ? 0 : 6), 10, 1, j % 14 == 0 ? COUL(24, 44, 40) : j % 14 == 1 ? COUL(130, 176, 130) : c1);
            e_rect(s, x + k * 13 - 4 + p, y - 26 - (k ? 0 : 6), 3, 40, COUL(92, 136, 98));
            for (int j = 0; j < 4; j++) e_rect(s, x + k * 13 + 5 + p + j * 2, y - 18 + j - k * 4, 5 - j, 2, COUL(120, 170, 100));
        }
        e_disque(s, x - 6, y - 10, 5, 5, COUL(255, 246, 220)); e_disque(s, x + 8, y - 10, 5, 5, COUL(255, 246, 220));
        e_disque(s, x - 7, y - 10, 2, 3, c2); e_disque(s, x + 7, y - 10, 2, 3, c2);
        for (int k = 0; k < 6; k++) e_rect(s, x - 10 + k * 4, y + 1 + (k + horloge / 10) % 2 * 2, 3, 3, COUL(20, 14, 34));
        break;
    }
    case 42: { // le Tigre de papier : des plis, des rayures d'encre, et beaucoup de bruit
        x -= 12;
        int b = (horloge / 8) % 4 == 1; u16 ombre = COUL(206, 184, 150), encre = COUL(40, 24, 66);
        for (int k = 0; k < 34; k++) e_rect(s, x + k, y - 14 + (k > 26 ? k - 26 : 0), 1, 26 - (k > 26 ? (k - 26) * 2 : 0), k % 10 < 5 ? c1 : ombre);        // le corps plié
        for (int k = 0; k < 4; k++) e_rect(s, x + 5 + k * 7, y - 14, 3, 12 - k, encre);
        for (int k = 0; k < 2; k++) for (int j = 0; j < 12; j++) e_rect(s, x + 3 + k * 20 - j / 4, y + 8 + j, 8, 1, j % 6 < 3 ? c1 : ombre);
        for (int k = 0; k < 14; k++) e_rect(s, x + 32 + k / 2, y - 16 - k, 5, 2, k / 3 % 2 ? encre : c1);                                            // la queue
        for (int k = 0; k < 30; k++) { int w = k < 6 ? 14 + k : k < 22 ? 20 : 20 - (k - 22) * 2; e_rect(s, x - 12 - w, y - 34 + k + b, w * 2, 1, k % 12 < 7 ? c1 : ombre); }   // la tête
        for (int q = -1; q <= 1; q += 2) for (int k = 0; k < 9; k++) e_rect(s, x - 12 + q * 13 - k / 2 - 1, y - 43 + k + b, k + 2, 1, k < 7 ? c1 : c2);
        for (int k = -1; k <= 1; k++) e_rect(s, x - 13 + k * 7, y - 34 + b, 3, 8 - (k ? 3 : 0), encre);
        for (int q = -1; q <= 1; q += 2) { e_rect(s, x - 12 + q * 16 - 4, y - 18 + b, 8, 2, encre); e_rect(s, x - 12 + q * 8 - 4, y - 23 + b, 8, 5, COUL(255, 255, 240)); e_rect(s, x - 12 + q * 8 - 1, y - 23 + b, 3, 5, c2); }
        e_rect(s, x - 15, y - 15 + b, 6, 3, encre); e_rect(s, x - 22, y - 10 + b, 20, 5 + b * 2, COUL(110, 30, 60));
        for (int k = 0; k < 5; k++) e_rect(s, x - 21 + k * 4, y - 10 + b, 2, 3, COUL(255, 255, 255));
        break;
    }
    case 43: { // la Grande Brume : elle n'a pas de visage, alors elle en essaie plusieurs
        x -= 14;
        for (int k = 0; k < 11; k++) {
            int a = horloge * 90 + k * 2978, dx = (sinLerp(a & 32767) * (24 + k % 3 * 5)) >> 12, dy = (sinLerp((a * 2 + k * 5000) & 32767) * 12) >> 12;
            e_disque(s, x + dx, y - 14 + dy, 15 - k % 4, 12 - k % 3, k % 3 ? c1 : COUL(178, 184, 210));
        }
        e_disque(s, x, y - 16, 24, 22, COUL(228, 232, 242));
        int f = (horloge / 90) % 3, d = (horloge % 90) < 8 ? 3 : 0;
        for (int q = -1; q <= 1; q += 2) {
            e_disque(s, x + q * 9, y - 20, f == 1 ? 5 : 4, d ? 1 : f == 2 ? 3 : 6, COUL(60, 40, 96));
            if (!d) e_disque(s, x + q * 9, y - 20, 2, 2, c2);
        }
        if (f == 0) e_rect(s, x - 6, y - 7, 12, 2, COUL(60, 40, 96)); else e_disque(s, x, y - 6, f == 1 ? 4 : 7, f == 1 ? 5 : 2, COUL(60, 40, 96));
        for (int k = 0; k < 4; k++) e_rect(s, x - 34 + k * 19 + (horloge / 7 + k * 5) % 9, y + 10 + k % 2 * 4, 18, 3, k % 2 ? c1 : COUL(238, 240, 248));
        break;
    }
    case 33: { // v0.46 : une lettre qui a perdu son mot (A, E ou K)
        static const u8 L[3][7] = { { 0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11 }, { 0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F }, { 0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11 } };
        for (int b = 1; b >= 0; b--)
            for (int j = 0; j < 7; j++)
                for (int k = 0; k < 5; k++)
                    if (L[i % 3][j] >> (4 - k) & 1) e_rect(s, x - 13 + k * 5 + b * 2 + ((horloge / 7 + j) % 4 == 0), y - 17 + j * 5 + b * 2, 5, 5, b ? COUL(10, 6, 20) : j < 2 ? c2 : c1);
        e_disque(s, x - 5, y - 2, 3, 3, COUL(255, 255, 255)); e_disque(s, x + 5, y - 2, 3, 3, COUL(255, 255, 255));
        e_rect(s, x - 5, y - 2, 2, 2, COUL(20, 10, 40)); e_rect(s, x + 5, y - 2, 2, 2, COUL(20, 10, 40));
        break;
    }
    case 34: { // un livre qui ouvre et ferme la gueule
        int b = (horloge / 8) % 4, o = b == 0 ? 2 : b == 2 ? 10 : 6;
        for (int k = 0; k < 2; k++) {
            int yy = k ? y + 4 + o / 2 : y - 10 - o;
            e_rect(s, x - 18, yy, 36, 10, c1); e_rect(s, x - 18, k ? yy + 8 : yy, 36, 2, COUL(246, 200, 96));
            e_rect(s, x - 15, k ? yy - 3 : yy + 9, 32, 4, c2);
            for (int d = 0; d < 6; d++) e_rect(s, x - 14 + d * 5, k ? yy - 6 : yy + 12, 3, 3, COUL(255, 255, 255));
        }
        e_rect(s, x - 20, y - 10 - o, 4, 24 + o * 3 / 2, COUL(90, 24, 40));      // le dos du livre
        e_disque(s, x + 2, y - 5 - o, 4, 3, COUL(255, 230, 120)); e_rect(s, x + 2, y - 6 - o, 2, 3, COUL(30, 10, 30));
        e_rect(s, x + 4, y + 2, 12, 2, COUL(230, 60, 80));                       // le marque-page, comme une langue
        break;
    }
    case 35: { // la Grande Rature : mille traits, deux yeux
        int v = horloge / (e->rage ? 4 : 8);
        for (int k = 0; k < 34; k++) {
            int l = 12 + (k * 37 % 17) + (k > 8 && k < 26 ? 9 : 0), dx = ((k * 53 + v) % 9) - 4, dy = ((k * 29 + v) % 5) - 2;
            e_rect(s, x - l + dx, y - 34 + k * 2 + dy / 2, l * 2, 2, k % 5 == 3 ? c2 : k % 3 ? c1 : COUL(52, 34, 84));
        }
        for (int c = -1; c <= 1; c += 2)
            for (int k = 0; k < 12; k++) e_rect(s, x + c * (24 + k * 2) - 4, y - 14 + k * 2 + ((v + k) % 3) - (c > 0 ? 8 : 0), 9, 2, k % 4 == 2 ? c2 : c1);   // les bras
        e_rect(s, x - 14, y - 20, 11, 5, COUL(255, 246, 220)); e_rect(s, x + 4, y - 20, 11, 5, COUL(255, 246, 220));
        e_rect(s, x - 9, y - 20, 4, 5, COUL(130, 30, 180)); e_rect(s, x + 6, y - 20, 4, 5, COUL(130, 30, 180));
        for (int k = 0; k < 5; k++) e_rect(s, x - 12 + k * 5, y - 7 + (k + v) % 2 * 2, 5, 2, COUL(255, 246, 220));   // une bouche barrée
        break;
    }
    case 30:   // v0.45 : un masque sans personne dessous
        e_disque(s, x, y, 13, 14, c1);
        e_rect(s, x - 14, y - 9, 28, 5, c1);
        for (int k = 0; k < 4; k++) { e_rect(s, x - 14 + k, y - 13 - k * 2, 3, 5, c2); e_rect(s, x + 11 - k, y - 13 - k * 2, 3, 5, c2); }
        e_disque(s, x - 5, y - 1, 4, 3, COUL(10, 4, 18)); e_disque(s, x + 5, y - 1, 4, 3, COUL(10, 4, 18));
        for (int k = -4; k <= 4; k++) e_rect(s, x + k - 1, y + 7 - (k * k) / 6, 2, 2, COUL(70, 20, 60));
        for (int k = 0; k < 3; k++) e_rect(s, x + 13 + k * 3, y + 2 + ((horloge / 8 + k) % 3) * 2, 3, 2, c2);   // le ruban
        break;
    case 31: { // danseur : une robe qui tourne
        int b = (horloge / 6) % 4, l = b == 0 ? 17 : b == 2 ? 11 : 14;
        for (int k = 0; k < 18; k++) { int w2 = 4 + (l - 4) * k / 17; e_rect(s, x - w2 + (b - 1) * k / 14, y + k - 2, w2 * 2, 1, k % 6 == 5 ? c2 : c1); }
        e_disque(s, x, y - 6, 5, 7, c1);
        e_rect(s, x - 14, y - 9 + b % 2 * 3, 10, 3, c1); e_rect(s, x + 5, y - 12 - b % 2 * 3, 10, 3, c1);
        e_disque(s, x, y - 17, 6, 6, COUL(230, 220, 236));
        e_rect(s, x - 6, y - 19, 12, 4, c2);
        break;
    }
    case 32: { // le Bal d'ombre : un masque immense et deux gants blancs
        int b = (horloge / 10) % 4, bal = b == 1 ? 3 : b == 3 ? -3 : 0;
        for (int k = -5; k <= 5; k++) e_disque(s, x + k * 7, y + 16 + ((k + 10 + horloge / 9) % 3) * 3, 7, 13, COUL(40, 20, 62));   // l'ombre
        e_disque(s, x, y - 4, 23, 26, c1);
        e_disque(s, x + 6, y - 4, 17, 24, COUL(196, 186, 214));
        for (int k = 0; k < 7; k++) e_disque(s, x - 24 + k * 8, y - 28 - (k % 2 ? 7 : 2), 3, 7, k % 2 ? c2 : COUL(246, 200, 80));    // les plumes
        e_disque(s, x - 9, y - 7, 7, 5, COUL(12, 4, 22)); e_disque(s, x + 10, y - 7, 7, 5, COUL(12, 4, 22));
        for (int k = -9; k <= 9; k++) e_rect(s, x + k - 1, y + 12 - (k * k) / 18, 2, 2, COUL(120, 30, 80));
        e_disque(s, x - 10, y + 3, 2, 3, c2);
        e_disque(s, x - 34, y + 2 + bal, 7, 6, COUL(250, 248, 255)); e_disque(s, x + 34, y + 2 - bal, 7, 6, COUL(250, 248, 255));
        for (int k = 0; k < 3; k++) { e_rect(s, x - 39 + k * 4, y - 6 + bal, 3, 6, COUL(250, 248, 255)); e_rect(s, x + 29 + k * 4, y - 6 - bal, 3, 6, COUL(250, 248, 255)); }
        break;
    }
    default:
        e_disque(s, x, y + 6, 28, 28, c1);
        e_disque(s, x, y - 16, 15, 13, c1);
        for (int k = 0; k < 12; k++) {
            e_rect(s, x - 12 - k / 2, y - 28 - k, 3, 3, c1);
            e_rect(s, x + 10 + k / 2, y - 28 - k, 3, 3, c1);
        }
        e_disque(s, x, y + 6, 18, 16, c2);
        e_disque(s, x, y + 6, 14, 12, c1);
        break;
    }
    }
    int ey = y - ((f == 2 || f == 3) ? 12 : f == 6 ? 6 : f == 7 ? 22 : f == 9 ? 28 : f == 10 ? 8
                  : f == 11 ? -2 : f == 12 ? 4 : f == 13 ? 30 : f == 14 ? 26 : f == 15 ? 32
                  : f == 17 ? -5 : f == 18 ? -8 : f == 20 ? 11 : f == 21 ? 6 : f == 22 ? 14 : f == 23 ? -1
                  : f == 24 ? -4 : f == 26 ? 17 : f == 27 ? 18 : f == 28 ? 13 : f == 29 ? -6 : f == 30 ? 2 : f == 31 ? 18 : f == 32 ? 8 : f == 33 ? 2 : f == 34 ? 14 : f == 35 ? 6 : f == 36 ? 2 : f == 37 ? 16 : f == 38 ? 14 : f == 39 ? 6 : f == 40 ? 2 : f == 41 ? 12 : f == 42 ? 14 : f == 43 ? 16 : 2);
    int ex = f == 5 ? x - 18 : f == 13 ? x + 12 : f == 18 ? x - 12 : f == 20 ? x - 2 : f == 21 ? x - 18
             : f == 24 ? x - 13 : f == 26 ? x - 3 : f == 27 ? x - 4 : x;
    u16 oeil = e->rage ? COUL(255, 70, 70) : COUL(255, 230, 120);
    e_passe = 1;
    if (f != 16 && f < 39) {                // (l'Œil de l'Orage a déjà son œil)
        e_rect(s, ex - 6, ey, 3, 3, oeil);
        e_rect(s, ex + 3, ey, 3, 3, oeil);
    }
    if (e->pv > 0) {                         // v0.42 : la barre de vie
        int l = e->boss ? 52 : 28;
        surf_rect(s, x - l / 2 - 1, e->y + 6, l + 2, 5, COUL(8, 4, 14));
        u16 c = e->pv * 10 > e->pv_max * 5 ? COUL(110, 220, 110) : e->pv * 10 > e->pv_max * 2 ? COUL(250, 200, 70) : COUL(250, 80, 70);
        surf_rect(s, x - l / 2, e->y + 7, 1 + (l - 1) * e->pv / e->pv_max, 3, c);
    }
    if (e->affaibli > 0) surf_rect(s, x - 10, e->y + 12, 20, 2, COUL(120, 120, 255));
}

static u16 couleur_orbe(Personnage p)
{
    switch (p) {
    case P_LEO: return COUL(255, 140, 40);
    case P_ELINA: return COUL(120, 255, 140);
    case P_NOAM: return COUL(150, 90, 220);
    case P_KAEL: return COUL(120, 200, 255);
    case P_SOREN: case P_ANGEL_DEMON: return COUL(255, 80, 70);
    case P_ELIOR: return COUL(160, 255, 240);
    case P_ANGEL_ANGE: return COUL(255, 200, 80);
    case P_SETH: return COUL(200, 200, 200);
    case P_SETH_ELEVE: return COUL(255, 230, 110);      // v0.58 : la foudre
    case P_ANGEL_ELEVE: return COUL(255, 80, 70);
    case P_NOX_ELEVE: return COUL(170, 80, 230);
    case P_KARIA: return COUL(220, 40, 60);
    default: return COUL(255, 250, 220);
    }
}

// Le calque du haut est dessiné hors écran puis recopié d'un bloc (pas de scintillement)
static u16 tampon_haut[ECRAN_L * ECRAN_H] __attribute__((aligned(32)));

static void dessiner_scene_tampon(Surface *s);

static void dessiner_scene(void)
{
    Surface tmp = ecran_haut;
    tmp.pixels = tampon_haut;
    dessiner_scene_tampon(&tmp);
    DC_FlushRange(tampon_haut, sizeof(tampon_haut));
    dmaCopyWords(3, tampon_haut, ecran_haut.pixels, sizeof(tampon_haut));
}

// v0.42 : un cercle se referme sur l'endroit où il faut réagir ; il devient doré au bon moment
static void anneau(Surface *s, int x, int y, int reste, u16 c)
{
    static const s8 C[20][2] = { { 20, 0 }, { 19, 6 }, { 16, 12 }, { 12, 16 }, { 6, 19 }, { 0, 20 }, { -6, 19 },
        { -12, 16 }, { -16, 12 }, { -19, 6 }, { -20, 0 }, { -19, -6 }, { -16, -12 }, { -12, -16 }, { -6, -19 },
        { 0, -20 }, { 6, -19 }, { 12, -16 }, { 16, -12 }, { 19, -6 } };
    if (reste > 30 || reste < -5) return;
    int r = 10 + (reste > 0 ? reste : 0);
    if (reste <= 4) c = COUL(255, 235, 90);
    for (int k = 0; k < 20; k++) {
        int px = x + C[k][0] * r / 20, py = y + C[k][1] * r / 20;
        if (px > 0 && py > 0 && px < ECRAN_L - 2 && py < ECRAN_H - 2) surf_rect(s, px, py, 2, 2, c);
    }
}

static void dessiner_scene_tampon(Surface *s)
{
    horloge++;
    memset(s->pixels, 0, ECRAN_L * ECRAN_H * 2);   // (pas de DMA : le tampon est en cache)
    persos_debut();
    for (int i = 0; i < nb_heros; i++) {
        Heros *h = &H[i];
        bool court = (phase == P_BOND || phase == P_FRAPPE) && actif == i && h->saut_h == 0
                     && (h->x != h->x0);
        int img = VUE_PROFIL + pose_animee(court, horloge, i, VUE_PROFIL);
        if (h->pv <= 0) img = VUE_DOS;
        if (h->touche_t > 0 && (h->touche_t & 2)) { sprite_cacher(10 + i); continue; }
        disque(s, h->x + 2, h->y + 1, 9, 3, COUL(20, 16, 28));
        perso_ajouter(i, h->p, img, h->x, h->y - h->saut_h, false);
        if (h->riposte_t > 0)
            surf_rect(s, h->x + 10, h->y - h->saut_h - 32 + (12 - h->riposte_t) * 2, 16, 3,
                      COUL(255, 255, 255));
    }
    persos_fin();
    for (int i = 0; i < nb_enn; i++) dessiner_un_ennemi(s, i);
    if (phase == P_ENN_PREPARE && cible_h >= 0 && (horloge & 8))
        ui_texte_contour(s, H[cible_h].x - 2, H[cible_h].y - 64, "!", COUL(255, 90, 70),
                         COUL(20, 10, 20), 2);
    if (phase == P_ENN_ONDE)
        for (int k = 0; k < 4; k++)
            surf_rect(s, onde_x - k * 3, 108 + k * 2, 3, 72 - k * 4,
                      k ? COUL(150, 90, 220) : COUL(250, 220, 255));
    if ((phase == P_ENN_ORBE || phase == P_EQUIPE) && orbe_x > -20) {
        u16 c = phase == P_EQUIPE ? couleur_orbe(H[actif].p) : COUL(200, 80, 255);
        disque(s, orbe_x, orbe_y, 7, 7, c);
        disque(s, orbe_x - 2, orbe_y - 2, 3, 3, COUL(255, 255, 255));
    }
    // v0.42 : les repères de rythme
    if (phase == P_BOND && sous_t == 1) {
        Ennemi *e = &E[cible];
        anneau(s, e->x, e->y - (grand(e->t->forme) ? 46 : 26) - hauteur_vol(e), (rebonds ? 16 : 22) - t, COUL(200, 230, 255));
    }
    if (phase == P_ENN_PIQUE) anneau(s, H[cible_h].x + 2, H[cible_h].y - 26, 34 - vitesse * 2 - t, COUL(255, 160, 140));
    if (phase == P_ENN_ORBE && !orbe_renvoye) anneau(s, H[cible_h].x + 2, H[cible_h].y - 26, orbe_duree - t, COUL(255, 160, 140));
    if (phase == P_EQUIPE && sous_t == 0) anneau(s, H[receveur].x + 2, H[receveur].y - 28, orbe_duree - t, COUL(200, 230, 255));
    if (phase == P_ELAN && sous_t == 0 && elan_n < ELAN_COUPS) {
        anneau(s, H[elan_qui].x + 2, H[elan_qui].y - 28, 26 - t, COUL(255, 200, 120));
        ui_texte_contour(s, H[elan_qui].x - 2, H[elan_qui].y - 68, LETTRE_HEROS[elan_qui], COUL(255, 240, 160), COUL(20, 10, 20), 2);
    }
    if (phase == P_ENN_PLUIE)
        for (int k = 0; k < nb_pluie; k++) {
            int reste = pluie[k].t - t;
            Heros *h = &H[pluie[k].cible];
            if (pluie[k].fini || reste > 30) continue;
            anneau(s, h->x + 2, h->y - 26, reste, COUL(210, 150, 255));
            if (reste >= 0) {
                disque(s, h->x + 2, h->y - 30 - reste * 5, 6, 9, COUL(60, 20, 90));
                disque(s, h->x + 1, h->y - 32 - reste * 5, 3, 5, COUL(190, 110, 255));
            }
        }
    // aura de charge (Frappe)
    if (phase == P_FRAPPE && sous_t == 1) {
        Heros *h = &H[actif];
        bool ideal = charge >= 44 && charge <= 56;
        int r = 6 + charge / 3;
        u16 c = ideal ? ((horloge & 4) ? COUL(255, 255, 160) : COUL(255, 220, 60)) : COUL(255, 140, 90);
        static const s8 C[16][2] = { { 10, 0 }, { 9, 4 }, { 7, 7 }, { 4, 9 }, { 0, 10 }, { -4, 9 },
            { -7, 7 }, { -9, 4 }, { -10, 0 }, { -9, -4 }, { -7, -7 }, { -4, -9 }, { 0, -10 },
            { 4, -9 }, { 7, -7 }, { 9, -4 } };
        for (int k = 0; k < 16; k++)
            surf_rect(s, h->x + 2 + C[k][0] * r / 10, h->y - 22 + C[k][1] * r / 10, 3, 3, c);
        if (ideal) ui_texte_contour(s, h->x - 18, h->y - 72, "Maintenant !", COUL(255, 255, 160), 0, 1);
    }
    for (int i = 0; i < 4; i++)
        if (etoiles[i].t > 0) {
            int r = 16 - etoiles[i].t;
            static const s8 D[8][2] = { { 2, 0 }, { 1, 1 }, { 0, 2 }, { -1, 1 }, { -2, 0 },
                                        { -1, -1 }, { 0, -2 }, { 1, -1 } };
            for (int k = 0; k < 8; k++)
                surf_rect(s, etoiles[i].x + D[k][0] * r, etoiles[i].y + D[k][1] * r, 3, 3,
                          COUL(255, 240, 140));
            etoiles[i].t--;
        }
    for (int i = 0; i < NB_EFFETS; i++) {
        if (effets[i].t < 0) continue;
        if (effets[i].t > 44) { effets[i].t = -1; continue; }
        char txt[8];
        snprintf(txt, sizeof(txt), effets[i].v < 0 ? "%d" : "+%d", effets[i].v);
        int monte = effets[i].t < 14 ? effets[i].t * 2 : 28;
        ui_texte_contour(s, effets[i].x, effets[i].y - monte, txt, effets[i].c, COUL(20, 10, 20), 1);
        effets[i].t++;
    }
    if (msg_t > 0) {
        msg_t--;
        bool long_ = texte_largeur(message, 64) * 2 > 240;
        texte_centre(s, 128, long_ ? 14 : 8, message, message_coul, TRANSPARENT, long_ ? 1 : 2);
    }
}

// --- Logique commune ---------------------------------------------------------
static const TypeEnnemi *type_ennemi(const char *id)
{
    for (int i = 0; i < NB_TYPES; i++)
        if (!strcmp(ENNEMIS[i].id, id)) return &ENNEMIS[i];
    return &ENNEMIS[0];
}

static bool tous_ennemis_ko(void)
{
    for (int i = 0; i < nb_enn; i++) if (E[i].pv > 0) return false;
    return true;
}

static bool tous_heros_ko(void)
{
    for (int i = 0; i < nb_heros; i++) if (H[i].pv > 0) return false;
    return true;
}

static void calculer_ordre(void)
{
    nb_ordre = 0;
    for (int i = 0; i < nb_heros; i++) ordre[nb_ordre++] = i;
    for (int i = 0; i < nb_enn; i++) ordre[nb_ordre++] = -(i + 1);
    for (int a = 1; a < nb_ordre; a++)
        for (int b = a; b > 0; b--) {
            int x = ordre[b - 1], y = ordre[b];
            int vx = x >= 0 ? H[x].s.vit : E[-x - 1].t->vit;
            int vy = y >= 0 ? H[y].s.vit : E[-y - 1].t->vit;
            if (vy > vx) { ordre[b - 1] = y; ordre[b] = x; }
        }
    tour = -1;
}

static void blesser_ennemi(int i, int base, bool excellent)
{
    Ennemi *e = &E[i];
    if (e->pv <= 0) return;
    int def = e->t->def;
    const char *mot = NULL;
    // v0.42 : le bond atteint mieux ce qui vole, la frappe brise les cuirasses
    if (genre_coup == 1 && hauteur_vol(e)) { base = base * 130 / 100; mot = "Bien visé !"; }
    if (genre_coup == 2 && hauteur_vol(e)) base = base * 75 / 100;
    if (genre_coup == 2 && cuirasse(e->t->forme)) { base = base * 115 / 100; def = 0; mot = "Cuirasse brisée !"; }
    if (e->annule) {                                              // v0.61 : tant qu'il ne pense à rien d'autre, la magie ne lui fait presque rien
        if (genre_coup && excellent) {
            e->annule = false; e->calme = 0; base = base * 125 / 100;
            SON(ECLAIR); annoncer("Concentration brisée !", COUL(255, 230, 120), 60);
        } else if (!genre_coup) { base = base / 5; def = def / 3; mot = "Annulé…"; }
    }
    int d = base - def + (excellent ? 2 : 0);
    if (d < base / 6) d = base / 6;
    if (d < 1) d = 1;
    e->pv -= d;
    if (e->pv < 0) e->pv = 0;
    e->touche_t = e->pv <= 0 ? 24 : 12;
    if (e->pv <= 0) SON(ENNEMI_KO);
    else if (excellent) SON(PARFAIT);
    else if (genre_coup == 1) SON(BOND);
    else SON(FRAPPE);
    effet_lancer(e->x - 6, e->y - 54 - hauteur_vol(e), -d,
                 excellent ? COUL(255, 230, 90) : COUL(255, 255, 255));
    if (excellent) etoile(e->x + 8, e->y - 20 - hauteur_vol(e));
    if (mot && (excellent || e->annule)) annoncer(mot, COUL(255, 210, 120), 34);
}

static void blesser_heros(int i, int base)
{
    Heros *h = &H[i];
    if (h->pv <= 0 || touche_deja[i]) return;
    touche_deja[i] = true;
    int d = base - h->s.def / 2 - (h->provoque > 0 ? 2 : 0);
    if (d < 1) d = 1;
    if (bouclier > 0) d = (d + 1) / 2;
    d = d * (100 - courage * 15) / 100;
    if (d < 1) d = 1;
    h->pv -= d;
    if (h->pv < 0) h->pv = 0;
    h->touche_t = 20;
    SON(AIE);
    effet_lancer(h->x - 4, h->y - 60, -d, COUL(255, 110, 100));
}

static void tour_suivant(void);

static void aller_menu_heros(int i)
{
    actif = i;
    phase = P_MENU;
    char c[48];
    snprintf(c, sizeof(c), "Au tour de %s (%s)", perso_nom(H[i].p), LETTRE_HEROS[i]);
    dessiner_bas(c);
}

#define DUREE_SAUT 30
static const u8 HAUT_SAUT[DUREE_SAUT + 1] = { 0, 5, 10, 14, 18, 22, 25, 28, 30, 32, 34, 35, 36, 37,
    37, 37, 37, 36, 35, 34, 32, 30, 28, 25, 22, 18, 14, 10, 5, 2, 0 };

static void sauter(int i)
{
    Heros *h = &H[i];
    if (h->pv <= 0 || h->saut_t > 0) return;
    h->saut_t = DUREE_SAUT;
    SON(SAUT);
}

static void mettre_a_jour_sauts(void)
{
    bool action_heros = phase == P_BOND || phase == P_FRAPPE || phase == P_OBJET_ANIM;
    genre_coup = 0;
    for (int i = 0; i < nb_heros; i++) {
        Heros *h = &H[i];
        if (h->saut_t > 0) {
            h->saut_t--;
            h->saut_h = HAUT_SAUT[DUREE_SAUT - h->saut_t];
        } else if (!(action_heros && i == actif)) {
            h->saut_h = 0;
        }
        if (h->riposte_t > 0) h->riposte_t--;
        if (h->touche_t > 0) h->touche_t--;
    }
    for (int i = 0; i < nb_enn; i++) if (E[i].touche_t > 0) E[i].touche_t--;
}

// --- Tour d'un ennemi ------------------------------------------------------------
static int cible_ennemie(void)
{
    for (int i = 0; i < nb_heros; i++) if (H[i].pv > 0 && H[i].provoque > 0) return i;
    int v[MAX_HEROS], n = 0;
    for (int i = 0; i < nb_heros; i++) if (H[i].pv > 0) v[n++] = i;
    return n ? v[alea(n)] : 0;
}

static bool nox_repare;                  // v0.61 : une seule fois par combat
static void lancer_tour_ennemi(int i)
{
    actif = i;
    Ennemi *e = &E[i];
    int choix[4], n = 0;
    for (int k = 0; k < 4; k++) if (e->t->attaques & (1 << k)) choix[n++] = 1 << k;
    attaque_enn = n ? choix[alea(n)] : M_RUEE;
    if (e->boss && !e->rage && e->pv * 10 < e->pv_max * 4) {
        e->rage = true;
        attaque_enn = M_PLUIE;
        SON(GRONDEMENT);
        annoncer("Il entre en rage !", COUL(255, 90, 80), 70);
    } else if (e->rage && alea(3) == 0) {
        attaque_enn = M_PLUIE;
    }
    if (est_nox(e)) {                                             // v0.61
        if (!e->annule && ++e->calme >= 3) { e->annule = true; SON(GRONDEMENT); annoncer("Nox se concentre : la magie s'éteint !", COUL(200, 150, 255), 80); }
        if (e->rage && !nox_repare) {
            nox_repare = true; int g = e->pv_max * 8 / 100; e->pv += g; e->att = e->att * 92 / 100;
            effet_lancer(e->x - 6, e->y - 70, g, COUL(190, 140, 255)); annoncer("Il se répare… et ça lui coûte.", COUL(210, 180, 255), 80);
        }
    }
    cible_h = attaque_enn == M_ONDE || attaque_enn == M_PLUIE ? -1 : cible_ennemie();
    nb_pluie = 0;
    for (int k = 0; k < MAX_HEROS; k++) touche_deja[k] = false;
    phase = P_ENN_PREPARE;
    t = 0;
    sous_t = 30 + alea(30) + (e->t->feinte && alea(3) == 0 ? 40 : 0);   // durée de l'élan
    vitesse = 3 + alea(3) + (e->t->vit > 7 ? 1 : 0) + (e->rage ? 1 : 0);
    if (vitesse > 7) vitesse = 7;
    orbe_x = -40;
    const char *conseil = attaque_enn == M_RUEE ? "Il fonce : saute au bon moment !"
        : attaque_enn == M_PIQUE ? "Il pique : riposte au contact !"
        : attaque_enn == M_PLUIE ? "Pluie d'ombre : riposte quand le cercle se ferme !"
        : attaque_enn == M_ONDE ? "Une onde : chacun saute quand elle passe !"
        : "Un projectile : renvoie-le à l'arrivée !";
    dessiner_bas(conseil);
}

static void fin_tour_ennemi(void)
{
    phase = P_ENN_RETOUR;
    t = 0;
}

static void maj_ennemi(void)
{
    Ennemi *e = &E[actif];
    // chaque héros réagit avec SON bouton : saut (ruée, onde) ou riposte (piqué, projectile)
    for (int i = 0; i < nb_heros; i++)
        if (appui_heros(i) && phase != P_ENN_RETOUR) {
            if (attaque_enn == M_PIQUE || attaque_enn == M_ORBE || attaque_enn == M_PLUIE) {
                if (H[i].riposte_t == 0 && H[i].pv > 0) H[i].riposte_t = 12;
            } else {
                sauter(i);
            }
        }
    switch (phase) {
    case P_ENN_PREPARE: {
        int recul = t < 12 ? t : 12;
        e->x = e->x0 + recul;
        if (sous_t > 60 && t > 20 && t < 34) e->x = e->x0 - (t - 20) * 3;      // faux départ !
        if (cible_h >= 0 && attaque_enn == M_RUEE)
            e->y = e->y0 + (H[cible_h].y - e->y0) * (t < 20 ? t : 20) / 20;
        if (t >= sous_t) {
            t = 0;
            if (attaque_enn == M_RUEE) phase = P_ENN_RUEE;
            else if (attaque_enn == M_PIQUE) phase = P_ENN_PIQUE;
            else if (attaque_enn == M_ONDE) { phase = P_ENN_ONDE; onde_x = e->x - 24; }
            else if (attaque_enn == M_PLUIE) {
                phase = P_ENN_PLUIE;
                nb_pluie = 3 + alea(PLUIE_MAX - 2);
                for (int k = 0; k < nb_pluie; k++) {
                    pluie[k].cible = cible_ennemie();
                    pluie[k].t = 36 + k * 30;
                    pluie[k].fini = false;
                }
            }
            else {
                phase = P_ENN_ORBE;
                orbe_x0 = e->x - 16; orbe_y0 = e->y - 30 - hauteur_vol(e);
                orbe_x1 = H[cible_h].x + 4; orbe_y1 = H[cible_h].y - 28;
                orbe_duree = 42 - vitesse * 3;
                orbe_renvoye = false;
            }
        }
        break;
    }
    case P_ENN_RUEE: {
        Heros *h = &H[cible_h];
        e->x -= vitesse + 1;
        if (abs(e->x - h->x) < 12 && h->pv > 0 && !touche_deja[cible_h]) {
            if (h->saut_h >= 14) {
                if (h->saut_t > 0 && h->saut_t < DUREE_SAUT / 2) {     // il retombe dessus
                    touche_deja[cible_h] = true;
                    blesser_ennemi(actif, 2 + h->s.att / 2, false);
                    etoile(h->x, h->y - 6);
                    gagner_elan(12);
                    SON(PARE);
                    annoncer("Contre !", COUL(140, 230, 255), 40);
                }
            } else {
                blesser_heros(cible_h, e->att * (e->affaibli ? 70 : 100) / 100);
            }
        }
        genre_coup = 0;
        if (e->x < -30 || e->pv <= 0) { fin_tour_ennemi(); e->x = 290; }
        break;
    }
    case P_ENN_PIQUE: {
        Heros *h = &H[cible_h];
        int duree = 34 - vitesse * 2;
        int tx = h->x + 8;
        e->x = e->x0 + (tx - e->x0) * (t < duree ? t : duree) / duree;
        e->y = e->y0 + (h->y - e->y0) * (t < duree ? t : duree) / duree;
        if (t >= duree - 5 && t <= duree + 4 + courage && !touche_deja[cible_h] && h->pv > 0) {
            if (h->riposte_t >= 3) {
                touche_deja[cible_h] = true;
                blesser_ennemi(actif, 2 + h->s.att / 2, true);
                etoile(e->x, e->y - 40);
                gagner_elan(12);
                SON(PARE);
                annoncer("Riposte !", COUL(140, 230, 255), 40);
            } else if (t == duree + 4 + courage) {
                blesser_heros(cible_h, e->att * (e->affaibli ? 70 : 100) / 100);
            }
        }
        if (t > duree + 10) fin_tour_ennemi();
        break;
    }
    case P_ENN_ONDE:
        onde_x -= vitesse;
        for (int i = 0; i < nb_heros; i++) {
            Heros *h = &H[i];
            if (h->pv > 0 && abs(onde_x - h->x) < 6 && h->saut_h < 10)
                blesser_heros(i, e->att * (e->affaibli ? 60 : 85) / 100);
        }
        if (onde_x < -10) fin_tour_ennemi();
        break;
    case P_ENN_PLUIE: {
        bool reste = false;
        for (int k = 0; k < nb_pluie; k++) {
            if (pluie[k].fini) continue;
            reste = true;
            Heros *h = &H[pluie[k].cible];
            int d = t - pluie[k].t;
            if (h->pv <= 0) { pluie[k].fini = true; continue; }
            if (d >= -5 && d <= 3 && h->riposte_t >= 3) {
                pluie[k].fini = true;
                h->riposte_t = 0;
                blesser_ennemi(actif, 2 + h->s.att / 3, false);
                etoile(h->x, h->y - 30);
                gagner_elan(8);
            } else if (d > 3) {
                pluie[k].fini = true;
                touche_deja[pluie[k].cible] = false;
                blesser_heros(pluie[k].cible, e->att * (e->affaibli ? 50 : 75) / 100);
            }
        }
        if (!reste || e->pv <= 0) fin_tour_ennemi();
        break;
    }
    case P_ENN_ORBE: {
        int k = orbe_renvoye ? orbe_duree - t : t;
        if (k < 0) k = 0;
        if (k > orbe_duree) k = orbe_duree;
        orbe_x = orbe_x0 + (orbe_x1 - orbe_x0) * k / orbe_duree;
        orbe_y = orbe_y0 + (orbe_y1 - orbe_y0) * k / orbe_duree - (k * (orbe_duree - k)) / 12;
        Heros *h = &H[cible_h];
        if (!orbe_renvoye && t >= orbe_duree - 5 && t <= orbe_duree + 2 && h->riposte_t >= 3
            && h->pv > 0) {
            orbe_renvoye = true;
            t = 0;
            gagner_elan(12);
            SON(PARE);
            annoncer("Renvoyé !", COUL(140, 230, 255), 40);
            break;
        }
        if (!orbe_renvoye && t == orbe_duree + 3) {
            blesser_heros(cible_h, e->att * (e->affaibli ? 70 : 100) / 100 + 1);
            orbe_x = -40;
            fin_tour_ennemi();
        }
        if (orbe_renvoye && t >= orbe_duree) {
            blesser_ennemi(actif, 3 + h->s.att, true);
            etoile(e->x, e->y - 30);
            orbe_x = -40;
            fin_tour_ennemi();
        }
        break;
    }
    case P_ENN_RETOUR:
        e->x += (e->x0 - e->x) / 4 + (e->x0 > e->x ? 1 : e->x0 < e->x ? -1 : 0);
        e->y += (e->y0 - e->y) / 4 + (e->y0 > e->y ? 1 : e->y0 < e->y ? -1 : 0);
        if ((abs(e->x - e->x0) < 2 && abs(e->y - e->y0) < 2) || t > 50) {
            e->x = e->x0; e->y = e->y0;
            bool sauts = false;
            for (int i = 0; i < nb_heros; i++) if (H[i].saut_t > 0) sauts = true;
            if (!sauts) { dessiner_bas(NULL); tour_suivant(); }
        }
        break;
    default:
        break;
    }
}

// --- Tour d'un héros ------------------------------------------------------------
static int degats_base(Heros *h, int pourcent) { return h->s.att * pourcent / 100 + alea(2); }

static void revenir(Heros *h)
{
    h->x += (h->x0 - h->x) / 4 + (h->x0 > h->x ? 1 : h->x0 < h->x ? -1 : 0);
    h->y += (h->y0 - h->y) / 4 + (h->y0 > h->y ? 1 : h->y0 < h->y ? -1 : 0);
}

static void maj_bond(void)
{
    Heros *h = &H[actif];
    Ennemi *e = &E[cible];
    int devant = e->x - 30;
    switch (sous_t) {
    case 0:   // course
        h->x += (devant - h->x) / 4 + (devant > h->x ? 2 : -2);
        h->y += (e->y0 - h->y) / 4;
        if (abs(h->x - devant) < 4 || t > 30) { h->x = devant; h->y = e->y0; sous_t = 1; t = 0; }
        break;
    case 1: { // saut vers l'ennemi ; le contact a lieu à t == duree
        int duree = rebonds ? 16 : 22;
        int haut = rebonds ? 30 : 46;
        int k = t < duree ? t : duree;
        int dessus = 26 + hauteur_vol(e) + (grand(e->t->forme) ? 20 : 0);
        h->x = devant + (rebonds ? 30 : 30 * k / duree);
        h->saut_h = haut * 4 * k * (duree - k) / (duree * duree) + dessus * k / duree
                    + (rebonds ? dessus * (duree - k) / duree : 0);
        bool contact = t >= duree - 4 && t <= duree + 2;
        if (contact && appui_actif()) {
            bool parfait = t >= duree - 2 && t <= duree;
            rebonds++;
            genre_coup = 1;
            blesser_ennemi(cible, degats_base(h, 72), parfait);
            genre_coup = 0;
            gagner_elan(parfait ? 7 : 4);
            etoile(h->x, e->y - 30 - hauteur_vol(e));
            if (!(parfait && hauteur_vol(e)))
                annoncer(parfait ? "Excellent !" : "Bien !", parfait ? COUL(255, 230, 90) : COUL(255, 255, 255), 30);
            if (rebonds >= 3 || e->pv <= 0) { sous_t = 2; t = 0; }
            else t = 0;
            break;
        }
        if (t > duree + 2) {
            if (!rebonds) {
                blesser_ennemi(cible, degats_base(h, 55), false);
                SON(RATE);
                annoncer("Raté…", COUL(220, 220, 220), 30);
            }
            sous_t = 2; t = 0;
        }
        break;
    }
    default:  // retombe et revient
        h->saut_h = h->saut_h > 5 ? h->saut_h - 5 : 0;
        revenir(h);
        if (abs(h->x - h->x0) < 3 && h->saut_h == 0 && t > 8) {
            h->x = h->x0; h->y = h->y0;
            dessiner_bas(NULL);
            tour_suivant();
        }
        break;
    }
}

static void maj_frappe(void)
{
    Heros *h = &H[actif];
    Ennemi *e = &E[cible];
    int devant = e->x - 32;
    switch (sous_t) {
    case 0:
        h->x += (devant - h->x) / 4 + (devant > h->x ? 2 : -2);
        h->y += (e->y0 - h->y) / 4;
        if (abs(h->x - devant) < 4 || t > 30) {
            h->x = devant; h->y = e->y0; sous_t = 1; t = 0; charge = 0; tient = false;
            annoncer("Maintiens, puis lâche quand l'aura brille !", COUL(255, 230, 160), 60);
        }
        break;
    case 1: {
        bool m = maintenu_heros(actif);
        if (m) { tient = true; charge++; }
        if ((tient && !m) || charge >= 72 || (!tient && t > 120)) {
            int pct;
            const char *msg;
            u16 c = COUL(255, 255, 255);
            if (charge >= 44 && charge <= 56) { pct = 230; msg = "Excellent !"; c = COUL(255, 230, 90); }
            else if (charge > 56) { pct = 60; msg = "Trop chargé…"; c = COUL(255, 140, 120); }
            else if (charge >= 28) { pct = 130; msg = "Bien !"; }
            else { pct = 70; msg = "Trop tôt…"; c = COUL(220, 220, 220); }
            genre_coup = 2;
            blesser_ennemi(cible, degats_base(h, pct), pct > 200);
            genre_coup = 0;
            if (pct > 100) gagner_elan(pct > 200 ? 16 : 8);
            etoile(e->x - 10, e->y - 30);
            if (!(pct > 200 && cuirasse(e->t->forme))) annoncer(msg, c, 30);
            sous_t = 2; t = 0;
        }
        break;
    }
    default:
        revenir(h);
        if (abs(h->x - h->x0) < 3 && t > 10) {
            h->x = h->x0; h->y = h->y0;
            dessiner_bas(NULL);
            tour_suivant();
        }
        break;
    }
}

// Attaque d'équipe : la boule d'énergie passe d'un héros à l'autre
static void lancer_passe(void)
{
    SON(SORT);
    int l[MAX_HEROS], n = 0;
    for (int i = 0; i < nb_heros; i++) if (H[i].pv > 0 && i != porteur) l[n++] = i;
    receveur = n ? l[alea(n)] : porteur;
    orbe_x0 = H[porteur].x + 4; orbe_y0 = H[porteur].y - 32;
    orbe_x1 = H[receveur].x + 4; orbe_y1 = H[receveur].y - 32;
    orbe_duree = 28 - passes * 3;
    if (orbe_duree < 13) orbe_duree = 13;
    t = 0;
    char c[48];
    snprintf(c, sizeof(c), "%s (%s) !", perso_nom(H[receveur].p), LETTRE_HEROS[receveur]);
    annoncer(c, COUL(255, 240, 200), orbe_duree + 4);
}

static void finir_equipe(void)
{
    Heros *h = &H[actif];
    const Sort *so = equipe_sort(h->p);
    int pct = 50 + passes_ok * 25;      // de 50 % (aucune passe) à 175 % (5 passes)
    if (so->categorie >= 0) magie_lancer(h->p, (CategorieSort)so->categorie);
    int force = h->s.att * so->puissance / 100 * pct / 100 + 1;
    switch (so->effet) {
    case SORT_DEGATS:
        blesser_ennemi(cible, force, passes_ok >= 4);
        etoile(E[cible].x, E[cible].y - 30);
        break;
    case SORT_SANG: {                           // v0.54 : Karia
        int avant = E[cible].pv; blesser_ennemi(cible, force, passes_ok >= 4); etoile(E[cible].x, E[cible].y - 30);
        int v = (avant - (E[cible].pv > 0 ? E[cible].pv : 0)) / 6 + 1;
        for (int i = 0; i < nb_heros; i++) if (H[i].pv > 0) { H[i].pv += v; if (H[i].pv > H[i].s.pv_max) H[i].pv = H[i].s.pv_max; effet_lancer(H[i].x - 4, H[i].y - 60, v, COUL(255, 120, 130)); }
        break;
    }
    case SORT_DEGATS_TOUS:
        for (int i = 0; i < nb_enn; i++) blesser_ennemi(i, force * 3 / 4, passes_ok >= 4);
        break;
    case SORT_SOIN_ALLIE: {
        int soin = (so->puissance + equipe_niveau(h->p) * 2) * pct / 100;
        for (int i = 0; i < nb_heros; i++) {
            if (H[i].pv <= 0) continue;
            int v = i == cible ? soin : soin / 2;
            H[i].pv += v;
            if (H[i].pv > H[i].s.pv_max) H[i].pv = H[i].s.pv_max;
            if (i == cible) SON(SOIN);
            effet_lancer(H[i].x - 4, H[i].y - 60, v, COUL(120, 255, 140));
        }
        break;
    }
    case SORT_AFFAIBLIR:
        for (int i = 0; i < nb_enn; i++) if (E[i].pv > 0) E[i].affaibli = 1 + passes_ok / 2;
        break;
    case SORT_BOUCLIER:
        bouclier = 1 + passes_ok / 2;
        break;
    case SORT_PROVOCATION:
        h->provoque = 1 + passes_ok / 2;
        break;
    default:
        break;
    }
    char m[48];
    snprintf(m, sizeof(m), "%s : %d/5 passes !", so->nom, passes_ok);
    annoncer(m, COUL(200, 230, 255), 50);
}

static void maj_equipe(void)
{
    if (sous_t == 0) {
        int k = t < orbe_duree ? t : orbe_duree;
        orbe_x = orbe_x0 + (orbe_x1 - orbe_x0) * k / orbe_duree;
        orbe_y = orbe_y0 + (orbe_y1 - orbe_y0) * k / orbe_duree - (k * (orbe_duree - k)) / 8;
        bool fenetre = t >= orbe_duree - 5 && t <= orbe_duree + 3;
        bool reussi = fenetre && appui_heros(receveur);
        if (reussi) {
            passes_ok++;
            gagner_elan(3);
            passes++;
            sauter(receveur);
            etoile(H[receveur].x, H[receveur].y - 44);
            porteur = receveur;
            if (passes >= 5) { sous_t = 1; t = 0; }
            else lancer_passe();
        } else if (t > orbe_duree + 3) {
            passes++;
            annoncer("Raté ! La boule part quand même…", COUL(220, 220, 220), 30);
            porteur = receveur;
            sous_t = 1; t = 0;
        }
    } else if (sous_t == 1) {
        const Sort *so = equipe_sort(H[actif].p);
        bool offensif = so->effet == SORT_DEGATS || so->effet == SORT_DEGATS_TOUS || so->effet == SORT_SANG;
        int x1 = offensif ? E[cible].x : H[cible].x;
        int y1 = offensif ? E[cible].y - 30 : H[cible].y - 30;
        orbe_x = H[porteur].x + (x1 - H[porteur].x) * t / 16;
        orbe_y = H[porteur].y - 32 + (y1 - (H[porteur].y - 32)) * t / 16;
        if (t >= 16) { finir_equipe(); sous_t = 2; t = 0; orbe_x = -40; }
    } else if (t > 40) {
        magie_finir(H[actif].p);
        dessiner_bas(NULL);
        tour_suivant();
    }
}

// v0.42 : l'assaut de l'Élan : les lettres défilent, chaque héros frappe à son tour
static void elan_suivant(void)
{
    int l[MAX_HEROS], n = 0;
    for (int i = 0; i < nb_heros; i++) if (H[i].pv > 0 && (i != elan_qui || nb_heros == 1)) l[n++] = i;
    if (n) elan_qui = l[alea(n)];
    t = 0;
}

static void maj_elan(void)
{
    Heros *h = &H[elan_qui];
    if (sous_t == 0) {
        bool appui = false;
        for (int i = 0; i < nb_heros; i++) if (i == elan_qui && appui_heros(i)) appui = true;
        if (appui && t >= 26 - 7) {
            int att = 0;
            for (int i = 0; i < nb_heros; i++) att += H[i].s.att;
            elan_ok++;
            for (int i = 0; i < nb_enn; i++) blesser_ennemi(i, att * 55 / 100 / nb_heros * 2, elan_ok >= 4);
            etoile(h->x + 20, h->y - 30);
            sous_t = 1; t = 0;
        } else if (t > 32) {
            sous_t = 1; t = 20;                 // raté : au suivant
        }
    } else if (sous_t == 1) {
        if (t < 8) h->x += 12;
        else h->x += (h->x0 - h->x) / 3;
        if (t > 20) {
            h->x = h->x0;
            elan_n++;
            if (elan_n >= ELAN_COUPS || tous_ennemis_ko()) {
                char m[40];
                snprintf(m, sizeof(m), "Élan : %d sur %d !", elan_ok, ELAN_COUPS);
                annoncer(m, COUL(255, 220, 120), 50);
                sous_t = 2; t = 0;
            } else { sous_t = 0; elan_suivant(); }
        }
    } else if (t > 40) {
        dessiner_bas(NULL);
        tour_suivant();
    }
}

static void utiliser_objet_combat(void)
{
    const ObjetCombat *o = &OBJETS[objet_choisi];
    sac_retirer(o->nom);
    for (int i = 0; i < nb_heros; i++) {
        if (!o->tous && i != cible) continue;
        Heros *a = &H[i];
        if (o->ranime && a->pv <= 0) a->pv = a->s.pv_max / 2;
        if (a->pv <= 0) continue;
        if (o->pv) {
            a->pv += o->pv;
            if (a->pv > a->s.pv_max) a->pv = a->s.pv_max;
            effet_lancer(a->x - 4, a->y - 60, o->pv, COUL(120, 255, 140));
        }
        if (o->pm) {
            a->pm += o->pm;
            if (a->pm > a->s.pm_max) a->pm = a->s.pm_max;
        }
    }
    SON(SOIN);
    annoncer(o->nom, COUL(200, 255, 200), 40);
}

static void distribuer_recompenses(void)
{
    xp_gagne = 0;
    for (int i = 0; i < nb_enn; i++) xp_gagne += E[i].t->xp;
    butin[0] = 0;
    if (alea(100) < 45) {
        int r = alea(6);
        snprintf(butin, sizeof(butin), "%s",
                 r == 0 ? "Graine de nuage" : r == 1 ? "Champignon doré" : "Baie de brume");
        sac_ajouter(butin);
    }
    for (int i = 0; i < nb_heros; i++) {
        if (H[i].pv <= 0) H[i].pv = 1;
        H[i].pv += H[i].s.pv_max * 15 / 100;      // v0.42 : on reprend son souffle après une victoire
        H[i].pm += (H[i].s.pm_max + 6) / 7;
        equipe_regler(H[i].p, H[i].pv, H[i].pm);
    }
    courage = 0;
    courage_groupe[0] = 0;
}

// v0.25 : le combat scripté de fin de chapitre (Nox) : son issue est fixée par l'histoire.
// Il s'arrête après quelques tours, ou quand Nox est blessé, ou quand un héros tombe.
static bool combat_scripte;
static int tours_scriptes;

static void tour_suivant(void)
{
    for (int i = 0; i < nb_heros; i++) { H[i].x = H[i].x0; H[i].y = H[i].y0; }
    if (combat_scripte) {
        bool un_ko = false;
        for (int i = 0; i < nb_heros; i++) un_ko |= H[i].pv <= 0;
        if (un_ko || tours_scriptes >= 4 || E[0].pv * 10 < E[0].pv_max * 8) {
            for (int i = 0; i < nb_heros; i++) {
                if (H[i].pv <= 0) H[i].pv = 1;
                equipe_regler(H[i].p, H[i].pv, H[i].pm);
            }
            phase = P_FIN;
            resultat = COMBAT_VICTOIRE;      // l'histoire reprend la main
            return;
        }
    }
    orbe_x = -40;
    if (tous_ennemis_ko()) {
        distribuer_recompenses();
        phase = P_FIN_VICTOIRE;
        t = 0;
        musique(MUS_VICTOIRE);
        annoncer("Victoire !", COUL(250, 220, 90), 30000);
        Surface *s = &ecran_bas;
        dessiner_bas(NULL);
        surf_rect(s, 0, 86, ECRAN_L, 106, C_FOND);
        char l[64];
        snprintf(l, sizeof(l), "+%d points d'expérience pour l'équipe", xp_gagne);
        ui_texte_contour_centre(s, 128, 92, l, UI_OR, COUL(10, 8, 18), 1);
        int y = 108;
        Personnage tous[12];
        int n = exploration_groupe_complet(tous, 12);
        for (int k = 0; k < n; k++) {
            int g = equipe_gagner_xp(tous[k], xp_gagne);
            if (g && !k) SON(NIVEAU);
            if (g && y < 164) {
                snprintf(l, sizeof(l), "%s passe au niveau %d !", perso_nom(tous[k]), equipe_niveau(tous[k]));
                ui_texte_contour_centre(s, 128, y, l, COUL(140, 255, 160), COUL(10, 8, 18), 1);
                y += 14;
            }
        }
        if (butin[0]) {
            snprintf(l, sizeof(l), "Trouvé : %s", butin);
            ui_texte_contour_centre(s, 128, y < 166 ? y : 166, l, COUL(200, 220, 255), COUL(10, 8, 18), 1);
        }
        ui_texte_contour_centre(s, 128, 180, "(touche l'écran)", UI_TEXTE_DOUX, COUL(10, 8, 18), 1);
        return;
    }
    if (tous_heros_ko()) {
        if (courage < 3) courage++;             // v0.42 : la prochaine tentative sera plus douce
        snprintf(courage_groupe, sizeof(courage_groupe), "%s", groupe_demande);
        phase = P_FIN; resultat = COMBAT_DEFAITE; return;
    }
    for (int essai = 0; essai < nb_ordre * 2; essai++) {
        tour++;
        if (tour >= nb_ordre) {
            tour = 0;
            tours_scriptes++;
            if (bouclier > 0) bouclier--;
            for (int i = 0; i < nb_heros; i++) if (H[i].provoque > 0) H[i].provoque--;
            for (int i = 0; i < nb_enn; i++) if (E[i].affaibli > 0) E[i].affaibli--;
        }
        int o = ordre[tour];
        if (o >= 0 && H[o].pv > 0) { aller_menu_heros(o); return; }
        if (o < 0 && E[-o - 1].pv > 0) { lancer_tour_ennemi(-o - 1); return; }
    }
}

void combat_demarrer(void)
{
    nb_heros = 0;
    static const int PX[3] = { 84, 60, 36 }, PY[3] = { 124, 148, 172 };
    for (int i = 0; i < nb_equipe_demandee && nb_heros < MAX_HEROS; i++) {
        Heros *h = &H[nb_heros];
        memset(h, 0, sizeof(*h));
        h->p = equipe_demandee[i];
        h->s = equipe_stats(h->p);
        h->pv = equipe_pv(h->p) > 0 ? equipe_pv(h->p) : 1;
        h->pm = equipe_pm(h->p);
        h->x = h->x0 = PX[nb_heros];
        h->y = h->y0 = PY[nb_heros];
        nb_heros++;
    }
    if (!nb_heros) {
        memset(&H[0], 0, sizeof(H[0]));
        H[0].p = P_XAVIER; H[0].s = equipe_stats(P_XAVIER);
        H[0].pv = H[0].s.pv_max; H[0].pm = H[0].s.pm_max;
        H[0].x = H[0].x0 = PX[0]; H[0].y = H[0].y0 = PY[0];
        nb_heros = 1;
    }
    nb_enn = 0;
    elan = 0;
    if (strcmp(courage_groupe, groupe_demande)) courage = 0;
    fuite_possible = true;
    const Groupe *g = NULL;
    for (int i = 0; i < NB_GROUPES; i++)
        if (groupe_demande[0] && !strcmp(GROUPES[i].id, groupe_demande)) { g = &GROUPES[i]; break; }
    if (g) {
        for (int k = 0; k < 3 && g->membres[k]; k++) {
            Ennemi *e = &E[nb_enn++];
            memset(e, 0, sizeof(*e));
            e->t = type_ennemi(g->membres[k]);
            snprintf(e->nom, sizeof(e->nom), "%s", e->t->nom);
            e->pv = e->pv_max = e->t->pv;
            e->att = e->t->att;
            e->annule = est_nox(e); nox_repare = false;
        }
        fuite_possible = !g->boss;
        if (g->boss) {
            int gros = 0;
            for (int k = 1; k < nb_enn; k++) if (E[k].pv > E[gros].pv) gros = k;
            E[gros].boss = true;
        }
        combat_scripte = !strcmp(g->id, "nox_final") || !strcmp(g->id, "chaos_d4")   // v0.34 : Chaos contrôlé
                         || !strcmp(g->id, "chaos_d5");
        tours_scriptes = 0;
    } else {
        Ennemi *e = &E[nb_enn++];
        memset(e, 0, sizeof(*e));
        e->t = &ENNEMIS[0];
        snprintf(e->nom, sizeof(e->nom), "%s", nom_perso);
        e->pv = e->pv_max = pv_perso;
        e->att = e->t->att;
    }
    static const int EX[3][3] = { { 196, 0, 0 }, { 186, 220, 0 }, { 182, 220, 200 } };
    static const int EY[3][3] = { { 150, 0, 0 }, { 130, 164, 0 }, { 124, 148, 176 } };
    for (int i = 0; i < nb_enn; i++) {
        E[i].x = E[i].x0 = EX[nb_enn - 1][i];
        E[i].y = E[i].y0 = EY[nb_enn - 1][i];
    }
    for (int i = 0; i < NB_EFFETS; i++) effets[i].t = -1;
    for (int i = 0; i < 4; i++) etoiles[i].t = 0;
    bouclier = 0;
    msg_t = 0;
    orbe_x = -40;
    resultat = COMBAT_EN_COURS;
    sprites_tout_cacher();
    carte_remplir_damier(T_ARENE_1, T_ARENE_2);
    calculer_ordre();
    tour_suivant();
    musique_combat(E[0].boss || (nb_enn > 1 && E[1].boss));
    if (est_nox(&E[0])) musique(MUS_DEVOREUR);      // v0.61
    if (courage) annoncer("L'équipe reprend courage !", COUL(255, 220, 140), 80);
    dessiner_scene();
}

static int toucher_liste(int nb)
{
    if (!entrees.touche) return -1;
    for (int i = 0; i < nb; i++) {
        Bouton b = bouton_liste(i, "");
        if (bouton_touche(&b, entrees.tx, entrees.ty)) return i;
    }
    return -1;
}

static bool retour_demande(void)
{
    return (entrees.touche && bouton_touche(&B_RETOUR, entrees.tx, entrees.ty))
           || (entrees.appuis & KEY_B);
}

static void commencer_action(void)
{
    sous_t = 0;
    t = 0;
    rebonds = 0;
    if (action == ACT_BOND) {
        phase = P_BOND;
        annoncer("Appuie quand il retombe sur l'ennemi !", COUL(255, 240, 200), 50);
    } else if (action == ACT_FRAPPE) {
        phase = P_FRAPPE;
    } else if (action == ACT_ELAN) {
        phase = P_ELAN;
        elan = 0;
        elan_n = elan_ok = 0;
        elan_qui = actif;
        elan_suivant();
        SON(ELAN);
        annoncer("L'Élan ! Suis les lettres !", COUL(255, 220, 120), 40);
    } else if (action == ACT_EQUIPE) {
        phase = P_EQUIPE;
        passes = passes_ok = 0;
        porteur = actif;
        lancer_passe();
    } else {
        phase = P_OBJET_ANIM;
    }
    dessiner_bas(NULL);
}

static int seul_ennemi(void)
{
    int n = 0, qui = -1;
    for (int i = 0; i < nb_enn; i++) if (E[i].pv > 0) { n++; qui = i; }
    return n == 1 ? qui : -1;
}

ResultatCombat combat_maj(void)
{
    t++;
    mettre_a_jour_sauts();
    switch (phase) {
    case P_MENU: {
        int c = -1;
        if (entrees.touche)
            for (int i = 0; i < 6; i++) if (bouton_touche(&B_ACT[i], entrees.tx, entrees.ty)) c = i;
        if (entrees.appuis & KEY_A) c = 0;
        if (entrees.appuis & KEY_Y) c = 1;
        if (entrees.appuis & KEY_X) c = 2;
        if (entrees.appuis & (KEY_L | KEY_R)) c = 5;
        if (c == 5) {
            if (elan < ELAN_MAX) { if (entrees.touche) annoncer("L'Élan n'est pas plein", COUL(220, 220, 220), 50); c = -1; }
            else { action = ACT_ELAN; cible = 0; commencer_action(); break; }
        }
        if (c == 0 || c == 1) {
            action = c == 0 ? ACT_BOND : ACT_FRAPPE;
            if (seul_ennemi() >= 0) { cible = seul_ennemi(); commencer_action(); }   // v0.42 : pas de question inutile
            else { phase = P_CIBLE; dessiner_bas("Quel ennemi ?"); }
        } else if (c == 2) {
            const Sort *so = equipe_sort(H[actif].p);
            if (!so) annoncer("Pas d'attaque d'équipe", COUL(220, 220, 220), 60);
            else if (H[actif].pm < so->cout) annoncer("Pas assez de PE", COUL(220, 220, 220), 60);
            else {
                action = ACT_EQUIPE;
                if ((so->effet == SORT_DEGATS || so->effet == SORT_SANG) && seul_ennemi() >= 0) { H[actif].pm -= so->cout; cible = seul_ennemi(); commencer_action(); }
                else if (so->effet == SORT_DEGATS || so->effet == SORT_SANG) { phase = P_CIBLE; dessiner_bas("Quel ennemi ?"); }
                else if (so->effet == SORT_SOIN_ALLIE) { phase = P_ALLIE; dessiner_bas("Qui soigner en priorité ?"); }
                else { H[actif].pm -= so->cout; cible = 0; commencer_action(); }
            }
        } else if (c == 3) {
            action = ACT_OBJET;
            phase = P_OBJET;
            page_objets = 0;
            dessiner_bas("Quel objet ?");
        } else if (c == 4) {
            if (!fuite_possible) annoncer("Impossible de fuir !", COUL(255, 160, 140), 60);
            else if (alea(100) < 60) {
                for (int i = 0; i < nb_heros; i++) equipe_regler(H[i].p, H[i].pv ? H[i].pv : 1, H[i].pm);
                phase = P_FIN;
                resultat = COMBAT_FUITE;
                sprites_tout_cacher();
                surf_effacer(&ecran_haut, TRANSPARENT);
                return resultat;
            } else {
                annoncer("La fuite a échoué !", COUL(255, 160, 140), 50);
                tour_suivant();
            }
        }
        break;
    }
    case P_CIBLE: {
        int ligne = toucher_liste(nb_enn), i = -1;
        for (int k = 0, n = 0; k < nb_enn && ligne >= 0; k++)
            if (E[k].pv > 0 && n++ == ligne) i = k;
        if (entrees.appuis & KEY_A)
            for (int k = 0; k < nb_enn; k++) if (E[k].pv > 0) { i = k; break; }
        if (i >= 0) {
            cible = i;
            if (action == ACT_EQUIPE) H[actif].pm -= equipe_sort(H[actif].p)->cout;
            commencer_action();
        } else if (retour_demande()) aller_menu_heros(actif);
        break;
    }
    case P_ALLIE:
    case P_OBJET_CIBLE: {
        int i = toucher_liste(nb_heros);
        if (i >= 0) {
            cible = i;
            if (phase == P_ALLIE) H[actif].pm -= equipe_sort(H[actif].p)->cout;
            commencer_action();
        } else if (retour_demande()) aller_menu_heros(actif);
        break;
    }
    case P_OBJET: {
        int i = toucher_liste(3);
        if ((entrees.touche && objets_dispo() > 3 && bouton_touche(&B_SUITE, entrees.tx, entrees.ty))
            || ((entrees.appuis & (KEY_R | KEY_RIGHT)) && objets_dispo() > 3)) {
            page_objets = (page_objets + 1) * 3 < objets_dispo() ? page_objets + 1 : 0;
            dessiner_bas("Quel objet ?");
        } else if (i >= 0) {
            int o = objet_a_la_ligne(i);
            if (o >= 0) {
                objet_choisi = o;
                if (OBJETS[o].tous) { cible = 0; commencer_action(); }
                else { phase = P_OBJET_CIBLE; dessiner_bas("Pour qui ?"); }
            }
        } else if (retour_demande()) aller_menu_heros(actif);
        break;
    }
    case P_BOND: maj_bond(); break;
    case P_FRAPPE: maj_frappe(); break;
    case P_EQUIPE: maj_equipe(); break;
    case P_ELAN: maj_elan(); break;
    case P_OBJET_ANIM:
        H[actif].saut_h = t < 10 ? t * 2 : t < 20 ? (20 - t) * 2 : 0;
        if (t == 12) utiliser_objet_combat();
        if (t > 40) { H[actif].saut_h = 0; dessiner_bas(NULL); tour_suivant(); }
        break;
    case P_ENN_PREPARE: case P_ENN_RUEE: case P_ENN_PIQUE: case P_ENN_ONDE: case P_ENN_ORBE:
    case P_ENN_PLUIE:
    case P_ENN_RETOUR:
        maj_ennemi();
        break;
    case P_FIN_VICTOIRE:
        if (t > 20 && (entrees.touche || (entrees.appuis & (KEY_A | KEY_B)))) {
            phase = P_FIN;
            resultat = COMBAT_VICTOIRE;
            sprites_tout_cacher();
            surf_effacer(&ecran_haut, TRANSPARENT);
            return resultat;
        }
        break;
    case P_FIN:
        return resultat;
    }
    if (phase == P_FIN) return resultat;
    // les cartes des héros suivent les PV
    static int signature = -1;
    int sig = phase;
    for (int i = 0; i < nb_heros; i++) sig = sig * 31 + H[i].pv * 7 + H[i].pm;
    if (sig != signature && phase != P_FIN_VICTOIRE && phase > P_OBJET_CIBLE) {
        signature = sig;
        for (int i = 0; i < nb_heros; i++) carte_heros(&ecran_bas, i, false);
        if (phase >= P_BOND && phase <= P_ENN_RETOUR)
            for (int i = 0; i < nb_heros; i++) carte_heros(&ecran_bas, i, true);
    }
    dessiner_scene();
    return COMBAT_EN_COURS;
}

void combat_redessiner(void)
{
    if (phase == P_MENU) aller_menu_heros(actif);
    else dessiner_bas(NULL);
}

int combat_apparence(const char *groupe)
{
    for (int i = 0; i < NB_GROUPES; i++) {
        if (strcmp(GROUPES[i].id, groupe)) continue;
        if (GROUPES[i].boss) return S16_BOSS;
        int f = type_ennemi(GROUPES[i].membres[0])->forme;
        if (f == 1 || f == 8 || f == 19 || f == 27 || f == 30 || f == 33 || f == 36 || f == 39 || f == 40 || f == 44 || f == 46 || f == 50 || f == 54 || f == 59 || f == 60 || f == 65 || f == 72) return S16_AILE;
        if (f == 5 || f == 11 || f == 17 || f == 18 || f == 21 || f == 24) return S16_BETE;
        if (f == 2 || f == 3 || f == 6 || f == 14 || f == 23 || f == 28) return S16_ARMURE;
        return S16_OMBRE;
    }
    return S16_OMBRE;
}
