// L'équipe (v0.16) : voir equipe.h
#include "equipe.h"
#include "magie.h"
#include <stdlib.h>
#include <string.h>

typedef struct {
    Stats base;           // au niveau 1
    Sort sort;
} Fiche;

// PROPOSITION de Claude : statistiques de départ et sorts de combat.
// Les catégories de sort suivent les fiches (yeux : orange angélique, rouge
// démoniaque, vert soin) ; -1 = pas d'effet sur les yeux (catégorie non définie).
static const Fiche FICHES[PERSO_NB] = {
    [P_XAVIER]      = { { 30, 12, 6, 4, 5 }, { "Lumière", SORT_DEGATS, 3, 160, SORT_ANGELIQUE } },
    [P_KAEL]        = { { 24, 14, 5, 3, 7 }, { "Distorsion", SORT_DEGATS_TOUS, 4, 90, -1 } },
    [P_LEO]         = { { 24, 12, 7, 3, 6 }, { "Flammèche", SORT_DEGATS, 3, 180, -1 } },
    [P_NOAM]        = { { 22, 14, 5, 3, 8 }, { "Voile d'ombre", SORT_AFFAIBLIR, 4, 30, -1 } },
    [P_ELINA]       = { { 22, 16, 4, 3, 6 }, { "Soin", SORT_SOIN_ALLIE, 3, 12, SORT_SOIN } },
    [P_SOREN]       = { { 26, 12, 8, 4, 5 }, { "Éclat", SORT_DEGATS, 5, 220, SORT_DEMONIAQUE } },
    [P_ANGEL_DEMON] = { { 28, 20, 9, 3, 7 }, { "Petit sort", SORT_DEGATS, 1, 125, SORT_DEMONIAQUE } },
    [P_ANGEL_ANGE]  = { { 30, 20, 6, 5, 7 }, { "Petit sort", SORT_DEGATS, 1, 120, SORT_ANGELIQUE } },
    [P_ELIOR]       = { { 30, 14, 6, 5, 5 }, { "Bouclier", SORT_BOUCLIER, 4, 50, -1 } },
    [P_SETH]        = { { 32, 0, 7, 5, 5 }, { "Provocation", SORT_PROVOCATION, 0, 0, -1 } },
    // Chaos (chapitre 2) : sa magie du Chaos dérègle les sorts (PROPOSITION)
    [P_CHAOS]       = { { 30, 18, 8, 4, 8 }, { "Désordre", SORT_DEGATS_TOUS, 4, 110, -1 } },
    // Karia (chapitre 5) : la magie du Sang ; une lame, et une part revient à toute l'équipe (PROPOSITION)
    // v0.58 : autrefois. La foudre de Seth n'était pas scellée (sa fiche) ; les petits sorts d'Angel ; la magie de Nox (PROPOSITION : valeurs)
    [P_SETH_ELEVE]  = { { 32, 18, 8, 5, 6 }, { "Foudre", SORT_DEGATS_TOUS, 4, 110, SORT_DEMONIAQUE } },
    [P_ANGEL_ELEVE] = { { 28, 20, 9, 4, 7 }, { "Petit sort", SORT_DEGATS, 1, 125, SORT_DEMONIAQUE } },
    [P_NOX_ELEVE]   = { { 30, 18, 8, 4, 8 }, { "Main d'ombre", SORT_DEGATS, 4, 190, SORT_NOX } },
    [P_KARIA]       = { { 34, 18, 8, 4, 7 }, { "Lame de sang", SORT_SANG, 4, 170, SORT_DEMONIAQUE } },
};

const char *perso_nom(Personnage p)
{
    static const char *const N[PERSO_NB] = {
        "Xavier", "Kaël", "Léo", "Noam", "Élina", "Soren", "Angel", "Angel", "Elior", "Elior",
        "Nox", "Seth", "Gardien", "Détenu", "Élève", "Habitant", "Chaos", "Léo", "Elior", "Habitante",
        "Habitant", "Ancien", "Ancienne", "Enfant", "Elior", "Karia", "Ombre", "Seth", "Angel", "Nox", "Côme" };
    return (p >= 0 && p < PERSO_NB) ? N[p] : "?";
}

static const Fiche FICHE_DEFAUT = { { 20, 10, 5, 3, 5 }, { NULL, SORT_AUCUN_, 0, 0, -1 } };

static struct {
    int niveau, xp, pv, pm;
} heros[PERSO_NB];

static const Fiche *fiche(Personnage p)
{
    if (p < 0 || p >= PERSO_NB || FICHES[p].base.pv_max == 0) return &FICHE_DEFAUT;
    return &FICHES[p];
}

