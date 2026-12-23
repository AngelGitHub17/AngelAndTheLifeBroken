#include <nds.h>
#include <fat.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include "sauvegarde.h"
#include "fichiers.h"

static bool disponible;
// Chemin complet du fichier : NitroFS change ensuite le lecteur courant, donc on
// ne s'appuie jamais sur un chemin relatif.
static char chemin[300] = SAUVEGARDE_FICHIER;

// v0.47 : NitroFS devient le dossier courant dès qu'il est monté, et fatInitDefault() ne fait
// plus rien au deuxième appel : getcwd() répondait « nitro:/ », où l'on ne peut pas écrire.
// On part donc du dossier du jeu (argv, ou le fichier trouvé sur la carte), et on reprend une
// sauvegarde déjà présente à la racine (là où les anciennes versions l'écrivaient).
static bool essayer(const char *dossier)
{
    size_t n = strlen(dossier);
    snprintf(chemin, sizeof(chemin), "%s%s%s", dossier,
             (n && dossier[n - 1] == '/') ? "" : "/", SAUVEGARDE_FICHIER);
    return access(chemin, F_OK) == 0;
}

bool sauvegarde_init(void)
{
    disponible = fatInitDefault();
    if (!disponible) return false;
    char dossier[256] = "";
    const char *jeu = fichiers_chemin_jeu();
    if (!jeu[0] && __system_argv->argvMagic == ARGV_MAGIC && __system_argv->argc > 0 && __system_argv->argv[0])
        jeu = __system_argv->argv[0];
    const char *fin = strrchr(jeu, '/');
    if (fin && (size_t)(fin - jeu) < sizeof(dossier) - 1 && strncmp(jeu, "nitro:", 6)) {
        memcpy(dossier, jeu, fin - jeu + 1);
        dossier[fin - jeu + 1] = 0;
    }
    if (!strchr(dossier, ':')) snprintf(dossier, sizeof(dossier), "%s", isDSiMode() ? "sd:/" : "fat:/");
    if (essayer(dossier) || essayer("fat:/") || essayer("sd:/")) return true;
    essayer(dossier);                       // aucune sauvegarde : elle ira à côté du jeu
    return true;
}

bool sauvegarde_disponible(void)
{
    return disponible;
}

bool sauvegarde_existe(void)
{
    return disponible && access(chemin, F_OK) == 0;
}

FILE *sauvegarde_ouvrir(bool ecriture)
{
    if (!disponible)
        return NULL;
    return fopen(chemin, ecriture ? "w" : "r");
}
