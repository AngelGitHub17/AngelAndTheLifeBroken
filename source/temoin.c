#include <nds.h>
#include <stdio.h>
#include <string.h>
#include "temoin.h"
#include "carte.h"
#include "dialogue.h"
#include "ecran.h"
#include "entrees.h"
#include "histoire.h"
#include "jeu.h"
#include "son.h"
#include "ui.h"

#define MAX_L 6
#define ETQ_PNJ 100                       // la même étiquette que les dialogues de l'exploration (exploration.c)
enum { PHRASES, DOSSIER, OBJECTION };
static bool jadis(void);
static struct {
    bool actif;
    int ecran, i, nb, choisie, nb_d, bonne_l, bonne_d, erreurs, t;
    unsigned entendues;                            // les phrases dont on a demandé le détail
    char id[24], qui[28];
    char l[MAX_L][220], nom[MAX_L][40], desc[MAX_L][200];
} T;
static bool jadis(void) { return drapeau("jadis") || !strcmp(T.id, "lampe"); }      // v0.61 : à la dernière audience, on dit le mot de Seth

static const Bouton b_avant = { 4, 126, 44, 28, "<", ICONE_AUCUNE }, b_apres = { 208, 126, 44, 28, ">", ICONE_AUCUNE };
static const Bouton b_detail = { 54, 126, 148, 28, "Demander un détail", ICONE_AUCUNE };
static const Bouton b_objection = { 100, 160, 152, 28, "Objection !", ICONE_AUCUNE };
static const Bouton b_minute = { 100, 160, 152, 28, "Minute !", ICONE_AUCUNE };      // v0.58 : le mot de Seth ; « Objection », c'est Karia
static const Bouton b_retour = { 4, 160, 90, 28, "Retour", ICONE_AUCUNE };
static const Bouton b_montrer = { 100, 160, 152, 28, "Montrer", ICONE_AUCUNE };
#define FOND COUL(26, 30, 52)
#define PAPIER COUL(250, 246, 232)
#define ENCRE COUL(44, 40, 60)

bool temoin_actif(void) { return T.actif; }

// Un texte sur plusieurs lignes ; renvoie le nombre de lignes
static int paragraphe(Surface *s, int x, int y, int w, const char *t, u16 c, u16 fond)
{
    int n = 0;
    while (*t) {
        int bon = 0, i = 0;
        while (t[i]) {                             // le plus de mots possible
            int j = i; while (t[j] == ' ') j++;
            while (t[j] && t[j] != ' ') j++;
            if (texte_largeur(t, j) > w && bon) break;
            bon = i = j;
        }
        texte(s, x, y + n * 15, t, bon, c, fond, 1);
        n++; t += bon;
        while (*t == ' ') t++;
    }
    return n;
}

static void entete(const char *m) { ui_entete(&ecran_bas, m, COUL(56, 84, 150), COUL(28, 40, 88), false); }

static void dessiner_phrases(void)
{
    Surface *s = &ecran_bas; char m[64];
    snprintf(m, sizeof(m), "Témoignage : %d / %d", T.i + 1, T.nb); entete(m);
    ui_rect_arrondi(s, 6, 30, 244, 90, 8, COUL(150, 160, 190), COUL(110, 118, 150));
    ui_rect_arrondi(s, 8, 32, 240, 86, 7, PAPIER, PAPIER);
    bool indice = T.erreurs >= 3 && T.i == T.bonne_l;
    if (indice) ui_rect_arrondi(s, 8, 32, 240, 17, 7, COUL(255, 224, 140), COUL(255, 224, 140));
    texte(s, 16, 34, T.qui, strlen(T.qui), COUL(60, 90, 170), indice ? COUL(255, 224, 140) : PAPIER, 1);
    paragraphe(s, 16, 52, 222, T.l[T.i], ENCRE, PAPIER);
    for (int k = 0; k < T.nb; k++) ui_rect_arrondi(s, 240 - T.nb * 12 + k * 12, 36, 8, 8, 3, k == T.i ? COUL(230, 150, 60) : COUL(180, 180, 196), k == T.i ? COUL(230, 150, 60) : COUL(160, 160, 180));
    bouton_dessiner(s, &b_avant, false); bouton_dessiner(s, &b_apres, false);
    bouton_dessiner(s, &b_detail, false); bouton_dessiner(s, (jadis() ? &b_minute : &b_objection), true); bouton_dessiner(s, &b_retour, false);
}

static void dessiner_dossier(void)
{
    Surface *s = &ecran_bas;
    entete("Quelle preuve le contredit ?");
    for (int k = 0; k < T.nb_d; k++) {
        bool c = k == T.choisie; u16 f = c ? COUL(255, 226, 150) : COUL(214, 218, 234);
        ui_rect_arrondi(s, 8, 28 + k * 21, 240, 19, 5, f, f);
        texte(s, 18, 30 + k * 21, T.nom[k], strlen(T.nom[k]), ENCRE, f, 1);
    }
    int y = 32 + T.nb_d * 21;
    ui_rect_arrondi(s, 8, y, 240, 156 - y, 6, PAPIER, PAPIER);
    if (T.choisie >= 0) paragraphe(s, 16, y + 3, 224, T.desc[T.choisie], ENCRE, PAPIER);
    else texte(s, 16, y + 4, "Touche une preuve pour la relire.", 33, COUL(130, 126, 146), PAPIER, 1);
    bouton_dessiner(s, &b_retour, false); if (T.choisie >= 0) bouton_dessiner(s, &b_montrer, true);
}

