// Musiques et bruitages (v0.46) : voir son.h
#include <nds.h>
#include <maxmod9.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <fcntl.h>
#include <unistd.h>
#include "son.h"
#include "flux.h"
#include "carte.h"
#include "fichiers.h"
#include "gen/gfx_personnages.h"

int volume_musique = 2, volume_bruits = 2;
static bool pret, douce;
static int en_cours = -1, voulue = -1;     // morceau joué, morceau demandé
static int fondu;                          // 0 à FONDU
#define FONDU 24
// La musique du lieu reprend là où un combat l'a coupée
static int du_lieu = -1;
static unsigned reprise;
static bool en_combat;

static const int VOL_MUS[4] = { 0, 84, 160, 256 }, VOL_SFX[4] = { 0, 420, 740, 1024 };

// --- La musique : de vrais enregistrements, lus par petits morceaux ------------------------------
static const char *const NOMS[MUS_NB] = {
#define X(a, b) #a,
    MUSIQUES(X)
#undef X
};
static int fichier = -1;                   // read() lit d'un seul coup ; fread() sans tampon allait octet par octet
static unsigned blocs, place;              // longueur du morceau, prochain bloc à lire
static bool une_fois;

void son_volumes(void)
{
    if (!pret) return;
    int v = VOL_MUS[volume_musique & 3] * fondu / FONDU;
    flux_volume = douce ? v / 5 : v;
    mmSetEffectsVolume(VOL_SFX[volume_bruits & 3]);
}

// Ajoute jusqu'à n blocs d'avance ; à appeler aussi pendant les longs chargements
static void lire(int n)
{
    if (fichier < 0) return;
    while (n > 0) {
        unsigned k = FLUX_BLOCS - 1 - (flux_ecrit - flux_lu), i = flux_ecrit % FLUX_BLOCS;
        if (place >= blocs) {
            if (une_fois) return;
            place = 0;
            lseek(fichier, 0, SEEK_SET);
        }
        if (k > (unsigned)n) k = n;                    // d'un seul coup : jusqu'au bord de l'anneau ou du morceau
        if (k > FLUX_BLOCS - i) k = FLUX_BLOCS - i;
        if (k > blocs - place) k = blocs - place;
        if (!k) return;
        if (read(fichier, flux_anneau + i * FLUX_BLOC, k * FLUX_BLOC) != (int)(k * FLUX_BLOC)) { close(fichier); fichier = -1; return; }
        place += k;
        flux_ecrit += k;
        n -= k;
    }
}

void son_avance(void) { if (pret && en_cours == voulue) lire(6); }

static unsigned position(void) { unsigned r = flux_ecrit - flux_lu; return blocs ? (place + blocs - r % blocs) % blocs : 0; }

static void arreter(void)
{
    flux_marche = false;
    if (fichier >= 0) close(fichier);
    fichier = -1;
    blocs = place = 0;
}

static void ouvrir(int m, unsigned debut)
{
    char c[96];
    snprintf(c, sizeof(c), "nitro:/musique/%s.son", NOMS[m]);
#ifdef __3DS__
    if (access(c, F_OK)) snprintf(c, sizeof(c), "sdmc:/3ds/AngelAndTheLifeBroken/musique/%s.son", NOMS[m]);   // (version légère : les musiques sont sur la carte SD)
#endif
    fichier = open(c, O_RDONLY);
    if (fichier < 0) return;               // sans musique, le jeu continue
    blocs = lseek(fichier, 0, SEEK_END) / FLUX_BLOC;
    place = debut < blocs ? debut : 0;
    lseek(fichier, place * FLUX_BLOC, SEEK_SET);
    une_fois = m == MUS_DEFAITE;
    int o = enterCriticalSection();
    flux_ecrit = flux_lu = 0;
    leaveCriticalSection(o);
}

static bool effet_du_jeu(int i)
{
    static const u8 T[] = { SFX_SFX_AIE, SFX_SFX_ALERTE, SFX_SFX_BLE, SFX_SFX_BOND, SFX_SFX_CLIC, SFX_SFX_CLOCHE, SFX_SFX_COFFRE, SFX_SFX_CRISTAL, SFX_SFX_CURSEUR, SFX_SFX_ECLAIR, SFX_SFX_ELAN, SFX_SFX_ENNEMI_KO, SFX_SFX_ERREUR, SFX_SFX_FRAPPE, SFX_SFX_FUITE, SFX_SFX_GRONDEMENT, SFX_SFX_MASQUE, SFX_SFX_NIVEAU, SFX_SFX_OBJET, SFX_SFX_PAGE, SFX_SFX_PARE, SFX_SFX_RAIL, SFX_SFX_PARFAIT, SFX_SFX_PORTAIL, SFX_SFX_PORTE, SFX_SFX_POUSSER, SFX_SFX_RATE, SFX_SFX_RETOUR, SFX_SFX_REUSSI, SFX_SFX_SAUT, SFX_SFX_SOIN, SFX_SFX_SORT, SFX_SFX_SOUVENIR, SFX_SFX_VALIDER, SFX_SFX_VOIX };
    for (unsigned k = 0; k < sizeof(T); k++) if (T[k] == i) return true;
    return false;
}

