// Musiques et bruitages (v0.45) : voir son.h
#include <nds.h>
#include <maxmod9.h>
#include <mm_mas.h>
#include <mm_msl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include "son.h"
#include "carte.h"
#include "fichiers.h"
#include "gen/gfx_personnages.h"

int volume_musique = 2, volume_bruits = 2;
static bool pret, douce;
static int en_cours = -1, voulue = -1;     // morceau chargé, morceau demandé
static int fondu;                          // 0 à FONDU
#define FONDU 24
// La musique du lieu reprend là où un combat l'a coupée
static int du_lieu = -1, reprise_position, reprise_ligne;
static bool en_combat;

static const int VOL_MUS[4] = { 0, 380, 680, 1024 }, VOL_SFX[4] = { 0, 420, 740, 1024 };

void son_volumes(void)
{
    if (!pret) return;
    int v = VOL_MUS[volume_musique & 3] * fondu / FONDU;
    mmSetModuleVolume(douce ? v / 5 : v);
    mmSetEffectsVolume(VOL_SFX[volume_bruits & 3]);
}

// --- Lecture des sons ---------------------------------------------------------------------------
// Le chargeur de Maxmod lit un morceau d'un seul coup : le jeu se figeait une demi-seconde. Ici, on
// lit un seul instrument par image pendant que l'ancienne musique s'éloigne, puis on donne à Maxmod
// ce qui est déjà en mémoire.
static FILE *banque;
static u32 *adresses;                       // où commence chaque son, puis chaque morceau
static int nb_sons, nb_morceaux;
#define RESERVE 40
static struct { int id; void *data; } reserve[RESERVE];   // id : son, ou nb_sons + morceau
static int nb_reserve, prepare = -1, prepare_n;

static void *lire_banque(int id)
{
    u32 taille;
    if (fseek(banque, adresses[id], SEEK_SET) || fread(&taille, 4, 1, banque) != 1) return NULL;
    char *d = malloc(taille + sizeof(mm_mas_prefix));
    if (!d) return NULL;
    memcpy(d, &taille, 4);
    if (fread(d + 4, 1, taille + sizeof(mm_mas_prefix) - 4, banque) < taille) { free(d); return NULL; }
    DC_FlushRange(d, taille + sizeof(mm_mas_prefix));
    return d;
}

static mm_word fournir(mm_word demande, mm_word n)
{
    if (demande == MMCB_DELETESONG || demande == MMCB_DELETESAMPLE) { free((void *)n); return 0; }
    int id = demande == MMCB_SONGREQUEST ? nb_sons + (int)n : (int)n;
    for (int k = 0; k < nb_reserve; k++)
        if (reserve[k].id == id && reserve[k].data) {
            void *d = reserve[k].data;
            reserve[k].data = NULL;
            return (mm_word)d;
        }
    return (mm_word)lire_banque(id);
}

static void reserve_vider(void)
{
    for (int k = 0; k < nb_reserve; k++) free(reserve[k].data);
    nb_reserve = 0;
    prepare = -1;
}

// Une étape de lecture (4 Ko au plus) ; true quand le morceau m est prêt
static char *lecture;                       // le son en cours de lecture
static u32 lecture_taille, lecture_fait;

static void lecture_commencer(int id)
{
    u32 t;
    lecture = NULL;
    if (fseek(banque, adresses[id], SEEK_SET) || fread(&t, 4, 1, banque) != 1) return;
    lecture_taille = t + sizeof(mm_mas_prefix);
    lecture = malloc(lecture_taille);
    if (lecture) memcpy(lecture, &t, 4);
    lecture_fait = 4;
}

