#include <nds.h>
#include <string.h>
#include "magie.h"
#include "graphismes.h"

// Couleur de chaque catégorie de sort
static const u8 COULEURS[5][3] = {
    { 232, 28, 36 },    // démoniaque : rouge
    { 250, 140, 28 },   // angélique : orange
    { 60, 212, 90 },    // soin : vert
    { 26, 20, 32 },     // interdite : noir
    { 160, 70, 235 },   // v0.31 : la magie de Nox est violette (DidiKaria)
};

// Catégorie de la couleur NATURELLE des yeux (d'après les fiches), sinon aucune
static CategorieSort naturelle(Personnage p)
{
    switch (p) {
    case P_XAVIER: case P_ANGEL_ANGE: return SORT_ANGELIQUE;            // yeux orange
    case P_SOREN: case P_ANGEL_DEMON: case P_SETH: case P_SETH_ELEVE: case P_ANGEL_ELEVE: return SORT_DEMONIAQUE; // yeux rouges
    case P_ELINA: return SORT_SOIN;                                       // yeux verts
    default: return SORT_AUCUN;   // bleus, dorés, violets, jaunes, gris...
    }
}

static CategorieSort actif[PERSO_NB];
static bool init;

CategorieSort magie_categorie(const char *n)
{
    if (!strcmp(n, "rouge") || !strcmp(n, "demoniaque") || !strcmp(n, "démoniaque"))
        return SORT_DEMONIAQUE;
    if (!strcmp(n, "orange") || !strcmp(n, "angelique") || !strcmp(n, "angélique"))
        return SORT_ANGELIQUE;
    if (!strcmp(n, "vert") || !strcmp(n, "soin"))
        return SORT_SOIN;
    if (!strcmp(n, "noir") || !strcmp(n, "interdite") || !strcmp(n, "interdit"))
        return SORT_INTERDIT;
    if (!strcmp(n, "violet") || !strcmp(n, "nox"))
        return SORT_NOX;
    return SORT_AUCUN;
}

static void initialiser(void)
{
    if (init) return;
    for (int i = 0; i < PERSO_NB; i++) actif[i] = SORT_AUCUN;
    init = true;
}

void magie_lancer(Personnage p, CategorieSort c)
{
    initialiser();
    if ((unsigned)p < PERSO_NB) actif[p] = c;
}

void magie_finir(Personnage p)
{
    initialiser();
    if ((unsigned)p < PERSO_NB) {
        actif[p] = SORT_AUCUN;
        perso_yeux(p, 0);
    }
}

void magie_tout_finir(void)
{
    for (int i = 0; i < PERSO_NB; i++)
        magie_finir((Personnage)i);
}

bool magie_yeux_brillent(Personnage p)
{
    initialiser();
    return (unsigned)p < PERSO_NB && actif[p] != SORT_AUCUN && actif[p] == naturelle(p);
}

void magie_maj(int temps)
{
    initialiser();
    for (int p = 0; p < PERSO_NB; p++) {
        if (actif[p] == SORT_AUCUN)
            continue;
        const u8 *c = COULEURS[actif[p]];
        int r = c[0], g = c[1], b = c[2];
        if (magie_yeux_brillent((Personnage)p)) {
            // même couleur : les yeux brillent (pulsation vers le blanc)
            int t = temps % 24;
            int k = (t < 12 ? t : 24 - t) * 10;    // 0..120 sur 256
            r += (255 - r) * k >> 8;
            g += (255 - g) * k >> 8;
            b += (255 - b) * k >> 8;
        }
        perso_yeux((Personnage)p, RGB15(r >> 3, g >> 3, b >> 3));
    }
}
