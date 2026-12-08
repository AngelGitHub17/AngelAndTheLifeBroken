// Lecture des données du jeu dans NitroFS (v0.20) — voir fichiers.h
#include <nds.h>
#include <filesystem.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <dirent.h>
#include "fichiers.h"

static int etat;   // 0 : pas encore essayé, 1 : monté, -1 : échec
static int nb_vus, nb_nds;
static char diag[96];
const char *fichiers_diagnostic(void) { return diag; }

// Certains lanceurs de linkers R4 ne donnent pas le chemin du jeu (argv). On
// cherche alors nous-mêmes, sur la carte SD, le fichier .nds dont l'en-tête est
// celui du jeu en cours (titre + code), jusqu'à 3 dossiers de profondeur.
static bool meme_jeu(const char *chemin)
{
    FILE *f = fopen(chemin, "rb");
    if (!f) return false;
    char tete[16];
    bool ok = fread(tete, 1, 16, f) == 16;
    fclose(f);
    return ok && !memcmp(tete, __NDSHeader->gameTitle, 12) && !memcmp(tete + 12, __NDSHeader->gameCode, 4);
}

static bool chercher(char *chemin, size_t taille, int profondeur, int *vus)
{
    DIR *d = opendir(chemin);
    if (!d) return false;
    size_t n = strlen(chemin);
    struct dirent *e;
    bool trouve = false;
    while (!trouve && (e = readdir(d)) && (*vus)++ < 2000) {
        if (e->d_name[0] == '.') continue;
        snprintf(chemin + n, taille - n, "%s%s", (n && chemin[n - 1] == '/') ? "" : "/", e->d_name);
        size_t l = strlen(e->d_name);
        if (e->d_type == DT_DIR) {
            if (profondeur > 0) trouve = chercher(chemin, taille, profondeur - 1, vus);
        } else if (l > 4 && !strcasecmp(e->d_name + l - 4, ".nds")) {
            nb_nds++;
            trouve = meme_jeu(chemin);
        }
        if (!trouve) chemin[n] = 0;
    }
    closedir(d);
    return trouve;
}

bool fichiers_init(void)
{
    if (etat == 0) {
        etat = nitroFSInit(NULL) ? 1 : -1;
        if (etat < 0) {
            static char chemin[512];
            int vus = 0;
            const char *racines[] = { "sd:/", "fat:/" };
            bool ouvert[2] = { false, false };
            for (int i = 0; i < 2 && etat < 0; i++) {
                snprintf(chemin, sizeof(chemin), "%s", racines[i]);
                DIR *d = opendir(racines[i]);
                ouvert[i] = d != NULL;
                if (d) closedir(d);
                if (chercher(chemin, sizeof(chemin), 3, &vus) && nitroFSInit(chemin))
                    etat = 1;
            }
            nb_vus = vus;
            snprintf(diag, sizeof(diag), "sd:%d fat:%d · %d entrées · %d .nds", ouvert[0], ouvert[1], nb_vus, nb_nds);
        }
    }
    return etat == 1;
}

bool fichiers_ok(void) { return fichiers_init(); }

char *fichier_lire(const char *chemin, unsigned *taille)
{
    if (!fichiers_init())
        return NULL;
    FILE *f = fopen(chemin, "rb");
    if (!f)
        return NULL;
    fseek(f, 0, SEEK_END);
    long n = ftell(f);
    fseek(f, 0, SEEK_SET);
    char *t = malloc(n + 1);
    if (t && fread(t, 1, n, f) != (size_t)n) {
        free(t);
        t = NULL;
    }
    fclose(f);
    if (!t)
        return NULL;
    t[n] = 0;
    if (taille)
        *taille = (unsigned)n;
    return t;
}

bool fichier_lire_morceau(const char *chemin, long decalage, void *dest, unsigned n)
{
    if (!fichiers_init())
        return false;
    FILE *f = fopen(chemin, "rb");
    if (!f)
        return false;
    bool ok = fseek(f, decalage, SEEK_SET) == 0 && fread(dest, 1, n, f) == n;
    fclose(f);
    return ok;
}
