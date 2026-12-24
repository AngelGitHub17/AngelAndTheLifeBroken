// Version 3DS : ce que le jeu utilise de la bibliothèque de la DS, réécrit pour la 3DS (voir source/plateforme.c).
// Le jeu ne voit jamais <3ds.h> : les deux bibliothèques ont des noms en commun.
#pragma once
#ifndef __3DS__
#define __3DS__
#endif
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32; typedef uint64_t u64;
typedef int8_t s8; typedef int16_t s16; typedef int32_t s32; typedef int64_t s64;
#ifndef BIT
#define BIT(n) (1U << (n))
#endif
#define ALIGN(n) __attribute__((aligned(n)))
#define ITCM_CODE
#define DTCM_DATA
#define ARGB16(a, r, g, b) ((u16)(((a) << 15) | (r) | ((g) << 5) | ((b) << 10)))
#define RGB15(r, g, b) ((u16)((r) | ((g) << 5) | ((b) << 10)))
enum { KEY_A = BIT(0), KEY_B = BIT(1), KEY_SELECT = BIT(2), KEY_START = BIT(3), KEY_RIGHT = BIT(4), KEY_LEFT = BIT(5), KEY_UP = BIT(6),
       KEY_DOWN = BIT(7), KEY_R = BIT(8), KEY_L = BIT(9), KEY_X = BIT(10), KEY_Y = BIT(11), KEY_TOUCH = BIT(12), KEY_LID = BIT(13) };
typedef struct { u16 px, py; } touchPosition;
void scanKeys(void);
u32 keysDown(void);
u32 keysHeld(void);
void touchRead(touchPosition *t);
void swiWaitForVBlank(void);            // affiche une image, et attend la suivante
void setBrightness(int ecrans, int niveau);
s16 sinLerp(s16 angle);
static inline s16 cosLerp(s16 a) { return sinLerp((s16)(a + 8192)); }
static inline void dmaCopy(const void *s, void *d, u32 n) { memcpy(d, s, n); }
static inline void dmaCopyWords(int c, const void *s, void *d, u32 n) { (void)c; memcpy(d, s, n); }
static inline void dmaFillWords(u32 v, void *d, u32 n) { u32 *p = d; for (n /= 4; n--;) *p++ = v; }
static inline void DC_FlushRange(const void *p, u32 n) { (void)p; (void)n; }
static inline bool isDSiMode(void) { return true; }
static inline int enterCriticalSection(void) { return 0; }
static inline void leaveCriticalSection(int o) { (void)o; }
// le micro (souffler) : voir plateforme.c
int soundMicRecord(void *tampon, u32 taille, int format, int frequence, void (*rappel)(void *, int));
void soundMicOff(void);
enum { MicFormat_8Bit = 1, MicFormat_12Bit = 0 };
// ce que la version 3DS ajoute
void vue_scene(bool oui);               // caméra de théâtre (combats, écran titre), ou caméra d'exploration
void vue_cinematique(const char *nom);  // image en grand ; NULL : on l'enlève
void vue_particule(float x, float y, int r, int g, int b, bool pluie);   // une étincelle devant la cinématique
