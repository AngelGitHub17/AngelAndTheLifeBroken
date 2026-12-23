// L'équipe (v0.16) : niveaux, expérience, points de vie (PV) et de magie (PM)
// de chaque personnage. Les valeurs sont une PROPOSITION de Claude, à équilibrer.
#pragma once
#include <nds.h>
#include <stdio.h>
#include "graphismes.h"

typedef struct {
    int pv_max, pm_max, att, def, vit;
} Stats;

typedef enum {
    SORT_DEGATS,          // un ennemi
    SORT_DEGATS_TOUS,     // tous les ennemis
    SORT_SOIN_ALLIE,      // un allié
    SORT_AFFAIBLIR,       // l'attaque des ennemis baisse (3 tours)
    SORT_BOUCLIER,        // l'équipe ne prend que la moitié des dégâts (2 tours)
    SORT_PROVOCATION,     // les ennemis visent ce héros (2 tours), défense en hausse
    SORT_SANG,          // v0.54 : blesse un ennemi, et rend un peu de PV à l'équipe (Karia)
    SORT_AUCUN_
} EffetSort;

typedef struct {
    const char *nom;
    EffetSort effet;
    int cout;             // en PM
    int puissance;        // en % de l'attaque (ou soin de base)
    int categorie;        // CategorieSort (couleur des yeux) ou -1
} Sort;

const char *perso_nom(Personnage p);
void equipe_nouvelle_partie(void);
Stats equipe_stats(Personnage p);         // valeurs maximales au niveau actuel
const Sort *equipe_sort(Personnage p);    // NULL si aucun
void equipe_devenir(Personnage de, Personnage a);  // v0.44 : les deux formes d'Angel partagent leur niveau
int equipe_niveau(Personnage p);
int equipe_pv(Personnage p);
int equipe_pm(Personnage p);
void equipe_regler(Personnage p, int pv, int pm);
void equipe_soigner_tout(void);
void equipe_rattraper(Personnage p, int niveau);   // v0.44 : un nouveau venu rejoint l'équipe à son niveau
// Ajoute l'expérience ; renvoie le nombre de niveaux gagnés
int equipe_gagner_xp(Personnage p, int xp);
int equipe_xp_suivant(Personnage p);      // expérience qui manque avant le niveau suivant
void equipe_ecrire(FILE *f);
bool equipe_lire_ligne(const char *ligne); // « heros ... » ; true si la ligne est reconnue
