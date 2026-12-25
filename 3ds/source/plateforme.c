// Version 3DS : les écrans, les boutons, le stylet, le micro et le rythme des images (ce que libnds faisait sur DS).
#include <3ds.h>
#include <math.h>
#include <stdlib.h>
#include <malloc.h>
#include <string.h>
#include "scene3d.h"
#undef scanKeys
#undef keysHeld
#undef keysDown
#undef keysUp
#undef touchRead

u16 pixels_haut[256 * 192], pixels_bas[256 * 192];
int fondu_haut, fondu_bas;
static s16 sinus[1024];
extern int vue_choisie;
void soundMicOff(void);
void son_fin(void);
#include "maj.h"
#include <fcntl.h>
#include <stdarg.h>

// v0.73 : le code commun ouvre « nitro:/fichier », comme sur DS. Le Makefile fait passer toutes ces ouvertures par ici (--wrap) :
// on lit le fichier de la mise à jour native s'il existe, sinon celui du jeu de base. Aucune ouverture ne peut être oubliée.
FILE *__real_fopen(const char *, const char *); int __real_open(const char *, int, ...); int __real_access(const char *, int);
static const char *fichier_du_jeu(const char *c, char *p, size_t n) { return strncmp(c, "nitro:/", 7) ? c : majChemin(c + 7, p, n); }
FILE *__wrap_fopen(const char *c, const char *m) { char p[256]; return __real_fopen(fichier_du_jeu(c, p, sizeof(p)), m); }
int __wrap_open(const char *c, int o, ...) { char p[256]; va_list v; va_start(v, o); int droits = o & O_CREAT ? va_arg(v, int) : 0; va_end(v); return __real_open(fichier_du_jeu(c, p, sizeof(p)), o, droits); }
int __wrap_access(const char *c, int m) { char p[256]; return __real_access(fichier_du_jeu(c, p, sizeof(p)), m); }

// v0.71 : à la fermeture (menu HOME), on arrête d'abord ce qui tourne tout seul (son, micro), puis l'affichage.
// Les fichiers du jeu restent branchés : exit() ferme ceux qui sont encore ouverts, et a besoin d'eux pour ça.
static void quitter(void) { soundMicOff(); son_fin(); rendu_fin(); cfguExit(); gfxExit(); }

void plateforme_init(void)
{
    osSetSpeedupEnable(true);                 // New 3DS : à pleine vitesse
    gfxInitDefault();
    gfxSet3D(true);
    cfguInit();
    majInit();                                // les fichiers du jeu, et ceux d'une mise à jour native s'il y en a une (outils de NounoursStore)
    for (int i = 0; i < 1024; i++) sinus[i] = (s16)lrintf(sinf(i * 6.2831853f / 1024) * 4096);
    rendu_init();
}

short sinLerp(short a)
{
    unsigned u = (unsigned short)a; int i = (u & 32767) >> 5, f = u & 31;
    return sinus[i] + (((sinus[(i + 1) & 1023] - sinus[i]) * f) >> 5);
}

void swiWaitForVBlank(void)
{
#ifdef ESSAI_QUITTER
    static int essai; if (++essai > ESSAI_QUITTER) { quitter(); exit(0); }
#endif
    if (!aptMainLoop()) { quitter(); exit(0); }
    rendu_image();
}

void setBrightness(int e, int n) { if (e & 1) fondu_haut = n; if (e & 2) fondu_bas = n; }

static u32 tenues, appuyees;
static u32 convertir(u32 k)
{
    u32 r = k & 0xFFF;                        // A, B, SELECT, START, croix, R, L, X, Y : mêmes places que sur DS
    if (k & KEY_CPAD_RIGHT) r |= 1 << 4;
    if (k & KEY_CPAD_LEFT) r |= 1 << 5;
    if (k & KEY_CPAD_UP) r |= 1 << 6;
    if (k & KEY_CPAD_DOWN) r |= 1 << 7;
    if (k & KEY_TOUCH) r |= 1 << 12;
    return r;
}
void scanKeys(void)
{
    hidScanInput();
    u32 t = convertir(hidKeysHeld());
    appuyees = t & ~tenues; tenues = t;
    if (scene_theatre) return;                // (en combat, L et R servent à autre chose)
    if (appuyees & (1 << 8)) vue_choisie = (vue_choisie + 1) % 3;       // R : de près, normale, de haut
    if (appuyees & (1 << 9)) vue_choisie = (vue_choisie + 2) % 3;       // L
}
unsigned int keysDown(void) { return appuyees; }
unsigned int keysHeld(void) { return tenues; }
void touchRead(touchPosition *t)              // l'écran du bas fait 320 x 240 ; le jeu le voit en 256 x 192
{
    touchPosition p; hidTouchRead(&p);
    t->px = p.px * 4 / 5; t->py = p.py * 4 / 5;
}

// Le micro : une petite boucle ; le jeu reçoit des morceaux de 8 bits, comme sur DS
void vue_cinematique(const char *nom) { rendu_cinematique(nom); }
void vue_particule(float x, float y, int r, int g, int b, bool pluie) { rendu_etincelle(x, y, r, g, b, pluie); }
static u8 *mic; static Thread fil; static volatile bool ecoute; static void (*mic_rappel)(void *, int); static void *mic_tampon; static u32 mic_taille;
static void ecouter(void *a)
{
    (void)a; u32 lu = 0, fin = micGetSampleDataSize();
    while (ecoute) {
        svcSleepThread(30000000LL);
        u32 la = micGetLastSampleOffset(), n = 0; u8 *d = mic_tampon;
        while (lu != la && n < mic_taille) { d[n++] = mic[lu]; lu = (lu + 1) % fin; }
        if (n && mic_rappel) mic_rappel(d, n);
    }
}
int soundMicRecord(void *t, u32 taille, int f, int frequence, void (*r)(void *, int))
{
    (void)f; (void)frequence;
    if (!mic) mic = memalign(0x1000, 0x30000);
    if (!mic || R_FAILED(micInit(mic, 0x30000))) return 0;
    if (R_FAILED(MICU_StartSampling(MICU_ENCODING_PCM8_SIGNED, MICU_SAMPLE_RATE_8180, 0, micGetSampleDataSize(), true))) { micExit(); return 0; }
    mic_tampon = t; mic_taille = taille; mic_rappel = r; ecoute = true;
    fil = threadCreate(ecouter, NULL, 4096, 0x31, -2, false);
    return 1;
}
void soundMicOff(void)
{
    if (!ecoute) return;
    ecoute = false;
    if (fil) { threadJoin(fil, U64_MAX); threadFree(fil); fil = NULL; }
    MICU_StopSampling(); micExit();
}