void son_init(void)
{
    if (!fichiers_ok()) return;
    pret = mmInitDefault("nitro:/soundbank.bin");
    if (!pret) return;                     // sans le fichier des sons, le jeu continue en silence
    for (int i = 0; i < MSL_NSAMPS; i++)
        if (i == SFX_CLOCHE || effet_du_jeu(i)) mmLoadEffect(i);
    fondu = FONDU;
    son_volumes();
    static mm_stream f;
    f.sampling_rate = FLUX_TAUX;
    f.buffer_length = 2048;
    f.callback = flux_remplir;
    f.format = MM_STREAM_16BIT_STEREO;
    f.timer = MM_TIMER2;
    f.manual = false;
    mmStreamOpen(&f);
}

void son_jouer_ex(int effet, int hauteur, int volume)
{
    if (!pret || !volume_bruits) return;
    mm_sound_effect e = { .id = effet, .rate = hauteur, .handle = 0, .volume = volume, .panning = 128 };
    mmEffectEx(&e);
}

void son_jouer(int effet) { son_jouer_ex(effet, 1024, 255); }

// Chacun sa voix : grave pour les grands, aiguë pour les enfants (PROPOSITION)
void son_voix(int p)
{
    static const short H[PERSO_NB] = {
        [P_XAVIER] = 700, [P_KAEL] = 1060, [P_LEO] = 1160, [P_NOAM] = 940, [P_ELINA] = 1330, [P_SOREN] = 830,
        [P_ANGEL_DEMON] = 860, [P_ANGEL_ANGE] = 1240, [P_ELIOR] = 780, [P_ELIOR_DEMON] = 740, [P_NOX] = 620, [P_SETH] = 900,
        [P_CHAOS] = 800, [P_KARIA] = 720, [P_LEO_FRERE] = 960, [P_ELIOR_OEIL] = 780, [P_ELIOR_BLESSE] = 780, [P_ENFANT] = 1620, [P_OMBRE] = 1240,
        [P_HABITANTE] = 1280, [P_HOMME] = 880, [P_ANCIEN] = 720, [P_ANCIENNE] = 1100,
        [P_SETH_ELEVE] = 960, [P_ANGEL_ELEVE] = 900, [P_NOX_ELEVE] = 660, [P_COME] = 1140,
    };
    static unsigned n;
    int h = p >= 0 && p < PERSO_NB && H[p] ? H[p] : 1000;
    n = n * 1103515245u + 12345u;
    son_jouer_ex(SFX_SFX_VOIX, h + (int)((n >> 16) % 90) - 45, p < 0 ? 70 : 120);
}

void son_doucement(bool oui) { douce = oui; son_volumes(); }

void musique(int m) { voulue = m; }

int musique_par_nom(const char *nom)
{
    for (int i = 0; i < MUS_NB; i++) if (!strcmp(NOMS[i], nom)) return i;
    return -1;
}

void musique_combat(bool boss)
{
    if (pret && !en_combat && en_cours == du_lieu && en_cours >= 0) reprise = position();
    en_combat = true;
    musique(boss ? MUS_BOSS : MUS_COMBAT);
}

