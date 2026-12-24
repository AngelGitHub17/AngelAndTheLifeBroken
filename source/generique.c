#include <nds.h>
#include <stdio.h>
#include <string.h>
#include "generique.h"
#include "ecran.h"
#include "entrees.h"
#include "histoire.h"
#include "ui.h"

#define FONDU 32
#define DUREE 290
static struct { bool actif; const Replique *r; int nb, page, t, dernier; } G;

bool generique_actif(void) { return G.actif; }

// Une ligne trop longue est coupée à une espace
static int ligne(int y, const char *t, int len, u16 c, u16 fond)
{
    char b[96];
    while (len > 0) {
        while (len && *t == ' ') { t++; len--; }
        int fin = len;
        if (texte_largeur(t, len) > 236)
            for (int i = 1; i < len; i++) { if (t[i] != ' ') continue; if (texte_largeur(t, i) > 236) break; fin = i; }
        int n = fin < (int)sizeof(b) - 1 ? fin : (int)sizeof(b) - 1;
        memcpy(b, t, n); b[n] = 0;
        while (n && b[n - 1] == ' ') b[--n] = 0;
        texte_centre(&ecran_bas, 128, y, b, c, fond, 1);
        y += 19; t += fin; len -= fin;
    }
    return y;
}

static void page_dessiner(int clarte)
{
    const u16 FOND = COUL(14, 10, 26);
    const Replique *r = &G.r[G.page];
    surf_effacer(&ecran_bas, FOND);
    int nb = 1;
    for (const char *p = r->texte; (p = strstr(p, " / ")); p += 3) nb++;
    int y = 96 - (30 + nb * 19) / 2;
    y = ligne(y, r->nom, strlen(r->nom), ui_melange(FOND, COUL(236, 196, 92), clarte, 8), FOND) + 9;
    for (const char *p = r->texte; p;) {
        const char *q = strstr(p, " / ");
        y = ligne(y, p, q ? (int)(q - p) : (int)strlen(p), ui_melange(FOND, COUL(232, 228, 242), clarte, 8), FOND);
        p = q ? q + 3 : NULL;
    }
}

static int clarte_de(int t) { int c = t < FONDU ? t : t > DUREE - FONDU ? DUREE - t : FONDU; return c < 0 ? 0 : c * 8 / FONDU; }

void generique_dessiner(void) { if (G.actif) page_dessiner(clarte_de(G.t)); }

void generique_lancer(const char *scene)
{
    memset(&G, 0, sizeof(G));
    G.nb = histoire_scene(scene, &G.r);
    G.actif = G.nb > 0;
    G.dernier = -1;
    generique_dessiner();
}

bool generique_maj(void)
{
    if (!G.actif) return false;
    if ((entrees.touche || (entrees.appuis & KEY_A)) && G.t > FONDU && G.t < DUREE - FONDU) G.t = DUREE - FONDU;
    int c = clarte_de(++G.t);
    if (G.t >= DUREE) {
        G.t = 0; G.dernier = -1;
        if (++G.page >= G.nb) { G.actif = false; return true; }
        return false;
    }
    if (c != G.dernier) { G.dernier = c; page_dessiner(c); }
    return false;
}
