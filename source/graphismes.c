#include "graphismes.h"
#include "gen/gfx_sprites16.h"
#include "gen/gfx_bulles16.h"

static int bg0;
static u16 *carte;
#define TUILE_PERSOS_DEBUT 64          // 2 Ko : après les petits sprites
#define TUILES_PAR_PERSO 64            // 32x64 en 256 couleurs = 2 Ko (unités de 32 octets)
#define OAM_PETITS 32                  // les petits sprites utilisent 32..95
#define OAM_OMBRES 16                  // ombres des personnages : 16..31
#define TUILE_OMBRE 60                 // ombre 16x8 (2 tuiles)
// bulles d'émotion : après les 16 emplacements de personnages (2 Ko + 16 x 2 Ko)
#define OCTET_BULLES (34 * 1024)
#define OCTET_MASQUES (36 * 1024)

typedef struct {
    int emplacement, perso, image, x, y, ombre_x, ombre_y;
    bool miroir;
} Dessin;

static Dessin dessins[PERSO_EMPLACEMENTS];
static int nb_dessins;
static int vram_perso[PERSO_EMPLACEMENTS], vram_image[PERSO_EMPLACEMENTS];
static bool vram_a_copier[PERSO_EMPLACEMENTS];

// v0.23 : charge dans la mémoire vidéo les tuiles propres au thème du lieu (elles
// partagent toutes les mêmes cases, juste après les tuiles communes)
// La DS n'a que 16 palettes étendues de sprites, et le jeu a plus de personnages que ça.
// v0.42 : les 16 emplacements sont attribués à la demande ; quand il n'y en a plus de libre, on
// reprend celui qui n'a pas servi depuis le plus longtemps (rechargé au retour vertical).
static s8 pal_de[PERSO_NB];                    // emplacement d'un personnage, ou -1
static Personnage pal_qui[16];
static unsigned pal_age[16], pal_horloge;
static bool pal_a_charger[16];
static int pal_emplacement(Personnage p) { return pal_de[p] < 0 ? 0 : pal_de[p]; }
static Personnage pal_source(int s) { return pal_qui[s]; }
static void reserver_palette(Personnage p);

void decors_banque(int theme)
{
    static int actuel = -2;
    if (theme == actuel) return;
    actuel = theme;
    for (int b = 0; b < GFX_DECORS_NB_BANQUES; b++)
        if (gfx_decors_banque_theme[b] == theme) {
            DC_FlushRange(gfx_decors_banques[b], gfx_decors_banques_taille[b]);
            dmaCopy(gfx_decors_banques[b], (u8 *)bgGetGfxPtr(bg0) + T_COMMUNES * 256,
                    gfx_decors_banques_taille[b]);
            return;
        }
}

