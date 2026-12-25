// Version 3DS : la musique (lue en continu par son.c et flux.arm.c) et les bruitages, avec NDSP.
// NDSP a besoin du micrologiciel sonore de la console (sdmc:/3ds/dspfirm.cdc) ; sans lui, le jeu continue en silence.
#include <3ds.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int id, rate, handle, volume, panning; } mm_sound_effect;
typedef struct { int sampling_rate, buffer_length; unsigned (*callback)(unsigned, void *, int); int format, timer; bool manual; } mm_stream;
#define NB 64
#define VOIX 12
static struct { u32 debut, nb, taux; } effets[NB];
static s16 *echant; static int nb_effets, vol_effets = 1024;
static ndspWaveBuf voix[VOIX], flot[4];
static s16 *flot_pcm; static mm_stream *flux; static int tour;
bool son_dsp_absent;
#define MORCEAU 1024

static void remplir(void *a)                     // appelé par le processeur sonore, toutes les 5 ms
{
    (void)a;
    if (!flux) return;
    for (int i = 0; i < 4; i++)
        if (flot[i].status == NDSP_WBUF_DONE || flot[i].status == NDSP_WBUF_FREE) {
            flux->callback(MORCEAU, flot[i].data_pcm16, 0);
            DSP_FlushDataCache(flot[i].data_pcm16, MORCEAU * 4);
            ndspChnWaveBufAdd(0, &flot[i]);
        }
}

static bool lance;
void son_fin(void) { if (!lance) return; lance = false; ndspSetCallback(NULL, NULL); flux = NULL; for (int i = 0; i <= VOIX; i++) ndspChnWaveBufClear(i); ndspExit(); }

bool mmInitDefault(const char *b)
{
    (void)b;
    if (R_FAILED(ndspInit())) { son_dsp_absent = true; return false; }
    lance = true;
    ndspSetOutputMode(NDSP_OUTPUT_STEREO);
    FILE *f = fopen("nitro:/effets.bin", "rb");
    if (f) {
        u32 n = 0; fread(&n, 4, 1, f); nb_effets = n < NB ? n : NB; fread(effets, 12, nb_effets, f);
        u32 t = 0; for (int i = 0; i < nb_effets; i++) t += effets[i].nb;
        echant = linearAlloc(t * 2); if (echant) { fread(echant, 2, t, f); DSP_FlushDataCache(echant, t * 2); } else nb_effets = 0;
        fclose(f);
    }
    for (int i = 1; i <= VOIX; i++) { ndspChnReset(i); ndspChnSetInterp(i, NDSP_INTERP_LINEAR); ndspChnSetFormat(i, NDSP_FORMAT_MONO_PCM16); }
    return true;
}
void mmLoadEffect(int i) { (void)i; }
void mmSetEffectsVolume(int v) { vol_effets = v; }
int mmEffectEx(mm_sound_effect *e)
{
    if (e->id >= nb_effets) return 0;
    int k = 1; for (int i = 1; i <= VOIX; i++) { k = (tour + i) % VOIX + 1; if (!ndspChnIsPlaying(k)) break; }
    tour = k;
    ndspWaveBuf *w = &voix[k - 1]; ndspChnWaveBufClear(k); memset(w, 0, sizeof(*w));
    w->data_pcm16 = echant + effets[e->id].debut; w->nsamples = effets[e->id].nb;
    float mix[12] = { 0 }; mix[0] = mix[1] = e->volume / 255.0f * vol_effets / 1024.0f * 0.8f;
    ndspChnSetMix(k, mix); ndspChnSetRate(k, effets[e->id].taux * e->rate / 1024.0f); ndspChnWaveBufAdd(k, w);
    return k;
}
void mmStreamOpen(mm_stream *f)
{
    flot_pcm = linearAlloc(MORCEAU * 4 * 4); if (!flot_pcm) return;
    memset(flot_pcm, 0, MORCEAU * 16);
    ndspChnReset(0); ndspChnSetInterp(0, NDSP_INTERP_LINEAR); ndspChnSetRate(0, f->sampling_rate); ndspChnSetFormat(0, NDSP_FORMAT_STEREO_PCM16);
    for (int i = 0; i < 4; i++) { flot[i].data_pcm16 = flot_pcm + i * MORCEAU * 2; flot[i].nsamples = MORCEAU; }
    flux = f; ndspSetCallback(remplir, NULL);
}