Stats equipe_stats(Personnage p)
{
    Stats s = fiche(p)->base;
    int n = (p >= 0 && p < PERSO_NB && heros[p].niveau > 0) ? heros[p].niveau : 1;
    s.pv_max += (n - 1) * 4;
    if (s.pm_max > 0) s.pm_max += (n - 1) * 2;
    s.att += n - 1;
    s.def += (n - 1) * 2 / 3;
    s.vit += (n - 1) / 2;
    return s;
}

const Sort *equipe_sort(Personnage p)
{
    const Fiche *f = fiche(p);
    return f->sort.nom ? &f->sort : NULL;
}

void equipe_nouvelle_partie(void)
{
    memset(heros, 0, sizeof(heros));
    for (int p = 0; p < PERSO_NB; p++) heros[p].niveau = 1;
    equipe_soigner_tout();
}

void equipe_soigner_tout(void)
{
    for (int p = 0; p < PERSO_NB; p++) {
        if (heros[p].niveau <= 0) heros[p].niveau = 1;
        Stats s = equipe_stats(p);
        heros[p].pv = s.pv_max;
        heros[p].pm = s.pm_max;
    }
}

void equipe_rattraper(Personnage p, int niveau)
{
    if (p < 0 || p >= PERSO_NB || heros[p].niveau >= niveau) return;
    heros[p].niveau = niveau > 99 ? 99 : niveau;
    heros[p].xp = 0;
    Stats s = equipe_stats(p);
    heros[p].pv = s.pv_max;
    heros[p].pm = s.pm_max;
}

void equipe_devenir(Personnage de, Personnage a)
{
    heros[a] = heros[de];
    equipe_regler(a, heros[de].pv, heros[de].pm);
}

int equipe_niveau(Personnage p) { return heros[p].niveau; }
int equipe_pv(Personnage p) { return heros[p].pv; }
int equipe_pm(Personnage p) { return heros[p].pm; }

void equipe_regler(Personnage p, int pv, int pm)
{
    Stats s = equipe_stats(p);
    heros[p].pv = pv < 0 ? 0 : pv > s.pv_max ? s.pv_max : pv;
    heros[p].pm = pm < 0 ? 0 : pm > s.pm_max ? s.pm_max : pm;
}

// v0.42 : courbe plus raide (l'ancienne menait au niveau 134 pour un jeu plafonné à 99) ;
// les ennemis sont réglés sur elle par outils/equilibrer.py
static int xp_pour(int niveau) { return 10 + niveau * 11 + niveau * niveau * 135 / 100; }

int equipe_xp_suivant(Personnage p) { return xp_pour(heros[p].niveau) - heros[p].xp; }

int equipe_gagner_xp(Personnage p, int xp)
{
    int gagnes = 0;
    heros[p].xp += xp;
    while (heros[p].niveau < 99 && heros[p].xp >= xp_pour(heros[p].niveau)) {
        heros[p].xp -= xp_pour(heros[p].niveau);
        heros[p].niveau++;
        gagnes++;
    }
    if (gagnes) {                      // un niveau gagné soigne complètement
        Stats s = equipe_stats(p);
        heros[p].pv = s.pv_max;
        heros[p].pm = s.pm_max;
    }
    return gagnes;
}

void equipe_ecrire(FILE *f)
{
    for (int p = 0; p < PERSO_NB; p++)
        fprintf(f, "heros2 %d %d %d %d %d\n", p, heros[p].niveau, heros[p].xp, heros[p].pv,
                heros[p].pm);
}

bool equipe_lire_ligne(const char *ligne)
{
    if (strncmp(ligne, "heros", 5)) return false;
    bool ancien = ligne[5] == ' ';
    int p, n, xp, pv, pm;
    if (sscanf(ligne + (ancien ? 6 : 7), "%d %d %d %d %d", &p, &n, &xp, &pv, &pm) == 5 && p >= 0 && p < PERSO_NB) {
        if (n < 1) n = 1;
        if (n > 99) n = 99;
        heros[p].niveau = n;
        heros[p].xp = xp;
        heros[p].pv = pv;
        heros[p].pm = pm;
        if (ancien) {                  // sauvegarde d'avant la v0.42 : même expérience, nouvelle courbe
            int total = xp + 8 * (n - 1) + 7 * n * (n - 1) / 2;
            heros[p].niveau = 1;
            heros[p].xp = 0;
            equipe_gagner_xp(p, total);
            Stats s = equipe_stats(p);
            heros[p].pv = s.pv_max;
            heros[p].pm = s.pm_max;
        }
    }
    return true;
}