static bool preparer(int m)
{
    if (prepare != m) {
        free(lecture);
        reserve_vider();
        prepare = m;
        prepare_n = 0;
        reserve[0].id = nb_sons + m;
        reserve[0].data = NULL;
        nb_reserve = 1;
        lecture_commencer(nb_sons + m);
        return !lecture;                    // échec : Maxmod essaiera lui-même
    }
    if (lecture) {
        u32 n = lecture_taille - lecture_fait;
        if (n > 4096) n = 4096;
        u32 lus = fread(lecture + lecture_fait, 1, n, banque);
        lecture_fait += lus;
        if (lecture_fait < lecture_taille && lus == n) return false;
        DC_FlushRange(lecture, lecture_taille);
        reserve[nb_reserve - 1].data = lecture;
        lecture = NULL;
        return false;
    }
    if (!reserve[0].data || nb_reserve >= RESERVE) return true;
    mm_mas_head *h = (mm_mas_head *)((char *)reserve[0].data + sizeof(mm_mas_prefix));
    if (prepare_n >= h->sampl_count) return true;
    int id = ((mm_mas_sample_info *)(h->tables[h->instr_count + prepare_n++] + (char *)h))->msl_id;
    for (int k = 0; k < nb_reserve; k++) if (reserve[k].id == id) return false;
    if (id >= nb_sons) return false;
    reserve[nb_reserve].id = id;
    reserve[nb_reserve++].data = NULL;
    lecture_commencer(id);
    return false;
}

static bool banque_ouvrir(void)
{
    msl_head_data t;
    banque = fopen("nitro:/soundbank.bin", "rb");
    if (!banque || fread(&t, sizeof(t), 1, banque) != 1) return false;
    nb_sons = t.sampleCount; nb_morceaux = t.moduleCount;
    adresses = malloc((nb_sons + nb_morceaux) * 4);
    return adresses && fread(adresses, 4, nb_sons + nb_morceaux, banque) == (size_t)(nb_sons + nb_morceaux);
}

static bool effet_du_jeu(int i)
{
    static const u8 T[] = { SFX_SFX_AIE, SFX_SFX_ALERTE, SFX_SFX_BLE, SFX_SFX_BOND, SFX_SFX_CLIC, SFX_SFX_COFFRE, SFX_SFX_CRISTAL, SFX_SFX_CURSEUR, SFX_SFX_ECLAIR, SFX_SFX_ELAN, SFX_SFX_ENNEMI_KO, SFX_SFX_ERREUR, SFX_SFX_FRAPPE, SFX_SFX_FUITE, SFX_SFX_GRONDEMENT, SFX_SFX_MASQUE, SFX_SFX_NIVEAU, SFX_SFX_OBJET, SFX_SFX_PARE, SFX_SFX_PARFAIT, SFX_SFX_PORTAIL, SFX_SFX_PORTE, SFX_SFX_POUSSER, SFX_SFX_RATE, SFX_SFX_RETOUR, SFX_SFX_REUSSI, SFX_SFX_SAUT, SFX_SFX_SOIN, SFX_SFX_SORT, SFX_SFX_SOUVENIR, SFX_SFX_VALIDER, SFX_SFX_VOIX };
    for (unsigned k = 0; k < sizeof(T); k++) if (T[k] == i) return true;
    return false;
}

void son_init(void)
{
    if (!fichiers_ok()) return;
    pret = mmInitDefault("nitro:/soundbank.bin");
    pret = pret && banque_ouvrir();
    if (pret) mmSetCustomSoundBankHandler(fournir);
    if (!pret) return;                     // sans le fichier des sons, le jeu continue en silence
    for (int i = 0; i < MSL_NSAMPS; i++)
        if (i == SFX_CLOCHE || effet_du_jeu(i)) mmLoadEffect(i);
    fondu = FONDU;
    son_volumes();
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
        [P_CHAOS] = 800, [P_LEO_FRERE] = 960, [P_ELIOR_OEIL] = 780, [P_ELIOR_BLESSE] = 780, [P_ENFANT] = 1620,
        [P_HABITANTE] = 1280, [P_HOMME] = 880, [P_ANCIEN] = 720, [P_ANCIENNE] = 1100,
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
    static const struct { const char *nom; int m; } T[] = {
#define M(a, b) { a, MOD_MUS_##b }
        M("titre", TITRE), M("triste", TRISTE), M("espoir", ESPOIR), M("ecole", ECOLE), M("maison", MAISON), M("prison", PRISON),
        M("village", VILLAGE), M("moissons", MOISSONS), M("nuit", NUIT), M("eau", EAU), M("forge", FORGE), M("ciel", CIEL),
        M("desert", DESERT), M("neige", NEIGE), M("jungle", JUNGLE), M("labo", LABO), M("chateau", CHATEAU), M("masques", MASQUES),
        M("mystere", MYSTERE), M("combat", COMBAT), M("boss", BOSS), M("victoire", VICTOIRE), M("defaite", DEFAITE),
#undef M
    };
    for (unsigned i = 0; i < sizeof(T) / sizeof(T[0]); i++) if (!strcmp(T[i].nom, nom)) return T[i].m;
    return -1;
}

