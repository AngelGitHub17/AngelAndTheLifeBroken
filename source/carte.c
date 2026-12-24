#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "carte.h"
#include "gen/totaux.h"
#include "gen/textes.h"
#include "fichiers.h"
#include "gen/gfx_personnages.h"

// ---------------------------------------------------------------------------
// Drapeaux
// ---------------------------------------------------------------------------
#define MAX_DRAPEAUX 2048   // v0.19 : de la place pour les 8 mondes
static char drapeaux[MAX_DRAPEAUX][NOM_MAX];
static int nb_drapeaux;

// v0.40.1 : les noms sont gardés sur NOM_MAX - 1 lettres ; on compare donc sur cette longueur,
// sinon un nom long (« enigme_lucioles_cercle_lanternes ») n'était jamais retrouvé.
bool drapeau(const char *nom)
{
    for (int i = 0; i < nb_drapeaux; i++)
        if (strncmp(drapeaux[i], nom, NOM_MAX - 1) == 0)
            return true;
    return false;
}

void drapeau_lever(const char *nom)
{
    if (drapeau(nom) || nb_drapeaux >= MAX_DRAPEAUX)
        return;
    snprintf(drapeaux[nb_drapeaux++], NOM_MAX, "%s", nom);
}

void drapeau_baisser(const char *nom)
{
    for (int i = 0; i < nb_drapeaux; i++)
        if (strncmp(drapeaux[i], nom, NOM_MAX - 1) == 0) {
            snprintf(drapeaux[i], NOM_MAX, "%s", drapeaux[--nb_drapeaux]);
            return;
        }
}

void drapeaux_effacer(void)
{
    nb_drapeaux = 0;
}

int drapeaux_nb(void) { return nb_drapeaux; }
const char *drapeau_n(int i) { return drapeaux[i]; }

// ---------------------------------------------------------------------------
// Sac
// ---------------------------------------------------------------------------
static char sac[MAX_OBJETS_SAC][48];
static int nb_sac;

void sac_ajouter(const char *nom)
{
    if (nb_sac < MAX_OBJETS_SAC)
        snprintf(sac[nb_sac++], 48, "%s", nom);
}
int sac_nb(void) { return nb_sac; }
const char *sac_objet(int i) { return sac[i]; }
void sac_vider(void) { nb_sac = 0; }

bool sac_contient(const char *nom)
{
    for (int i = 0; i < nb_sac; i++)
        if (!strcmp(sac[i], nom)) return true;
    return false;
}

void sac_retirer(const char *nom)
{
    for (int i = 0; i < nb_sac; i++)
        if (!strcmp(sac[i], nom)) {
            for (int j = i; j < nb_sac - 1; j++) memcpy(sac[j], sac[j + 1], 48);
            nb_sac--;
            return;
        }
}

int drapeaux_compter(const char *prefixe)
{
    int n = 0, l = strlen(prefixe);
    for (int i = 0; i < nb_drapeaux; i++)
        if (!strncmp(drapeaux[i], prefixe, l)) n++;
    return n;
}

// ---------------------------------------------------------------------------
// Utilitaires
// ---------------------------------------------------------------------------
int carte_perso_par_nom(const char *nom)
{
    static const char *const NOMS[] = {
        "P_XAVIER", "P_KAEL", "P_LEO", "P_NOAM", "P_ELINA", "P_SOREN", "P_ANGEL_DEMON",
        "P_ANGEL_ANGE", "P_ELIOR", "P_ELIOR_DEMON", "P_NOX", "P_SETH", "P_GARDIEN",
        "P_DETENU", "P_ELEVE", "P_HABITANT", "P_CHAOS", "P_LEO_FRERE", "P_ELIOR_OEIL", "P_HABITANTE", "P_HOMME",
        "P_ANCIEN", "P_ANCIENNE", "P_ENFANT", "P_ELIOR_BLESSE", "P_KARIA", "P_OMBRE",
        "P_SETH_ELEVE", "P_ANGEL_ELEVE", "P_NOX_ELEVE", "P_COME",
    };
    _Static_assert(sizeof(NOMS) / sizeof(NOMS[0]) == PERSO_NB,
                   "liste des noms de personnages à mettre à jour");
    for (int i = 0; i < PERSO_NB; i++)
        if (strcmp(nom, NOMS[i]) == 0)
            return i;
    return -1;
}

