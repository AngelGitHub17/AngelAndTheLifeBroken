#include <nds.h>
#include <stdio.h>
#include <string.h>
#include "melodie.h"
#include "ecran.h"
#include "entrees.h"
#include "son.h"
#include "ui.h"

#define MAX 10
enum { ECOUTE, A_TOI, GAGNE };
static struct {
    bool actif;
    int nb, t, i, etat, allumee, lueur, essais;
    unsigned char n[MAX];
    char message[48];
} M;

static const Bouton b_encore = { 134, 166, 116, 24, "Réécouter", ICONE_AUCUNE };
static const Bouton b_retour = { 6, 166, 116, 24, "Retour", ICONE_AUCUNE };
static const u16 C[6] = { COUL(214, 74, 74), COUL(236, 142, 52), COUL(236, 206, 74), COUL(92, 184, 96), COUL(78, 140, 230), COUL(176, 104, 226) };
#define PAS 34            // images entre deux notes

bool melodie_active(void) { return M.actif; }

void melodie_note(int c)
{
    // do, ré, mi, sol, la, do : la cloche enregistrée est un do
    static const short H[6] = { 1024, 1149, 1290, 1534, 1722, 2048 };
    son_jouer_ex(SFX_SFX_CLOCHE, H[c], 255);
}

static void cloche(Surface *s, int c)
{
    int x = 4 + c * 42, h = 74 - c * 6, y = 128 - h; bool l = M.allumee == c && M.lueur > 0;
    u16 a = l ? ui_melange(C[c], COUL(255, 255, 255), 3, 5) : C[c], b = ui_melange(C[c], COUL(20, 14, 34), l ? 1 : 2, 5);
    surf_rect(s, x, 46, 40, 90, COUL(26, 24, 52));
    if (l) ui_rect_arrondi(s, x, y - 5, 40, h + 13, 6, COUL(255, 246, 200), COUL(255, 226, 140));
    ui_rect_arrondi(s, x + 3, y, 34, h, 8, a, b);
    ui_rect_arrondi(s, x, y + h - 12, 40, 13, 4, a, b);
    surf_rect(s, x + 17, y + h + 1, 6, 5, COUL(240, 210, 120));
    for (int k = 0; k <= c; k++) surf_rect(s, x + 12 + k % 3 * 7, y + h / 2 - 8 + k / 3 * 7, 4, 4, COUL(255, 255, 255));
}

static void entete(void)
{
    ui_entete(&ecran_bas, M.etat == GAGNE ? "La vallée répond" : M.message[0] ? M.message : M.etat == ECOUTE ? "Écoute…" : "À toi", COUL(52, 122, 140), COUL(24, 56, 84), false);
}

static void progression(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 0, 28, 256, 14, COUL(26, 24, 52));
    int x = 128 - M.nb * 8, fait = M.etat == A_TOI ? M.i : M.etat == GAGNE ? M.nb : 0;
    for (int k = 0; k < M.nb; k++) ui_rect_arrondi(s, x + k * 16 + 3, 30, 10, 10, 4, k < fait ? COUL(255, 224, 120) : COUL(70, 68, 108), k < fait ? COUL(230, 160, 60) : COUL(48, 46, 84));
}

void melodie_dessiner(void)
{
    Surface *s = &ecran_bas;
    surf_rect(s, 0, 0, 256, 192, COUL(26, 24, 52));
    entete(); progression();
    for (int c = 0; c < 6; c++) cloche(s, c);
    if (M.etat != GAGNE) { bouton_dessiner(s, &b_retour, false); bouton_dessiner(s, &b_encore, false); }
}

static void allumer(int c)
{
    int a = M.allumee;
    M.allumee = c; M.lueur = 20;
    if (a >= 0 && a != c) cloche(&ecran_bas, a);
    cloche(&ecran_bas, c);
    melodie_note(c);
}

static void ecouter(void) { M.etat = ECOUTE; M.i = 0; M.t = 30; }

void melodie_lancer(const char *notes)
{
    memset(&M, 0, sizeof(M));
    for (; *notes && M.nb < MAX; notes++) if (*notes >= '1' && *notes <= '6') M.n[M.nb++] = *notes - '1';
    if (!M.nb) return;
    M.actif = true; M.allumee = -1;
    son_doucement(true);
    ecouter(); melodie_dessiner();
}

static int finir(int r) { M.actif = false; son_doucement(false); return r; }

int melodie_maj(void)
{
    if (!M.actif) return 0;
    if (M.lueur > 0 && --M.lueur == 0) cloche(&ecran_bas, M.allumee);
    if (M.etat == GAGNE) {
        if (--M.t % 12 == 0 && M.i < M.nb && M.t < 100) allumer(M.n[M.i++]);        // la vallée reprend la mélodie, plus vite
        return M.t <= 0 ? finir(1) : 0;
    }
    if (entrees.touche && bouton_touche(&b_retour, entrees.tx, entrees.ty)) return finir(-1);
    if (M.etat == ECOUTE) {
        if (--M.t > 0) return 0;
        if (M.i < M.nb) { allumer(M.n[M.i++]); M.t = PAS; return 0; }
        M.etat = A_TOI; M.i = 0; M.message[0] = 0;
        entete(); progression();
        return 0;
    }
    if (!entrees.touche) return 0;
    int x = entrees.tx, y = entrees.ty;
    if (bouton_touche(&b_encore, x, y)) { M.message[0] = 0; ecouter(); entete(); progression(); return 0; }
    if (y < 46 || y > 140) return 0;
    int c = (x - 4) / 42;
    if (c < 0 || c > 5) return 0;
    allumer(c);
    if (c != M.n[M.i]) {
        SON(ERREUR);
        M.essais++;
        snprintf(M.message, sizeof(M.message), M.essais > 2 ? "Écoute, puis suis les couleurs" : "Presque ! On réécoute");
        ecouter(); M.t = 70; entete(); progression();
        return 0;
    }
    if (++M.i < M.nb) { progression(); return 0; }
    M.etat = GAGNE; M.i = 0; M.t = 118 + 12 * (M.nb > 6 ? M.nb - 6 : 0);
    melodie_dessiner();
    return 0;
}
