// Version 3DS : les mises à jour (v0.72). Au démarrage, on demande à GitHub quelle est la dernière version publiée ; s'il y en a une
// nouvelle, l'écran titre la propose. Rien n'est téléchargé ni installé sans l'accord du joueur. Sans Wi-Fi, il ne se passe rien.
//   AngelAndTheLifeBroken.cia      : le jeu complet
//   AngelAndTheLifeBroken-maj.cia  : le même sans les musiques qui n'ont pas changé ; elles sont alors gardées sur la carte SD
// Le fichier reçu est contrôlé (taille et empreinte SHA-256 données par GitHub) avant que l'on touche au jeu installé.
#include <3ds.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <curl/curl.h>
#include <malloc.h>
#include <mbedtls/sha256.h>
#include <sys/stat.h>
#include "maj.h"

#define DOSSIER "sdmc:/3ds/AngelAndTheLifeBroken"
#ifndef MAJ_ADRESSE
#define MAJ_ADRESSE "https://api.github.com/repos/AngelGitHub17/angelandthelifebroken/releases/latest"
#endif
typedef struct { char url[400], empreinte[65]; u32 taille; } Paquet;
static Paquet complet, leger;
static volatile int etat;
static volatile bool reste;                  // le .cia complet est resté sur la carte SD
#ifdef ESSAI_TRACE
static void trace(const char *f, long a, long b) { FILE *t = fopen("sdmc:/maj_trace.txt", "a"); if (t) { fprintf(t, "%s %lx %ld\n", f, a, b); fclose(t); } }
#else
#define trace(f, a, b)
#endif
static volatile u32 fait, total; static volatile bool annuler; static bool leger_choisi;
static char version[16]; static const char *volatile raison = "";
static Thread fil; static u32 *soc; static char *certificats; static size_t certificats_n;

static int numero(const char *t) { int a = 0, b = 0; while (*t && (*t < '0' || *t > '9')) t++; return sscanf(t, "%d.%d", &a, &b) == 2 ? a * 1000 + b : 0; }

// --- le réseau ---
static bool reseau_ouvrir(void)
{
    u32 w = 0; Result r = acInit(); trace("ac", r, 0); if (R_FAILED(r)) return false;
    r = ACU_GetWifiStatus(&w); trace("wifi", r, w); bool ok = R_SUCCEEDED(r) && w; acExit(); if (!ok) return false;
    if (!soc) { soc = memalign(0x1000, 0x100000); if (!soc) return false; r = socInit(soc, 0x100000); trace("soc", r, 0); if (R_FAILED(r)) { free(soc); soc = NULL; return false; } curl_global_init(CURL_GLOBAL_ALL); }
    if (!certificats) { FILE *f = fopen("nitro:/certificats.pem", "rb"); if (!f) return false; fseek(f, 0, SEEK_END); certificats_n = ftell(f); rewind(f); certificats = malloc(certificats_n + 1); if (certificats) { certificats_n = fread(certificats, 1, certificats_n, f); certificats[certificats_n] = 0; } fclose(f); }
    return certificats;
}
static CURL *requete(const char *url)
{
    CURL *c = curl_easy_init(); if (!c) return NULL;
    struct curl_blob b = { certificats, certificats_n + 1, CURL_BLOB_COPY };
    curl_easy_setopt(c, CURLOPT_URL, url); curl_easy_setopt(c, CURLOPT_USERAGENT, "AngelAndTheLifeBroken-3DS"); curl_easy_setopt(c, CURLOPT_CAINFO_BLOB, &b);
    curl_easy_setopt(c, CURLOPT_FOLLOWLOCATION, 1L); curl_easy_setopt(c, CURLOPT_MAXREDIRS, 5L); curl_easy_setopt(c, CURLOPT_PROTOCOLS_STR, "https"); curl_easy_setopt(c, CURLOPT_REDIR_PROTOCOLS_STR, "https");
    curl_easy_setopt(c, CURLOPT_FAILONERROR, 1L); curl_easy_setopt(c, CURLOPT_CONNECTTIMEOUT, 15L); curl_easy_setopt(c, CURLOPT_LOW_SPEED_LIMIT, 200L); curl_easy_setopt(c, CURLOPT_LOW_SPEED_TIME, 30L); curl_easy_setopt(c, CURLOPT_NOSIGNAL, 1L);
    return c;
}
typedef struct { char *t; size_t n; } Texte;
static size_t recevoir_texte(char *d, size_t a, size_t b, void *u) { Texte *t = u; size_t n = a * b; if (t->n + n > 200000) return 0; char *q = realloc(t->t, t->n + n + 1); if (!q) return 0; t->t = q; memcpy(q + t->n, d, n); t->n += n; q[t->n] = 0; return n; }

