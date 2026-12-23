// Lecture des données du jeu dans NitroFS (v0.20) — voir fichiers.h
#include <nds.h>
#include <filesystem.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <dirent.h>
#include <fat.h>
#include <sys/stat.h>
#include "fichiers.h"
#include "son.h"
#include "jeu.h"

static int etat;   // 0 : pas encore essayé, 1 : monté, -1 : échec
static int nb_vus, nb_nds;
static char diag[96];
// v0.47 : le fichier .nds trouvé par la recherche (vide si le lanceur a donné argv)
static char chemin[512];
const char *fichiers_chemin_jeu(void) { return chemin; }
const char *fichiers_diagnostic(void) { return diag; }

// Certains lanceurs de linkers R4 ne donnent pas le chemin du jeu (argv). On
// cherche alors nous-mêmes, sur la carte SD, le fichier .nds du jeu en cours.
// v0.38 : on compare tout l'en-tête utile (titre, code, tailles des binaires et
// somme de contrôle de l'en-tête), pour ne pas ouvrir une ancienne version du jeu
// restée sur la carte (avant, toutes les versions avaient le même en-tête
// « HOMEBREW #### », comme beaucoup d'autres homebrews, et la recherche s'arrêtait
// sur le premier trouvé). On continue de chercher si l'ouverture échoue, on monte
// la carte SD nous-mêmes, et on gère les dossiers dont le type est inconnu.
// v0.37.1 : sur un linker R4, l'en-tête en mémoire (__NDSHeader) n'est pas forcément celui du
// jeu : on reconnaît donc le fichier à son titre propre (« ANGELLIFEBRK », voir le Makefile),
// puis on vérifie la version écrite dans nitro:/version.txt.
// v0.37.2 : le code reste « #### » : c'est ce qui dit aux menus des linkers (YSMenu…) que c'est
// un homebrew ; avec un vrai code (« ALBF »), YSMenu le prenait pour un jeu du commerce et
// refusait de le lancer (« rom loading failed errorcode=-4 »).
static int anciennes;        // fichiers du jeu trouvés, mais d'une autre version

static bool meme_jeu(const char *chemin)
{
    FILE *f = fopen(chemin, "rb");
    if (!f) return false;
    char h[16];
    bool ok = fread(h, 1, 16, f) == 16;
    fclose(f);
    return ok && !memcmp(h, "ANGELLIFEBRK####", 16);
}

static bool bonne_version(void)
{
    FILE *f = fopen("nitro:/version.txt", "rb");
    if (!f) return false;
    char v[64] = { 0 };
    size_t n = fread(v, 1, sizeof(v) - 1, f);
    fclose(f);
    return n == strlen(VERSION_JEU) && !memcmp(v, VERSION_JEU, n);
}

static bool ouvrir(const char *chemin)
{
    if (!nitroFSInit(chemin)) return false;
    if (bonne_version()) return true;
    anciennes++;
    nitroFSExit();
    return false;
}

static bool est_dossier(const char *chemin, const struct dirent *e)
{
    if (e->d_type == DT_DIR) return true;
    if (e->d_type != DT_UNKNOWN) return false;
    struct stat st;
    return stat(chemin, &st) == 0 && S_ISDIR(st.st_mode);
}

static bool chercher(char *chemin, size_t taille, int profondeur, int *vus)
{
    DIR *d = opendir(chemin);
    if (!d) return false;
    size_t n = strlen(chemin);
    struct dirent *e;
    bool trouve = false;
    while (!trouve && (e = readdir(d)) && (*vus)++ < 20000) {
        if (e->d_name[0] == '.') continue;
        snprintf(chemin + n, taille - n, "%s%s", (n && chemin[n - 1] == '/') ? "" : "/", e->d_name);
        size_t l = strlen(e->d_name);
        if (l > 4 && !strcasecmp(e->d_name + l - 4, ".nds")) {
            nb_nds++;
            trouve = meme_jeu(chemin) && ouvrir(chemin);
        } else if (profondeur > 0 && est_dossier(chemin, e)) {
            trouve = chercher(chemin, taille, profondeur - 1, vus);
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
        if (etat == 1 && !bonne_version()) {      // v0.38 : ouvert, mais pas le bon fichier
            nitroFSExit();
            etat = -1;
        }
        if (etat < 0) {
            int vus = 0;
            bool fat = fatInitDefault();
            const char *racines[] = { "sd:/", "fat:/" };
            bool ouvert[2] = { false, false };
            for (int i = 0; i < 2; i++) {
                DIR *d = opendir(racines[i]);
                ouvert[i] = d != NULL;
                if (d) closedir(d);
            }
            for (int i = 0; i < 2 && etat < 0; i++) {
                if (!ouvert[i]) continue;
                snprintf(chemin, sizeof(chemin), "%s", racines[i]);
                if (chercher(chemin, sizeof(chemin), 4, &vus))
                    etat = 1;
            }
            if (etat < 0) chemin[0] = 0;
            nb_vus = vus;
            snprintf(diag, sizeof(diag), "fat:%d sd:%d fat:/%d · %d entrées · %d .nds · %d autre(s) version(s)",
                     fat, ouvert[0], ouvert[1], nb_vus, nb_nds, anciennes);
        }
    }
    return etat == 1;
}

bool fichiers_ok(void) { return fichiers_init(); }

char *fichier_lire(const char *chemin, unsigned *taille)
{
    if (!fichiers_init())
        return NULL;
    son_avance();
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
    son_avance();
    FILE *f = fopen(chemin, "rb");
    if (!f)
        return false;
    bool ok = fseek(f, decalage, SEEK_SET) == 0 && fread(dest, 1, n, f) == n;
    fclose(f);
    return ok;
}