void musique_lieu(int theme, const char *nom)
{
    static const short T[] = {
        [THEME_PRISON] = MUS_PRISON, [THEME_ECOLE] = MUS_ECOLE, [THEME_MANOIR] = MUS_MAISON, [THEME_BRUMEVENT] = MUS_CIEL,
        [THEME_CENDRELUNE] = MUS_NUIT, [THEME_REFLETS] = MUS_EAU, [THEME_SOURCES] = MUS_EAU, [THEME_BASALTE] = MUS_FORGE,
        [THEME_ORAGES] = MUS_CIEL, [THEME_REMPARTS] = MUS_FORGE, [THEME_SABLIER] = MUS_DESERT, [THEME_CHATEAU] = MUS_CHATEAU,
        [THEME_LABO] = MUS_LABO, [THEME_ARCHIPEL] = MUS_CIEL, [THEME_VERRE] = MUS_NUIT, [THEME_ETOILES] = MUS_NEIGE,
        [THEME_GEANT] = MUS_MAISON, [THEME_SEUIL] = MUS_MYSTERE, [THEME_ABYSSES] = MUS_EAU, [THEME_GLACE] = MUS_NEIGE,
        [THEME_ROUAGES] = MUS_LABO, [THEME_LUCIOLES] = MUS_NUIT, [THEME_JUNGLE] = MUS_JUNGLE, [THEME_CANYON] = MUS_DESERT,
        [THEME_GEOLE] = MUS_PRISON, [THEME_MOISSON] = MUS_MOISSONS, [THEME_MASQUES] = MUS_MASQUES, [THEME_LIVRES] = MUS_LIVRES, [THEME_MINE] = MUS_MINE, [THEME_BAMBOU] = MUS_BAMBOUS, [THEME_ECHO] = MUS_ECHOS, [THEME_RONCE] = MUS_RONCES, [THEME_LAME] = MUS_LAMES, [THEME_CIEL] = MUS_ETOILES, [THEME_FORGE] = MUS_ENCLUME, [THEME_BALANCE] = MUS_BALANCES, [THEME_AMES] = MUS_AMES, [THEME_MIDI] = MUS_MIDI, [THEME_SONGE] = MUS_CAUCHEMAR, [THEME_JADIS] = MUS_JADIS, [THEME_LAMPES] = MUS_LAMPES, [THEME_SANSLOI] = MUS_SANSLOI, [THEME_TRIBUNAL] = MUS_TRIBUNAL, [THEME_PESEE] = MUS_TRIBUNAL, [THEME_FETE] = MUS_FETE, [THEME_PAQUEBOT] = MUS_PAQUEBOT, [THEME_THEATRE] = MUS_THEATRE, [THEME_BLANCHE] = MUS_BLANCHE, [THEME_RIVAGE] = MUS_RIVAGE,
    };
    static const char *const VILLAGES[] = { "village", "auberge", "_maison_", "_camp", "_place", "tentes", "marche", "quartier", "hautefonte", "clairefont",
        "lueurval", "faubourg", "gerbeval", "granges", "taverne", "ville_haute", "ateliers", "artisans", "hutte_", "cabane_", "halle", "infirmerie" };
    int m = theme >= 0 && theme < (int)(sizeof(T) / sizeof(T[0])) ? T[theme] : MUS_VILLAGE;
    if (theme != THEME_GEOLE && theme != THEME_CHATEAU && theme != THEME_MASQUES && theme != THEME_LIVRES && theme != THEME_MINE && theme != THEME_BAMBOU && theme != THEME_ECHO && theme != THEME_RONCE && theme != THEME_LAME && theme != THEME_CIEL && theme != THEME_FORGE && theme != THEME_BALANCE && theme != THEME_AMES && theme != THEME_MIDI && theme != THEME_SONGE && theme != THEME_JADIS && theme != THEME_LAMPES && theme != THEME_SANSLOI && !TRIBUNAL(theme) && theme != THEME_FETE && theme != THEME_PAQUEBOT && theme != THEME_THEATRE && theme != THEME_BLANCHE && theme != THEME_RIVAGE && theme != THEME_LABO && theme != THEME_MANOIR && theme != THEME_ECOLE)
        for (unsigned i = 0; i < sizeof(VILLAGES) / sizeof(VILLAGES[0]); i++)
            if (strstr(nom, VILLAGES[i])) m = MUS_VILLAGE;
    if (!strcmp(nom, "moisson_place_fete") && drapeau("mo_fini")) m = MUS_MOISSONS;
    if (theme == THEME_MINE) {                                                                  // v0.47
        if (!strcmp(nom, "mine_place") || !strcmp(nom, "mine_auberge") || !strcmp(nom, "mine_petite_ecole")) m = MUS_VILLAGE;
        if (!strcmp(nom, "mine_galerie_longue")) m = MUS_MYSTERE;
        if (!strcmp(nom, "mine_eboulis")) m = -1;                                               // le silence
        if (!strcmp(nom, "mine_veillee") || !strcmp(nom, "mine_porte_jour")) m = MUS_TRISTE;
    }
    if (theme == THEME_BAMBOU) {                                                                // v0.48
        if (!strcmp(nom, "bambou_foret_noire") || !strcmp(nom, "bambou_grotte_seche") || !strcmp(nom, "bambou_pagode")) m = MUS_MYSTERE;
        if (!strcmp(nom, "bambou_mer_brume")) m = drapeau("bb_brume_vaincue") ? MUS_BAMBOUS : MUS_MYSTERE;
        if (!strcmp(nom, "bambou_veille") || !strcmp(nom, "bambou_belvedere") || !strcmp(nom, "bambou_porte_matin")) m = MUS_LANTERNES;
    }
    if (!strncmp(nom, "epi_", 4)) {                                                             // v0.67 : l'épilogue
        const char *q = nom + 4;
        m = !strcmp(q, "rue") ? MUS_VEILLE : !strcmp(q, "mere") ? (drapeau("vu_ep_mere") ? MUS_VALSE : -1) : !strcmp(q, "route") ? MUS_AUBE : !strcmp(q, "cachette") ? MUS_BERCEUSE : !strcmp(q, "diner") ? MUS_VALSE : !strcmp(q, "nuit") ? MUS_BERCEUSE
          : drapeau("ep_fini") || !drapeau("ep_compte") ? MUS_MAISON : drapeau("ep_tous") ? MUS_MAISON : MUS_CACHECACHE;
    }
    if (theme == THEME_RIVAGE) {                                                                // v0.66
        const char *q = nom + 4;
        if (!strncmp(q, "f_", 2)) m = !strcmp(q, "f_seuil") || !strcmp(q, "f_plaine") ? MUS_VIDE : !strcmp(q, "f_horizon") ? -1 : MUS_MAREE;
        static const struct { const char *n; short m; } R_[] = { { "greve", -1 }, { "jetee", MUS_VIDE }, { "chambre", MUS_VEILLE }, { "phare_haut", MUS_DERIVE }, { "gare", MUS_DERIVE }, { "chemin_gare", MUS_DERIVE }, { "soiree", MUS_ESPOIR }, { "nuit", MUS_VEILLE }, { "depart", MUS_AUBE },
            { "barque", MUS_PLEINEMER }, { "plage", MUS_PLEINEMER }, { "soir_mer", MUS_NOAM }, { "promenade", MUS_PLEINEMER }, { "terrasse", MUS_PLEINEMER }, { "jardin", MUS_BERCEUSE }, { "cuisine", MUS_BERCEUSE }, { "salon_soir", MUS_BERCEUSE }, { "etage", -1 }, { "aube", -1 }, { "chambre_aube", -1 },
            { "marches", -1 }, { "greve_aube", MUS_BERCEUSE }, { "sentier_fin", MUS_BERCEUSE }, { "dune_fin", MUS_AUBE } };
        for (unsigned k = 0; k < sizeof(R_) / sizeof(R_[0]); k++) if (!strcmp(q, R_[k].n)) m = R_[k].m;
    }
    if (theme == THEME_BLANCHE) {                                                               // v0.65
        static const struct { const char *n; short m; } B_[] = { { "bla_hameau", MUS_ESPOIR }, { "bla_dortoir", MUS_ESPOIR }, { "bla_serre", MUS_ESPOIR }, { "bla_ombres_1", MUS_NOAM }, { "bla_ombres_2", MUS_NOAM }, { "bla_ombres_3", MUS_NOAM }, { "bla_cabane", MUS_VEILLE }, { "bla_muet", -1 }, { "bla_clairiere", MUS_VIDE },
            { "bla_coeur", -1 }, { "bla_bord", -1 }, { "bla_dedans_1", MUS_DEDANS }, { "bla_dedans_2", MUS_DEDANS }, { "bla_dedans_3", MUS_DEDANS }, { "bla_neige", MUS_NOAM }, { "bla_hameau_soir", MUS_VEILLE }, { "bla_soir", MUS_NOAM }, { "bla_sortie", MUS_AUBE } };
        for (unsigned k = 0; k < sizeof(B_) / sizeof(B_[0]); k++) if (!strcmp(nom, B_[k].n)) m = B_[k].m;
    }
    if (theme == THEME_THEATRE) {                                                               // v0.64
        static const struct { const char *n; short m; } H_[] = { { "thc_cintres", MUS_MYSTERE }, { "thc_grenier", MUS_MYSTERE }, { "thc_paradis", MUS_MYSTERE }, { "thc_costumes", MUS_ESPOIR }, { "thc_reserve", MUS_VIDE }, { "thc_loge", MUS_VEILLE }, { "thc_couloir_nuit", MUS_VEILLE }, { "thc_infirmerie", MUS_VEILLE },
            { "thc_couture", MUS_VEILLE }, { "thc_dessous", MUS_VIDE }, { "thc_fosse", MUS_VEILLE }, { "thc_trappe", MUS_VEILLE }, { "thc_toit", MUS_DERIVE }, { "thc_scene", -1 }, { "thc_trou", -1 }, { "thc_salle", MUS_ACTE5 }, { "thc_perron", MUS_AUBE } };
        for (unsigned k = 0; k < sizeof(H_) / sizeof(H_[0]); k++) if (!strcmp(nom, H_[k].n)) m = H_[k].m;
    }
    if (theme == THEME_PAQUEBOT) {                                                              // v0.63
        static const struct { const char *n; short m; } P_[] = { { "pqt_jeux", MUS_MYSTERE }, { "pqt_biblio", MUS_MYSTERE }, { "pqt_cartes", MUS_MYSTERE }, { "pqt_cale_1", MUS_DERIVE }, { "pqt_cale_2", MUS_DERIVE }, { "pqt_machines", MUS_VIDE }, { "pqt_commandement", MUS_DERIVE },
            { "pqt_gala", MUS_BAL }, { "pqt_pont_nuit", MUS_DERIVE }, { "pqt_penchee", MUS_VIDE }, { "pqt_chaloupes", MUS_VIDE }, { "pqt_bagages", MUS_VIDE }, { "pqt_cale_3", MUS_VIDE }, { "pqt_tordue", MUS_VIDE }, { "pqt_arbre", -1 }, { "pqt_helice", -1 }, { "pqt_poupe", -1 },
            { "pqt_matin", MUS_SOREN }, { "pqt_adieu", MUS_SOREN }, { "pqt_escale", MUS_AUBE } };
        for (unsigned k = 0; k < sizeof(P_) / sizeof(P_[0]); k++) if (!strcmp(nom, P_[k].n)) m = P_[k].m;
    }
    if (theme == THEME_FETE) {                                                                  // v0.62
        static const struct { const char *n; short m; } F_[] = { { "fet_silence", -1 }, { "fet_trou", MUS_VIDE }, { "fet_mois_vide", MUS_VIDE }, { "fet_semaine_vide", MUS_VIDE }, { "fet_piste_3", -1 }, { "fet_jour_sans_nom", -1 }, { "fet_ombres", MUS_LANTERNES },
            { "fet_atelier", MUS_ESPOIR }, { "fet_anniversaires", MUS_COMPLICES }, { "fet_calendrier", MUS_MYSTERE }, { "fet_grand_bal", MUS_BAL }, { "fet_balcon", MUS_BAL } };
        for (unsigned k = 0; k < sizeof(F_) / sizeof(F_[0]); k++) if (!strcmp(nom, F_[k].n)) m = F_[k].m;
    }
    if (TRIBUNAL(theme) || !strncmp(nom, "gtr_", 4)) {                                                              // v0.61
        static const struct { const char *n; short m; } G_[] = {
            { "gtr_terrasse", MUS_KARIA }, { "gtr_nuit", MUS_LANTERNES }, { "gtr_buvette", MUS_CAPRICE }, { "gtr_antichambre", MUS_MYSTERE }, { "gtr_cour_interieure", MUS_MYSTERE }, { "gtr_chapelle", MUS_LAMPES }, { "gtr_loge_angel", MUS_TRISTE },
            { "gtr_depot", MUS_MYSTERE }, { "gtr_allees", MUS_MYSTERE }, { "gtr_procedure", MUS_MYSTERE }, { "gtr_casier", MUS_SETH }, { "gtr_toit", MUS_SETH }, { "gtr_deliberation", MUS_CAPRICE },
            { "gtr_souv_ecole", MUS_SERMENT }, { "gtr_souv_montagne", MUS_LAMPES }, { "gtr_refuge", MUS_ESPOIR }, { "gtr_seuil", -1 }, { "gtr_pretoire", -1 }, { "gtr_sous_coupole", MUS_ESPOIR }, { "gtr_coupole", -1 }, { "gtr_silence", -1 }, { "gtr_banc", MUS_SETH }, { "gtr_maison", MUS_MAISON } };
        if (strstr(nom, "gtr_chambre_") || !strcmp(nom, "gtr_verdict")) m = MUS_AUDIENCE;
        else if (drapeau("gt_fini")) m = MUS_AUBE;
        else if (drapeau("gt_souffle")) m = MUS_CHATEAU;
        for (unsigned k = 0; k < sizeof(G_) / sizeof(G_[0]); k++) if (!strcmp(nom, G_[k].n)) m = G_[k].m;
    }
    if (theme == THEME_SANSLOI) {                                                               // v0.60
        if (!strcmp(nom, "tsl_place_crieur") || !strcmp(nom, "tsl_trone")) m = MUS_PROCES;
        if (!strcmp(nom, "tsl_cour") || !strcmp(nom, "tsl_salon")) m = MUS_CAPRICE;
        if (!strcmp(nom, "tsl_cuisines")) m = MUS_TRISTE;
        if (!strcmp(nom, "tsl_plaisir") || !strcmp(nom, "tsl_carrefour")) m = MUS_MYSTERE;
        if (!strcmp(nom, "tsl_cercle") || !strcmp(nom, "tsl_matin")) m = MUS_ESPOIR;
    }
    if (theme == THEME_LAMPES) {                                                                // v0.59
        if (!strcmp(nom, "mtl_inspecteur") || !strcmp(nom, "mtl_crochet")) m = MUS_PROCES;
        if (!strcmp(nom, "mtl_longue") || !strcmp(nom, "mtl_main")) m = MUS_MYSTERE;
        if (!strcmp(nom, "mtl_rochers") || !strcmp(nom, "mtl_tenu")) m = MUS_TRISTE;
        if (!strcmp(nom, "mtl_noir")) m = MUS_COEUR;
    }
    if (theme == THEME_JADIS) {                                                                 // v0.58
        static const struct { const char *n; short m; } J_[] = {
            { "jad_grille", MUS_TRISTE }, { "jad_hall_present", MUS_TRISTE }, { "jad_classe_present", MUS_TRISTE }, { "jad_aile_fermee", MUS_MYSTERE }, { "jad_chambre_12", MUS_TRISTE },
            { "jad_dortoir_nuit", MUS_COMPLICES }, { "jad_rondes", MUS_COMPLICES }, { "jad_passage_balais", MUS_COMPLICES }, { "jad_grenier", MUS_COMPLICES }, { "jad_cloches", MUS_COMPLICES }, { "jad_toits", MUS_SERMENT },
            { "jad_retenue", MUS_MYSTERE }, { "jad_reserve", MUS_MYSTERE }, { "jad_bourg", MUS_VILLAGE }, { "jad_confiserie", MUS_VILLAGE }, { "jad_marionnettes", MUS_VITAE }, { "jad_cloitre", MUS_COMPLICES }, { "jad_salle_ronde", MUS_VITAE }, { "jad_lac", MUS_SERMENT },
            { "jad_miroirs", MUS_MYSTERE }, { "jad_sous_sols", MUS_MYSTERE }, { "jad_caves", MUS_MYSTERE }, { "jad_racines", MUS_VITAE }, { "jad_salle_respire", MUS_VITAE }, { "jad_infirmerie", MUS_SERMENT },
            { "jad_trois_heures", MUS_VITAE }, { "jad_couloir_bat", MUS_VITAE }, { "jad_au_bout", MUS_VITAE }, { "jad_grille_soir", MUS_SERMENT },
            { "jad_lit_vide", MUS_TRISTE }, { "jad_banc", MUS_TRISTE }, { "jad_passage_deux", MUS_TRISTE }, { "jad_refectoire_soir", MUS_MYSTERE }, { "jad_vingt_deux", MUS_MYSTERE }, { "jad_galerie", -1 },
            { "jad_attente", MUS_TRISTE }, { "jad_conseil", MUS_PROCES }, { "jad_grille_fermee", MUS_TRISTE }, { "jad_croisee", MUS_TRISTE }, { "jad_cour_present", MUS_SERMENT } };
        for (unsigned k = 0; k < sizeof(J_) / sizeof(J_[0]); k++) if (!strcmp(nom, J_[k].n)) m = J_[k].m;
    }
    if (theme == THEME_SONGE) {                                                                 // v0.57
        static const char *const MAISON_[] = { "sng_allee", "sng_hameau", "sng_hall", "sng_cuisine", "sng_salon", "sng_jardin_moutons", "sng_sablerie", "sng_dortoir", "sng_chambre", "sng_matin", "sng_chemin_reveil", "sng_grenier", "sng_ciel_cousu", NULL };
        for (int k = 0; MAISON_[k]; k++) if (!strcmp(nom, MAISON_[k])) m = MUS_SONGES;
        if (!strcmp(nom, "sng_tribunal") || !strcmp(nom, "sng_chambre_voix")) m = MUS_PROCES;
        if (!strcmp(nom, "sng_fond_reve")) m = MUS_MYSTERE;
    }
    if (theme == THEME_MIDI) {                                                                  // v0.56
        static const char *const BAS_[] = { "omb_puits_clair", "omb_dessous", "omb_jumelle_1", "omb_talons", "omb_garde_robe", "omb_refuge", "omb_theatre", "omb_jumelle_2", "omb_remontee", NULL };
        for (int k = 0; BAS_[k]; k++) if (!strcmp(nom, BAS_[k])) m = MUS_OMBRES;
        if (!strcmp(nom, "omb_gouffre") || !strcmp(nom, "omb_fond_du_puits")) m = MUS_MYSTERE;
        if (!strcmp(nom, "omb_cadran")) m = MUS_PROCES;
        if (!strcmp(nom, "omb_infirmerie")) m = MUS_TRISTE;
        if (drapeau("qo_fini") && m == MUS_MIDI) m = MUS_OMBRES;
    }
    if (theme == THEME_AMES) {                                                                  // v0.55
        if (!strcmp(nom, "ame_cellule_seth")) m = MUS_SETH;
        if (!strcmp(nom, "ame_bureau_directrice") || !strcmp(nom, "ame_cellule_gardien")) m = MUS_PROCES;
        if (!strcmp(nom, "ame_cellule_nox") || !strcmp(nom, "ame_derriere") || !strcmp(nom, "ame_couloir_muet")) m = MUS_MYSTERE;
        if (!strcmp(nom, "ame_bourg") || !strcmp(nom, "ame_refectoire")) m = MUS_VILLAGE;
    }
    if (theme == THEME_BALANCE) {                                                               // v0.54
        if (!strcmp(nom, "loi_cabinet") || !strcmp(nom, "loi_bureau_karia") || !strcmp(nom, "loi_salle_dossiers")) m = MUS_KARIA;
        if (!strcmp(nom, "loi_petite_chambre") || !strcmp(nom, "loi_moyenne_chambre") || !strcmp(nom, "loi_haute_chambre")) m = MUS_PROCES;
        if (!strcmp(nom, "loi_sous_balance")) m = MUS_MYSTERE;
        if (!strcmp(nom, "loi_auberge") || !strcmp(nom, "loi_marche")) m = MUS_VILLAGE;
    }
    if (theme == THEME_FORGE) {                                                                 // v0.53
        if (!strcmp(nom, "forge_table_braises")) m = MUS_VILLAGE;
        if (!strcmp(nom, "forge_vestibule_feu")) m = MUS_MYSTERE;
        if (!strcmp(nom, "forge_balcon_etincelles")) m = MUS_LANTERNES;
        if (drapeau("seth_mort")) m = !strcmp(nom, "forge_forge_froide") ? -1 : MUS_SETH;       // le silence, puis lui
    }
    if (theme == THEME_CIEL) {                                                                  // v0.52
        if (!strcmp(nom, "astre_relais") || !strcmp(nom, "astre_cuisine")) m = MUS_VILLAGE;
        if (!strcmp(nom, "astre_face_cachee") || !strcmp(nom, "astre_eclipse") || !strcmp(nom, "astre_vestibule")) m = MUS_MYSTERE;
        if (!strcmp(nom, "astre_halte")) m = MUS_LANTERNES;
        if (!strncmp(nom, "forge_", 6)) m = MUS_SETH;                                           // v0.53
        if (!strcmp(nom, "astre_grand_lever") || !strcmp(nom, "astre_portes")) m = MUS_TITRE;
    }
    if (theme == THEME_LAME) {                                                                  // v0.51
        if (!strcmp(nom, "lame_camp") || !strcmp(nom, "lame_cantine") || !strcmp(nom, "lame_potager")) m = MUS_VILLAGE;
        if (!strncmp(nom, "lame_plaine", 11) || !strcmp(nom, "lame_porte_serments")) m = MUS_MYSTERE;
        if (!strcmp(nom, "lame_tertre_promesse")) m = MUS_ANGEL;
        if (!strcmp(nom, "lame_premiere_treve")) m = MUS_MOISSONS;
        if (!strcmp(nom, "lame_escalier_etoiles") || !strcmp(nom, "lame_seuil_forge")) m = MUS_TITRE;
    }
    if (theme == THEME_RONCE) {                                                                 // v0.50
        if (!strcmp(nom, "ronce_village") || !strcmp(nom, "ronce_relais")) m = MUS_VILLAGE;
        if (!strcmp(nom, "ronce_antichambre") || !strcmp(nom, "ronce_coeur")) m = MUS_MYSTERE;
        if (drapeau("ro_mere_vaincue") && !strcmp(nom, "ronce_grand_reveil")) m = MUS_MOISSONS;
    }
    if (theme == THEME_ECHO) {                                                                  // v0.49 : à Sourdine, on vit sans bruit
        bool chante = drapeau("ec_vacarme_vaincu");
        if (!chante && (!strcmp(nom, "echo_village") || !strcmp(nom, "echo_mairie") || !strcmp(nom, "echo_auberge") || !strcmp(nom, "echo_jardin_silence"))) m = -1;
        if (!strcmp(nom, "echo_grotte") || !strcmp(nom, "echo_conque") || !strcmp(nom, "echo_defile")) m = MUS_MYSTERE;
        if (!strcmp(nom, "echo_coeur_conque")) m = -1;
        if (chante && (!strcmp(nom, "echo_village") || !strcmp(nom, "echo_village_chante"))) m = MUS_MOISSONS;
    }
    if (m != du_lieu) reprise = 0;
    du_lieu = m;
    en_combat = false;
    musique(m);
}