// Le mot, frappé comme un sceau de cire bleue
static void dessiner_objection(void)
{
    Surface *s = &ecran_bas;
    if (!strcmp(T.id, "silence")) {                // v0.58 : on a trouvé. Et on ne dit rien.
        surf_rect(s, 0, 0, 256, 192, COUL(10, 10, 16));
        for (int k = 0; k < 3; k++) if (T.t > 30 + k * 30) surf_rect(s, 112 + k * 14, 94, 4, 4, COUL(150, 150, 170));
        return;
    }
    surf_rect(s, 0, 0, 256, 192, COUL(18, 22, 48));
    for (int k = 0; k < 40; k++) {                 // des rayons
        int a = k * 819, l = 70 + (k * 37 + T.t * 3) % 60;
        for (int j = 58; j < 58 + l; j += 2) { int x = 128 + ((sinLerp((a + 8192) & 32767) * j) >> 12), y = 96 + ((sinLerp(a & 32767) * j * 3 / 4) >> 12); if (x > 1 && x < 253 && y > 1 && y < 189) surf_rect(s, x, y, 2, 2, k % 2 ? COUL(70, 110, 200) : COUL(150, 180, 240)); }
    }
    ui_rect_arrondi(s, 14, 62, 228, 68, 20, COUL(200, 210, 236), COUL(120, 134, 176));
    ui_rect_arrondi(s, 19, 67, 218, 58, 16, COUL(60, 96, 190), COUL(28, 46, 116));
    ui_texte_contour_centre(s, 128, 80, jadis() ? "MINUTE !" : "OBJECTION !", COUL(255, 255, 255), COUL(14, 20, 60), 2);
}

void temoin_dessiner(void)
{
    if (T.ecran == OBJECTION) { dessiner_objection(); return; }
    surf_rect(&ecran_bas, 0, 0, 256, 192, FOND);
    if (T.ecran == PHRASES) dessiner_phrases(); else dessiner_dossier();
}

void temoin_lancer(const char *id, int phrase, int preuve)
{
    memset(&T, 0, sizeof(T));
    const Replique *r; char n[40];
    snprintf(T.id, sizeof(T.id), "%.20s", id);
    snprintf(n, sizeof(n), "tm_%s", T.id);
    int nb = histoire_scene(n, &r);                // recopié : la mémoire des scènes est réutilisée par les dialogues
    for (int k = 0; k < nb && T.nb < MAX_L; k++) { snprintf(T.qui, sizeof(T.qui), "%s", r[k].nom); snprintf(T.l[T.nb++], sizeof(T.l[0]), "%s", r[k].texte); }
    snprintf(n, sizeof(n), "tm_%s_d", T.id);
    nb = histoire_scene(n, &r);
    for (int k = 0; k < nb && T.nb_d < 4; k++) { snprintf(T.nom[T.nb_d], sizeof(T.nom[0]), "%s", r[k].nom); snprintf(T.desc[T.nb_d++], sizeof(T.desc[0]), "%s", r[k].texte); }
    if (!T.nb || !T.nb_d) return;
    T.bonne_l = phrase - 1; T.bonne_d = preuve - 1; T.choisie = -1; T.actif = true;
    temoin_dessiner();
}

int temoin_maj(void)
{
    if (!T.actif) return 0;
    int x = entrees.tx, y = entrees.ty;
    if (T.ecran == OBJECTION) {
        if (T.t % 4 == 0) dessiner_objection();
        if (++T.t < (strcmp(T.id, "silence") ? 70 : 190)) return 0;
        T.actif = false;
        if (!strcmp(T.id, "silence")) son_doucement(false);
        return 1;
    }
    if (T.ecran == PHRASES) {
        int d = 0;
        if (entrees.appuis & KEY_RIGHT || (entrees.touche && bouton_touche(&b_apres, x, y))) d = 1;
        if (entrees.appuis & KEY_LEFT || (entrees.touche && bouton_touche(&b_avant, x, y))) d = T.nb - 1;
        if (d) { T.i = (T.i + d) % T.nb; SON(PAGE); temoin_dessiner(); return 0; }
        if (entrees.appuis & KEY_A || (entrees.touche && bouton_touche(&b_detail, x, y))) {
            char n[40]; snprintf(n, sizeof(n), "tm_%s_%d", T.id, T.i + 1);
            T.entendues |= 1u << T.i; SON(CLIC); dialogue_lancer(n, ETQ_PNJ);
            return 0;
        }
        if (entrees.appuis & KEY_X || (entrees.touche && bouton_touche((jadis() ? &b_minute : &b_objection), x, y))) { SON(CLIC); T.ecran = DOSSIER; T.choisie = -1; temoin_dessiner(); return 0; }
        if (entrees.touche && bouton_touche(&b_retour, x, y)) { T.actif = false; return -1; }
        return 0;
    }
    if (entrees.touche && y >= 28 && y < 28 + T.nb_d * 21) { T.choisie = (y - 28) / 21; SON(PAGE); temoin_dessiner(); return 0; }
    if (entrees.appuis & KEY_B || (entrees.touche && bouton_touche(&b_retour, x, y))) { T.ecran = PHRASES; SON(CLIC); temoin_dessiner(); return 0; }
    if (T.choisie >= 0 && (entrees.appuis & KEY_A || (entrees.touche && bouton_touche(&b_montrer, x, y)))) {
        if (T.i == T.bonne_l && T.choisie == T.bonne_d) { T.ecran = OBJECTION; T.t = 0; if (strcmp(T.id, "silence")) { SON(ECLAIR); SON(PARFAIT); } else son_doucement(true); dessiner_objection(); return 0; }
        char n[24]; snprintf(n, sizeof(n), drapeau("jadis") ? "tm_jnon_%d" : "tm_non_%d", T.erreurs % 4 + 1);
        T.erreurs++; T.ecran = PHRASES; SON(ERREUR);
        temoin_dessiner(); dialogue_lancer(n, ETQ_PNJ);
    }
    return 0;
}