bool direction_lire(const char *m, Direction *d)
{
    if (!strcmp(m, "haut")) *d = HAUT;
    else if (!strcmp(m, "bas")) *d = BAS;
    else if (!strcmp(m, "gauche")) *d = GAUCHE;
    else if (!strcmp(m, "droite")) *d = DROITE;
    else return false;
    return true;
}

// Découpe une ligne en mots (au plus n) ; renvoie le nombre de mots
static int mots(char *ligne, char **m, int n)
{
    int k = 0;
    char *p = ligne;
    while (*p && k < n) {
        while (*p == ' ' || *p == '\t') p++;
        if (!*p) break;
        m[k++] = p;
        while (*p && *p != ' ' && *p != '\t') p++;
        if (*p) *p++ = 0;
    }
    return k;
}

static void copier(char *dst, const char *src, int taille)
{
    snprintf(dst, taille, "%s", src);
}

// ---------------------------------------------------------------------------
// Lecture d'une carte
// ---------------------------------------------------------------------------
static void ligne_objet(Carte *c, char *ligne)
{
    char *m[16];
    int n = mots(ligne, m, 16);
    if (n == 0) return;

    // condition éventuelle en tête de ligne
    while (n >= 2 && (!strcmp(m[0], "si") || !strcmp(m[0], "si_pas"))) {
        bool leve = drapeau(m[1]);
        if (!strcmp(m[0], "si") ? !leve : leve)
            return;
        for (int i = 2; i < n; i++) m[i - 2] = m[i];
        n -= 2;
    }
    if (n == 0) return;

    if (!strcmp(m[0], "entree") && n >= 5 && c->nb_entrees < CARTE_MAX_ENTREES) {
        Entree *e = &c->entrees[c->nb_entrees++];
        copier(e->nom, m[1], sizeof(e->nom));
        e->x = atoi(m[2]);
        e->y = atoi(m[3]);
        e->dir = BAS;
        direction_lire(m[4], &e->dir);
    } else if (!strcmp(m[0], "sortie") && n >= 5 && c->nb_sorties < CARTE_MAX_SORTIES) {
        Sortie *s = &c->sorties[c->nb_sorties++];
        s->x = atoi(m[1]);
        s->y = atoi(m[2]);
        copier(s->carte, m[3], sizeof(s->carte));
        copier(s->entree, m[4], sizeof(s->entree));
    } else if (!strcmp(m[0], "pnj") && n >= 6 && c->nb_pnj < CARTE_MAX_PNJ) {
        PnjCarte *p = &c->pnj[c->nb_pnj++];
        copier(p->id, m[1], sizeof(p->id));
        p->perso = carte_perso_par_nom(m[2]);
        if (p->perso < 0) p->perso = 0;
        p->x = atoi(m[3]);
        p->y = atoi(m[4]);
        p->dir = BAS;
        direction_lire(m[5], &p->dir);
        p->action = PNJ_RIEN;
        p->visible = true;
        if (n >= 8 && !strcmp(m[6], "parler")) {
            p->action = PNJ_PARLER;
            copier(p->cible, m[7], sizeof(p->cible));
        } else if (n >= 8 && !strcmp(m[6], "evenement")) {
            p->action = PNJ_EVENEMENT;
            copier(p->cible, m[7], sizeof(p->cible));
        }
    } else if (!strcmp(m[0], "cacher") && n >= 2) {
        for (int i = 0; i < c->nb_pnj; i++)
            if (!strcmp(c->pnj[i].id, m[1]))
                c->pnj[i].visible = false;
    } else if (!strcmp(m[0], "tuile") && n >= 4) {
        int x = atoi(m[1]), y = atoi(m[2]);
        if (x >= 0 && y >= 0 && x < c->w && y < c->h)
            c->grille[y][x] = m[3][0];
    } else if (!strcmp(m[0], "remplacer") && n >= 3) {
        // remplacer A B : toutes les cases A de la carte deviennent B (v0.20)
        for (int y = 0; y < c->h; y++)
            for (int x = 0; x < c->w; x++)
                if (c->grille[y][x] == m[1][0]) c->grille[y][x] = m[2][0];
    } else if (!strcmp(m[0], "declencheur") && n >= 4 && c->nb_decl < CARTE_MAX_DECL) {
        Declencheur *d = &c->decl[c->nb_decl++];
        d->x = atoi(m[1]);
        d->y = atoi(m[2]);
        copier(d->evenement, m[3], sizeof(d->evenement));
    } else if (!strcmp(m[0], "theme") && n >= 2) {
        c->theme = !strcmp(m[1], "ecole") ? THEME_ECOLE
                 : !strcmp(m[1], "manoir") ? THEME_MANOIR
                 : !strcmp(m[1], "brumevent") ? THEME_BRUMEVENT
                 : !strcmp(m[1], "cendrelune") ? THEME_CENDRELUNE
                 : !strcmp(m[1], "reflets") ? THEME_REFLETS
                 : !strcmp(m[1], "sources") ? THEME_SOURCES
                 : !strcmp(m[1], "basalte") ? THEME_BASALTE
                 : !strcmp(m[1], "orages") ? THEME_ORAGES
                 : !strcmp(m[1], "remparts") ? THEME_REMPARTS
                 : !strcmp(m[1], "sablier") ? THEME_SABLIER
                 : !strcmp(m[1], "chateau") ? THEME_CHATEAU
                 : !strcmp(m[1], "labo") ? THEME_LABO
                 : !strcmp(m[1], "archipel") ? THEME_ARCHIPEL
                 : !strcmp(m[1], "verre") ? THEME_VERRE
                 : !strcmp(m[1], "etoiles") ? THEME_ETOILES
                 : !strcmp(m[1], "geant") ? THEME_GEANT
                 : !strcmp(m[1], "seuil") ? THEME_SEUIL
                 : !strcmp(m[1], "abysses") ? THEME_ABYSSES
                 : !strcmp(m[1], "glace") ? THEME_GLACE
                 : !strcmp(m[1], "rouages") ? THEME_ROUAGES
                 : !strcmp(m[1], "lucioles") ? THEME_LUCIOLES
                 : !strcmp(m[1], "jungle") ? THEME_JUNGLE
                 : !strcmp(m[1], "canyon") ? THEME_CANYON
                 : !strcmp(m[1], "geole") ? THEME_GEOLE
                 : !strcmp(m[1], "moisson") ? THEME_MOISSON
                 : !strcmp(m[1], "masques") ? THEME_MASQUES
                 : !strcmp(m[1], "livres") ? THEME_LIVRES
                 : !strcmp(m[1], "mine") ? THEME_MINE
                 : !strcmp(m[1], "bambou") ? THEME_BAMBOU
                 : !strcmp(m[1], "echo") ? THEME_ECHO
                 : !strcmp(m[1], "ronce") ? THEME_RONCE
                 : !strcmp(m[1], "lame") ? THEME_LAME
                 : !strcmp(m[1], "ciel") ? THEME_CIEL
                 : !strcmp(m[1], "forge") ? THEME_FORGE
                 : !strcmp(m[1], "balance") ? THEME_BALANCE
                 : !strcmp(m[1], "ames") ? THEME_AMES
                 : !strcmp(m[1], "midi") ? THEME_MIDI
                 : !strcmp(m[1], "songe") ? THEME_SONGE
                 : !strcmp(m[1], "jadis") ? THEME_JADIS
                 : !strcmp(m[1], "lampes") ? THEME_LAMPES
                 : !strcmp(m[1], "sansloi") ? THEME_SANSLOI : !strcmp(m[1], "fete") ? THEME_FETE : !strcmp(m[1], "paquebot") ? THEME_PAQUEBOT : !strcmp(m[1], "theatre") ? THEME_THEATRE : !strcmp(m[1], "blanche") ? THEME_BLANCHE : !strcmp(m[1], "rivage") ? THEME_RIVAGE : !strcmp(m[1], "tribunal") ? THEME_TRIBUNAL : !strcmp(m[1], "pesee") ? THEME_PESEE : THEME_PRISON;
    } else if (!strcmp(m[0], "teinte") && n >= 4) {
        for (int i = 0; i < 3; i++) c->teinte[i] = atoi(m[i + 1]);
    } else if (!strcmp(m[0], "souvenir") && n >= 4 && c->nb_souvenirs < 2) {
        int k = c->nb_souvenirs++;
        copier(c->souvenirs[k].id, m[1], sizeof(c->souvenirs[k].id));
        c->souvenirs[k].x = atoi(m[2]); c->souvenirs[k].y = atoi(m[3]);
    } else if (!strcmp(m[0], "oeil") && n >= 5 && c->nb_yeux < 8) {
        int k = c->nb_yeux++;
        c->yeux[k].x = atoi(m[1]); c->yeux[k].y = atoi(m[2]); c->yeux[k].periode = atoi(m[3]);
        copier(c->yeux[k].dirs, m[4], sizeof(c->yeux[k].dirs));
    } else if (!strcmp(m[0], "wagon") && n >= 3 && c->nb_quais < 6) {                 // v0.47
        c->quais[c->nb_quais].x = atoi(m[1]); c->quais[c->nb_quais++].y = atoi(m[2]);
    } else if (!strcmp(m[0], "aiguillage") && n >= 6 && c->nb_aiguillages < 8) {
        int k = c->nb_aiguillages++;
        c->aiguillages[k].x = atoi(m[1]); c->aiguillages[k].y = atoi(m[2]);
        direction_lire(m[3], &c->aiguillages[k].tronc);
        direction_lire(m[4], &c->aiguillages[k].d[0]); direction_lire(m[5], &c->aiguillages[k].d[1]);
    } else if (!strcmp(m[0], "levier") && n >= 4 && c->nb_leviers < 8) {
        int k = c->nb_leviers++;
        c->leviers[k].x = atoi(m[1]); c->leviers[k].y = atoi(m[2]); c->leviers[k].masque = 0;
        for (int i = 3; i < n; i++) c->leviers[k].masque |= 1u << atoi(m[i]);
    } else if (!strcmp(m[0], "egarement") && n >= 4) {                                // v0.51
        copier(c->egare_id, m[1], sizeof(c->egare_id)); copier(c->egare_suite, m[2], sizeof(c->egare_suite)); copier(c->egare_evenement, m[3], sizeof(c->egare_evenement));
    } else if (!strcmp(m[0], "colonnes") && n >= 2) {                                 // v0.49
        copier(c->colonnes_id, m[1], sizeof(c->colonnes_id));
    } else if (!strcmp(m[0], "epoques") && n >= 2) {                                  // v0.55
        copier(c->epoques_id, m[1], sizeof(c->epoques_id));
    } else if (!strcmp(m[0], "tiede") && n >= 4) {                                    // v0.67
        c->tiede_x = atoi(m[1]); c->tiede_y = atoi(m[2]); copier(c->tiede_f, m[3], sizeof(c->tiede_f));
    } else if (!strcmp(m[0], "marees") && n >= 4) {                                   // v0.66
        copier(c->marees_id, m[1], sizeof(c->marees_id)); copier(c->marees_ev, m[2], sizeof(c->marees_ev)); c->marees_niveau = atoi(m[3]);
    } else if (!strcmp(m[0], "ombres") && n >= 5) {                                   // v0.65
        copier(c->ombres_id, m[1], sizeof(c->ombres_id)); copier(c->ombres_ev, m[2], sizeof(c->ombres_ev)); c->ombres_sens = atoi(m[3]) & 3; c->ombres_long = atoi(m[4]);
    } else if (!strcmp(m[0], "poursuite") && n >= 5) {                                // v0.64
        copier(c->suivre_id, m[1], sizeof(c->suivre_id)); copier(c->suivre_ev, m[2], sizeof(c->suivre_ev)); c->suivre_pas = atoi(m[3]); c->suivre_rythme = atoi(m[4]);
    } else if (!strcmp(m[0], "roulis") && n >= 3) {                                   // v0.63
        copier(c->roulis_id, m[1], sizeof(c->roulis_id)); copier(c->roulis_ev, m[2], sizeof(c->roulis_ev));
    } else if (!strcmp(m[0], "danse") && n >= 5) {                                    // v0.62
        copier(c->danse_id, m[1], sizeof(c->danse_id)); copier(c->danse_ev, m[2], sizeof(c->danse_ev)); c->danse_min = atoi(m[3]); c->danse_max = atoi(m[4]);
    } else if (!strcmp(m[0], "pesee") && n >= 3) {                                    // v0.61
        copier(c->pesee_id, m[1], sizeof(c->pesee_id)); copier(c->pesee_ev, m[2], sizeof(c->pesee_ev));
    } else if (!strcmp(m[0], "poids") && n >= 4 && c->nb_poids < 10) {
        c->poids[c->nb_poids].x = atoi(m[1]); c->poids[c->nb_poids].y = atoi(m[2]); c->poids[c->nb_poids].n = atoi(m[3]); c->poids[c->nb_poids++].scelle = n > 4;
    } else if (!strcmp(m[0], "regle") && n >= 7) {                                    // v0.60
        copier(c->regle_id, m[1], sizeof(c->regle_id)); c->regle_type = m[2][0];
        c->regle_x = atoi(m[3]); c->regle_y = atoi(m[4]); c->regle_h = atoi(m[5]); c->regle_b = atoi(m[6]);
    } else if (!strcmp(m[0], "lampes") && n >= 3) {                                   // v0.59
        copier(c->lampes_id, m[1], sizeof(c->lampes_id)); copier(c->lampes_ev, m[2], sizeof(c->lampes_ev));
    } else if (!strcmp(m[0], "trio") && n >= 9) {                                     // v0.58
        copier(c->trio_id, m[1], sizeof(c->trio_id));
        c->trio_x = atoi(m[2]); c->trio_y = atoi(m[3]); c->trio_x0 = atoi(m[4]); c->trio_y0 = atoi(m[5]); c->trio_x1 = atoi(m[6]); c->trio_y1 = atoi(m[7]);
        copier(c->trio_ev, m[8], sizeof(c->trio_ev));
    } else if (!strcmp(m[0], "reves") && n >= 5) {                                    // v0.57
        copier(c->reves_id, m[1], sizeof(c->reves_id));
        c->reves_max = atoi(m[2]); c->reves_x = atoi(m[3]); c->reves_y = atoi(m[4]);
    } else if (!strcmp(m[0], "jumelle") && n >= 5) {                                  // v0.56
        copier(c->jumelle_id, m[1], sizeof(c->jumelle_id));
        c->jumelle_x = atoi(m[2]); c->jumelle_y = atoi(m[3]);
        copier(c->jumelle_evenement, m[4], sizeof(c->jumelle_evenement));
    } else if (!strcmp(m[0], "flamme") && n >= 4) {                                   // v0.48
        copier(c->flamme_id, m[1], sizeof(c->flamme_id)); c->flamme_pas = atoi(m[2]);
        copier(c->flamme_evenement, m[3], sizeof(c->flamme_evenement));
    } else if (!strcmp(m[0], "foyer") && n >= 3 && c->nb_foyers < 4) {
        c->foyers[c->nb_foyers].x = atoi(m[1]); c->foyers[c->nb_foyers++].y = atoi(m[2]);
    } else if (!strcmp(m[0], "lanterne") && n >= 4 && c->nb_lanternes < 10) {
        int k = c->nb_lanternes++;
        c->lanternes[k].x = atoi(m[1]); c->lanternes[k].y = atoi(m[2]); c->lanternes[k].rayon = atoi(m[3]);
    } else if (!strcmp(m[0], "champ") && n >= 5) {          // champ ID X Y EVENEMENT [AIDE] (v0.44)
        copier(c->champ, m[1], sizeof(c->champ));
        c->champ_x = atoi(m[2]); c->champ_y = atoi(m[3]);
        copier(c->champ_ev, m[4], sizeof(c->champ_ev));
        copier(c->champ_aide, n >= 6 ? m[5] : "", sizeof(c->champ_aide));
    } else if (!strcmp(m[0], "exterieur")) {
        c->exterieur = true;
    } else if (!strcmp(m[0], "ambiance") && n >= 2) {
        static const char *A[] = { "auto", "aucune", "poussiere", "lucioles", "petales", "ames", "neige", "vent", "pluie" };
        for (int i = 0; i < (int)(sizeof(A) / sizeof(A[0])); i++)
            if (!strcmp(m[1], A[i])) c->ambiance = i;
    } else if (!strcmp(m[0], "au_chargement") && n >= 2) {
        copier(c->au_chargement, m[1], sizeof(c->au_chargement));
    } else if (!strcmp(m[0], "enigme") && n >= 9) {
        // enigme ORDRE porte X Y ok SCENE erreur SCENE
        copier(c->enigme_ordre, m[1], sizeof(c->enigme_ordre));
        c->porte_x = atoi(m[3]);
        c->porte_y = atoi(m[4]);
        copier(c->scene_ok, m[6], sizeof(c->scene_ok));
        copier(c->scene_erreur, m[8], sizeof(c->scene_erreur));
    } else if (!strcmp(m[0], "rencontre") && n >= 4) {
        if (c->nb_rencontres >= 6) return;
        int k = c->nb_rencontres++;
        c->rencontres[k].x = atoi(m[1]);
        c->rencontres[k].y = atoi(m[2]);
        copier(c->rencontres[k].groupe, m[3], sizeof(c->rencontres[k].groupe));
        copier(c->rencontres[k].evenement, n >= 5 ? m[4] : "", sizeof(c->rencontres[k].evenement));
    } else if (!strcmp(m[0], "ennemi_vaincu") && n >= 2) {
        copier(c->ennemi_vaincu, m[1], sizeof(c->ennemi_vaincu));
    } else if (!strcmp(m[0], "examiner") && n >= 4) {
        // examiner X Y EVENEMENT : regarder cette case lance un événement (v0.15)
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        o->type = OBJ_EXAMINER;
        o->x = atoi(m[1]); o->y = atoi(m[2]);
        copier(o->evenement, m[3], sizeof(o->evenement));
    } else if (!strcmp(m[0], "prisme") && n >= 4) {
        // prisme X Y DIRECTION : source d'un rayon de lumière (v0.19)
        if (c->nb_prismes >= 4) return;
        Direction d = DROITE;
        direction_lire(m[3], &d);
        c->prismes[c->nb_prismes].x = atoi(m[1]);
        c->prismes[c->nb_prismes].y = atoi(m[2]);
        c->prismes[c->nb_prismes].dir = d;
        c->nb_prismes++;
    } else if (!strcmp(m[0], "cible") && n >= 5) {
        // cible ID X Y EVENEMENT : œil de cristal que le rayon doit atteindre (v0.19)
        if (c->nb_cibles >= 4) return;
        copier(c->cibles[c->nb_cibles].id, m[1], sizeof(c->cibles[0].id));
        c->cibles[c->nb_cibles].x = atoi(m[2]);
        c->cibles[c->nb_cibles].y = atoi(m[3]);
        copier(c->cibles[c->nb_cibles].evenement, m[4], sizeof(c->cibles[0].evenement));
        c->nb_cibles++;
    } else if (!strcmp(m[0], "plaques") && n >= 3) {
        copier(c->plaques_id, m[1], sizeof(c->plaques_id));
        copier(c->plaques_evenement, m[2], sizeof(c->plaques_evenement));
    } else if (!strcmp(m[0], "sol_rocher") && n >= 2) {
        c->sol_rocher = m[1][0];
    } else if ((!strcmp(m[0], "egide") || !strcmp(m[0], "sceau")) && n >= 5) {
        // egide ID X Y EVENEMENT [SCENE] : Elior relève une borne d'égide (v0.23)
        // sceau ID X Y EVENEMENT [SCENE] : Angel brise un sceau du temps (v0.23)
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        bool eg = !strcmp(m[0], "egide");
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        o->type = OBJ_MOULIN;
        o->code[0] = eg ? 'E' : 'A';
        copier(o->id, m[1], sizeof(o->id));
        o->x = atoi(m[2]); o->y = atoi(m[3]);
        copier(o->evenement, m[4], sizeof(o->evenement));
        copier(o->scene, n >= 6 ? m[5] : (eg ? "egide_finie" : "sceau_fini"), sizeof(o->scene));
    } else if (!strcmp(m[0], "provoc") && n >= 5) {
        // provoc ID X Y EVENEMENT [SCENE] : Seth provoque une sentinelle d'orage (v0.22)
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        o->type = OBJ_MOULIN;
        o->code[0] = 'P';
        copier(o->id, m[1], sizeof(o->id));
        o->x = atoi(m[2]); o->y = atoi(m[3]);
        copier(o->evenement, m[4], sizeof(o->evenement));
        copier(o->scene, n >= 6 ? m[5] : "provoc_finie", sizeof(o->scene));
    } else if (!strcmp(m[0], "roc") && n >= 5) {
        // roc ID X Y EVENEMENT [SCENE] : Soren brise un roc fêlé (v0.21)
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        o->type = OBJ_MOULIN;
        o->code[0] = 'B';
        copier(o->id, m[1], sizeof(o->id));
        o->x = atoi(m[2]); o->y = atoi(m[3]);
        copier(o->evenement, m[4], sizeof(o->evenement));
        copier(o->scene, n >= 6 ? m[5] : "roc_brise", sizeof(o->scene));
    } else if (!strcmp(m[0], "source") && n >= 5) {
        // source ID X Y EVENEMENT [SCENE] : Élina soigne une source (v0.20)
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        o->type = OBJ_MOULIN;
        o->code[0] = 'L';
        copier(o->id, m[1], sizeof(o->id));
        o->x = atoi(m[2]); o->y = atoi(m[3]);
        copier(o->evenement, m[4], sizeof(o->evenement));
        copier(o->scene, n >= 6 ? m[5] : "source_soignee", sizeof(o->scene));
    } else if (!strcmp(m[0], "ombre") && n >= 5) {
        // ombre ID X Y EVENEMENT [SCENE] : Noam apaise une ombre (v0.19)
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        o->type = OBJ_MOULIN;
        o->code[0] = 'N';
        copier(o->id, m[1], sizeof(o->id));
        o->x = atoi(m[2]); o->y = atoi(m[3]);
        copier(o->evenement, m[4], sizeof(o->evenement));
        copier(o->scene, n >= 6 ? m[5] : "ombre_apaisee", sizeof(o->scene));
    } else if (!strcmp(m[0], "brasero") && n >= 5) {
        // brasero ID X Y EVENEMENT [SCENE] : Léo l'allume (v0.17)
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        o->type = OBJ_MOULIN;
        o->code[0] = 'F';
        copier(o->id, m[1], sizeof(o->id));
        o->x = atoi(m[2]); o->y = atoi(m[3]);
        copier(o->evenement, m[4], sizeof(o->evenement));
        copier(o->scene, n >= 6 ? m[5] : "brasero_allume", sizeof(o->scene));
    } else if ((!strcmp(m[0], "portail") && n >= 4) || (!strcmp(m[0], "moulin") && n >= 5)) {
        // portail ID X Y : deux pierres de même ID se relient (Kaël trace le portail)
        // moulin ID X Y EVENEMENT [SCENE] : souffler pour le faire tourner
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        o->type = m[0][0] == 'p' ? OBJ_PORTAIL : OBJ_MOULIN;
        copier(o->id, m[1], sizeof(o->id));
        o->x = atoi(m[2]); o->y = atoi(m[3]);
        if (o->type == OBJ_MOULIN) {
            copier(o->evenement, m[4], sizeof(o->evenement));
            copier(o->scene, n >= 6 ? m[5] : "moulin_tourne", sizeof(o->scene));
        }
    } else if (!strcmp(m[0], "cachettes_total") && n >= 2) {
        c->cachettes_total = atoi(m[1]);
    } else if (!strcmp(m[0], "cachette") && n >= 5) {
        // cachette N X Y SCENE : Angel peut s'y cacher (tirée au hasard à chaque session)
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        o->type = OBJ_CACHETTE;
        o->num = atoi(m[1]);
        o->x = atoi(m[2]); o->y = atoi(m[3]);
        copier(o->scene, m[4], sizeof(o->scene));
    } else if ((!strcmp(m[0], "coffre") && n >= 6) || (!strcmp(m[0], "panneau") && n >= 4)
               || (!strcmp(m[0], "porte_heure") && n >= 7)
               || (!strcmp(m[0], "porte_code") && n >= 6)) {
        if (c->nb_objets >= CARTE_MAX_OBJETS) return;
        ObjetCarte *o = &c->objets[c->nb_objets++];
        memset(o, 0, sizeof(*o));
        if (m[0][0] == 'c') {
            // coffre ID X Y SCENE NOM DE L'OBJET (le nom peut contenir des espaces)
            o->type = OBJ_COFFRE;
            copier(o->id, m[1], sizeof(o->id));
            o->x = atoi(m[2]); o->y = atoi(m[3]);
            copier(o->scene, m[4], sizeof(o->scene));
            char nom[48] = "";
            for (int i = 5; i < n; i++) {
                if (i > 5) strncat(nom, " ", sizeof(nom) - strlen(nom) - 1);
                strncat(nom, m[i], sizeof(nom) - strlen(nom) - 1);
            }
            copier(o->objet, nom, sizeof(o->objet));
        } else if (m[0][0] == 'p' && m[0][1] == 'a') {
            o->type = OBJ_PANNEAU;                    // panneau X Y SCENE
            o->x = atoi(m[1]); o->y = atoi(m[2]);
            copier(o->scene, m[3], sizeof(o->scene));
        } else if (!strcmp(m[0], "porte_heure")) {
            o->type = OBJ_PORTE_HEURE;                // porte_heure X Y HH MM SCENE EVENEMENT
            o->x = atoi(m[1]); o->y = atoi(m[2]);
            o->heure = atoi(m[3]); o->minute = atoi(m[4]);
            copier(o->scene, m[5], sizeof(o->scene));
            if (n >= 7) copier(o->evenement, m[6], sizeof(o->evenement));
        } else {
            o->type = OBJ_PORTE_CODE;                 // porte_code X Y CODE SCENE EVENEMENT
            o->x = atoi(m[1]); o->y = atoi(m[2]);
            copier(o->code, m[3], sizeof(o->code));
            copier(o->scene, m[4], sizeof(o->scene));
            copier(o->evenement, m[5], sizeof(o->evenement));
        }
    } else if (!strcmp(m[0], "ennemi") && n >= 3) {
        c->a_ennemi = true;
        c->ennemi_x = atoi(m[1]);
        c->ennemi_y = atoi(m[2]);
        // ennemi X Y [PV NOM...] (v0.14)
        if (n >= 4) c->ennemi_pv = atoi(m[3]);
        c->ennemi_nom[0] = 0;
        for (int i = 4; i < n; i++) {
            if (i > 4) strncat(c->ennemi_nom, " ", sizeof(c->ennemi_nom) - strlen(c->ennemi_nom) - 1);
            strncat(c->ennemi_nom, m[i], sizeof(c->ennemi_nom) - strlen(c->ennemi_nom) - 1);
        }
    }
}