void graphismes_init(void)
{
    // BG0 : tuiles 256 couleurs de 0 à 56 Ko (224 tuiles de 16 x 16 au maximum),
    // carte 512 x 512 de 56 à 64 Ko, puis le calque bitmap (BG2) à 64 Ko
    bg0 = bgInit(0, BgType_Text8bpp, BgSize_T_512x512, 28, 0);
    bgSetPriority(bg0, 2);
    dmaCopy(gfx_decors_tiles, bgGetGfxPtr(bg0), sizeof(gfx_decors_tiles));
    dmaCopy(gfx_decors_pal, BG_PALETTE, sizeof(gfx_decors_pal));
    carte = bgGetMapPtr(bg0);
    carte_remplir(T_HERBE_1);
    decors_banque(-1);

    // Ombres semi-transparentes sous les personnages (mélange avec le décor)
    REG_BLDCNT = BLEND_ALPHA | BLEND_DST_BG0;
    REG_BLDALPHA = 7 | (9 << 8);

    // palettes étendues : chaque personnage a sa propre palette de 256 couleurs
    // adressage par blocs de 64 octets : 64 Ko de sprites adressables (les 16
    // personnages en 256 couleurs occupent à eux seuls 32 Ko)
    oamInit(&oamMain, SpriteMapping_1D_64, true);
    for (int p = 0; p < PERSO_NB; p++) pal_de[p] = p < 16 ? p : -1;
    for (int e = 0; e < 16; e++) pal_qui[e] = (Personnage)e;
    vramSetBankF(VRAM_F_LCD);
    for (int p = 0; p < 16; p++)
        dmaCopy(gfx_personnages_pal[pal_source(p)], VRAM_F_EXT_SPR_PALETTE[p], 512);
    vramSetBankF(VRAM_F_SPRITE_EXT_PALETTE);
    // v0.45 : douze petits sprites au début ; les suivants (masques) vont après les bulles
    dmaCopy(gfx_sprites16_tiles, SPRITE_GFX, 12 * 128);
    dmaCopy((const u8 *)gfx_sprites16_tiles + 12 * 128, (u8 *)SPRITE_GFX + OCTET_MASQUES, sizeof(gfx_sprites16_tiles) - 12 * 128);
    dmaCopy(gfx_sprites16_pal, SPRITE_PALETTE, sizeof(gfx_sprites16_pal));
    dmaCopy(gfx_bulles16_tiles, (u8 *)SPRITE_GFX + OCTET_BULLES, sizeof(gfx_bulles16_tiles));
    dmaCopy(gfx_bulles16_pal, SPRITE_PALETTE + 16, sizeof(gfx_bulles16_pal));   // palette 1
    // ombre : ellipse 16x8 dessinée avec la couleur 1 (la plus sombre)
    u8 pix[8][16];
    for (int y = 0; y < 8; y++)
        for (int x = 0; x < 16; x++) {
            int dx = 2 * x - 15, dy = 2 * y - 7;
            pix[y][x] = (dx * dx * 64 + dy * dy * 256 <= 64 * 256) ? 1 : 0;
        }
    u8 *ombre = (u8 *)(SPRITE_GFX + TUILE_OMBRE * 16);
    u8 tampon[64];
    for (int t = 0; t < 2; t++)
        for (int y = 0; y < 8; y++)
            for (int x = 0; x < 8; x += 2)
                tampon[t * 32 + y * 4 + x / 2] = pix[y][t * 8 + x] | (pix[y][t * 8 + x + 1] << 4);
    for (int i = 0; i < 64; i += 2)
        ((u16 *)ombre)[i / 2] = tampon[i] | (tampon[i + 1] << 8);
    for (int i = 0; i < PERSO_EMPLACEMENTS; i++)
        vram_perso[i] = -1;
    sprites_tout_cacher();
}

static inline u16 *case_carte(int tx, int ty)
{
    // fond 64 x 64 tuiles rangé en 4 blocs de 32 x 32
    int bloc = (tx >> 5) + ((ty >> 5) << 1);
    return carte + bloc * 1024 + (ty & 31) * 32 + (tx & 31);
}

void bloc_poser(int bx, int by, int bloc)
{
    if (bx < 0 || by < 0 || bx >= 32 || by >= 32)
        return;
    int t = bloc * 4;
    *case_carte(bx * 2, by * 2) = t;
    *case_carte(bx * 2 + 1, by * 2) = t + 1;
    *case_carte(bx * 2, by * 2 + 1) = t + 2;
    *case_carte(bx * 2 + 1, by * 2 + 1) = t + 3;
}

void carte_tout_remplir(int bloc)
{
    for (int y = 0; y < 32; y++)
        for (int x = 0; x < 32; x++)
            bloc_poser(x, y, bloc);
}

void camera(int x, int y)
{
    bgSetScroll(bg0, x, y);
    bgUpdate();
}

void carte_remplir(int bloc)
{
    camera(0, 0);
    for (int y = 0; y < 12; y++)
        for (int x = 0; x < 16; x++)
            bloc_poser(x, y, bloc);
}

void carte_remplir_damier(int bloc_a, int bloc_b)
{
    camera(0, 0);
    for (int y = 0; y < 12; y++)
        for (int x = 0; x < 16; x++)
            bloc_poser(x, y, ((x * 7 + y * 13) % 5 == 0) ? bloc_b : bloc_a);
}

// Cacher un sprite, même agrandi (v0.51 : oamSetHidden refuse les sprites tournés)
static void oam_cacher(int id)
{
    if (oamMain.oamMemory[id].isRotateScale) oamClearSprite(&oamMain, id);
    else oamSetHidden(&oamMain, id, true);
}