// La réponse de GitHub : on n'y lit que quelques champs, toujours dans le même ordre pour chaque fichier (nom, taille, empreinte, adresse)
static const char *champ(const char *t, const char *fin, const char *nom, char *r, int max)
{
    char cle[40]; snprintf(cle, sizeof(cle), "\"%s\"", nom); const char *p = strstr(t, cle); if (!p || (fin && p >= fin)) { r[0] = 0; return NULL; }
    p += strlen(cle); while (*p == ' ' || *p == ':') p++;
    int n = 0; if (*p == '"') { p++; while (*p && *p != '"' && n < max - 1) r[n++] = *p++; } else while (((*p >= '0' && *p <= '9')) && n < max - 1) r[n++] = *p++;
    r[n] = 0; return p;
}
static void lire_reponse(const char *t)
{
    char v[24]; champ(t, NULL, "tag_name", v, sizeof(v)); if (numero(v) <= numero(maj_version_jeu)) return;
    snprintf(version, sizeof(version), "%d.%02d", numero(v) / 1000, numero(v) % 1000);
    const char *p = strstr(t, "\"assets\""); if (!p) return;
    const char *fin_l = strstr(p, "\"tarball_url\"");                         // (juste après la liste des fichiers)
    for (;;) {
        const char *u = strstr(p, "\"browser_download_url\""); if (!u || (fin_l && u > fin_l)) break;
        const char *n = NULL; for (const char *q = p; (q = strstr(q, "\"name\"")) && q < u; q++) { char e[64]; champ(q, u, "name", e, sizeof(e)); if (strstr(e, ".cia")) n = q; }      // (« uploader » n'a pas de « name »)
        if (n) {
            char nom[64], nb[16], em[80]; Paquet k = { 0 }; champ(n, u, "name", nom, sizeof(nom)); champ(n, u, "size", nb, sizeof(nb)); champ(n, u, "digest", em, sizeof(em)); champ(u, NULL, "browser_download_url", k.url, sizeof(k.url));
            k.taille = strtoul(nb, NULL, 10); if (!strncmp(em, "sha256:", 7) && strlen(em) == 71) strcpy(k.empreinte, em + 7);
            if (k.taille > 0x4000 && !strncmp(k.url, "https://", 8)) { if (strstr(nom, "-maj.cia")) leger = k; else complet = k; }
        }
        p = u + 10;
    }
}
static void chercher(void *a)
{
    (void)a; Texte t = { 0 }; bool ok = false;
    if (reseau_ouvrir()) {
        CURL *c = requete(MAJ_ADRESSE);
        if (c) { curl_easy_setopt(c, CURLOPT_TIMEOUT, 30L); curl_easy_setopt(c, CURLOPT_WRITEFUNCTION, recevoir_texte); curl_easy_setopt(c, CURLOPT_WRITEDATA, &t); CURLcode q = curl_easy_perform(c); trace("curl", q, t.n); ok = q == CURLE_OK; curl_easy_cleanup(c); }
    }
    if (ok && t.t) lire_reponse(t.t);
    free(t.t); etat = complet.taille || leger.taille ? M_DISPO : M_RIEN;
}

