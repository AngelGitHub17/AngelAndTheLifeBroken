// maj.h : lit les fichiers du jeu en donnant la priorité à ceux de la mise à jour installée.
//   majInit() une fois au démarrage, à la place de romfsInit()
//   majOuvrir("musiques/theme.ogg") à la place de fopen("romfs:/musiques/theme.ogg", "rb")
//   majChemin("logo.t3x", tampon, taille) quand une bibliothèque veut un chemin
#pragma once
#include <3ds.h>
#include <stdio.h>
#include <unistd.h>
static bool majPresente;
static inline Result majInit(void) {
  Result r = romfsInit(); if (R_FAILED(r) || envIsHomebrew()) return r;                 // en .3dsx, pas de mise à jour native
  u32 type[3] = {5, 0, 0};                                                             // 0 : données du jeu de base, 5 : données de la mise à jour
  FS_Path arc = {PATH_EMPTY, 1, ""}, fic = {PATH_BINARY, sizeof type, type}; Handle h;
  if (R_SUCCEEDED(FSUSER_OpenFileDirectly(&h, ARCHIVE_ROMFS, arc, fic, FS_OPEN_READ, 0))) majPresente = R_SUCCEEDED(romfsMountFromFile(h, 0, "maj"));
  return r;
}
static inline const char *majChemin(const char *nom, char *d, size_t n) {
  if (majPresente) { snprintf(d, n, "maj:/%s", nom); if (access(d, F_OK) == 0) return d; }
  snprintf(d, n, "romfs:/%s", nom); return d;
}
static inline FILE *majOuvrir(const char *nom) { char p[256]; return fopen(majChemin(nom, p, sizeof p), "rb"); }