void sprite16(int id, int x, int y, int image, bool miroir)
{
    oamSet(&oamMain, id + OAM_PETITS, x, y, 1, 0, SpriteSize_16x16, SpriteColorFormat_16Color,
           image < 12 ? SPRITE_GFX + image * 4 * 16 : (u16 *)((u8 *)SPRITE_GFX + OCTET_MASQUES + (image - 12) * 128), -1, false, false, miroir, false, false);
}
void sprite16_grand(int id, int cx, int cy, int image, int quarts)
{
    oamRotateScale(&oamMain, 0, -quarts * 8192, 128, 128);
    oamSet(&oamMain, id + OAM_PETITS, cx - 16, cy - 16, 1, 0, SpriteSize_16x16, SpriteColorFormat_16Color,
           (u16 *)((u8 *)SPRITE_GFX + OCTET_MASQUES + (image - 12) * 128), 0, true, false, false, false, false);
}
// Devant les personnages (v0.45 : le masque)
void sprite16_devant(int id, int x, int y, int image, bool miroir)
{
    oamSet(&oamMain, id + OAM_PETITS, x, y, 0, 0, SpriteSize_16x16, SpriteColorFormat_16Color,
           image < 12 ? SPRITE_GFX + image * 4 * 16 : (u16 *)((u8 *)SPRITE_GFX + OCTET_MASQUES + (image - 12) * 128), -1, false, false, miroir, false, false);
}


void sprite_cacher(int id)
{
    oam_cacher(id + OAM_PETITS);
}

void sprites_tout_cacher(void)
{
    for (int i = 0; i < 128; i++)
        oam_cacher(i);
    nb_dessins = 0;
}

static u16 *vram_emplacement(int e)
{
    return SPRITE_GFX + (TUILE_PERSOS_DEBUT + e * TUILES_PAR_PERSO) * 16;
}

// Couleur des yeux pendant un sort (palettes étendues, modifiées pendant le
// retour vertical pour ne rien voir clignoter)
static u16 yeux_voulus[PERSO_NB], yeux_actuels[PERSO_NB];
static u16 teinter(u16 c);

void perso_yeux(Personnage p, u16 couleur)
{
    if ((unsigned)p < PERSO_NB)
        yeux_voulus[p] = couleur ? (couleur & 0x7FFF) : 0;
}

static void appliquer_yeux(void)
{
    bool change = false;
    for (int e = 0; e < 16; e++)
        if (yeux_voulus[pal_qui[e]] != yeux_actuels[pal_qui[e]]) change = true;
    if (!change)
        return;
    vramSetBankF(VRAM_F_LCD);
    for (int e = 0; e < 16; e++) {
        Personnage p = pal_qui[e];
        if (yeux_voulus[p] == yeux_actuels[p]) continue;
        int i = gfx_personnages_yeux[p];
        if (i)
            VRAM_F_EXT_SPR_PALETTE[e][i] = yeux_voulus[p] ? yeux_voulus[p] : teinter(gfx_personnages_pal[p][i]);
        yeux_actuels[p] = yeux_voulus[p];
    }
    vramSetBankF(VRAM_F_SPRITE_EXT_PALETTE);
}

void bulle(int id, int x, int y, int image)
{
    oamSet(&oamMain, id + OAM_PETITS, x & 511, y & 255, 0, 1, SpriteSize_16x16,
           SpriteColorFormat_16Color, (u8 *)SPRITE_GFX + OCTET_BULLES + image * 128, -1,
           false, false, false, false, false);
}

// ---------------------------------------------------------------------------
// Lumière du lieu (jour, soir, nuit...) : les couleurs du décor et des personnages
// sont teintées ; les flammes, cristaux, runes et l'eau gardent leur éclat.
// ---------------------------------------------------------------------------
static int teinte[3] = { 256, 256, 256 };
static bool teinte_persos_a_faire;

static u16 teinter(u16 c)
{
    int r = (c & 31) * teinte[0] >> 8, g = ((c >> 5) & 31) * teinte[1] >> 8,
        b = ((c >> 10) & 31) * teinte[2] >> 8;
    if (r > 31) r = 31;
    if (g > 31) g = 31;
    if (b > 31) b = 31;
    return r | (g << 5) | (b << 10) | (c & 0x8000);
}

static bool couleur_animee(int i)
{
    for (int k = 0; k < gfx_decors_anim_nb; k++)
        if (gfx_decors_anim[k][0] == i)
            return true;
    return false;
}

void lumiere_lieu(int r, int g, int b)
{
    if (teinte[0] == r && teinte[1] == g && teinte[2] == b)
        return;
    teinte[0] = r;
    teinte[1] = g;
    teinte[2] = b;
    for (int i = 0; i < 256; i++)
        if (!couleur_animee(i))
            BG_PALETTE[i] = teinter(gfx_decors_pal[i]);
    for (int i = 0; i < 16; i++)
        SPRITE_PALETTE[i] = teinter(gfx_sprites16_pal[i]);
    teinte_persos_a_faire = true;     // appliqué au prochain retour vertical
}

