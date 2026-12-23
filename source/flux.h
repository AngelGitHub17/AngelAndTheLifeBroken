// La musique lue en continu depuis la carte (v0.46) : son.c remplit l'anneau, flux.arm.c le joue.
#pragma once
#include <nds.h>
#include <maxmod9.h>
#define FLUX_BLOC 1024                 // octets compressés
#define FLUX_ECH 1017                  // échantillons par voie dans un bloc
#define FLUX_BLOCS 80                  // 3,4 secondes d'avance : une lecture de carte ne coupe pas la musique
#define FLUX_TAUX 24000
extern u8 flux_anneau[FLUX_BLOCS * FLUX_BLOC];
extern volatile unsigned flux_ecrit, flux_lu, flux_manques;
extern volatile bool flux_marche;
extern volatile int flux_volume;
mm_word flux_remplir(mm_word n, mm_addr dest, mm_stream_formats f);