// --- les musiques sur la carte SD ---
static long taille_de(const char *c) { struct stat s; return stat(c, &s) == 0 ? (long)s.st_size : -1; }
// renvoie le nombre d'octets à copier du jeu vers la carte SD, ou -1 si une musique n'existe nulle part
static long musiques(bool copier)
{
    FILE *l = fopen("nitro:/musiques.txt", "r"); if (!l) return -1;
    char n[40], a[96], b[96], tmp[100]; long t, somme = 0; static u8 bloc[0x8000];
    if (copier) mkdir(DOSSIER "/musique", 0777);
    while (fscanf(l, "%39s %ld", n, &t) == 2) {
        snprintf(a, sizeof(a), "nitro:/musique/%s", n); snprintf(b, sizeof(b), DOSSIER "/musique/%s", n);
        if (taille_de(b) == t) continue;
        if (taille_de(a) != t) { fclose(l); return -1; }
        somme += t; if (!copier) continue;
        snprintf(tmp, sizeof(tmp), "%s.part", b); FILE *x = fopen(a, "rb"), *y = fopen(tmp, "wb"); bool ok = x && y; size_t k;
        while (ok && (k = fread(bloc, 1, sizeof(bloc), x)) > 0) { ok = fwrite(bloc, 1, k, y) == k && !annuler; fait += k; }
        if (x) fclose(x);
        if (y && fclose(y)) ok = false;
        if (ok) { remove(b); ok = rename(tmp, b) == 0; }
        if (!ok) { remove(tmp); fclose(l); return -1; }
    }
    fclose(l); return somme;
}

// --- le téléchargement, puis l'installation ---
// Le .cia est d'abord écrit à part sur la carte SD et vérifié : tant qu'il n'est pas entier et intact, on ne touche pas au jeu installé.
#define FICHIER DOSSIER "/maj.cia"
#define TAMPON 0x20000
typedef struct { FILE *f; u32 n; mbedtls_sha256_context sha; bool ok; } Ecrit;
static size_t recevoir_cia(char *d, size_t a, size_t b, void *u)
{
    Ecrit *e = u; size_t n = a * b; if (annuler || e->n + n > total) return 0;
    mbedtls_sha256_update_ret(&e->sha, (u8 *)d, n); e->ok = fwrite(d, 1, n, e->f) == n; if (!e->ok) return 0;
    e->n += n; fait = e->n; return n;
}
static bool telecharger(const Paquet *p)
{
    mkdir("sdmc:/3ds", 0777); mkdir(DOSSIER, 0777);
    Ecrit e = { .f = fopen(FICHIER, "wb"), .ok = true }; if (!e.f) { raison = "La carte SD ne se laisse pas écrire."; return false; }
    setvbuf(e.f, NULL, _IOFBF, TAMPON); mbedtls_sha256_init(&e.sha); mbedtls_sha256_starts_ret(&e.sha, 0);
    CURL *c = requete(p->url); CURLcode r = CURLE_FAILED_INIT;
    if (c) { curl_easy_setopt(c, CURLOPT_BUFFERSIZE, 0x10000L); curl_easy_setopt(c, CURLOPT_WRITEFUNCTION, recevoir_cia); curl_easy_setopt(c, CURLOPT_WRITEDATA, &e); r = curl_easy_perform(c); curl_easy_cleanup(c); }
    if (fclose(e.f)) e.ok = false;
    u8 h[32]; char x[65]; mbedtls_sha256_finish_ret(&e.sha, h); mbedtls_sha256_free(&e.sha); for (int i = 0; i < 32; i++) sprintf(x + i * 2, "%02x", h[i]);
    bool bon = false;
    if (!e.ok) raison = "La carte SD n'accepte plus de données.";
    else if (r != CURLE_OK || e.n != p->taille) raison = "Le téléchargement s'est interrompu.";
    else if (p->empreinte[0] && strcmp(x, p->empreinte)) raison = "Le fichier reçu est abîmé.";
    else bon = true;
    if (!bon) remove(FICHIER);
    return bon;
}
// Une fois commencée, l'installation va au bout. Si la console la refuse, le .cia reste sur la carte : FBI peut l'installer.
static bool installer(void)
{
    FILE *f = fopen(FICHIER, "rb"); u8 *t = malloc(TAMPON); Handle cia; bool bon = false; annuler = false; raison = "La console refuse l'installation.";
    if (f && t && R_SUCCEEDED(amInit())) {
        if (R_SUCCEEDED(AM_StartCiaInstall(MEDIATYPE_SD, &cia))) {
            u64 pos = 0; u32 n, w; bon = true;
            while (bon && (n = fread(t, 1, TAMPON, f)) > 0) { w = 0; bon = R_SUCCEEDED(FSFILE_Write(cia, &w, pos, t, n, FS_WRITE_FLUSH)) && w == n; pos += n; fait = pos; }
            if (pos != total) bon = false;
            if (!bon) AM_CancelCIAInstall(cia); else bon = R_SUCCEEDED(AM_FinishCiaInstall(cia));
        }
        amExit();
    }
    free(t); if (f) fclose(f);
    if (bon) remove(FICHIER); else reste = true;
    return bon;
}
static void travailler(void *a)
{
    (void)a; bool ok = true;
    if (leger_choisi) { fait = 0; total = musiques(false); etat = M_COPIE; if (musiques(true) < 0) { ok = false; raison = "Les musiques n'ont pas pu être copiées."; } }
    if (ok) { const Paquet *p = leger_choisi ? &leger : &complet; fait = 0; total = p->taille; etat = M_TELECHARGE; ok = telecharger(p); if (ok) { fait = 0; etat = M_INSTALLE; ok = installer(); } }
    etat = ok ? M_FINI : M_ERREUR;
}
static bool lancer(void (*f)(void *))
{
    if (fil) { threadJoin(fil, U64_MAX); threadFree(fil); }
    fil = threadCreate(f, NULL, 0x20000, 0x32, -2, false); return fil;
}

