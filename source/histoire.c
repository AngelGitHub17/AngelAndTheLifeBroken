#include <stdlib.h>
#include <string.h>
#include "histoire.h"
#include "fichiers.h"
#include <stdio.h>
#include "gen/textes.h"

#define MAX_SCENES 2048   // v0.19 : 512 ne suffisait plus (des scènes étaient perdues)
#define MAX_REPLIQUES 4096

typedef struct {
    const char *id;
    int debut, nb;
} Scene;

static Scene scenes[MAX_SCENES];
static int nb_scenes;
static Replique repliques[MAX_REPLIQUES];
static int nb_repliques;
static const Replique replique_manquante = {
    "ERREUR", "Scène introuvable dans le fichier d'histoire.", ""
};

static void analyser(char *p);

void histoire_charger(void)
{
    // Chaque fichier d'histoire est copié (le texte d'origine reste intact dans
    // la ROM) puis la copie est découpée en lignes.
    // v0.20 : les fichiers sont lus dans NitroFS (nitro:/histoire/*.txt)
    for (int f = 0; f < textes_histoire_nb; f++) {
        char chemin[96];
        snprintf(chemin, sizeof(chemin), "nitro:/histoire/%s.txt", textes_histoire[f].nom);
        char *copie = fichier_lire(chemin, NULL);
        if (copie)
            analyser(copie);
    }
}

static void analyser(char *p)
{
    // Saute un éventuel BOM UTF-8
    if ((unsigned char)p[0] == 0xEF && (unsigned char)p[1] == 0xBB
        && (unsigned char)p[2] == 0xBF)
        p += 3;

    Scene *courante = NULL;
    while (*p) {
        char *ligne = p;
        char *fin = strchr(p, '\n');
        if (fin) { *fin = 0; p = fin + 1; } else { p += strlen(p); }
        size_t l = strlen(ligne);
        if (l && ligne[l - 1] == '\r') ligne[--l] = 0;

        if (l == 0 || ligne[0] == '#')
            continue;

        if (ligne[0] == '=' && ligne[1] == '=') {
            char *id = ligne + 2;
            while (*id == ' ') id++;
            char *f = id + strlen(id);
            while (f > id && (f[-1] == ' ' || f[-1] == '\t')) *--f = 0;
            if (nb_scenes < MAX_SCENES) {
                courante = &scenes[nb_scenes++];
                courante->id = id;
                courante->debut = nb_repliques;
                courante->nb = 0;
            }
            continue;
        }

        if (ligne[0] == '[' && courante && nb_repliques < MAX_REPLIQUES) {
            char *ferme = strchr(ligne, ']');
            if (!ferme) continue;
            *ferme = 0;
            char *texte = ferme + 1;
            if (*texte == ' ') texte++; // l'espace séparateur après ]
            repliques[nb_repliques].nom = ligne + 1;
            // [Nom|expression] : l'expression du visage est facultative
            char *barre = strchr(ligne + 1, '|');
            repliques[nb_repliques].expression = "";
            if (barre) {
                *barre = 0;
                repliques[nb_repliques].expression = barre + 1;
            }
            repliques[nb_repliques].texte = texte;
            nb_repliques++;
            courante->nb++;
        }
    }
}

// Texte de la première réplique d'une scène, ou NULL si la scène n'existe pas
const char *histoire_premiere_ligne(const char *id)
{
    for (int i = 0; i < nb_scenes; i++)
        if (strcmp(scenes[i].id, id) == 0 && scenes[i].nb > 0)
            return repliques[scenes[i].debut].texte;
    return NULL;
}

int histoire_scene(const char *id, const Replique **out)
{
    for (int i = 0; i < nb_scenes; i++) {
        if (strcmp(scenes[i].id, id) == 0) {
            *out = &repliques[scenes[i].debut];
            return scenes[i].nb;
        }
    }
    *out = &replique_manquante;
    return 1;
}
