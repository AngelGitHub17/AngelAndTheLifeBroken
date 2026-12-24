// Version 3DS : remplace fichiers.c, sauvegarde.c, console.c et le début de ecran.c.
#include <nds.h>
#include <sys/stat.h>
#include <errno.h>
#include "console.h"
#include "ecran.h"
#include "fichiers.h"
#include "sauvegarde.h"
#include "son.h"
#include "scene3d.h"

void plateforme_init(void);
Surface ecran_haut, ecran_bas;
void ecran_init(void)
{
    plateforme_init();
    ecran_haut.pixels = pixels_haut; ecran_bas.pixels = pixels_bas;
    surf_effacer(&ecran_haut, TRANSPARENT);
    surf_effacer(&ecran_bas, COUL(0, 0, 0));
}

InfosConsole console_infos;
bool console_fichiers_ok;
void console_detecter(void) { console_infos = (InfosConsole){ .modele = CONSOLE_DSI_OU_3DS, .mode_dsi = true, .fonctions_dsi = true }; }
const char *console_nom(void) { return "Nintendo 3DS"; }
void console_tester_fichiers(void) { console_fichiers_ok = access("nitro:/verification.bin", F_OK) == 0; }

const char *fichiers_chemin_jeu(void) { return ""; }
const char *fichiers_diagnostic(void) { return "romfs absent"; }
bool fichiers_init(void) { static int e; if (!e) e = access("nitro:/version.txt", F_OK) == 0 ? 1 : -1; return e == 1; }
bool fichiers_ok(void) { return fichiers_init(); }
char *fichier_lire(const char *chemin, unsigned *taille)
{
    son_avance();
    FILE *f = fopen(chemin, "rb"); if (!f) return NULL;
    fseek(f, 0, SEEK_END); long n = ftell(f); fseek(f, 0, SEEK_SET);
    char *t = malloc(n + 1);
    if (t && fread(t, 1, n, f) != (size_t)n) { free(t); t = NULL; }
    fclose(f); if (!t) return NULL;
    t[n] = 0; if (taille) *taille = n;
    return t;
}
bool fichier_lire_morceau(const char *chemin, long d, void *dest, unsigned n)
{
    son_avance();
    FILE *f = fopen(chemin, "rb"); if (!f) return false;
    bool ok = fseek(f, d, SEEK_SET) == 0 && fread(dest, 1, n, f) == n;
    fclose(f); return ok;
}

// La sauvegarde a le même format que sur DS : on peut copier la sienne dans ce dossier pour continuer sa partie.
#define DOSSIER "sdmc:/3ds/AngelAndTheLifeBroken"
static char chemin[200] = DOSSIER "/" SAUVEGARDE_FICHIER;
static bool disponible;
bool sauvegarde_init(void)
{
    mkdir("sdmc:/3ds", 0777);
    disponible = mkdir(DOSSIER, 0777) == 0 || errno == EEXIST || access(DOSSIER, F_OK) == 0;
    return disponible;
}
bool sauvegarde_disponible(void) { return disponible; }
bool sauvegarde_existe(void) { return disponible && access(chemin, F_OK) == 0; }
FILE *sauvegarde_ouvrir(bool ecriture) { return disponible ? fopen(chemin, ecriture ? "w" : "r") : NULL; }