void musique_combat(bool boss)
{
    if (pret && !en_combat && en_cours == du_lieu && en_cours >= 0) {
        reprise_position = mmGetPosition();
        reprise_ligne = mmGetPositionRow();
    }
    en_combat = true;
    musique(boss ? MOD_MUS_BOSS : MOD_MUS_COMBAT);
}

void musique_lieu(int theme, const char *nom)
{
    static const short T[] = {
        [THEME_PRISON] = MOD_MUS_PRISON, [THEME_ECOLE] = MOD_MUS_ECOLE, [THEME_MANOIR] = MOD_MUS_MAISON, [THEME_BRUMEVENT] = MOD_MUS_CIEL,
        [THEME_CENDRELUNE] = MOD_MUS_NUIT, [THEME_REFLETS] = MOD_MUS_EAU, [THEME_SOURCES] = MOD_MUS_EAU, [THEME_BASALTE] = MOD_MUS_FORGE,
        [THEME_ORAGES] = MOD_MUS_CIEL, [THEME_REMPARTS] = MOD_MUS_FORGE, [THEME_SABLIER] = MOD_MUS_DESERT, [THEME_CHATEAU] = MOD_MUS_CHATEAU,
        [THEME_LABO] = MOD_MUS_LABO, [THEME_ARCHIPEL] = MOD_MUS_CIEL, [THEME_VERRE] = MOD_MUS_NUIT, [THEME_ETOILES] = MOD_MUS_NEIGE,
        [THEME_GEANT] = MOD_MUS_MAISON, [THEME_SEUIL] = MOD_MUS_MYSTERE, [THEME_ABYSSES] = MOD_MUS_EAU, [THEME_GLACE] = MOD_MUS_NEIGE,
        [THEME_ROUAGES] = MOD_MUS_LABO, [THEME_LUCIOLES] = MOD_MUS_NUIT, [THEME_JUNGLE] = MOD_MUS_JUNGLE, [THEME_CANYON] = MOD_MUS_DESERT,
        [THEME_GEOLE] = MOD_MUS_PRISON, [THEME_MOISSON] = MOD_MUS_MOISSONS, [THEME_MASQUES] = MOD_MUS_MASQUES,
    };
    static const char *const VILLAGES[] = { "village", "auberge", "_maison_", "_camp", "_place", "tentes", "marche", "quartier", "hautefonte", "clairefont",
        "lueurval", "faubourg", "gerbeval", "granges", "taverne", "ville_haute", "ateliers", "artisans", "hutte_", "cabane_", "halle", "infirmerie" };
    int m = theme >= 0 && theme < (int)(sizeof(T) / sizeof(T[0])) ? T[theme] : MOD_MUS_VILLAGE;
    if (theme != THEME_GEOLE && theme != THEME_CHATEAU && theme != THEME_MASQUES && theme != THEME_LABO && theme != THEME_MANOIR && theme != THEME_ECOLE)
        for (unsigned i = 0; i < sizeof(VILLAGES) / sizeof(VILLAGES[0]); i++)
            if (strstr(nom, VILLAGES[i])) m = MOD_MUS_VILLAGE;
    if (!strcmp(nom, "moisson_place_fete") && drapeau("mo_fini")) m = MOD_MUS_MOISSONS;
    if (m != du_lieu) reprise_position = reprise_ligne = 0;
    du_lieu = m;
    en_combat = false;
    musique(m);
}