// --- ce que voit le joueur ---
void maj_chercher(void) { if (envIsHomebrew()) return; etat = M_CHERCHE; if (!lancer(chercher)) etat = M_RIEN; }     // (le .3dsx ne peut pas se remplacer lui-même)
const char *maj_disponible(void) { return etat == M_DISPO ? version : NULL; }
void maj_arreter(void)
{
    annuler = true; if (fil) { threadJoin(fil, U64_MAX); threadFree(fil); fil = NULL; }
    if (soc) { curl_global_cleanup(); socExit(); free(soc); soc = NULL; }
}


int maj_etat(void) { return etat; }
void maj_avancement(unsigned *f, unsigned *t) { *f = fait; *t = total; }
const char *maj_raison(void) { return raison; }
void maj_annuler(void) { annuler = true; }
bool maj_reste(void) { return reste; }
bool maj_annulee(void) { return annuler; }
// Le bon paquet, sa taille, et la place qu'il faut sur la carte SD
bool maj_preparer(unsigned *octets, unsigned long long *besoin, unsigned long long *libre)
{
    if (etat != M_DISPO) return false;
    long copie = musiques(false); leger_choisi = leger.taille && copie >= 0; if (!leger_choisi && !complet.taille) return false;
    *octets = leger_choisi ? leger.taille : complet.taille; *besoin = (u64)*octets * 2 + (leger_choisi ? copie : 0) + 0x800000;
    FS_ArchiveResource r = { 0 }; FSUSER_GetSdmcArchiveResource(&r); *libre = (u64)r.freeClusters * r.clusterSize; return true;
}
void maj_installer(void)
{
    aptSetHomeAllowed(false); aptSetSleepAllowed(false); annuler = reste = false; fait = total = 0; etat = M_COPIE;
    if (!lancer(travailler)) { raison = "Pas assez de mémoire."; etat = M_ERREUR; }
}
void maj_terminer(void) { aptSetSleepAllowed(true); aptSetHomeAllowed(true); if (etat == M_ERREUR) etat = M_DISPO; }
