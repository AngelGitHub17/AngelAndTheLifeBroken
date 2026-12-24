// Version 3DS : le peu de maxmod dont le jeu se sert (voir source/son3ds.c).
#pragma once
#include <nds.h>
typedef unsigned int mm_word; typedef void *mm_addr; typedef int mm_stream_formats;
typedef struct { int id, rate, handle, volume, panning; } mm_sound_effect;
typedef struct { int sampling_rate, buffer_length; mm_word (*callback)(mm_word, mm_addr, mm_stream_formats); int format, timer; bool manual; } mm_stream;
enum { MM_STREAM_16BIT_STEREO = 3, MM_TIMER2 = 2 };
bool mmInitDefault(const char *banque);
void mmLoadEffect(int i);
void mmStreamOpen(mm_stream *f);
int mmEffectEx(mm_sound_effect *e);
void mmSetEffectsVolume(int v);
#include "soundbank.h"
