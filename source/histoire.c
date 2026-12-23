#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>
#include "histoire.h"
#include "fichiers.h"
#include "gen/textes.h"

// v0.50 : les textes ne restent plus en mémoire (850 Ko avec le chapitre 4 : la console n'avait plus de
// place, et les cinématiques ne s'affichaient plus). Au démarrage, on note seulement où commence chaque
// scène ; elle est lue dans NitroFS quand on en a besoin. Les quatre dernières scènes restent prêtes.

typedef struct { unsigned hache, pos; unsigned short taille; unsigned char fichier; } Scene;

static Scene *scenes;
static int nb_scenes, cap_scenes;

#define PRETES 4
static struct { unsigned hache; char *texte; Replique *r; int nb; unsigned age; } pretes[PRETES];
static unsigned horloge;

static const Replique replique_manquante = {
    "ERREUR", "Scène introuvable dans le fichier d'histoire.", ""
};

unsigned texte_hache(const char *s, int n)
{
    unsigned h = 2166136261u;
    for (int i = 0; n < 0 ? s[i] != 0 : i < n; i++) h = (h ^ (unsigned char)s[i]) * 16777619u;
    return h;
}

// Parcourt les blocs « == nom » d'un texte : renvoie le suivant (ou NULL), son nom et la fin de son bloc.
const char *texte_bloc(const char *p, const char **nom, int *l, const char **fin)
{
    while (*p && !(p[0] == '=' && p[1] == '=')) { const char *n = strchr(p, '\n'); p = n ? n + 1 : p + strlen(p); }
    if (!*p) return NULL;
    const char *q = p + 2, *e = strchr(q, '\n');
    if (!e) e = q + strlen(q);
    while (*q == ' ') q++;
    const char *f = e;
    while (f > q && (f[-1] == ' ' || f[-1] == '\t' || f[-1] == '\r')) f--;
    *nom = q; *l = f - q;
    e = *e ? e + 1 : e;
    while (*e && !(e[0] == '=' && e[1] == '=')) { const char *n = strchr(e, '\n'); e = n ? n + 1 : e + strlen(e); }
    *fin = e;
    return p;
}

static void chemin_de(char *c, int n, int f) { snprintf(c, n, "nitro:/histoire/%s.txt", textes_histoire[f].nom); }

void histoire_charger(void)
{
    char chemin[96];
    // v0.53 : l'index est préparé à la compilation (outils/version_nitrofs.py) ; sinon, on relit tous les textes
    _Static_assert(sizeof(Scene) == 12, "index.bin : même forme que Scene");
    unsigned tete[2];
    if (fichier_lire_morceau("nitro:/index.bin", 0, tete, 8) && tete[0] > 0 && tete[0] < 20000) {
        scenes = malloc(tete[0] * sizeof(Scene));
        if (scenes && fichier_lire_morceau("nitro:/index.bin", 8, scenes, tete[0] * sizeof(Scene))) { nb_scenes = cap_scenes = tete[0]; return; }
        free(scenes);
    }
    cap_scenes = 4096;
    scenes = malloc(cap_scenes * sizeof(Scene));
    for (int f = 0; f < textes_histoire_nb && scenes; f++) {
        chemin_de(chemin, sizeof(chemin), f);
        char *t = fichier_lire(chemin, NULL);
        if (!t) continue;
        const char *p = t, *nom, *fin; int l;
        while ((p = texte_bloc(p, &nom, &l, &fin))) {
            if (nb_scenes == cap_scenes) {
                Scene *g = realloc(scenes, (cap_scenes + 1024) * sizeof(Scene));
                if (!g) break;
                scenes = g; cap_scenes += 1024;
            }
            scenes[nb_scenes++] = (Scene){ texte_hache(nom, l), (unsigned)(p - t), (unsigned short)(fin - p), (unsigned char)f };
            p = fin;
        }
        free(t);
    }
}

// Découpe le bloc (« == nom » compris) en répliques ; le texte lui-même n'est jamais modifié.
static int analyser(char *p, Replique *r, int max)
{
    int nb = 0;
    while (*p) {
        char *ligne = p, *fin = strchr(p, '\n');
        if (fin) { *fin = 0; p = fin + 1; } else p += strlen(p);
        size_t l = strlen(ligne);
        if (l && ligne[l - 1] == '\r') ligne[--l] = 0;
        if (ligne[0] != '[') continue;
        char *ferme = strchr(ligne, ']');
        if (!ferme) continue;
        if (r && nb < max) {
            *ferme = 0;
            char *barre = strchr(ligne + 1, '|');           // [Nom|expression] : l'expression du visage est facultative
            if (barre) *barre = 0;
            r[nb].nom = ligne + 1;
            r[nb].expression = barre ? barre + 1 : "";
            r[nb].texte = ferme[1] == ' ' ? ferme + 2 : ferme + 1;
        }
        nb++;
    }
    return nb;
}

int histoire_scene(const char *id, const Replique **out)
{
    unsigned h = texte_hache(id, -1);
    horloge++;
    int v = 0;
    for (int i = 0; i < PRETES; i++) {
        if (pretes[i].r && pretes[i].hache == h) { pretes[i].age = horloge; *out = pretes[i].r; return pretes[i].nb; }
        if (pretes[i].age < pretes[v].age) v = i;
    }
    for (int i = 0; i < nb_scenes; i++) {
        if (scenes[i].hache != h) continue;
        int n = scenes[i].taille, lignes = 0;
        char chemin[96], *t = malloc(n + 1);
        if (!t) break;
        chemin_de(chemin, sizeof(chemin), scenes[i].fichier);
        if (!fichier_lire_morceau(chemin, scenes[i].pos, t, n)) { free(t); break; }
        t[n] = 0;
        for (char *c = t; c; c = strchr(c, '\n')) { while (*c == '\n') c++; lignes += *c == '['; }
        Replique *r = lignes ? malloc(lignes * sizeof(Replique)) : NULL;
        if (!r) { free(t); if (lignes) break; return 0; }
        free(pretes[v].texte); free(pretes[v].r);
        pretes[v].texte = t; pretes[v].r = r; pretes[v].hache = h; pretes[v].age = horloge;
        pretes[v].nb = analyser(t, r, lignes);
        if (pretes[v].nb > lignes) pretes[v].nb = lignes;
        *out = r;
        return pretes[v].nb;
    }
    *out = &replique_manquante;
    return 1;
}

// Texte de la première réplique d'une scène, ou NULL si la scène n'existe pas
const char *histoire_premiere_ligne(const char *id)
{
    const Replique *r;
    int n = histoire_scene(id, &r);
    return n > 0 && r != &replique_manquante ? r[0].texte : NULL;
}