int musique_cinematique(const char *nom)
{
    static const struct { const char *debut; int m; } T[] = {
        { "intro_nox", MOD_MUS_CHATEAU }, { "intro_seth", MOD_MUS_PRISON }, { "intro_", MOD_MUS_TITRE },
        { "nox_", MOD_MUS_CHATEAU }, { "chateau_nox", MOD_MUS_CHATEAU }, { "geole_vue", MOD_MUS_CHATEAU }, { "chaos_controle", MOD_MUS_CHATEAU },
        { "chaos_apparition", MOD_MUS_MYSTERE }, { "seth_cellule", MOD_MUS_PRISON }, { "scellement", MOD_MUS_MYSTERE }, { "carte_teleportation", MOD_MUS_MYSTERE },
        { "angel_sacrifice", MOD_MUS_TRISTE }, { "fin_chapitre", MOD_MUS_TRISTE }, { "flash_", MOD_MUS_TRISTE }, { "leo_cellule", MOD_MUS_MYSTERE },
        { "sort_interdit", MOD_MUS_MYSTERE }, { "lien_mental", MOD_MUS_MYSTERE }, { "angel_retour", MOD_MUS_ESPOIR }, { "oeil_don", MOD_MUS_ESPOIR },
        { "nouvel_oeil", MOD_MUS_ESPOIR }, { "chaos_libere", MOD_MUS_ESPOIR }, { "aurore", MOD_MUS_ESPOIR }, { "cendrelune_aube", MOD_MUS_ESPOIR },
        { "sources_renouveau", MOD_MUS_ESPOIR }, { "reflets_retour", MOD_MUS_ESPOIR }, { "orages_pluie", MOD_MUS_ESPOIR }, { "remparts_egide", MOD_MUS_ESPOIR },
        { "sablier_temps", MOD_MUS_ESPOIR }, { "basalte_feu", MOD_MUS_ESPOIR }, { "brumevent_vent", MOD_MUS_ESPOIR }, { "eclat_aube", MOD_MUS_ESPOIR }, { "masques_tombent", MOD_MUS_ESPOIR },
        { "epee_livre", MOD_MUS_TITRE },
    };
    for (unsigned i = 0; i < sizeof(T) / sizeof(T[0]); i++) if (!strncmp(nom, T[i].debut, strlen(T[i].debut))) return T[i].m;
    return -1;
}

void son_maj(void)
{
    if (!pret) return;
    if (en_cours != voulue) {
        bool lu = voulue < 0 || preparer(voulue);      // un instrument par image, pendant le fondu
        if (en_cours >= 0 && fondu > 0) {              // l'ancienne musique s'éloigne
            fondu--;
            son_volumes();
            return;
        }
        if (!lu) return;
        if (en_cours >= 0) { mmStop(); mmUnload(en_cours); }
        en_cours = voulue;
        if (en_cours >= 0) {
            mmLoad(en_cours);
            reserve_vider();
            fondu = en_cours == MOD_MUS_COMBAT || en_cours == MOD_MUS_BOSS || en_cours == MOD_MUS_VICTOIRE ? FONDU : 6;
            son_volumes();
            mmStart(en_cours, en_cours == MOD_MUS_DEFAITE ? MM_PLAY_ONCE : MM_PLAY_LOOP);
            if (en_cours == du_lieu && !en_combat && reprise_position + reprise_ligne) mmSetPositionEx(reprise_position, 0);
            reprise_position = reprise_ligne = 0;
        }
    } else if (fondu < FONDU) {
        fondu++;
        son_volumes();
    }
}

void musique_retour_lieu(void) { if (du_lieu >= 0) musique(du_lieu); }