static void teinter_persos(void)
{
    if (!teinte_persos_a_faire)
        return;
    teinte_persos_a_faire = false;
    vramSetBankF(VRAM_F_LCD);
    for (int p = 0; p < 16; p++)
        for (int i = 1; i < 256; i++)
            VRAM_F_EXT_SPR_PALETTE[p][i] = teinter(gfx_personnages_pal[pal_source(p)][i]);
    vramSetBankF(VRAM_F_SPRITE_EXT_PALETTE);
    for (int p = 0; p < PERSO_NB; p++)       // les yeux « de sort » seront réappliqués
        yeux_actuels[p] = 0xFFFF;
}

static void reserver_palette(Personnage p)
{
    pal_horloge++;
    if (pal_de[p] >= 0) { pal_age[pal_de[p]] = pal_horloge; return; }
    int vieux = 0;
    for (int e = 1; e < 16; e++) if (pal_age[e] < pal_age[vieux]) vieux = e;
    pal_de[pal_qui[vieux]] = -1;
    pal_qui[vieux] = p;
    pal_de[p] = vieux;
    pal_age[vieux] = pal_horloge;
    pal_a_charger[vieux] = true;
}

static void charger_palettes(void)             // pendant le retour vertical
{
    bool rien = true;
    for (int e = 0; e < 16; e++) rien &= !pal_a_charger[e];
    if (rien) return;
    vramSetBankF(VRAM_F_LCD);
    for (int e = 0; e < 16; e++) {
        if (!pal_a_charger[e]) continue;
        pal_a_charger[e] = false;
        for (int i = 1; i < 256; i++) VRAM_F_EXT_SPR_PALETTE[e][i] = teinter(gfx_personnages_pal[pal_qui[e]][i]);
        yeux_actuels[pal_qui[e]] = 0xFFFF;
    }
    vramSetBankF(VRAM_F_SPRITE_EXT_PALETTE);
}

// Torches qui vacillent, barrières qui ondulent, runes et cristaux qui pulsent
void decors_animer(int temps)
{
    if (temps % 3)
        return;
    for (int k = 0; k < gfx_decors_anim_nb; k++) {
        int i = gfx_decors_anim[k][0];
        u16 c = gfx_decors_pal[i];
        int f = 256;
        switch (gfx_decors_anim[k][1]) {
        case ANIM_FLAMME: {        // vacillement irrégulier, propre à chaque couleur
            u32 h = (u32)(temps / 3 + k * 7) * 2654435761u;
            f = 210 + ((h >> 24) % 70);
            break;
        }
        case ANIM_BARRIERE: {      // vague lumineuse qui parcourt les barreaux
            int t = (temps / 2 + k * 9) % 48;
            f = 190 + (t < 24 ? t : 48 - t) * 4;
            break;
        }
        case ANIM_RUNE: {
            int t = temps % 120;
            f = 200 + (t < 60 ? t : 120 - t);
            break;
        }
        case ANIM_CRISTAL: {
            int t = (temps + k * 11) % 90;
            f = 210 + (t < 45 ? t : 90 - t);
            break;
        }
        case ANIM_EAU: {           // reflets qui ondulent à la surface de l'eau
            int t = (temps / 3 + k * 13) % 40;
            f = 200 + (t < 20 ? t : 40 - t) * 3;
            break;
        }
        case ANIM_NUAGE: {         // la mer de nuages respire lentement
            int t = (temps / 4 + k * 17) % 120;
            f = 236 + (t < 60 ? t : 120 - t) / 3;
            break;
        }
        case ANIM_PALES: {         // ailes du moulin : la lumière tourne d'une aile à l'autre
            int phase = (temps / 6 + k) % 4;
            f = phase == 0 ? 272 : phase == 1 ? 236 : 196;
            break;
        }
        case ANIM_VENT: {          // traînées de vent qui filent
            int phase = (temps / 4 + k * 2) % 6;
            f = phase < 2 ? 280 : 180;
            break;
        }
        case ANIM_OMBRE: {         // l'ancre d'ombre palpite comme un cœur
            int t = temps % 70;
            f = t < 8 ? 300 - t * 6 : t < 16 ? 252 + (t - 8) * 4 : 210 + (t % 20);
            break;
        }
        }
        int r = (c & 31) * f >> 8, g = ((c >> 5) & 31) * f >> 8, b = ((c >> 10) & 31) * f >> 8;
        if (r > 31) r = 31;
        if (g > 31) g = 31;
        if (b > 31) b = 31;
        BG_PALETTE[i] = r | (g << 5) | (b << 10);
    }
}