int musique_cinematique(const char *nom)
{
    static const struct { const char *debut; int m; } T[] = {
        { "intro_nox", MUS_CHATEAU }, { "intro_seth", MUS_PRISON }, { "intro_", MUS_TITRE },
        { "nox_", MUS_CHATEAU }, { "chateau_nox", MUS_CHATEAU }, { "geole_vue", MUS_CHATEAU }, { "chaos_controle", MUS_CHATEAU },
        { "chaos_apparition", MUS_MYSTERE }, { "seth_cellule", MUS_PRISON }, { "scellement", MUS_MYSTERE }, { "carte_teleportation", MUS_MYSTERE },
        { "angel_sacrifice", MUS_TRISTE }, { "fin_chapitre", MUS_TRISTE }, { "flash_", MUS_TRISTE }, { "leo_cellule", MUS_MYSTERE },
        { "sort_interdit", MUS_MYSTERE }, { "lien_mental", MUS_MYSTERE }, { "angel_retour", MUS_ANGEL }, { "oeil_don", MUS_ESPOIR },
        { "nouvel_oeil", MUS_ANGEL }, { "chaos_libere", MUS_ESPOIR }, { "aurore", MUS_ESPOIR }, { "cendrelune_aube", MUS_ESPOIR },
        { "sources_renouveau", MUS_ESPOIR }, { "reflets_retour", MUS_ESPOIR }, { "orages_pluie", MUS_ESPOIR }, { "remparts_egide", MUS_ESPOIR },
        { "sablier_temps", MUS_ESPOIR }, { "basalte_feu", MUS_ESPOIR }, { "brumevent_vent", MUS_ESPOIR }, { "eclat_aube", MUS_ESPOIR }, { "masques_tombent", MUS_ESPOIR }, { "livres_mots", MUS_ESPOIR }, { "mine_nox", MUS_CHATEAU }, { "mine_ailes", MUS_ADIEU }, { "mine_silence", -2 }, { "mine_veillee", MUS_TRISTE }, { "bambou_voix", MUS_MYSTERE }, { "echo_petite", MUS_MYSTERE }, { "ronce_vue", MUS_RONCES }, { "lame_vue", MUS_LAMES }, { "astre_vue", MUS_ETOILES }, { "forge_vue", MUS_ENCLUME }, { "loi_vue", MUS_BALANCES }, { "omb_vue", MUS_MIDI }, { "sng_vue", MUS_SONGES }, { "epi_danse", MUS_VALSE }, { "epi_route", MUS_AUBE }, { "epi_cachette", MUS_BERCEUSE }, { "epi_diner", MUS_VALSE }, { "epi_porte", MUS_PORTE }, { "riv_greve", -1 }, { "riv_quatre", MUS_ESPOIR }, { "riv_fermer", MUS_MAREE }, { "riv_retour", MUS_PLEINEMER }, { "riv_mer", MUS_PLEINEMER }, { "riv_ombres", MUS_NOAM }, { "riv_chambre", MUS_BERCEUSE }, { "riv_pose", MUS_BERCEUSE }, { "riv_fenetre", -1 }, { "riv_aube", MUS_BERCEUSE }, { "bla_vue", MUS_BLANCHE }, { "bla_veillee", MUS_VEILLE }, { "bla_clairiere", MUS_VIDE }, { "bla_bord", MUS_NOAM }, { "bla_dedans", MUS_DEDANS }, { "bla_choix", MUS_DEDANS }, { "bla_ferme", MUS_NOAM }, { "bla_papier", -1 }, { "bla_soir", MUS_NOAM }, { "thc_vue", MUS_THEATRE }, { "thc_scene", MUS_THEATRE }, { "thc_chute", -1 }, { "thc_acte", MUS_ACTE5 }, { "thc_soin", MUS_VEILLE }, { "thc_sang", MUS_VEILLE }, { "thc_toit", MUS_DERIVE }, { "thc_couture", MUS_ACTE5 }, { "thc_salut", MUS_ACTE5 }, { "pqt_vue", MUS_PAQUEBOT }, { "pqt_gala", MUS_BAL }, { "pqt_nuit", MUS_DERIVE }, { "pqt_tient", MUS_VIDE }, { "pqt_coupe", -1 }, { "pqt_lumiere", MUS_SOREN }, { "pqt_lettre", MUS_SOREN }, { "pqt_feux", MUS_SOREN }, { "fet_vue", MUS_FETE }, { "fet_anniv", MUS_COMPLICES }, { "fet_vide", MUS_VIDE }, { "fet_bal", MUS_BAL }, { "fet_assis", MUS_BAL }, { "gtr_vue", MUS_TRIBUNAL }, { "gtr_entree", -1 }, { "gtr_chaos", MUS_ESPOIR }, { "gtr_lampe", MUS_SETH }, { "gtr_verdict", MUS_AUDIENCE }, { "gtr_noir", -1 }, { "gtr_coupole", MUS_DEVOREUR }, { "gtr_fin", -1 }, { "gtr_main", -1 }, { "gtr_banc", MUS_SETH }, { "tsl_vue", MUS_SANSLOI }, { "tsl_carnet", MUS_ESPOIR }, { "tsl_non", -1 }, { "tsl_porte", MUS_PROCES }, { "mtl_vue", MUS_LAMPES }, { "mtl_flamme", -1 }, { "mtl_coeur", MUS_COEUR }, { "mtl_sommet", MUS_ESPOIR }, { "jad_carnet", MUS_TRISTE }, { "jad_vue", MUS_JADIS }, { "jad_soupe", MUS_JADIS }, { "jad_serment", MUS_SERMENT }, { "jad_loin", MUS_SERMENT }, { "jad_miroir", MUS_VITAE }, { "jad_vitae", MUS_VITAE },
        { "jad_depart", MUS_SERMENT }, { "jad_non", MUS_MYSTERE }, { "jad_lampe", -1 }, { "jad_exclus", MUS_TRISTE }, { "jad_fin", MUS_ESPOIR }, { "sng_porte", MUS_CHATEAU }, { "sng_matin", MUS_ESPOIR }, { "omb_elina", MUS_CHATEAU }, { "omb_soir", MUS_OMBRES }, { "ame_vue", MUS_AMES }, { "ame_xavier", MUS_ADIEU }, { "ame_registre", MUS_ESPOIR }, { "loi_objection", MUS_KARIA }, { "loi_balance", MUS_ESPOIR }, { "forge_main", MUS_CHATEAU }, { "forge_mot", MUS_ESPOIR }, { "forge_foudre", MUS_ESPOIR }, { "forge_adieu", -2 }, { "forge_fourchette", MUS_SETH }, { "maison_nox", MUS_CHATEAU }, { "karia_objection", MUS_KARIA }, { "fin_chapitre_4", MUS_KARIA }, { "astre_nuit", MUS_CHATEAU }, { "astre_lever", MUS_TITRE }, { "astre_portes", MUS_ETOILES }, { "lame_nox", MUS_CHATEAU }, { "lame_eclats", MUS_TITRE }, { "ronce_reine", MUS_TRISTE }, { "ronce_reveil", MUS_ESPOIR }, { "echo_matin", MUS_ESPOIR }, { "bambou_rubans", MUS_LANTERNES }, { "bambou_lanternes", MUS_LANTERNES },
        { "epee_livre", MUS_TITRE },
    };
    for (unsigned i = 0; i < sizeof(T) / sizeof(T[0]); i++) if (!strncmp(nom, T[i].debut, strlen(T[i].debut))) return T[i].m;
    return -1;
}

void son_maj(void)
{
    if (!pret) return;
    if (en_cours != voulue) {
        if (en_cours >= 0 && fondu > 0) {              // l'ancienne musique s'éloigne
            fondu -= 2;
            if (fondu < 0) fondu = 0;
            son_volumes();
            lire(2);
            return;
        }
        arreter();
        en_cours = voulue;
        if (en_cours >= 0) {
            bool retour = en_cours == du_lieu && !en_combat;
            ouvrir(en_cours, retour ? reprise : 0);
            if (retour) reprise = 0;
            fondu = en_cours == MUS_COMBAT || en_cours == MUS_BOSS || en_cours == MUS_VICTOIRE ? FONDU : 4;
            son_volumes();
        }
        return;
    }
    lire(flux_ecrit - flux_lu < 24 ? 6 : 2);           // 2 blocs par image suffisent : on en joue 0,4
    if (!flux_marche && flux_ecrit >= 12) flux_marche = true;
    if (flux_marche && fondu < FONDU) { fondu++; son_volumes(); }
}

void musique_retour_lieu(void) { if (du_lieu >= 0) musique(du_lieu); }
