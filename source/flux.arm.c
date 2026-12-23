// La musique lue en continu (v0.46) : décompression ADPCM IMA. Appelé par une interruption : aucune lecture de fichier ici.
#include <nds.h>
#include "flux.h"

static const s16 PAS[89] = { 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767 };
static const s8 SAUT[8] = { -1, -1, -1, -1, 2, 4, 6, 8 };

u8 flux_anneau[FLUX_BLOCS * FLUX_BLOC] ALIGN(4);
volatile unsigned flux_ecrit, flux_lu;     // en blocs, ne font qu'augmenter
volatile bool flux_marche;
volatile int flux_volume;                  // 0 à 256
volatile unsigned flux_manques;
static s16 pcm[FLUX_ECH * 2];
static int reste, vol;

ITCM_CODE static void decoder(const u8 *b)
{
    for (int v = 0; v < 2; v++) {
        int x = (s16)(b[v * 4] | b[v * 4 + 1] << 8), i = b[v * 4 + 2];
        if (i > 88) i = 88;
        const u8 *p = b + 8 + v * 4;
        s16 *o = pcm + v;
        *o = x; o += 2;
        for (int k = 0; k < (FLUX_BLOC - 8) / 8; k++, p += 8) {
            u32 q = *(const u32 *)p;
            for (int j = 0; j < 8; j++, q >>= 4) {
                int s = PAS[i], d = s >> 3;
                if (q & 4) d += s;
                if (q & 2) d += s >> 1;
                if (q & 1) d += s >> 2;
                if (q & 8) { x -= d; if (x < -32768) x = -32768; } else { x += d; if (x > 32767) x = 32767; }
                i += SAUT[q & 7];
                if (i < 0) i = 0; else if (i > 88) i = 88;
                *o = x; o += 2;
            }
        }
    }
}

ITCM_CODE mm_word flux_remplir(mm_word n, mm_addr dest, mm_stream_formats f)
{
    s16 *o = dest;
    (void)f;
    for (mm_word k = 0; k < n;) {
        if (!flux_marche || (!reste && flux_lu == flux_ecrit)) {     // rien à jouer : silence
            if (flux_marche) flux_manques++;
            if (!flux_marche) reste = 0;
            for (; k < n; k++) { *o++ = 0; *o++ = 0; }
            break;
        }
        if (!reste) {
            decoder(flux_anneau + (flux_lu % FLUX_BLOCS) * FLUX_BLOC);
            flux_lu++;
            reste = FLUX_ECH;
        }
        const s16 *p = pcm + (FLUX_ECH - reste) * 2;
        int m = n - k < (mm_word)reste ? (int)(n - k) : reste;
        for (int j = 0; j < m; j++) {
            if (!(j & 15) && vol != flux_volume) vol += vol < flux_volume ? 1 : -1;     // jamais de « clic »
            *o++ = *p++ * vol >> 8;
            *o++ = *p++ * vol >> 8;
        }
        reste -= m; k += m;
    }
    return n;
}