void sprites_envoyer(void)
{
    teinter_persos();
    charger_palettes();
    appliquer_yeux();
    // Copie des images de personnages qui ont changé (pendant le retour vertical)
    for (int e = 0; e < PERSO_EMPLACEMENTS; e++) {
        if (!vram_a_copier[e])
            continue;
        const u8 *src = gfx_personnages_tiles
            + (vram_perso[e] * PERSO_IMAGES + vram_image[e]) * PERSO_OCTETS_IMAGE;
        dmaCopy(src, vram_emplacement(e), PERSO_OCTETS_IMAGE);
        vram_a_copier[e] = false;
    }
    oamUpdate(&oamMain);
}

void persos_debut(void)
{
    nb_dessins = 0;
}

static bool avec_ombre = true;
void persos_ombre(bool avec) { avec_ombre = avec; }

void perso_ajouter(int emplacement, Personnage p, int image, int pieds_x, int pieds_y,
                   bool miroir)
{
    if (nb_dessins >= PERSO_EMPLACEMENTS || emplacement >= PERSO_EMPLACEMENTS)
        return;
    Dessin *d = &dessins[nb_dessins++];
    d->emplacement = emplacement;
    d->perso = p;
    reserver_palette(p);
    d->image = image;
    d->x = pieds_x - 16; // le personnage est centré dans le sprite 32x64
    d->y = pieds_y - 63; // ses pieds sont sur la dernière ligne
    d->miroir = miroir;
    d->ombre_x = avec_ombre ? pieds_x - 8 : -64;
    d->ombre_y = pieds_y - 4;
    if (vram_perso[emplacement] != (int)p || vram_image[emplacement] != image) {
        vram_perso[emplacement] = p;
        vram_image[emplacement] = image;
        vram_a_copier[emplacement] = true;
    }
}

void perso_saut(int hauteur)
{
    if (nb_dessins > 0)
        dessins[nb_dessins - 1].y -= hauteur;
}

void persos_fin(void)
{
    // tri par position des pieds : le plus bas à l'écran est dessiné devant
    for (int i = 1; i < nb_dessins; i++) {
        Dessin d = dessins[i];
        int j = i - 1;
        while (j >= 0 && dessins[j].y < d.y) {
            dessins[j + 1] = dessins[j];
            j--;
        }
        dessins[j + 1] = d;
    }
    for (int i = 0; i < PERSO_EMPLACEMENTS; i++) {
        if (i >= nb_dessins) {
            oam_cacher(i);
            oam_cacher(OAM_OMBRES + i);
            continue;
        }
        Dessin *d = &dessins[i];
        // hors de l'écran : on cache (sinon le sprite réapparaîtrait de l'autre côté)
        if (d->x <= -32 || d->x >= 256 || d->y <= -64 || d->y >= 192) {
            oam_cacher(i);
            oam_cacher(OAM_OMBRES + i);
            continue;
        }
        oamSet(&oamMain, i, d->x & 511, d->y & 255, 1, pal_emplacement(d->perso), SpriteSize_32x64,
               SpriteColorFormat_256Color, vram_emplacement(d->emplacement), -1, false,
               false, d->miroir, false, false);
        oamSet(&oamMain, OAM_OMBRES + i, d->ombre_x & 511, d->ombre_y & 255, 1, 0,
               SpriteSize_16x8, SpriteColorFormat_16Color,
               SPRITE_GFX + TUILE_OMBRE * 16, -1, false, false, false, false, false);
        oamSetBlendMode(&oamMain, OAM_OMBRES + i, SpriteMode_Blended);
    }
}

int pose_animee(bool bouge, int temps, int phase, int vue)
{
    if (bouge)
        return POSE_MARCHE + (temps / 5) % 4;
    int t = temps + phase * 53;
    if (vue != VUE_DOS && t % 230 < 7)
        return POSE_CLIGNE;
    return ((temps + phase * 17) / 40) % 2 ? POSE_RESPIRE : POSE_IMMOBILE;
}