bool carte_charger(Carte *c, const char *nom)
{
    const FichierTexte *f = NULL;
    for (int i = 0; i < textes_cartes_nb; i++)
        if (!strcmp(textes_cartes[i].nom, nom))
            f = &textes_cartes[i];
    if (!f)
        return false;

    memset(c, 0, sizeof(*c));
    copier(c->nom, nom, sizeof(c->nom));   // (le contenu est lu plus bas)
    copier(c->lieu, nom, sizeof(c->lieu));

    // v0.20 : la carte est lue dans NitroFS
    char chemin[96];
    snprintf(chemin, sizeof(chemin), "nitro:/cartes/%s.txt", f->nom);
    char *copie = fichier_lire(chemin, NULL);
    if (!copie)
        return false;

    // Deux passes : la grille d'abord (les lignes « tuile » la modifient ensuite)
    char *objets[160];
    int nb_objets = 0;
    bool dans_grille = false;
    char *p = copie;
    while (*p) {
        char *ligne = p;
        char *fin = strchr(p, '\n');
        if (fin) { *fin = 0; p = fin + 1; } else { p += strlen(p); }
        size_t l = strlen(ligne);
        if (l && ligne[l - 1] == '\r') ligne[--l] = 0;

        if (!strncmp(ligne, "== grille", 9)) { dans_grille = true; continue; }
        if (dans_grille) {
            if (l == 0) { dans_grille = false; continue; }
            if (c->h < CARTE_MAX) {
                int w = l > CARTE_MAX ? CARTE_MAX : (int)l;
                memcpy(c->grille[c->h], ligne, w);
                c->grille[c->h][w] = 0;
                if (w > c->w) c->w = w;
                c->h++;
            }
            continue;
        }
        if (l == 0 || ligne[0] == '#')
            continue;
        if (!strncmp(ligne, "lieu:", 5)) {
            char *v = ligne + 5;
            while (*v == ' ') v++;
            copier(c->lieu, v, sizeof(c->lieu));
            continue;
        }
        if (nb_objets < 160)
            objets[nb_objets++] = ligne;
    }
    // complète les lignes courtes avec des murs
    for (int y = 0; y < c->h; y++)
        for (int x = (int)strlen(c->grille[y]); x < c->w; x++)
            c->grille[y][x] = '#', c->grille[y][x + 1] = 0;

    for (int i = 0; i < nb_objets; i++)
        ligne_objet(c, objets[i]);
    free(copie);
    return true;
}

void carte_compter_secrets(int *passages, int *coffres)
{
    *passages = TOTAL_PASSAGES;      // comptés à la compilation (outils/version_nitrofs.py)
    *coffres = TOTAL_COFFRES;
}
