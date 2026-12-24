#!/usr/bin/env python3
"""Décors (tuiles 16x16) — version « pixel art » détaillée (v0.10).

Chaque tuile est peinte uniquement avec des RAMPES de couleurs choisies à l'avance
(herbe, pavés, briques, bois, marbre, eau...). La palette totale reste donc sous les
256 couleurs que la DS permet pour ce calque, et chaque tuile peut être très détaillée.

Les rampes « animées » (flamme, barrière, rune, cristal, eau) ne servent qu'aux éléments
qui scintillent dans le jeu : leurs couleurs sont modifiées en direct par le jeu.

Produit graphismes/decors.png (bande de tuiles), decors.txt (noms T_...) et
decors_anim.txt (couleurs animées). La conversion 256 couleurs : outils/assets.py.
"""
import math
import os
import random
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))

# --------------------------------------------------------------------------
# Rampes de couleurs (du plus sombre au plus clair)
# --------------------------------------------------------------------------
R = {
    "herbe": [(24, 56, 36), (34, 78, 42), (46, 100, 48), (62, 124, 54), (80, 146, 60),
              (104, 168, 70), (136, 190, 90), (172, 212, 120)],
    "feuille": [(16, 40, 34), (22, 58, 42), (32, 80, 50), (46, 104, 56), (66, 130, 64),
                (96, 156, 78), (132, 184, 100)],
    "pave": [(52, 46, 54), (78, 72, 78), (104, 98, 100), (130, 124, 122), (154, 148, 142),
             (180, 174, 164), (206, 200, 186)],
    "mortier": [(22, 18, 28), (36, 32, 42), (58, 52, 62)],
    "brique": [(30, 26, 44), (44, 40, 62), (60, 54, 82), (78, 70, 102), (98, 90, 124),
               (122, 112, 148), (148, 138, 170)],
    "cellule": [(20, 18, 28), (30, 28, 40), (42, 40, 54), (56, 54, 70)],
    "bois": [(42, 24, 20), (64, 38, 28), (90, 56, 36), (118, 76, 46), (146, 98, 58),
             (176, 124, 76), (206, 156, 100)],
    "or": [(96, 64, 20), (146, 104, 30), (200, 152, 46), (236, 196, 84), (255, 236, 156)],
    "rouge": [(60, 14, 26), (96, 22, 38), (136, 32, 50), (172, 48, 62), (206, 76, 82),
              (234, 120, 116)],
    "bleu": [(24, 30, 66), (38, 52, 106), (58, 80, 150), (88, 116, 190), (130, 160, 220)],
    "creme": [(120, 100, 82), (156, 136, 110), (190, 172, 140), (216, 200, 168),
              (236, 224, 196), (250, 244, 224)],
    "marbre": [(126, 128, 146), (164, 166, 182), (198, 200, 212), (224, 226, 234),
               (244, 246, 250)],
    "ardoise": [(16, 34, 30), (26, 52, 44), (36, 70, 58), (50, 88, 72)],
    "fer": [(26, 26, 34), (48, 48, 60), (78, 80, 94), (116, 120, 134), (166, 170, 184)],
    "fleur_rose": [(176, 58, 108), (228, 106, 156), (255, 170, 204)],
    "fleur_jaune": [(196, 138, 24), (244, 200, 52), (255, 240, 140)],
    "fleur_bleue": [(56, 72, 176), (98, 128, 230), (170, 196, 255)],
    "fleur_blanche": [(196, 196, 214), (255, 255, 255)],
    "violet": [(36, 18, 52), (58, 30, 82), (86, 48, 118), (120, 72, 156), (160, 112, 196),
               (204, 168, 232)],
    "draps": [(150, 150, 176), (196, 196, 214), (232, 232, 242), (252, 252, 255)],
    "livre": [(92, 30, 40), (44, 66, 120), (40, 96, 60), (150, 110, 40), (110, 50, 120)],
    "noir": [(8, 6, 12), (14, 12, 20)],
    # v0.14 : Archipel de Brumevent
    "roche": [(48, 40, 50), (70, 58, 64), (96, 80, 82), (124, 106, 100), (154, 136, 120),
              (184, 168, 146)],
    "toit": [(26, 52, 74), (36, 74, 100), (50, 100, 130), (72, 132, 160), (110, 172, 194)],
    "toile": [(150, 132, 108), (190, 172, 142), (222, 208, 180), (244, 236, 214)],
    # v0.17 : Forêt de Cendrelune (nuit sans fin)
    "herbe_nuit": [(10, 20, 26), (14, 30, 34), (20, 42, 42), (28, 54, 50), (38, 68, 58),
                   (50, 82, 70), (66, 100, 86), (88, 120, 104)],
    "feuille_nuit": [(8, 14, 22), (12, 22, 30), (18, 32, 40), (26, 44, 50), (36, 58, 62),
                     (52, 76, 78), (70, 96, 96)],
    "cendre": [(40, 38, 44), (58, 54, 60), (78, 72, 78), (100, 92, 96), (124, 116, 116),
               (150, 140, 136)],
    # rampes animées (le jeu fait varier ces couleurs)
    "flamme": [(160, 50, 20), (226, 104, 30), (252, 168, 52), (255, 222, 120), (255, 250, 214)],
    "barriere": [(70, 40, 140), (104, 70, 196), (140, 100, 236), (180, 146, 255),
                 (214, 196, 255), (250, 240, 255)],
    "rune": [(40, 110, 140), (70, 160, 186), (120, 220, 232), (210, 252, 255)],
    "cristal": [(30, 80, 170), (50, 130, 220), (110, 190, 245), (180, 230, 255),
                (245, 255, 255)],
    "eau": [(30, 66, 130), (46, 100, 170), (72, 140, 206), (120, 186, 236), (200, 236, 255)],
    # v0.14 (animées) : ciel et nuages, pales de moulin, courants d'air, ombre de Nox
    "ciel": [(92, 148, 212), (120, 174, 230), (156, 202, 242), (198, 226, 250), (236, 246, 255)],
    "pales": [(176, 156, 126), (206, 190, 160), (234, 222, 196), (252, 246, 230)],
    "vent": [(168, 208, 240), (208, 234, 252), (248, 254, 255)],
    "ombre": [(14, 6, 24), (36, 12, 56), (64, 24, 98), (104, 48, 146), (156, 94, 200)],
    "marais": [(10, 24, 30), (16, 38, 44), (26, 56, 60), (44, 84, 80), (90, 140, 120)],
    "luciole": [(120, 160, 60), (180, 220, 90), (230, 255, 150), (255, 255, 220)],
    # v0.20 : Vallée des Sources
    "mousse": [(34, 60, 40), (52, 90, 52), (78, 124, 66), (112, 160, 84), (156, 196, 112)],
    "vase": [(56, 62, 58), (80, 88, 82), (104, 112, 104), (132, 140, 130), (170, 176, 166)],
    # v0.21 : Forges de Basalte
    "basalte": [(26, 26, 34), (44, 44, 56), (64, 64, 80), (90, 90, 108), (124, 124, 144)],
    # v0.22 : Plateau des Orages
    "gres": [(96, 50, 40), (136, 74, 54), (172, 104, 72), (204, 140, 98), (230, 180, 136)],
    "cuivre": [(70, 40, 24), (130, 74, 40), (186, 112, 60), (222, 156, 96), (120, 190, 160)],
    # v0.36 : chapitre 3, les Abysses de Corail
    "corail": [(90, 30, 50), (150, 50, 70), (210, 90, 100), (240, 140, 130), (255, 200, 180)],
    # v0.37 : chapitre 3, Glacebrume
    "neige": [(120, 140, 170), (170, 188, 214), (208, 222, 240), (234, 242, 250), (255, 255, 255)],
    "glace": [(40, 80, 130), (80, 140, 200), (140, 196, 232), (196, 228, 248), (228, 246, 255)],
    # v0.41 : chapitre 3, les Canyons Rouges
    # v0.43 : chapitre 3, la Geôle d'Obsidienne
    "obsidienne": [(18, 14, 32), (40, 34, 66), (66, 57, 102), (96, 85, 138), (138, 126, 180), (194, 184, 228)],
    "canyon": [(74, 24, 24), (122, 42, 34), (168, 66, 46), (204, 98, 62), (232, 140, 92), (248, 184, 136)],
}
ANIMEES = {"flamme": "flamme", "barriere": "barriere", "rune": "rune", "cristal": "cristal",
           "eau": "eau", "ciel": "nuage", "pales": "pales", "vent": "vent", "ombre": "ombre",
           "marais": "eau", "luciole": "cristal"}

NOMS = [
    "HERBE_1", "HERBE_2", "HERBE_3", "HERBE_FLEURS", "HERBE_OMBRE",
    "MUR_DESSUS", "MUR_FACE", "MUR_TORCHE",
    "SOL_1", "SOL_2", "SOL_FISSURE", "SOL_OMBRE",
    "INTER_OFF", "INTER_ON", "PORTE_FERMEE", "PORTE_OUVERTE",
    "BUISSON", "ARENE_1", "ARENE_2",
    # prison des âmes
    "VIDE", "BARRIERE", "BARRIERE_BRISEE", "SOL_CELLULE", "RUNE", "PILIER_HERBE",
    "PILIER_SOL", "TAPIS",
    # objets et secrets
    "COFFRE", "COFFRE_OUVERT", "CRISTAL", "PLAQUE", "ETAGERE", "CAISSE", "STATUE",
    "HORLOGE", "PORTE_CODE", "PORTE_SCELLEE",
    # v0.10 : variantes et détails
    "HERBE_4", "HERBE_FLEURS_2", "SOL_3", "MUR_FACE_2",
    "SOL_BORD_H", "SOL_BORD_B", "SOL_BORD_G", "SOL_BORD_D",
    "SOL_COIN_HG", "SOL_COIN_HD", "SOL_COIN_BG", "SOL_COIN_BD",
    "SOL_LUMIERE", "ARBRE_HAUT", "ARBRE_BAS", "BANC", "GRILLE",
    "FONTAINE_HG", "FONTAINE_HD", "FONTAINE_BG", "FONTAINE_BD",
    # École de Magie (thème « ecole »)
    "E_MUR_DESSUS", "E_MUR_FACE", "E_MUR_FENETRE", "E_MUR_TABLEAU", "E_MUR_APPLIQUE",
    "E_DALLE_1", "E_DALLE_2", "E_DALLE_OMBRE", "PARQUET_1", "PARQUET_2", "PARQUET_OMBRE",
    "MARBRE_1", "MARBRE_2", "MARBRE_OMBRE", "BUREAU", "E_ETAGERE", "E_TAPIS",
    "MUR_FENETRE",
    # v0.11 : maison d'Angel (thème « manoir ») et mobilier
    "ESCALIER", "LIT_HAUT", "LIT_BAS", "TABLE", "CANAPE", "ARMOIRE", "PIANO", "PLANTE",
    "BAIGNOIRE", "TONNEAU", "CHEMINEE", "MIROIR", "TABLEAU_PEINT",
    "M_MUR_DESSUS", "M_MUR_FACE", "M_MUR_FENETRE", "M_MUR_APPLIQUE", "M_TAPIS",
    # v0.14 : monde 1, l'Archipel de Brumevent (thème « brumevent »)
    "NUAGE_1", "NUAGE_2", "NUAGE_3", "FALAISE", "FALAISE_2", "PONT_H", "PONT_V", "PONT_LH", "PONT_LV", "PONT_LEVE",
    "MOULIN_HG", "MOULIN_HD", "MOULIN_BG", "MOULIN_BD",
    "MOULIN_T_HG", "MOULIN_T_HD", "MOULIN_T_BG", "MOULIN_T_BD",
    "PORTAIL_PIERRE", "PORTAIL_ACTIF", "COURANT", "TOIT", "TOIT_BAS", "MUR_BOIS",
    "MUR_BOIS_FENETRE", "ETAL", "PUITS", "ANCRE", "ANCRE_BRISEE", "B_SOL_1", "B_SOL_2",
    # v0.15 : intérieurs de Brumevent
    "B_MUR_DESSUS", "B_MUR_LANTERNE", "B_TAPIS", "B_FILET", "B_CERF_VOLANT", "B_FLOCON",
    "B_CHAPEAU",
    # v0.17 : monde 2, la Forêt de Cendrelune (thème « cendrelune »)
    "C_HERBE_1", "C_HERBE_2", "C_HERBE_3", "C_HERBE_FLEURS", "C_SOL_1", "C_SOL_2",
    "C_ARBRE_HAUT", "C_ARBRE_BAS", "C_BUISSON", "C_CHAMPI", "C_BRASERO", "C_BRASERO_ALLUME",
    "C_BRUME", "C_LANTERNE", "C_RONCES", "C_SOUCHE", "C_MARAIS", "C_NENUPHAR",
    # v0.19 : monde 3, la Cité des Reflets (thème « reflets »)
    "R_PAVE_1", "R_PAVE_2", "R_PAVE_OMBRE", "R_EAU_1", "R_EAU_2", "R_MUR_DESSUS", "R_MUR_FACE",
    "R_MUR_MIROIR", "R_MUR_FENETRE", "R_MAISON", "R_MAISON_FEN", "R_TOIT", "R_TOIT_BAS",
    "R_REVERBERE", "R_MIROIR_SL", "R_MIROIR_BS", "R_PRISME", "R_CIBLE", "R_CIBLE_ON",
    "R_RAYON_H", "R_RAYON_V", "R_RAYON_EAU_H", "R_RAYON_EAU_V", "R_VOILE", "R_OMBRE_PERDUE",
    # v0.20 : monde 4, la Vallée des Sources (thème « sources »)
    "S_CASCADE_1", "S_CASCADE_2", "S_EAU_GRISE", "S_SOURCE_TARIE", "S_SOURCE_VIVE", "S_ROCHER",
    "S_PLAQUE", "S_PLAQUE_ROCHER", "S_ROSEAUX", "S_MUR_FACE", "S_MUR_DESSUS", "S_SOL_1", "S_SOL_2",
    "S_TOIT", "S_TOIT_BAS", "S_CERF",
    # v0.21 : monde 5, les Forges de Basalte (thème « basalte »)
    "F_SOL_1", "F_SOL_2", "F_MUR_FACE", "F_MUR_DESSUS", "F_LAVE_1", "F_LAVE_2", "F_LAVE_FIGEE",
    "F_COULEE_1", "F_COULEE_2", "F_ROC_FELE", "F_MINERAI", "F_TOIT", "F_TOIT_BAS",
    # v0.22 : monde 6, le Plateau des Orages (thème « orages »)
    "O_SOL_1", "O_SOL_2", "O_MUR_FACE", "O_MUR_DESSUS", "O_NUAGES", "O_NUAGES_2", "O_DEFLECT_SL",
    "O_DEFLECT_BS", "O_PYLONE", "O_TOUR", "O_TOUR_ON", "O_ARC_H", "O_ARC_V", "O_SENTINELLE", "O_BLE",
    # v0.23 : monde 7, le Bastion des Remparts (thème « remparts »)
    "V_PAVE_1", "V_PAVE_2", "V_MUR_FACE", "V_MUR_DESSUS", "V_CRENEAU", "V_BORNE", "V_BORNE_ON", "V_HERSE",
    "V_BRECHE", "V_ETENDARD", "V_TOIT", "V_TOIT_BAS", "V_TENTE", "V_LIT_SOIN", "V_SOLDAT",
    "V_CHARRETTE", "V_BAC_FLEURS",
    # v0.23 : monde 8, les Ruines du Sablier (thème « sablier »)
    "A_DALLE_1", "A_DALLE_2", "A_SABLE_1", "A_SABLE_2", "A_MUR_FACE", "A_MUR_DESSUS", "A_MOUVANT_1",
    "A_MOUVANT_2", "A_SCEAU", "A_SABLIER", "A_SABLIER_ON", "A_COLONNE", "A_RIDEAU", "A_FIGE", "A_PALMIER",
    "A_JARRE", "A_OBELISQUE", "A_AUVENT",
    # v0.25 : le château de Nox (thème « chateau »)
    "N_DALLE_1", "N_DALLE_2", "N_MUR_FACE", "N_MUR_DESSUS", "N_VIDE_1", "N_VIDE_2", "N_PIQUES_HAUT",
    "N_PIQUES_BAS", "N_TORCHE", "N_STATUE", "N_BARRIERE", "N_ORBE", "N_TRONE", "N_CHANDELIER", "N_RIDEAU",
    "N_FORME", "N_FELURE",
    # v0.26 : les laboratoires d'Angel (thème « labo »)
    "Y_SOL_1", "Y_SOL_2", "Y_MUR_FACE", "Y_MUR_DESSUS", "Y_CUVE", "Y_MACHINE", "Y_FIOLES", "Y_EMETTEUR",
    "Y_RECEPTEUR", "Y_RECEPTEUR_ON", "Y_MIROIR_SL", "Y_MIROIR_BS", "Y_LASER_H", "Y_LASER_V", "Y_CRISTAL",
    "Y_PLANTE", "Y_VIDE",
    # v0.30 : mobilier et détails des laboratoires
    "Y_SOL_OMBRE", "Y_GRILLE", "Y_CABLES", "Y_MUR_TABLEAU", "Y_MUR_TUYAUX", "Y_MUR_ECRAN", "Y_MUR_HUBLOT",
    "Y_MUR_HORLOGE", "Y_PAILLASSE", "Y_BUREAU", "Y_LIVRES", "Y_CAISSES", "Y_BONBONNE", "Y_ARMOIRE",
    "Y_CONSOLE", "Y_LAMPE", "Y_TESLA", "Y_SABLIER", "Y_ENGRENAGES", "Y_TUYAU_SOL", "Y_TABOURET",
    # v0.31 : dimension 1, l'Archipel Suspendu (thème « archipel »)
    "K_HERBE_1", "K_HERBE_2", "K_HERBE_FLEURS", "K_FLEURS", "K_CHEMIN", "K_PONT_NUAGE", "K_PONT_NUAGE_V", "K_PONT_NUAGE_LH", "K_PONT_NUAGE_LV", "K_PONT_BOIS",
    "K_CIEL_1", "K_CIEL_2", "K_FALAISE", "K_ARBRE", "K_ARBUSTE", "K_ROCHER", "K_HUTTE", "K_MOULIN",
    "K_NID", "K_LANTERNE", "K_POTEAU", "K_SOCLE", "K_ETAL", "K_MUR_FACE", "K_MUR_DESSUS", "K_DALLE",
    "K_COURANT", "K_GIROUETTE",
    # v0.32 : dimension 2, la Forêt de Verre (thème « verre »)
    "J_SOL_1", "J_SOL_2", "J_SOL_FLEURS", "J_CHEMIN", "J_PASSAGE", "J_PASSAGE_V", "J_PASSAGE_LH", "J_PASSAGE_LV", "J_FOURRE_1", "J_FOURRE_2", "J_ARBRE",
    "J_ARBUSTE", "J_ROCHER", "J_CLOCHE", "J_HUTTE", "J_LANTERNE", "J_SOCLE", "J_ETAL", "J_RACINE",
    "J_EMETTEUR", "J_CIBLE", "J_CIBLE_ON", "J_MIROIR_SL", "J_MIROIR_BS", "J_RAYON_H", "J_RAYON_V",
    "J_FISSURE", "J_GRANDE_CLOCHE", "J_MUR_FACE", "J_MUR_DESSUS",
    # v0.33 : dimension 3, le Désert des Étoiles (thème « etoiles »)
    "X_SABLE_1", "X_SABLE_2", "X_SABLE_ETOILES", "X_CHEMIN", "X_PASSAGE", "X_PASSAGE_V", "X_PASSAGE_LH", "X_PASSAGE_LV", "X_ABIME_1", "X_ABIME_2", "X_BORD",
    "X_CACTUS", "X_ROCHER", "X_DUNE", "X_TENTE", "X_LANTERNE", "X_SOCLE", "X_ETAL", "X_OBELISQUE",
    "X_ASTROLABE", "X_TELESCOPE", "X_MUR_FACE", "X_MUR_DESSUS", "X_DALLE", "X_ETOILE_TOMBEE",
    "X_ETOILE", "X_SOCLE_VIDE", "X_SOCLE_ALLUME", "X_CARTE_CIEL",
    # v0.34 : dimension 4, le Pays Géant (thème « geant »)
    "G_BOIS_1", "G_BOIS_2", "G_TISSU", "G_CHEMIN", "G_PONT", "G_PONT_V", "G_PONT_LH", "G_PONT_LV", "G_VIDE_1", "G_VIDE_2", "G_BORD",
    "G_BOBINE", "G_DE_COUDRE", "G_BOUTON", "G_MAISON", "G_BOUGIE", "G_SOCLE", "G_ETAL", "G_CRAYON",
    "G_TASSE", "G_DE_JEU", "G_LIVRES", "G_MONTRE", "G_MUR_FACE", "G_MUR_DESSUS", "G_CARRELAGE",
    "G_SUCRE", "G_MARQUE", "G_MARQUE_PLEINE", "G_EPINGLE", "G_TOUCHE",
    # v0.35 : dimension 5, le Seuil Blanc (thème « seuil »)
    "U_SOL_1", "U_SOL_2", "U_SOL_FISSURE", "U_CHEMIN", "U_PONT", "U_PONT_V", "U_PONT_LH", "U_PONT_LV", "U_VIDE_1", "U_VIDE_2", "U_BORD",
    "U_COLONNE", "U_FRAGMENT", "U_ROCHER", "U_STELE", "U_LAMPE", "U_SOCLE", "U_MIROIR", "U_ARBRE",
    "U_PORTE", "U_VIOLET", "U_MUR_FACE", "U_MUR_DESSUS", "U_DALLE", "U_POUSSE", "U_MARQUE", "U_MARQUE_PLEINE",
    # v0.36 : chapitre 3, monde 1, les Abysses de Corail (thème « abysses »)
    "Q_SABLE_1", "Q_SABLE_2", "Q_SABLE_COQUILLES", "Q_CHEMIN", "Q_PONT", "Q_PONT_V", "Q_PONT_LH", "Q_PONT_LV", "Q_EAU_1", "Q_EAU_2", "Q_BORD",
    "Q_CORAIL", "Q_ALGUE", "Q_ROCHER", "Q_MAISON", "Q_MEDUSE", "Q_SOCLE", "Q_ETAL", "Q_EPAVE", "Q_BULLES",
    "Q_ANCRE", "Q_OURSIN", "Q_STATUE", "Q_VIOLET", "Q_MUR_FACE", "Q_MUR_DESSUS", "Q_DALLE", "Q_PERLE",
    "Q_MARQUE", "Q_MARQUE_PLEINE", "Q_CONQUE",
    # v0.37 : chapitre 3, monde 2, Glacebrume (thème « glace »)
    "W_NEIGE_1", "W_NEIGE_2", "W_NEIGE_TRACES", "W_CHEMIN", "W_PONT", "W_PONT_V", "W_PONT_LH", "W_PONT_LV",
    "W_EAU_1", "W_EAU_2", "W_BORD", "W_SAPIN", "W_SAPIN_PETIT", "W_ROCHER", "W_CHALET", "W_LANTERNE",
    "W_SOCLE", "W_ETAL", "W_TRAINEAU", "W_CAIRN", "W_GLACON", "W_BUISSON", "W_STATUE", "W_VIOLET",
    "W_TOTEM", "W_MUR_FACE", "W_MUR_DESSUS", "W_GLACE", "W_BLOC", "W_MARQUE", "W_MARQUE_PLEINE",
    # v0.38 : chapitre 3, monde 3, Rouages (thème « rouages »)
    "H_TOLE_1", "H_TOLE_2", "H_GRILLE", "H_RAIL", "H_PASSERELLE", "H_PASSERELLE_V", "H_PASSERELLE_LH",
    "H_PASSERELLE_LV", "H_FOSSE_1", "H_FOSSE_2", "H_BORD", "H_ENGRENAGE", "H_TUYAUX", "H_CAISSE_DECOR",
    "H_ATELIER", "H_LAMPADAIRE", "H_CHAUDIERE", "H_ETABLI", "H_AUTOMATE", "H_EVENT", "H_PENDULE",
    "H_RESSORT", "H_STATUE", "H_VIOLET", "H_CADRAN", "H_MUR_FACE", "H_MUR_DESSUS", "H_PARQUET",
    "H_CAISSE", "H_MARQUE", "H_MARQUE_PLEINE",
    # v0.39 : chapitre 3, monde 4, le Marais des Lucioles (thème « lucioles »)
    "L_MOUSSE_1", "L_MOUSSE_2", "L_VASE", "L_PLANCHES", "L_PONT", "L_PONT_V", "L_PONT_LH", "L_PONT_LV",
    "L_EAU_1", "L_EAU_2", "L_BORD", "L_SAULE", "L_ROSEAUX", "L_SOUCHE", "L_CABANE", "L_LANTERNE",
    "L_SOCLE", "L_ETAL", "L_BARQUE", "L_NENUPHAR", "L_CHAMPI", "L_LUCIOLES", "L_TOTEM", "L_VIOLET",
    "L_LANTERNE_PIERRE", "L_MUR_FACE", "L_MUR_DESSUS", "L_PLANCHER", "L_TRONC", "L_MARQUE", "L_MARQUE_PLEINE",
    # v0.40 : chapitre 3, monde 5, la Jungle des Titans (thème « jungle »)
    "I_HERBE_1", "I_HERBE_2", "I_FEUILLES", "I_DALLES", "I_PONT", "I_PONT_V", "I_PONT_LH", "I_PONT_LV",
    "I_EAU_1", "I_EAU_2", "I_BORD", "I_ARBRE", "I_FOUGERE", "I_ROCHER", "I_HUTTE", "I_TORCHE",
    "I_SOCLE", "I_ETAL", "I_TETE", "I_FLEUR", "I_COLONNE", "I_BUISSON", "I_STATUE", "I_VIOLET",
    "I_FRESQUE", "I_MUR_FACE", "I_MUR_DESSUS", "I_TEMPLE", "I_BLOC", "I_MARQUE", "I_MARQUE_PLEINE",
    # v0.41 : chapitre 3, monde 6, les Canyons Rouges (thème « canyon »)
    "D_SOL_1", "D_SOL_2", "D_CAILLOUX", "D_PISTE", "D_PONT", "D_PONT_V", "D_PONT_LH", "D_PONT_LV",
    "D_RAVIN_1", "D_RAVIN_2", "D_BORD", "D_CACTUS", "D_HERBES", "D_ROCHER", "D_TENTE", "D_FANION",
    "D_SOCLE", "D_ETAL", "D_CHARIOT", "D_CERF_VOLANT", "D_GIROUETTE", "D_OS", "D_TOTEM", "D_VIOLET",
    "D_CLOCHE", "D_MUR_FACE", "D_MUR_DESSUS", "D_DALLE", "D_VENT_N", "D_VENT_S", "D_VENT_E", "D_VENT_O",
    # v0.41 : le même décor, posé sur le sol des donjons du chapitre 3
    "Q_CORAIL_M",
    "Q_STATUE_M",
    "Q_MEDUSE_M",
    "W_GLACON_M",
    "W_STATUE_M",
    "W_LANTERNE_M",
    "H_ENGRENAGE_M",
    "H_PENDULE_M",
    "H_STATUE_M",
    "H_LAMPADAIRE_M",
    "L_CHAMPI_M",
    "L_TOTEM_M",
    "L_LANTERNE_M",
    "I_COLONNE_M",
    "I_STATUE_M",
    "I_TORCHE_M",
    "D_ROCHER_M",
    "D_FANION_M",
    "D_TOTEM_M",
    "D_CERF_VOLANT_M",
    "D_GIROUETTE_M",
    "D_SOCLE_M",
    "D_ETAL_M",
    "D_CHARIOT_M",
    "D_OS_M",
    # v0.43 : la Geôle d'Obsidienne (thème « geole »)
    "P_SOL_1", "P_SOL_2", "P_FISSURE", "P_ALLEE", "P_PONT", "P_PONT_V", "P_PONT_LH", "P_PONT_LV", "P_VIDE_1", "P_VIDE_2", "P_BORD", "P_COLONNE", "P_ECLATS", "P_BLOC_BRISE", "P_LANTERNE", "P_SOCLE", "P_SERRURE", "P_CHAINES", "P_CAGE", "P_FERS", "P_STATUE", "P_VIOLET", "P_STELE", "P_CELLULE", "P_OEIL", "P_REGARD", "P_MUR_FACE", "P_MUR_DESSUS", "P_DAMIER", "P_BLOC", "P_MARQUE", "P_MARQUE_PLEINE", "P_VENT_N", "P_VENT_S", "P_VENT_E", "P_VENT_O",
    # v0.42 : bords arrondis (RV : terre / vide, RC : chemin, RM : sol dallé / vide)
    "K_RV_HG", "K_RV_HD", "K_RV_BG", "K_RV_BD",
    "K_RC_HG", "K_RC_HD", "K_RC_BG", "K_RC_BD",
    "J_RV_HG", "J_RV_HD", "J_RV_BG", "J_RV_BD",
    "J_RC_HG", "J_RC_HD", "J_RC_BG", "J_RC_BD",
    "X_RV_HG", "X_RV_HD", "X_RV_BG", "X_RV_BD",
    "X_RC_HG", "X_RC_HD", "X_RC_BG", "X_RC_BD",
    "X_RM_HG", "X_RM_HD", "X_RM_BG", "X_RM_BD",
    "G_RV_HG", "G_RV_HD", "G_RV_BG", "G_RV_BD",
    "G_RC_HG", "G_RC_HD", "G_RC_BG", "G_RC_BD",
    "G_RM_HG", "G_RM_HD", "G_RM_BG", "G_RM_BD",
    "U_RV_HG", "U_RV_HD", "U_RV_BG", "U_RV_BD",
    "U_RC_HG", "U_RC_HD", "U_RC_BG", "U_RC_BD",
    "U_RM_HG", "U_RM_HD", "U_RM_BG", "U_RM_BD",
    "Q_RV_HG", "Q_RV_HD", "Q_RV_BG", "Q_RV_BD",
    "Q_RC_HG", "Q_RC_HD", "Q_RC_BG", "Q_RC_BD",
    "Q_RM_HG", "Q_RM_HD", "Q_RM_BG", "Q_RM_BD",
    "W_RV_HG", "W_RV_HD", "W_RV_BG", "W_RV_BD",
    "W_RC_HG", "W_RC_HD", "W_RC_BG", "W_RC_BD",
    "W_RM_HG", "W_RM_HD", "W_RM_BG", "W_RM_BD",
    "H_RV_HG", "H_RV_HD", "H_RV_BG", "H_RV_BD",
    "H_RC_HG", "H_RC_HD", "H_RC_BG", "H_RC_BD",
    "H_RM_HG", "H_RM_HD", "H_RM_BG", "H_RM_BD",
    "L_RV_HG", "L_RV_HD", "L_RV_BG", "L_RV_BD",
    "L_RC_HG", "L_RC_HD", "L_RC_BG", "L_RC_BD",
    "L_RM_HG", "L_RM_HD", "L_RM_BG", "L_RM_BD",
    "I_RV_HG", "I_RV_HD", "I_RV_BG", "I_RV_BD",
    "I_RC_HG", "I_RC_HD", "I_RC_BG", "I_RC_BD",
    "I_RM_HG", "I_RM_HD", "I_RM_BG", "I_RM_BD",
    "D_RV_HG", "D_RV_HD", "D_RV_BG", "D_RV_BD",
    "D_RC_HG", "D_RC_HD", "D_RC_BG", "D_RC_BD",
    "D_RM_HG", "D_RM_HD", "D_RM_BG", "D_RM_BD",
    "P_RV_HG", "P_RV_HD", "P_RV_BG", "P_RV_BD",
    "P_RC_HG", "P_RC_HD", "P_RC_BG", "P_RC_BD",
    "P_RM_HG", "P_RM_HD", "P_RM_BG", "P_RM_BD",
]


# --------------------------------------------------------------------------
# Tuile : grille 16x16 de (rampe, niveau) — None = rien
# --------------------------------------------------------------------------
class Tuile:
    def __init__(self):
        self.p = [[None] * 16 for _ in range(16)]

    def met(self, x, y, rampe, niveau):
        if 0 <= x < 16 and 0 <= y < 16:
            n = max(0, min(len(R[rampe]) - 1, niveau))
            self.p[y][x] = (rampe, n)

    def get(self, x, y):
        return self.p[y % 16][x % 16]

    def decaler(self, x, y, d):
        """Assombrit (d < 0) ou éclaircit (d > 0) le pixel en restant dans sa rampe."""
        v = self.p[y][x]
        if v:
            self.met(x, y, v[0], v[1] + d)

    def rect(self, x0, y0, x1, y1, rampe, niveau):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.met(x, y, rampe, niveau)

    def copie(self):
        t = Tuile()
        t.p = [l[:] for l in self.p]
        return t

    def image(self):
        img = Image.new("RGB", (16, 16), (0, 0, 0))
        for y in range(16):
            for x in range(16):
                v = self.p[y][x]
                if v:
                    img.putpixel((x, y), R[v[0]][v[1]])
        return img


def rnd(graine):
    return random.Random(graine * 7919 + 13)


# --------------------------------------------------------------------------
# Sols extérieurs
# --------------------------------------------------------------------------
def herbe(graine, fleurs=0, couleurs=("fleur_rose", "fleur_jaune", "fleur_blanche")):
    t = Tuile()
    g = rnd(graine)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "herbe", 3 + (1 if g.random() < 0.35 else 0))
    # touffes : brins sombres en « v » et pointes claires
    for _ in range(9):
        x, y = g.randrange(16), g.randrange(2, 16)
        t.met(x, y, "herbe", 2)
        t.met(x - 1, y - 1, "herbe", 2)
        t.met(x + 1, y - 1, "herbe", 2)
        t.met(x, y - 1, "herbe", 5)
        t.met(x, y - 2, "herbe", 6 if g.random() < 0.5 else 5)
    for _ in range(6):
        t.met(g.randrange(16), g.randrange(16), "herbe", 6)
    for _ in range(fleurs):
        x, y = g.randrange(2, 14), g.randrange(3, 14)
        c = couleurs[g.randrange(len(couleurs))]
        t.met(x, y + 1, "herbe", 1)
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            t.met(x + dx, y + dy, c, len(R[c]) - 2 if dy < 1 else 0)
        t.met(x, y, "fleur_jaune", 2 if c != "fleur_jaune" else 0)
        t.met(x + 1, y + 2, "herbe", 5)
    return t


def ombre_haut(t, hauteur=6):
    """Ombre portée d'un mur sur la case du dessous (bord tramé)."""
    for y in range(hauteur):
        for x in range(16):
            if y < hauteur - 2 or (x + y) % 2 == 0:
                t.decaler(x, y, -2 if y < hauteur - 3 else -1)
    return t


def paves(graine, fissure=False):
    """Pavés irréguliers : chaque pierre a son ton, un reflet en haut à gauche et
    une ombre en bas à droite ; joints de mortier sombres."""
    t = Tuile()
    g = rnd(graine)
    t.rect(0, 0, 15, 15, "mortier", 1)
    rangs = [(0, 5), (6, 10), (11, 15)]
    for i, (y0, y1) in enumerate(rangs):
        x = -g.randrange(0, 4) if i % 2 else 0
        while x < 16:
            w = g.randrange(4, 8)
            x0, x1 = x, min(x + w - 1, 15)
            base = g.choice((2, 3, 3, 4))
            for yy in range(y0, y1):
                for xx in range(max(0, x0), x1):
                    n = base
                    if yy == y0 or xx == max(0, x0):
                        n = base + 1
                    if yy == y1 - 1 or xx == x1 - 1:
                        n = base - 1
                    t.met(xx, yy, "pave", n)
            # grain de la pierre
            for _ in range(2):
                gx, gy = g.randrange(max(0, x0), max(max(0, x0) + 1, x1)), g.randrange(y0, y1)
                t.met(gx, gy, "pave", base - 1)
            x += w
    if fissure:
        x, y = 3, 2
        for _ in range(10):
            t.met(x, y, "mortier", 0)
            x += g.choice((0, 1, 1))
            y += 1
    return t


def bord_herbe(base, cotes, graine):
    """Pavés avec l'herbe qui déborde sur les côtés indiqués (h, b, g, d) :
    transition naturelle entre le chemin et la pelouse."""
    t = base.copie()
    g = rnd(graine)
    for cote in cotes:
        for i in range(16):
            prof = 3 + g.randrange(0, 3)
            for k in range(prof):
                x, y = {"h": (i, k), "b": (i, 15 - k), "g": (k, i), "d": (15 - k, i)}[cote]
                t.met(x, y, "herbe", 3 + (1 if (i + k) % 3 == 0 else 0) - (1 if k == prof - 1 else 0))
            # ombre de l'herbe sur la pierre
            x, y = {"h": (i, prof), "b": (i, 15 - prof), "g": (prof, i), "d": (15 - prof, i)}[cote]
            t.decaler(x, y, -1)
            # brins plus longs
            if g.random() < 0.3:
                x, y = {"h": (i, prof), "b": (i, 15 - prof), "g": (prof, i), "d": (15 - prof, i)}[cote]
                t.met(x, y, "herbe", 5)
    return t


def lumiere_sol(base):
    """Halo chaud d'une torche sur le sol (couleurs de flamme qui vacillent)."""
    t = base.copie()
    for y in range(0, 7):
        for x in range(16):
            d = abs(x - 7.5) * 0.9 + y * 1.5
            if d < 3.5 and (x + y) % 2 == 0:
                t.met(x, y, "flamme", 1)
            elif d < 6.5 and (x * 3 + y * 5) % 7 == 0:
                t.met(x, y, "flamme", 0)
    return t


# --------------------------------------------------------------------------
# Murs de la prison
# --------------------------------------------------------------------------
def mur_dessus(theme="prison"):
    t = Tuile()
    rampe = "brique" if theme == "prison" else "creme"
    base = 2 if theme == "prison" else 2
    t.rect(0, 0, 15, 15, rampe, base)
    for x in range(16):
        t.met(x, 0, rampe, base + 2)
        t.met(x, 1, rampe, base + 1)
        t.met(x, 14, rampe, base - 1)
        t.met(x, 15, "mortier", 0)
    g = rnd(3 if theme == "prison" else 4)
    for _ in range(10):
        t.met(g.randrange(16), g.randrange(2, 13), rampe, base + g.choice((-1, 1)))
    if theme == "ecole":   # moulure en bois sur le dessus des murs de l'école
        for x in range(16):
            t.met(x, 6, "bois", 4)
            t.met(x, 7, "bois", 3)
            t.met(x, 8, "bois", 2)
    return t


def mur_face(graine=1, theme="prison"):
    t = Tuile()
    g = rnd(graine)
    if theme == "ecole":
        # boiserie en bas, papier peint crème à motifs en haut, moulure
        t.rect(0, 0, 15, 15, "creme", 4)
        for y in range(0, 8):
            for x in range(16):
                if (x + y * 3) % 8 == 0 or (x - y * 3) % 8 == 0:
                    t.met(x, y, "creme", 3)
        for x in range(16):
            t.met(x, 8, "bois", 5)
            t.met(x, 9, "bois", 3)
        t.rect(0, 10, 15, 15, "bois", 3)
        for x in (1, 9):
            t.rect(x, 11, x + 5, 14, "bois", 2)
            for y in range(11, 15):
                t.met(x, y, "bois", 4)
            for xx in range(x, x + 6):
                t.met(xx, 11, "bois", 4)
        for x in range(16):
            t.met(x, 15, "bois", 1)
        return t
    t.rect(0, 0, 15, 15, "mortier", 1)
    for r, y0 in enumerate((0, 4, 8, 12)):
        dec = 0 if r % 2 == 0 else 4
        for b in range(-1, 3):
            x0 = b * 8 + dec
            base = g.choice((2, 3, 3, 4))
            for yy in range(y0, y0 + 3):
                for xx in range(max(0, x0), min(15, x0 + 6) + 1):
                    n = base
                    if yy == y0:
                        n = base + 1
                    if yy == y0 + 2:
                        n = base - 1
                    t.met(xx, yy, "brique", n)
            if g.random() < 0.4:
                t.met(max(0, x0) + g.randrange(0, 5), y0 + 1, "brique", base - 1)
    # pied du mur plus sombre, un peu de mousse
    for x in range(16):
        t.decaler(x, 14, -1)
        t.decaler(x, 15, -1)
        if g.random() < 0.25:
            t.met(x, 15, "feuille", 1)
    return t


def torche(fond):
    t = fond.copie()
    # éclat de lumière sur les briques autour
    for y in range(1, 12):
        for x in range(3, 13):
            if abs(x - 7.5) + abs(y - 5) < 5:
                t.decaler(x, y, 1)
    # support en fer
    t.rect(6, 9, 9, 10, "fer", 2)
    t.rect(7, 11, 8, 13, "fer", 1)
    t.met(6, 9, "fer", 3)
    t.rect(6, 7, 9, 8, "fer", 1)
    # flamme
    flamme = [(7, 2, 4), (8, 2, 3), (7, 3, 4), (8, 3, 4), (6, 4, 2), (7, 4, 3), (8, 4, 4),
              (9, 4, 2), (6, 5, 1), (7, 5, 2), (8, 5, 3), (9, 5, 1), (7, 6, 1), (8, 6, 2),
              (8, 1, 2), (6, 3, 1), (9, 3, 1)]
    for (x, y, n) in flamme:
        t.met(x, y, "flamme", n)
    return t


def fenetre(fond, theme="prison"):
    """Fenêtre : encadrement de bois, vitre bleutée avec croisillon et reflet."""
    t = fond.copie()
    x0, x1, y0, y1 = 3, 12, 1, 11
    t.rect(x0, y0, x1, y1, "bois", 2)
    t.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, "bleu", 3)
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            if y < y0 + 4:
                t.met(x, y, "bleu", 4)
    for x in range(x0 + 1, x1):
        t.met(x, 6, "bois", 3)
    for y in range(y0 + 1, y1):
        t.met(7, y, "bois", 3)
        t.met(8, y, "bois", 3)
    for k in range(3):    # reflet en diagonale
        t.met(x0 + 2 + k, y0 + 4 - k, "marbre", 4)
    t.rect(x0 - 1, y1 + 1, x1 + 1, y1 + 2, "creme" if theme == "ecole" else "pave", 4)
    return t


# --------------------------------------------------------------------------
# Objets
# --------------------------------------------------------------------------
def interrupteur(fond, allume):
    t = fond.copie()
    t.rect(3, 3, 12, 12, "pave", 1)
    t.rect(4, 4, 11, 11, "pave", 4 if not allume else 5)
    for x in range(4, 12):
        t.met(x, 4, "pave", 6)
        t.met(x, 11, "pave", 2)
    rampe, n = ("rune", 3) if allume else ("pave", 2)
    for (x, y) in ((7, 5), (8, 5), (6, 6), (9, 6), (6, 7), (9, 7), (6, 8), (9, 8), (7, 9), (8, 9),
                   (7, 7), (8, 8)):
        t.met(x, y, rampe, n)
    return t


def porte(ouverte, fond):
    t = fond.copie()
    # encadrement de pierre en arc
    for y in range(0, 16):
        for x in range(1, 15):
            if y >= 2 or 4 <= x <= 11:
                t.met(x, y, "pave", 2)
    if ouverte:
        t.rect(3, 2, 12, 15, "noir", 0)
        for y in range(10, 16):
            for x in range(4, 12):
                if (x + y) % 2:
                    t.met(x, y, "pave", 1)
        return t
    t.rect(3, 2, 12, 15, "bois", 3)
    for x in (5, 8, 11):
        for y in range(2, 16):
            t.met(x, y, "bois", 2)
    for x in range(3, 13):
        t.met(x, 2, "bois", 5)
        t.met(x, 5, "fer", 2)
        t.met(x, 12, "fer", 2)
    t.met(10, 9, "or", 3)
    t.met(10, 8, "or", 4)
    return t


def buisson(fond):
    t = fond.copie()
    for y in range(13, 16):
        for x in range(2, 14):
            t.decaler(x, y, -2)
    for y in range(1, 15):
        for x in range(1, 15):
            d = ((x - 7.5) / 7) ** 2 + ((y - 7.5) / 6.5) ** 2
            if d < 1:
                n = 3
                if y < 6:
                    n = 4
                if d > 0.7:
                    n = 2
                if y > 11:
                    n = 1
                t.met(x, y, "feuille", n)
    g = rnd(5)
    for _ in range(16):
        x, y = g.randrange(3, 13), g.randrange(3, 11)
        t.met(x, y, "feuille", 5 if y < 7 else 4)
        t.met(x + 1, y + 1, "feuille", 2)
    for (x, y) in ((5, 4), (6, 3), (10, 5)):
        t.met(x, y, "feuille", 6)
    return t


def arene(v):
    t = paves(40 + v)
    for y in range(16):
        for x in range(16):
            if (x // 8 + y // 8 + v) % 2:
                t.decaler(x, y, -1)
    return t


def vide():
    t = Tuile()
    t.rect(0, 0, 15, 15, "noir", 0)
    return t


def sol_cellule(graine=21):
    t = Tuile()
    g = rnd(graine)
    t.rect(0, 0, 15, 15, "cellule", 1)
    for y in range(0, 16, 8):
        for x in range(16):
            t.met(x, y, "cellule", 0)
    for x in (0, 8):
        for y in range(16):
            t.met(x, y, "cellule", 0)
    for _ in range(14):
        t.met(g.randrange(16), g.randrange(16), "cellule", g.choice((2, 2, 3)))
    return t


def barriere(brisee=False):
    t = sol_cellule(22)
    if brisee:
        g = rnd(9)
        for _ in range(10):
            t.met(g.randrange(16), g.randrange(16), "barriere", g.randrange(0, 3))
        return t
    for y in range(16):
        for x in range(16):
            if x % 4 == 1:
                t.met(x, y, "barriere", 3 + (1 if y % 6 < 2 else 0))
            elif x % 4 in (0, 2) and (y + x) % 3:
                t.met(x, y, "barriere", 1)
    for x in range(16):
        t.met(x, 0, "barriere", 4)
        t.met(x, 15, "barriere", 2)
    for (x, y) in ((5, 3), (13, 11), (9, 7)):
        t.met(x, y, "barriere", 5)
    return t


def rune():
    t = paves(31)
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if 5.5 < d < 7:
                t.met(x, y, "rune", 1)
            elif 3 < d < 3.8:
                t.met(x, y, "rune", 0)
    for (x, y) in ((7, 2), (8, 2), (2, 7), (2, 8), (13, 7), (13, 8), (7, 13), (8, 13),
                   (7, 7), (8, 8), (7, 8), (8, 7)):
        t.met(x, y, "rune", 3 if (x, y) in ((7, 7), (8, 8), (7, 8), (8, 7)) else 2)
    return t


def pilier(fond):
    t = fond.copie()
    for y in range(12, 16):
        for x in range(2, 15):
            t.decaler(x, y, -2)
    t.rect(3, 12, 12, 15, "pave", 2)
    t.rect(3, 12, 12, 12, "pave", 4)
    t.rect(4, 0, 11, 11, "pave", 4)
    for y in range(0, 12):
        t.met(4, y, "pave", 5)
        t.met(5, y, "pave", 6)
        t.met(7, y, "pave", 3)
        t.met(9, y, "pave", 3)
        t.met(10, y, "pave", 2)
        t.met(11, y, "pave", 1)
    t.rect(3, 0, 12, 1, "pave", 5)
    return t


def tapis(theme="prison"):
    t = Tuile()
    t.rect(0, 0, 15, 15, "rouge", 2)
    g = rnd(7)
    for _ in range(14):
        t.met(g.randrange(16), g.randrange(16), "rouge", 3)
    for y in range(16):
        t.met(0, y, "or", 2)
        t.met(1, y, "rouge", 1)
        t.met(14, y, "rouge", 1)
        t.met(15, y, "or", 2)
    for y in range(2, 16, 4):     # motif en losanges dorés
        for d in range(-1, 2):
            t.met(7 + d, y + abs(d) - 1, "or", 3 if d == 0 else 1)
            t.met(8 + d, y + abs(d) - 1, "or", 1)
    if theme == "ecole":
        for y in range(16):
            for x in range(2, 14):
                v = t.get(x, y)
                if v and v[0] == "rouge":
                    t.met(x, y, "bleu", v[1] + 1)
    return t


def coffre(ouvert, fond):
    t = fond.copie()
    for x in range(2, 15):
        t.decaler(x, 14, -2)
        t.decaler(x, 15, -1)
    t.rect(2, 6, 13, 13, "bois", 3)
    t.rect(2, 2 if not ouvert else 0, 13, 6 if not ouvert else 3, "bois", 4)
    for x in range(2, 14):
        t.met(x, 6 if not ouvert else 4, "or", 2)
        t.met(x, 13, "bois", 1)
        t.met(x, 2 if not ouvert else 0, "bois", 5)
    for y in range(2, 14):
        t.met(2, y, "or", 2)
        t.met(13, y, "or", 1)
    if ouvert:
        t.rect(4, 5, 11, 7, "noir", 1)
        t.met(7, 6, "or", 4)
        t.met(8, 5, "or", 3)
    else:
        t.rect(7, 6, 8, 8, "or", 3)
        t.met(7, 7, "noir", 0)
    return t


def cristal(fond):
    t = fond.copie()
    for x in range(4, 12):
        t.decaler(x, 14, -2)
    pts = []
    for y in range(1, 13):
        larg = min(y, 12 - y) * 0.7
        for x in range(16):
            if abs(x - 7.5) <= larg:
                n = 2
                if x < 7.5:
                    n = 3
                if abs(x - 7.5) > larg - 1:
                    n = 1
                if y < 4 and x < 8:
                    n = 4
                t.met(x, y, "cristal", n)
    t.met(6, 3, "cristal", 4)
    t.met(6, 4, "cristal", 4)
    return t


def plaque(fond):
    t = fond.copie()
    t.rect(3, 4, 12, 10, "or", 1)
    t.rect(4, 5, 11, 9, "or", 2)
    for x in range(5, 11):
        t.met(x, 6, "or", 0 if x % 2 else 3)
        t.met(x, 8, "or", 0 if x % 3 else 3)
    t.met(4, 5, "or", 4)
    return t


def etagere(theme="prison"):
    t = Tuile()
    bois = "bois"
    t.rect(0, 0, 15, 15, bois, 1)
    t.rect(1, 1, 14, 14, bois, 0)
    g = rnd(11 if theme == "prison" else 12)
    for y0 in (1, 8):
        x = 1
        while x < 14:
            w = g.choice((1, 1, 2))
            h = g.choice((5, 6, 6))
            c = g.randrange(5)
            for xx in range(x, min(14, x + w)):
                for yy in range(y0 + 6 - h, y0 + 6):
                    t.met(xx, yy, "livre", c)
                t.met(xx, y0 + 7 - h, "or", 2 if g.random() < 0.4 else 1)
            x += w
        for xx in range(0, 16):
            t.met(xx, y0 + 6, bois, 4)
    return t


def caisse(fond):
    t = fond.copie()
    for x in range(1, 15):
        t.decaler(x, 15, -2)
    t.rect(1, 1, 14, 14, "bois", 3)
    for y in (1, 5, 10, 14):
        for x in range(1, 15):
            t.met(x, y, "bois", 2)
    for i in range(1, 15):
        t.met(i, i, "bois", 4)
        t.met(i, 15 - i, "bois", 2)
    for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)):
        t.met(x, y, "fer", 3)
    return t


def statue(fond):
    t = fond.copie()
    for x in range(2, 14):
        t.decaler(x, 15, -2)
    t.rect(3, 11, 12, 15, "pave", 2)
    t.rect(3, 11, 12, 11, "pave", 4)
    t.rect(5, 5, 10, 10, "marbre", 2)
    for y in range(1, 6):
        for x in range(5, 11):
            if (x - 7.5) ** 2 + (y - 3) ** 2 < 7:
                t.met(x, y, "marbre", 3 if x < 8 else 1)
    for y in range(5, 11):
        t.met(5, y, "marbre", 3)
        t.met(10, y, "marbre", 0)
    return t


def horloge(fond):
    t = fond.copie()
    for y in range(1, 15):
        for x in range(1, 15):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d < 6.6:
                t.met(x, y, "or", 1 if d > 5.6 else 0)
            if d < 5.6:
                t.met(x, y, "creme", 5 if d < 4.6 else 4)
    for k in range(12):
        import math
        a = k * math.pi / 6
        t.met(int(round(7.5 + 4.4 * math.cos(a))), int(round(7.5 + 4.4 * math.sin(a))), "noir", 1)
    t.met(7, 5, "noir", 0); t.met(7, 6, "noir", 0); t.met(7, 7, "noir", 0)
    t.met(8, 7, "noir", 0); t.met(9, 7, "noir", 0)
    t.met(8, 8, "rouge", 3)
    return t


def porte_code(fond):
    t = porte(False, fond)
    t.rect(10, 6, 13, 11, "fer", 1)
    for (x, y) in ((11, 7), (12, 7), (11, 9), (12, 9)):
        t.met(x, y, "fer", 3)
    t.met(11, 10, "rune", 2)
    return t


def porte_scellee(fond):
    t = porte(False, fond)
    for y in range(3, 15):
        for x in range(4, 12):
            d = ((x - 7.5) ** 2 + (y - 8.5) ** 2) ** 0.5
            if 3.2 < d < 4.2:
                t.met(x, y, "rune", 2)
    t.met(7, 8, "rune", 3)
    t.met(8, 9, "rune", 3)
    return t


def arbre_haut(fond):
    """Haut d'un arbre (feuillage). Infranchissable."""
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 7.6) ** 2 + ((y - 10) / 9.5) ** 2
            if d < 1:
                n = 3
                if d > 0.75:
                    n = 2
                if y < 7 and x < 9:
                    n = 4
                t.met(x, y, "feuille", n)
    g = rnd(17)
    for _ in range(22):
        x, y = g.randrange(2, 14), g.randrange(3, 16)
        t.met(x, y, "feuille", 5 if y < 9 else 3)
        t.met(x + 1, y + 1, "feuille", 1)
    for (x, y) in ((5, 4), (6, 3), (4, 6), (8, 5)):
        t.met(x, y, "feuille", 6)
    return t


def arbre_bas(fond):
    """Bas d'un arbre : fin du feuillage, tronc et ombre au sol."""
    t = fond.copie()
    for y in range(11, 16):
        for x in range(1, 15):
            if ((x - 7.5) / 7) ** 2 + ((y - 13) / 2.6) ** 2 < 1:
                t.decaler(x, y, -2)
    t.rect(6, 6, 9, 13, "bois", 2)
    for y in range(6, 14):
        t.met(6, y, "bois", 3)
        t.met(9, y, "bois", 1)
    t.met(5, 13, "bois", 1); t.met(10, 13, "bois", 1)
    for y in range(0, 8):
        for x in range(16):
            d = ((x - 7.5) / 7.6) ** 2 + ((y + 6) / 9.5) ** 2
            if d < 1:
                n = 2 if d < 0.8 else 1
                t.met(x, y, "feuille", n)
    g = rnd(18)
    for _ in range(8):
        x, y = g.randrange(2, 14), g.randrange(0, 5)
        t.met(x, y, "feuille", 3)
    return t


def banc(fond):
    t = fond.copie()
    for x in range(1, 15):
        t.decaler(x, 13, -2)
        t.decaler(x, 14, -1)
    for y in (5, 8, 11):
        for x in range(1, 15):
            t.met(x, y, "bois", 4)
            t.met(x, y + 1, "bois", 2)
    for x in (2, 13):
        for y in range(4, 14):
            t.met(x, y, "fer", 1)
    return t


def grille(fond):
    t = fond.copie()
    for x in range(1, 16, 3):
        for y in range(1, 16):
            t.met(x, y, "fer", 1)
            t.met(x + 1, y, "fer", 3 if y % 5 else 2)
        t.met(x, 0, "fer", 3)
        t.met(x + 1, 0, "fer", 4)
    for x in range(16):
        t.met(x, 4, "fer", 2)
        t.met(x, 12, "fer", 2)
    return t


def fontaine(quart, fond):
    """Fontaine 2x2 : vasque de pierre, eau qui scintille, jet au centre."""
    t = fond.copie()
    ox = 0 if quart in ("HG", "BG") else 16
    oy = 0 if quart in ("HG", "HD") else 16
    for y in range(16):
        for x in range(16):
            gx, gy = x + ox, y + oy
            d = ((gx - 15.5) ** 2 + (gy - 15.5) ** 2) ** 0.5
            if d < 15:
                if d > 12.5:
                    t.met(x, y, "pave", 5 if gy < 16 else 3)
                elif d > 11.5:
                    t.met(x, y, "pave", 2)
                else:
                    n = 2
                    if (gx + gy * 2) % 7 == 0:
                        n = 3
                    if (gx * 3 + gy) % 11 == 0:
                        n = 4
                    t.met(x, y, "eau", n if gy > 8 else n - 1)
            if d < 4:
                t.met(x, y, "pave", 4 if d > 2.5 else 5)
            if d < 1.6:
                t.met(x, y, "eau", 4)
    return t


def bureau(fond):
    """Bureau d'élève vu de dessus, avec un livre ouvert et un encrier."""
    t = fond.copie()
    for x in range(1, 15):
        t.decaler(x, 14, -2)
        t.decaler(x, 15, -1)
    t.rect(1, 2, 14, 12, "bois", 4)
    for x in range(1, 15):
        t.met(x, 2, "bois", 5)
        t.met(x, 12, "bois", 2)
        t.met(x, 13, "bois", 1)
    for y in range(3, 12):
        t.met(1, y, "bois", 3)
        t.met(14, y, "bois", 2)
    t.rect(3, 4, 9, 9, "creme", 5)
    t.rect(6, 4, 6, 9, "creme", 3)
    for y in (5, 7):
        for x in (4, 5, 7, 8):
            t.met(x, y, "creme", 2)
    t.rect(11, 5, 12, 6, "noir", 1)
    t.met(12, 4, "creme", 5)
    t.met(12, 3, "creme", 5)
    return t


def tableau(fond):
    t = fond.copie()
    t.rect(1, 1, 14, 11, "bois", 3)
    t.rect(2, 2, 13, 10, "ardoise", 1)
    g = rnd(23)
    for _ in range(10):         # écritures à la craie
        x, y = g.randrange(3, 11), g.randrange(3, 9)
        for k in range(g.randrange(2, 4)):
            t.met(x + k, y, "marbre", 3)
    for y in range(2, 11):
        t.met(2, y, "ardoise", 2)
    t.rect(1, 12, 14, 12, "bois", 4)
    t.met(4, 12, "marbre", 4)
    t.met(9, 12, "marbre", 4)
    return t


def applique(fond):
    t = fond.copie()
    for y in range(1, 10):
        for x in range(4, 12):
            if abs(x - 7.5) + abs(y - 4) < 5:
                t.decaler(x, y, 1)
    t.rect(6, 7, 9, 8, "or", 2)
    t.met(7, 9, "or", 1); t.met(8, 9, "or", 1)
    for (x, y, n) in ((7, 3, 4), (8, 3, 3), (7, 4, 3), (8, 4, 4), (7, 5, 2), (8, 5, 2),
                      (7, 2, 2), (8, 6, 1), (7, 6, 1)):
        t.met(x, y, "flamme", n)
    return t


def dalle_ecole(graine):
    t = Tuile()
    g = rnd(graine)
    t.rect(0, 0, 15, 15, "creme", 3)
    for k in range(2):
        for x in range(16):
            t.met(x, k * 8, "creme", 1)
        for y in range(16):
            t.met(k * 8, y, "creme", 1)
    for qx in (0, 8):
        for qy in (0, 8):
            for x in range(qx + 1, qx + 8):
                t.met(x, qy + 1, "creme", 4)
            n = g.choice((3, 3, 4))
            for y in range(qy + 2, qy + 8):
                for x in range(qx + 1, qx + 8):
                    if (x + y) % 5 == 0:
                        t.met(x, y, "creme", n - 1)
    return t


def parquet(graine):
    """Parquet à lames longues : tons proches, joints discrets, veines du bois."""
    t = Tuile()
    g = rnd(graine)
    for r in range(4):
        y0 = r * 4
        coupe = (r * 7 + graine * 3) % 16
        bases = [g.choice((4, 4, 5)), g.choice((4, 5, 5))]
        for y in range(y0, y0 + 4):
            for x in range(16):
                n = bases[0 if x < coupe else 1]
                if y == y0 + 3:
                    n -= 1                     # léger joint entre deux rangées
                t.met(x, y, "bois", n)
        for y in range(y0, y0 + 3):
            t.met(coupe, y, "bois", 3)         # bout de lame
        for _ in range(2):                     # veines
            x, y = g.randrange(16), y0 + 1 + g.randrange(2)
            for k in range(4):
                t.met(x + k, y, "bois", bases[0] - 1 if (x + k) < coupe else bases[1] - 1)
        t.met(g.randrange(16), y0, "bois", 6)  # reflet du vernis
    return t


def marbre(graine):
    t = Tuile()
    g = rnd(graine)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "marbre", 3 if (x // 8 + y // 8 + graine) % 2 else 2)
    for x in range(16):
        t.met(x, 0, "marbre", 0)
        t.met(x, 8, "marbre", 0)
    for y in range(16):
        t.met(0, y, "marbre", 1)
        t.met(8, y, "marbre", 1)
    x, y = g.randrange(2, 6), 1
    for _ in range(12):         # veine
        t.met(x, y, "marbre", 1)
        x += g.choice((0, 1, 1))
        y += 1
        if x > 15 or y > 15:
            break
    t.met(3, 2, "marbre", 4); t.met(11, 10, "marbre", 4)
    return t


# --------------------------------------------------------------------------
# Maison d'Angel : style royal (lie-de-vin, or, violet, boiseries sombres)
# --------------------------------------------------------------------------
def m_mur_face():
    """Papier peint lie-de-vin à motifs dorés, boiserie sombre en bas."""
    t = Tuile()
    t.rect(0, 0, 15, 15, "rouge", 1)
    for y in range(0, 9):
        for x in range(16):
            if ((x + 2) % 8 in (0,) and y % 8 in (2, 3, 4)) or ((x + 2) % 8 in (7, 1) and y % 8 == 3):
                t.met(x, y, "or", 1)
            elif (x + y) % 2 == 0 and y % 8 in (0, 6):
                t.met(x, y, "rouge", 2)
    for x in range(16):
        t.met(x, 9, "or", 2)
        t.met(x, 10, "bois", 1)
    t.rect(0, 11, 15, 15, "bois", 1)
    for x in (1, 9):
        for y in range(12, 15):
            t.met(x, y, "bois", 2)
            t.met(x + 5, y, "bois", 0)
        for xx in range(x, x + 6):
            t.met(xx, 12, "bois", 2)
    for x in range(16):
        t.met(x, 15, "bois", 0)
    return t


def m_mur_dessus():
    t = mur_dessus("ecole")
    for y in range(16):
        for x in range(16):
            v = t.get(x, y)
            if v and v[0] == "creme":
                t.met(x, y, "violet", 1 + (v[1] > 2))
    for x in range(16):
        t.met(x, 7, "or", 2)
    return t


def m_fenetre():
    """Fenêtre à hauts rideaux violets retenus par des embrasses dorées."""
    t = fenetre(m_mur_face(), "manoir")
    for y in range(0, 12):
        for x in (1, 2, 3, 12, 13, 14):
            t.met(x, y, "violet", 3 if x in (2, 13) else 2)
    for x in (1, 2, 3, 12, 13, 14):
        t.met(x, 0, "or", 2)
    t.met(3, 7, "or", 3)
    t.met(12, 7, "or", 3)
    return t


def m_tapis():
    t = Tuile()
    t.rect(0, 0, 15, 15, "violet", 2)
    for y in range(16):
        t.met(0, y, "or", 2); t.met(15, y, "or", 2)
        t.met(1, y, "violet", 1); t.met(14, y, "violet", 1)
    for y in (3, 11):
        for d in range(-2, 3):
            t.met(7 + d, y + abs(d) - 2, "or", 3 if d == 0 else 1)
            t.met(8 - d, y - abs(d) + 2, "or", 1)
    t.met(7, 7, "rouge", 4); t.met(8, 8, "rouge", 4)
    return t


def escalier(fond_rampe="bois"):
    t = Tuile()
    for k in range(4):
        y0 = k * 4
        for y in range(y0, y0 + 4):
            for x in range(16):
                n = 5 - k if y == y0 else (4 - k if y < y0 + 3 else 1)
                t.met(x, y, fond_rampe, max(1, n))
    for y in range(16):        # rampes dorées sur les côtés
        t.met(0, y, "or", 1); t.met(15, y, "or", 1)
    for y in range(16):
        t.met(4, y, "violet", 2); t.met(11, y, "violet", 2)
        for x in range(5, 11):
            v = t.get(x, y)
            t.met(x, y, "violet", 3 if v[1] >= 4 else 2)
    return t


def lit(partie, fond):
    t = fond.copie()
    if partie == "haut":
        t.rect(1, 1, 14, 15, "bois", 2)
        t.rect(1, 1, 14, 3, "bois", 4)
        t.rect(2, 4, 13, 15, "draps", 2)
        t.rect(3, 5, 7, 9, "draps", 3)
        t.rect(8, 5, 12, 9, "draps", 3)
        for x in range(3, 13):
            t.met(x, 9, "draps", 1)
        t.rect(2, 12, 13, 15, "violet", 3)
        for x in range(2, 14):
            t.met(x, 12, "or", 2)
    else:
        t.rect(1, 0, 14, 13, "bois", 2)
        t.rect(2, 0, 13, 11, "violet", 3)
        for y in range(0, 12):
            t.met(2, y, "violet", 2); t.met(13, y, "violet", 2)
        for x in range(2, 14):
            t.met(x, 11, "or", 2)
            t.decaler(x, 14, -2)
        t.rect(1, 12, 14, 13, "bois", 3)
    return t


def table(fond):
    t = fond.copie()
    for x in range(0, 16):
        t.decaler(x, 14, -2)
    t.rect(0, 2, 15, 12, "bois", 3)
    for x in range(16):
        t.met(x, 2, "bois", 5); t.met(x, 12, "bois", 1)
    t.rect(0, 5, 15, 9, "draps", 3)          # chemin de table
    for x in range(16):
        t.met(x, 5, "or", 2); t.met(x, 9, "or", 2)
    t.met(6, 7, "or", 3); t.met(7, 6, "flamme", 3); t.met(7, 7, "or", 2)   # chandelier
    return t


def canape(fond):
    t = fond.copie()
    for x in range(1, 15):
        t.decaler(x, 14, -2)
    t.rect(1, 3, 14, 13, "violet", 2)
    t.rect(1, 3, 14, 6, "violet", 3)
    t.rect(1, 3, 2, 13, "violet", 1); t.rect(13, 3, 14, 13, "violet", 1)
    for x in (5, 9):
        for y in range(7, 13):
            t.met(x, y, "violet", 1)
    for x in range(1, 15):
        t.met(x, 3, "or", 2)
    return t


def armoire():
    t = Tuile()
    t.rect(0, 0, 15, 15, "bois", 2)
    t.rect(1, 1, 7, 14, "bois", 3); t.rect(8, 1, 14, 14, "bois", 3)
    for y in range(1, 15):
        t.met(1, y, "bois", 4); t.met(8, y, "bois", 4)
    for x in range(0, 16):
        t.met(x, 0, "bois", 5); t.met(x, 15, "bois", 0)
    t.met(6, 8, "or", 3); t.met(9, 8, "or", 3)
    t.rect(3, 3, 5, 6, "bois", 2); t.rect(10, 3, 12, 6, "bois", 2)
    return t


def piano(fond):
    t = fond.copie()
    for x in range(0, 16):
        t.decaler(x, 15, -2)
    t.rect(0, 1, 15, 14, "noir", 1)
    for x in range(0, 16):
        t.met(x, 1, "fer", 2)
    t.rect(1, 9, 14, 12, "draps", 3)
    for x in range(2, 14, 2):
        t.met(x, 9, "noir", 0); t.met(x, 10, "noir", 0)
    t.met(4, 4, "or", 3); t.met(11, 4, "or", 3)
    return t


def plante(fond):
    t = fond.copie()
    for x in range(4, 12):
        t.decaler(x, 15, -2)
    t.rect(5, 10, 10, 15, "rouge", 2)
    for y in range(10, 16):
        t.met(5, y, "rouge", 3)
    for (x, y, n) in ((7, 2, 4), (8, 1, 5), (5, 4, 3), (10, 4, 3), (4, 6, 2), (11, 6, 2), (6, 5, 4),
                      (9, 5, 4), (7, 6, 3), (8, 7, 3), (6, 8, 2), (9, 8, 2), (7, 4, 5), (8, 3, 4),
                      (5, 7, 3), (10, 7, 3), (7, 9, 2), (8, 9, 2)):
        t.met(x, y, "feuille", n)
    return t


def baignoire(fond):
    t = fond.copie()
    t.rect(1, 2, 14, 14, "marbre", 3)
    t.rect(3, 4, 12, 12, "eau", 2)
    for x in range(3, 13):
        t.met(x, 4, "eau", 3)
    t.met(12, 3, "or", 3); t.met(13, 3, "or", 2)
    return t


def tonneau(fond):
    t = fond.copie()
    for x in range(2, 14):
        t.decaler(x, 15, -2)
    for y in range(1, 15):
        for x in range(2, 14):
            d = abs(x - 7.5)
            t.met(x, y, "bois", 3 if d < 3 else 2)
    for y in (3, 11):
        for x in range(2, 14):
            t.met(x, y, "fer", 2)
    for x in (5, 10):
        for y in range(1, 15):
            t.met(x, y, "bois", 1)
    return t


def cheminee():
    t = m_mur_face()
    t.rect(2, 2, 13, 15, "pave", 4)
    t.rect(4, 6, 11, 15, "noir", 0)
    for x in range(2, 14):
        t.met(x, 2, "pave", 6); t.met(x, 5, "pave", 3)
    for (x, y, n) in ((6, 12, 2), (7, 11, 3), (8, 11, 4), (9, 12, 2), (7, 12, 4), (8, 13, 3),
                      (6, 13, 1), (9, 13, 1), (7, 10, 2), (8, 9, 1), (5, 14, 0), (10, 14, 0)):
        t.met(x, y, "flamme", n)
    t.rect(5, 14, 10, 15, "bois", 1)
    return t


def miroir():
    t = m_mur_face()
    for y in range(1, 13):
        for x in range(3, 13):
            if ((x - 7.5) / 5) ** 2 + ((y - 6.5) / 6) ** 2 < 1:
                t.met(x, y, "or", 2)
            if ((x - 7.5) / 4) ** 2 + ((y - 6.5) / 5) ** 2 < 1:
                t.met(x, y, "marbre", 3 if x < 7 else 2)
    t.met(5, 4, "marbre", 4); t.met(6, 3, "marbre", 4)
    return t


def tableau_peint():
    t = m_mur_face()
    t.rect(2, 1, 13, 9, "or", 2)
    t.rect(3, 2, 12, 8, "bleu", 3)
    for y in range(6, 9):
        for x in range(3, 13):
            t.met(x, y, "feuille", 3 if (x + y) % 3 else 2)
    t.met(9, 3, "fleur_jaune", 2)
    for x in range(2, 14):
        t.met(x, 9, "or", 1)
    return t


def m_applique():
    t = m_mur_face()
    for y in range(1, 9):
        for x in range(4, 12):
            if abs(x - 7.5) + abs(y - 4) < 5:
                t.decaler(x, y, 1)
    t.rect(6, 7, 9, 8, "or", 2)
    for (x, y, n) in ((7, 3, 4), (8, 3, 3), (7, 4, 3), (8, 4, 4), (7, 5, 2), (8, 5, 2), (7, 2, 2)):
        t.met(x, y, "flamme", n)
    return t


# --------------------------------------------------------------------------
# v0.14 : l'Archipel de Brumevent — îles flottantes dans une mer de nuages
# --------------------------------------------------------------------------
def nuage(graine):
    """Mer de nuages : ciel bleu, gros nuages moutonneux (couleurs animées)."""
    t = Tuile()
    g = rnd(graine)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "ciel", 1 if (x + y * 3 + graine) % 9 else 0)
    for _ in range(3):
        cx, cy, r = g.uniform(0, 16), g.uniform(2, 14), g.uniform(3, 5.5)
        for y in range(16):
            for x in range(16):
                for ox in (-16, 0, 16):          # nuages qui se raccordent d'une case à l'autre
                    d = ((x - cx - ox) / r) ** 2 + ((y - cy) / (r * 0.6)) ** 2
                    if d < 1:
                        n = 4 if (y < cy - r * 0.2) else 3
                        if d > 0.75:
                            n = 2
                        t.met(x, y, "ciel", n)
    return t


def falaise(graine):
    """Dessous d'une île flottante : roche qui pend au-dessus du vide."""
    t = nuage(graine + 40)
    g = rnd(graine)
    bas = [int(10 + 4 * abs(((x - 7.5) / 8.0)) * -1 + g.uniform(-1.5, 1.5) + 4) for x in range(16)]
    for x in range(16):
        h = max(5, min(15, bas[x]))
        for y in range(0, h):
            n = 3 if y < 3 else 2 if y < h - 3 else 1
            if (x * 5 + y * 3 + graine) % 7 == 0:
                n -= 1
            t.met(x, y, "roche", n)
        t.met(x, h - 1, "roche", 0)
        t.met(x, 0, "herbe", 2)
        if x % 3 == graine % 3:
            t.met(x, 1, "herbe", 1)                # racines et herbes qui dépassent
            t.met(x, 2, "feuille", 1)
    return t


def pont(horizontal, fond=None):
    t = fond.copie() if fond else nuage(77)
    if horizontal:
        t.rect(0, 3, 15, 12, "bois", 3)
        for x in range(0, 16, 4):
            for y in range(3, 13):
                t.met(x, y, "bois", 1)
                t.met(x + 1, y, "bois", 4)
        for x in range(16):
            t.met(x, 2, "toile", 1); t.met(x, 13, "toile", 0); t.met(x, 12, "bois", 1)
        for x in (1, 9):
            t.met(x, 1, "bois", 2); t.met(x, 14, "bois", 1)
    else:
        t.rect(3, 0, 12, 15, "bois", 3)
        for y in range(0, 16, 4):
            for x in range(3, 13):
                t.met(x, y, "bois", 1)
                t.met(x, y + 1, "bois", 4)
        for y in range(16):
            t.met(2, y, "toile", 1); t.met(13, y, "toile", 0)
    return t


def pont_leve():
    t = nuage(78)
    for x in (1, 13):
        t.rect(x, 0, x + 2, 6, "bois", 2)
        t.rect(x, 0, x + 2, 0, "bois", 4)
    for y in range(1, 7):
        t.met(4 + y, y, "toile", 1); t.met(11 - y, y, "toile", 1)
    return t


def moulin(quart, tourne, fond):
    """Moulin 2x2 : tour de pierre claire, toit bleu, quatre grandes ailes en croix."""
    t = fond.copie()
    ox = 0 if quart in ("HG", "BG") else 16
    oy = 0 if quart in ("HG", "HD") else 16
    pales = "pales" if tourne else "toile"
    for y in range(16):
        for x in range(16):
            gx, gy = x + ox, y + oy
            # tour (trapèze)
            if gy >= 10 and abs(gx - 15.5) < 6 + (gy - 10) * 0.25:
                n = 4 if gx < 14 else 3 if gx < 18 else 2
                t.met(x, y, "creme", n)
                if gy % 5 == 0:
                    t.met(x, y, "creme", 1)
            if 7 <= gy < 11 and abs(gx - 15.5) < 7 - (10 - gy):
                t.met(x, y, "toit", 3 if gx < 15 else 2)
            # porte et fenêtre
            if 25 <= gy <= 31 and 13 <= gx <= 18:
                t.met(x, y, "bois", 1 if gy == 25 else 2)
            if 15 <= gy <= 17 and 14 <= gx <= 17:
                t.met(x, y, "bleu", 1)
    # ailes : croix (+ et x selon le quart, pour l'effet de rotation)
    cx, cy = 15.5, 9.5
    for y in range(16):
        for x in range(16):
            gx, gy = x + ox - cx, y + oy - cy
            for (ax, ay, niveau) in ((1, 0, 0), (0, 1, 1), (0.707, 0.707, 2), (0.707, -0.707, 3)):
                if not tourne and niveau >= 2:
                    continue
                proj = gx * ax + gy * ay
                perp = abs(-gx * ay + gy * ax)
                if 2 < abs(proj) < 15 and perp < (2.2 if abs(proj) > 5 else 0.8):
                    t.met(x, y, pales, niveau if tourne else (2 if perp > 1 else 1))
                    if perp > 1.6 and abs(proj) > 5:
                        t.met(x, y, "bois", 1)
    if quart in ("HG",):
        pass
    for y in range(16):
        for x in range(16):
            if ((x + ox - cx) ** 2 + (y + oy - cy) ** 2) < 3:
                t.met(x, y, "bois", 1)
    return t


def portail_pierre(actif, fond):
    t = fond.copie()
    for x in range(3, 13):
        t.decaler(x, 15, -2); t.decaler(x, 14, -1)
    for y in range(1, 15):
        for x in range(4, 12):
            if not (y < 3 and x in (4, 11)):
                t.met(x, y, "roche", 4 if x < 7 else 3 if x < 10 else 2)
    for x in range(4, 12):
        t.met(x, 14, "roche", 1)
    sym = ((7, 4), (8, 4), (6, 5), (9, 5), (7, 6), (8, 6), (7, 7), (8, 7), (6, 9), (9, 9), (7, 10),
           (8, 10), (7, 11), (8, 11), (5, 8), (10, 8))
    for (x, y) in sym:
        t.met(x, y, "cristal" if actif else "roche", 3 if actif else 0)
    if actif:
        for (x, y) in ((3, 3), (12, 5), (2, 9), (13, 11), (6, 0), (10, 1)):
            t.met(x, y, "cristal", 4)
    return t


def courant():
    t = nuage(91)
    for y in (2, 6, 10, 13):
        dx = (y * 5) % 7
        for x in range(16):
            if (x + dx) % 16 < 10:
                t.met(x, y, "vent", (x + y) % 3)
    return t


def toit(bas):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            n = 2 if (y % 4) else 1
            if (x + (y // 4) * 4) % 8 == 0:
                n = 1
            t.met(x, y, "toit", n + (1 if y % 4 == 1 else 0))
    if bas:
        for y in range(11, 16):
            for x in range(16):
                t.met(x, y, "toit", 0 if y > 12 else 3)
        for x in range(0, 16, 4):
            t.met(x, 15, "bois", 1)
    return t


def mur_bois(fenetre_):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "bois", 4 if y % 4 else 2)
            if y % 4 == 3:
                t.met(x, y, "bois", 1)
    for y in range(16):
        t.met(0, y, "bois", 1); t.met(15, y, "bois", 5)
    if fenetre_:
        t.rect(4, 3, 11, 10, "bois", 1)
        t.rect(5, 4, 10, 9, "ciel", 2)
        t.rect(5, 4, 7, 6, "ciel", 4)
        t.met(7, 4, "bois", 1); t.met(8, 4, "bois", 1)
        for x in range(5, 11):
            t.met(x, 7, "bois", 1)
        t.rect(3, 11, 12, 12, "bois", 2)       # jardinière
        for x in range(4, 12):
            t.met(x, 10, "fleur_rose" if x % 2 else "fleur_jaune", 1)
    return t


def etal(fond):
    t = fond.copie()
    for x in range(1, 15):
        t.decaler(x, 15, -2)
    t.rect(1, 7, 14, 14, "bois", 3)
    t.rect(1, 7, 14, 7, "bois", 5)
    for x in range(1, 15):
        for y in range(0, 5):
            t.met(x, y, "rouge" if (x // 3) % 2 else "creme", 3 if y < 4 else 1)
    for x in (1, 14):
        for y in range(4, 15):
            t.met(x, y, "bois", 1)
    for (x, y, r) in ((4, 8, "fleur_jaune"), (5, 8, "fleur_jaune"), (8, 8, "rouge"), (9, 8, "rouge"),
                      (11, 9, "feuille"), (12, 8, "feuille"), (6, 9, "fleur_jaune")):
        t.met(x, y, r, 2)
    return t


def puits(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 6.5) ** 2 + ((y - 11) / 4.5) ** 2
            if d < 1:
                t.met(x, y, "pave", 4 if y < 10 else 3)
            if ((x - 7.5) / 4.5) ** 2 + ((y - 10.5) / 2.5) ** 2 < 1:
                t.met(x, y, "eau", 1)
    for x in (2, 13):
        for y in range(1, 11):
            t.met(x, y, "bois", 2)
    for x in range(1, 15):
        t.met(x, 1, "toit", 2); t.met(x, 2, "toit", 3); t.met(x, 0, "toit", 1)
    t.rect(7, 3, 8, 7, "toile", 1)
    return t


def ancre(brisee, fond):
    """Ancre d'ombre plantée par Nox : un pic de cristal noir qui palpite."""
    t = fond.copie()
    for x in range(2, 14):
        t.decaler(x, 15, -3); t.decaler(x, 14, -2)
    if brisee:
        for (x0, y0, w, h) in ((3, 10, 3, 4), (7, 11, 2, 3), (10, 9, 3, 5), (6, 7, 2, 2)):
            for y in range(y0, y0 + h):
                for x in range(x0, x0 + w):
                    t.met(x, y, "roche", 1 if (x + y) % 2 else 2)
        return t
    for y in range(0, 16):
        w = 1 + y * 5 // 16
        for x in range(8 - w, 8 + w):
            n = 2 if x < 8 else 1
            if x == 8 - w or x == 7 + w:
                n = 0
            t.met(x, y, "ombre", n)
        if y % 4 == 2:
            t.met(7, y, "ombre", 4)
            t.met(8, y + 1, "ombre", 3)
    for (x, y) in ((2, 4), (13, 6), (3, 12), (12, 2), (1, 8), (14, 11)):
        t.met(x, y, "ombre", 3)
    return t


def chemin_terre(graine):
    """Chemin de terre claire, tassé, avec quelques cailloux (Brumevent)."""
    t = Tuile()
    g = rnd(graine)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 2 if (x * 7 + y * 3 + graine) % 11 else 1)
    for _ in range(10):
        x, y = g.randrange(16), g.randrange(16)
        t.met(x, y, "creme", 3)
        t.met(x + 1, y + 1, "creme", 0)
    for _ in range(4):
        x, y = g.randrange(1, 15), g.randrange(1, 15)
        t.met(x, y, "pave", 4); t.met(x + 1, y, "pave", 3); t.met(x, y + 1, "pave", 1)
    return t


def b_mur_dessus():
    """Dessus d'un mur intérieur : grosse poutre de bois sombre."""
    t = Tuile()
    t.rect(0, 0, 15, 15, "bois", 1)
    for y in range(16):
        for x in range(16):
            if (x * 3 + y) % 13 == 0:
                t.met(x, y, "bois", 2)
    for x in range(16):
        t.met(x, 0, "bois", 0); t.met(x, 15, "bois", 3)
    for y in range(0, 16, 8):
        t.met(4, y + 3, "fer", 2); t.met(11, y + 5, "fer", 2)
    return t


def b_lanterne():
    t = mur_bois(False)
    for y in range(2, 12):
        for x in range(4, 12):
            if abs(x - 7.5) + abs(y - 7) < 6:
                t.decaler(x, y, 1)
    t.rect(6, 4, 9, 10, "fer", 1)
    t.rect(7, 5, 8, 9, "flamme", 3)
    t.met(7, 6, "flamme", 4)
    t.rect(6, 3, 9, 3, "fer", 3); t.rect(7, 2, 8, 2, "fer", 2)
    return t


def b_tapis():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            c = "toit" if (y // 4) % 2 else "creme"
            t.met(x, y, c, 2 if c == "toit" else 3)
    for x in range(16):
        t.met(x, 0, "bois", 2); t.met(x, 15, "bois", 2)
    for y in range(16):
        t.met(0, y, "rouge", 2); t.met(15, y, "rouge", 2)
    return t


def b_filet(fond):
    t = fond.copie()
    for y in range(1, 15):
        for x in range(1, 15):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                t.met(x, y, "toile", 2)
    for x in range(1, 15):
        t.met(x, 1, "bois", 2)
    t.rect(5, 6, 9, 9, "ciel", 3)
    return t


def b_cerf_volant(fond):
    t = fond.copie()
    for y in range(1, 13):
        w = 6 - abs(y - 5)
        for x in range(8 - w, 8 + w):
            t.met(x, y, "rouge" if x < 8 else "fleur_jaune", 2 if y < 5 else 1)
    for y in range(12, 16):
        t.met(8 + (y % 2), y, "toile", 1)
    return t


def b_flocon(fond):
    """Flocon de brume : une petite touffe de nuage posée dans l'herbe."""
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 5.5) ** 2 + ((y - 9) / 4) ** 2
            if d < 1:
                t.met(x, y, "ciel", 4 if y < 8 else 3)
            elif d < 1.3 and y > 9:
                t.decaler(x, y, -1)
    for (x, y) in ((5, 6), (9, 5), (11, 8)):
        t.met(x, y, "ciel", 4)
    return t


def b_chapeau(fond):
    t = fond.copie()
    for x in range(2, 14):
        t.decaler(x, 13, -2)
    t.rect(2, 10, 13, 11, "bois", 2)
    t.rect(4, 4, 11, 10, "bois", 3)
    t.rect(4, 8, 11, 9, "rouge", 2)
    for y in range(4, 10):
        t.met(4, y, "bois", 4)
    return t


# --------------------------------------------------------------------------
# v0.17 : la Forêt de Cendrelune — une nuit qui ne finit pas
# --------------------------------------------------------------------------
NUIT = {"herbe": "herbe_nuit", "feuille": "feuille_nuit"}


def teinter(t, table=NUIT):
    """Repeint une tuile en remplaçant des rampes (même niveau, relatif)."""
    u = t.copie()
    for y in range(16):
        for x in range(16):
            v = u.p[y][x]
            if v and v[0] in table:
                src, dst = R[v[0]], R[table[v[0]]]
                u.met(x, y, table[v[0]], v[1] * (len(dst) - 1) // max(1, len(src) - 1))
    return u


def c_sol(graine):
    t = Tuile()
    g = rnd(graine)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "cendre", 2 if (x * 5 + y * 3 + graine) % 9 else 1)
    for _ in range(12):
        x, y = g.randrange(16), g.randrange(16)
        t.met(x, y, "cendre", 3)
    for _ in range(5):                         # feuilles mortes
        x, y = g.randrange(1, 15), g.randrange(1, 15)
        t.met(x, y, "bois", 2); t.met(x + 1, y, "bois", 3)
    return t


def c_champi(fond):
    t = fond.copie()
    for (cx, cy, r) in ((5, 9, 3), (10, 7, 4), (8, 12, 2)):
        for y in range(cy, cy + 5):
            t.met(cx, y, "creme", 3)
        for y in range(-r, 1):
            for x in range(-r, r + 1):
                if x * x + y * y * 2 <= r * r + 1:
                    t.met(cx + x, cy + y, "luciole", 1 if y < -1 else 0)
        t.met(cx - 1, cy - r + 1, "luciole", 3)
    return t


def c_brasero(allume, fond):
    t = fond.copie()
    for x in range(3, 13):
        t.decaler(x, 15, -2)
    t.rect(4, 9, 11, 14, "fer", 1)
    t.rect(3, 8, 12, 9, "fer", 3)
    t.rect(5, 14, 6, 15, "fer", 0); t.rect(9, 14, 10, 15, "fer", 0)
    if allume:
        for (x, y, n) in ((7, 2, 3), (8, 1, 4), (6, 4, 2), (9, 3, 3), (7, 5, 4), (8, 4, 4),
                          (5, 6, 1), (10, 6, 2), (6, 7, 3), (7, 7, 4), (8, 6, 3), (9, 7, 2),
                          (8, 3, 4), (7, 3, 3)):
            t.met(x, y, "flamme", n)
        for y in range(0, 8):
            for x in range(1, 15):
                if t.get(x, y)[0] not in ("flamme", "fer"):
                    t.decaler(x, y, 1)
    else:
        for (x, y) in ((6, 7), (8, 7), (9, 6)):
            t.met(x, y, "cendre", 1)
    return t


def c_brume():
    t = Tuile()
    g = rnd(31)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "ombre", 1 if (x + y) % 3 else 0)
    for _ in range(10):
        x, y = g.randrange(16), g.randrange(16)
        t.met(x, y, "ombre", 3); t.met(x + 1, y, "ombre", 2)
    return t


def c_lanterne(fond):
    t = fond.copie()
    t.rect(7, 4, 8, 15, "bois", 1)
    t.rect(5, 1, 10, 6, "fer", 2)
    t.rect(6, 2, 9, 5, "flamme", 3)
    t.met(7, 3, "flamme", 4)
    return t


def c_ronces(fond):
    t = fond.copie()
    g = rnd(41)
    for _ in range(60):
        x, y = g.randrange(16), g.randrange(2, 16)
        t.met(x, y, "feuille_nuit", g.randrange(0, 3))
    for _ in range(14):
        x, y = g.randrange(1, 15), g.randrange(3, 15)
        t.met(x, y, "bois", 4)                # épines
    return t


def c_souche(fond):
    t = fond.copie()
    for y in range(5, 15):
        for x in range(3, 13):
            if abs(x - 7.5) < 5 - (y < 7) * (7 - y):
                t.met(x, y, "bois", 2 if x < 8 else 1)
    for x in range(4, 12):
        t.met(x, 5, "bois", 4)
    t.met(7, 6, "bois", 3); t.met(8, 7, "bois", 3)
    return t


def c_marais(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "marais", 1 if (x + y * 2 + graine) % 7 else 2)
    for (x, y) in ((3, 4), (10, 11), (12, 3)):
        t.met(x, y, "marais", 4); t.met(x + 1, y, "marais", 3)
    return t


def c_nenuphar():
    t = c_marais(5)
    for y in range(16):
        for x in range(16):
            if ((x - 7.5) / 7) ** 2 + ((y - 8) / 6) ** 2 < 1 and not (x > 7 and abs(y - 8) < 1):
                t.met(x, y, "feuille_nuit", 4 if y < 8 else 3)
    t.met(5, 6, "luciole", 2)
    return t


# --------------------------------------------------------------------------
# v0.19 : la Cité des Reflets — marbre blanc, miroirs, rayons de lumière
# (aucune nouvelle rampe : marbre, fer, or, violet, eau, cristal, flamme, ombre)
# --------------------------------------------------------------------------
def r_pave(graine, ombre=False):
    t = Tuile()
    g = rnd(graine)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "marbre", 3 if (x * 3 + y * 7 + graine) % 11 else 2)
    for x in range(16):                       # joints : grandes dalles décalées
        t.met(x, 0, "marbre", 1); t.met(x, 8, "marbre", 1)
    for y in range(1, 8):
        t.met(0, y, "marbre", 1)
    for y in range(9, 16):
        t.met(8, y, "marbre", 1)
    for _ in range(6):                        # veines du marbre
        x, y = g.randrange(1, 15), g.randrange(1, 15)
        t.met(x, y, "marbre", 4); t.met(x + 1, y + 1, "marbre", 2)
    t.met(1, 1, "marbre", 4); t.met(9, 9, "marbre", 4)
    return ombre_haut(t) if ombre else t


def r_eau(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "eau", 1 if (x + y * 3 + graine) % 9 else 0)
    for (x, y) in ((2, 3), (9, 6), (4, 11), (12, 13)):
        for k in range(4):
            t.met(x + k, y, "eau", 3 if k in (1, 2) else 2)
    t.met(10 + graine % 3, 2, "eau", 4)
    return t


def r_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            rang = y // 4
            joint = y % 4 == 0 or (x + rang * 5) % 8 == 0
            t.met(x, y, "marbre", 1 if joint else (3 if y % 4 != 1 else 4))
    for x in range(16):
        t.met(x, 15, "fer", 1); t.met(x, 14, "fer", 2)
    return t


def r_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "marbre", 2 if (x + y) % 5 else 1)
    for x in range(16):
        t.met(x, 15, "marbre", 4); t.met(x, 14, "marbre", 3)
    return t


def r_miroir_mur():
    t = r_mur_face()
    t.rect(3, 1, 12, 12, "or", 2)
    for y in range(2, 12):
        for x in range(4, 12):
            t.met(x, y, "cristal", min(4, 1 + (x + 12 - y) // 5))
    for k in range(4):
        t.met(5 + k, 9 - k, "cristal", 4)
    t.rect(3, 13, 12, 13, "or", 1)
    return t


def r_maison(fen):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 4 if (x * 7 + y * 3) % 13 else 3)
    t.rect(0, 13, 15, 15, "marbre", 2)
    for x in range(0, 16, 4):
        t.met(x, 14, "marbre", 1)
    if fen:
        t.rect(4, 2, 11, 10, "fer", 2)
        t.rect(5, 3, 10, 9, "bleu", 3)
        t.rect(5, 3, 10, 4, "bleu", 4)
        t.met(7, 6, "fer", 2); t.met(8, 6, "fer", 2)
        t.rect(3, 11, 12, 12, "fer", 1)
        for x in (4, 6, 9, 11):
            t.met(x, 10, "fleur_rose", 1)
    return t


def r_reverbere(fond):
    t = fond.copie()
    t.rect(7, 6, 8, 15, "fer", 1)
    t.rect(5, 14, 10, 15, "fer", 2)
    t.rect(5, 1, 10, 6, "fer", 3)
    t.rect(6, 2, 9, 5, "flamme", 3)
    t.met(7, 3, "flamme", 4)
    t.rect(6, 0, 9, 0, "fer", 2)
    return t


def r_miroir(slash, fond):
    t = fond.copie()
    for x in range(4, 12):
        t.decaler(x, 15, -2)
    t.rect(7, 12, 8, 15, "fer", 1)
    for k in range(13):
        x = 1 + k
        y = (13 - k) if slash else (1 + k)
        for e in range(-1, 2):
            t.met(x + e, y, "cristal", 3 if e == 0 else 2)
        t.met(x - 2, y, "or", 2); t.met(x + 2, y, "or", 1)
    return t


def r_prisme(fond):
    t = fond.copie()
    t.rect(4, 11, 11, 15, "marbre", 1)
    t.rect(3, 11, 12, 11, "marbre", 4)
    for y in range(1, 11):
        l = 5 - abs(y - 5)
        for x in range(8 - l, 8 + l):
            t.met(x, y, "cristal", 4 if x < 8 else 2)
    return t


def r_cible(allumee, fond):
    t = fond.copie()
    t.rect(5, 12, 10, 15, "marbre", 1)
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 5.5) ** 2 + ((y - 6.5) / 4.5) ** 2
            if d < 1:
                t.met(x, y, "or", 2 if d > 0.6 else 3)
            if d < 0.45:
                t.met(x, y, ("flamme" if allumee else "fer"), 4 if (allumee and d < 0.2) else (3 if allumee else 1))
    return t


def r_rayon(vertical, fond):
    t = fond.copie()
    for i in range(16):
        for e in range(-2, 2):
            x, y = (7 + e, i) if vertical else (i, 7 + e)
            t.met(x, y, "flamme", 4 if e in (-1, 0) else 3)
    return t


def r_voile():
    t = Tuile()
    g = rnd(77)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "ombre", 1 if (x * 2 + y) % 5 else 0)
    for _ in range(5):                        # filets d'ombre qui montent
        x = g.randrange(16)
        for y in range(g.randrange(4, 12)):
            t.met(x, 15 - y, "ombre", 2 if y % 3 else 3)
    return t


def r_ombre_perdue(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 5.5) ** 2 + ((y - 9) / 5.5) ** 2
            if d < 1:
                t.met(x, y, "noir", 0)
            elif d < 1.35 and y > 9:
                t.met(x, y, "bleu", 0)
    for x in (4, 7, 10):
        t.met(x, 3, "noir", 0); t.met(x, 4, "noir", 0)
    t.met(5, 8, "fleur_blanche", 1); t.met(9, 8, "fleur_blanche", 1)
    t.met(3, 10, "bleu", 2)
    return t


# --------------------------------------------------------------------------
# v0.20 : la Vallée des Sources — cascades, eau grise, pierres moussues
# --------------------------------------------------------------------------
def s_sol(graine):
    t = Tuile()
    g = rnd(graine)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "roche", 3 if (x * 5 + y * 3 + graine) % 7 else 2)
    for x in range(16):                       # dalles irrégulières
        t.met(x, (7 + graine) % 16, "roche", 1)
    for y in range(16):
        t.met((5 + graine * 3) % 16, y, "roche", 1)
    for _ in range(10):                       # mousse entre les dalles
        x, y = g.randrange(16), g.randrange(16)
        t.met(x, y, "mousse", g.randrange(1, 4))
    return t


def s_eau_grise(graine=0):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "vase", 1 if (x * 3 + y + graine) % 11 else 0)
    for (x, y) in ((3, 4), (10, 9), (6, 13)):
        t.met(x, y, "vase", 3); t.met(x + 1, y, "vase", 2)
    return t


def s_cascade(phase):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (y + phase * 4 + (x * 7) % 5) % 8
            t.met(x, y, "eau", 4 if v == 0 else 3 if v < 3 else 2)
    for x in (0, 15):
        for y in range(16):
            t.met(x, y, "roche", 2)
    return t


def s_bassin(vive):
    t = herbe(141)
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 7) ** 2 + ((y - 8) / 6) ** 2
            if d < 1:
                t.met(x, y, "roche", 2 if d > 0.6 else 1)
            if d < 0.55:
                if vive:
                    t.met(x, y, "eau", 4 if (x + y) % 5 == 0 else 3)
                else:
                    t.met(x, y, "vase", 0 if (x * y) % 4 else 1)
    if vive:
        for (x, y) in ((7, 3), (8, 2), (6, 1)):
            t.met(x, y, "eau", 4)
    return t


def s_rocher(fond, plaque=False):
    t = fond.copie()
    if plaque:
        t.rect(1, 1, 14, 14, "or", 1)
        t.rect(2, 2, 13, 13, "or", 2)
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 6.5) ** 2 + ((y - 8.5) / 6) ** 2
            if d < 1:
                t.met(x, y, "roche", 3 if (x < 8 and y < 8) else 2 if d < 0.7 else 1)
    t.met(5, 5, "roche", 4); t.met(6, 4, "roche", 4)
    for (x, y) in ((9, 3), (10, 4), (4, 11)):
        t.met(x, y, "mousse", 3)
    return t


def s_plaque(fond):
    t = fond.copie()
    t.rect(2, 2, 13, 13, "or", 1)
    t.rect(3, 3, 12, 12, "or", 3)
    t.rect(5, 5, 10, 10, "or", 2)
    return t


def s_roseaux():
    t = s_eau_grise(3)
    for k in range(6):
        x = 2 + k * 2
        h = 8 + (k * 5) % 6
        for y in range(16 - h, 16):
            t.met(x, y, "mousse", 2 if y > 10 else 3)
        t.met(x, 16 - h - 1, "bois", 2)
    return t


def s_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            rang = y // 5
            joint = y % 5 == 0 or (x + rang * 6) % 9 == 0
            t.met(x, y, "roche", 1 if joint else 2 if y % 5 > 2 else 3)
    for (x, y) in ((2, 1), (3, 1), (9, 6), (10, 6), (13, 11), (5, 12)):
        t.met(x, y, "mousse", 2); t.met(x, y + 1, "mousse", 1)
    return t


def s_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "mousse", 2 if (x + y * 3) % 5 else 1)
    for x in range(16):
        t.met(x, 15, "roche", 3); t.met(x, 14, "mousse", 3)
    return t


def f_sol(graine):
    """Sol de cendre tassée et de dalles de basalte, plus clair que les murs."""
    t = Tuile()
    g = rnd(graine + 40)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "roche", 2 if (x * 3 + y * 5 + graine) % 7 else 1)
    for _ in range(3):                                # quelques dalles sombres
        x0, y0 = g.randrange(0, 11), g.randrange(0, 11)
        w, h = g.randrange(3, 6), g.randrange(3, 5)
        for y in range(y0, min(16, y0 + h)):
            for x in range(x0, min(16, x0 + w)):
                t.met(x, y, "basalte", 3 if (x + y) % 4 else 4)
    for _ in range(5):
        t.met(g.randrange(16), g.randrange(16), "roche", 3)
    return t


def f_mur_face():
    """Orgues basaltiques : colonnes verticales."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            col = x // 4
            bord = x % 4 == 0
            t.met(x, y, "basalte", 1 if bord else (3 if x % 4 == 1 else 2))
            if (y + col * 5) % 13 == 0:
                t.met(x, y, "basalte", 1)
    return t


def f_mur_dessus():
    t = f_sol(5)
    for x in range(16):
        t.met(x, 15, "basalte", 4); t.met(x, 14, "basalte", 3)
    return t


def f_lave(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x * 5 + y * 3 + graine * 7) % 11
            t.met(x, y, "flamme", 1 if v < 4 else 2 if v < 8 else 3)
    for (x, y) in ((3, 4), (10, 9), (6, 13)):
        t.met(x, y, "flamme", 4); t.met(x + 1, y, "flamme", 3)
    for (x, y) in ((12, 2), (1, 9), (8, 6)):
        t.met(x, y, "basalte", 1); t.met(x + 1, y, "basalte", 2)
    return t


def f_lave_figee():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "basalte", 1 if (x * 7 + y * 3) % 5 else 0)
    for (x0, y0, x1, y1) in ((2, 3, 7, 6), (7, 6, 9, 12), (9, 12, 14, 13)):   # fissures où rougeoie un reste de lave
        for k in range(8):
            x = x0 + (x1 - x0) * k // 7
            y = y0 + (y1 - y0) * k // 7
            t.met(x, y, "flamme", 1)
    return t


def f_coulee(phase):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (y + phase * 4 + (x * 5) % 6) % 8
            t.met(x, y, "flamme", 4 if v == 0 else 3 if v < 3 else 2)
    for y in range(16):
        t.met(0, y, "basalte", 2); t.met(15, y, "basalte", 2)
    return t


def f_roc_fele(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) / 7) ** 2 + ((y - 8.5) / 6.5) ** 2
            if d < 1:
                t.met(x, y, "roche", 3 if (x < 8 and y < 8) else 2 if d < 0.7 else 1)
    for (x, y) in ((7, 2), (8, 3), (7, 4), (8, 5), (9, 6), (8, 7), (7, 8), (6, 9), (7, 10), (8, 11), (9, 12)):
        t.met(x, y, "basalte", 0)
    t.met(10, 4, "basalte", 0); t.met(11, 5, "basalte", 0); t.met(5, 8, "basalte", 0)
    return t


def f_minerai(fond):
    t = fond.copie()
    for (cx, cy, h) in ((5, 12, 8), (9, 13, 11), (12, 12, 6)):
        for k in range(h):
            l = max(1, (h - k) // 3)
            for dx in range(-l, l + 1):
                t.met(cx + dx, cy - k, "cristal" if dx <= 0 else "or", 3 if dx < 0 else 2)
    return t


# Préfixe des tuiles propres à chaque thème (chargées à la demande, v0.23)
BANQUES_PREFIXES = {"THEME_REFLETS": "R_", "THEME_SOURCES": "S_", "THEME_BASALTE": "F_",
                    "THEME_ORAGES": "O_", "THEME_REMPARTS": "V_", "THEME_SABLIER": "A_", "THEME_CHATEAU": "N_",
                    "THEME_LABO": "Y_", "THEME_ARCHIPEL": "K_", "THEME_VERRE": "J_",
                    "THEME_ETOILES": "X_", "THEME_GEANT": "G_", "THEME_SEUIL": "U_",
                    "THEME_ABYSSES": "Q_", "THEME_GLACE": "W_", "THEME_ROUAGES": "H_", "THEME_LUCIOLES": "L_", "THEME_JUNGLE": "I_", "THEME_CANYON": "D_", "THEME_GEOLE": "P_", "THEME_MOISSON": "Z_", "THEME_MASQUES": "MQ_", "THEME_LIVRES": "BI_", "THEME_MINE": "MI_", "THEME_BAMBOU": "BB_", "THEME_ECHO": "EC_", "THEME_RONCE": "RO_", "THEME_LAME": "LM_", "THEME_CIEL": "CI_", "THEME_FORGE": "FG_", "THEME_BALANCE": "BA_", "THEME_AMES": "AM_", "THEME_MIDI": "QO_", "THEME_SONGE": "SG_", "THEME_JADIS": "JA_", "THEME_LAMPES": "MT_", "THEME_SANSLOI": "TS_", "THEME_TRIBUNAL": "GT_", "THEME_PESEE": "GP_", "THEME_FETE": "FE_", "THEME_PAQUEBOT": "PB_", "THEME_THEATRE": "TH_", "THEME_BLANCHE": "BL_", "THEME_RIVAGE": "RI_", "THEME_MANOIR": "EP_"}


# ---------------------------------------------------------------------------
# v0.23 : Bastion des Remparts (pierre grise, ardoise, étendards rouges, égide)
# ---------------------------------------------------------------------------
def v_pave(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            bx, by = (x + (4 if (y // 4) % 2 else 0)) // 8, y // 4
            joint = (y % 4 == 3) or ((x + (4 if (y // 4) % 2 else 0)) % 8 == 7)
            t.met(x, y, "pave", 1 if joint else 3 + ((bx * 3 + by * 5 + graine) % 3))
    return t


def v_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            dec = 8 if (y // 8) % 2 else 0
            joint = y % 8 == 7 or (x + dec) % 16 == 15
            t.met(x, y, "pave", 0 if joint else (2 if y % 8 < 2 else 3 if (x + y) % 5 else 2))
    return t


def v_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "pave", 4 if (x + y) % 6 else 3)
    for x in range(16):
        t.met(x, 15, "pave", 1)
    return t


def v_creneau():
    t = v_mur_dessus()
    for x in range(16):
        for y in range(0, 6):
            if (x // 4) % 2 == 0:
                t.met(x, y, "pave", 5 if y < 2 else 4)
            else:
                t.met(x, y, "pave", 1)
    return t


def v_borne(allumee, fond):
    t = fond.copie()
    t.rect(4, 6, 11, 15, "pave", 2)
    t.rect(5, 4, 10, 6, "pave", 4)
    t.rect(6, 2, 9, 4, "pave", 5)
    for (x, y) in ((7, 8), (8, 8), (6, 10), (9, 10), (7, 12), (8, 12)):
        t.met(x, y, "barriere" if allumee else "pave", 4 if allumee else 1)
    if allumee:
        for (x, y) in ((7, 0), (8, 1), (3, 5), (12, 5), (7, 1)):
            t.met(x, y, "barriere", 5)
    return t


def v_herse(fond):
    t = fond.copie()
    for x in range(1, 16, 3):
        t.rect(x, 0, x, 15, "fer", 2)
        t.met(x, 15, "fer", 4)
    for y in range(2, 16, 4):
        t.rect(0, y, 15, y, "fer", 1)
    return t


def v_breche(fond):
    t = fond.copie()
    g = rnd(91)
    for _ in range(9):
        x, y, r = g.randrange(2, 14), g.randrange(4, 14), g.randrange(2, 4)
        t.rect(x - r, y - r // 2, x + r, y + r // 2, "pave", g.choice((1, 2, 3)))
        t.met(x, y - r // 2, "pave", 5)
    return t


def v_etendard(fond):
    t = fond.copie()
    t.rect(3, 0, 3, 15, "bois", 2)
    t.rect(4, 1, 12, 10, "rouge", 3)
    t.rect(4, 1, 12, 1, "or", 3)
    for k in range(5):
        t.met(4 + k * 2, 10 + (k % 2), "rouge", 2)
    t.met(8, 5, "or", 4); t.met(7, 6, "or", 3); t.met(9, 6, "or", 3); t.met(8, 7, "or", 3)
    return t


def v_tente(fond):
    t = fond.copie()
    for y in range(3, 15):
        d = (y - 3) * 6 // 11
        t.rect(7 - d, y, 8 + d, y, "toile", 2 if y % 3 else 1)
    t.rect(7, 9, 8, 14, "bois", 1)
    return t


def v_soldat(fond):
    """Un soldat d'ombre, en armure noire, qui garde un passage (Seth le provoque)."""
    t = fond.copie()
    t.rect(6, 1, 9, 4, "ombre", 1)
    t.met(7, 2, "barriere", 4); t.met(8, 2, "barriere", 4)
    t.rect(4, 5, 11, 11, "ombre", 0)
    t.rect(5, 6, 10, 10, "ombre", 2)
    t.rect(3, 6, 3, 11, "ombre", 1); t.rect(12, 6, 12, 11, "ombre", 1)
    t.rect(5, 12, 6, 15, "ombre", 0); t.rect(9, 12, 10, 15, "ombre", 0)
    t.rect(13, 1, 13, 13, "fer", 3); t.met(13, 0, "fer", 4)
    return t


def v_charrette(fond):
    t = fond.copie()
    t.rect(2, 5, 13, 10, "bois", 3)
    t.rect(2, 5, 13, 5, "bois", 5)
    t.rect(3, 6, 12, 9, "bois", 2)
    for (x, y) in ((4, 6), (7, 7), (10, 6)):
        t.rect(x, y, x + 1, y + 1, "toile", 2)                       # des sacs
    for cx in (4, 11):
        for y in range(10, 15):
            for x in range(cx - 2, cx + 3):
                if (x - cx) ** 2 + (y - 12) ** 2 <= 5:
                    t.met(x, y, "bois", 1 if (x - cx) ** 2 + (y - 12) ** 2 > 2 else 4)
    t.rect(13, 7, 15, 7, "bois", 2)
    return t


def v_bac_fleurs(fond):
    t = fond.copie()
    t.rect(2, 8, 13, 14, "pave", 2)
    t.rect(2, 8, 13, 8, "pave", 5)
    t.rect(3, 4, 12, 8, "herbe", 3)
    g = rnd(33)
    for _ in range(9):
        x, y = g.randrange(3, 13), g.randrange(3, 8)
        t.met(x, y, g.choice(("fleur_rose", "fleur_jaune", "fleur_bleue")), 1)
    return t


def v_lit_soin():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "pave", 3 if (x + y) % 4 else 2)
    t.rect(2, 1, 13, 14, "bois", 3)
    t.rect(3, 2, 12, 13, "draps", 2)
    t.rect(4, 2, 11, 4, "draps", 3)
    return t


# ---------------------------------------------------------------------------
# v0.23 : Ruines du Sablier (grès pâle, sable, or terni)
# ---------------------------------------------------------------------------
def a_dalle(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = x % 8 == 7 or y % 8 == 7
            t.met(x, y, "creme", 1 if joint else 3 + ((x // 8 + y // 8 * 2 + graine) % 2))
    if graine == 2:
        for k in range(5):
            t.met(3 + k, 10 + k // 2, "creme", 0)
    return t


def a_sable(graine):
    t = Tuile()
    g = rnd(150 + graine)
    for y in range(16):
        for x in range(16):
            v = 4 if ((x + y * 2 + graine * 5) % 7) else 3
            t.met(x, y, "pales", v - 1)
    for _ in range(6):
        t.met(g.randrange(16), g.randrange(16), "pales", 0)
    for x in range(16):                                      # ride du vent
        t.met(x, (x // 3 + 5 + graine * 4) % 16, "pales", 1)
    return t


def a_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = y % 5 == 4 or (x + (5 if (y // 5) % 2 else 0)) % 10 == 9
            t.met(x, y, "creme", 1 if joint else 2 if (x * 3 + y) % 7 else 1)
    for (x, y) in ((5, 7), (6, 7), (7, 7), (6, 6), (6, 8), (10, 2), (11, 2), (10, 3)):   # glyphes
        t.met(x, y, "or", 1)
    return t


def a_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 3 if (x * 2 + y) % 5 else 2)
    for x in range(0, 16, 3):
        t.met(x, 0, "creme", 1); t.met(x + 1 if x < 15 else x, 15, "creme", 1)
    return t


def a_mouvant(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            d = (x - 8) ** 2 + (y - 8) ** 2
            t.met(x, y, "pales", 1 if (d + graine * 9) % 20 < 6 else 2)
    for (x, y) in ((3 + graine, 4), (11, 9 + graine), (6, 13)):
        t.met(x, y, "pales", 3)
    return t


def a_sceau(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if 30 < d < 48:
                t.met(x, y, "rouge", 4)
            elif 10 < d < 16:
                t.met(x, y, "flamme", 2)
    for (x, y) in ((7, 3), (8, 3), (7, 12), (8, 12), (3, 7), (3, 8), (12, 7), (12, 8)):
        t.met(x, y, "or", 4)
    return t


def a_sablier(coule, fond):
    t = fond.copie()
    t.rect(3, 13, 12, 15, "bois", 2)
    t.rect(3, 0, 12, 1, "bois", 2)
    t.rect(4, 2, 4, 12, "bois", 1); t.rect(11, 2, 11, 12, "bois", 1)
    for y in range(2, 13):
        d = abs(y - 7)
        t.rect(8 - d // 2 - 1, y, 7 + d // 2 + 1, y, "cristal", 3)
    for y in range(9 if coule else 3, 12):
        d = abs(y - 7)
        t.rect(8 - d // 2, y, 7 + d // 2, y, "or", 3)
    if coule:
        for y in range(3, 6):
            t.rect(7, y, 8, y, "or", 3)
        t.met(7, 7, "or", 4); t.met(8, 8, "or", 4)
    return t


def a_colonne(fond):
    t = fond.copie()
    t.rect(4, 6, 11, 15, "creme", 2)
    t.rect(5, 6, 6, 15, "creme", 4)
    for (x, y) in ((4, 6), (6, 5), (8, 6), (10, 4), (11, 6)):
        t.met(x, y, "creme", 1)
    t.rect(1, 13, 3, 15, "creme", 3)
    return t


def a_rideau(fond):
    t = fond.copie()
    g = rnd(77)
    for _ in range(70):
        t.met(g.randrange(16), g.randrange(16), "or", g.choice((2, 3, 4)))
    return t


def a_fige(fond):
    """Un habitant figé dans le temps, couvert d'une fine couche de sable doré."""
    t = fond.copie()
    t.rect(6, 1, 9, 4, "pales", 2)
    t.rect(5, 5, 10, 11, "pales", 1)
    t.rect(4, 6, 4, 10, "pales", 1); t.rect(11, 5, 12, 7, "pales", 1)
    t.rect(6, 12, 7, 15, "pales", 0); t.rect(9, 12, 9, 15, "pales", 0)
    for (x, y) in ((7, 2), (6, 7), (9, 9)):
        t.met(x, y, "or", 3)
    return t


def a_jarre(fond):
    t = fond.copie()
    for y in range(3, 15):
        w = (2, 3, 4, 5, 5, 5, 5, 4, 4, 3, 3, 2)[y - 3]
        for x in range(8 - w, 8 + w):
            t.met(x, y, "gres", 3 if x < 8 else 2)
    t.rect(6, 2, 9, 3, "gres", 1)
    t.rect(5, 7, 10, 7, "or", 2)
    t.met(6, 5, "gres", 4); t.met(6, 6, "gres", 4)
    return t


def a_obelisque(fond):
    t = fond.copie()
    t.rect(4, 13, 11, 15, "gres", 1)
    for y in range(1, 13):
        w = 1 + y // 4
        t.rect(8 - w, y, 7 + w, y, "gres", 3 if y % 4 else 2)
    t.met(7, 0, "or", 4); t.met(8, 0, "or", 4)
    for (x, y) in ((7, 5), (8, 5), (7, 8), (8, 9)):
        t.met(x, y, "or", 2)
    return t


def a_auvent(fond):
    t = fond.copie()
    for x in range(16):
        for y in range(2, 8):
            t.met(x, y, "rouge" if (x // 3) % 2 else "toile", 3 if y > 2 else 4)
    t.rect(1, 8, 1, 15, "bois", 2); t.rect(14, 8, 14, 15, "bois", 2)
    t.rect(3, 11, 12, 13, "bois", 3)
    for x in (4, 7, 10):
        t.met(x, 10, "or", 3); t.met(x + 1, 10, "fleur_jaune", 1)
    return t


def a_palmier(fond):
    t = fond.copie()
    for y in range(6, 16):
        t.met(7 + (y % 3 == 0), y, "bois", 2 if y % 2 else 3)
    for k in range(7):
        t.met(7 - k, 5 + k // 2, "feuille", 4); t.met(8 + k, 5 + k // 2, "feuille", 4)
        t.met(7 - k // 2, 4 - k // 3, "feuille", 5); t.met(8 + k // 2, 4 - k // 3, "feuille", 5)
    return t


# ---------------------------------------------------------------------------
# v0.25 : le château de Nox (pierre noire, veines violettes, argent)
# ---------------------------------------------------------------------------
def n_dalle(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = x % 8 == 7 or y % 8 == 7
            t.met(x, y, "fer", 1 if joint else 2 + ((x // 8 + y // 8 + graine) % 2))
    if graine:
        for k in range(6):
            t.met(3 + k, 4 + (k * 2) % 5, "ombre", 3)                      # une veine violette
    return t


def n_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            dec = 8 if (y // 4) % 2 else 0
            joint = y % 4 == 3 or (x + dec) % 16 == 15
            t.met(x, y, "ombre", 1 if joint else (2 if (x + y) % 6 else 3))
    for (x, y) in ((4, 5), (5, 6), (6, 6), (11, 10), (12, 9)):
        t.met(x, y, "barriere", 0)
    return t


def n_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "ombre", 3 if (x * 3 + y) % 7 else 2)
    for x in range(16):
        t.met(x, 15, "ombre", 1)
    return t


def n_vide(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "ombre", 0)
    g = rnd(400 + graine)
    for _ in range(4):
        t.met(g.randrange(16), g.randrange(16), "violet", 1)
    return t


def n_piques(hautes, fond):
    t = fond.copie()
    for cx in (3, 8, 13):
        for cy in (6, 13):
            if hautes:                                   # pointes levées : bien visibles
                for k in range(6):
                    w = 0 if k > 3 else 1
                    for x in range(cx - w, cx + w + 1):
                        t.met(x, cy - k, "pave", 6 if x == cx - w else 4)
                t.met(cx + 1, cy + 1, "fer", 0)
            else:                                        # baissées : trois trous sombres
                t.met(cx, cy, "fer", 0); t.met(cx - 1, cy, "fer", 0); t.met(cx, cy - 1, "fer", 0)
    if hautes:
        for x in range(16):
            t.met(x, 15, "rouge", 2)
    return t


def n_torche(fond):
    t = fond.copie()
    t.rect(7, 7, 8, 15, "fer", 2)
    t.rect(5, 6, 10, 7, "fer", 3)
    for (x, y, v) in ((7, 5, 2), (8, 5, 2), (7, 4, 3), (8, 3, 3), (7, 2, 4), (8, 4, 4)):
        t.met(x, y, "barriere", v)
    return t


def n_statue(fond):
    t = fond.copie()
    t.rect(4, 12, 11, 15, "fer", 1)
    t.rect(6, 1, 9, 4, "ombre", 2)
    t.rect(5, 5, 10, 11, "ombre", 1)
    t.rect(3, 5, 4, 9, "ombre", 2); t.rect(11, 5, 12, 9, "ombre", 2)
    t.met(4, 0, "ombre", 3); t.met(11, 0, "ombre", 3)                   # des cornes
    t.met(7, 2, "barriere", 3); t.met(8, 2, "barriere", 3)
    return t


def n_barriere(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            if (x + y * 2) % 5 < 2 or (x * 2 - y) % 7 == 0:
                t.met(x, y, "barriere", 1 + (x + y) % 3)
    return t


def n_orbe(fond):
    t = fond.copie()
    t.rect(5, 11, 10, 15, "fer", 2)
    t.rect(6, 10, 9, 10, "fer", 3)
    for y in range(2, 10):
        for x in range(3, 13):
            d = (x - 7.5) ** 2 + (y - 6) ** 2
            if d < 14:
                t.met(x, y, "ombre", 3 if d > 8 else 4)
    t.met(6, 4, "barriere", 5)
    return t


def n_trone(fond):
    t = fond.copie()
    t.rect(3, 0, 12, 12, "ombre", 1)
    t.rect(4, 1, 11, 11, "rouge", 2)
    t.rect(2, 10, 13, 15, "ombre", 2)
    t.rect(4, 11, 11, 13, "rouge", 3)
    for x in (3, 12):
        t.met(x, 0, "fer", 4)
    t.met(7, 0, "fer", 4); t.met(8, 0, "fer", 4)
    return t


def n_chandelier(fond):
    t = fond.copie()
    t.rect(7, 4, 8, 15, "fer", 3)
    t.rect(3, 5, 12, 5, "fer", 3)
    t.rect(5, 12, 10, 15, "fer", 2)
    for x in (3, 7, 12):
        t.met(x, 4, "fer", 4)
        t.met(x, 3, "barriere", 4); t.met(x, 2, "barriere", 5)
    return t


def n_rideau(fond):
    t = fond.copie()
    for x in range(16):
        for y in range(16):
            t.met(x, y, "rouge", 1 + (x % 4 == 1) + (x % 4 == 2) * 2)
    for x in range(16):
        t.met(x, 0, "or", 3); t.met(x, 1, "or", 2)
    return t


def n_forme(fond):
    """Une forme d'ombre créée par la magie de Nox (pas un serviteur : un sort)."""
    t = fond.copie()
    for y in range(1, 16):
        w = 3 if y < 5 else 5 if y < 12 else 4
        for x in range(8 - w, 8 + w):
            if (x + y) % 3 or y < 5:
                t.met(x, y, "ombre", 0 if y > 4 else 1)
    t.met(6, 3, "barriere", 5); t.met(9, 3, "barriere", 5)
    return t


def n_felure(fond):
    t = fond.copie()
    for (x, y) in ((4, 6), (5, 7), (6, 7), (7, 8), (8, 8), (9, 9), (10, 9), (7, 9), (6, 10)):
        t.met(x, y, "fer", 0)
    return t


# ---------------------------------------------------------------------------
# v0.26 : les laboratoires d'Angel (carrelage clair, métal, verre, lumière verte)
# ---------------------------------------------------------------------------
def y_sol(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = x % 8 == 7 or y % 8 == 7
            t.met(x, y, "pave", 3 if joint else 5 + ((x // 8 + y // 8 + graine) % 2))
    return t


def y_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "fer", 2 if y % 8 else 1)
    t.rect(0, 5, 15, 6, "cuivre", 2)                                     # un tuyau de cuivre
    t.rect(0, 5, 15, 5, "cuivre", 3)
    for x in (3, 11):
        t.rect(x, 9, x + 1, 13, "fer", 3)
    return t


def y_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "fer", 3 if (x + y * 3) % 9 else 2)
    for x in range(16):
        t.met(x, 15, "fer", 1)
    return t


def y_cuve(fond):
    t = fond.copie()
    t.rect(3, 13, 12, 15, "fer", 2)
    t.rect(3, 0, 12, 1, "fer", 2)
    t.rect(4, 2, 11, 12, "feuille", 4)
    t.rect(4, 2, 4, 12, "cristal", 4)
    for (x, y) in ((7, 10), (8, 7), (6, 5), (9, 3)):
        t.met(x, y, "cristal", 4)                                          # des bulles
    return t


def y_machine(fond):
    t = fond.copie()
    t.rect(1, 3, 14, 15, "fer", 2)
    t.rect(2, 4, 13, 8, "fer", 1)
    for x in range(3, 13, 3):
        t.met(x, 6, "flamme", 3); t.met(x + 1, 6, "feuille", 4)
    t.rect(4, 10, 11, 13, "cuivre", 2)
    t.rect(7, 0, 8, 3, "cuivre", 3)
    return t


def y_fioles(fond):
    t = fond.copie()
    t.rect(1, 2, 14, 15, "bois", 2)
    for y in (6, 11):
        t.rect(1, y, 14, y, "bois", 4)
    for k, x in enumerate(range(2, 14, 3)):
        c = ("rouge", "feuille", "barriere", "or")[k % 4]
        t.rect(x, 3, x + 1, 5, c, 3); t.rect(x + 1, 8, x + 2, 10, c, 4)
        t.met(x, 13, c, 3); t.met(x + 1, 13, c, 4)
    return t


def y_emetteur(fond):
    t = fond.copie()
    t.rect(4, 4, 11, 15, "fer", 2)
    t.rect(5, 5, 10, 10, "fer", 1)
    for (x, y) in ((7, 7), (8, 7), (7, 8), (8, 8)):
        t.met(x, y, "rouge", 5)
    t.rect(6, 1, 9, 3, "fer", 3)
    return t


def y_recepteur(allume, fond):
    t = fond.copie()
    t.rect(3, 9, 12, 15, "fer", 2)
    for y in range(2, 10):
        w = 5 - abs(y - 5)
        t.rect(8 - max(1, w), y, 7 + max(1, w), y, "cristal" if allume else "fer", 4 if allume else 3)
    if allume:
        for (x, y) in ((7, 0), (8, 1), (3, 3), (12, 3)):
            t.met(x, y, "cristal", 4)
    return t


def y_miroir(slash, fond):
    t = fond.copie()
    t.rect(6, 12, 9, 15, "fer", 1)
    for k in range(13):
        x = 1 + k
        y = (13 - k) if slash else (1 + k)
        for e in (-1, 0, 1):
            t.met(x + e, y, "cristal" if e == 0 else "fer", 4 if e == 0 else 3)
    return t


def y_laser(vertical, fond):
    t = fond.copie()
    for i in range(16):
        x, y = (7, i) if vertical else (i, 7)
        t.met(x, y, "rouge", 5)
        x2, y2 = (8, i) if vertical else (i, 8)
        t.met(x2, y2, "rouge", 4)
    return t


def y_cristal(fond):
    t = fond.copie()
    t.rect(5, 12, 10, 15, "fer", 2)
    for y in range(1, 12):
        w = 3 - abs(y - 6) // 2
        t.rect(8 - w, y, 7 + w, y, "barriere", 3 if y < 6 else 2)
    t.met(7, 3, "barriere", 5)
    return t


def y_plante(fond):
    t = fond.copie()
    t.rect(5, 12, 10, 15, "cuivre", 2)
    for k in range(10):
        t.met(7 + (k % 3) - 1, 11 - k, "feuille", 3)
    for (x, y) in ((3, 4), (12, 3), (5, 2), (10, 6), (4, 8), (11, 9)):
        t.met(x, y, "barriere", 4); t.met(x + 1, y, "feuille", 4)
    return t


def y_vide():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "fer", 0)
    for (x, y) in ((3, 4), (11, 9), (7, 13)):
        t.met(x, y, "feuille", 2)
    return t


# --- v0.30 : mobilier et détails des laboratoires -----------------------------------------
def y_sol_ombre(fond):
    t = fond.copie()
    for y in range(5):
        for x in range(16):
            t.met(x, y, "pave", 3 if y < 3 else 4)
    return t


def y_grille(fond):
    t = fond.copie()
    t.rect(1, 1, 14, 14, "fer", 1)
    for k in range(2, 14, 3):
        t.rect(1, k, 14, k, "fer", 3)
        t.rect(k, 1, k, 14, "fer", 3)
    t.rect(1, 1, 14, 1, "fer", 4)
    return t


def y_cables(fond):
    t = fond.copie()
    for x in range(16):
        y1 = 5 + (1 if (x // 4) % 2 else 0)
        y2 = 10 - (1 if (x // 3) % 2 else 0)
        t.met(x, y1, "noir", 1); t.met(x, y1 + 1, "fer", 1)
        t.met(x, y2, "rouge", 2); t.met(x, y2 + 1, "rouge", 1)
    return t


def y_mur_deco(base):
    t = base.copie()
    return t


def y_mur_tableau(base):
    t = base.copie()
    t.rect(1, 2, 14, 12, "bois", 2)
    t.rect(2, 3, 13, 11, "ardoise", 1)
    for (x0, y0, l) in ((3, 4, 6), (4, 6, 8), (3, 8, 4), (9, 8, 3), (3, 10, 7)):
        t.rect(x0, y0, x0 + l - 1, y0, "creme", 4)
    t.met(11, 4, "creme", 4); t.met(12, 5, "creme", 4); t.met(10, 5, "creme", 4)
    return t


def y_mur_tuyaux(base):
    t = base.copie()
    for x in (3, 10):
        t.rect(x, 0, x + 2, 15, "cuivre", 1); t.rect(x + 1, 0, x + 1, 15, "cuivre", 3)
    t.rect(2, 7, 13, 9, "cuivre", 2)
    t.rect(6, 4, 9, 7, "fer", 3); t.rect(7, 5, 8, 6, "creme", 4); t.met(8, 5, "rouge", 3)
    return t


def y_mur_ecran(base):
    t = base.copie()
    t.rect(1, 2, 14, 12, "fer", 3)
    t.rect(2, 3, 13, 10, "noir", 0)
    for x in range(2, 14):
        y = 6 + ((x * 3) % 5) - 2
        t.met(x, y, "feuille", 5)
    t.met(4, 11, "rouge", 4); t.met(6, 11, "feuille", 5); t.met(11, 11, "or", 4)
    return t


def y_mur_hublot(base):
    t = base.copie()
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if d < 42:
                t.met(x, y, "eau", 2 if y > 6 else 3)
            elif d < 56:
                t.met(x, y, "cuivre", 2)
    t.met(6, 8, "or", 4); t.met(7, 8, "or", 3); t.met(5, 8, "or", 4)
    t.met(10, 5, "creme", 4); t.met(9, 11, "creme", 3)
    return t


def y_mur_horloge(base):
    t = base.copie()
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if d < 36:
                t.met(x, y, "creme", 4)
            elif d < 49:
                t.met(x, y, "or", 2)
    t.rect(7, 3, 8, 8, "noir", 0); t.rect(8, 7, 11, 8, "noir", 0)
    return t


def y_paillasse(fond):
    t = fond.copie()
    t.rect(0, 6, 15, 15, "fer", 2)
    t.rect(0, 6, 15, 7, "ardoise", 2)
    t.rect(1, 10, 6, 14, "fer", 1); t.rect(9, 10, 14, 14, "fer", 1)
    t.rect(2, 2, 3, 6, "cristal", 3); t.met(2, 4, "feuille", 5); t.met(3, 5, "feuille", 5)
    t.rect(6, 3, 8, 6, "cristal", 2); t.rect(6, 5, 8, 6, "rouge", 3); t.met(7, 2, "cristal", 4)
    t.rect(11, 4, 13, 6, "fer", 3); t.met(12, 3, "flamme", 3); t.met(12, 2, "flamme", 2)
    return t


def y_bureau(fond):
    t = fond.copie()
    t.rect(0, 5, 15, 12, "bois", 2)
    t.rect(0, 5, 15, 6, "bois", 4)
    t.rect(1, 12, 2, 15, "bois", 1); t.rect(13, 12, 14, 15, "bois", 1)
    t.rect(2, 2, 7, 6, "creme", 5); t.rect(3, 3, 6, 3, "noir", 1); t.rect(3, 5, 5, 5, "noir", 1)
    t.rect(10, 1, 10, 5, "fer", 3); t.rect(9, 0, 12, 1, "or", 3); t.met(10, 2, "or", 4)
    t.met(13, 4, "rouge", 3); t.met(13, 3, "creme", 5)
    return t


def y_livres(fond):
    t = Tuile()
    t.rect(0, 0, 15, 15, "bois", 1)
    for y0 in (1, 6, 11):
        t.rect(0, y0 + 4, 15, y0 + 4, "bois", 4)
        for k, x in enumerate(range(1, 15, 2)):
            c = ("rouge", "bleu", "feuille", "or", "violet", "livre", "creme")[(k + y0) % 7]
            h = 3 + (k + y0) % 2
            t.rect(x, y0 + 4 - h, x, y0 + 3, c, 2)
            t.met(x, y0 + 4 - h, c, 3)
    return t


def y_caisses(fond):
    t = fond.copie()
    t.rect(0, 6, 9, 15, "bois", 3); t.rect(0, 6, 9, 6, "bois", 5)
    t.rect(0, 10, 9, 10, "bois", 1); t.rect(4, 6, 4, 15, "bois", 1)
    t.rect(7, 1, 15, 9, "bois", 2); t.rect(7, 1, 15, 1, "bois", 4)
    t.rect(7, 5, 15, 5, "bois", 1); t.rect(11, 1, 11, 9, "bois", 1)
    t.rect(10, 11, 15, 15, "fer", 2); t.rect(10, 11, 15, 11, "fer", 4)
    return t


def y_bonbonne(fond):
    t = fond.copie()
    for (x0, c) in ((2, "feuille"), (9, "cuivre")):
        t.rect(x0, 3, x0 + 4, 15, c, 2); t.rect(x0 + 1, 3, x0 + 1, 15, c, 3)
        t.rect(x0 + 1, 1, x0 + 3, 2, "fer", 3); t.met(x0 + 2, 0, "rouge", 3)
    return t


def y_armoire(fond):
    t = Tuile()
    t.rect(0, 0, 15, 15, "fer", 2)
    t.rect(7, 0, 8, 15, "fer", 1)
    for x0 in (1, 9):
        for y in (2, 4):
            t.rect(x0 + 1, y, x0 + 4, y, "fer", 1)
    t.met(6, 8, "or", 4); t.met(9, 8, "or", 4)
    t.rect(2, 11, 5, 12, "creme", 4)
    return t


def y_console(fond):
    t = fond.copie()
    t.rect(0, 4, 15, 15, "fer", 2)
    t.rect(0, 4, 15, 6, "fer", 3)
    t.rect(1, 1, 14, 4, "noir", 0)
    for x in range(2, 14, 2):
        t.met(x, 2, ("feuille", "rouge", "or")[x % 3], 4)
    for k, x in enumerate(range(2, 14, 3)):
        t.rect(x, 8, x + 1, 9, ("rouge", "feuille", "bleu", "or")[k], 3)
    t.rect(2, 12, 13, 12, "fer", 4)
    return t


def y_lampe(fond):
    t = fond.copie()
    t.rect(7, 5, 8, 15, "fer", 1); t.rect(5, 14, 10, 15, "fer", 2)
    for y in range(0, 6):
        w = 2 + y // 2
        t.rect(8 - w, y, 7 + w, y, "or", 3 if y < 4 else 2)
    t.rect(6, 5, 9, 6, "creme", 5)
    return t


def y_tesla(fond):
    t = fond.copie()
    t.rect(5, 12, 10, 15, "fer", 1)
    for y in range(5, 12):
        t.rect(6, y, 9, y, "cuivre", 3 if y % 2 else 1)
    t.rect(4, 1, 11, 5, "fer", 3); t.rect(5, 2, 10, 4, "fer", 4)
    for (x, y) in ((2, 1), (1, 3), (13, 0), (14, 3), (12, 6)):
        t.met(x, y, "cristal", 4)
    return t


def y_sablier(fond):
    t = fond.copie()
    t.rect(2, 0, 13, 1, "or", 3); t.rect(2, 14, 13, 15, "or", 3)
    t.rect(2, 0, 3, 15, "or", 2); t.rect(12, 0, 13, 15, "or", 2)
    for y in range(2, 14):
        w = abs(y - 7.5) * 0.7 + 0.5
        t.rect(int(8 - w), y, int(7 + w), y, "cristal", 2)
    for y in range(9, 14):
        w = (y - 8) * 0.7
        t.rect(int(8 - w), y, int(7 + w), y, "creme", 3)
    t.rect(7, 3, 8, 4, "creme", 3); t.met(7, 7, "creme", 3); t.met(8, 8, "creme", 3)
    return t


def y_engrenages(fond):
    t = fond.copie()
    for (cx, cy, r, c) in ((5, 9, 5, "cuivre"), (11, 5, 4, "or")):
        for y in range(16):
            for x in range(16):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if d <= r and (d < r - 1 or (x + y) % 2 == 0):
                    t.met(x, y, c, 2 if d < r - 2 else 3)
                if d < 1.5:
                    t.met(x, y, "fer", 1)
    return t


def y_tuyau_sol(fond):
    t = fond.copie()
    t.rect(5, 0, 10, 15, "cuivre", 2); t.rect(6, 0, 7, 15, "cuivre", 3)
    t.rect(3, 6, 12, 9, "cuivre", 1); t.rect(4, 7, 11, 8, "fer", 3)
    t.met(7, 7, "rouge", 3); t.met(8, 8, "rouge", 3)
    return t


def y_tabouret(fond):
    t = fond.copie()
    t.rect(4, 6, 11, 8, "bois", 4)
    t.rect(4, 9, 5, 14, "bois", 2); t.rect(10, 9, 11, 14, "bois", 2)
    t.rect(4, 12, 11, 12, "bois", 1)
    return t


# --- v0.31 : l'Archipel Suspendu (dimension 1) --------------------------------------------
def k_ciel(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "ciel", 3 if (x * 7 + y * 3 + graine) % 13 else 4)
    if graine:
        for (x0, y0, l) in ((2, 5, 7), (4, 4, 4), (9, 11, 5), (10, 10, 3)):
            t.rect(x0, y0, x0 + l - 1, y0, "creme", 5)
            t.rect(x0 + 1, y0 + 1, x0 + l - 2, y0 + 1, "creme", 4)
    return t


def k_falaise():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "ciel", 3)
    for y in range(16):
        w = 8 - y // 2
        for x in range(8 - w, 8 + w):
            t.met(x, y, "roche", 2 if (x + y) % 5 else 1)
    t.rect(0, 0, 15, 1, "herbe", 2)
    t.rect(0, 2, 15, 3, "roche", 3)
    for (x, y) in ((4, 6), (10, 5), (7, 10)):
        t.met(x, y, "feuille", 2)
    return t


def k_chemin(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "gres", 3 if (x * 5 + y * 7 + graine) % 11 else 2)
    for (x, y) in ((3, 4), (11, 9), (6, 13)):
        t.met(x, y, "gres", 4)
    return t


def k_pont_nuage():
    t = k_ciel(0)
    for y in range(1, 15):
        for x in range(16):
            v = 5 if (x + y) % 4 else 4
            t.met(x, y, "creme", v if 2 < y < 13 else 3)
    for x in range(0, 16, 4):
        t.met(x, 1, "creme", 4); t.met(x + 2, 14, "creme", 4)
    return t


def k_pont_bois():
    t = k_ciel(0)
    for x in range(16):
        t.rect(x, 2, x, 13, "bois", 3 if x % 4 else 1)
    t.rect(0, 1, 15, 1, "toile", 1); t.rect(0, 14, 15, 14, "toile", 1)
    return t


def k_arbre(fond):
    t = fond.copie()
    t.rect(7, 9, 8, 15, "bois", 2)
    for y in range(0, 11):
        w = 6 - abs(y - 5)
        t.rect(8 - w - 1, y, 7 + w + 1, y, "feuille", 3 if y < 5 else 2)
    for (x, y) in ((3, 4), (12, 3), (5, 8), (10, 7), (8, 1)):     # des plumes blanches
        t.met(x, y, "creme", 5); t.met(x, y + 1, "creme", 4)
    return t


def k_arbuste(fond):
    t = fond.copie()
    for y in range(6, 15):
        w = 5 - abs(y - 10) // 2
        t.rect(8 - w, y, 7 + w, y, "feuille", 3 if y < 10 else 2)
    t.met(6, 8, "fleur_bleue", 2); t.met(10, 9, "fleur_blanche", 1)
    return t


def k_rocher(fond):
    t = fond.copie()
    for y in range(5, 15):
        w = 6 - abs(y - 10) // 2
        t.rect(8 - w, y, 7 + w, y, "roche", 3 if y < 9 else 2)
    t.rect(6, 6, 9, 6, "roche", 4); t.met(5, 11, "mousse", 3)
    return t


def k_hutte(fond):
    t = fond.copie()
    t.rect(2, 7, 13, 15, "creme", 3)
    for y in range(0, 8):
        w = y + 1
        t.rect(8 - w, y, 7 + w, y, "toit", 3 if y % 2 else 2)
    t.rect(6, 10, 9, 15, "bois", 1); t.met(8, 12, "or", 3)
    t.rect(3, 9, 4, 10, "ciel", 4); t.rect(11, 9, 12, 10, "ciel", 4)
    return t


def k_moulin(fond):
    t = fond.copie()
    t.rect(5, 6, 10, 15, "creme", 3); t.rect(7, 11, 8, 15, "bois", 1)
    for k in range(7):
        t.met(8 + k, 6 - k, "pales", 2); t.met(8 - k, 6 - k, "pales", 2)
        t.met(8 + k, 6 + k // 2, "pales", 1); t.met(8 - k, 6 + k // 2, "pales", 1)
    t.rect(7, 5, 8, 6, "bois", 2)
    return t


def k_nid(fond):
    t = fond.copie()
    for y in range(6, 15):
        w = 7 - abs(y - 10) // 2
        t.rect(8 - w, y, 7 + w, y, "bois", 2 if (y % 2) else 3)
    t.rect(3, 6, 12, 7, "bois", 4)
    t.rect(6, 3, 9, 7, "creme", 5); t.met(7, 4, "ciel", 4)
    return t


def k_lanterne(fond):
    t = fond.copie()
    t.rect(7, 5, 8, 15, "bois", 1)
    t.rect(5, 1, 10, 5, "or", 2); t.rect(6, 2, 9, 4, "flamme", 3)
    return t


def k_poteau(fond):
    t = fond.copie()
    t.rect(7, 1, 8, 15, "bois", 2)
    for k in range(6):
        t.met(9 + k, 2 + k // 2, "rouge", 3); t.met(9 + k, 5 + k // 3, "bleu", 3)
        t.met(6 - k // 2, 3 + k, "creme", 5)
    return t


def k_socle(fond):
    t = fond.copie()
    t.rect(3, 9, 12, 15, "marbre", 3); t.rect(3, 9, 12, 10, "marbre", 4)
    for y in range(2, 9):
        w = 3 - abs(y - 5) // 2
        t.rect(8 - w, y, 7 + w, y, "cristal", 3)
    t.met(7, 4, "cristal", 4)
    return t


def k_etal(fond):
    t = fond.copie()
    t.rect(1, 8, 14, 15, "bois", 2)
    for x in range(0, 16):
        t.rect(x, 2, x, 6, "rouge" if (x // 2) % 2 else "creme", 3)
    t.rect(1, 7, 14, 7, "bois", 1)
    for (x, c) in ((3, "fleur_rose"), (6, "or"), (9, "feuille"), (12, "bleu")):
        t.rect(x, 9, x + 1, 10, c, 2)
    return t


def k_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = y % 8 == 0 or (x + (y // 8) * 4) % 8 == 0
            t.met(x, y, "marbre", 2 if joint else 4)
    t.rect(0, 12, 15, 13, "bleu", 3)
    return t


def k_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "marbre", 3 if (x + y) % 7 else 4)
    t.rect(0, 15, 15, 15, "marbre", 1)
    return t


def k_dalle(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = x % 8 == 7 or y % 8 == 7
            t.met(x, y, "marbre", 2 if joint else 3 + (x // 8 + y // 8 + graine) % 2)
    t.met(4, 4, "ciel", 4); t.met(11, 11, "ciel", 4)
    return t


def k_courant():
    t = k_ciel(0)
    for k in range(3):
        y0 = 3 + k * 5
        for x in range(16):
            y = y0 + (1 if (x // 3 + k) % 2 else 0)
            t.met(x, y, "vent", 2); t.met(x, y + 1, "creme", 4 if x % 3 else 5)
    return t


def k_girouette(fond):
    t = fond.copie()
    t.rect(7, 4, 8, 15, "fer", 2); t.rect(5, 13, 10, 15, "marbre", 3)
    t.rect(2, 3, 13, 3, "fer", 3)
    t.rect(11, 1, 13, 5, "or", 3); t.rect(2, 2, 4, 4, "fer", 3)
    t.met(8, 0, "or", 4)
    return t


# --- v0.32 : la Forêt de Verre (dimension 2) -----------------------------------------------
def j_sol(graine, fleurs=0):
    t = Tuile()
    g = rnd(graine)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "mousse", 2 if g.random() < 0.6 else 3)
    for _ in range(5):
        x, y = g.randrange(1, 15), g.randrange(1, 15)
        t.met(x, y, "cristal", 4); t.met(x + 1, y, "cristal", 3)
    for _ in range(fleurs):
        x, y = g.randrange(2, 14), g.randrange(3, 14)
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            t.met(x + dx, y + dy, "cristal", 3)
        t.met(x, y, "violet", 4)
    return t


def j_chemin(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 3 if (x * 5 + y * 7 + graine) % 9 else 4)
    for (x, y) in ((3, 4), (11, 9), (6, 13), (13, 2)):
        t.met(x, y, "cristal", 4)
    return t


def j_passage():
    t = j_chemin(3)
    for x in range(16):
        t.met(x, 0, "cristal", 2); t.met(x, 15, "cristal", 2)
    return t


def j_fourre(graine):
    t = Tuile()
    g = rnd(graine + 40)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "mousse", 1)
    for _ in range(7):
        x, h = g.randrange(0, 15), g.randrange(6, 15)
        for y in range(15, 15 - h, -1):
            t.met(x, y, "cristal", 2 if y > 8 else 3)
            if x + 1 < 16:
                t.met(x + 1, y, "cristal", 1)
        t.met(x, 15 - h, "cristal", 4)
    return t


def j_arbre(fond):
    t = fond.copie()
    t.rect(7, 9, 8, 15, "cristal", 2)
    for y in range(0, 11):
        w = 6 - abs(y - 5)
        for x in range(8 - w - 1, 8 + w + 1):
            t.met(x, y, "cristal", 3 if (x + y) % 3 else 4)
    for (x, y) in ((4, 4), (11, 3), (8, 7)):
        t.met(x, y, "violet", 3)
    return t


def j_arbuste(fond):
    t = fond.copie()
    for y in range(7, 15):
        w = 4 - abs(y - 11) // 2
        t.rect(8 - w, y, 7 + w, y, "cristal", 3 if y < 11 else 2)
    t.met(7, 8, "cristal", 4)
    return t


def j_rocher(fond):
    t = fond.copie()
    for y in range(4, 15):
        w = 5 - abs(y - 9) // 2
        t.rect(8 - w, y, 7 + w, y, "cristal", 2 if x_pair(y) else 3)
    t.rect(6, 5, 9, 6, "cristal", 4)
    return t


def x_pair(v):
    return v % 2 == 0


def j_cloche(fond):
    t = fond.copie()
    t.rect(7, 1, 8, 15, "cristal", 2)
    for (cx, cy) in ((4, 6), (11, 4), (10, 10)):
        for y in range(cy - 2, cy + 3):
            w = 1 + (y - cy + 2) // 2
            t.rect(cx - w, y, cx + w, y, "or", 3)
        t.met(cx, cy + 3, "or", 4)
    return t


def j_hutte(fond):
    t = fond.copie()
    for y in range(2, 16):
        w = 7 - abs(y - 9) // 2 if y > 5 else (y - 1)
        t.rect(8 - w, y, 7 + w, y, "cristal", 3 if y < 9 else 2)
    t.rect(6, 10, 9, 15, "violet", 1)
    t.met(4, 8, "or", 4); t.met(11, 8, "or", 4)
    return t


def j_lanterne(fond):
    t = fond.copie()
    t.rect(7, 6, 8, 15, "cristal", 2)
    for y in range(0, 7):
        w = 3 - abs(y - 3) // 2
        t.rect(8 - w, y, 7 + w, y, "luciole", 3)
    t.rect(7, 2, 8, 4, "luciole", 2 if False else 3)
    return t


def j_socle(fond):
    t = fond.copie()
    t.rect(3, 9, 12, 15, "cristal", 2); t.rect(3, 9, 12, 10, "cristal", 3)
    for y in range(2, 9):
        w = 3 - abs(y - 5) // 2
        t.rect(8 - w, y, 7 + w, y, "or", 3)
    return t


def j_etal(fond):
    t = fond.copie()
    t.rect(1, 8, 14, 15, "cristal", 2)
    for x in range(16):
        t.rect(x, 2, x, 6, "violet" if (x // 2) % 2 else "cristal", 3)
    for (x, c) in ((3, "or"), (7, "cristal"), (11, "violet")):
        t.rect(x, 9, x + 1, 11, c, 4)
    return t


def j_racine(fond):
    t = fond.copie()
    for k in range(16):
        y = 8 + int(3 * math.sin(k / 2.5))
        t.rect(k, y - 2, k, y + 2, "cristal", 2)
        t.met(k, y - 2, "cristal", 3)
    return t


def j_emetteur(fond):
    t = fond.copie()
    for y in range(3, 15):
        w = 5 - abs(y - 9) // 2
        t.rect(8 - w, y, 7 + w, y, "cristal", 3)
    t.rect(6, 7, 9, 10, "or", 4)
    return t


def j_cible(allume, fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 4 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "or" if allume else "cristal", 4 if allume else 2)
    if allume:
        for (x, y) in ((2, 2), (13, 3), (3, 13), (12, 12)):
            t.met(x, y, "or", 4)
    return t


def j_miroir(slash, fond):
    t = fond.copie()
    for k in range(13):
        x = 1 + k
        y = (13 - k) if slash else (1 + k)
        for e in (-1, 0, 1):
            t.met(x + e, y, "cristal", 4 if e == 0 else 3)
    return t


def j_rayon(vertical, fond):
    t = fond.copie()
    for i in range(16):
        x, y = (7, i) if vertical else (i, 7)
        t.met(x, y, "or", 4)
        x2, y2 = (8, i) if vertical else (i, 8)
        t.met(x2, y2, "or", 3)
    return t


def j_fissure(fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 4 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "cristal", 2)
    for (x, y) in ((6, 3), (7, 5), (8, 7), (7, 9), (9, 11), (8, 13)):
        t.met(x, y, "violet", 4); t.met(x + 1, y, "violet", 3)
    return t


def j_grande_cloche(fond):
    t = fond.copie()
    for y in range(1, 15):
        w = 2 + y // 2
        t.rect(8 - w, y, 7 + w, y, "or", 3 if y < 12 else 2)
    t.rect(7, 0, 8, 1, "or", 4); t.rect(7, 14, 8, 15, "or", 4)
    return t


def j_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "cristal", 2 if (x + y // 4) % 5 else 1)
    t.rect(0, 13, 15, 15, "mousse", 1)
    return t


def j_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "cristal", 3 if (x * 3 + y) % 7 else 4)
    return t


# --- v0.33 : le Désert des Étoiles (dimension 3) -------------------------------------------
def x_sable(graine, etoiles=0):
    t = Tuile()
    g = rnd(graine + 300)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "gres", 1 if (x * 3 + y * 5 + graine) % 7 else 0)
    for k in range(3):                                   # rides de sable
        y0 = 3 + k * 5 + graine % 2
        for x in range(16):
            t.met(x, y0 + (1 if (x // 4) % 2 else 0), "gres", 2)
    for _ in range(2 + etoiles):
        x, y = g.randrange(16), g.randrange(16)
        t.met(x, y, "creme", 5 if etoiles else 4)
    return t


def x_abime(graine):
    t = Tuile()
    g = rnd(graine + 500)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "violet", 0 if (x + y) % 5 else 1)
    for _ in range(5):
        x, y = g.randrange(16), g.randrange(16)
        t.met(x, y, "creme", 5)
    t.met(g.randrange(16), g.randrange(16), "bleu", 4)
    return t


def x_bord():
    t = x_abime(1)
    t.rect(0, 0, 15, 2, "gres", 1)
    for x in range(16):
        h = 3 + (x * 7) % 4
        t.rect(x, 3, x, h + 2, "gres", 0)
    return t


def x_cactus(fond):
    t = fond.copie()
    t.rect(7, 2, 9, 15, "cristal", 2); t.rect(8, 2, 8, 15, "cristal", 3)
    t.rect(3, 6, 6, 7, "cristal", 2); t.rect(3, 3, 4, 7, "cristal", 2)
    t.rect(10, 8, 13, 9, "cristal", 2); t.rect(12, 5, 13, 9, "cristal", 2)
    for (x, y) in ((8, 1), (3, 2), (12, 4)):
        t.met(x, y, "creme", 5)
    return t


def x_rocher(fond):
    t = fond.copie()
    for y in range(5, 15):
        w = 6 - abs(y - 10) // 2
        t.rect(8 - w, y, 7 + w, y, "basalte", 2 if y < 9 else 1)
    t.rect(6, 6, 9, 6, "basalte", 3)
    return t


def x_dune(fond):
    t = fond.copie()
    for y in range(6, 16):
        w = (y - 5) + 1
        t.rect(max(0, 8 - w), y, min(15, 7 + w), y, "gres", 2 if y < 10 else 1)
    return t


def x_tente(fond):
    t = fond.copie()
    for y in range(1, 16):
        w = y // 2 + 1
        t.rect(8 - w, y, 7 + w, y, "toile", 2 if (y // 3) % 2 else 1)
    t.rect(7, 10, 8, 15, "noir", 0)
    t.met(8, 0, "or", 4)
    return t


def x_lanterne(fond):
    t = fond.copie()
    t.rect(7, 6, 8, 15, "bois", 1)
    t.rect(5, 1, 10, 6, "fer", 2); t.rect(6, 2, 9, 5, "flamme", 3)
    return t


def x_socle(fond):
    t = fond.copie()
    t.rect(3, 9, 12, 15, "gres", 3); t.rect(3, 9, 12, 10, "gres", 4)
    t.rect(6, 3, 9, 8, "bleu", 3); t.met(7, 5, "creme", 5)
    return t


def x_etal(fond):
    t = fond.copie()
    t.rect(1, 8, 14, 15, "bois", 2)
    for x in range(16):
        t.rect(x, 2, x, 6, "violet" if (x // 2) % 2 else "bleu", 3)
    for (x, c) in ((3, "or"), (7, "creme"), (11, "cristal")):
        t.rect(x, 9, x + 1, 11, c, 4)
    return t


def x_obelisque(fond):
    t = fond.copie()
    for y in range(0, 16):
        w = 1 + y // 5
        t.rect(8 - w, y, 7 + w, y, "gres", 3 if y % 4 else 2)
    for y in (4, 8, 12):
        t.met(7, y, "creme", 5)
    return t


def x_astrolabe(fond):
    t = fond.copie()
    t.rect(6, 12, 9, 15, "gres", 2)
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 6.5) ** 2) ** 0.5
            if 4.5 < d < 6.2:
                t.met(x, y, "or", 3)
    t.rect(2, 6, 13, 6, "or", 2); t.rect(7, 1, 8, 12, "or", 2)
    return t


def x_telescope(fond):
    t = fond.copie()
    t.rect(4, 13, 11, 15, "bois", 1)
    t.rect(7, 9, 8, 13, "bois", 2)
    for k in range(9):
        t.rect(3 + k, 9 - k, 4 + k, 10 - k, "cuivre", 3 if k % 3 else 2)
    t.met(13, 1, "creme", 5)
    return t


def x_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = y % 5 == 0 or (x + (y // 5) * 6) % 9 == 0
            t.met(x, y, "gres", 2 if joint else 3)
    t.rect(0, 13, 15, 13, "bleu", 2)
    return t


def x_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "gres", 3 if (x + y) % 6 else 4)
    return t


def x_dalle(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = x % 8 == 7 or y % 8 == 7
            t.met(x, y, "ardoise", 1 if joint else 2 + (x // 8 + y // 8 + graine) % 2)
    t.met(3, 3, "creme", 5); t.met(11, 12, "creme", 4)
    return t


def x_etoile_tombee(fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 6 - abs(y - 8)
        if w > 0:
            t.rect(8 - w, y, 7 + w, y, "or", 3 if abs(y - 8) < 3 else 2)
    t.rect(2, 7, 13, 8, "or", 2); t.rect(7, 1, 8, 14, "or", 3)
    t.rect(6, 6, 9, 9, "creme", 5)
    return t


def x_socle_etoile(allume, fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d < 7:
                t.met(x, y, "gres", 3 if d > 5.5 else 1)
    if allume:
        t2 = x_etoile_tombee(t)
        return t2
    for (x, y) in ((7, 3), (12, 7), (7, 12), (3, 7)):
        t.met(x, y, "bleu", 3)
    return t


def x_etoile(fond):
    t = fond.copie()
    t.rect(7, 4, 8, 11, "creme", 5); t.rect(4, 7, 11, 8, "creme", 5)
    for (x, y) in ((5, 5), (10, 5), (5, 10), (10, 10)):
        t.met(x, y, "creme", 4)
    return t


def x_carte_ciel(fond):
    t = fond.copie()
    t.rect(1, 3, 14, 14, "bois", 1); t.rect(2, 4, 13, 13, "violet", 0)
    pts = ((4, 6), (7, 5), (10, 7), (8, 10), (5, 11), (11, 11))
    for (x, y) in pts:
        t.met(x, y, "creme", 5)
    for (a, b) in zip(pts, pts[1:]):
        t.met((a[0] + b[0]) // 2, (a[1] + b[1]) // 2, "bleu", 3)
    return t


# --- v0.34 : le Pays Géant (dimension 4) ------------------------------------------------------
def g_bois(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            lame = (y + graine * 4) // 8
            t.met(x, y, "bois", 3 if (x * 3 + lame * 5 + y // 3) % 11 else 2)
    for x in range(16):
        t.met(x, (7 + graine * 4) % 16, "bois", 1)
    t.met(4 + graine * 5, 3, "bois", 1); t.met(11, 12 - graine, "bois", 4)
    return t


def g_tissu():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "rouge", 2 if (x + y) % 4 < 2 else 1)
    for k in range(0, 16, 4):
        t.rect(k, 0, k, 15, "or", 2)
    return t


def g_chemin():
    t = g_bois(0)
    t.rect(6, 0, 9, 15, "toile", 3)
    for y in range(0, 16, 3):
        t.met(7, y, "toile", 1)
    return t


def g_pont():
    t = g_vide(0)
    t.rect(0, 4, 15, 11, "or", 3)
    t.rect(0, 4, 15, 4, "or", 4); t.rect(0, 11, 15, 11, "bois", 1)
    for x in range(1, 16, 3):
        t.rect(x, 5, x, 7, "noir", 0)
    return t


def g_vide(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "ardoise", 0 if (x * 5 + y * 3 + graine) % 9 else 1)
    return t


def g_bord():
    t = g_vide(1)
    t.rect(0, 0, 15, 4, "bois", 1)
    t.rect(0, 5, 15, 6, "noir", 0)
    return t


def g_bobine(fond):
    t = fond.copie()
    t.rect(2, 1, 13, 3, "bois", 4); t.rect(2, 12, 13, 14, "bois", 3)
    for y in range(4, 12):
        t.rect(3, y, 12, y, "bleu", 3 if y % 2 else 2)
    return t


def g_de_coudre(fond):
    t = fond.copie()
    for y in range(3, 15):
        w = 4 + (y - 3) // 3
        t.rect(8 - w, y, 7 + w, y, "fer", 3 if y > 4 else 4)
    for y in range(5, 14, 2):
        for x in range(4, 12, 2):
            t.met(x + (y // 2) % 2, y, "fer", 1)
    return t


def g_bouton(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 8) ** 2) ** 0.5
            if d < 7:
                t.met(x, y, "rouge", 3 if d < 5.5 else 2)
    for (x, y) in ((6, 6), (9, 6), (6, 9), (9, 9)):
        t.met(x, y, "rouge", 0)
    return t


def g_maison(fond):
    t = fond.copie()
    t.rect(1, 4, 14, 15, "creme", 3)
    t.rect(1, 1, 14, 4, "rouge", 3); t.rect(1, 1, 14, 1, "rouge", 4)
    t.rect(6, 9, 9, 15, "bois", 1)
    t.rect(2, 6, 4, 8, "bleu", 3); t.rect(11, 6, 13, 8, "bleu", 3)
    return t


def g_bougie(fond):
    t = fond.copie()
    t.rect(5, 6, 10, 15, "creme", 4); t.rect(5, 6, 10, 6, "creme", 5)
    t.rect(7, 3, 8, 5, "noir", 1); t.met(7, 1, "flamme", 3); t.met(7, 2, "flamme", 4); t.met(8, 2, "flamme", 2)
    return t


def g_socle(fond):
    t = fond.copie()
    t.rect(2, 3, 13, 15, "creme", 5)
    t.rect(2, 3, 13, 4, "creme", 4); t.rect(12, 3, 13, 15, "creme", 3)
    for (x, y) in ((5, 7), (9, 10), (6, 12)):
        t.met(x, y, "creme", 3)
    return t


def g_etal(fond):
    t = fond.copie()
    for (cx, c) in ((4, "rouge"), (11, "bleu")):
        for y in range(4, 15):
            w = 3
            t.rect(cx - w, y, cx + w, y, c, 3 if y % 3 else 2)
    t.rect(1, 3, 14, 4, "or", 3)
    return t


def g_crayon(fond):
    t = fond.copie()
    t.rect(6, 4, 9, 15, "or", 3); t.rect(6, 4, 6, 15, "or", 4)
    for y in range(0, 4):
        t.rect(7 - (y + 1) // 2 + 1, y, 8 + (y + 1) // 2 - 1, y, "bois", 3)
    t.met(7, 0, "noir", 1); t.met(8, 0, "noir", 1)
    return t


def g_tasse(fond):
    t = fond.copie()
    t.rect(2, 4, 11, 14, "creme", 5); t.rect(2, 4, 11, 5, "creme", 4)
    t.rect(3, 5, 10, 7, "bois", 1)
    t.rect(12, 6, 14, 11, "creme", 4); t.rect(13, 7, 13, 10, "noir", 0)
    t.rect(4, 10, 9, 10, "bleu", 3)
    return t


def g_de_jeu(fond):
    t = fond.copie()
    t.rect(2, 2, 13, 13, "creme", 5); t.rect(2, 12, 13, 13, "creme", 3)
    for (x, y) in ((4, 4), (7, 7), (10, 10), (10, 4), (4, 10)):
        t.rect(x, y, x + 1, y + 1, "noir", 0)
    return t


def g_livres(fond):
    t = fond.copie()
    for k, (x0, w, c) in enumerate(((1, 4, "rouge"), (5, 3, "bleu"), (8, 4, "feuille"), (12, 3, "violet"))):
        t.rect(x0, 2 + k % 2, x0 + w - 1, 15, c, 2)
        t.rect(x0, 6, x0 + w - 1, 6, "or", 3)
    return t


def g_montre(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 8.5) ** 2) ** 0.5
            if d < 6.5:
                t.met(x, y, "creme", 5 if d < 5.5 else 4)
            elif d < 7.6:
                t.met(x, y, "or", 3)
    t.rect(7, 0, 8, 2, "or", 4)
    t.rect(7, 4, 8, 9, "noir", 0); t.rect(8, 8, 11, 9, "noir", 0)
    return t


def g_mur_face():
    t = Tuile()
    for x in range(16):
        c = ("rouge", "bleu", "feuille", "violet", "or")[(x // 3) % 5]
        for y in range(16):
            t.met(x, y, c, 2 if x % 3 else 1)
    t.rect(0, 4, 15, 4, "or", 3); t.rect(0, 11, 15, 11, "or", 3)
    return t


def g_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 3 if (x + y) % 5 else 2)
    return t


def g_carrelage():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 4 if (x // 8 + y // 8) % 2 else 2)
    return t


def g_marque(pleine, fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            if (x in (1, 14) or y in (1, 14)) and 1 <= x <= 14 and 1 <= y <= 14:
                t.met(x, y, "or", 4)
    if pleine:
        t.rect(3, 3, 12, 12, "creme", 5); t.rect(3, 11, 12, 12, "creme", 3)
    return t


def g_epingle(fond):
    t = fond.copie()
    t.rect(7, 4, 8, 15, "fer", 4)
    for y in range(0, 5):
        t.rect(5, y, 10, y, "rouge", 3 if y else 4)
    return t


def g_touche(fond):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 5 if x not in (0, 15) else 2)
    t.rect(5, 0, 10, 8, "noir", 0)
    return t


# --- v0.35 : le Seuil Blanc (dimension 5) ---------------------------------------------------
def b_sol(graine, fissure=False):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "marbre", 4 if (x * 3 + y * 5 + graine) % 13 else 3)
    if fissure:
        for (x, y) in ((3, 2), (4, 3), (5, 5), (5, 6), (7, 8), (8, 9), (8, 11), (10, 13)):
            t.met(x, y, "marbre", 1)
    return t


def b_vide(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 5)
    for k in range(2):
        y0 = 4 + k * 7 + graine
        for x in range(16):
            if (x + graine * 3) % 6 < 3:
                t.met(x, y0, "ciel", 4)
    return t


def b_bord():
    t = b_vide(0)
    t.rect(0, 0, 15, 2, "marbre", 3)
    for x in range(16):
        t.rect(x, 3, x, 3 + (x * 5) % 4, "marbre", 2)
    return t


def b_colonne(fond):
    t = fond.copie()
    t.rect(4, 12, 11, 15, "marbre", 3)
    t.rect(5, 2, 10, 12, "marbre", 4); t.rect(5, 2, 5, 12, "marbre", 2)
    t.met(10, 2, "marbre", 1); t.met(9, 3, "marbre", 1); t.met(7, 2, "marbre", 2)
    return t


def b_fragment(fond):
    t = fond.copie()
    for y in range(3, 11):
        w = 5 - abs(y - 6)
        if w > 0:
            t.rect(8 - w, y, 7 + w, y, "marbre", 3 if y < 7 else 2)
    t.rect(5, 13, 10, 13, "ciel", 3)
    return t


def b_rocher(fond):
    t = fond.copie()
    for y in range(5, 15):
        w = 6 - abs(y - 10) // 2
        t.rect(8 - w, y, 7 + w, y, "marbre", 2 if y > 10 else 3)
    return t


def b_stele(fond):
    t = fond.copie()
    t.rect(4, 1, 11, 15, "marbre", 3); t.rect(4, 1, 11, 2, "marbre", 4)
    for y in (4, 6, 8, 10, 12):
        t.rect(6, y, 9 - (y % 3), y, "ciel", 2)
    return t


def b_lampe(fond):
    t = fond.copie()
    t.rect(7, 6, 8, 15, "marbre", 2)
    for y in range(0, 6):
        w = 3 - abs(y - 3) // 2
        t.rect(8 - w, y, 7 + w, y, "or", 4)
    return t


def b_socle(fond):
    t = fond.copie()
    t.rect(3, 9, 12, 15, "marbre", 3); t.rect(3, 9, 12, 10, "marbre", 4)
    t.rect(6, 3, 9, 8, "ciel", 4)
    return t


def b_miroir(fond):
    t = fond.copie()
    t.rect(3, 1, 12, 15, "or", 2)
    t.rect(4, 2, 11, 14, "ciel", 4)
    t.rect(5, 3, 6, 9, "creme", 5)
    t.met(9, 11, "violet", 3); t.met(10, 12, "violet", 3)
    return t


def b_arbre(fond):
    t = fond.copie()
    t.rect(7, 8, 8, 15, "marbre", 2)
    for y in range(0, 10):
        w = 5 - abs(y - 4)
        if w > 0:
            t.rect(8 - w - 1, y, 7 + w + 1, y, "creme", 4 if (x_pair(y)) else 3)
    return t


def b_porte(fond):
    t = fond.copie()
    t.rect(1, 1, 14, 15, "marbre", 2)
    t.rect(3, 3, 12, 15, "or", 3)
    t.rect(4, 4, 11, 15, "violet", 0)
    t.rect(7, 4, 8, 15, "or", 2)
    for (x, y) in ((5, 7), (10, 9), (6, 12), (9, 5)):
        t.met(x, y, "creme", 5)
    return t


def b_violet(fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 4 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "violet", 3 if (y % 3) else 4)
    t.met(7, 5, "creme", 5)
    return t


def b_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = y % 8 == 0 or (x + (y // 8) * 4) % 8 == 0
            t.met(x, y, "marbre", 3 if joint else 4)
    t.rect(0, 13, 15, 13, "or", 3)
    return t


def b_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "marbre", 4 if (x + y) % 6 else 3)
    return t


def b_pousse(fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 6 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "ciel", 3 if y < 8 else 2)
    t.rect(6, 5, 9, 6, "creme", 5)
    return t


def b_marque(pleine, fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if 5.5 < d < 7:
                t.met(x, y, "or", 4)
    if pleine:
        return b_pousse(t)
    return t


# --- v0.36 : les Abysses de Corail (chapitre 3, monde 1) --------------------------------------
def q_sable(graine, coquilles=False):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 3 if (x * 5 + y * 7 + graine) % 11 else 2)
    if coquilles:
        for (x, y) in ((3, 4), (11, 9), (6, 12)):
            t.met(x, y, "corail", 4); t.met(x + 1, y, "corail", 3); t.met(x, y + 1, "creme", 5)
    return t


def q_chemin():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = y % 8 == 7 or (x + (4 if (y // 8) % 2 else 0)) % 8 == 7
            t.met(x, y, "creme", 2 if joint else (4 if (x * 3 + y) % 7 else 5))
    return t


def q_pont():
    t = q_eau(0)
    t.rect(0, 3, 15, 12, "corail", 2)
    for x in range(0, 16, 4):
        t.rect(x, 3, x, 12, "corail", 1)
    t.rect(0, 3, 15, 3, "corail", 3)
    return t


def q_eau(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "eau", 1 if (x + y * 2 + graine * 5) % 9 else 2)
    for (x, y) in ((4 + graine * 5, 3), (10 - graine * 3, 11)):
        t.met(x % 16, y, "eau", 4)
    return t


def q_bord():
    t = q_eau(0)
    t.rect(0, 0, 15, 2, "creme", 2)
    for x in range(16):
        t.rect(x, 3, x, 3 + (x * 7) % 3, "creme", 1)
    return t


def q_corail(fond):
    t = fond.copie()
    for (x0, h, n) in ((4, 9, 3), (8, 13, 2), (11, 7, 3)):
        t.rect(x0, 15 - h, x0, 14, "corail", n)
        for y in range(15 - h, 14, 3):
            t.met(x0 - 1, y, "corail", n + 1); t.met(x0 + 1, y + 1, "corail", n + 1)
    return t


def q_algue(fond):
    t = fond.copie()
    for x0 in (4, 8, 12):
        for y in range(2, 15):
            dx = (1 if (y // 3) % 2 else 0) if x0 != 8 else (0 if (y // 3) % 2 else 1)
            t.met(x0 + dx, y, "herbe", 3 if y > 8 else 4)
    return t


def q_rocher(fond):
    t = fond.copie()
    for y in range(5, 15):
        w = 6 - abs(y - 10) // 2
        t.rect(8 - w, y, 7 + w, y, "bleu", 1 if y > 10 else 2)
    t.met(6, 7, "corail", 3); t.met(10, 9, "herbe", 4)
    return t


def q_maison(fond):
    """Maison-coquillage de Nacrelle."""
    t = fond.copie()
    for y in range(2, 15):
        w = min(7, (y - 1) // 1 + 1) if y < 8 else 7
        t.rect(8 - w, y, 7 + w, y, "creme", 4 if (y % 3) else 5)
    for y in range(4, 15, 3):
        t.rect(2, y, 13, y, "corail", 3)
    t.rect(6, 10, 9, 14, "bleu", 0)
    return t


def q_meduse(fond):
    t = fond.copie()
    for y in range(2, 7):
        w = 5 - abs(y - 4)
        t.rect(8 - w - 1, y, 7 + w + 1, y, "cristal", 3 if y < 5 else 4)
    for x in (5, 7, 9, 11):
        for y in range(7, 13 + (x % 3)):
            t.met(x + (y % 2), y, "cristal", 2)
    return t


def q_socle(fond):
    t = fond.copie()
    t.rect(3, 9, 12, 15, "cristal", 2); t.rect(3, 9, 12, 10, "cristal", 3)
    t.rect(6, 4, 9, 8, "creme", 5)
    return t


def q_etal(fond):
    t = fond.copie()
    t.rect(1, 8, 14, 14, "corail", 1); t.rect(1, 6, 14, 8, "corail", 3)
    for (x, r) in ((3, "cristal"), (7, "creme"), (11, "corail")):
        t.rect(x, 4, x + 2, 6, r, 4)
    return t


def q_epave(fond):
    t = fond.copie()
    for y in range(6, 15):
        t.rect(1 + (14 - y) // 3, y, 14 - (14 - y) // 3, y, "bois", 1 if y % 3 else 2)
    t.rect(7, 0, 8, 6, "bois", 2)
    t.rect(9, 1, 13, 4, "toile", 1)
    return t


def q_bulles(fond):
    t = fond.copie()
    t.rect(5, 11, 10, 15, "roche", 2)
    for (cx, cy, r) in ((8, 7, 2), (6, 3, 1), (10, 2, 1)):
        for y in range(16):
            for x in range(16):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if r - 0.5 < d < r + 0.6:
                    t.met(x, y, "cristal", 4)
    return t


def q_ancre(fond):
    t = fond.copie()
    t.rect(7, 2, 8, 13, "fer", 2)
    t.rect(4, 4, 11, 4, "fer", 3)
    t.rect(3, 11, 12, 12, "fer", 2); t.rect(3, 9, 3, 11, "fer", 2); t.rect(12, 9, 12, 11, "fer", 2)
    t.met(7, 1, "fer", 4); t.met(8, 1, "fer", 4)
    return t


def q_oursin(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 9.5
            d = (dx * dx + dy * dy) ** 0.5
            if d < 3.5:
                t.met(x, y, "violet", 1)
            elif d < 6 and (x == 7 or x == 8 or y == 9 or y == 10 or abs(dx) == abs(dy)):
                t.met(x, y, "violet", 2)
    return t


def q_statue(fond):
    t = fond.copie()
    t.rect(4, 12, 11, 15, "cristal", 1)
    t.rect(6, 4, 9, 12, "cristal", 2); t.rect(5, 1, 10, 4, "cristal", 3)
    t.met(6, 2, "creme", 5); t.met(9, 2, "creme", 5)
    return t


def q_violet(fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 4 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "violet", 3 if (y % 3) else 4)
    return t


def q_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = y % 6 == 5 or (x + (y // 6) * 5) % 7 == 0
            t.met(x, y, "bleu", 1 if joint else 2)
    t.rect(0, 14, 15, 14, "corail", 2)
    return t


def q_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "bleu", 1 if (x * 3 + y) % 5 else 0)
    return t


def q_dalle():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "creme", 4 if (x // 8 + y // 8) % 2 else 5)
    return t


def q_perle(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 8.5) ** 2) ** 0.5
            if d < 6:
                t.met(x, y, "creme", 5 if d < 2.5 else 4)
    t.met(5, 6, "cristal", 4)
    return t


def q_marque(pleine, fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if 5.5 < d < 7:
                t.met(x, y, "corail", 3)
    return q_perle(t) if pleine else t


def q_conque(fond):
    t = fond.copie()
    for y in range(4, 14):
        w = 6 - abs(y - 9) // 2 - (1 if y < 6 else 0)
        t.rect(8 - w, y, 7 + w - (y % 2), y, "corail", 3 if y < 9 else 4)
    t.rect(4, 9, 6, 11, "creme", 5)
    return t


def o_sol(graine):
    """Terre sèche et craquelée du plateau."""
    t = Tuile()
    g = rnd(graine + 70)
    for y in range(16):
        for x in range(16):
            t.met(x, y, "gres", 3 if (x * 5 + y * 3 + graine) % 9 else 4)
    for _ in range(3):                                  # craquelures
        x, y = g.randrange(16), g.randrange(16)
        for k in range(6):
            t.met(x, y, "gres", 1)
            x = (x + g.choice((-1, 0, 1))) % 16
            y = (y + g.choice((0, 1))) % 16
    return t


def o_ble():
    """Blé desséché, grillé par la foudre : tiges fines et sombres sur la terre sèche."""
    t = o_sol(5)
    for x in range(1, 16, 3):
        for y in range(4 + (x % 2) * 2, 15):
            t.met(x, y, "gres", 1 if y > 8 else 2)
        t.met(x, 3 + (x % 2) * 2, "gres", 4)
        t.met(x + 1 if x < 15 else x, 4 + (x % 2) * 2, "gres", 4)
    return t


def o_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            strate = (y + (x // 6)) // 3
            t.met(x, y, "gres", (1, 2, 3, 2, 1)[strate % 5] if (x * 7 + y) % 11 else 0)
    return t


def o_mur_dessus():
    """Le dessus d'un muret de grès : plus sombre que le sol, avec des joints."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = (y % 8 == 7) or ((x + (8 if (y // 8) % 2 else 0)) % 16 == 15)
            t.met(x, y, "gres", 0 if joint else (2 if (x * 3 + y) % 7 else 1))
    return t


def o_nuages(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = ((x - 8 + graine * 3) ** 2 + (y - 8) ** 2 * 2) % 37
            t.met(x, y, "violet", 0 if v < 12 else 1)
    if graine:
        for (x, y) in ((4, 6), (5, 7), (4, 8), (5, 9)):
            t.met(x, y, "flamme", 4)
    return t


def o_deflecteur(slash, fond):
    t = fond.copie()
    t.rect(6, 11, 9, 15, "cuivre", 1)
    for k in range(13):
        x = 1 + k
        y = (13 - k) if slash else (1 + k)
        for e in range(-1, 2):
            t.met(x + e, y, "cuivre", 3 if e == 0 else 2)
        t.met(x, y - 1 if slash else y + 1, "cuivre", 4)
    return t


def o_pylone(fond):
    t = fond.copie()
    t.rect(7, 3, 8, 15, "cuivre", 2)
    t.rect(4, 13, 11, 15, "cuivre", 1)
    for (x, y) in ((5, 6), (10, 6), (5, 9), (10, 9)):
        t.met(x, y, "cuivre", 3)
    for (x, y) in ((7, 1), (8, 0), (6, 2), (9, 2)):
        t.met(x, y, "flamme", 4)
    return t


def o_tour(allumee, fond):
    t = fond.copie()
    t.rect(4, 4, 11, 15, "gres", 1)
    t.rect(5, 5, 10, 14, "gres", 2)
    t.rect(3, 2, 12, 4, "cuivre", 2)
    t.rect(7, 0, 8, 2, "cuivre", 3)
    for y in range(6, 14, 3):
        t.met(7, y, "flamme" if allumee else "cuivre", 4 if allumee else 4)
        t.met(8, y, "flamme" if allumee else "gres", 3)
    if allumee:
        for (x, y) in ((6, 0), (9, 0), (5, 1), (10, 1)):
            t.met(x, y, "flamme", 4)
    return t


def o_arc(vertical, fond):
    t = fond.copie()
    for i in range(16):
        o = (0, 1, 0, -1)[(i // 2) % 4]
        x, y = (7 + o, i) if vertical else (i, 7 + o)
        t.met(x, y, "flamme", 4)
        x2, y2 = (8 + o, i) if vertical else (i, 8 + o)
        t.met(x2, y2, "flamme", 3)
    return t


def o_sentinelle(fond):
    t = fond.copie()
    t.rect(5, 5, 10, 14, "cuivre", 1)
    t.rect(6, 6, 9, 13, "cuivre", 2)
    t.rect(4, 1, 11, 5, "cuivre", 2)
    t.met(6, 3, "flamme", 4); t.met(9, 3, "flamme", 4)
    t.rect(3, 7, 4, 12, "cuivre", 1); t.rect(11, 7, 12, 12, "cuivre", 1)
    t.rect(5, 14, 6, 15, "cuivre", 1); t.rect(9, 14, 10, 15, "cuivre", 1)
    t.met(7, 0, "flamme", 4); t.met(8, 0, "flamme", 3)
    return t


def s_cerf():
    """Le Cerf des sources, couché dans l'herbe, fatigué (blanc, bois dorés)."""
    t = herbe(143)
    for y in range(16):
        for x in range(16):
            if ((x - 8) / 6.5) ** 2 + ((y - 11) / 3.5) ** 2 < 1:       # le corps couché
                t.met(x, y, "creme", 4 if y < 11 else 3)
    for y in range(4, 10):                                          # le cou et la tête
        t.met(4, y, "creme", 4); t.met(5, y, "creme", 4)
    t.rect(2, 3, 5, 5, "creme", 4)
    t.met(2, 4, "noir", 0)                                          # l'œil, mi-clos
    for (x, y) in ((4, 2), (5, 1), (6, 0), (3, 1), (2, 0), (6, 2), (7, 1)):   # les bois
        t.met(x, y, "or", 3)
    t.rect(1, 14, 14, 14, "mousse", 1)
    return t


# --------------------------------------------------------------------------


# --- v0.37 : Glacebrume (chapitre 3, monde 2) ----------------------------------------------------
def w_neige(graine, traces=False):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            h = (x * 37 + y * 91 + graine * 13 + x * y * 7) % 23
            t.met(x, y, "neige", 2 if h == 0 else (4 if h == 5 else 3))
    if traces:
        for (x, y) in ((3, 2), (5, 6), (3, 10), (5, 14), (10, 3), (12, 7), (10, 11)):
            t.met(x, y, "neige", 1); t.met(x + 1, y, "neige", 1)
    return t


def w_chemin():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            h = (x * 29 + y * 53 + x * y * 3) % 11
            t.met(x, y, "neige", 1 if h == 0 else 2)
    for y in range(0, 16, 4):
        t.met((y * 3) % 16, y, "neige", 4)
    return t


def w_pont():
    t = w_eau(0)
    t.rect(0, 3, 15, 12, "glace", 3)
    t.rect(0, 3, 15, 3, "glace", 4); t.rect(0, 12, 15, 12, "glace", 2)
    for (x, y) in ((3, 6), (9, 8), (13, 5)):
        t.met(x, y, "glace", 4); t.met(x + 1, y + 1, "glace", 2)
    return t


def w_eau(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "eau", 0 if (x + y * 3 + graine * 7) % 11 else 1)
    for (x, y) in ((3 + graine * 6, 4), (11 - graine * 4, 12)):
        t.met(x % 16, y, "glace", 3); t.met((x + 1) % 16, y, "glace", 2)
    return t


def w_bord():
    t = w_eau(0)
    t.rect(0, 0, 15, 2, "neige", 3)
    for x in range(16):
        t.rect(x, 3, x, 3 + (x * 5) % 3, "glace", 2)
    return t


def w_sapin(fond, petit=False):
    t = fond.copie()
    haut, bas = (5, 13) if petit else (1, 13)
    for y in range(haut, bas):
        w = (y - haut) // 2 + 1
        t.rect(8 - w, y, 7 + w, y, "feuille", 1 if (y % 3) else 2)
        t.met(8 - w, y, "neige", 4); t.met(7 + w, y, "neige", 4)
    t.rect(7, bas, 8, 15, "bois", 1)
    return t


def w_rocher(fond):
    t = fond.copie()
    for y in range(5, 15):
        w = 6 - abs(y - 10) // 2
        t.rect(8 - w, y, 7 + w, y, "roche", 1 if y > 10 else 2)
    t.rect(4, 5, 11, 6, "neige", 4)
    return t


def w_chalet(fond):
    t = fond.copie()
    t.rect(2, 8, 13, 15, "bois", 2)
    for y in range(9, 16, 2):
        t.rect(2, y, 13, y, "bois", 1)
    for y in range(1, 8):
        w = y + 1
        t.rect(8 - w, y, 7 + w, y, "neige", 4 if y < 6 else 3)
    t.rect(6, 11, 9, 15, "bois", 0)
    t.rect(10, 10, 12, 12, "or", 3)
    return t


def w_lanterne(fond):
    t = fond.copie()
    t.rect(7, 6, 8, 15, "fer", 1)
    t.rect(5, 2, 10, 6, "fer", 2); t.rect(6, 3, 9, 5, "flamme", 3)
    return t


def w_socle(fond):
    t = fond.copie()
    t.rect(3, 9, 12, 15, "glace", 2); t.rect(3, 9, 12, 10, "glace", 4)
    t.rect(6, 4, 9, 8, "glace", 3)
    return t


def w_etal(fond):
    t = fond.copie()
    t.rect(1, 8, 14, 14, "bois", 1); t.rect(1, 6, 14, 8, "bois", 3)
    for (x, r) in ((3, "toile"), (7, "rouge"), (11, "glace")):
        t.rect(x, 4, x + 2, 6, r, 3)
    return t


def w_traineau(fond):
    t = fond.copie()
    t.rect(2, 7, 13, 11, "rouge", 2); t.rect(2, 7, 13, 7, "rouge", 3)
    t.rect(1, 13, 14, 13, "fer", 2); t.met(15, 12, "fer", 2); t.met(0, 12, "fer", 2)
    t.rect(4, 12, 4, 12, "fer", 1); t.rect(11, 12, 11, 12, "fer", 1)
    return t


def w_cairn(fond):
    t = fond.copie()
    for (cy, r) in ((12, 5), (8, 4), (4, 3)):
        t.rect(8 - r, cy - 1, 7 + r, cy + 1, "roche", 2 if r % 2 else 3)
    t.rect(6, 2, 9, 3, "neige", 4)
    return t


def w_glacon(fond):
    t = fond.copie()
    for (x0, h) in ((4, 10), (8, 13), (11, 8)):
        for y in range(15 - h, 15):
            w = (y - (15 - h)) // 4
            t.rect(x0 - w, y, x0 + w, y, "glace", 3 if y % 2 else 4)
    return t


def w_buisson(fond):
    t = fond.copie()
    for y in range(6, 15):
        w = 6 - abs(y - 10)
        if w > 0:
            t.rect(8 - w, y, 7 + w, y, "feuille", 1)
    for (x, y) in ((5, 7), (9, 8), (7, 11), (11, 12), (4, 12)):
        t.met(x, y, "neige", 4)
    return t


def w_statue(fond):
    t = fond.copie()
    t.rect(4, 12, 11, 15, "glace", 1)
    t.rect(6, 4, 9, 12, "glace", 3); t.rect(5, 1, 10, 4, "glace", 4)
    t.met(6, 2, "glace", 1); t.met(9, 2, "glace", 1)
    return t


def w_violet(fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 4 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "violet", 3 if (y % 3) else 4)
    return t


def w_totem(fond):
    t = fond.copie()
    t.rect(6, 1, 9, 15, "bois", 2)
    for y in (3, 8, 12):
        t.rect(5, y, 10, y + 1, "bois", 3); t.met(6, y, "glace", 4); t.met(9, y, "glace", 4)
    return t


def w_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = y % 6 == 5 or (x + (y // 6) * 5) % 7 == 0
            t.met(x, y, "glace", 1 if joint else 2)
    t.rect(0, 0, 15, 1, "neige", 4)
    return t


def w_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "neige", 3 if (x * 3 + y) % 5 else 2)
    return t


def w_glace():
    """Sol de glace lisse : les blocs y glissent."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "glace", 3)
    for k in range(4):
        t.met(2 + k, 3 + k, "glace", 4); t.met(9 + k, 9 + k, "glace", 4)
    t.met(12, 2, "glace", 2); t.met(4, 12, "glace", 2)
    return t


def w_bloc(fond):
    t = fond.copie()
    t.rect(2, 3, 13, 14, "glace", 2); t.rect(2, 3, 13, 4, "glace", 4)
    t.rect(2, 3, 2, 14, "glace", 3); t.rect(13, 3, 13, 14, "glace", 1)
    t.met(5, 7, "glace", 4); t.met(6, 8, "glace", 4)
    return t


def w_marque(pleine, fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if 5.5 < d < 7:
                t.met(x, y, "or", 3)
    return w_bloc(t) if pleine else t



# --- v0.38 : Rouages (chapitre 3, monde 3) -------------------------------------------------------
def h_tole(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "fer", 2 if (x * 3 + y * 5 + graine) % 17 else 3)
    t.rect(0, 15, 15, 15, "fer", 1); t.rect(15, 0, 15, 15, "fer", 1)
    for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)):
        t.met(x, y, "or", 3)
    return t


def h_grille():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "fer", 3 if (x % 4 == 0 or y % 4 == 0) else 2)
    return t


def h_rail():
    t = h_tole(3)
    t.rect(4, 0, 4, 15, "cuivre", 2); t.rect(11, 0, 11, 15, "cuivre", 2)
    for y in range(1, 16, 4):
        t.rect(3, y, 12, y + 1, "bois", 1)
    t.rect(4, 0, 4, 15, "cuivre", 3); t.rect(11, 0, 11, 15, "cuivre", 3)
    return t


def h_fosse(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "fer", 0)
    cx, cy = (5, 6) if graine == 0 else (11, 10)
    for y in range(16):
        for x in range(16):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if 3 < d < 5 or (d < 6.5 and ((x - cx) * 3 + (y - cy) * 2) % 5 == 0 and d > 4.5):
                t.met(x, y, "cuivre", 0)
    return t


def h_passerelle():
    t = h_fosse(0)
    t.rect(0, 3, 15, 12, "fer", 3)
    for x in range(0, 16, 3):
        t.rect(x, 4, x, 11, "fer", 2)
    t.rect(0, 3, 15, 3, "or", 2); t.rect(0, 12, 15, 12, "or", 2)
    return t


def h_bord():
    t = h_fosse(0)
    t.rect(0, 0, 15, 2, "fer", 2)
    t.rect(0, 3, 15, 3, "or", 1)
    return t


def h_engrenage(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            d = (dx * dx + dy * dy) ** 0.5
            import math as _m
            a = _m.atan2(dy, dx)
            dent = 6.8 if (int((a + _m.pi) / (_m.pi / 4)) % 2) else 5.6
            if d < dent:
                t.met(x, y, "cuivre", 2 if d > 4 else 3)
            if d < 1.8:
                t.met(x, y, "fer", 0)
    return t


def h_tuyaux(fond):
    t = fond.copie()
    t.rect(3, 0, 5, 15, "cuivre", 2); t.rect(3, 0, 3, 15, "cuivre", 3)
    t.rect(10, 4, 12, 15, "cuivre", 1); t.rect(5, 6, 10, 8, "cuivre", 2)
    for y in (2, 10):
        t.rect(2, y, 6, y + 1, "or", 2)
    return t


def h_caisse(fond, decor=False):
    t = fond.copie()
    t.rect(2, 3, 13, 14, "bois", 2); t.rect(2, 3, 13, 3, "bois", 3)
    t.rect(2, 3, 2, 14, "bois", 1); t.rect(13, 3, 13, 14, "bois", 1); t.rect(2, 14, 13, 14, "bois", 1)
    for k in range(10):
        t.met(3 + k, 4 + k, "bois", 1)
    if not decor:              # caisse à pousser : cerclée de métal, bien visible sur le parquet
        t.rect(2, 3, 13, 3, "fer", 3); t.rect(2, 14, 13, 14, "fer", 1)
        t.rect(2, 3, 2, 14, "fer", 2); t.rect(13, 3, 13, 14, "fer", 2)
        t.rect(2, 8, 13, 9, "fer", 3)
        t.rect(6, 7, 9, 10, "or", 3)
    return t


def h_atelier(fond):
    t = fond.copie()
    t.rect(1, 6, 14, 15, "brique", 2)
    t.rect(0, 3, 15, 6, "fer", 1); t.rect(2, 1, 4, 3, "fer", 2)
    t.rect(6, 10, 9, 15, "bois", 1)
    t.rect(10, 8, 13, 11, "or", 3); t.rect(2, 8, 4, 10, "or", 3)
    return t


def h_lampadaire(fond):
    t = fond.copie()
    t.rect(7, 5, 8, 15, "fer", 1); t.rect(5, 14, 10, 15, "fer", 1)
    t.rect(5, 1, 10, 5, "cuivre", 2); t.rect(6, 2, 9, 4, "flamme", 3)
    return t


def h_chaudiere(fond):
    t = fond.copie()
    t.rect(3, 4, 12, 15, "cuivre", 2); t.rect(3, 4, 12, 5, "cuivre", 3)
    t.rect(6, 9, 9, 12, "flamme", 2); t.rect(10, 0, 11, 4, "fer", 1)
    return t


def h_etabli(fond):
    t = fond.copie()
    t.rect(1, 7, 14, 9, "bois", 3); t.rect(2, 10, 3, 15, "bois", 1); t.rect(12, 10, 13, 15, "bois", 1)
    t.rect(4, 4, 6, 6, "fer", 3); t.rect(9, 5, 12, 6, "or", 3)
    return t


def h_automate(fond):
    t = fond.copie()
    t.rect(5, 2, 10, 6, "cuivre", 3); t.met(6, 4, "flamme", 3); t.met(9, 4, "flamme", 3)
    t.rect(4, 7, 11, 12, "cuivre", 2); t.rect(5, 13, 6, 15, "fer", 1); t.rect(9, 13, 10, 15, "fer", 1)
    t.rect(7, 8, 8, 10, "or", 3)
    return t


def h_event(fond):
    t = fond.copie()
    t.rect(5, 8, 10, 15, "fer", 1); t.rect(4, 7, 11, 8, "fer", 2)
    for (x, y) in ((7, 5), (9, 3), (6, 2), (8, 0)):
        t.rect(x, y, x + 1, y + 1, "neige" if "neige" in R else "cristal", 3)
    return t


def h_pendule(fond):
    t = fond.copie()
    t.rect(4, 1, 11, 15, "bois", 1); t.rect(5, 2, 10, 7, "creme", 5)
    t.met(7, 4, "fer", 0); t.met(8, 4, "fer", 0); t.met(7, 3, "fer", 0)
    t.rect(7, 8, 8, 12, "or", 3); t.rect(6, 12, 9, 13, "or", 3)
    return t


def h_ressort(fond):
    t = fond.copie()
    for y in range(3, 15):
        x = 5 + (y % 4) * 2 if (y // 4) % 2 == 0 else 11 - (y % 4) * 2
        t.rect(x, y, x + 1, y, "fer", 3)
    t.rect(4, 14, 11, 15, "fer", 1)
    return t


def h_statue(fond):
    t = fond.copie()
    t.rect(4, 12, 11, 15, "roche", 2)
    t.rect(6, 5, 9, 12, "cuivre", 2); t.rect(5, 1, 10, 5, "cuivre", 3)
    t.met(6, 3, "or", 4); t.met(9, 3, "or", 4)
    return t


def h_violet(fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 4 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "violet", 3 if (y % 3) else 4)
    return t


def h_cadran(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d < 7:
                t.met(x, y, "creme", 5 if d < 6 else 1)
    t.rect(7, 3, 8, 8, "fer", 0); t.rect(8, 7, 11, 8, "fer", 0)
    return t


def h_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "brique", 1 if (y % 4 == 3 or (x + (y // 4) * 4) % 8 == 0) else 2)
    t.rect(0, 0, 15, 1, "cuivre", 2)
    return t


def h_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "fer", 1 if (x + y) % 6 else 2)
    return t


def h_parquet():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "bois", 2 if (y // 4 + (x // 8)) % 2 else 3)
            if y % 4 == 3: t.met(x, y, "bois", 1)
    return t


def h_marque(pleine, fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            if (x in (1, 14) or y in (1, 14)) and 1 <= x <= 14 and 1 <= y <= 14:
                t.met(x, y, "or", 3 if (x + y) % 2 else 2)
    return h_caisse(t) if pleine else t



# --- v0.39 : le Marais des Lucioles (chapitre 3, monde 4) ------------------------------------------
def l_mousse(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            h = (x * 31 + y * 17 + graine * 7 + x * y) % 13
            t.met(x, y, "herbe", 1 if h == 0 else (3 if h == 4 else 2))
    return t


def l_vase():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            h = (x * 13 + y * 29 + x * y * 3) % 11
            t.met(x, y, "terre" if "terre" in R else "bois", 1 if h else 0)
    t.met(4, 5, "marais", 3); t.met(11, 10, "marais", 3)
    return t


def l_planches():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "bois", 1 if x % 5 == 4 else 2)
    for x in range(16):
        t.met(x, 3, "bois", 1); t.met(x, 12, "bois", 1)
    return t


def l_eau(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "marais", 1 if (x * 3 + y + graine * 5) % 9 else 2)
    t.met((5 + graine * 6) % 16, 4, "marais", 4); t.met((12 - graine * 5) % 16, 11, "marais", 3)
    return t


def l_pont():
    t = l_eau(0)
    t.rect(0, 3, 15, 12, "bois", 2)
    for x in range(0, 16, 3):
        t.rect(x, 3, x, 12, "bois", 1)
    t.rect(0, 3, 15, 3, "herbe", 3); t.rect(0, 12, 15, 12, "herbe", 3)
    return t


def l_bord():
    t = l_eau(0)
    t.rect(0, 0, 15, 2, "herbe", 2)
    for x in range(16):
        t.rect(x, 3, x, 3 + (x * 5) % 3, "herbe", 1)
    return t


def l_saule(fond):
    t = fond.copie()
    t.rect(7, 8, 8, 15, "bois", 1)
    for y in range(1, 15):
        for x in range(1, 15):
            d = ((x - 7.5) ** 2 + ((y - 5) * 1.3) ** 2) ** 0.5
            if d < 6.5 and (x + y * 3) % 4 != 0:
                t.met(x, y, "feuille", 2 if y < 6 else 1)
    for x in (2, 4, 11, 13):
        t.rect(x, 7, x, 13, "feuille", 2)
    return t


def l_roseaux(fond):
    t = fond.copie()
    for x0 in (3, 6, 9, 12):
        h = 9 + (x0 * 7) % 5
        t.rect(x0, 15 - h, x0, 15, "herbe", 4)
        t.rect(x0, 15 - h, x0, 15 - h + 2, "bois", 1)
    return t


def l_souche(fond):
    t = fond.copie()
    t.rect(3, 7, 12, 14, "bois", 1); t.rect(3, 6, 12, 8, "bois", 2)
    t.rect(5, 6, 10, 7, "bois", 3); t.met(9, 10, "herbe", 3); t.met(4, 12, "herbe", 3)
    return t


def l_cabane(fond):
    t = fond.copie()
    for x in (3, 12):
        t.rect(x, 11, x, 15, "bois", 1)
    t.rect(2, 5, 13, 11, "bois", 2)
    for y in range(0, 6):
        t.rect(7 - y - 1, y, 8 + y + 1, y, "herbe", 1 if y % 2 else 2)
    t.rect(6, 7, 9, 11, "bois", 0); t.rect(10, 7, 12, 9, "flamme", 3)
    return t


def l_lanterne(fond):
    t = fond.copie()
    t.rect(7, 4, 8, 15, "bois", 1); t.rect(4, 3, 11, 4, "bois", 1)
    t.rect(9, 5, 11, 9, "luciole", 3)
    return t


def l_socle(fond):
    t = fond.copie()
    t.rect(3, 9, 12, 15, "roche", 2); t.rect(3, 9, 12, 10, "roche", 3)
    t.rect(6, 5, 9, 8, "marais", 4)
    return t


def l_etal(fond):
    t = fond.copie()
    t.rect(1, 8, 14, 13, "bois", 2); t.rect(1, 6, 14, 8, "bois", 3)
    for (x, r) in ((3, "herbe"), (7, "rouge"), (11, "luciole")):
        t.rect(x, 4, x + 2, 6, r, 3)
    return t


def l_barque(fond):
    t = fond.copie()
    for y in range(6, 12):
        w = 7 - abs(y - 8)
        t.rect(8 - w, y, 7 + w, y, "bois", 2 if y < 9 else 1)
    t.rect(2, 6, 13, 6, "bois", 3)
    return t


def l_nenuphar(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 8.5) ** 2) ** 0.5
            if d < 6 and not (x > 7 and abs(y - 8.5) < 1):
                t.met(x, y, "herbe", 3 if d < 4 else 2)
    t.rect(5, 6, 6, 7, "rose" if "rose" in R else "rouge", 3)
    return t


def l_champi(fond):
    t = fond.copie()
    for (cx, cy) in ((5, 10), (11, 7)):
        t.rect(cx - 3, cy - 2, cx + 3, cy, "luciole", 2); t.rect(cx - 1, cy + 1, cx, cy + 5, "creme", 4)
    return t


def l_lucioles(fond):
    t = fond.copie()
    for y in range(6, 15):
        w = 6 - abs(y - 10)
        if w > 0:
            t.rect(8 - w, y, 7 + w, y, "feuille", 1)
    for (x, y) in ((4, 3), (10, 2), (13, 6), (2, 8), (8, 5)):
        t.met(x, y, "luciole", 4)
    return t


def l_totem(fond):
    t = fond.copie()
    t.rect(6, 1, 9, 15, "bois", 2)
    for y in (3, 8, 12):
        t.rect(5, y, 10, y + 1, "bois", 3); t.met(6, y, "luciole", 4); t.met(9, y, "luciole", 4)
    return t


def l_violet(fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 4 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "violet", 3 if (y % 3) else 4)
    return t


def l_lanterne_pierre(fond):
    t = fond.copie()
    t.rect(5, 11, 10, 15, "roche", 2); t.rect(6, 4, 9, 11, "roche", 3); t.rect(4, 2, 11, 4, "roche", 2)
    t.rect(7, 6, 8, 8, "luciole", 3)
    return t


def l_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "bois", 1 if (x % 4 == 0 or y % 7 == 6) else 2)
    t.rect(0, 0, 15, 1, "herbe", 2)
    return t


def l_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "herbe", 1 if (x * 3 + y) % 5 else 2)
    return t


def l_tronc(fond):
    t = fond.copie()
    t.rect(1, 5, 14, 11, "bois", 2); t.rect(1, 5, 14, 5, "bois", 3); t.rect(1, 11, 14, 11, "bois", 1)
    for y in range(6, 11):
        t.met(1, y, "creme", 4); t.met(14, y, "creme", 4)
    t.met(7, 7, "bois", 1); t.met(9, 9, "bois", 1)
    return t


def l_marque(pleine, fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if 5.5 < d < 7:
                t.met(x, y, "luciole", 3)
    return l_tronc(t) if pleine else t



# --- v0.40 : la Jungle des Titans (chapitre 3, monde 5) --------------------------------------------
def i_herbe(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            h = (x * 19 + y * 41 + graine * 11 + x * y * 5) % 17
            t.met(x, y, "herbe", 4 if h == 0 else (2 if h == 7 else 3))
    return t


def i_feuilles():
    t = i_herbe(2)
    for (x, y, c) in ((3, 3, "feuille"), (10, 5, "or"), (6, 11, "feuille"), (12, 12, "rouge"), (1, 8, "or")):
        t.rect(x, y, x + 2, y + 1, c, 3)
    return t


def i_dalles():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = y % 8 == 7 or (x + (4 if (y // 8) % 2 else 0)) % 8 == 7
            t.met(x, y, "roche", 1 if joint else 3)
    t.met(2, 2, "herbe", 3); t.met(12, 10, "herbe", 3); t.met(13, 10, "herbe", 4)
    return t


def i_eau(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "eau", 2 if (x * 2 + y + graine * 7) % 10 else 3)
    t.met((4 + graine * 6) % 16, 5, "eau", 4)
    return t


def i_pont():
    t = i_eau(0)
    t.rect(0, 4, 15, 11, "bois", 2)
    for x in range(0, 16, 2):
        t.rect(x, 4, x, 11, "bois", 1 if x % 4 else 3)
    t.rect(0, 3, 15, 3, "toile", 1); t.rect(0, 12, 15, 12, "toile", 1)
    return t


def i_bord():
    t = i_eau(0)
    t.rect(0, 0, 15, 2, "herbe", 3)
    for x in range(16):
        t.rect(x, 3, x, 3 + (x * 7) % 3, "herbe", 2)
    return t


def i_arbre(fond):
    t = fond.copie()
    t.rect(6, 8, 9, 15, "bois", 1); t.rect(5, 14, 10, 15, "bois", 1)
    for y in range(0, 10):
        for x in range(16):
            d = ((x - 7.5) ** 2 + ((y - 4) * 1.4) ** 2) ** 0.5
            if d < 7.5:
                t.met(x, y, "feuille", 3 if (x + y) % 5 else 4)
    t.rect(3, 5, 3, 12, "feuille", 2); t.rect(12, 6, 12, 13, "feuille", 2)
    return t


def i_fougere(fond):
    t = fond.copie()
    for k, (x0, d) in enumerate(((7, -1), (8, 1), (5, -1), (10, 1))):
        for i in range(9):
            t.met(x0 + d * i // 2, 14 - i, "feuille", 4 if i % 2 else 3)
            t.met(x0 + d * i // 2 + d, 14 - i, "feuille", 2)
    return t


def i_rocher(fond):
    t = fond.copie()
    for y in range(5, 15):
        w = 6 - abs(y - 10) // 2
        t.rect(8 - w, y, 7 + w, y, "roche", 2 if y > 9 else 3)
    t.rect(4, 5, 9, 7, "herbe", 3)
    return t


def i_hutte(fond):
    t = fond.copie()
    t.rect(3, 8, 12, 15, "bois", 2)
    for y in range(1, 9):
        w = y
        t.rect(8 - w, y, 7 + w, y, "or", 2 if y % 2 else 1)
    t.rect(6, 10, 9, 15, "bois", 0)
    return t


def i_torche(fond):
    t = fond.copie()
    t.rect(7, 6, 8, 15, "bois", 1)
    t.rect(6, 4, 9, 6, "bois", 2); t.rect(6, 1, 9, 4, "flamme", 3)
    return t


def i_socle(fond):
    t = fond.copie()
    t.rect(3, 9, 12, 15, "roche", 2); t.rect(3, 9, 12, 10, "roche", 3)
    t.rect(6, 4, 9, 8, "eau", 3)
    return t


def i_etal(fond):
    t = fond.copie()
    t.rect(1, 8, 14, 13, "bois", 2); t.rect(1, 6, 14, 8, "or", 2)
    for (x, r) in ((3, "rouge"), (7, "or"), (11, "feuille")):
        t.rect(x, 4, x + 2, 6, r, 3)
    return t


def i_tete(fond):
    """Tête de titan tombée, couverte de mousse."""
    t = fond.copie()
    t.rect(2, 2, 13, 14, "roche", 2); t.rect(2, 2, 13, 3, "roche", 3)
    t.rect(4, 6, 6, 7, "roche", 0); t.rect(9, 6, 11, 7, "roche", 0)
    t.rect(6, 11, 9, 11, "roche", 1)
    t.rect(2, 2, 7, 4, "herbe", 3); t.met(12, 12, "herbe", 3)
    return t


def i_fleur(fond):
    t = fond.copie()
    for (dx, dy) in ((0, -4), (4, 0), (0, 4), (-4, 0), (3, -3), (3, 3), (-3, 3), (-3, -3)):
        t.rect(7 + dx - 1, 8 + dy - 1, 7 + dx + 1, 8 + dy + 1, "rouge", 3)
    t.rect(6, 7, 8, 9, "or", 3)
    return t


def i_colonne(fond):
    t = fond.copie()
    t.rect(5, 3, 10, 15, "roche", 3); t.rect(4, 13, 11, 15, "roche", 2)
    t.rect(5, 3, 7, 4, "roche", 1); t.rect(9, 6, 9, 12, "roche", 2)
    t.rect(4, 7, 5, 12, "feuille", 3)
    return t


def i_buisson(fond):
    t = fond.copie()
    for y in range(5, 15):
        w = 7 - abs(y - 10)
        if w > 0:
            t.rect(8 - w, y, 7 + w, y, "feuille", 2 if y % 2 else 3)
    t.met(5, 8, "rouge", 3); t.met(10, 10, "rouge", 3)
    return t


def i_statue(fond):
    t = fond.copie()
    t.rect(4, 12, 11, 15, "roche", 2)
    t.rect(5, 4, 10, 12, "roche", 3); t.rect(6, 1, 9, 4, "roche", 3)
    t.met(6, 2, "or", 3); t.met(9, 2, "or", 3)
    t.rect(4, 5, 4, 9, "feuille", 3)
    return t


def i_violet(fond):
    t = fond.copie()
    for y in range(2, 15):
        w = 4 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "violet", 3 if (y % 3) else 4)
    return t


def i_fresque(fond):
    t = fond.copie()
    t.rect(2, 2, 13, 14, "roche", 3); t.rect(2, 2, 13, 2, "roche", 2)
    for (x, y) in ((4, 5), (7, 5), (10, 5), (4, 9), (10, 9)):
        t.rect(x, y, x + 1, y + 1, "roche", 1)
    t.rect(6, 9, 9, 11, "or", 2)
    return t


def i_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = y % 8 == 7 or (x + (y // 8) * 4) % 8 == 0
            t.met(x, y, "roche", 1 if joint else 2)
    t.rect(0, 0, 15, 1, "herbe", 3)
    for y in (3, 9):
        t.met((y * 5) % 16, y, "feuille", 3)
    return t


def i_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "herbe", 2 if (x * 3 + y) % 5 else 3)
    return t


def i_temple():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "roche", 2 if (x // 8 + y // 8) % 2 else 3)
            if x % 8 == 7 or y % 8 == 7: t.met(x, y, "roche", 1)
    return t


def i_bloc(fond):
    t = fond.copie()
    t.rect(2, 3, 13, 14, "roche", 3); t.rect(2, 3, 13, 4, "roche", 4 if len(R["roche"]) > 4 else 3)
    t.rect(2, 14, 13, 14, "roche", 1); t.rect(13, 3, 13, 14, "roche", 1)
    t.rect(6, 7, 9, 10, "or", 2)
    return t


def i_marque(pleine, fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if 5.5 < d < 7:
                t.met(x, y, "or", 3)
    return i_bloc(t) if pleine else t



# --- v0.41 : les Canyons Rouges (chapitre 3, monde 6) ----------------------------------------------
def d_sol(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            h = (x * 23 + y * 47 + graine * 13 + x * y * 3) % 29
            t.met(x, y, "canyon", 4 if h == 0 else (2 if h == 9 else 3))
    return t


def d_cailloux():
    t = d_sol(3)
    for (x, y, w) in ((3, 4, 2), (10, 3, 1), (7, 9, 2), (12, 12, 2), (2, 13, 1)):
        t.rect(x, y, x + w, y + 1, "canyon", 1); t.rect(x, y, x + w, y, "canyon", 5)
    return t


def d_piste():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            h = (x * 13 + y * 31 + x * y) % 19
            t.met(x, y, "canyon", 5 if h in (0, 7) else 4)
    return t


def d_ravin(graine):
    """Le vide : des strates de roche de plus en plus sombres."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            onde = (x + graine * 5) // 5 % 2
            t.met(x, y, "canyon", 1 if (y + onde + graine * 3) % 8 == 0 else 0)
    return t


def d_bord():
    t = d_ravin(0)
    t.rect(0, 0, 15, 1, "canyon", 3)
    for x in range(16):
        bas = 6 + (x * 5) % 4
        t.rect(x, 2, x, bas, "canyon", 2)
        t.rect(x, 5, x, 5, "canyon", 1)
        t.met(x, bas, "canyon", 1)
    return t


def d_pont():
    t = d_ravin(0)
    t.rect(0, 4, 15, 11, "bois", 4)
    for x in range(0, 16, 4):
        t.rect(x, 4, x, 11, "bois", 1); t.rect(x + 1, 4, x + 1, 11, "bois", 5)
    t.rect(0, 2, 15, 2, "toile", 1); t.rect(0, 13, 15, 13, "toile", 1)
    for x in (2, 10):
        t.rect(x, 2, x, 4, "toile", 0); t.rect(x, 11, x, 13, "toile", 0)
    return t


def d_ombre(t, x0, x1, y):
    t.rect(x0, y, x1, y, "canyon", 2)


def d_cactus(fond):
    t = fond.copie()
    d_ombre(t, 4, 12, 15)
    t.rect(6, 1, 9, 15, "feuille", 2); t.rect(7, 1, 7, 15, "feuille", 4); t.rect(9, 2, 9, 15, "feuille", 1)
    t.rect(2, 5, 4, 9, "feuille", 2); t.rect(3, 5, 3, 8, "feuille", 4); t.rect(4, 8, 6, 10, "feuille", 2)
    t.rect(11, 3, 13, 7, "feuille", 2); t.rect(12, 3, 12, 6, "feuille", 4); t.rect(9, 6, 11, 8, "feuille", 2)
    t.rect(7, 0, 8, 1, "rouge", 4)
    return t


def d_herbes(fond):
    t = fond.copie()
    for (x0, h, d) in ((4, 7, -1), (6, 10, 0), (8, 11, 1), (10, 9, 0), (12, 6, 1)):
        for i in range(h):
            t.met(min(15, max(0, x0 + d * (i // 3))), 14 - i, "or", 2 if i < h - 3 else 3)
    d_ombre(t, 3, 13, 15)
    return t


def d_rocher(fond):
    """Un pilier de roche en strates."""
    t = fond.copie()
    for y in range(2, 15):
        w = 4 + (1 if y in (5, 6, 10, 11) else 0) + (1 if y > 11 else 0)
        t.rect(8 - w, y, 7 + w, y, "canyon", 2 if (y // 2) % 2 else 3)
        t.met(7 + w, y, "canyon", 1); t.met(8 - w, y, "canyon", 4)
    t.rect(4, 2, 11, 2, "canyon", 5)
    d_ombre(t, 2, 13, 15)
    return t


def d_tente(fond):
    t = fond.copie()
    for y in range(1, 15):
        w = 1 + y // 2
        for x in range(8 - w, 8 + w):
            bande = (abs(x - 7) + y // 6) // 2 % 2
            t.met(x, y, "toile" if bande else "rouge", 2 if bande else 3)
        t.met(8 - w, y, "bois", 1); t.met(7 + w, y, "bois", 1)
    for y in range(8, 15):
        w = (y - 7) // 2
        t.rect(7 - w, y, 8 + w, y, "bois", 0)
    t.rect(7, 0, 8, 1, "bois", 3)
    d_ombre(t, 1, 14, 15)
    return t


def d_fanion(fond):
    t = fond.copie()
    t.rect(4, 1, 5, 15, "bois", 3); t.rect(5, 1, 5, 15, "bois", 1)
    for x in range(6, 15):
        h = 5 - (x - 6) // 3
        y0 = 2 + (1 if (x // 3) % 2 else 0)
        t.rect(x, y0, x, y0 + h, "or" if x % 6 < 3 else "rouge", 3)
    return t


def d_socle(fond):
    t = fond.copie()
    t.rect(2, 10, 13, 15, "canyon", 2); t.rect(2, 10, 13, 10, "canyon", 5); t.rect(2, 15, 13, 15, "canyon", 1)
    t.rect(4, 6, 11, 9, "canyon", 3); t.rect(4, 6, 11, 6, "canyon", 5)
    t.rect(6, 7, 9, 8, "eau", 3)
    return t


def d_etal(fond):
    t = fond.copie()
    t.rect(1, 9, 14, 14, "bois", 3); t.rect(1, 14, 14, 14, "bois", 1)
    for x in range(1, 15):
        t.rect(x, 1, x, 4, "toile" if (x // 2) % 2 else "rouge", 2)
    t.rect(1, 5, 1, 9, "bois", 1); t.rect(14, 5, 14, 9, "bois", 1)
    for (x, r) in ((3, "violet"), (7, "or"), (11, "rouge")):
        t.rect(x, 7, x + 1, 8, r, 3)
    return t


def d_chariot(fond):
    t = fond.copie()
    t.rect(1, 2, 14, 8, "toile", 2); t.rect(2, 1, 13, 1, "toile", 3); t.rect(1, 8, 14, 11, "bois", 3)
    for x in (4, 8, 12):
        t.rect(x, 1, x, 8, "toile", 1)
    for cx in (4, 11):
        for y in range(9, 16):
            for x in range(cx - 3, cx + 4):
                d = ((x - cx) ** 2 + (y - 12) ** 2) ** 0.5
                if d < 3.4:
                    t.met(x, y, "bois", 1 if d > 2.2 or d < 0.8 else 5)
    return t


def d_cerf_volant(fond):
    t = fond.copie()
    for y in range(0, 11):
        w = y if y < 5 else 10 - y
        w = min(w, 5)
        for x in range(8 - w, 8 + w):
            t.met(x, y, "rouge" if (x < 8) == (y < 5) else "or", 4 if x < 8 else 3)
    for (x, y) in ((8, 11), (9, 12), (9, 13), (8, 14), (7, 15)):
        t.met(x, y, "bois", 1)
    t.rect(10, 12, 11, 12, "rouge", 4); t.rect(6, 14, 7, 14, "or", 3)
    return t


def d_girouette(fond):
    t = fond.copie()
    t.rect(7, 5, 8, 15, "fer", 1); t.rect(5, 14, 10, 15, "canyon", 1)
    t.rect(1, 4, 13, 5, "or", 3); t.rect(1, 5, 13, 5, "or", 2)
    for k in range(4):
        t.rect(12 + k // 2, 2 + k, 12 + k // 2, 7 - k, "or", 4)
    t.rect(1, 2, 3, 7, "or", 2)
    t.rect(7, 1, 8, 3, "or", 4)
    return t


def d_os(fond):
    """Des côtes géantes, blanchies par le soleil."""
    t = fond.copie()
    t.rect(1, 13, 14, 14, "creme", 3)
    for x in (2, 6, 10, 13):
        for y in range(3, 14):
            dx = (y - 8) ** 2 // 14
            t.met(min(15, x + dx // 2), y, "creme", 5); t.met(min(15, x + dx // 2 + 1), y, "creme", 2)
    return t


def d_totem(fond):
    t = fond.copie()
    t.rect(4, 13, 11, 15, "canyon", 1)
    t.rect(5, 1, 10, 13, "canyon", 4); t.rect(10, 1, 10, 13, "canyon", 2); t.rect(5, 1, 5, 13, "canyon", 5)
    for y in (3, 8):
        t.rect(6, y, 6, y + 1, "canyon", 0); t.rect(9, y, 9, y + 1, "canyon", 0)
        t.rect(6, y + 3, 9, y + 3, "canyon", 0)
    t.rect(2, 5, 4, 6, "or", 3); t.rect(11, 5, 13, 6, "or", 2)
    return t


def d_violet(fond):
    t = fond.copie()
    for y in range(1, 15):
        w = 5 - abs(y - 8) // 2
        t.rect(8 - w, y, 7 + w, y, "violet", 3 if (y % 3) else 4)
    t.rect(6, 4, 7, 9, "violet", 5)
    return t


def d_cloche(fond):
    t = fond.copie()
    t.rect(1, 1, 2, 15, "bois", 3); t.rect(13, 1, 14, 15, "bois", 1); t.rect(1, 1, 14, 2, "bois", 4)
    for y in range(4, 12):
        w = 2 + (y - 4) // 2
        t.rect(8 - w, y, 7 + w, y, "or", 3); t.met(7 + w, y, "or", 1); t.met(8 - w + 1, y, "or", 4)
    t.rect(3, 11, 12, 12, "or", 2); t.rect(7, 13, 8, 14, "or", 1); t.rect(7, 2, 8, 4, "fer", 1)
    return t


def d_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            onde = 1 if (x // 4) % 2 else 0
            t.met(x, y, "canyon", (3, 3, 2, 2, 1, 2, 2, 3)[(y + onde) % 8])
    t.rect(0, 0, 15, 0, "canyon", 5)
    return t


def d_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "canyon", 1 if (x * 7 + y * 11 + x * y) % 13 else 2)
    return t


def d_dalle():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = x % 16 == 15 or y % 16 == 15
            t.met(x, y, "gres", 2 if joint else (4 if (x * 5 + y * 3 + x * y) % 23 == 0 else 3))
    t.rect(6, 6, 9, 9, "gres", 2); t.rect(7, 7, 8, 8, "gres", 4)
    return t


def d_vent(sens):
    """Couloir de vent au-dessus du vide : des chevrons qui défilent (couleurs animées)."""
    t = d_ravin(0)
    for y in range(16):
        for x in range(16):
            a, b = {"E": (x, y), "O": (15 - x, y), "S": (y, x), "N": (15 - y, x)}[sens]
            k = (a + abs(2 * b - 15) // 2) % 16
            if 1 <= b <= 14 and k % 5 < 2 and k < 15:
                t.met(x, y, "vent", (k // 5) % 3)
    return t


def sur_sol(t, fond, sol):
    """La même tuile de décor, posée sur un autre sol (les pixels du fond d'origine sont remplacés)."""
    v = Tuile()
    for y in range(16):
        for x in range(16):
            v.p[y][x] = sol.p[y][x] if t.p[y][x] == fond.p[y][x] else t.p[y][x]
    return v


# --- v0.37 : ponts dans les deux sens, et ponts larges -----------------------------------------
# Les tuiles de pont étaient toutes dessinées « horizontales » (un tablier entre deux bandes d'eau) :
# un pont vertical, ou deux rangées de pont l'une sur l'autre, faisaient des rayures bizarres.
# On dérive de chaque tuile de pont : sa version verticale, et un tablier « plein » (sans bandes
# d'eau) pour les ponts larges, dans les deux sens. Le jeu choisit selon les cases voisines.
def pont_tourne(t):
    v = Tuile()
    for y in range(16):
        for x in range(16):
            v.p[y][x] = t.p[15 - x][y]
    return v


def pont_large(t):
    """Tablier plein : on répète la partie centrale (lignes 4 à 11) sur toute la hauteur."""
    v = Tuile()
    for y in range(16):
        v.p[y] = t.p[4 + (y % 8)][:]
    return v


def ponts_derives(tuiles, base, nom_v=None):
    h = tuiles[base]
    tuiles[nom_v or base + "_V"] = pont_tourne(h)
    tuiles[base + "_LH"] = pont_large(h)
    tuiles[base + "_LV"] = pont_tourne(pont_large(h))


# ---------------------------------------------------------------------------
# v0.43 : la Geôle d'Obsidienne (verre noir poli, lueurs violettes, chaînes)
# ---------------------------------------------------------------------------
def p_sol(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            joint = x in (0,) or y in (0,)
            reflet = (x + y + graine * 5) % 16 in (5, 6)
            t.met(x, y, "obsidienne", 1 if joint else 3 if reflet and 2 < x < 13 and 2 < y < 13 else 2)
    if graine:
        for (x, y) in ((4, 11), (5, 10), (6, 10), (11, 4)): t.met(x, y, "obsidienne", 4)
    return t


def p_fissure():
    t = p_sol(0)
    for (x, y) in ((2, 3), (3, 4), (4, 4), (5, 5), (6, 6), (6, 7), (7, 8), (8, 8), (9, 9), (10, 11), (11, 12), (8, 6), (9, 5), (10, 4)):
        t.met(x, y, "obsidienne", 0); t.met(x + 1, y, "obsidienne", 4)
    return t


def p_allee():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "obsidienne", 2 if x % 8 == 0 or y % 8 == 0 else 3 if (x // 8 + y // 8) % 2 else 4)
    return t


def p_vide(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x * 7 + y * 13 + graine * 29 + x * y) % 37
            t.met(x, y, "ombre" if v < 2 + graine * 3 else "obsidienne", 1 if v < 2 + graine * 3 else 0)
    return t


def p_bord():
    t = p_vide(0)
    for x in range(16):
        bas = 7 + (x * 7 + x // 3) % 5
        t.rect(x, 0, x, bas, "obsidienne", 1)
        if x % 4 == 1: t.rect(x, 2, x, bas - 2, "obsidienne", 3)
    t.rect(0, 0, 15, 0, "obsidienne", 5); t.rect(0, 1, 15, 1, "obsidienne", 3)
    return t


def p_pont():
    t = p_vide(0)
    t.rect(0, 4, 15, 11, "fer", 2)
    for x in range(0, 16, 4):
        t.rect(x, 4, x, 11, "fer", 0); t.rect(x + 2, 6, x + 2, 9, "fer", 1)
    t.rect(0, 3, 15, 3, "fer", 4); t.rect(0, 12, 15, 12, "fer", 3)
    return t


def p_socle_bas(t):
    t.rect(3, 14, 12, 15, "obsidienne", 0)


def p_colonne(fond):
    t = fond.copie(); p_socle_bas(t)
    t.rect(4, 1, 11, 14, "obsidienne", 3); t.rect(5, 1, 6, 14, "obsidienne", 5); t.rect(10, 1, 11, 14, "obsidienne", 1)
    t.rect(3, 0, 12, 2, "obsidienne", 4); t.rect(3, 12, 12, 14, "obsidienne", 4); t.rect(3, 0, 12, 0, "obsidienne", 5)
    t.rect(8, 5, 8, 9, "ombre", 4)
    return t


def p_eclats(fond):
    t = fond.copie()
    for (x, h, c) in ((4, 5, 4), (7, 9, 5), (10, 6, 4), (12, 3, 3)):
        for k in range(h):
            t.rect(x - (0 if k > h - 3 else 1), 14 - k, x, 14 - k, "obsidienne", c)
            t.met(x + 1, 14 - k, "obsidienne", 1)
    return t


def p_bloc_brise(fond):
    t = fond.copie()
    for y in range(6, 15):
        w = 5 if y > 9 else 3
        t.rect(8 - w, y, 7 + w, y, "obsidienne", 3)
        t.met(7 + w, y, "obsidienne", 1); t.met(8 - w, y, "obsidienne", 5)
    t.rect(5, 6, 10, 6, "obsidienne", 5); t.rect(3, 10, 12, 10, "obsidienne", 4); p_socle_bas(t)
    return t


def p_lanterne(fond):
    t = fond.copie(); p_socle_bas(t)
    t.rect(7, 8, 8, 14, "fer", 2); t.rect(5, 1, 10, 8, "fer", 1); t.rect(6, 2, 9, 7, "barriere", 3); t.rect(7, 3, 8, 6, "barriere", 5)
    t.rect(5, 0, 10, 0, "fer", 3)
    return t


def p_socle(fond):
    t = fond.copie()
    t.rect(2, 10, 13, 15, "obsidienne", 3); t.rect(2, 10, 13, 10, "obsidienne", 5); t.rect(2, 15, 13, 15, "obsidienne", 0)
    t.rect(4, 6, 11, 9, "obsidienne", 4); t.rect(4, 6, 11, 6, "obsidienne", 5); t.rect(6, 7, 9, 8, "barriere", 4)
    return t


def p_serrure(fond):
    t = fond.copie()
    t.rect(2, 1, 13, 14, "fer", 1); t.rect(3, 2, 12, 13, "fer", 3); t.rect(3, 2, 12, 2, "fer", 4)
    t.rect(6, 5, 9, 8, "barriere", 4); t.rect(7, 8, 8, 11, "barriere", 5)
    return t


def p_chaines(fond):
    t = fond.copie()
    for x in (3, 8, 12):
        for y in range(0, 14 if x == 8 else 10):
            t.met(x, y, "fer", 4 if y % 3 else 1); t.met(x + 1, y, "fer", 2 if y % 3 else 0)
    t.rect(6, 12, 11, 14, "fer", 3); t.rect(7, 13, 10, 13, "fer", 0)
    return t


def p_cage(fond):
    t = fond.copie(); p_socle_bas(t)
    t.rect(2, 2, 13, 14, "obsidienne", 0)
    for x in (2, 5, 8, 11, 13): t.rect(x, 2, x, 14, "fer", 3)
    t.rect(2, 1, 13, 2, "fer", 4); t.rect(2, 13, 13, 14, "fer", 2)
    return t


def p_fers(fond):
    t = fond.copie()
    for (cx, cy) in ((5, 7), (10, 10)):
        for k in range(12):
            import math as M
            t.met(round(cx + 2.6 * M.cos(k * .52)), round(cy + 2.2 * M.sin(k * .52)), "fer", 4 if k > 6 else 2)
    t.met(7, 9, "fer", 3); t.met(8, 9, "fer", 3)
    return t


def p_statue(fond):
    t = fond.copie(); p_socle_bas(t)
    t.rect(4, 11, 11, 14, "obsidienne", 3); t.rect(4, 11, 11, 11, "obsidienne", 5)
    t.rect(5, 5, 10, 10, "obsidienne", 4); t.rect(10, 5, 10, 10, "obsidienne", 1); t.rect(6, 1, 9, 5, "obsidienne", 4)
    t.rect(7, 3, 8, 3, "barriere", 4)
    t.rect(3, 4, 4, 9, "obsidienne", 3); t.rect(11, 4, 12, 9, "obsidienne", 2)
    return t


def p_stele(fond):
    t = fond.copie(); p_socle_bas(t)
    t.rect(3, 2, 12, 14, "obsidienne", 3); t.rect(3, 2, 12, 2, "obsidienne", 5); t.rect(12, 3, 12, 14, "obsidienne", 1)
    for (y, a, b) in ((5, 5, 10), (7, 5, 8), (9, 5, 10), (11, 6, 9)): t.rect(a, y, b, y, "rune", 1)
    return t


def p_cellule():
    t = Tuile(); t.rect(0, 0, 15, 15, "obsidienne", 0)
    for x in (1, 4, 7, 10, 13): t.rect(x, 0, x + 1, 15, "fer", 2); t.rect(x, 0, x, 15, "fer", 4)
    t.rect(0, 0, 15, 1, "obsidienne", 3); t.rect(0, 7, 15, 8, "fer", 1); t.rect(6, 6, 9, 10, "fer", 3); t.met(7, 8, "obsidienne", 0)
    return t


def p_oeil(fond):
    """Un œil de surveillance : un globe posé sur un pied."""
    t = fond.copie(); p_socle_bas(t)
    t.rect(6, 11, 9, 14, "fer", 2)
    for y in range(1, 12):
        for x in range(2, 14):
            d = ((x - 7.5) ** 2 + (y - 6) ** 2) ** .5
            if d < 5.6: t.met(x, y, "draps" if d > 3 else "barriere" if d > 1.4 else "noir", 3 if d > 3 else 3 if d > 1.4 else 0)
            elif d < 6.2: t.met(x, y, "obsidienne", 0)
    return t


def p_regard(fond):
    """Une dalle balayée par un œil : lueur violette bien visible."""
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            if (x + y) % 2 == 0 or (x // 4 + y // 4) % 2 == 0: t.met(x, y, "barriere", 1 if (x + y) % 4 else 2)
    return t


def p_mur_face():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            dec = 8 if (y // 8) % 2 else 0
            j = y % 8 == 7 or (x + dec) % 16 == 15
            t.met(x, y, "obsidienne", 0 if j else 4 if y % 8 == 0 else 3 if (x + dec) % 16 < 3 else 2)
    t.rect(0, 14, 15, 15, "obsidienne", 0)
    return t


def p_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "obsidienne", 1 if (x * 5 + y * 3) % 23 else 2)
    return t


def p_damier():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "obsidienne", (4 if (x // 8 + y // 8) % 2 else 1) - (1 if x % 8 == 7 and (x // 8 + y // 8) % 2 else 0))
    return t


def p_bloc(fond):
    t = fond.copie()
    t.rect(1, 2, 14, 14, "obsidienne", 4); t.rect(1, 2, 14, 3, "obsidienne", 5); t.rect(13, 3, 14, 14, "obsidienne", 2); t.rect(1, 13, 14, 14, "obsidienne", 1)
    t.rect(5, 6, 10, 10, "ombre", 3); t.rect(6, 7, 9, 9, "ombre", 4)
    return t


def p_marque(fond, plein):
    t = fond.copie()
    for (a, b, c, d) in ((2, 2, 13, 3), (2, 12, 13, 13), (2, 2, 3, 13), (12, 2, 13, 13)): t.rect(a, b, c, d, "barriere", 4 if plein else 1)
    if plein:
        b = p_bloc(fond)
        for y in range(4, 12):
            for x in range(4, 12): t.p[y][x] = b.p[y][x]
    return t


def coin_rond(t, vide, coin, r=6):
    """v0.42 : la même tuile avec un coin arrondi qui laisse voir `vide`."""
    v = t.copie()
    for y in range(16):
        for x in range(16):
            a = x if "G" in coin else 15 - x
            b = y if "H" in coin else 15 - y
            if a < r and b < r:
                d = ((r - .5 - a) ** 2 + (r - .5 - b) ** 2) ** .5
                if d > r - .2: v.p[y][x] = vide.p[y][x]
                elif d > r - 1.3: v.decaler(x, y, -1)
    return v


# ---------------------------------------------------------------------------
# v0.44 : les Moissons d'Or (chapitre 4, monde 1) : prés roussis, mer de blé, pommiers
# ---------------------------------------------------------------------------
def z_pre(graine):
    t = Tuile(); g = rnd(4400 + graine)
    for y in range(16):
        for x in range(16):
            v = g.random(); t.met(x, y, "mousse", 2 if v < .1 else 4 if v < .24 else 3)
    for _ in range(8):
        x, y = g.randrange(1, 15), g.randrange(3, 15)
        t.met(x, y, "or", 2); t.met(x, y - 1, "or", 3); t.met(x + 1, y - 2, "or", 3)
    if graine:
        for (x, y) in ((3, 5), (11, 10)): t.met(x, y, "cuivre", 2); t.met(x + 1, y, "cuivre", 3)
    return t


def z_feuilles():
    t = z_pre(0); g = rnd(4410)
    for k in range(11):
        x, y = g.randrange(0, 14), g.randrange(1, 15)
        r, n = (("canyon", 2), ("cuivre", 2), ("or", 2), ("canyon", 3))[k % 4]
        t.met(x, y, r, n); t.met(x + 1, y, r, n + 1); t.met(x + 1, y - 1, r, n); t.met(x, y + 1, "mousse", 1)
    return t


def z_chemin():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            h = (x * 13 + y * 29 + x * y) % 23
            t.met(x, y, "gres", 4 if h in (0, 5) else 2 if h == 11 else 3)
    for x in range(16):
        if (x // 3) % 2: t.met(x, 4, "gres", 2); t.met(x, 11, "gres", 2)
    return t


def z_tiges(t, y0, clair):
    """Des épis serrés, de y0 jusqu'en bas."""
    for x in range(16):
        d = (x * 5) % 4
        for y in range(y0 + d, 16):
            t.met(x, y, "or", (clair - 1 if x % 2 else clair - 2) if y > y0 + d + 3 else (clair if (x + y) % 2 else clair - 1))
    return t


def z_mer(graine):
    """La mer de blé : trop haute et trop serrée pour y entrer."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            onde = (x + graine * 7 + (y // 5) * 3) % 8
            k = (y + (1 if onde < 4 else 0)) % 5
            t.met(x, y, "or", (2, 2, 1, 1, 0)[k] if (x + y) % 3 else (3 if k == 0 else 1))
    return t


def z_bord():
    t = z_mer(0)
    t.rect(0, 0, 15, 2, "gres", 1)
    for x in range(16):
        d = (x * 7) % 3
        for y in range(3 + d, 9):
            t.met(x, y, "or", 3 if y == 3 + d else 2 if x % 2 else 1)
    return t


def z_pont():
    t = z_mer(0)
    t.rect(0, 3, 15, 12, "bois", 4)
    for x in range(0, 16, 4):
        t.rect(x, 3, x, 12, "bois", 2); t.rect(x + 1, 3, x + 1, 12, "bois", 5)
    t.rect(0, 3, 15, 3, "bois", 5); t.rect(0, 12, 15, 12, "bois", 1)
    return t


def z_ble(graine):
    t = z_chaume(); g = rnd(4430 + graine)
    for x in range(16):
        h = 2 + (x * 5 + graine * 3) % 4
        for y in range(h, 15):
            t.met(x, y, "or", 4 if y < h + 2 else 3 if y < h + 5 and x % 2 else 2 if x % 3 else 1)
    if graine:
        for _ in range(2):
            x, y = g.randrange(2, 13), g.randrange(4, 9)
            t.rect(x, y, x + 1, y + 1, "rouge", 4); t.met(x, y, "rouge", 5)
    return t


def z_chaume():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            t.met(x, y, "gres", 3 if (x * 3 + y * 5) % 7 else 2)
    for y in (2, 6, 10, 14):
        for x in range((y // 2) % 3, 16, 3):
            t.met(x, y, "or", 3); t.met(x, y - 1, "or", 4); t.met(x + 1, y, "gres", 1)
    return t


def z_ombre(t, x0, x1, y=15):
    t.rect(x0, y, x1, y, "mousse", 1)


def z_pommier(fond):
    t = fond.copie(); z_ombre(t, 3, 13)
    t.rect(7, 9, 9, 15, "bois", 2); t.rect(7, 9, 7, 15, "bois", 4)
    for y in range(0, 12):
        for x in range(16):
            d = ((x - 7.5) / 7.6) ** 2 + ((y - 5) / 5.4) ** 2
            if d < 1 + 0.12 * math.sin(x * 1.9 + y):
                n = 3 if x + y < 9 else 2 if x + y < 15 else 1
                t.met(x, y, "canyon" if (x // 3 + y // 2) % 3 else "cuivre", min(3, n + (1 if (x * y) % 5 == 0 else 0)))
    for (x, y) in ((4, 4), (10, 3), (7, 7), (12, 7), (3, 8)):
        t.rect(x, y, x + 1, y + 1, "rouge", 3); t.met(x, y, "rouge", 5)
    return t


def z_herbes(fond):
    t = fond.copie()
    for (x0, h, d) in ((3, 6, -1), (5, 9, 0), (8, 11, 0), (10, 8, 1), (12, 6, 1)):
        for i in range(h):
            t.met(max(0, min(15, x0 + d * (i // 3))), 14 - i, "or", 1 if i < 2 else 2 if i < h - 3 else 4)
            t.met(max(0, min(15, x0 + 1 + d * (i // 3))), 14 - i, "or", 1 if i < h - 3 else 3)
    z_ombre(t, 3, 13)
    return t


def z_meule(fond):
    """Une meule de foin."""
    t = fond.copie(); z_ombre(t, 1, 14)
    for y in range(1, 15):
        w = min(7, 1 + (y * 9) // 10) if y < 9 else 7
        for x in range(8 - w, 8 + w):
            n = 3 if x < 7 else 2
            if (x * 3 + y * 5) % 7 == 0: n += 1
            if (x + y * 2) % 9 == 0: n -= 1
            t.met(x, y, "or", n)
        t.met(7 + w, y, "or", 1)
    t.rect(1, 9, 14, 9, "bois", 3); t.rect(7, 0, 8, 1, "or", 4)
    return t


def z_courge_en(t, cx, cy, r, visage=False):
    for y in range(16):
        for x in range(16):
            d = ((x - cx) / r) ** 2 + ((y - cy) / (r * .8)) ** 2
            if d < 1: t.met(x, y, "canyon", (4 if (x - int(cx)) % 3 else 3) if visage else 3 if (x - int(cx)) % 3 else 2 if x > cx else 4)
    t.rect(int(cx), int(cy - r * .8) - 1, int(cx) + 1, int(cy - r * .8), "feuille", 3)


def z_lanterne(fond):
    t = fond.copie(); z_ombre(t, 4, 12)
    t.rect(7, 10, 8, 15, "bois", 3)
    z_courge_en(t, 7.5, 6.5, 6.2, True)
    for (x, y) in ((4, 5), (5, 5), (5, 4), (10, 5), (11, 5), (10, 4), (5, 8), (6, 9), (7, 8), (8, 9), (9, 8), (10, 8)):
        t.met(x, y, "flamme", 3)
    t.met(7, 9, "flamme", 4)
    return t


def z_maison(fond):
    t = fond.copie()
    t.rect(1, 8, 14, 15, "creme", 3); t.rect(1, 8, 2, 15, "bois", 2); t.rect(13, 8, 14, 15, "bois", 1)
    t.rect(1, 11, 14, 11, "bois", 2)
    for y in range(0, 9):
        w = 2 + (y * 3) // 4
        for x in range(8 - w, 8 + w): t.met(x, y, "or", 3 if (x + y * 2) % 5 else 1)
        t.met(8 - w, y, "or", 4); t.met(7 + w, y, "or", 0)
    t.rect(6, 10, 9, 15, "bois", 3); t.rect(6, 10, 6, 15, "bois", 5); t.met(8, 13, "or", 4)
    t.rect(3, 12, 4, 13, "flamme", 3); t.rect(11, 12, 12, 13, "flamme", 3)
    return t


def z_socle(fond):
    t = fond.copie()
    t.rect(2, 9, 13, 15, "pave", 3); t.rect(2, 9, 13, 9, "pave", 5); t.rect(2, 15, 13, 15, "pave", 1); t.rect(13, 9, 13, 15, "pave", 2)
    t.rect(4, 6, 11, 8, "pave", 4); t.rect(6, 7, 9, 8, "or", 3)
    return t


def z_etal(fond):
    t = fond.copie()
    t.rect(1, 9, 14, 14, "bois", 3); t.rect(1, 14, 14, 14, "bois", 1); t.rect(1, 9, 14, 9, "bois", 5)
    for x in range(1, 15): t.rect(x, 1, x, 4, "toile" if (x // 2) % 2 else "cuivre", 2)
    t.rect(1, 5, 1, 9, "bois", 1); t.rect(14, 5, 14, 9, "bois", 1)
    for (x, r, n) in ((3, "rouge", 3), (6, "canyon", 3), (9, "or", 3), (12, "rouge", 4)): t.rect(x, 7, x + 1, 8, r, n)
    return t


def z_charrette(fond):
    t = fond.copie()
    for y in range(0, 8):
        w = 3 + y // 2
        for x in range(8 - w, 8 + w): t.met(x, y, "or", 3 if (x * 3 + y) % 4 else 2)
    t.rect(0, 8, 15, 11, "bois", 3); t.rect(0, 8, 15, 8, "bois", 5); t.rect(0, 11, 15, 11, "bois", 1)
    for cx in (4, 11):
        for y in range(9, 16):
            for x in range(cx - 3, cx + 4):
                d = ((x - cx) ** 2 + (y - 12) ** 2) ** 0.5
                if d < 3.4: t.met(x, y, "bois", 1 if d > 2.2 or d < 0.8 else 5)
    return t


def z_courge(fond):
    t = fond.copie(); z_ombre(t, 1, 14)
    z_courge_en(t, 10, 8, 4.6); z_courge_en(t, 5, 11, 4.4)
    t.rect(12, 13, 14, 13, "feuille", 4)
    return t


def z_moulin(fond):
    t = fond.copie(); z_ombre(t, 3, 13)
    for y in range(5, 15):
        w = 3 + (y - 5) // 4
        t.rect(8 - w, y, 7 + w, y, "creme", 3); t.met(7 + w, y, "creme", 1); t.met(8 - w, y, "creme", 5)
    for y in range(2, 5): t.rect(8 - y, y, 7 + y, y, "canyon", 2)
    t.rect(7, 11, 8, 14, "bois", 1)
    for k in range(1, 8):
        for (a, b) in ((7 - k, 6 - k), (8 + k, 7 + k), (8 + k, 6 - k), (7 - k, 7 + k)):
            t.met(a, b, "pales", 3 if k % 2 else 1)
            if k > 2: t.met(a, b + 1, "pales", 2)
    return t


def z_ruche(fond):
    t = fond.copie(); z_ombre(t, 2, 13)
    t.rect(3, 12, 12, 14, "bois", 2)
    for y in range(2, 12):
        w = 2 + min(4, y - 1) - (1 if y > 9 else 0)
        for x in range(8 - w, 8 + w): t.met(x, y, "or", 1 if y % 3 == 1 else 3 if x < 8 else 2)
    t.rect(7, 8, 8, 10, "bois", 0)
    for (x, y) in ((1, 4), (14, 6), (13, 1)): t.met(x, y, "or", 4); t.met(x + 1, y, "bois", 0)
    return t


def z_pantin(t, manteau, chapeau):
    t.rect(7, 4, 8, 15, "bois", 2); t.rect(1, 6, 14, 7, "bois", 3)
    t.rect(4, 6, 11, 12, manteau, 2); t.rect(4, 6, 4, 12, manteau, 3); t.rect(11, 6, 11, 12, manteau, 1); t.rect(2, 6, 4, 8, manteau, 2); t.rect(11, 6, 13, 8, manteau, 1)
    for x in (0, 1, 14, 15): t.met(x, 7, "or", 4); t.met(x, 8, "or", 3)
    for x in range(5, 11): t.met(x, 13, "or", 3 if x % 2 else 4)
    t.rect(5, 2, 10, 5, "toile", 2); t.met(6, 3, "noir", 0); t.met(9, 3, "noir", 0); t.rect(6, 5, 9, 5, "bois", 1)
    t.rect(3, 1, 12, 1, chapeau, 1); t.rect(5, 0, 10, 0, chapeau, 2)
    return t


def z_epouvantail(fond):
    t = fond.copie(); z_ombre(t, 4, 11)
    return z_pantin(t, "bleu", "bois")


def z_pantin_bloc(fond):
    """Un épouvantail sur sa caisse à roulettes : celui-là se pousse."""
    t = z_pantin(fond.copie(), "rouge", "or")
    t.rect(2, 12, 13, 15, "bois", 4); t.rect(2, 12, 13, 12, "bois", 6); t.rect(2, 15, 13, 15, "bois", 1)
    t.rect(6, 13, 9, 14, "bois", 2)
    return t


def z_marque(fond, plein):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** .5
            if 5 < d < 6.6: t.met(x, y, "rouge", 3)
            elif d <= 5: t.met(x, y, "gres", 2)
    if not plein:
        for k in range(4, 12): t.met(k, 7, "gres", 1); t.met(7, k, "gres", 1)
        return t
    return z_pantin(t, "rouge", "or")


def z_stele(fond):
    t = fond.copie(); z_ombre(t, 3, 13)
    t.rect(3, 3, 12, 14, "pave", 3); t.rect(4, 2, 11, 2, "pave", 4); t.rect(3, 3, 3, 14, "pave", 5); t.rect(12, 3, 12, 14, "pave", 1)
    for y in range(5, 12): t.met(7, y, "or", 3); t.met(8, y, "or", 2)
    for (x, y) in ((6, 5), (5, 6), (9, 5), (10, 6), (6, 8), (5, 9), (9, 8), (10, 9)): t.met(x, y, "or", 3)
    return t


def z_mur_face():
    """Un mur de pierres sèches et de colombages."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            dec = 4 if (y // 4) % 2 else 0
            joint = y % 4 == 3 or (x + dec) % 8 == 7
            t.met(x, y, "creme", 1 if joint else 2 + ((x + dec) // 8 + y // 4) % 2)
    t.rect(0, 0, 15, 1, "bois", 3); t.rect(0, 2, 15, 2, "bois", 1)
    return t


def z_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "or", 1 if (x * 3 + y * 7) % 5 else 0)
    for y in (3, 8, 13): t.rect(0, y, 15, y, "bois", 1)
    return t


def z_plancher():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            j = y % 5 == 4 or (x == (5 if (y // 5) % 2 else 12))
            t.met(x, y, "bois", 2 if j else 4 if (x * 3 + (y // 5) * 5) % 9 else 5)
    for (x, y) in ((3, 2), (10, 7), (7, 12)): t.met(x, y, "or", 3); t.met(x + 1, y, "or", 2)
    return t


def tuiles_moisson(tuiles):
    Z = z_pre(0); P = z_plancher()
    tuiles.update({"Z_PRE_1": Z, "Z_PRE_2": z_pre(1), "Z_FEUILLES": z_feuilles(), "Z_CHEMIN": z_chemin(), "Z_MER_1": z_mer(0), "Z_MER_2": z_mer(1),
                   "Z_BORD": z_bord(), "Z_PONT": z_pont(), "Z_BLE_1": z_ble(0), "Z_BLE_2": z_ble(1), "Z_CHAUME": z_chaume(), "Z_PLANCHER": P,
                   "Z_MUR_FACE": z_mur_face(), "Z_MUR_DESSUS": z_mur_dessus(), "Z_PANTIN": z_pantin_bloc(z_chaume()),
                   "Z_MARQUE": z_marque(z_chaume(), False), "Z_MARQUE_PLEINE": z_marque(z_chaume(), True)})
    for n, f in (("POMMIER", z_pommier), ("HERBES", z_herbes), ("MEULE", z_meule), ("LANTERNE", z_lanterne), ("MAISON", z_maison), ("SOCLE", z_socle),
                 ("ETAL", z_etal), ("CHARRETTE", z_charrette), ("COURGE", z_courge), ("MOULIN", z_moulin), ("RUCHE", z_ruche),
                 ("EPOUVANTAIL", z_epouvantail), ("STELE", z_stele)):
        tuiles["Z_" + n] = f(Z)
    tuiles["Z_VIOLET"] = sur_sol(tuiles["D_VIOLET"], d_sol(0), Z)
    for n in Z_DALLE: tuiles["Z_%s_M" % n] = sur_sol(tuiles["Z_" + n], Z, P)
    ponts_derives(tuiles, "Z_PONT")


Z_DALLE = ("MEULE", "LANTERNE", "SOCLE", "ETAL", "CHARRETTE", "COURGE", "EPOUVANTAIL", "STELE")
NOMS += ["Z_" + n for n in ("PRE_1 PRE_2 FEUILLES CHEMIN PONT PONT_V PONT_LH PONT_LV MER_1 MER_2 BORD BLE_1 BLE_2 CHAUME POMMIER HERBES MEULE LANTERNE "
                            "MAISON SOCLE ETAL CHARRETTE COURGE MOULIN RUCHE EPOUVANTAIL VIOLET STELE PANTIN MARQUE MARQUE_PLEINE MUR_FACE "
                            "MUR_DESSUS PLANCHER").split()] + ["Z_%s_M" % n for n in Z_DALLE]
NOMS += ["Z_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.45 : la Cité des Masques (chapitre 4, monde 2) : pavés de nuit, canaux, tentures, lampions
# ---------------------------------------------------------------------------
def mq_pave(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            dec = 4 if (y // 4) % 2 else 0
            joint = y % 4 == 3 or (x + dec) % 8 == 7
            t.met(x, y, "brique", 2 if joint else 3 + (((x + dec) // 8 * 5 + y // 4 * 3 + graine) % 5 == 0))
    return t


def mq_confettis():
    t = mq_pave(0); g = rnd(4510)
    for k in range(16):
        r, n = (("rouge", 4), ("or", 3), ("bleu", 4), ("creme", 4), ("fleur_rose", 1), ("feuille", 5))[k % 6]
        x, y = g.randrange(16), g.randrange(16); t.met(x, y, r, n)
        if k % 3 == 0: t.met(x + 1, y, r, n - 1)
    return t


def mq_tapis():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            los = (abs(x % 8 - 4) + abs(y % 8 - 4)) == 3
            t.met(x, y, "or" if los and (x + y) % 2 else "rouge", 2 if los and (x + y) % 2 else 3 if (x + y * 3) % 7 else 2)
    return t


def mq_canal(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            onde = (x + 3 * math.sin((y + graine * 6) * .8)) % 9
            t.met(x, y, "eau", 1 if onde < 1.4 and (y + graine * 3) % 5 < 2 else 0)
    if graine:
        for (x, y) in ((4, 5), (5, 8), (4, 11)): t.met(x, y, "or", 3); t.met(x + 1, y, "or", 1)
    return t


def mq_bord():
    t = mq_canal(0)
    t.rect(0, 0, 15, 1, "creme", 1); t.rect(0, 0, 15, 0, "creme", 3)
    for y in range(2, 8):
        for x in range(16): t.met(x, y, "brique", 0 if y % 3 == 1 or (x + (y // 3) * 4) % 8 == 7 else 1)
    t.rect(0, 8, 15, 8, "eau", 2)
    return t


def mq_pont():
    t = mq_canal(0)
    t.rect(0, 3, 15, 12, "creme", 2)
    for x in range(0, 16, 4): t.rect(x, 4, x, 11, "creme", 1)
    t.rect(0, 2, 15, 3, "creme", 4); t.rect(0, 12, 15, 13, "creme", 0)
    for x in (1, 5, 9, 13): t.rect(x, 1, x + 1, 1, "creme", 5)
    return t


def mq_ombre(t, x0, x1): t.rect(x0, 15, x1, 15, "brique", 1)


def mq_arbre(fond):
    """Un buis taillé en boule, avec des petites lumières."""
    t = fond.copie(); mq_ombre(t, 3, 12)
    t.rect(5, 12, 10, 15, "canyon", 1); t.rect(5, 12, 10, 12, "canyon", 3); t.rect(7, 9, 8, 12, "bois", 1)
    for (cy, r) in ((8, 4.2), (3, 3)):
        for y in range(16):
            for x in range(16):
                if ((x - 7.5) / r) ** 2 + ((y - cy) / r) ** 2 < 1: t.met(x, y, "feuille", 4 if x + y < 7 + cy else 2)
    for (x, y) in ((6, 2), (9, 4), (5, 7), (9, 9), (7, 10)): t.met(x, y, "flamme", 3)
    return t


def mq_bac(fond):
    t = fond.copie(); mq_ombre(t, 2, 13)
    t.rect(2, 10, 13, 15, "creme", 2); t.rect(2, 10, 13, 10, "creme", 4); t.rect(2, 15, 13, 15, "creme", 0); t.rect(4, 12, 11, 13, "creme", 1)
    for k, x in enumerate((3, 6, 9, 11)):
        t.rect(x, 7, x + 1, 9, "feuille", 3); t.rect(x, 5 - k % 2, x + 1, 6 - k % 2, ("fleur_rose", "rouge", "violet", "fleur_rose")[k], (1, 4, 4, 2)[k])
    return t


def mq_malle(fond):
    t = fond.copie(); mq_ombre(t, 1, 14)
    t.rect(1, 5, 14, 14, "bois", 2); t.rect(1, 5, 14, 8, "bois", 3); t.rect(1, 5, 14, 5, "bois", 5); t.rect(1, 9, 14, 9, "bois", 0)
    for x in (3, 12): t.rect(x, 5, x, 14, "or", 2)
    t.rect(7, 8, 8, 10, "or", 3); t.rect(4, 3, 8, 5, "rouge", 3); t.rect(8, 4, 11, 5, "bleu", 3); t.met(5, 3, "rouge", 5)
    return t


def mq_lampion(fond):
    t = fond.copie(); mq_ombre(t, 5, 10)
    t.rect(7, 9, 8, 15, "fer", 1); t.rect(7, 9, 7, 15, "fer", 3)
    for y in range(1, 10):
        w = 4 if 3 <= y <= 7 else 3 if y in (2, 8) else 2
        for x in range(8 - w, 8 + w): t.met(x, y, "flamme" if (x + 8) % 4 else "rouge", 3 if (x + 8) % 4 and x < 9 else 2)
    t.rect(6, 0, 9, 1, "fer", 2); t.rect(6, 9, 9, 9, "or", 2)
    return t


def mq_maison(fond):
    t = fond.copie()
    t.rect(1, 6, 14, 15, "gres", 2); t.rect(1, 6, 1, 15, "gres", 4); t.rect(14, 6, 14, 15, "gres", 0)
    for y in range(0, 6): t.rect(2 - y // 3, y, 13 + y // 3, y, "violet", 2 if y % 2 else 3)
    t.rect(1, 5, 14, 5, "violet", 1)
    for x in (3, 10): t.rect(x, 8, x + 2, 10, "flamme", 3); t.rect(x, 11, x + 2, 11, "creme", 3)
    t.rect(6, 10, 9, 15, "bois", 1); t.rect(6, 10, 9, 10, "or", 3); t.rect(6, 11, 6, 15, "bois", 3); t.met(8, 13, "or", 4)
    return t


def mq_socle(fond):
    t = fond.copie(); mq_ombre(t, 2, 13)
    t.rect(3, 9, 12, 14, "marbre", 2); t.rect(3, 9, 12, 9, "marbre", 4); t.rect(12, 9, 12, 14, "marbre", 0)
    t.rect(4, 6, 11, 8, "marbre", 3); t.rect(6, 7, 9, 8, "or", 3)
    return t


def mq_etal(fond):
    t = fond.copie(); mq_ombre(t, 0, 15)
    t.rect(1, 9, 14, 14, "bois", 3); t.rect(1, 9, 14, 9, "bois", 5); t.rect(1, 14, 14, 14, "bois", 1)
    for x in range(1, 15): t.rect(x, 1, x, 4, "violet" if (x // 2) % 2 else "or", 3)
    t.rect(1, 5, 1, 9, "bois", 1); t.rect(14, 5, 14, 9, "bois", 1)
    for (x, r, n) in ((3, "rouge", 4), (7, "creme", 4), (11, "bleu", 4)): t.rect(x, 6, x + 2, 8, r, n); t.met(x, 7, "noir", 0); t.met(x + 2, 7, "noir", 0)
    return t


def mq_gondole(fond):
    t = mq_canal(0)
    for y in range(6, 13):
        d = abs(y - 7) // 2
        t.rect(1 + d, y, 14 - d, y, "noir" if y > 7 else "bois", 1 if y > 7 else 3)
    t.rect(4, 7, 11, 8, "rouge", 3); t.rect(0, 2, 1, 7, "noir", 1); t.rect(14, 3, 15, 7, "noir", 1); t.rect(0, 2, 1, 2, "or", 3); t.rect(14, 3, 15, 3, "or", 3)
    t.rect(3, 12, 12, 12, "eau", 2)
    return t


def mq_statue(fond):
    t = fond.copie(); mq_ombre(t, 3, 12)
    t.rect(3, 12, 12, 15, "marbre", 1); t.rect(3, 12, 12, 12, "marbre", 3)
    t.rect(5, 5, 10, 11, "marbre", 2); t.rect(5, 5, 6, 11, "marbre", 4); t.rect(3, 6, 4, 9, "marbre", 2); t.rect(11, 6, 12, 9, "marbre", 1)
    t.rect(6, 0, 9, 4, "marbre", 3); t.rect(5, 1, 10, 2, "or", 3); t.met(6, 2, "noir", 0); t.met(9, 2, "noir", 0)
    return t


def mq_colonne(fond):
    t = fond.copie(); mq_ombre(t, 3, 12)
    t.rect(5, 2, 10, 13, "marbre", 2); t.rect(5, 2, 6, 13, "marbre", 4); t.rect(10, 2, 10, 13, "marbre", 0); t.rect(3, 0, 12, 2, "marbre", 3); t.rect(3, 13, 12, 15, "marbre", 1)
    for y in range(3, 13):
        x = 5 + (y * 2 + 1) % 6; t.met(x, y, "rouge", 3); t.met(min(10, x + 1), y, "rouge", 4)
    return t


def mq_miroir(fond):
    t = fond.copie(); mq_ombre(t, 3, 12)
    for y in range(0, 14):
        w = 5 if 2 < y < 12 else 4 if y in (1, 2, 12) else 3
        t.rect(8 - w, y, 7 + w, y, "or", 2)
    for y in range(2, 12): t.rect(5, y, 10, y, "marbre", 3 if (y + 2) % 5 else 4)
    for k in range(5): t.met(5 + k, 9 - k, "marbre", 4); t.met(6 + k, 10 - k, "glace", 2)
    t.rect(6, 14, 9, 15, "or", 1); t.met(7, 0, "or", 4); t.met(8, 0, "or", 4)
    return t


def mq_mannequin(fond):
    t = fond.copie(); mq_ombre(t, 4, 11)
    t.rect(7, 11, 8, 14, "bois", 2); t.rect(4, 14, 11, 15, "bois", 1)
    t.rect(5, 4, 10, 11, "violet", 3); t.rect(5, 4, 6, 11, "violet", 4); t.rect(4, 9, 11, 11, "violet", 2); t.rect(6, 6, 9, 6, "or", 3)
    t.rect(6, 0, 9, 3, "creme", 4); t.rect(5, 1, 10, 2, "rouge", 3); t.met(6, 1, "noir", 0); t.met(9, 1, "noir", 0)
    return t


def mq_affiche(fond):
    t = fond.copie(); mq_ombre(t, 2, 13)
    t.rect(3, 13, 4, 15, "bois", 2); t.rect(11, 13, 12, 15, "bois", 1)
    t.rect(2, 1, 13, 13, "bois", 3); t.rect(3, 2, 12, 12, "creme", 4)
    t.rect(5, 4, 10, 6, "rouge", 3); t.met(6, 5, "creme", 5); t.met(9, 5, "creme", 5)
    for y in (8, 10): t.rect(4, y, 11, y, "bois", 2)
    return t


def mq_masque_(t, n, x, y):
    c = ("rouge", "bleu", "or")[n]
    t.rect(x, y, x + 7, y + 3, c, 3); t.rect(x, y, x + 7, y, c, 4)
    t.rect(x + 1, y + 1, x + 2, y + 2, "noir", 0); t.rect(x + 5, y + 1, x + 6, y + 2, "noir", 0)
    if n == 0: t.rect(x, y - 2, x + 1, y - 1, c, 4); t.rect(x + 6, y - 2, x + 7, y - 1, c, 4); t.rect(x + 3, y + 4, x + 4, y + 4, "creme", 5)
    if n == 1: t.rect(x + 6, y - 2, x + 8, y - 1, "creme", 5); t.met(x + 5, y - 1, "creme", 4); t.met(x + 8, y, "creme", 5)
    if n == 2:
        for k in range(0, 8, 2): t.rect(x + k, y - 2, x + k, y - 1, "or", 4)


def mq_portant(n, fond):
    """Un présentoir avec un masque à prendre."""
    t = fond.copie(); mq_ombre(t, 3, 12)
    t.rect(7, 9, 8, 13, "bois", 3); t.rect(4, 13, 11, 14, "bois", 2); t.rect(3, 9, 12, 9, "bois", 5)
    mq_masque_(t, n, 4, 4)
    return t


def mq_tenture(n, ouverte, fond):
    t = fond.copie(); c = ("rouge", "bleu", "or")[n]
    if ouverte:
        for x in (0, 1, 14, 15): t.rect(x, 0, x, 14, c, 3 if x % 2 else 2)
        t.rect(0, 0, 15, 1, "bois", 3); t.rect(0, 7, 1, 8, "or", 4); t.rect(14, 7, 15, 8, "or", 4)
        return t
    for x in range(16):
        for y in range(1, 16): t.met(x, y, c, (3, 4, 3, 2)[x % 4] if y < 14 else 1)
    t.rect(0, 0, 15, 1, "bois", 3); t.rect(0, 13, 15, 13, "or", 3 if n != 2 else 1)
    mq_masque_(t, n, 4, 6)
    if n == 2: t.rect(4, 5, 11, 5, "bois", 2); t.rect(4, 10, 11, 10, "bois", 2)
    return t


def mq_mur_face(fenetre):
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "gres", 1 if (x * 3 + y * 7) % 11 else 2)
    t.rect(0, 0, 15, 1, "creme", 2); t.rect(0, 2, 15, 2, "creme", 0); t.rect(0, 14, 15, 15, "gres", 0)
    if fenetre:
        t.rect(4, 4, 11, 12, "creme", 1); t.rect(5, 5, 10, 11, "flamme", 3); t.rect(7, 5, 8, 11, "creme", 1); t.rect(5, 8, 10, 8, "creme", 1); t.rect(3, 12, 12, 13, "creme", 3)
    else:
        for x in (2, 13): t.rect(x, 3, x, 13, "creme", 1)
        for k in range(16): t.met(k, 4 + round(2.2 * math.sin(k / 15 * math.pi)), ("rouge", "or", "bleu")[k // 2 % 3], 3)
    return t


def mq_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "violet", 0 if y % 4 == 3 or (x + (y // 4) * 3) % 6 == 5 else 1)
    return t


def mq_parquet():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            a = (x // 8 + y // 8) % 2; k = (x if a else y) % 4
            t.met(x, y, "bois", 2 if k == 3 else 4 if (x + y * 3) % 7 else 3)
    return t


MQ_DALLE = ("MALLE", "LAMPION", "STATUE", "COLONNE", "MIROIR", "MANNEQUIN", "SOCLE", "ETAL", "AFFICHE")


def tuiles_masques(tuiles):
    S, P = mq_pave(0), mq_parquet()
    tuiles.update({"MQ_PAVE_1": S, "MQ_PAVE_2": mq_pave(3), "MQ_CONFETTIS": mq_confettis(), "MQ_TAPIS": mq_tapis(), "MQ_CANAL_1": mq_canal(0), "MQ_CANAL_2": mq_canal(1),
                   "MQ_BORD": mq_bord(), "MQ_PONT": mq_pont(), "MQ_MUR_FACE": mq_mur_face(False), "MQ_MUR_FENETRE": mq_mur_face(True), "MQ_MUR_DESSUS": mq_mur_dessus(), "MQ_PARQUET": P})
    for n, f in (("ARBRE", mq_arbre), ("BAC", mq_bac), ("MALLE", mq_malle), ("LAMPION", mq_lampion), ("MAISON", mq_maison), ("SOCLE", mq_socle), ("ETAL", mq_etal), ("GONDOLE", mq_gondole),
                 ("STATUE", mq_statue), ("COLONNE", mq_colonne), ("MIROIR", mq_miroir), ("MANNEQUIN", mq_mannequin), ("AFFICHE", mq_affiche)):
        tuiles["MQ_" + n] = f(S)
    for k in range(3):
        tuiles["MQ_PORTANT_%d" % (k + 1)] = mq_portant(k, P); tuiles["MQ_TENTURE_%d" % (k + 1)] = mq_tenture(k, False, P); tuiles["MQ_TENTURE_%d_O" % (k + 1)] = mq_tenture(k, True, P)
    tuiles["MQ_VIOLET"] = sur_sol(tuiles["D_VIOLET"], d_sol(0), S)
    for n in MQ_DALLE: tuiles["MQ_%s_M" % n] = sur_sol(tuiles["MQ_" + n], S, P)
    ponts_derives(tuiles, "MQ_PONT")


NOMS += ["MQ_" + n for n in ("PAVE_1 PAVE_2 CONFETTIS TAPIS PONT PONT_V PONT_LH PONT_LV CANAL_1 CANAL_2 BORD ARBRE BAC MALLE LAMPION MAISON SOCLE ETAL GONDOLE STATUE "
                             "COLONNE MIROIR MANNEQUIN AFFICHE VIOLET PORTANT_1 PORTANT_2 PORTANT_3 TENTURE_1 TENTURE_2 TENTURE_3 TENTURE_1_O TENTURE_2_O TENTURE_3_O "
                             "MUR_FACE MUR_FENETRE MUR_DESSUS PARQUET").split()] + ["MQ_%s_M" % n for n in MQ_DALLE]
NOMS += ["MQ_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.46 : la Grande Bibliothèque (chapitre 4, monde 3) : murs de livres, tapis verts, pages dans le vide
# ---------------------------------------------------------------------------
BI_DOS = (("rouge", 3), ("bleu", 3), ("feuille", 3), ("or", 2), ("violet", 3), ("canyon", 2), ("creme", 2))


def bi_parquet(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            r = y // 4; dec = (r * 5 + graine * 3) % 16
            joint = y % 4 == 3 or (x + dec) % 16 == 15
            t.met(x, y, "bois", 2 if joint else 4 if (x * 7 + r * 11 + graine) % 13 else 3)
    return t


def bi_dalle(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            a = (x // 8 + y // 8) % 2
            t.met(x, y, "marbre" if a else "creme", (2 if a else 3) - (x % 8 == 7 or y % 8 == 7) - ((x * 5 + y * 3 + graine * 7) % 29 == 0))
    return t


def bi_pages(fond):
    t = fond.copie()
    for (x, y, k) in ((2, 3, 0), (9, 8, 1)):
        t.rect(x, y, x + 4, y + 5, "creme", 5); t.rect(x + 1 + k, y + 5, x + 5, y + 5, "creme", 2); t.met(x, y, "creme", 3)
        for j in (1, 3): t.rect(x + 1, y + j, x + 3, y + j, "bois", 3)
    return t


def bi_tapis():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            los = abs(x % 16 - 7.5) + abs(y % 16 - 7.5)
            if 5 < los < 6.2: t.met(x, y, "or", 2)
            else: t.met(x, y, "feuille", 2 if los < 3 or (x + y * 3) % 7 == 0 else 1)
    return t


def bi_vide(graine):
    """Le vide entre les étages : très loin en bas, des rayons, et des pages qui volent."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "violet", 0 if (y // 4 + graine) % 2 or x % 5 == 4 else 1)
    if graine:
        for (x, y) in ((4, 5), (11, 11)): t.rect(x, y, x + 2, y + 1, "creme", 2); t.met(x + 2, y, "creme", 3)
    return t


def bi_bord():
    t = bi_vide(0)
    t.rect(0, 0, 15, 0, "or", 2); t.rect(0, 1, 15, 1, "bois", 1)
    x = 0
    for k, w in enumerate((3, 2, 3, 2, 3, 3)):
        c, n = BI_DOS[(k * 3) % 7]
        t.rect(x, 2, x + w - 1, 8, c, max(1, n - 1)); t.rect(x, 2, x, 8, c, n); x += w
    t.rect(0, 9, 15, 9, "bois", 0)
    return t


def bi_pont():
    """Une passerelle de papier : de grandes pages cousues bout à bout."""
    t = bi_vide(0)
    t.rect(0, 3, 15, 12, "creme", 4)
    for y in (5, 7, 9): t.rect(2, y, 6, y, "bois", 3); t.rect(9, y, 13, y, "bois", 3)
    t.rect(0, 2, 15, 2, "creme", 5); t.rect(0, 12, 15, 13, "creme", 1); t.rect(7, 3, 8, 12, "creme", 2)
    return t


def bi_ombre(t, x0, x1): t.rect(x0, 15, x1, 15, "bois", 0)


def bi_pile(fond, haut):
    """Des livres empilés, plus ou moins droits."""
    t = fond.copie(); bi_ombre(t, 2, 13); y = 14
    for k in range(6 if haut else 3):
        c, n = BI_DOS[(k * 2 + haut) % 7]; d = (0, 1, -1, 1, 0, -1)[k]
        x0, x1 = 3 + d - (k == 0), 12 + d - (k > 3)
        t.rect(x0, y - 1, x1, y, c, n); t.rect(x0, y - 1, x1, y - 1, c, n + 1); t.met(x1, y, "creme", 4); t.rect(x0 + 2, y, x0 + 3, y, "or", 3); y -= 2 + (k % 2 and haut and 1)
    return t


def bi_globe(fond):
    t = fond.copie(); bi_ombre(t, 3, 12)
    t.rect(7, 11, 8, 14, "bois", 3); t.rect(4, 14, 11, 14, "bois", 4)
    for y in range(1, 12):
        for x in range(2, 14):
            d = ((x - 7.5) ** 2 + (y - 6) ** 2) ** .5
            if d < 5: t.met(x, y, "feuille" if (x * 3 + y * 5) % 11 < 4 and 3 < y < 9 else "bleu", 4 if x + y < 12 else 3)
            elif d < 5.9 and x < 9: t.met(x, y, "or", 3)
    return t


def bi_lampe(fond):
    t = fond.copie(); bi_ombre(t, 4, 11)
    t.rect(5, 13, 10, 14, "or", 2); t.rect(7, 6, 8, 13, "or", 3)
    for y in range(1, 7): t.rect(6 - y // 2, y, 9 + y // 2, y, "feuille", 4 if y < 3 else 3)
    t.rect(3, 7, 12, 7, "flamme", 3); t.rect(5, 8, 10, 8, "flamme", 2)
    return t


def bi_echelle(fond):
    t = fond.copie(); bi_ombre(t, 3, 12)
    t.rect(3, 0, 4, 15, "bois", 4); t.rect(11, 0, 12, 15, "bois", 2)
    for y in range(1, 15, 3): t.rect(4, y, 11, y, "bois", 5); t.rect(4, y + 1, 11, y + 1, "bois", 1)
    return t


def bi_pupitre(fond):
    """Un lutrin et son livre ouvert."""
    t = fond.copie(); bi_ombre(t, 4, 11)
    t.rect(7, 9, 8, 13, "bois", 2); t.rect(5, 13, 10, 14, "bois", 3)
    t.rect(1, 3, 14, 9, "bois", 2); t.rect(2, 2, 7, 8, "creme", 5); t.rect(8, 2, 13, 8, "creme", 4); t.rect(7, 2, 8, 8, "creme", 2)
    for y in (4, 6): t.rect(3, y, 5, y, "bois", 3); t.rect(10, y, 12, y, "bois", 3)
    return t


def bi_bureau(fond):
    t = fond.copie(); bi_ombre(t, 0, 15)
    t.rect(0, 6, 15, 9, "bois", 4); t.rect(0, 6, 15, 6, "bois", 5); t.rect(0, 10, 15, 14, "bois", 2); t.rect(2, 11, 6, 13, "bois", 3); t.rect(9, 11, 13, 13, "bois", 3)
    t.rect(2, 4, 6, 7, "creme", 5); t.rect(3, 5, 5, 5, "bois", 3); t.rect(10, 5, 12, 7, "bleu", 2); t.met(12, 3, "creme", 5); t.met(11, 4, "creme", 5); t.met(13, 2, "creme", 5)
    return t


def bi_buste(fond):
    t = fond.copie(); bi_ombre(t, 3, 12)
    t.rect(4, 10, 11, 14, "marbre", 2); t.rect(4, 10, 11, 10, "marbre", 4); t.rect(11, 11, 11, 14, "marbre", 0)
    t.rect(4, 7, 11, 9, "creme", 3); t.rect(6, 1, 9, 7, "creme", 4); t.rect(9, 2, 9, 7, "creme", 2); t.met(7, 4, "bois", 1); t.met(9, 4, "bois", 1); t.rect(6, 0, 9, 1, "creme", 2)
    return t


def bi_colonne(fond):
    t = fond.copie(); bi_ombre(t, 3, 12)
    t.rect(4, 2, 11, 13, "bois", 3); t.rect(4, 2, 5, 13, "bois", 5); t.rect(10, 2, 11, 13, "bois", 1); t.rect(7, 2, 7, 13, "bois", 2)
    t.rect(3, 0, 12, 2, "or", 2); t.rect(3, 13, 12, 14, "or", 2); t.rect(3, 0, 12, 0, "or", 4)
    return t


def bi_vitrine(fond):
    t = fond.copie(); bi_ombre(t, 1, 14)
    t.rect(1, 9, 14, 14, "bois", 2); t.rect(1, 2, 14, 9, "bois", 4); t.rect(2, 3, 13, 8, "bleu", 1); t.rect(4, 5, 11, 7, "creme", 4); t.rect(7, 5, 8, 7, "creme", 2)
    for k in range(4): t.met(3 + k, 6 - k, "creme", 5)
    t.rect(6, 11, 9, 12, "or", 3)
    return t


def bi_fauteuil(fond):
    t = fond.copie(); bi_ombre(t, 2, 13)
    t.rect(3, 1, 12, 9, "rouge", 3); t.rect(3, 1, 12, 1, "rouge", 5); t.rect(3, 1, 3, 9, "rouge", 4)
    t.rect(1, 6, 4, 13, "rouge", 2); t.rect(11, 6, 14, 13, "rouge", 2); t.rect(1, 6, 4, 6, "rouge", 4); t.rect(11, 6, 14, 6, "rouge", 4)
    t.rect(5, 9, 10, 12, "rouge", 4); t.rect(5, 13, 10, 13, "rouge", 1); t.rect(2, 14, 3, 14, "bois", 1); t.rect(12, 14, 13, 14, "bois", 1)
    for (x, y) in ((5, 4), (8, 4), (10, 4), (6, 7), (9, 7)): t.met(x, y, "or", 3)
    return t


def bi_panneau(fond):
    t = fond.copie(); bi_ombre(t, 3, 12)
    t.rect(7, 9, 8, 14, "or", 2); t.rect(5, 14, 10, 14, "or", 3); t.rect(2, 2, 13, 9, "bois", 1); t.rect(3, 3, 12, 8, "creme", 5)
    for y in (4, 6): t.rect(4, y, 11, y, "bois", 2)
    return t


def bi_livre(fond):
    """Un livre plus haut qu'un homme, ouvert : on peut y entrer."""
    t = fond.copie(); bi_ombre(t, 0, 15)
    t.rect(0, 1, 15, 14, "rouge", 2); t.rect(0, 1, 15, 1, "or", 3); t.rect(0, 14, 15, 14, "or", 2)
    t.rect(1, 2, 7, 13, "creme", 5); t.rect(8, 2, 14, 13, "creme", 4); t.rect(7, 2, 8, 13, "creme", 1)
    for y in (4, 6, 8, 10): t.rect(2, y, 5, y, "bois", 3)
    for y in range(4, 11):
        w = 2 - abs(y - 7) // 2
        t.rect(11 - w, y, 11 + w, y, "flamme", 3)
    t.met(11, 7, "creme", 5)
    return t


def bi_chouette(fond):
    """Une chouette de pierre : la gardienne du silence."""
    t = fond.copie(); bi_ombre(t, 3, 12)
    t.rect(4, 12, 11, 14, "marbre", 1); t.rect(4, 12, 11, 12, "marbre", 3)
    for y in range(1, 12):
        w = 4 if 2 < y < 10 else 3
        t.rect(8 - w, y, 7 + w, y, "marbre", 2)
        t.rect(8 - w, y, 8 - w, y, "marbre", 4)
    t.met(4, 0, "marbre", 3); t.met(11, 0, "marbre", 3)
    for x in (5, 9): t.rect(x, 3, x + 2, 5, "or", 3); t.met(x + 1, 4, "noir", 0)
    t.rect(7, 6, 8, 6, "or", 2)
    for (x, y) in ((6, 8), (9, 8), (7, 10), (10, 9)): t.met(x, y, "marbre", 0)
    return t


def bi_regard(fond):
    t = fond.copie()
    for y in range(16):
        for x in range(16):
            if (x + y) % 2 == 0: t.met(x, y, "flamme", 2 if (x + y) % 4 else 1)
    return t


def bi_mur_face(k):
    """Une étagère pleine : deux rangées de dos de livres ; l'une des trois a une échelle, l'autre un trou."""
    t = Tuile()
    t.rect(0, 0, 15, 15, "bois", 0)
    for r, y0 in enumerate((1, 8)):
        x = 0; i = k * 5 + r * 3
        while x < 16:
            w = (2, 3, 2, 2, 3, 1)[i % 6]; c, n = BI_DOS[(i * 3 + r) % 7]; h = (0, 1, 0, 0, 1, 2)[(i * 5) % 6]
            if not (k == 2 and r == 0 and 5 <= x <= 9):
                t.rect(x, y0 + h, min(15, x + w - 1), y0 + 5, c, n - 1); t.rect(x, y0 + h, x, y0 + 5, c, n)
                if w > 1: t.met(x + w - 1 if x + w < 16 else 15, y0 + h + 1, "or", 2)
            x += w; i += 1
        t.rect(0, y0 + 6, 15, y0 + 6, "bois", 4)
    t.rect(0, 0, 15, 0, "bois", 4); t.rect(0, 15, 15, 15, "bois", 0)
    if k == 2: t.rect(6, 4, 9, 6, "creme", 3); t.rect(6, 4, 9, 4, "creme", 5)
    return t


def bi_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "violet", 0)
    t.rect(0, 7, 15, 7, "bois", 0); t.rect(0, 15, 15, 15, "bois", 0)
    return t


BI_DALLE = ("PILE", "PETITE_PILE", "GLOBE", "LAMPE", "ECHELLE", "PUPITRE", "BUREAU", "BUSTE", "COLONNE", "VITRINE", "FAUTEUIL", "PANNEAU", "LIVRE", "VIOLET")


def tuiles_livres(tuiles):
    S, P = bi_dalle(0), bi_parquet(0)
    tuiles.update({"BI_SOL_1": S, "BI_SOL_2": bi_dalle(1), "BI_PAGES": bi_pages(S), "BI_TAPIS": bi_tapis(), "BI_PARQUET": P, "BI_VIDE_1": bi_vide(0), "BI_VIDE_2": bi_vide(1),
                   "BI_BORD": bi_bord(), "BI_PONT": bi_pont(), "BI_MUR_1": bi_mur_face(0), "BI_MUR_2": bi_mur_face(1), "BI_MUR_3": bi_mur_face(2), "BI_MUR_DESSUS": bi_mur_dessus(),
                   "BI_CHOUETTE": bi_chouette(P), "BI_REGARD": bi_regard(P), "BI_PAGES_M": bi_pages(P), "BI_VIOLET": sur_sol(tuiles["D_VIOLET"], d_sol(0), S)})
    for n, f in (("PILE", lambda b: bi_pile(b, True)), ("PETITE_PILE", lambda b: bi_pile(b, False)), ("GLOBE", bi_globe), ("LAMPE", bi_lampe), ("ECHELLE", bi_echelle), ("PUPITRE", bi_pupitre),
                 ("BUREAU", bi_bureau), ("BUSTE", bi_buste), ("COLONNE", bi_colonne), ("VITRINE", bi_vitrine), ("FAUTEUIL", bi_fauteuil), ("PANNEAU", bi_panneau), ("LIVRE", bi_livre)):
        tuiles["BI_" + n] = f(S)
    for n in BI_DALLE: tuiles["BI_%s_M" % n] = sur_sol(tuiles["BI_" + n], S, P)
    ponts_derives(tuiles, "BI_PONT")


NOMS += ["BI_" + n for n in ("SOL_1 SOL_2 PAGES PAGES_M TAPIS PARQUET PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD PILE PETITE_PILE GLOBE LAMPE ECHELLE PUPITRE BUREAU BUSTE "
                             "COLONNE VITRINE FAUTEUIL PANNEAU LIVRE VIOLET CHOUETTE REGARD MUR_1 MUR_2 MUR_3 MUR_DESSUS").split()] + ["BI_%s_M" % n for n in BI_DALLE]
NOMS += ["BI_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.47 : Profonde-Veine (chapitre 4, monde 4) : roche bleue, étais de bois, lampes à huile, rails
# ---------------------------------------------------------------------------
def mi_terre(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x * 7 + y * 13 + graine * 5 + (x * y) % 5) % 23
            t.met(x, y, "gres", 0 if v == 0 or v == 11 else 2 if v == 4 else 1)
    for (x, y) in (((3, 4), (11, 9)) if graine else ((12, 3), (5, 11))): t.met(x, y, "basalte", 4); t.met(x + 1, y, "basalte", 3); t.met(x, y + 1, "basalte", 1)
    return t


def mi_pave(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            r = y // 5; dec = r * 5 + graine * 2
            joint = y % 5 == 4 or (x + dec) % 8 == 7
            t.met(x, y, "basalte", 1 if joint else 3 if (x * 3 + r * 7 + graine) % 11 else 4)
    return t


def mi_gravier(fond):
    t = fond.copie()
    for (x, y) in ((2, 3), (6, 10), (11, 5), (13, 12), (8, 2), (4, 13)): t.rect(x, y, x + 1, y, "basalte", 4); t.rect(x, y + 1, x + 1, y + 1, "basalte", 1)
    return t


def mi_planches():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bois", 1 if y % 4 == 3 else 4 if (x * 5 + y // 4 * 7) % 17 else 3)
    for y in (1, 5, 9, 13): t.met(1, y, "fer", 3); t.met(14, y, "fer", 3)
    return t


def mi_gouffre(graine):
    """Le vide sous la ville ; tout au fond, une veine brille un peu."""
    t = Tuile(); t.rect(0, 0, 15, 15, "obsidienne", 0)
    if graine:
        for (x, y) in ((3, 12), (4, 11), (5, 11), (6, 10), (9, 5), (10, 4)): t.met(x, y, "obsidienne", 1)
        t.met(7, 10, "or", 1)
    return t


def mi_bord():
    t = mi_gouffre(0)
    t.rect(0, 0, 15, 1, "basalte", 4); t.rect(0, 2, 15, 2, "basalte", 3)
    for x in range(16):
        h = 6 + (x * 5 % 7) // 2
        for y in range(3, h): t.met(x, y, "basalte", 2 if (x + y) % 5 else 1)
        t.met(x, h, "basalte", 0)
    return t


def mi_pont():
    t = mi_gouffre(0)
    for x in range(16): t.rect(x, 3, x, 12, "bois", 1 if x % 4 == 3 else 4 if x % 4 == 0 else 3)
    t.rect(0, 2, 15, 2, "bois", 5); t.rect(0, 13, 15, 13, "bois", 0)
    for x in (2, 10): t.met(x, 1, "fer", 3); t.met(x, 12, "fer", 3)
    return t


def mi_rail(dirs, but=False):
    """Une case de rails posée sur ses étais. dirs : les deux côtés reliés (« HB », « GD », « HD »...)."""
    t = mi_gouffre(0); C = {"H": (7.5, -1), "B": (7.5, 16), "G": (-1, 7.5), "D": (16, 7.5)}
    a, b = C[dirs[0]], C[dirs[-1]]
    droit = set(dirs) in ({"H", "B"}, {"G", "D"}); pts = []
    if len(set(dirs)) == 1: a, b, droit = C[dirs[0]], (7.5, 7.5), True
    for k in range(61):
        u = k / 60
        if droit: x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u; n = (b[1] - a[1], a[0] - b[0])
        else:
            c = (7.5, 7.5); x = (1 - u) ** 2 * a[0] + 2 * u * (1 - u) * c[0] + u * u * b[0]; y = (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * c[1] + u * u * b[1]
            n = (2 * (1 - u) * (c[1] - a[1]) + 2 * u * (b[1] - c[1]), -(2 * (1 - u) * (c[0] - a[0]) + 2 * u * (b[0] - c[0])))
        l = max(1e-6, (n[0] ** 2 + n[1] ** 2) ** .5); pts.append((x, y, n[0] / l, n[1] / l))
    for k in range(0, 61, 4 if droit else 6):                       # les traverses
        x, y, u, v = pts[min(60, k + 2)]
        for q in range(-10, 11):
            X, Y = round(x + u * q * .55), round(y + v * q * .55)
            if 0 <= X < 16 and 0 <= Y < 16:
                t.met(X, Y, "bois", 3)
    for x, y, u, v in pts:
        for s in (-3.4, 3.4):
            X, Y = round(x + u * s), round(y + v * s)
            if 0 <= X < 16 and 0 <= Y < 16: t.met(X, Y, "fer", 4 if s < 0 else 3)
    if but:
        t.rect(3, 6, 12, 9, "rouge", 3); t.rect(3, 6, 12, 6, "rouge", 5); t.rect(3, 9, 12, 9, "rouge", 1); t.met(5, 7, "creme", 5); t.met(10, 7, "creme", 5)
    return t


def mi_levier(fond, cote):
    t = fond.copie()
    t.rect(3, 11, 12, 14, "fer", 1); t.rect(3, 11, 12, 11, "fer", 4); t.rect(6, 10, 9, 11, "fer", 2)
    for k in range(9):
        x = 7 + (k * 5 // 9) * (1 if cote else -1) + (cote and 1)
        t.rect(x, 10 - k, x + 1, 10 - k, "bois", 5 if k % 3 else 3)
    x = 7 + 4 * (1 if cote else -1) + (cote and 1)
    t.rect(x - 1, 0, x + 2, 3, "rouge" if cote else "feuille", 3); t.rect(x - 1, 0, x + 2, 0, "rouge" if cote else "feuille", 5)
    return t


def mi_cristal(fond):
    t = fond.copie(); t.rect(2, 14, 13, 14, "basalte", 0)
    for (x0, h, w, n) in ((3, 6, 2, 1), (10, 8, 2, 1), (6, 12, 3, 2)):
        for y in range(h):
            l = w if y > 2 else y
            for x in range(-l, l + 1): t.met(min(15, max(0, x0 + 1 + x)), 14 - h + y, "cristal", min(3, 3 if x < 0 else n if x else 2))
    return t


def mi_roche(fond):
    t = fond.copie(); t.rect(3, 14, 13, 14, "basalte", 0)
    for y in range(6, 14):
        for x in range(2, 14):
            d = ((x - 7.5) / 5.6) ** 2 + ((y - 10.5) / 4) ** 2
            if d < 1: t.met(x, y, "basalte", 4 if x + y < 14 and d > .35 else 3 if x < 9 else 2)
    t.met(9, 9, "or", 3); t.met(10, 10, "or", 2); t.met(6, 11, "basalte", 1); t.met(7, 11, "basalte", 1)
    return t


def mi_tonneau(fond):
    t = fond.copie(); t.rect(3, 14, 12, 14, "basalte", 0)
    for y in range(2, 14):
        w = 4 if y in (2, 3, 12, 13) else 5
        for x in range(8 - w, 8 + w): t.met(x, y, "bois", 4 if x < 6 else 3 if x < 10 else 2)
    for y in (4, 11): t.rect(3, y, 12, y, "fer", 2)
    t.rect(4, 2, 11, 2, "bois", 5); t.rect(5, 3, 10, 3, "bois", 1)
    return t


def mi_lampe(fond, allumee=True):
    t = fond.copie(); t.rect(5, 14, 10, 14, "basalte", 0)
    t.rect(7, 6, 8, 14, "bois", 2); t.rect(5, 14, 10, 14, "bois", 1)
    t.rect(5, 1, 10, 7, "fer", 1); t.rect(6, 2, 9, 6, "flamme" if allumee else "obsidienne", 2 if allumee else 2)
    if allumee: t.rect(7, 3, 8, 5, "flamme", 3)
    t.rect(4, 0, 11, 1, "or", 2); t.rect(5, 7, 10, 7, "or", 2)
    return t


def mi_grande_lampe(fond):
    """Une des lampes mères, éteinte : un globe de cuivre plus haut qu'un enfant."""
    t = fond.copie(); t.rect(2, 14, 13, 14, "basalte", 0)
    t.rect(3, 12, 12, 14, "cuivre", 1); t.rect(3, 12, 12, 12, "cuivre", 3)
    for y in range(1, 12):
        for x in range(2, 14):
            d = ((x - 7.5) ** 2 + (y - 6.3) ** 2) ** .5
            if d < 3.6: t.met(x, y, "obsidienne", 2 if x + y > 12 else 3)
            elif d < 5.4: t.met(x, y, "cuivre", 3 if x + y < 12 else 1)
    t.met(6, 4, "obsidienne", 5); t.met(5, 5, "obsidienne", 5)
    return t


def mi_grande_lampe_on(fond):
    t = mi_grande_lampe(fond)
    for y in range(1, 12):
        for x in range(2, 14):
            d = ((x - 7.5) ** 2 + (y - 6.3) ** 2) ** .5
            if d < 3.6: t.met(x, y, "flamme", 3 if d < 1.8 else 2)
    return t


def mi_etai(fond):
    t = fond.copie(); t.rect(4, 15, 11, 15, "basalte", 0)
    t.rect(5, 2, 10, 14, "bois", 3); t.rect(5, 2, 6, 14, "bois", 5); t.rect(10, 2, 10, 14, "bois", 1)
    t.rect(1, 0, 14, 2, "bois", 4); t.rect(1, 2, 14, 2, "bois", 1); t.rect(5, 6, 10, 6, "fer", 2); t.rect(5, 11, 10, 11, "fer", 2)
    return t


def mi_minerai(fond):
    t = fond.copie(); t.rect(1, 14, 14, 14, "basalte", 0)
    t.rect(1, 6, 14, 13, "bois", 3); t.rect(1, 9, 14, 9, "bois", 1); t.rect(1, 6, 1, 13, "bois", 5); t.rect(14, 6, 14, 13, "bois", 1)
    for (x, y, c) in ((2, 5, "basalte"), (4, 4, "or"), (6, 3, "basalte"), (8, 4, "or"), (10, 4, "basalte"), (12, 5, "or")): t.rect(x, y, x + 1, y + 1, c, 3); t.met(x, y, c, 4 if c == "basalte" else 3)
    return t


def mi_wagonnet(fond):
    t = fond.copie(); t.rect(2, 15, 13, 15, "basalte", 0)
    for y in range(4, 12):
        k = (y - 4) // 3
        t.rect(1 + k, y, 14 - k, y, "fer", 2 if y > 5 else 4)
    t.rect(3, 6, 4, 10, "fer", 3); t.rect(3, 3, 12, 4, "basalte", 2); t.met(6, 3, "or", 3); t.met(10, 3, "or", 3)
    for x in (4, 10): t.rect(x, 12, x + 2, 14, "fer", 0); t.met(x + 1, 13, "fer", 4)
    return t


def mi_champi(fond):
    t = fond.copie()
    for (x, y, w) in ((5, 5, 4), (11, 9, 3)):
        t.rect(x - 1, y + 2, x, y + 7 - (w == 3), "creme", 3)
        for q in range(4): t.rect(x - min(w, 1 + q), y - 2 + q, x + min(w, 1 + q) - 1, y - 2 + q, "cristal", 2 if q < 3 else 1)
        t.met(x - 1, y, "cristal", 3); t.met(x + 1, y + 1, "cristal", 3)
    return t


def mi_canari(fond):
    """La cage du canari : la moitié de la ville lui doit la vie, et il le sait."""
    t = fond.copie(); t.rect(4, 14, 11, 14, "basalte", 0)
    t.rect(7, 11, 8, 14, "bois", 2); t.rect(3, 10, 12, 11, "or", 2)
    for x in (3, 6, 9, 12): t.rect(x, 3, x, 10, "or", 3)
    t.rect(4, 2, 11, 2, "or", 3); t.rect(6, 1, 9, 1, "or", 2); t.rect(7, 6, 8, 8, "flamme", 3); t.met(8, 5, "flamme", 3); t.met(9, 6, "flamme", 1)
    return t


def mi_etabli(fond):
    t = fond.copie(); t.rect(0, 15, 15, 15, "basalte", 0)
    t.rect(0, 7, 15, 9, "bois", 4); t.rect(0, 7, 15, 7, "bois", 5); t.rect(1, 10, 3, 14, "bois", 2); t.rect(12, 10, 14, 14, "bois", 2)
    t.rect(2, 5, 5, 6, "fer", 3); t.rect(3, 3, 3, 5, "bois", 5); t.rect(9, 4, 12, 7, "or", 2); t.rect(10, 5, 11, 6, "flamme", 3)
    return t


def mi_panneau(fond):
    t = fond.copie(); t.rect(5, 15, 10, 15, "basalte", 0)
    t.rect(7, 9, 8, 15, "bois", 2); t.rect(1, 2, 14, 9, "bois", 1); t.rect(2, 3, 13, 8, "bois", 5)
    for y in (4, 6): t.rect(4, y, 11, y, "bois", 2)
    return t


def mi_mur_face(k):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x // 4 * 3 + y // 5 * 5 + k * 2) % 4
            t.met(x, y, "basalte", 1 if x % 4 == 3 and (y + x) % 7 or y % 5 == 4 else 2 + (v == 1))
    t.rect(0, 0, 15, 0, "basalte", 4); t.rect(0, 15, 15, 15, "basalte", 0)
    if k == 1:                                                      # un étai dans le mur
        t.rect(0, 0, 15, 2, "bois", 3); t.rect(0, 0, 15, 0, "bois", 5); t.rect(6, 3, 9, 15, "bois", 3); t.rect(6, 3, 6, 15, "bois", 5); t.rect(9, 3, 9, 15, "bois", 1)
    if k == 2:                                                      # une veine d'or
        for (x, y) in ((1, 12), (2, 11), (3, 11), (4, 10), (5, 9), (6, 9), (7, 8), (8, 6), (9, 6), (10, 5), (11, 4), (12, 4), (13, 3)): t.rect(x, y, x, y + 1, "or", 3); t.met(x, y + 2, "or", 1)
    return t


def mi_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "obsidienne", 0 if (x * 3 + y * 7) % 19 else 1)
    return t


MI_DALLE = ("CRISTAL", "ROCHE", "TONNEAU", "LAMPE", "GRANDE_LAMPE", "GRANDE_LAMPE_ON", "ETAI", "MINERAI", "WAGONNET", "CHAMPI", "CANARI", "ETABLI", "PANNEAU", "VIOLET", "LEVIER_1", "LEVIER_2")
MI_RAILS = ("HB", "GD", "HG", "HD", "BG", "BD")


def tuiles_mine(tuiles):
    S, P = mi_pave(0), mi_terre(0)
    tuiles.update({"MI_SOL_1": S, "MI_SOL_2": mi_pave(1), "MI_GRAVIER": mi_gravier(S), "MI_GRAVIER_M": mi_gravier(P), "MI_PLANCHES": mi_planches(), "MI_TERRE": P,
                   "MI_VIDE_1": mi_gouffre(0), "MI_VIDE_2": mi_gouffre(1), "MI_BORD": mi_bord(), "MI_PONT": mi_pont(),
                   "MI_MUR_1": mi_mur_face(0), "MI_MUR_2": mi_mur_face(1), "MI_MUR_3": mi_mur_face(2), "MI_MUR_DESSUS": mi_mur_dessus(), "MI_VIOLET": sur_sol(tuiles["D_VIOLET"], d_sol(0), S)})
    for n, f in (("CRISTAL", mi_cristal), ("ROCHE", mi_roche), ("TONNEAU", mi_tonneau), ("LAMPE", mi_lampe), ("GRANDE_LAMPE", mi_grande_lampe), ("GRANDE_LAMPE_ON", mi_grande_lampe_on), ("ETAI", mi_etai),
                 ("MINERAI", mi_minerai), ("WAGONNET", mi_wagonnet), ("CHAMPI", mi_champi), ("CANARI", mi_canari), ("ETABLI", mi_etabli), ("PANNEAU", mi_panneau),
                 ("LEVIER_1", lambda b: mi_levier(b, False)), ("LEVIER_2", lambda b: mi_levier(b, True))):
        tuiles["MI_" + n] = f(S); tuiles["MI_%s_M" % n] = f(P)
    tuiles["MI_VIOLET_M"] = sur_sol(tuiles["D_VIOLET"], d_sol(0), P)
    for d in MI_RAILS: tuiles["MI_RAIL_" + d] = mi_rail(d)
    for d in "HBGD": tuiles["MI_BUTOIR_" + d] = mi_rail(d, True)
    ponts_derives(tuiles, "MI_PONT")


NOMS += ["MI_" + n for n in ("SOL_1 SOL_2 GRAVIER GRAVIER_M PLANCHES TERRE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MUR_1 MUR_2 MUR_3 MUR_DESSUS").split()]
NOMS += ["MI_RAIL_" + d for d in MI_RAILS] + ["MI_BUTOIR_" + d for d in "HBGD"] + ["MI_" + n for n in MI_DALLE if n[:3] != "LEV"] + ["MI_%s_M" % n for n in MI_DALLE]
NOMS += ["MI_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.48 : les Monts des Bambous (chapitre 4, monde 5) : mousse, bambous, papier, laque rouge et brume
# ---------------------------------------------------------------------------
def bb_mousse(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x * 5 + y * 11 + graine * 7 + (x * y) % 7) % 29
            t.met(x, y, "mousse", 1 if v in (0, 13) else 3 if v == 5 else 2)
    for (x, y) in (((3, 4), (11, 11)) if graine else ((9, 3), (4, 12), (13, 8))):          # feuilles tombées
        t.met(x, y, "herbe", 6); t.met(x + 1, y + 1, "herbe", 5); t.met(x + 2, y + 1, "herbe", 4)
    return t


def bb_plancher():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bois", 2 if y % 4 == 3 else 5 if (x * 3 + y // 4 * 11) % 19 else 4)
    for y, x in ((0, 6), (4, 13), (8, 3), (12, 10)): t.rect(x, y, x, y + 2, "bois", 3)
    return t


def bb_chemin():
    """Des pas de pierre posés dans la mousse."""
    t = bb_mousse(0)
    for (cx, cy, rx, ry) in ((4, 4, 3.6, 2.8), (12, 5, 3, 3), (6, 12, 3.4, 2.9), (13.4, 12.6, 2.6, 2.5)):
        for y in range(16):
            for x in range(16):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d < 1: t.met(x, y, "vase", 4 if y < cy - 1 and d < .8 else 3 if x < cx + 1 else 2)
                elif d < 1.35 and y > cy: t.met(x, y, "mousse", 0)
    return t


def bb_vide(graine):
    """La mer de brume, dans la vallée."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = math.sin((x + graine * 5) * .39) * 2.2 + math.sin(x * .8 + graine) + y
            t.met(x, y, "vase", 3 if int(v) % 8 < 3 else 4)
    if graine:
        for (x, y) in ((4, 9), (5, 8), (6, 9), (7, 10)): t.met(x, y, "vase", 2)
    return t


def bb_bord():
    t = bb_vide(0); t.rect(0, 0, 15, 1, "mousse", 1); t.rect(0, 2, 15, 2, "mousse", 0)
    for x in range(16):
        h = 6 + (x * 5 % 7) // 2
        for y in range(3, h): t.met(x, y, "roche", 2 if (x + y) % 4 else 1)
        t.met(x, h, "roche", 0 if x % 3 else 1)
    for x in (3, 8, 13): t.met(x, 3, "mousse", 1); t.met(x, 4, "mousse", 1)
    return t


def bb_pont():
    """Un pont laqué de rouge."""
    t = bb_vide(0)
    for x in range(16): t.rect(x, 3, x, 12, "bois", 2 if x % 4 == 3 else 5 if x % 4 == 0 else 4)
    t.rect(0, 1, 15, 2, "rouge", 3); t.rect(0, 1, 15, 1, "rouge", 5); t.rect(0, 13, 15, 14, "rouge", 2); t.rect(0, 13, 15, 13, "rouge", 4)
    for x in (2, 10): t.rect(x, 0, x + 1, 2, "rouge", 1); t.rect(x, 12, x + 1, 14, "rouge", 0)
    return t


def bb_eau(haut=False):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x + int(2 * math.sin(y * .9))) % 16
            t.met(x, y, "eau", 3 if y in (4, 11) and 2 < v < 8 else 1 if y in (6, 13) and 8 < v < 14 else 2)
    for (x, y) in ((3, 8), (11, 2), (12, 14)): t.met(x, y, "feuille", 5); t.met(x, y - 1, "feuille", 6)
    if haut: t.rect(0, 0, 15, 1, "vase", 3); t.rect(0, 2, 15, 2, "vase", 1); t.rect(0, 3, 15, 3, "eau", 0)
    return t


def bb_brume(graine):
    """Un paquet de brume : on ne voit rien, et on ne passe pas."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = math.sin(x * .55 + graine * 2) + math.sin(y * .7 + x * .3 + graine) + math.sin((x + y) * .4)
            t.met(x, y, "marbre", 4 if v > .9 else 3 if v > -.4 else 2)
    return t


def bb_ombre(t, x0, x1, y=14): t.rect(x0, y, x1, y, "mousse", 0)


def bb_bambou(fond):
    t = fond.copie(); bb_ombre(t, 2, 13, 15)
    for (x, c) in ((2, 3), (6, 4), (11, 3)):
        t.rect(x, 0, x + 2, 15, "feuille", c); t.rect(x, 0, x, 15, "feuille", c + 2); t.rect(x + 2, 0, x + 2, 15, "feuille", c - 2)
        for y in range((x * 3) % 5, 16, 5): t.rect(x, y, x + 2, y, "feuille", 6); t.rect(x, y + 1, x + 2, y + 1, "feuille", 1)
    for (x, y, s) in ((4, 3, 1), (9, 6, 1), (10, 2, -1), (5, 10, -1), (13, 9, 1)):
        for k in range(4): t.met(max(0, min(15, x + s * k)), y + k // 2, "herbe", 6 if k < 2 else 5)
    return t


def bb_pousse(fond):
    t = fond.copie(); bb_ombre(t, 3, 12)
    for (x, h) in ((3, 5), (7, 9), (11, 6)):
        for k in range(h):
            w = 1 if k > h - 3 else 2
            t.rect(x, 14 - k, x + w, 14 - k, "gres", 3 if k % 3 else 1)
        t.met(x, 14 - h, "herbe", 6); t.met(x, 15 - h, "herbe", 5); t.met(x, 14, "gres", 1)
    return t


def bb_roche(fond):
    t = fond.copie(); bb_ombre(t, 3, 13)
    for y in range(5, 14):
        for x in range(1, 15):
            d = ((x - 7.5) / 6.2) ** 2 + ((y - 10) / 4.6) ** 2
            if d < 1: t.met(x, y, "mousse" if y < 8 + (x * 3 % 4) // 2 else "vase", 3 if y < 7 else 2)
    for (x, y) in ((5, 11), (6, 11), (10, 12)): t.met(x, y, "vase", 1)
    for x in range(3, 8): t.met(x, 10, "vase", 4)
    return t


def bb_papier(t, x0, y0, x1, y1, allume, c="rouge"):
    """Un corps de lanterne en papier plissé."""
    for y in range(y0, y1 + 1):
        r = 1 if y in (y0, y1) else 0
        for x in range(x0 + r, x1 + 1 - r):
            m = (x - x0) / max(1, x1 - x0)
            if allume: t.met(x, y, "flamme", 4 if .3 < m < .7 else 3 if .12 < m < .88 else 2)
            else: t.met(x, y, "creme", (4 if .25 < m < .7 else 3 if m < .88 else 2) - (y - y0) % 3 // 2)
        if allume and (y - y0) % 3 == 2: t.met(x0 + r, y, "flamme", 1); t.met(x1 - r, y, "flamme", 1)
    t.rect(x0 + 1, y0 - 1, x1 - 1, y0 - 1, c, 2); t.rect(x0 + 1, y1 + 1, x1 - 1, y1 + 1, c, 2)


def bb_lampion(fond):
    t = fond.copie(); bb_ombre(t, 3, 8)
    t.rect(4, 1, 5, 14, "bois", 2); t.rect(4, 1, 4, 14, "bois", 4); t.rect(4, 1, 12, 1, "bois", 4)
    t.met(11, 2, "bois", 1); bb_papier(t, 8, 4, 14, 10, True); t.met(11, 12, "rouge", 4); t.met(11, 13, "rouge", 3)
    return t


def bb_lanterne(fond, allumee):
    """Les lanternes du sentier : un pied de pierre, une cage de papier, un petit toit."""
    t = fond.copie(); bb_ombre(t, 2, 13, 15)
    t.rect(4, 13, 11, 14, "vase", 2); t.rect(4, 13, 11, 13, "vase", 4); t.rect(6, 10, 9, 12, "vase", 3); t.rect(9, 10, 9, 12, "vase", 1)
    bb_papier(t, 4, 4, 11, 8, allumee); t.rect(4, 4, 4, 8, "bois", 1); t.rect(11, 4, 11, 8, "bois", 1); t.rect(7, 4, 8, 4, "bois", 1)
    t.rect(3, 9, 12, 9, "vase", 4)
    for k in range(3): t.rect(1 + k * 2, 3 - k, 14 - k * 2, 3 - k, "toit", 3 - (k == 0) * 2 + (k == 2))
    if not allumee: t.met(7, 7, "fer", 1); t.met(8, 7, "fer", 1)
    return t


def bb_foyer(fond):
    t = fond.copie(); bb_ombre(t, 2, 13, 15)
    t.rect(3, 9, 12, 13, "fer", 2); t.rect(2, 9, 13, 9, "fer", 4); t.rect(4, 14, 5, 15, "fer", 1); t.rect(10, 14, 11, 15, "fer", 1); t.rect(12, 10, 12, 13, "fer", 1)
    for (x, h) in ((4, 3), (5, 5), (6, 7), (7, 9), (8, 8), (9, 6), (10, 5), (11, 2)):
        for k in range(h): t.met(x, 8 - k, "flamme", 3 if k < h * .4 else 2 if k < h * .75 else 1)
    t.rect(7, 6, 8, 8, "flamme", 4)
    return t


def bb_table(fond):
    t = fond.copie(); t.rect(1, 14, 14, 14, "bois", 1)
    t.rect(0, 7, 15, 10, "rouge", 2); t.rect(0, 7, 15, 7, "rouge", 4); t.rect(0, 10, 15, 10, "rouge", 0); t.rect(1, 11, 2, 13, "rouge", 1); t.rect(13, 11, 14, 13, "rouge", 1)
    t.rect(4, 4, 8, 7, "toit", 3); t.rect(4, 4, 8, 4, "toit", 4); t.rect(9, 5, 9, 6, "toit", 2); t.rect(5, 3, 7, 3, "toit", 1); t.rect(11, 6, 13, 7, "creme", 5); t.rect(11, 8, 13, 8, "creme", 2)
    return t


def bb_stele(fond):
    t = fond.copie(); bb_ombre(t, 3, 13, 15)
    t.rect(4, 2, 11, 14, "vase", 3); t.rect(5, 1, 10, 1, "vase", 4); t.rect(4, 2, 4, 14, "vase", 4); t.rect(11, 2, 11, 14, "vase", 1); t.rect(3, 13, 12, 14, "vase", 2)
    for y, a, b in ((4, 6, 9), (6, 6, 8), (8, 7, 9), (10, 6, 9)): t.rect(a, y, b, y, "vase", 1)
    for (x, y) in ((4, 12), (5, 12), (4, 11), (10, 13), (11, 12), (6, 1), (7, 1)): t.met(x, y, "mousse", 3)
    return t


def bb_poteau(fond):
    """Un pilier laqué."""
    t = fond.copie(); bb_ombre(t, 3, 12, 15)
    t.rect(5, 2, 10, 14, "rouge", 3); t.rect(5, 2, 6, 14, "rouge", 5); t.rect(10, 2, 10, 14, "rouge", 1); t.rect(4, 13, 11, 15, "vase", 3); t.rect(4, 15, 11, 15, "vase", 1)
    t.rect(1, 0, 14, 2, "rouge", 2); t.rect(1, 0, 14, 0, "rouge", 4); t.rect(5, 4, 10, 4, "or", 3)
    return t


def bb_jarre(fond):
    t = fond.copie(); bb_ombre(t, 3, 13)
    for y in range(3, 14):
        w = 3 if y in (3, 4) else 5 if 6 < y < 11 else 4
        for x in range(8 - w, 8 + w): t.met(x, y, "gres", 3 if x < 6 else 2 if x < 11 else 1)
    t.rect(5, 2, 10, 2, "gres", 4); t.rect(6, 3, 9, 3, "gres", 0); t.rect(3, 8, 12, 8, "toit", 3); t.rect(4, 9, 11, 9, "toit", 2)
    return t


def bb_carillon(fond):
    t = fond.copie(); bb_ombre(t, 2, 13)
    t.rect(2, 1, 13, 2, "bois", 4); t.rect(2, 2, 13, 2, "bois", 2); t.rect(2, 3, 2, 14, "bois", 3); t.rect(13, 3, 13, 14, "bois", 1)
    for x, h in ((4, 9), (6, 6), (8, 8), (10, 5)): t.met(x, 3, "creme", 5); t.rect(x, 4, x + 1, 3 + h, "feuille", 5); t.rect(x + 1, 4, x + 1, 3 + h, "feuille", 3); t.met(x, 4, "feuille", 6)
    t.rect(7, 13, 9, 14, "or", 3)
    return t


def bb_panneau(fond):
    t = fond.copie(); bb_ombre(t, 5, 10, 15)
    t.rect(7, 9, 8, 15, "bois", 2); t.rect(1, 2, 14, 9, "bois", 1); t.rect(2, 3, 13, 8, "creme", 4)
    for y in (4, 6): t.rect(4, y, 11, y, "bois", 2)
    t.rect(0, 1, 15, 1, "rouge", 3)
    return t


def bb_paravent(fond):
    t = fond.copie(); t.rect(0, 15, 15, 15, "bois", 1)
    t.rect(0, 1, 15, 14, "bois", 2)
    for x in (1, 6, 11): t.rect(x, 2, x + 3, 13, "creme", 5 if x != 6 else 4)
    for (x, y) in ((2, 10), (3, 9), (7, 7), (8, 6), (9, 5), (12, 4), (13, 5)): t.met(x, y, "feuille", 4)
    t.rect(2, 11, 3, 12, "feuille", 3); t.rect(12, 9, 13, 11, "fleur_rose", 1)
    return t


def bb_panda(sol):
    """Monsieur Pataud, deux cases de large ; il dort."""
    im = {}
    for y in range(16):
        for x in range(32):
            c = None
            if ((x - 18) / 11.5) ** 2 + ((y - 9) / 6.2) ** 2 < 1: c = ("neige", 3 if y < 10 else 2 if y < 13 else 1)
            if ((x - 7) / 5.6) ** 2 + ((y - 9) / 5) ** 2 < 1: c = ("neige", 4 if y < 9 else 3)
            for (a, b, r) in ((3.5, 4.4, 2), (10.5, 4, 2)):
                if (x - a) ** 2 + (y - b) ** 2 < r * r: c = ("noir", 1)
            if ((x - 14.5) / 2.6) ** 2 + ((y - 10.5) / 4.6) ** 2 < 1 or ((x - 26) / 3.2) ** 2 + ((y - 12) / 3) ** 2 < 1 or 12 <= x <= 16 and y < 7 and ((x - 14) / 3) ** 2 + ((y - 7) / 4) ** 2 < 1: c = ("noir", 1)
            if c: im[x, y] = c
    for (x, y) in ((4, 9), (5, 9), (4, 10), (8, 9), (9, 9), (9, 10)): im[x, y] = ("noir", 1)
    for (x, y) in ((6, 11), (7, 11)): im[x, y] = ("noir", 0)
    for x in (27, 28): im[x, 13] = ("fleur_rose", 2)
    r = []
    for d in (0, 16):
        t = sol.copie(); t.rect(2 if not d else 0, 15, 15 if not d else 12, 15, "bois", 0)
        for (x, y), (c, n) in im.items():
            if d <= x < d + 16: t.met(x - d, y, c, n)
        r.append(t)
    return r


def bb_maison(fond):
    """Une petite maison de Douce-Pluie : toit bleu, murs de papier, porte ronde."""
    t = fond.copie(); bb_ombre(t, 1, 14, 15)
    t.rect(2, 8, 13, 14, "creme", 4); t.rect(2, 8, 2, 14, "bois", 1); t.rect(13, 8, 13, 14, "bois", 1); t.rect(2, 14, 13, 14, "bois", 2)
    for x in (4, 11): t.rect(x, 9, x + 1, 12, "flamme", 3); t.rect(x, 11, x + 1, 11, "bois", 3)
    t.rect(6, 9, 9, 14, "bois", 1); t.rect(7, 9, 8, 14, "rouge", 3); t.met(8, 12, "or", 4)
    for y in range(8):
        a = max(0, 5 - y); a = 0 if y == 7 else a
        for x in range(a, 16 - a): t.met(x, y, "toit", 4 if y == 0 else 1 if y == 7 else 3 if x % 3 else 2)
    t.met(0, 6, "toit", 4); t.met(15, 6, "toit", 4); t.rect(5, 0, 10, 0, "or", 2)
    return t


def bb_mur(k):
    """Des bambous serrés (la forêt), un paravent de bois, ou un lampion accroché."""
    t = Tuile()
    for x in range(16):
        p = x % 4
        for y in range(16): t.met(x, y, "feuille", (4 if p == 0 else 3 if p == 1 else 2 if p == 2 else 0) - (1 if y > 11 and p < 3 else 0))
    for x in range(0, 16, 4):
        for y in range((x * 3 + k * 2) % 6, 16, 6): t.rect(x, y, x + 2, y, "feuille", 6); t.rect(x, min(15, y + 1), x + 2, min(15, y + 1), "feuille", 1)
    t.rect(0, 15, 15, 15, "feuille", 0)
    if k == 1: bb_papier(t, 4, 5, 11, 11, True); t.rect(7, 0, 8, 3, "bois", 1)
    if k == 2:
        for (x, y) in ((2, 4), (3, 5), (4, 5), (5, 6), (12, 8), (11, 9), (10, 9), (9, 10)): t.met(x, y, "herbe", 6)
    return t


def bb_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x * 7 + y * 5 + (x * y) % 9) % 11
            t.met(x, y, "feuille", 2 if v < 3 else 0 if v == 7 else 1)
    for (x, y) in ((2, 3), (9, 1), (12, 9), (5, 11), (8, 6)):
        for k in range(3): t.met(x + k, y + k, "feuille", 4 - k)
    return t


BB_DALLE = ("FOUGERE", "BAMBOU", "POUSSE", "ROCHE", "LAMPION", "FOYER", "TABLE", "STELE", "POTEAU", "JARRE", "CARILLON", "VIOLET", "PANNEAU", "LANTERNE", "LANTERNE_ON", "PARAVENT")


def bb_fougere(fond):
    t = fond.copie()
    for (x, y) in ((4, 11), (11, 7)):
        for s in (-1, 1):
            for k in range(4): t.met(x + s * k, y - 3 + k // 2 + (k == 3), "herbe", 6 - k // 2); t.met(x + s * k, y - 1 + k // 2, "herbe", 4)
        t.rect(x, y - 3, x, y, "herbe", 3)
    t.met(8, 13, "fleur_blanche", 1); t.met(6, 4, "fleur_blanche", 1)
    return t


def tuiles_bambou(tuiles):
    S, P = bb_mousse(0), bb_plancher(); g, d = bb_panda(bb_pont())
    tuiles.update({"BB_SOL_1": S, "BB_SOL_2": bb_mousse(1), "BB_CHEMIN": bb_chemin(), "BB_PLANCHER": P, "BB_VIDE_1": bb_vide(0), "BB_VIDE_2": bb_vide(1), "BB_BORD": bb_bord(), "BB_PONT": bb_pont(),
                   "BB_EAU": bb_eau(), "BB_EAU_H": bb_eau(True), "BB_BRUME_1": bb_brume(0), "BB_BRUME_2": bb_brume(1), "BB_PANDA_G": g, "BB_PANDA_D": d, "BB_PANDA_GH": bb_panda(S)[0], "BB_PANDA_DH": bb_panda(S)[1], "BB_MAISON": bb_maison(S),
                   "BB_MUR_1": bb_mur(0), "BB_MUR_2": bb_mur(1), "BB_MUR_3": bb_mur(2), "BB_MUR_DESSUS": bb_mur_dessus()})
    F = dict(FOUGERE=bb_fougere, BAMBOU=bb_bambou, POUSSE=bb_pousse, ROCHE=bb_roche, LAMPION=bb_lampion, FOYER=bb_foyer, TABLE=bb_table, STELE=bb_stele, POTEAU=bb_poteau, JARRE=bb_jarre, CARILLON=bb_carillon,
             PANNEAU=bb_panneau, PARAVENT=bb_paravent, LANTERNE=lambda b: bb_lanterne(b, False), LANTERNE_ON=lambda b: bb_lanterne(b, True), VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in BB_DALLE: tuiles["BB_" + n] = F[n](S); tuiles["BB_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "BB_PONT")


NOMS += ["BB_" + n for n in ("SOL_1 SOL_2 CHEMIN PLANCHER PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD EAU EAU_H BRUME_1 BRUME_2 PANDA_G PANDA_D PANDA_GH PANDA_DH MAISON MUR_1 MUR_2 MUR_3 MUR_DESSUS").split()]
NOMS += ["BB_" + n for n in BB_DALLE] + ["BB_%s_M" % n for n in BB_DALLE]
NOMS += ["BB_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.49 : le Vallon des Échos (chapitre 4, monde 6) : alpage clair, orgues de pierre, cuivres et cloches
# ---------------------------------------------------------------------------
def ec_pre(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x * 7 + y * 5 + graine * 3 + (x * y) % 5) % 23
            t.met(x, y, "herbe", 4 if v in (1, 12) else 6 if v == 7 else 5)
    for (x, y) in (((2, 5), (10, 12), (13, 3)) if graine else ((6, 2), (12, 9))): t.met(x, y, "herbe", 7); t.met(x, y + 1, "herbe", 3)
    return t


def ec_chemin():
    """Un chemin de galets clairs."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "creme", 2 if (x * 5 + y * 3 + x * y % 4) % 9 else 1)
    for (cx, cy, r) in ((3, 3, 2), (9, 2, 2), (14, 5, 2), (5, 8, 2), (11, 9, 2), (2, 13, 2), (8, 14, 2), (14, 13, 2)):
        for y in range(16):
            for x in range(16):
                d = (x - cx) ** 2 + ((y - cy) * 1.25) ** 2
                if d <= r * r + .5: t.met(x, y, "creme", 5 if d < 2 and y <= cy else 4 if y <= cy else 3)
    return t


def ec_dalle():
    """Le sol des salles : de grands carreaux de pierre bleue, un filet de cuivre."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "marbre", 0 if x == 15 or y == 15 else 2 if (x == 0 or y == 0) else 1 if (x * 3 + y * 7) % 17 else 2)
    for (x, y) in ((7, 7), (8, 7), (7, 8), (8, 8)): t.met(x, y, "cuivre", 2)
    return t


def ec_vide(graine):
    """La vallée, tout en bas, bleue de distance."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bleu", 2 if (x + y * 3 + graine * 4) % 13 else 1)
    if graine:
        for k in range(5): t.met(3 + k, 10 - k // 2, "bleu", 3); t.met(4 + k, 10 - k // 2, "bleu", 3)
        for k in range(4): t.met(9 + k, 5 - k // 2, "bleu", 3)
    return t


def ec_bord():
    t = ec_vide(0); t.rect(0, 0, 15, 1, "herbe", 3); t.rect(0, 2, 15, 2, "herbe", 1)
    for x in range(16):
        h = 7 + (x // 4 * 5) % 4
        for y in range(3, h): t.met(x, y, "obsidienne", 1 if x % 4 == 3 else 4 if x % 4 == 0 else 3)
        t.met(x, h, "obsidienne", 0)
    return t


def ec_pont():
    t = ec_vide(0)
    for x in range(16): t.rect(x, 3, x, 12, "bois", 2 if x % 4 == 3 else 6 if x % 4 == 0 else 5)
    t.rect(0, 1, 15, 2, "cuivre", 2); t.rect(0, 1, 15, 1, "cuivre", 3); t.rect(0, 13, 15, 14, "cuivre", 1); t.rect(0, 13, 15, 13, "cuivre", 3)
    for x in (3, 11): t.rect(x, 0, x + 1, 2, "or", 3); t.rect(x, 12, x + 1, 14, "or", 2)
    return t


def ec_tuyau(t, x, w, y0, y1, c="obsidienne", d=0):
    for y in range(y0, y1 + 1):
        for k in range(w): t.met(x + k, y, c, min(5, max(0, (4 if k == 0 else 1 if k == w - 1 else 3 - (k > w // 2)) + d)))
    t.rect(x, y0, x + w - 1, y0, c, min(5, 5 + d) if c == "obsidienne" else 4)


def ec_mur(k):
    """Des orgues de pierre ; parfois une corne de cuivre."""
    t = Tuile(); t.rect(0, 0, 15, 15, "obsidienne", 0)
    for i in range(4): ec_tuyau(t, i * 4, 4, (i * 5 + k * 3) % 4, 15, d=0)
    for i in range(4):
        y = (i * 5 + k * 3) % 4 + 8; t.rect(i * 4 + 1, y, i * 4 + 2, y + 1, "obsidienne", 0); t.met(i * 4 + 1, y + 2, "obsidienne", 5)
    if k == 1:
        for y in range(16):
            for x in range(16):
                d = (x - 7.5) ** 2 + (y - 8) ** 2
                if d < 9: t.met(x, y, "obsidienne", 0)
                elif d < 26: t.met(x, y, "or", 4 if x + y < 12 else 3 if x + y < 18 else 1)
    return t


def ec_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16):
            i, j = (x + (y // 4 % 2) * 2) % 4, y % 4
            t.met(x, y, "obsidienne", 0 if i == 3 or j == 3 else 2 if i == 0 or j == 0 else 1)
    return t


EC_C = ("rouge", "fleur_jaune", "bleu")
EC_K = ((1, 3, 4, 5), (0, 0, 1, 2), (1, 2, 3, 4))


def ec_colonne(haut, g):
    """Une colonne sonore, levée ou baissée ; sa couleur, et un, deux ou trois traits."""
    t = ec_dalle(); c, (s, m, l, b) = EC_C[g], EC_K[g]
    if haut:
        t.rect(2, 14, 13, 15, "obsidienne", 0)
        for y in range(3, 14):
            for x in range(2, 14): t.met(x, y, "obsidienne", 4 if x < 4 else 3 if x < 9 else 2 if x < 12 else 1)
        for y in range(0, 6):
            for x in range(1, 15):
                d = ((x - 7.5) / 6.8) ** 2 + ((y - 2.6) / 2.9) ** 2
                if d < 1: t.met(x, y, c, b if d < .35 else l if y < 3 else m)
        t.rect(2, 7, 13, 12, c, m); t.rect(2, 7, 13, 7, c, b); t.rect(2, 12, 13, 12, c, s)
        for k in range(g + 1): t.rect(8 - g * 2 + k * 4 - 1, 8, 8 - g * 2 + k * 4, 11, "marbre", 4)
    else:
        for y in range(3, 14):
            for x in range(2, 14):
                d = ((x - 7.5) / 6) ** 2 + ((y - 8) / 5.3) ** 2
                if d < 1: t.met(x, y, c if d < .72 else "obsidienne", m if d < .72 else 1)
        for k in range(g + 1): t.rect(8 - g * 2 + k * 4 - 1, 6, 8 - g * 2 + k * 4, 9, "marbre", 4)
    return t


def ec_pierre(g):
    """Une pierre qui sonne."""
    t = ec_dalle(); c, (s, m, l, b) = EC_C[g], EC_K[g]; t.rect(3, 14, 13, 15, "obsidienne", 0)
    for y in range(1, 15):
        w = 3 + min(3, y // 2)
        for x in range(8 - w, 8 + w): t.met(x, y, "marbre", 4 if x < 6 else 3 if x < 10 else 1)
    for y in range(4, 13):
        for x in range(3, 13):
            d = (x - 7.5) ** 2 + (y - 8.2) ** 2
            if d < 17 and d > 9: t.met(x, y, c, m)
            elif d <= 9: t.met(x, y, c, b if d < 3 else l)
    for k in range(g + 1): t.rect(8 - g * 2 + k * 4 - 1, 2, 8 - g * 2 + k * 4, 3, c, s)
    return t


def ec_ombre(t, x0, x1, y=14): t.rect(x0, y, x1, y, "obsidienne", 1)


def ec_orgue(fond):
    t = fond.copie(); ec_ombre(t, 1, 14, 15)
    for x, w, y in ((1, 4, 5), (5, 5, 0), (10, 5, 3)): ec_tuyau(t, x, w, y, 14)
    for x, y in ((2, 9), (7, 5), (12, 8)): t.rect(x, y, x + 1, y + 1, "obsidienne", 0); t.met(x, y + 2, "obsidienne", 5)
    return t


def ec_buisson(fond):
    t = fond.copie(); ec_ombre(t, 2, 13)
    for y in range(4, 14):
        for x in range(1, 15):
            d = ((x - 7.5) / 6.4) ** 2 + ((y - 9) / 4.8) ** 2
            if d < 1: t.met(x, y, "feuille", 5 if (x * 3 + y * 5) % 7 == 0 else 4 if x + y < 15 else 3)
    for (x, y) in ((5, 7), (9, 6), (11, 10), (4, 11), (8, 11)): t.met(x, y, "fleur_rose", 1); t.met(x + 1, y, "fleur_rose", 2); t.met(x, y + 1, "fleur_rose", 0)
    return t


def ec_roche(fond):
    t = fond.copie(); ec_ombre(t, 2, 13)
    for y in range(4, 14):
        for x in range(1, 15):
            d = ((x - 7.5) / 6.3) ** 2 + ((y - 9.4) / 4.8) ** 2
            if d < 1: t.met(x, y, "obsidienne", 5 if x + y < 11 else 4 if x + y < 17 else 2)
    for (x, y) in ((8, 8), (9, 9), (9, 10), (5, 11)): t.met(x, y, "obsidienne", 1)
    return t


def ec_lampe(fond):
    t = fond.copie(); ec_ombre(t, 5, 11, 15)
    t.rect(7, 7, 8, 15, "cuivre", 1); t.rect(7, 7, 7, 15, "cuivre", 3); t.rect(5, 1, 10, 7, "cuivre", 2); t.rect(6, 2, 9, 6, "flamme", 3); t.rect(7, 3, 8, 5, "flamme", 4); t.rect(4, 0, 11, 1, "cuivre", 3)
    return t


def ec_gong(fond):
    t = fond.copie(); ec_ombre(t, 1, 14, 15)
    t.rect(1, 1, 14, 2, "bois", 3); t.rect(1, 1, 14, 1, "bois", 5); t.rect(1, 1, 2, 15, "bois", 3); t.rect(13, 1, 14, 15, "bois", 2)
    for y in range(3, 14):
        for x in range(3, 13):
            d = (x - 7.5) ** 2 + (y - 8.4) ** 2
            if d < 24: t.met(x, y, "or", 4 if d < 2 else 2 if 9 < d < 13 else 3 if x + y < 17 else 2)
    return t


def ec_pupitre(fond):
    t = fond.copie(); ec_ombre(t, 4, 11, 15)
    t.rect(7, 8, 8, 14, "bois", 2); t.rect(4, 14, 11, 15, "bois", 3); t.rect(1, 2, 14, 9, "bois", 3); t.rect(2, 1, 13, 7, "creme", 5); t.rect(7, 1, 8, 7, "creme", 2)
    for y in (3, 5): t.rect(3, y, 6, y, "obsidienne", 3); t.rect(9, y, 12, y, "obsidienne", 3)
    for (x, y) in ((4, 2), (6, 4), (10, 4), (12, 2)): t.met(x, y, "obsidienne", 0)
    return t


def ec_diapason(fond):
    t = fond.copie(); ec_ombre(t, 4, 12, 15)
    for x in (3, 10): t.rect(x, 0, x + 2, 8, "marbre", 3); t.rect(x, 0, x, 8, "marbre", 4); t.rect(x + 2, 0, x + 2, 8, "marbre", 0)
    t.rect(4, 8, 11, 10, "marbre", 2); t.rect(4, 8, 11, 8, "marbre", 1); t.rect(7, 10, 9, 14, "marbre", 3); t.rect(9, 10, 9, 14, "marbre", 0); t.rect(5, 14, 11, 15, "obsidienne", 3)
    return t


def ec_poteau(fond):
    t = fond.copie(); ec_ombre(t, 3, 13, 15)
    t.rect(4, 3, 11, 13, "marbre", 2); t.rect(4, 3, 5, 13, "marbre", 4); t.rect(10, 3, 11, 13, "marbre", 0); t.rect(2, 0, 13, 2, "cuivre", 2); t.rect(2, 0, 13, 0, "cuivre", 3); t.rect(2, 13, 13, 15, "cuivre", 2); t.rect(2, 15, 13, 15, "cuivre", 0)
    return t


def ec_tambour(fond):
    t = fond.copie(); ec_ombre(t, 2, 13, 15)
    t.rect(2, 5, 13, 14, "rouge", 3); t.rect(2, 5, 3, 14, "rouge", 4); t.rect(12, 5, 13, 14, "rouge", 1)
    for k in range(8): t.met(2 + k * 3 % 12, 6 + k, "creme", 5); t.met(13 - k * 3 % 12, 6 + k, "creme", 4)
    for y in range(2, 7):
        for x in range(2, 14):
            if ((x - 7.5) / 6) ** 2 + ((y - 4) / 2.4) ** 2 < 1: t.met(x, y, "creme", 5 if y < 5 else 4)
    t.rect(2, 14, 13, 14, "or", 2)
    return t


def ec_clochettes(fond):
    t = fond.copie(); ec_ombre(t, 1, 14, 15)
    t.rect(1, 2, 14, 3, "bois", 4); t.rect(1, 3, 14, 3, "bois", 2); t.rect(1, 2, 2, 15, "bois", 3); t.rect(13, 2, 14, 15, "bois", 2)
    for x, h in ((4, 6), (7, 8), (10, 5)):
        t.rect(x, 4, x, h - 2, "bois", 1)
        for k in range(4): t.rect(x - k // 2 - (k > 0), h - 1 + k, x + 1 + k // 2, h - 1 + k, "or", 4 - k // 2)
        t.met(x, h + 3, "or", 1)
    return t


def ec_corne(fond):
    """Une des grandes cornes : un pavillon de cuivre, tourné vers la vallée."""
    t = fond.copie(); ec_ombre(t, 1, 14, 15)
    t.rect(6, 11, 9, 15, "bois", 3); t.rect(4, 14, 11, 15, "bois", 2)
    for y in range(0, 13):
        for x in range(0, 16):
            d = ((x - 7.5) / 7.4) ** 2 + ((y - 6) / 6.2) ** 2
            if d < 1: t.met(x, y, "or", 4 if d > .8 and x + y < 15 else 3 if d > .62 else 2 if d > .4 else 1 if d > .16 else 0)
    t.rect(7, 5, 8, 6, "obsidienne", 0); t.met(3, 3, "creme", 5); t.met(4, 2, "creme", 5)
    return t


def ec_panneau(fond):
    t = fond.copie(); ec_ombre(t, 5, 10, 15)
    t.rect(7, 9, 8, 15, "bois", 2); t.rect(1, 2, 14, 9, "bois", 1); t.rect(2, 3, 13, 8, "bois", 6)
    for y in (4, 6): t.rect(4, y, 11, y, "bois", 2)
    return t


def ec_maison(fond):
    """Un chalet de Sourdine, avec du feutre sur le toit."""
    t = fond.copie(); ec_ombre(t, 1, 14, 15)
    t.rect(2, 7, 13, 14, "bois", 4); t.rect(2, 7, 13, 7, "bois", 1); t.rect(2, 10, 13, 10, "bois", 2); t.rect(13, 7, 13, 14, "bois", 2)
    t.rect(4, 8, 5, 10, "flamme", 3); t.rect(10, 8, 11, 10, "flamme", 3); t.rect(7, 9, 8, 14, "bois", 1); t.rect(4, 11, 5, 11, "fleur_rose", 1); t.rect(10, 11, 11, 11, "fleur_rose", 1)
    for y in range(8):
        a = max(0, 6 - y)
        for x in range(a, 16 - a): t.met(x, y, "violet", 5 if y == 7 - a and x == a else 4 if (x + y * 2) % 5 else 3)
    t.rect(0, 7, 15, 7, "violet", 2)
    return t


def ec_fleurs(fond):
    t = fond.copie()
    for (x, y, c) in ((3, 4, "fleur_blanche"), (10, 3, "fleur_jaune"), (6, 10, "fleur_bleue"), (13, 11, "fleur_blanche"), (2, 13, "fleur_jaune")):
        t.met(x, y, c, 1); t.met(x - 1, y, c, 0); t.met(x + 1, y, c, 0); t.met(x, y - 1, c, 0); t.met(x, y + 1, "feuille", 3)
    return t


EC_DALLE = ("FLEURS", "ORGUE", "BUISSON", "ROCHE", "LAMPE", "GONG", "PUPITRE", "DIAPASON", "COLONNE", "TAMBOUR", "CLOCHETTES", "CORNE", "VIOLET", "PANNEAU")


def tuiles_echo(tuiles):
    S, P = ec_pre(0), ec_dalle()
    tuiles.update({"EC_SOL_1": S, "EC_SOL_2": ec_pre(1), "EC_CHEMIN": ec_chemin(), "EC_DALLE": P, "EC_VIDE_1": ec_vide(0), "EC_VIDE_2": ec_vide(1), "EC_BORD": ec_bord(), "EC_PONT": ec_pont(), "EC_EAU": bb_eau(),
                   "EC_MAISON": ec_maison(S), "EC_MUR_1": ec_mur(0), "EC_MUR_2": ec_mur(1), "EC_MUR_3": ec_mur(2), "EC_MUR_DESSUS": ec_mur_dessus()})
    for g in range(3): tuiles["EC_PIERRE_%d" % (g + 1)] = ec_pierre(g); tuiles["EC_HAUT_%d" % (g + 1)] = ec_colonne(True, g); tuiles["EC_BAS_%d" % (g + 1)] = ec_colonne(False, g)
    F = dict(FLEURS=ec_fleurs, ORGUE=ec_orgue, BUISSON=ec_buisson, ROCHE=ec_roche, LAMPE=ec_lampe, GONG=ec_gong, PUPITRE=ec_pupitre, DIAPASON=ec_diapason, COLONNE=ec_poteau, TAMBOUR=ec_tambour, CLOCHETTES=ec_clochettes,
             CORNE=ec_corne, PANNEAU=ec_panneau, VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in EC_DALLE: tuiles["EC_" + n] = F[n](S); tuiles["EC_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "EC_PONT")


NOMS += ["EC_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD EAU MAISON PIERRE_1 PIERRE_2 PIERRE_3 HAUT_1 HAUT_2 HAUT_3 BAS_1 BAS_2 BAS_3 MUR_1 MUR_2 MUR_3 MUR_DESSUS").split()]
NOMS += ["EC_" + n for n in EC_DALLE] + ["EC_%s_M" % n for n in EC_DALLE]
NOMS += ["EC_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.50 : le Royaume des Ronces (chapitre 4, monde 7) : un palais de marbre rose, endormi sous les épines
# ---------------------------------------------------------------------------
def ro_herbe(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x * 3 + y * 7 + graine * 5 + (x * y) % 6) % 25
            t.met(x, y, "feuille", 4 if v in (2, 14) else 2 if v == 9 else 3)
    for (x, y) in (((4, 3), (11, 10)) if graine else ((9, 4), (3, 12), (13, 13))): t.met(x, y, "fleur_rose", 2); t.met(x + 1, y, "fleur_rose", 1); t.met(x, y + 1, "fleur_rose", 1)   # des pétales
    return t


def ro_allee():
    """Une allée de sable, bordée de pétales."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "toile", 2 if (x * 7 + y * 11) % 13 else 1 if (x + y) % 2 else 3)
    for (x, y) in ((3, 5), (12, 2), (8, 11), (14, 13)): t.met(x, y, "fleur_rose", 1); t.met(x + 1, y, "fleur_rose", 2)
    return t


def ro_marbre():
    """Un damier crème et rose."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            a = (x // 8 + y // 8) % 2
            t.met(x, y, "creme" if a else "corail", (5 if a else 4) - (x % 8 == 7 or y % 8 == 7) - ((x * 5 + y * 3) % 19 == 0))
    return t


def ro_vide(graine):
    """Un océan de ronces, en contrebas."""
    t = Tuile(); t.rect(0, 0, 15, 15, "violet", 0)
    for k in range(2):
        for x in range(16):
            y = int(4 + k * 8 + 2.4 * math.sin(x * .55 + graine * 2 + k * 2)); t.met(x, y % 16, "violet", 2); t.met(x, (y + 1) % 16, "violet", 1)
            if (x + k * 2 + graine) % 5 == 0: t.met(x, (y - 1) % 16, "violet", 3)
    if graine: t.met(10, 9, "rouge", 3); t.met(11, 9, "rouge", 2); t.met(10, 10, "rouge", 2)
    return t


def ro_bord():
    t = ro_vide(0); t.rect(0, 0, 15, 1, "feuille", 2); t.rect(0, 2, 15, 2, "feuille", 1)
    for x in range(16):
        h = 6 + (x * 5 % 7) // 2
        for y in range(3, h): t.met(x, y, "roche", 3 if (x + y) % 5 else 2)
        t.met(x, h, "roche", 1)
    return t


def ro_pont():
    t = ro_vide(0)
    for x in range(16): t.rect(x, 3, x, 12, "marbre", 1 if x % 8 == 7 else 3 if (x * 3) % 7 else 2)
    t.rect(0, 1, 15, 2, "corail", 3); t.rect(0, 1, 15, 1, "corail", 4); t.rect(0, 13, 15, 14, "corail", 2); t.rect(0, 13, 15, 13, "corail", 4)
    for x in (2, 10): t.rect(x, 0, x + 2, 2, "or", 3); t.rect(x, 12, x + 2, 14, "or", 2)
    return t


def ro_tige(t, P, c="feuille", n=2, epines=True):
    for i, (x, y) in enumerate(P):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < 16 and 0 <= y < 16: t.met(x, y, c, n + 2)
        if 0 <= x < 16 and 0 <= y + 1 < 16: t.met(x, y + 1, c, n)
        if epines and i % 5 == 2 and 0 <= x + 1 < 16 and 0 <= y - 1 < 16: t.met(x + 1, y - 1, "creme", 4)


def ro_mur(k):
    """Le mur du palais : marbre rose, lierre, fenêtre, ou des ronces qui l'ont mangé."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            j = y % 5 == 4 or (x + (y // 5) * 4) % 8 == 7
            t.met(x, y, "corail", 2 if j else 3 if (x * 3 + y) % 11 else 4)
    t.rect(0, 0, 15, 0, "creme", 5); t.rect(0, 1, 15, 1, "creme", 3); t.rect(0, 15, 15, 15, "corail", 0)
    if k == 1:
        t.rect(4, 3, 11, 13, "or", 2); t.rect(5, 4, 10, 13, "violet", 1); t.rect(5, 4, 7, 7, "violet", 3); t.rect(7, 4, 8, 13, "or", 3); t.rect(5, 8, 10, 8, "or", 3); t.met(4, 3, "corail", 3); t.met(11, 3, "corail", 3)
    if k == 2:
        ro_tige(t, [(x, 6 + 3 * math.sin(x * .6)) for x in range(16)]); ro_tige(t, [(x, 12 + 2 * math.sin(x * .5 + 2)) for x in range(16)], n=1)
        for (x, y) in ((4, 8), (11, 4)): t.rect(x, y, x + 2, y + 2, "rouge", 3); t.met(x + 1, y + 1, "rouge", 5); t.met(x, y, "rouge", 4)
    return t


def ro_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "feuille", 0)
    for k in range(3): ro_tige(t, [(x, 3 + k * 5 + 2 * math.sin(x * .7 + k * 2)) for x in range(16)], n=0)
    t.met(6, 5, "rouge", 2); t.met(12, 11, "rouge", 2)
    return t


RO_C = (("rouge", (1, 3, 4, 5)), ("fleur_jaune", (0, 0, 1, 2)), ("bleu", (1, 2, 3, 4)))


def ro_fleur(t, cx, cy, r, g):
    c, (s, m, l, b) = RO_C[g]
    for y in range(16):
        for x in range(16):
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** .5
            if d <= r: t.met(x, y, c, b if d < r * .28 else m if int(d * 1.6 + math.atan2(y - cy, x - cx)) % 2 else l)
            elif d <= r + .8: t.met(x, y, c, s)


def ro_ronce(fermee, g):
    """Des ronces d'une couleur : fermées (on ne passe pas) ou rentrées dans le sol."""
    t = ro_marbre(); c, (s, m, l, b) = RO_C[g]
    if fermee:
        t.rect(0, 14, 15, 15, "corail", 1)
        for k in range(3): ro_tige(t, [(u * 15 / 23, 3 + k * 4.6 + 2.6 * math.sin(u * .5 + k * 2.1)) for u in range(24)], "feuille", 1)
        for k in range(2): ro_tige(t, [(4 + k * 7 + 2 * math.sin(v * .5 + k), v) for v in range(15)], "feuille", 2, False)
        for (x, y) in ((4, 4), (11, 6), (6, 11)): ro_fleur(t, x, y, 2.3, g)
        for k in range(g + 1): t.met(13, 12 - k * 2, "marbre", 4); t.met(14, 12 - k * 2, "marbre", 4)
    else:
        for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13), (8, 8)): t.met(x, y, "feuille", 3); t.met(x, y + 1 if y < 15 else y, "feuille", 1)
        for (x, y) in ((5, 5), (10, 10), (11, 4), (4, 11)): t.met(x, y, c, m); t.met(x + 1, y, c, l)
        for k in range(g + 1): t.rect(8 - g * 2 + k * 4 - 1, 7, 8 - g * 2 + k * 4, 8, c, m)
    return t


def ro_rose(o, f):
    """Une grande rose en pot : ses pétales ouvrent leur couleur, le ruban du pot referme la sienne."""
    t = ro_marbre(); t.rect(3, 15, 13, 15, "corail", 1); c, (s, m, l, b) = RO_C[f]
    for y in range(10, 16):
        w = 5 - (y - 10) // 3
        for x in range(8 - w, 8 + w): t.met(x, y, c, b if y == 10 else l if x < 6 else m if x < 10 else s)
    for k in range(f + 1): t.rect(8 - f * 2 + k * 4 - 1, 12, 8 - f * 2 + k * 4, 13, "marbre", 4)
    t.rect(7, 8, 8, 10, "feuille", 3); t.rect(3, 9, 5, 9, "feuille", 4); t.rect(10, 8, 12, 8, "feuille", 4)
    ro_fleur(t, 7.5, 4.4, 4.3, o)
    return t


def ro_ombre(t, x0, x1, y=14): t.rect(x0, y, x1, y, "violet", 1)


def ro_rosier(fond):
    t = fond.copie(); ro_ombre(t, 2, 13)
    for y in range(2, 14):
        for x in range(1, 15):
            if ((x - 7.5) / 6.4) ** 2 + ((y - 8) / 5.8) ** 2 < 1: t.met(x, y, "feuille", 4 if (x * 5 + y * 3) % 7 == 0 else 2 if x + y > 17 else 3)
    for (x, y) in ((4, 5), (9, 4), (11, 9), (6, 10)): t.rect(x, y, x + 2, y + 1, "rouge", 3); t.met(x + 1, y, "rouge", 5); t.met(x + 1, y + 2, "rouge", 2)
    return t


def ro_buis(fond):
    """Un buis taillé en boule, sur son pied."""
    t = fond.copie(); ro_ombre(t, 4, 12, 15)
    t.rect(7, 11, 8, 15, "bois", 2)
    for y in range(0, 12):
        for x in range(2, 14):
            d = (x - 7.5) ** 2 + (y - 5.8) ** 2
            if d < 33: t.met(x, y, "feuille", 5 if d < 9 and x + y < 12 else 4 if x + y < 13 else 3 if x + y < 17 else 2)
    return t


def ro_statue(fond):
    t = fond.copie(); ro_ombre(t, 3, 13, 15)
    t.rect(3, 12, 12, 15, "marbre", 2); t.rect(3, 12, 12, 12, "marbre", 4); t.rect(12, 13, 12, 15, "marbre", 0)
    for y in range(4, 12): w = 2 + (y - 4) // 3; t.rect(8 - w, y, 7 + w, y, "marbre", 3); t.met(8 - w, y, "marbre", 4); t.met(7 + w, y, "marbre", 1)
    for y in range(0, 5):
        for x in range(5, 11):
            if (x - 7.5) ** 2 + (y - 2) ** 2 < 6: t.met(x, y, "marbre", 4 if x < 8 else 2)
    ro_tige(t, [(4 + u * .55, 13 - u * .8 + math.sin(u)) for u in range(13)], n=1)
    return t


def ro_lampe(fond):
    t = fond.copie(); ro_ombre(t, 4, 11, 15)
    t.rect(7, 5, 8, 14, "or", 2); t.rect(7, 5, 7, 14, "or", 3); t.rect(5, 14, 10, 15, "or", 2); t.rect(2, 6, 13, 6, "or", 3)
    for x in (2, 7, 12): t.rect(x, 3 - (x == 7) * 2, x + 1, 5, "creme", 5); t.met(x, 2 - (x == 7) * 2, "flamme", 3); t.met(x + 1, 2 - (x == 7) * 2 if x != 7 else 0, "flamme", 4)
    return t


def ro_lit(fond):
    """Un dormeur, sous une couverture de pétales."""
    t = fond.copie(); ro_ombre(t, 1, 14, 15)
    t.rect(1, 3, 14, 14, "or", 2); t.rect(2, 2, 13, 13, "creme", 5); t.rect(2, 6, 13, 13, "violet", 3); t.rect(2, 6, 13, 6, "violet", 5); t.rect(1, 1, 14, 2, "or", 3)
    t.rect(6, 3, 9, 5, "gres", 4); t.rect(5, 2, 10, 3, "bois", 3); t.met(7, 5, "gres", 2); t.met(6, 4, "gres", 1); t.met(9, 4, "gres", 1)
    for (x, y) in ((4, 9), (10, 8), (7, 11), (12, 11)): t.met(x, y, "fleur_rose", 2); t.met(x + 1, y, "fleur_rose", 1)
    return t


def ro_table(fond):
    t = fond.copie(); ro_ombre(t, 1, 14, 15)
    t.rect(1, 5, 14, 11, "creme", 5); t.rect(1, 10, 14, 13, "creme", 3); t.rect(1, 5, 14, 5, "marbre", 4)
    for x in (2, 6, 10, 13): t.met(x, 13, "creme", 2); t.met(x, 12, "creme", 2)
    t.rect(3, 6, 5, 7, "or", 3); t.rect(9, 6, 12, 8, "marbre", 2); t.rect(10, 6, 11, 7, "rouge", 4); t.rect(7, 3, 7, 6, "or", 4)
    return t


def ro_coffret(fond):
    """Un mannequin de couture, un ruban autour du cou."""
    t = fond.copie(); ro_ombre(t, 4, 12, 15)
    t.rect(7, 11, 8, 14, "bois", 2); t.rect(4, 14, 11, 15, "bois", 3)
    for y in range(2, 12):
        w = 4 if y in (3, 4, 5) else 3 if y in (6, 7) else 4 if y > 7 else 2
        t.rect(8 - w, y, 7 + w, y, "toile", 3); t.met(8 - w, y, "toile", 2); t.met(7 + w, y, "toile", 0)
    t.rect(6, 2, 9, 2, "or", 3); t.rect(8, 3, 8, 9, "rouge", 3); t.met(9, 5, "rouge", 4)
    return t


def ro_armure(fond):
    t = fond.copie(); ro_ombre(t, 3, 12, 15)
    t.rect(5, 1, 10, 5, "marbre", 2); t.rect(5, 1, 6, 5, "marbre", 4); t.rect(6, 3, 9, 3, "noir", 0); t.rect(7, 0, 8, 0, "rouge", 4)
    t.rect(3, 6, 12, 10, "marbre", 1); t.rect(4, 6, 6, 10, "marbre", 3); t.rect(7, 6, 8, 10, "or", 2); t.rect(4, 11, 6, 14, "marbre", 2); t.rect(9, 11, 11, 14, "marbre", 0); t.rect(13, 1, 13, 14, "bois", 3); t.rect(12, 0, 14, 2, "marbre", 3)
    return t


def ro_tapisserie(fond):
    t = fond.copie(); ro_ombre(t, 1, 14, 15)
    t.rect(0, 0, 15, 1, "or", 3); t.rect(1, 2, 14, 13, "bleu", 1); t.rect(2, 3, 13, 12, "bleu", 2)
    t.rect(6, 4, 9, 7, "or", 3); t.rect(6, 3, 6, 4, "or", 4); t.rect(9, 3, 9, 4, "or", 4)
    ro_tige(t, [(2 + u * .9, 10 + 1.6 * math.sin(u * .8)) for u in range(13)], n=2)
    for x in range(1, 15, 2): t.met(x, 14, "or", 2)
    return t


def ro_grand_rosier(fond):
    """Un des quatre grands rosiers, en bouton."""
    t = fond.copie(); ro_ombre(t, 1, 14, 15)
    for x0, s in ((7, 0), (8, 1)): ro_tige(t, [(x0 + (1 if s else -1) * 3 * math.sin(v * .3), 14 - v) for v in range(11)], n=1)
    for y in range(0, 10):
        for x in range(3, 13):
            d = ((x - 7.5) / 4.4) ** 2 + ((y - 4.6) / 4.8) ** 2
            if d < 1: t.met(x, y, "fleur_rose", 2 if d < .22 else 0 if int(d * 6 + math.atan2(y - 4.6, x - 7.5)) % 2 else 1)
    t.rect(4, 9, 11, 9, "feuille", 4); t.met(3, 8, "feuille", 4); t.met(12, 8, "feuille", 4)
    return t


def ro_panneau(fond):
    t = fond.copie(); ro_ombre(t, 5, 10, 15)
    t.rect(7, 9, 8, 15, "or", 1); t.rect(1, 2, 14, 9, "or", 2); t.rect(2, 3, 13, 8, "creme", 5)
    for y in (4, 6): t.rect(4, y, 11, y, "corail", 1)
    return t


def ro_maison(fond):
    t = fond.copie(); ro_ombre(t, 1, 14, 15)
    t.rect(2, 7, 13, 14, "creme", 4); t.rect(2, 7, 13, 7, "bois", 2); t.rect(2, 7, 2, 14, "bois", 2); t.rect(13, 7, 13, 14, "bois", 2); t.rect(2, 11, 13, 11, "bois", 2)
    t.rect(4, 8, 5, 10, "flamme", 3); t.rect(10, 8, 11, 10, "flamme", 3); t.rect(7, 10, 8, 14, "bois", 3); t.met(8, 12, "or", 4)
    for y in range(8):
        a = max(0, 6 - y)
        for x in range(a, 16 - a): t.met(x, y, "corail", 3 if (x + y * 3) % 5 else 1)
    ro_tige(t, [(13 + math.sin(v * .8), 14 - v) for v in range(7)], n=2); t.met(12, 9, "rouge", 4); t.met(14, 12, "rouge", 4)
    return t


def ro_petales(fond):
    t = fond.copie()
    for (x, y, c) in ((3, 3, 2), (10, 5, 1), (6, 9, 2), (13, 12, 1), (2, 13, 1), (9, 14, 2)): t.met(x, y, "fleur_rose", c); t.met(x + 1, y, "fleur_rose", c - 1); t.met(x, y + 1, "fleur_rose", 0)
    return t


RO_DALLE = ("PETALES", "ROSIER", "BUIS", "STATUE", "LAMPE", "LIT", "TABLE", "MANNEQUIN", "ARMURE", "TAPISSERIE", "GRAND_ROSIER", "VIOLET", "PANNEAU")


def tuiles_ronce(tuiles):
    S, P = ro_herbe(0), ro_marbre()
    tuiles.update({"RO_SOL_1": S, "RO_SOL_2": ro_herbe(1), "RO_CHEMIN": ro_allee(), "RO_DALLE": P, "RO_VIDE_1": ro_vide(0), "RO_VIDE_2": ro_vide(1), "RO_BORD": ro_bord(), "RO_PONT": ro_pont(), "RO_MAISON": ro_maison(S),
                   "RO_MUR_1": ro_mur(0), "RO_MUR_2": ro_mur(1), "RO_MUR_3": ro_mur(2), "RO_MUR_DESSUS": ro_mur_dessus()})
    for g in range(3): tuiles["RO_HAUT_%d" % (g + 1)] = ro_ronce(True, g); tuiles["RO_BAS_%d" % (g + 1)] = ro_ronce(False, g)
    for o in range(3):
        for f in range(3):
            if o != f: tuiles["RO_ROSE_%d%d" % (o + 1, f + 1)] = ro_rose(o, f)
    F = dict(PETALES=ro_petales, ROSIER=ro_rosier, BUIS=ro_buis, STATUE=ro_statue, LAMPE=ro_lampe, LIT=ro_lit, TABLE=ro_table, MANNEQUIN=ro_coffret, ARMURE=ro_armure, TAPISSERIE=ro_tapisserie, GRAND_ROSIER=ro_grand_rosier, PANNEAU=ro_panneau,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in RO_DALLE: tuiles["RO_" + n] = F[n](S); tuiles["RO_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "RO_PONT")


NOMS += ["RO_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON HAUT_1 HAUT_2 HAUT_3 BAS_1 BAS_2 BAS_3 ROSE_12 ROSE_13 ROSE_21 ROSE_23 ROSE_31 ROSE_32 MUR_1 MUR_2 MUR_3 MUR_DESSUS").split()]
NOMS += ["RO_" + n for n in RO_DALLE] + ["RO_%s_M" % n for n in RO_DALLE]
NOMS += ["RO_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.51 : le Champ des Lames (chapitre 4, monde 8) : herbe grise, acier, toile et boue ; des coquelicots
# ---------------------------------------------------------------------------
def lm_herbe(graine):
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = (x * 5 + y * 3 + graine * 7 + (x * y) % 7) % 23
            t.met(x, y, "vase", 3 if v in (3, 15) else 1 if v == 8 else 2)
    for (x, y) in (((2, 6), (9, 3), (12, 12)) if graine else ((5, 4), (13, 9), (4, 13))): t.met(x, y, "vase", 4); t.met(x, y + 1, "vase", 3); t.met(x + 1, y + 1, "vase", 4)
    return t


def lm_chemin():
    """Une piste de terre, avec des ornières."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "roche", 3 if (x * 7 + y * 5) % 17 else 2)
    for x in range(16):
        for y0 in (4, 11): t.met(x, y0 + (x // 5) % 2, "roche", 1); t.met(x, y0 + 1 + (x // 5) % 2, "roche", 4)
    return t


def lm_plancher():
    """Le sol des tentes : des tapis et des planches."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "toile", 1 if y % 8 == 7 or (x + y // 8 * 8) % 16 == 15 else 2 if (x * 5 + y * 3) % 13 else 3)
    return t


def lm_vide(graine):
    """Un brouillard couleur d'acier, et des pointes qui dépassent."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "fer", 2 if int(y + 1.6 * math.sin(x * .5 + graine * 2)) % 8 < 4 else 1)
    for (x, h) in (((4, 5), (12, 3)) if graine else ((8, 4),)):
        for k in range(h): t.met(x, 10 - k, "fer", 4 if k > 1 else 3)
        t.rect(x - 1, 10, x + 1, 10, "fer", 0)
    return t


def lm_bord():
    t = lm_vide(0); t.rect(0, 0, 15, 1, "vase", 1); t.rect(0, 2, 15, 2, "vase", 0)
    for x in range(16):
        h = 6 + (x * 5 % 7) // 2
        for y in range(3, h): t.met(x, y, "roche", 2 if (x + y) % 5 else 1)
        t.met(x, h, "roche", 0)
    return t


def lm_pont():
    """Un pont fait de boucliers cloués."""
    t = lm_vide(0); t.rect(0, 3, 15, 12, "bois", 3)
    for cx in (3.5, 11.5):
        for y in range(3, 13):
            for x in range(16):
                d = ((x - cx) / 4) ** 2 + ((y - 7.5) / 4.8) ** 2
                if d < 1: t.met(x, y, "fer", 4 if d > .74 else 3 if x + y < cx + 8 else 2)
        t.rect(int(cx), 7, int(cx) + 1, 8, "or", 3)
    t.rect(0, 1, 15, 2, "bois", 5); t.rect(0, 2, 15, 2, "bois", 2); t.rect(0, 13, 15, 14, "bois", 4); t.rect(0, 14, 15, 14, "bois", 1)
    return t


def lm_mur(k):
    """Des palissades ; parfois un bouclier, parfois un étendard."""
    t = Tuile(); t.rect(0, 0, 15, 15, "bois", 0)
    for i in range(4):
        x = i * 4; t.rect(x, 2 + (i + k) % 2, x + 3, 15, "bois", 3); t.rect(x, 2 + (i + k) % 2, x, 15, "bois", 5); t.rect(x + 3, 2 + (i + k) % 2, x + 3, 15, "bois", 1); t.rect(x + 1, (i + k) % 2, x + 2, 2, "bois", 5)
    for y in (6, 12): t.rect(0, y, 15, y, "bois", 2); t.rect(0, y + 1, 15, y + 1, "bois", 0)
    if k == 1:
        for y in range(2, 14):
            for x in range(2, 14):
                d = ((x - 7.5) / 5.4) ** 2 + ((y - 7.5) / 5.8) ** 2
                if d < 1: t.met(x, y, "fer" if d > .7 else "bleu", 4 if d > .7 else 3 if x < 8 else 2)
        t.rect(6, 6, 9, 9, "or", 3); t.rect(7, 3, 8, 12, "or", 2)
    if k == 2:
        t.rect(3, 1, 12, 2, "or", 2); t.rect(4, 3, 11, 12, "rouge", 2); t.rect(4, 3, 5, 12, "rouge", 3)
        for x in range(4, 12): t.rect(x, 12, x, 12 + (x * 5 % 4), "rouge", 2)
        t.rect(7, 5, 8, 9, "creme", 4); t.rect(6, 7, 9, 7, "creme", 4)
    return t


def lm_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "vase", 0 if (x * 3 + y * 5) % 11 else 1)
    for (x, y) in ((3, 4), (10, 2), (13, 11), (6, 12)): t.rect(x, y, x, y + 2, "fer", 3); t.met(x, y - 1, "fer", 4)
    return t


def lm_ombre(t, x0, x1, y=14): t.rect(x0, y, x1, y, "vase", 0)


def lm_lame_px(t, dx, c, n, longueur=12, casse=False, bas=13):
    """Une épée plantée : dx = penchée (en pixels, du sol à la garde). La lame est en bas, la poignée en haut."""
    for k in range(longueur):
        u = k / max(1, longueur - 1); x = int(round(7 + dx * u)); y = bas - k
        if casse and k > longueur * .5 and (k + x) % 3 == 0: continue
        t.met(x, y, c, n + 1); t.met(x + 1, y, c, n - 1)


def lm_epee(fond, k=0):
    t = fond.copie(); lm_ombre(t, 4, 12)
    lm_lame_px(t, (0, 2, -2)[k], "fer", 3, 8)
    x = 7 + (0, 2, -2)[k]; t.rect(x - 3, 5, x + 4, 5, "or", 2); t.rect(x - 3, 4, x + 4, 4, "or", 3); t.rect(x, 1, x + 1, 3, "bois", 3); t.rect(x, 0, x + 1, 0, "or", 4)
    t.rect(5, 13, 10, 14, "vase", 1)
    return t


def lm_epees(fond):
    """Un bouquet d'épées."""
    t = fond.copie(); lm_ombre(t, 1, 14)
    for (x, y, h, d) in ((3, 13, 8, -1), (12, 13, 7, 1), (8, 14, 10, 0)):
        for k in range(h): t.met(x + d * k // 5, y - k, "fer", 4); t.met(x + 1 + d * k // 5, y - k, "fer", 2)
        q = x + d * h // 5; t.rect(q - 1, y - h, q + 2, y - h, "or", 3); t.rect(q, y - h - 2, q + 1, y - h - 1, "bois", 2)
    return t


def lm_bouclier(fond):
    t = fond.copie(); lm_ombre(t, 2, 13, 15)
    for y in range(2, 15):
        w = 6 if y < 8 else 6 - (y - 8) * 3 // 4
        for x in range(8 - w, 8 + w): t.met(x, y, "fer" if x in (8 - w, 7 + w) or y == 2 else "bleu", 4 if x == 8 - w or y == 2 else 2 if x == 7 + w else 3 if x < 8 else 2)
    t.rect(7, 4, 8, 12, "or", 3); t.rect(4, 6, 11, 7, "or", 3)
    return t


def lm_etendard(fond):
    t = fond.copie(); lm_ombre(t, 2, 8, 15)
    t.rect(3, 0, 4, 15, "bois", 3); t.rect(3, 0, 3, 15, "bois", 5); t.met(3, 0, "or", 4)
    for x in range(5, 15):
        h = 8 - (x * 3 % 4) // 2 - (x > 12); t.rect(x, 2 + (x // 3) % 2, x, 2 + h, "rouge", 3 if x % 5 < 3 else 2)
    t.rect(8, 4, 10, 7, "creme", 4); t.met(12, 6, "vase", 1); t.met(13, 7, "vase", 1)
    return t


def lm_feu(fond):
    t = fond.copie(); lm_ombre(t, 2, 13, 15)
    for x in (2, 5, 9, 12): t.rect(x, 12, x + 2, 14, "roche", 3); t.met(x, 12, "roche", 5)
    t.rect(4, 11, 11, 12, "bois", 1)
    for (x, h) in ((4, 3), (5, 5), (6, 7), (7, 10), (8, 9), (9, 6), (10, 5), (11, 3)):
        for k in range(h): t.met(x, 11 - k, "flamme", 3 if k < h * .4 else 2 if k < h * .75 else 1)
    t.rect(7, 8, 8, 11, "flamme", 4)
    return t


def lm_caisse(fond):
    t = fond.copie(); lm_ombre(t, 1, 14, 15)
    t.rect(1, 4, 14, 14, "bois", 3); t.rect(1, 4, 14, 4, "bois", 6); t.rect(1, 14, 14, 14, "bois", 1)
    for k in range(9): t.rect(2 + k + (k > 4), 5 + k, 3 + k + (k > 4), 5 + k, "bois", 5)
    for x in (1, 13): t.rect(x, 4, x + 1, 14, "bois", 2)
    return t


def lm_table(fond):
    """Une table de camp, une carte, deux armées de cailloux."""
    t = fond.copie(); lm_ombre(t, 1, 14, 15)
    t.rect(0, 6, 15, 10, "bois", 4); t.rect(0, 6, 15, 6, "bois", 6); t.rect(0, 10, 15, 10, "bois", 1); t.rect(1, 11, 2, 14, "bois", 2); t.rect(13, 11, 14, 14, "bois", 2)
    t.rect(3, 5, 12, 9, "creme", 4);
    for (x, y, c) in ((4, 6, "rouge"), (6, 8, "rouge"), (5, 7, "rouge"), (10, 6, "bleu"), (11, 8, "bleu"), (9, 7, "bleu")): t.met(x, y, c, 3)
    return t


def lm_choux(fond):
    t = fond.copie()
    for (x, y) in ((4, 5), (11, 4), (5, 12), (12, 11)):
        for b in range(-3, 3):
            for a in range(-3, 4):
                if a * a + b * b < 9: t.met(x + a, y + b, "herbe", 6 if a * a + b * b < 2 else 5 if a + b < 0 else 4)
        t.rect(x - 2, y + 3, x + 2, y + 3, "roche", 1)
    return t


def lm_roche(fond):
    t = fond.copie(); lm_ombre(t, 2, 13)
    for y in range(4, 14):
        for x in range(1, 15):
            d = ((x - 7.5) / 6.3) ** 2 + ((y - 9.4) / 4.8) ** 2
            if d < 1: t.met(x, y, "roche", 5 if x + y < 11 else 4 if x + y < 17 else 2)
    t.rect(9, 0, 10, 7, "fer", 3); t.rect(9, 0, 9, 7, "fer", 4); t.rect(7, 0, 12, 0, "or", 3)
    return t


def lm_coquelicot(fond):
    t = fond.copie()
    for (x, y) in ((4, 4), (11, 7), (6, 12)):
        t.rect(x, y + 1, x, y + 3, "feuille", 4); t.rect(x - 1, y - 1, x + 1, y, "rouge", 4); t.met(x, y - 2, "rouge", 5); t.met(x, y, "noir", 1); t.met(x - 1, y, "rouge", 3)
    return t


def lm_stele(fond):
    """Le socle d'une des quatre grandes lames."""
    t = fond.copie(); lm_ombre(t, 1, 14, 15)
    t.rect(2, 11, 13, 15, "roche", 3); t.rect(2, 11, 13, 11, "roche", 5); t.rect(12, 12, 13, 15, "roche", 1)
    t.rect(7, 4, 7, 11, "neige", 4); t.rect(8, 4, 8, 11, "neige", 2); t.rect(3, 3, 12, 4, "or", 3); t.rect(3, 3, 12, 3, "or", 4); t.rect(7, 0, 8, 2, "rouge", 3); t.rect(7, 0, 8, 0, "or", 4)
    return t


def lm_tente(fond):
    t = fond.copie(); lm_ombre(t, 0, 15, 15)
    for y in range(1, 15):
        w = 1 + y // 2
        for x in range(8 - w, 8 + w): t.met(x, y, "toile", 3 if (x // 2) % 2 else 2)
        t.met(8 - w, y, "toile", 0); t.met(7 + w, y, "toile", 0)
    for y in range(7, 15):
        w = (y - 6) // 3 + 1; t.rect(8 - w, y, 7 + w, y, "bois", 0)
    t.rect(7, 0, 8, 1, "bois", 4); t.rect(9, 0, 12, 1, "rouge", 3)
    return t


def lm_panneau(fond):
    t = fond.copie(); lm_ombre(t, 5, 10, 15)
    t.rect(7, 9, 8, 15, "bois", 2); t.rect(1, 2, 14, 9, "bois", 1); t.rect(2, 3, 13, 8, "bois", 5)
    for y in (4, 6): t.rect(4, y, 11, y, "bois", 2)
    return t


LM_DALLE = ("COQUELICOT", "EPEES", "EPEE", "ROCHE", "FEU", "CAISSE", "TABLE", "BOUCLIER", "ETENDARD", "CHOUX", "STELE", "VIOLET", "PANNEAU")


def tuiles_lame(tuiles):
    S, P = lm_herbe(0), lm_plancher()
    tuiles.update({"LM_SOL_1": S, "LM_SOL_2": lm_herbe(1), "LM_CHEMIN": lm_chemin(), "LM_DALLE": P, "LM_VIDE_1": lm_vide(0), "LM_VIDE_2": lm_vide(1), "LM_BORD": lm_bord(), "LM_PONT": lm_pont(), "LM_TENTE": lm_tente(S),
                   "LM_MUR_1": lm_mur(0), "LM_MUR_2": lm_mur(1), "LM_MUR_3": lm_mur(2), "LM_MUR_DESSUS": lm_mur_dessus()})
    F = dict(COQUELICOT=lm_coquelicot, EPEES=lm_epees, EPEE=lm_epee, ROCHE=lm_roche, FEU=lm_feu, CAISSE=lm_caisse, TABLE=lm_table, BOUCLIER=lm_bouclier, ETENDARD=lm_etendard, CHOUX=lm_choux, STELE=lm_stele, PANNEAU=lm_panneau,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in LM_DALLE: tuiles["LM_" + n] = F[n](S); tuiles["LM_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "LM_PONT")


NOMS += ["LM_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD TENTE MUR_1 MUR_2 MUR_3 MUR_DESSUS").split()]
NOMS += ["LM_" + n for n in LM_DALLE] + ["LM_%s_M" % n for n in LM_DALLE]
NOMS += ["LM_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.52 : la montée vers la Forge des Étoiles (chapitre 4, dernier lieu) : nuages lilas, marbre bleu nuit, or
# ---------------------------------------------------------------------------
def ci_trait(t, a, b, c, n):
    k = max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1)
    for i in range(k + 1): t.met(round(a[0] + (b[0] - a[0]) * i / k), min(15, round(a[1] + (b[1] - a[1]) * i / k)), c, n)


def ci_sol(graine):
    """Un nuage bien ferme."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "obsidienne", 4)
    for (cx, cy, r) in (((4, 5, 4), (12, 11, 4.5)) if graine else ((11, 4, 4), (3, 12, 4.5))):
        for y in range(16):
            for x in range(16):
                d = math.hypot(min(abs(x - cx), 16 - abs(x - cx)), min(abs(y - cy), 16 - abs(y - cy)))
                if d < r and y < cy + 1: t.met(x, y, "obsidienne", 5 if d > r - 1.1 and y < cy else 4)
                elif r <= d < r + .8 and y > cy: t.met(x, y, "obsidienne", 3)
    return t


def ci_chemin():
    """Des pavés de lumière."""
    t = Tuile(); t.rect(0, 0, 15, 15, "obsidienne", 3)
    for (x, y, w, h) in ((0, 0, 7, 6), (8, 0, 7, 6), (4, 8, 7, 6), (12, 8, 3, 6), (0, 8, 2, 6)):
        t.rect(x, y, x + w, y + h, "creme", 4); t.rect(x, y, x + w, y, "creme", 5); t.rect(x, y + h, x + w, y + h, "creme", 2)
    t.met(3, 3, "or", 3); t.met(11, 3, "or", 3); t.met(7, 11, "or", 3)
    return t


def ci_dalle():
    """Du marbre bleu nuit, incrusté d'une étoile."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bleu", 1 if x in (0, 15) or y in (0, 15) else 2 if (x + y * 3) % 11 == 0 else 1 + (x + y < 6))
    t.rect(0, 0, 15, 0, "bleu", 0); t.rect(0, 0, 0, 15, "bleu", 0)
    for k in range(4):
        for (a, b) in ((k, 0), (-k, 0), (0, k), (0, -k)): t.met(8 + a, 8 + b, "or", 3 if k < 2 else 2)
    return t


def ci_vide(graine):
    """La nuit, tout en bas."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "obsidienne", 0 if (x * 3 + y * 7 + graine * 5) % 13 else 1)
    for (x, y, n) in (((3, 4, 4), (12, 2, 5), (9, 12, 3)) if graine else ((13, 9, 4),)):
        t.met(x, y, "neige", min(4, n))
        if n == 5:
            for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)): t.met(x + a, y + b, "bleu", 4)
    return t


def ci_bord():
    t = ci_vide(0)
    for x in range(16):
        h = 6 + int(2.4 * math.sin(x * .8) + 1.5 * math.sin(x * 1.57))
        for y in range(h + 1): t.met(x, y, "obsidienne", 4 if y < 1 else 3 if y < h - 2 else 2)
        t.met(x, h + 1, "obsidienne", 1)
    return t


def ci_pont():
    """Un pont de lumière, tenu par deux fils d'or."""
    t = ci_vide(0)
    for x in range(16):
        for y in range(4, 12): t.met(x, y, "creme", 5 if x % 8 in (1, 2) else 4 if x % 8 != 0 else 2)
    for y in (3, 12): t.rect(0, y, 15, y, "or", 4 if y == 3 else 2)
    for x in (3, 11): t.met(x, 2, "or", 4); t.met(x, 13, "or", 3)
    return t


def ci_mur(k):
    """Le mur d'un observatoire : une fenêtre sur la nuit, ou une constellation peinte."""
    t = Tuile(); t.rect(0, 0, 15, 15, "bleu", 2)
    for x in (0, 8): t.rect(x, 3, x, 13, "bleu", 1)
    t.rect(0, 0, 15, 1, "or", 2); t.rect(0, 0, 15, 0, "or", 4); t.rect(0, 2, 15, 2, "bleu", 0); t.rect(0, 13, 15, 15, "obsidienne", 1); t.rect(0, 13, 15, 13, "or", 1)
    if k == 1:
        for y in range(3, 13):
            for x in range(3, 13):
                if (x - 7.5) ** 2 / 24 + (y - 8) ** 2 / 24 < 1.05: t.met(x, y, "obsidienne", 0)
                elif (x - 7.5) ** 2 / 33 + (y - 8) ** 2 / 33 < 1.05: t.met(x, y, "or", 3)
        for (x, y) in ((6, 6), (9, 9), (8, 5)): t.met(x, y, "neige", 4)
    if k == 2:
        P = ((3, 5), (6, 9), (10, 6), (13, 10))
        for (a, b) in zip(P, P[1:]):
            for i in range(6): t.met(round(a[0] + (b[0] - a[0]) * i / 5), round(a[1] + (b[1] - a[1]) * i / 5), "bleu", 4)
        for (x, y) in P: t.met(x, y, "or", 4); t.met(x + 1, y, "or", 3)
    return t


def ci_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "obsidienne", 1)
    for (x, y) in ((4, 4), (12, 9), (6, 13)): t.met(x, y, "obsidienne", 3)
    return t


def ci_ombre(t, x0, x1, y=14): t.rect(x0, y, x1, y, "obsidienne", 2)


def ci_fleurs(f):
    t = f.copie()
    for (x, y, c) in ((4, 4, "or"), (11, 6, "neige"), (6, 12, "or"), (13, 13, "neige")):
        t.met(x, y, c, 4)
        for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)): t.met(x + a, y + b, c, 3)
    return t


def ci_arbre(f):
    """Un arbre à étoiles."""
    t = f.copie(); ci_ombre(t, 4, 12, 15)
    t.rect(7, 9, 8, 14, "bois", 4); t.rect(8, 9, 8, 14, "bois", 2)
    for y in range(0, 11):
        for x in range(1, 15):
            d = ((x - 7.5) / 6.6) ** 2 + ((y - 5) / 5.2) ** 2
            if d < 1: t.met(x, y, "violet", 4 if x + y < 8 else 3 if x + y < 14 else 2)
    for (x, y) in ((4, 3), (9, 2), (12, 6), (6, 7), (9, 8)):
        t.met(x, y, "or", 4); t.met(x + 1, y, "or", 3); t.met(x, y + 1, "or", 3)
    return t


def ci_pousse(f):
    t = f.copie(); ci_ombre(t, 4, 11)
    for (x, h) in ((5, 7), (8, 10), (11, 6)): t.rect(x, 14 - h, x, 13, "violet", 3); t.met(x, 13 - h, "or", 4); t.met(x - 1, 14 - h, "or", 3); t.met(x + 1, 14 - h, "or", 3); t.met(x, 12 - h, "or", 3)
    return t


def ci_roche(f):
    t = f.copie(); ci_ombre(t, 2, 13)
    for y in range(3, 14):
        for x in range(1, 15):
            d = ((x - 7.5) / 6.3) ** 2 + ((y - 8.6) / 5.2) ** 2
            if d < 1: t.met(x, y, "roche", 5 if x + y < 11 else 3 if x + y < 18 else 1)
    for (x, y) in ((5, 7), (10, 6), (8, 11)): t.met(x, y, "roche", 0); t.met(x + 1, y, "roche", 1); t.met(x, y + 1, "roche", 4)
    return t


def ci_lampe(f):
    t = f.copie(); ci_ombre(t, 5, 10, 15)
    t.rect(7, 7, 8, 14, "or", 2); t.rect(7, 7, 7, 14, "or", 4); t.rect(5, 14, 10, 14, "or", 1)
    for y in range(0, 8):
        for x in range(3, 13):
            d = abs(x - 7.5) + abs(y - 3.5)
            if d < 4.6: t.met(x, y, "flamme", 4 if d < 2 else 3 if d < 3.4 else 2)
    return t


def ci_lunette(f):
    """Un télescope."""
    t = f.copie(); ci_ombre(t, 2, 13, 15)
    for k in range(12):
        x, y = 2 + k, 11 - k * 3 // 4
        t.rect(x, y - 2, x, y + 1, "or", 2); t.met(x, y - 2, "or", 4); t.met(x, y + 1, "or", 0)
    t.rect(12, 0, 14, 5, "or", 3); t.rect(14, 0, 14, 5, "cristal", 3); t.rect(1, 9, 2, 12, "bois", 3)
    for (a, b) in ((4, 15), (12, 15)): ci_trait(t, (8, 8), (a, b), "bois", 2)
    return t


def ci_sphere(f):
    """Une sphère armillaire."""
    t = f.copie(); ci_ombre(t, 3, 12, 15); t.rect(5, 14, 10, 15, "bois", 3); t.rect(7, 12, 8, 14, "or", 2)
    for y in range(0, 13):
        for x in range(1, 15):
            r = math.hypot(x - 7.5, y - 6); e = ((x - 7.5) / 2.6) ** 2 + ((y - 6) / 6) ** 2; g = abs((y - 6) - (x - 7.5) * .45)
            if 5.2 < r < 6.3: t.met(x, y, "or", 4 if x + y < 12 else 2)
            elif .8 < e < 1.25 and r < 6: t.met(x, y, "or", 3)
            elif g < .7 and r < 6: t.met(x, y, "or", 2)
    t.rect(7, 5, 8, 7, "bleu", 4)
    return t


def ci_caisse(f):
    """Une caisse d'étoiles bien emballées."""
    t = f.copie(); ci_ombre(t, 1, 14, 15); t.rect(1, 6, 14, 14, "bois", 3); t.rect(1, 6, 14, 6, "bois", 5); t.rect(1, 10, 14, 10, "bois", 1); t.rect(1, 14, 14, 14, "bois", 1)
    for (x, y) in ((4, 4), (8, 3), (11, 4)):
        t.rect(x - 1, y, x + 1, y, "or", 4); t.rect(x, y - 1, x, y + 1, "or", 4); t.met(x, y, "neige", 4)
    return t


def ci_table(f):
    """Une table et une carte du ciel."""
    t = f.copie(); ci_ombre(t, 1, 14, 15); t.rect(0, 5, 15, 10, "bois", 4); t.rect(0, 5, 15, 5, "bois", 6); t.rect(0, 10, 15, 10, "bois", 1)
    for x in (1, 13): t.rect(x, 11, x + 1, 14, "bois", 2)
    t.rect(3, 4, 12, 9, "bleu", 1); t.rect(3, 4, 12, 4, "bleu", 3)
    for (x, y) in ((5, 6), (8, 7), (10, 5), (6, 8)): t.met(x, y, "or", 4)
    return t


def ci_coussin(f):
    """Un lit de nuage."""
    t = f.copie(); ci_ombre(t, 0, 15, 15); t.rect(1, 3, 14, 14, "draps", 2); t.rect(1, 3, 14, 3, "draps", 3)
    t.rect(3, 4, 12, 6, "draps", 3); t.rect(3, 6, 12, 6, "draps", 0); t.rect(1, 8, 14, 14, "bleu", 2); t.rect(1, 8, 14, 8, "bleu", 4)
    for (x, y) in ((4, 11), (9, 10), (12, 13)): t.met(x, y, "or", 4)
    return t


def ci_pupitre(f):
    """Le pupitre d'une constellation : une plaque de nuit où l'on dessine."""
    t = f.copie(); ci_ombre(t, 1, 14, 15); t.rect(5, 10, 10, 14, "or", 1); t.rect(5, 10, 6, 14, "or", 3)
    t.rect(0, 1, 15, 10, "or", 2); t.rect(0, 1, 15, 1, "or", 4); t.rect(1, 2, 14, 9, "obsidienne", 0)
    P = ((3, 7), (6, 3), (9, 6), (12, 4))
    for (a, b) in zip(P, P[1:]): ci_trait(t, a, b, "bleu", 4)
    for (x, y) in P: t.met(x, y, "neige", 4)
    return t


def ci_maison(f):
    """Une petite maison ronde, avec une coupole."""
    t = f.copie(); ci_ombre(t, 0, 15, 15)
    for y in range(1, 8):
        w = int(7.4 * math.sqrt(max(0, 1 - ((7.5 - y) / 7) ** 2))) + 1; t.rect(8 - w, y, 7 + w, y, "bleu", 3); t.rect(8 - w, y, 8 - w + 1, y, "bleu", 4); t.rect(6 + w, y, 7 + w, y, "bleu", 1)
    t.rect(8, 1, 9, 5, "obsidienne", 0); t.rect(0, 8, 15, 8, "or", 3); t.rect(1, 9, 14, 14, "creme", 4); t.rect(13, 9, 14, 14, "creme", 2)
    t.rect(6, 10, 9, 14, "bois", 3); t.met(9, 12, "or", 4); t.rect(3, 10, 4, 11, "flamme", 3); t.rect(11, 10, 12, 11, "flamme", 3)
    return t


def ci_panneau(f):
    t = f.copie(); ci_ombre(t, 5, 10, 15); t.rect(7, 9, 8, 15, "or", 1); t.rect(1, 2, 14, 9, "or", 2); t.rect(2, 3, 13, 8, "bleu", 1)
    for y in (4, 6): t.rect(4, y, 11, y, "creme", 4)
    return t


CI_DALLE = ("FLEURS", "ARBRE", "POUSSE", "ROCHE", "LAMPE", "LUNETTE", "SPHERE", "CAISSE", "TABLE", "COUSSIN", "PUPITRE", "VIOLET", "PANNEAU")


def tuiles_ciel(tuiles):
    S, P = ci_sol(0), ci_dalle()
    tuiles.update({"CI_SOL_1": S, "CI_SOL_2": ci_sol(1), "CI_CHEMIN": ci_chemin(), "CI_DALLE": P, "CI_VIDE_1": ci_vide(0), "CI_VIDE_2": ci_vide(1), "CI_BORD": ci_bord(), "CI_PONT": ci_pont(), "CI_MAISON": ci_maison(S),
                   "CI_MUR_1": ci_mur(0), "CI_MUR_2": ci_mur(1), "CI_MUR_3": ci_mur(2), "CI_MUR_DESSUS": ci_mur_dessus()})
    F = dict(FLEURS=ci_fleurs, ARBRE=ci_arbre, POUSSE=ci_pousse, ROCHE=ci_roche, LAMPE=ci_lampe, LUNETTE=ci_lunette, SPHERE=ci_sphere, CAISSE=ci_caisse, TABLE=ci_table, COUSSIN=ci_coussin, PUPITRE=ci_pupitre, PANNEAU=ci_panneau,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in CI_DALLE: tuiles["CI_" + n] = F[n](S); tuiles["CI_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "CI_PONT")


NOMS += ["CI_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON MUR_1 MUR_2 MUR_3 MUR_DESSUS").split()]
NOMS += ["CI_" + n for n in CI_DALLE] + ["CI_%s_M" % n for n in CI_DALLE]
NOMS += ["CI_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.53 : la Forge des Étoiles (chapitre 4, dernier lieu) : métal noir, braises, laiton
# ---------------------------------------------------------------------------
def fg_sol(graine):
    """Des plaques de métal noir, rivetées ; entre elles, une ligne de braise."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "basalte", 2 if (x * 5 + y * 3 + graine * 4) % 17 else 1)
    t.rect(0, 0, 15, 0, "basalte", 3); t.rect(0, 0, 0, 15, "basalte", 3); t.rect(0, 15, 15, 15, "basalte", 0); t.rect(15, 0, 15, 15, "basalte", 0)
    for (x, y) in ((2, 2), (13, 2), (2, 13), (13, 13)): t.met(x, y, "cuivre", 3); t.met(x, y + 1, "basalte", 0)
    if graine: t.rect(5, 7, 10, 7, "basalte", 1); t.rect(5, 8, 10, 8, "basalte", 3)
    return t


def fg_chemin():
    """Une grille au-dessus du feu."""
    t = Tuile(); t.rect(0, 0, 15, 15, "flamme", 0)
    for y in range(16):
        for x in range(16):
            if (x * 3 + y * 5) % 11 < 3: t.met(x, y, "flamme", 1)
    for k in (0, 5, 10, 15): t.rect(k, 0, k, 15, "cuivre", 2); t.rect(0, k, 15, k, "cuivre", 2 if k else 3)
    for a in (0, 5, 10): t.rect(a + 1, 0, a + 1, 15, "cuivre", 0)
    return t


def fg_dalle():
    """Des briques sombres, chaudes."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            r = y // 4; j = (x + (r % 2) * 4) % 8
            t.met(x, y, "gres", 0 if y % 4 == 3 or j == 7 else 1 + ((x + y * 3) % 9 == 0 or j == 0))
    return t


def fg_vide(graine):
    """Le métal en fusion, tout en bas."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            v = math.sin(x * .8 + graine * 2 + 1.4 * math.sin(y * .4)) + math.sin(y * .78 + graine)
            t.met(x, y, "flamme", 0) if v < .2 else t.met(x, y, "flamme", 1 if v < 1.2 else 2)
            if v < -1.1: t.met(x, y, "canyon", 0)
    return t


def fg_bord():
    t = fg_vide(0); t.rect(0, 0, 15, 5, "basalte", 1); t.rect(0, 0, 15, 0, "basalte", 4); t.rect(0, 5, 15, 5, "basalte", 0)
    for x in (3, 11): t.rect(x, 2, x + 1, 3, "cuivre", 3)
    for x in range(0, 16): t.rect(x, 6, x, 6 + (x * 5) % 4, "canyon", 0)
    return t


def fg_pont():
    """Une passerelle de laiton."""
    t = fg_vide(0); t.rect(0, 3, 15, 12, "cuivre", 2)
    for x in range(0, 16, 4): t.rect(x, 4, x, 11, "cuivre", 1); t.rect(x + 1, 4, x + 1, 11, "cuivre", 3)
    for y in (2, 13): t.rect(0, y, 15, y, "or", 3 if y == 2 else 1)
    for x in (2, 10): t.met(x, 1, "or", 4); t.met(x, 14, "or", 2)
    return t


def fg_mur(k):
    """Le mur : un four allumé, des tuyaux, ou des outils pendus."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            r = y // 5; j = (x + (r % 2) * 4) % 8; t.met(x, y, "basalte", 1 if y % 5 == 4 or j == 7 else 2 + (j == 0))
    t.rect(0, 0, 15, 1, "cuivre", 2); t.rect(0, 0, 15, 0, "cuivre", 3); t.rect(0, 14, 15, 15, "basalte", 0)
    if k == 1:
        for y in range(4, 14):
            for x in range(3, 13):
                if y > 8 or (x - 7.5) ** 2 + (y - 8.5) ** 2 < 24: t.met(x, y, "flamme", 3 if 6 <= x <= 9 and y > 9 else 2 if y > 7 else 1)
        for x in (5, 8, 11): t.rect(x, 5, x, 13, "basalte", 0)
        t.rect(2, 13, 13, 13, "cuivre", 1)
    if k == 2:
        for (x, w) in ((2, 3), (10, 3)): t.rect(x, 2, x + w - 1, 13, "cuivre", 2); t.rect(x, 2, x, 13, "cuivre", 3); t.rect(x + w - 1, 2, x + w - 1, 13, "cuivre", 0)
        t.rect(2, 7, 12, 9, "cuivre", 2); t.rect(2, 7, 12, 7, "cuivre", 3); t.rect(6, 6, 9, 10, "or", 2); t.met(7, 7, "or", 4); t.met(8, 9, "rouge", 4)
    return t


def fg_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "basalte", 0)
    for (x, y) in ((3, 3), (12, 8), (6, 13)): t.met(x, y, "basalte", 1)
    return t


def fg_ombre(t, x0, x1, y=14): t.rect(x0, y, x1, y, "basalte", 0)


def fg_etincelles(f):
    t = f.copie()
    for (x, y, n) in ((3, 4, 3), (10, 2, 2), (12, 10, 3), (6, 12, 2), (8, 7, 1)): t.met(x, y, "flamme", n); t.met(x, y + 1, "flamme", max(0, n - 2))
    return t


def fg_creuset(f):
    """Un creuset plein d'étoiles fondues."""
    t = f.copie(); fg_ombre(t, 1, 14, 15)
    for y in range(4, 15):
        w = 7 if y < 10 else 7 - (y - 9) // 2; t.rect(8 - w, y, 7 + w, y, "basalte", 3); t.rect(8 - w, y, 9 - w, y, "basalte", 4); t.rect(6 + w, y, 7 + w, y, "basalte", 1)
    for y in range(2, 7):
        for x in range(1, 15):
            d = ((x - 7.5) / 6.6) ** 2 + ((y - 4) / 2.5) ** 2
            if d < 1: t.met(x, y, "flamme", 4 if d < .25 else 3 if d < .6 else 2)
    return t


def fg_barre(f):
    """Des lingots encore tièdes."""
    t = f.copie(); fg_ombre(t, 1, 14)
    for (x, y) in ((1, 10), (8, 10), (4, 6)): t.rect(x, y, x + 6, y + 3, "cuivre", 2); t.rect(x, y, x + 6, y, "flamme", 3); t.rect(x, y + 3, x + 6, y + 3, "cuivre", 0)
    return t


def fg_roche(f):
    """Un tas de charbon de nuit."""
    t = f.copie(); fg_ombre(t, 1, 14)
    for (cx, cy, r) in ((4, 11, 3), (11, 11, 3.4), (8, 7, 3.6)):
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - cx, y - cy)
                if d < r and y < 14: t.met(x, y, "obsidienne", 2 if x + y < cx + cy - 1 else 0 if d > r - 1 else 1)
    t.met(8, 6, "neige", 3); t.met(11, 10, "bleu", 4)
    return t


def fg_lampe(f):
    t = f.copie(); fg_ombre(t, 4, 11, 15); t.rect(7, 6, 8, 14, "cuivre", 1); t.rect(5, 14, 10, 14, "cuivre", 2)
    t.rect(3, 5, 12, 6, "cuivre", 3); t.rect(4, 7, 11, 7, "cuivre", 1)
    for (x, h) in ((5, 2), (6, 4), (7, 5), (8, 4), (9, 5), (10, 2)):
        for k in range(h): t.met(x, 4 - k, "flamme", 3 if k < 2 else 2 if k < 4 else 1)
    return t


def fg_enclume(f):
    t = f.copie(); fg_ombre(t, 1, 14, 15)
    t.rect(1, 4, 14, 7, "fer", 3); t.rect(1, 4, 14, 4, "fer", 4); t.rect(0, 5, 1, 6, "fer", 2); t.rect(5, 8, 10, 10, "fer", 2); t.rect(3, 11, 12, 14, "fer", 2); t.rect(3, 11, 12, 11, "fer", 3)
    return t


def fg_ratelier(f):
    """Un râtelier : des marteaux de toutes les tailles."""
    t = f.copie(); fg_ombre(t, 0, 15, 15); t.rect(0, 5, 15, 6, "bois", 4); t.rect(0, 13, 15, 14, "bois", 3)
    for x in (0, 15): t.rect(x, 3, x, 15, "bois", 2)
    for (x, w, h) in ((2, 3, 3), (7, 4, 4), (12, 2, 2)): t.rect(x, 2, x + w - 1, 1 + h, "fer", 3); t.rect(x, 2, x + w - 1, 2, "fer", 4); t.rect(x + w // 2, 2 + h, x + w // 2, 12, "bois", 5)
    return t


def fg_caisse(f):
    t = f.copie(); fg_ombre(t, 1, 14, 15); t.rect(1, 4, 14, 14, "cuivre", 1); t.rect(1, 4, 14, 4, "cuivre", 3)
    for y in (8, 12): t.rect(1, y, 14, y, "cuivre", 0)
    for (x, y) in ((2, 5), (13, 5), (2, 13), (13, 13)): t.met(x, y, "or", 4)
    t.rect(6, 8, 9, 10, "or", 2)
    return t


def fg_table(f):
    t = f.copie(); fg_ombre(t, 1, 14, 15); t.rect(0, 6, 15, 10, "bois", 3); t.rect(0, 6, 15, 6, "bois", 5); t.rect(0, 10, 15, 10, "bois", 0)
    for x in (1, 13): t.rect(x, 11, x + 1, 14, "bois", 1)
    t.rect(3, 5, 6, 7, "cuivre", 3); t.rect(9, 4, 9, 8, "fer", 4); t.rect(11, 5, 13, 8, "creme", 3)
    return t


def fg_lit(f):
    t = f.copie(); fg_ombre(t, 0, 15, 15); t.rect(1, 3, 14, 14, "fer", 2); t.rect(2, 4, 13, 7, "draps", 2); t.rect(2, 4, 13, 4, "draps", 3); t.rect(2, 8, 13, 13, "rouge", 2); t.rect(2, 8, 13, 8, "rouge", 4)
    for (x, y) in ((4, 11), (8, 10), (11, 12)): t.met(x, y, "or", 4)
    return t


def fg_foyer(f):
    """Le foyer : ce que l'on examine."""
    t = f.copie(); fg_ombre(t, 0, 15, 15); t.rect(0, 8, 15, 14, "basalte", 3); t.rect(0, 8, 15, 8, "basalte", 4); t.rect(0, 14, 15, 14, "basalte", 0); t.rect(3, 10, 12, 13, "flamme", 1); t.rect(5, 11, 10, 13, "flamme", 3)
    for (x, h) in ((3, 2), (5, 5), (7, 8), (8, 7), (10, 5), (12, 2)):
        for k in range(h): t.met(x, 7 - k, "flamme", 4 if k < 2 else 3 if k < 5 else 2); t.met(x + 1, 7 - k, "flamme", 3 if k < 2 else 2)
    return t


def fg_panneau(f):
    t = f.copie(); fg_ombre(t, 5, 10, 15); t.rect(7, 9, 8, 15, "fer", 1); t.rect(1, 2, 14, 9, "cuivre", 1); t.rect(2, 3, 13, 8, "cuivre", 3)
    for y in (4, 6): t.rect(4, y, 11, y, "bois", 0)
    return t


FG_G = (("rouge", 4), ("or", 3), ("bleu", 3))


def fg_vapeur(haut, g):
    """Un jet de vapeur d'une couleur : ouvert (on ne passe pas) ou coupé."""
    t = fg_dalle(); c, n = FG_G[g]
    for x in (3, 11): t.rect(x - 1, 11, x + 2, 13, "fer", 2); t.rect(x, 11, x + 1, 11, "basalte", 0); t.rect(x - 1, 13, x + 2, 13, c, n)
    if haut:
        for x in (3, 11):
            for y in range(0, 11):
                w = 1 + (11 - y) // 4 + (y % 3 == 0)
                t.rect(max(0, x - w + 1), y, min(15, x + w), y, c, n if (y + x) % 4 else min(4, n + 1)); t.met(x, y, "neige", 4); t.met(x + 1, y, "neige", 3)
    return t


def fg_vanne(g):
    """Une grande vanne à tourner."""
    t = fg_dalle(); c, n = FG_G[g]; t.rect(6, 9, 9, 15, "fer", 2); t.rect(6, 9, 6, 15, "fer", 4)
    for y in range(0, 14):
        for x in range(1, 15):
            r = math.hypot(x - 7.5, y - 6.5)
            if 4.6 < r < 6.8: t.met(x, y, c, n if x + y < 15 else n - 2)
            elif r < 6 and (abs(x - 7.5) < 1 or abs(y - 6.5) < 1): t.met(x, y, c, n - 1)
            elif r < 2.4: t.met(x, y, "or", 3)
    t.rect(7, 6, 8, 7, "or", 4)
    return t


FG_DALLE = ("ETINCELLES", "CREUSET", "BARRE", "ROCHE", "LAMPE", "ENCLUME", "RATELIER", "CAISSE", "TABLE", "LIT", "FOYER", "VIOLET", "PANNEAU")


def tuiles_forge(tuiles):
    S, P = fg_sol(0), fg_dalle()
    tuiles.update({"FG_SOL_1": S, "FG_SOL_2": fg_sol(1), "FG_CHEMIN": fg_chemin(), "FG_DALLE": P, "FG_VIDE_1": fg_vide(0), "FG_VIDE_2": fg_vide(1), "FG_BORD": fg_bord(), "FG_PONT": fg_pont(),
                   "FG_MUR_1": fg_mur(0), "FG_MUR_2": fg_mur(1), "FG_MUR_3": fg_mur(2), "FG_MUR_DESSUS": fg_mur_dessus()})
    for g in range(3): tuiles["FG_HAUT_%d" % (g + 1)] = fg_vapeur(True, g); tuiles["FG_BAS_%d" % (g + 1)] = fg_vapeur(False, g); tuiles["FG_VANNE_%d" % (g + 1)] = fg_vanne(g)
    F = dict(ETINCELLES=fg_etincelles, CREUSET=fg_creuset, BARRE=fg_barre, ROCHE=fg_roche, LAMPE=fg_lampe, ENCLUME=fg_enclume, RATELIER=fg_ratelier, CAISSE=fg_caisse, TABLE=fg_table, LIT=fg_lit, FOYER=fg_foyer, PANNEAU=fg_panneau,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in FG_DALLE: tuiles["FG_" + n] = F[n](S); tuiles["FG_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "FG_PONT")


NOMS += ["FG_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MUR_1 MUR_2 MUR_3 MUR_DESSUS HAUT_1 HAUT_2 HAUT_3 BAS_1 BAS_2 BAS_3 VANNE_1 VANNE_2 VANNE_3").split()]
NOMS += ["FG_" + n for n in FG_DALLE] + ["FG_%s_M" % n for n in FG_DALLE]
NOMS += ["FG_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.54 : la Cité des Balances (chapitre 5, monde 1) : pierre claire, bois sombre, laiton, bleu de robe
# ---------------------------------------------------------------------------
def ba_sol(graine):
    """De grandes dalles de pierre claire."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "marbre", 2 if (x * 5 + y * 7 + graine * 3) % 13 else 1)
    t.rect(0, 0, 15, 0, "marbre", 3); t.rect(0, 0, 0, 15, "marbre", 3); t.rect(0, 15, 15, 15, "marbre", 0); t.rect(15, 0, 15, 15, "marbre", 0)
    if graine: t.rect(7, 1, 7, 14, "marbre", 0); t.rect(8, 1, 8, 14, "marbre", 3); t.rect(1, 7, 14, 7, "marbre", 0); t.rect(1, 8, 14, 8, "marbre", 3)
    return t


def ba_chemin():
    """Un tapis bleu, bordé de laiton."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bleu", 2 if (x + y) % 4 else 1)
    for (x, y) in ((4, 4), (12, 12), (12, 4), (4, 12), (8, 8)):
        for (a, b) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): t.met(x + a, y + b, "or", 2 if a or b else 3)
    return t


def ba_dalle():
    """Un parquet ciré, en chevrons."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            k = (x + y) % 16 if x < 8 else (15 - x + y) % 16
            t.met(x, y, "bois", 1 if k % 4 == 3 or x in (7, 8) and k % 2 else 3 if k % 8 < 4 else 2)
    return t


def ba_vide(graine):
    """Le ciel sous la ville, et des nuages."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "ciel", 0 if y < 8 else 1)
    for (x, y, w) in (((3, 5, 6), (10, 11, 5)) if graine else ((8, 9, 7),)):
        t.rect(x - w // 2, y, min(15, x + w // 2), y + 1, "ciel", 3); t.rect(x - w // 4, y - 1, x + w // 4, y - 1, "ciel", 4); t.rect(max(0, x - w // 2 + 1), y + 2, min(15, x + w // 2 - 1), y + 2, "ciel", 2)
    return t


def ba_bord():
    t = ba_vide(0); t.rect(0, 0, 15, 2, "marbre", 1); t.rect(0, 0, 15, 0, "marbre", 3); t.rect(0, 3, 15, 4, "or", 2); t.rect(0, 3, 15, 3, "or", 4); t.rect(0, 5, 15, 7, "marbre", 0)
    for x in range(1, 16, 4): t.rect(x, 5, x + 1, 9, "fer", 2); t.met(x, 9, "or", 3)
    return t


def ba_pont():
    """Une passerelle de laiton, tenue par des chaînes."""
    t = ba_vide(0); t.rect(0, 3, 15, 12, "bois", 3)
    for x in range(0, 16, 4): t.rect(x, 3, x, 12, "bois", 1); t.rect(x + 1, 3, x + 1, 12, "bois", 5)
    for y in (2, 13):
        for x in range(16): t.met(x, y, "or", 4 if x % 4 < 2 else 1)
    return t


def ba_mur(k):
    """Des boiseries ; une balance peinte, ou une bibliothèque de codes."""
    t = Tuile(); t.rect(0, 0, 15, 15, "bois", 1); t.rect(0, 0, 15, 1, "or", 3); t.rect(0, 0, 15, 0, "or", 4)
    t.rect(1, 3, 14, 12, "bois", 2); t.rect(1, 3, 14, 3, "bois", 4); t.rect(1, 3, 1, 12, "bois", 4); t.rect(14, 4, 14, 12, "bois", 0); t.rect(0, 14, 15, 15, "marbre", 0); t.rect(0, 14, 15, 14, "marbre", 2)
    if k == 1:
        t.rect(7, 4, 8, 11, "or", 3); t.rect(3, 5, 12, 5, "or", 4); t.rect(5, 12, 10, 12, "or", 2)
        for x in (3, 12): t.rect(x, 6, x, 8, "or", 2); t.rect(x - 1, 9, x + 1, 9, "or", 4)
    if k == 2:
        for y in (4, 8):
            t.rect(2, y, 13, y + 3, "bois", 0)
            for i, x in enumerate(range(2, 14, 2)): t.rect(x, y + (i % 3 == 0), x + 1, y + 2, "livre", (i + y) % 5); t.met(x, y + 1, "or", 3)
            t.rect(2, y + 3, 13, y + 3, "bois", 4)
    return t


def ba_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "bois", 0)
    for y in (4, 11): t.rect(0, y, 15, y, "bois", 1)
    return t


def ba_ombre(t, x0, x1, y=14): t.rect(x0, y, x1, y, "bois", 0)


def ba_fleurs(f):
    """Des feuilles volantes : la ville en est pleine."""
    t = f.copie()
    for (x, y) in ((2, 3), (10, 5), (5, 11)): t.rect(x, y, x + 3, y + 3, "creme", 5); t.rect(x, y + 3, x + 3, y + 3, "creme", 2); t.rect(x + 1, y + 1, x + 2, y + 1, "fer", 3)
    return t


def ba_arbre(f):
    """Un arbre taillé au carré, dans son bac."""
    t = f.copie(); ba_ombre(t, 2, 13, 15); t.rect(3, 11, 12, 14, "bois", 3); t.rect(3, 11, 12, 11, "or", 3); t.rect(7, 9, 8, 11, "bois", 1)
    t.rect(2, 0, 13, 9, "herbe", 3); t.rect(2, 0, 13, 1, "herbe", 5); t.rect(12, 1, 13, 9, "herbe", 2); t.rect(2, 9, 13, 9, "herbe", 1)
    for (x, y) in ((4, 4), (8, 3), (10, 6), (6, 7)): t.met(x, y, "herbe", 5)
    return t


def ba_buisson(f):
    t = f.copie(); ba_ombre(t, 3, 12)
    for y in range(3, 14):
        for x in range(2, 14):
            d = ((x - 7.5) / 5.6) ** 2 + ((y - 8.4) / 5.2) ** 2
            if d < 1: t.met(x, y, "herbe", 5 if x + y < 12 else 3 if x + y < 20 else 2)
    return t


def ba_buste(f):
    """Le buste d'un juge à perruque."""
    t = f.copie(); ba_ombre(t, 3, 12, 15); t.rect(4, 10, 11, 14, "marbre", 1); t.rect(4, 10, 11, 10, "marbre", 4); t.rect(3, 14, 12, 14, "marbre", 0)
    t.rect(4, 7, 11, 9, "marbre", 3); t.rect(6, 2, 9, 7, "marbre", 4); t.rect(4, 0, 11, 2, "marbre", 3); t.rect(4, 0, 5, 7, "marbre", 2); t.rect(10, 0, 11, 7, "marbre", 1); t.met(7, 4, "fer", 2); t.met(9, 4, "fer", 2)
    return t


def ba_lampe(f):
    t = f.copie(); ba_ombre(t, 5, 10, 15); t.rect(7, 6, 8, 14, "fer", 1); t.rect(7, 6, 7, 14, "fer", 3); t.rect(5, 14, 10, 14, "fer", 2); t.rect(4, 0, 11, 0, "or", 3)
    t.rect(4, 1, 11, 5, "flamme", 3); t.rect(6, 2, 9, 4, "flamme", 4); t.rect(4, 6, 11, 6, "or", 2)
    return t


def ba_dossiers(f):
    """Une pile de dossiers, qui penche."""
    t = f.copie(); ba_ombre(t, 2, 13, 15)
    for k, (d, c) in enumerate(((0, 1), (1, 0), (-1, 3), (1, 2), (0, 4), (2, 1))): y = 13 - k * 2; t.rect(3 + d, y, 12 + d, y + 1, "livre", c); t.rect(3 + d, y, 12 + d, y, "creme", 4); t.met(4 + d, y + 1, "or", 4)
    return t


def ba_colonne(f):
    t = f.copie(); ba_ombre(t, 3, 12, 15); t.rect(4, 2, 11, 13, "marbre", 2)
    for x in (4, 7, 10): t.rect(x, 2, x, 13, "marbre", 4)
    t.rect(11, 2, 11, 13, "marbre", 0); t.rect(3, 0, 12, 1, "marbre", 3); t.rect(3, 13, 12, 14, "marbre", 1); t.rect(3, 1, 12, 1, "or", 3)
    return t


def ba_caisse(f):
    """Une caisse de pièces à conviction, avec son étiquette."""
    t = f.copie(); ba_ombre(t, 1, 14, 15); t.rect(1, 5, 14, 14, "bois", 4); t.rect(1, 5, 14, 5, "bois", 6); t.rect(1, 9, 14, 9, "bois", 2); t.rect(1, 14, 14, 14, "bois", 1); t.rect(8, 7, 12, 11, "creme", 5); t.rect(9, 8, 11, 8, "rouge", 3); t.rect(9, 10, 11, 10, "fer", 3)
    return t


def ba_table(f):
    """Un bureau : une plume, de l'encre, des papiers."""
    t = f.copie(); ba_ombre(t, 1, 14, 15); t.rect(0, 6, 15, 10, "bois", 3); t.rect(0, 6, 15, 6, "bois", 6); t.rect(0, 10, 15, 10, "bois", 0); t.rect(1, 11, 14, 14, "bois", 2); t.rect(7, 12, 8, 12, "or", 4)
    t.rect(3, 6, 7, 9, "creme", 5); t.rect(4, 7, 6, 7, "fer", 3); t.rect(11, 5, 12, 8, "bleu", 1); t.met(13, 3, "neige", 4); t.met(12, 4, "neige", 3)
    return t


def ba_banc(f):
    t = f.copie(); ba_ombre(t, 0, 15, 15); t.rect(0, 5, 15, 8, "bois", 4); t.rect(0, 5, 15, 5, "bois", 6); t.rect(0, 10, 15, 12, "bois", 3); t.rect(0, 10, 15, 10, "bois", 5)
    for x in (1, 13): t.rect(x, 9, x + 1, 14, "bois", 1)
    return t


def ba_barre(f):
    """La barre des témoins."""
    t = f.copie(); ba_ombre(t, 0, 15, 15); t.rect(0, 4, 15, 6, "or", 3); t.rect(0, 4, 15, 4, "or", 4); t.rect(0, 6, 15, 6, "or", 1)
    for x in (1, 5, 9, 13): t.rect(x, 7, x + 1, 13, "bois", 4); t.rect(x, 7, x, 13, "bois", 6)
    t.rect(0, 13, 15, 14, "bois", 2)
    return t


def ba_maison(f):
    t = f.copie(); ba_ombre(t, 0, 15, 15)
    for y in range(0, 7): t.rect(max(0, 7 - y - 1), y, min(15, 8 + y + 1), y, "toit", 3 if y % 2 else 2)
    t.rect(1, 7, 14, 14, "marbre", 3); t.rect(14, 7, 14, 14, "marbre", 0); t.rect(6, 9, 9, 14, "bois", 2); t.met(9, 12, "or", 4)
    for x in (3, 11): t.rect(x, 9, x + 1, 11, "flamme", 3)
    t.rect(7, 2, 8, 4, "or", 3)
    return t


def ba_panneau(f):
    t = f.copie(); ba_ombre(t, 5, 10, 15); t.rect(7, 9, 8, 15, "or", 1); t.rect(1, 1, 14, 9, "or", 2); t.rect(2, 2, 13, 8, "creme", 5)
    for y in (3, 5, 7): t.rect(4, y, 11 - (y == 7) * 3, y, "bleu", 1)
    return t


BA_DALLE = ("FLEURS", "ARBRE", "BUISSON", "BUSTE", "LAMPE", "DOSSIERS", "COLONNE", "CAISSE", "TABLE", "BANC", "BARRE", "VIOLET", "PANNEAU")


def tuiles_balance(tuiles):
    S, P = ba_sol(0), ba_dalle()
    tuiles.update({"BA_SOL_1": S, "BA_SOL_2": ba_sol(1), "BA_CHEMIN": ba_chemin(), "BA_DALLE": P, "BA_VIDE_1": ba_vide(0), "BA_VIDE_2": ba_vide(1), "BA_BORD": ba_bord(), "BA_PONT": ba_pont(), "BA_MAISON": ba_maison(S),
                   "BA_MUR_1": ba_mur(0), "BA_MUR_2": ba_mur(1), "BA_MUR_3": ba_mur(2), "BA_MUR_DESSUS": ba_mur_dessus()})
    F = dict(FLEURS=ba_fleurs, ARBRE=ba_arbre, BUISSON=ba_buisson, BUSTE=ba_buste, LAMPE=ba_lampe, DOSSIERS=ba_dossiers, COLONNE=ba_colonne, CAISSE=ba_caisse, TABLE=ba_table, BANC=ba_banc, BARRE=ba_barre, PANNEAU=ba_panneau,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in BA_DALLE: tuiles["BA_" + n] = F[n](S); tuiles["BA_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "BA_PONT")


NOMS += ["BA_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON MUR_1 MUR_2 MUR_3 MUR_DESSUS").split()]
NOMS += ["BA_" + n for n in BA_DALLE] + ["BA_%s_M" % n for n in BA_DALLE]
NOMS += ["BA_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.55 : la Prison des âmes (chapitre 5, monde 2) : pierre bleu nuit, fer, et de petites lumières
# ---------------------------------------------------------------------------
def am_sol(graine):
    """De grosses dalles bleu nuit, usées au milieu."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "obsidienne", 3 if (x * 7 + y * 3 + graine * 5) % 11 else 2)
    t.rect(0, 0, 15, 0, "obsidienne", 4); t.rect(0, 0, 0, 15, "obsidienne", 4); t.rect(0, 15, 15, 15, "obsidienne", 1); t.rect(15, 0, 15, 15, "obsidienne", 1)
    if graine: t.rect(0, 7, 15, 7, "obsidienne", 1); t.rect(1, 8, 14, 8, "obsidienne", 4); t.rect(5, 1, 5, 6, "obsidienne", 1); t.rect(10, 9, 10, 14, "obsidienne", 1)
    return t


def am_chemin():
    """Des pierres claires, et une ligne de lumière que les visiteurs doivent suivre."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "marbre", 1 if (x // 8 + y // 8) % 2 else 0)
    for q in (0, 8): t.rect(q, 0, q, 15, "fer", 3); t.rect(0, q, 15, q, "fer", 3)
    for (x, y) in ((4, 4), (12, 12)): t.rect(x - 1, y, x + 1, y, "rune", 1); t.rect(x, y - 1, x, y + 1, "rune", 1); t.met(x, y, "rune", 3)
    return t


def am_dalle():
    """Un carrelage de couloir, bien récuré."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "basalte", (4 if (x + y) % 9 else 3) if (x // 8 + y // 8) % 2 else (3 if (x * 3 + y) % 11 else 2))
    for q in (7, 15): t.rect(q, 0, q, 15, "basalte", 1); t.rect(0, q, 15, q, "basalte", 1)
    return t


def am_muet():
    """Le sol muet : un cachet de plomb, rien ne passe."""
    t = am_dalle()
    for y in range(1, 15):
        for x in range(1, 15): t.met(x, y, "fer", 2 if (x + y) % 5 else 1)
    t.rect(1, 1, 14, 1, "fer", 3); t.rect(1, 1, 1, 14, "fer", 3); t.rect(1, 14, 14, 14, "fer", 0); t.rect(14, 1, 14, 14, "fer", 0)
    for (x, y) in ((3, 3), (12, 3), (3, 12), (12, 12)): t.met(x, y, "fer", 4)
    return t


def am_vide(graine):
    """L'abîme sous la prison : des âmes y dérivent, très loin."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "obsidienne", 0 if (x * 3 + y * 5 + graine) % 17 else 1)
    for (x, y, k) in (((4, 6, 3), (12, 12, 1)) if graine else ((9, 3, 1),)):
        t.met(x, y, "cristal", k); t.met(x, y - 1, "cristal", max(0, k - 1)); t.met(x, y + 1, "cristal", 0)
    return t


def am_bord():
    t = am_vide(0); t.rect(0, 0, 15, 3, "obsidienne", 2); t.rect(0, 0, 15, 0, "obsidienne", 5); t.rect(0, 4, 15, 8, "obsidienne", 1)
    for x in (2, 7, 12): t.rect(x, 1, x, 7, "obsidienne", 0); t.rect(x + 1, 8, x + 2, 10, "obsidienne", 1)
    for x in (4, 10): t.met(x, 5, "rune", 1)
    return t


def am_pont():
    """Une passerelle de fer, ajourée."""
    t = am_vide(0); t.rect(0, 3, 15, 12, "fer", 2)
    for x in range(0, 16, 4): t.rect(x, 3, x, 12, "fer", 1); t.rect(x + 1, 3, x + 1, 12, "fer", 3)
    for x in range(2, 16, 4): t.rect(x, 5, x, 6, "obsidienne", 0); t.rect(x, 9, x, 10, "obsidienne", 0)
    for y in (2, 13): t.rect(0, y, 15, y, "fer", 4); t.rect(0, y + (1 if y < 8 else -1), 15, y + (1 if y < 8 else -1), "fer", 0)
    return t


def am_mur(k):
    """La muraille ; une cellule et sa barrière ; une petite lampe."""
    t = Tuile(); t.rect(0, 0, 15, 15, "obsidienne", 2)
    for (y, d) in ((0, 0), (5, 6), (10, 3)):
        t.rect(0, y, 15, y, "obsidienne", 4); t.rect(0, y + 4, 15, y + 4, "obsidienne", 1)
        for x in (d, d + 9): t.rect(x % 16, y, x % 16, y + 4, "obsidienne", 1)
    t.rect(0, 14, 15, 15, "obsidienne", 0); t.rect(0, 0, 15, 0, "obsidienne", 5)
    if k == 1:
        t.rect(2, 2, 13, 13, "fer", 1); t.rect(2, 2, 13, 2, "fer", 4); t.rect(2, 2, 2, 13, "fer", 3); t.rect(3, 3, 12, 13, "noir", 0)
        for x in (4, 7, 10): t.rect(x, 3, x, 13, "barriere", 1); t.rect(x + 1, 4, x + 1, 12, "barriere", 3)
        t.rect(3, 8, 12, 8, "barriere", 2)
    if k == 2:
        t.rect(6, 4, 9, 5, "fer", 3); t.rect(6, 6, 9, 10, "rune", 2); t.rect(7, 7, 8, 9, "rune", 3); t.rect(6, 11, 9, 11, "fer", 3)
        for (x, y) in ((4, 7), (11, 7), (4, 10), (11, 10)): t.met(x, y, "rune", 0)
    return t


def am_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "obsidienne", 0); t.rect(0, 5, 15, 5, "obsidienne", 1); t.rect(0, 12, 15, 12, "obsidienne", 1); t.rect(4, 6, 4, 11, "obsidienne", 1); t.rect(11, 0, 11, 4, "obsidienne", 1)
    return t


def am_barriere(haut):
    """Aujourd'hui : une barrière allumée. Ce jour-là : seulement la trace de son cadre."""
    t = am_dalle(); t.rect(0, 13, 15, 15, "fer", 1); t.rect(0, 13, 15, 13, "fer", 3)
    if not haut:
        for x in (1, 5, 9, 13): t.met(x, 14, "barriere", 2)
        return t
    t.rect(0, 0, 15, 12, "barriere", 0)
    for y in range(0, 13):
        for x in range(16):
            k = (x * 2 + y * 3) % 12; t.met(x, y, "barriere", 4 if k == 0 else 2 if k < 4 else 1)
    for x in (0, 5, 10, 15): t.rect(x, 0, x, 12, "barriere", 5 if x % 10 else 3)
    t.rect(0, 0, 15, 0, "barriere", 5); return t


def am_grille(haut):
    """Ce jour-là : une grille de fer et une caisse. Aujourd'hui : quatre trous dans le sol."""
    t = am_dalle()
    if not haut:
        for (x, y) in ((2, 11), (6, 11), (10, 11), (13, 11)): t.rect(x, y, x + 1, y + 1, "noir", 0); t.met(x, y + 1, "basalte", 4)
        t.rect(3, 4, 11, 4, "basalte", 2); t.rect(5, 7, 13, 7, "basalte", 2); return t
    t.rect(0, 13, 15, 14, "noir", 0); t.rect(0, 1, 15, 2, "cuivre", 2); t.rect(0, 1, 15, 1, "cuivre", 3); t.rect(0, 9, 15, 10, "cuivre", 1)
    for x in (1, 5, 9, 13): t.rect(x, 0, x + 1, 13, "cuivre", 2); t.rect(x, 0, x, 13, "cuivre", 3); t.met(x, 0, "cuivre", 3)
    return t


def am_ombre(t, x0, x1, y=14): t.rect(x0, y, x1, y, "obsidienne", 0)


def am_fleurs(f):
    """Des lueurs : elles poussent dans les joints."""
    t = f.copie()
    for (x, y) in ((3, 4), (11, 6), (6, 12)): t.met(x, y, "cristal", 4); t.met(x - 1, y, "cristal", 2); t.met(x + 1, y, "cristal", 2); t.met(x, y - 1, "cristal", 3); t.met(x, y + 1, "herbe_nuit", 4); t.met(x, y + 2, "herbe_nuit", 3)
    return t


def am_arbre(f):
    """Un cyprès maigre, qui n'a jamais vu l'autre côté du mur."""
    t = f.copie(); am_ombre(t, 4, 11, 15); t.rect(7, 12, 8, 15, "bois", 1)
    for y in range(0, 13):
        w = min(4, 1 + y // 2)
        for x in range(8 - w, 8 + w): t.met(x, y, "herbe_nuit", 6 if x < 7 and (x + y) % 3 else 4 if x < 9 else 3)
    return t


def am_buisson(f):
    t = f.copie(); am_ombre(t, 3, 12)
    for y in range(4, 14):
        for x in range(2, 14):
            d = ((x - 7.5) / 5.6) ** 2 + ((y - 9) / 4.8) ** 2
            if d < 1: t.met(x, y, "herbe_nuit", 6 if x + y < 13 else 5 if x + y < 19 else 3)
    for (x, y) in ((5, 7), (9, 6), (10, 10)): t.met(x, y, "cristal", 3)
    return t


def am_statue(f):
    """Une statue ailée, comme celles du parvis."""
    t = f.copie(); am_ombre(t, 2, 13, 15); t.rect(4, 12, 11, 14, "obsidienne", 3); t.rect(4, 12, 11, 12, "obsidienne", 5)
    for k in range(5): t.rect(1 + k // 2, 3 + k, 5, 4 + k, "marbre", 1); t.rect(10, 3 + k, 14 - k // 2, 4 + k, "marbre", 0)
    t.rect(6, 4, 9, 11, "marbre", 2); t.rect(6, 4, 6, 11, "marbre", 3); t.rect(6, 0, 9, 3, "marbre", 3); t.rect(9, 0, 9, 3, "marbre", 1); t.met(7, 2, "rune", 2); t.met(8, 2, "rune", 2)
    return t


def am_lampe(f):
    """Une lampe des âmes, sur son pied de fer."""
    t = f.copie(); am_ombre(t, 5, 10, 15); t.rect(7, 7, 8, 14, "fer", 1); t.rect(7, 7, 7, 14, "fer", 3); t.rect(5, 14, 10, 14, "fer", 2); t.rect(4, 0, 11, 0, "fer", 4); t.rect(4, 7, 11, 7, "fer", 3)
    t.rect(4, 1, 11, 6, "cristal", 1); t.rect(6, 2, 9, 5, "cristal", 3); t.rect(7, 3, 8, 4, "cristal", 4)
    return t


def am_registres(f):
    """Une étagère de registres, tous du même noir."""
    t = f.copie(); am_ombre(t, 0, 15, 15); t.rect(0, 0, 15, 14, "bois", 1); t.rect(0, 0, 15, 0, "bois", 4)
    for y in (2, 8):
        t.rect(1, y, 14, y + 4, "noir", 1)
        for i, x in enumerate(range(1, 14, 2)): t.rect(x, y + (i % 4 == 2), x + 1, y + 4, "livre", (i * 3 + y) % 5); t.met(x, y + 2, "marbre", 3)
        t.rect(0, y + 5, 15, y + 5, "bois", 3)
    return t


def am_colonne(f):
    t = f.copie(); am_ombre(t, 3, 12, 15); t.rect(4, 2, 11, 13, "obsidienne", 3); t.rect(4, 2, 5, 13, "obsidienne", 5); t.rect(10, 2, 11, 13, "obsidienne", 1); t.rect(3, 0, 12, 1, "obsidienne", 4); t.rect(3, 13, 12, 14, "obsidienne", 2)
    t.rect(4, 5, 11, 5, "fer", 4); t.rect(4, 10, 11, 10, "fer", 4); t.met(7, 7, "rune", 2); t.met(8, 8, "rune", 1)
    return t


def am_caisse(f):
    """Les affaires qu'on laisse à l'entrée."""
    t = f.copie(); am_ombre(t, 1, 14, 15); t.rect(1, 5, 14, 14, "bois", 3); t.rect(1, 5, 14, 5, "bois", 5); t.rect(1, 9, 14, 9, "bois", 1); t.rect(1, 14, 14, 14, "bois", 1)
    for x in (3, 12): t.rect(x, 5, x, 14, "fer", 3)
    t.rect(6, 2, 10, 4, "marbre", 2); t.rect(6, 2, 10, 2, "marbre", 4); t.rect(7, 10, 8, 12, "or", 3)
    return t


def am_table(f):
    t = f.copie(); am_ombre(t, 1, 14, 15); t.rect(0, 6, 15, 10, "fer", 3); t.rect(0, 6, 15, 6, "fer", 4); t.rect(0, 10, 15, 10, "fer", 1); t.rect(1, 11, 2, 14, "fer", 2); t.rect(13, 11, 14, 14, "fer", 2)
    t.rect(3, 7, 6, 8, "marbre", 4); t.rect(4, 7, 5, 7, "cuivre", 3); t.rect(10, 5, 11, 8, "cuivre", 2); t.met(10, 5, "marbre", 4)
    return t


def am_lit(f):
    """Un lit au carré. On ne choisit pas la couverture."""
    t = f.copie(); am_ombre(t, 1, 14, 15); t.rect(1, 2, 14, 13, "fer", 2); t.rect(1, 2, 14, 2, "fer", 4); t.rect(2, 3, 13, 12, "draps", 1); t.rect(2, 3, 6, 6, "draps", 3); t.rect(2, 7, 13, 12, "bleu", 1); t.rect(2, 7, 13, 7, "bleu", 3); t.rect(2, 12, 13, 12, "bleu", 0)
    return t


def am_lutrin(f):
    """Un grand registre ouvert, et la plume qui attend."""
    t = f.copie(); am_ombre(t, 3, 12, 15); t.rect(7, 9, 8, 14, "or", 1); t.rect(4, 14, 11, 14, "or", 2); t.rect(0, 3, 15, 9, "livre", 0); t.rect(1, 2, 7, 8, "creme", 5); t.rect(8, 2, 14, 8, "creme", 4); t.rect(7, 2, 7, 8, "creme", 2)
    for y in (4, 6): t.rect(2, y, 5, y, "fer", 3); t.rect(9, y, 12, y, "fer", 3)
    t.met(14, 0, "neige", 4); t.met(13, 1, "neige", 4); t.met(12, 2, "neige", 3); t.met(11, 3, "fer", 1)
    return t


def am_maison(f):
    """Une petite maison de gardien, avec sa lampe allumée."""
    t = f.copie(); am_ombre(t, 0, 15, 15)
    for y in range(0, 7): t.rect(max(0, 7 - y - 1), y, min(15, 8 + y + 1), y, "toit", 2 if y % 2 else 1)
    t.rect(1, 7, 14, 14, "obsidienne", 4); t.rect(14, 7, 14, 14, "obsidienne", 2); t.rect(6, 9, 9, 14, "bois", 3); t.met(9, 12, "or", 4)
    for x in (3, 11): t.rect(x, 9, x + 1, 11, "flamme", 3)
    t.rect(11, 0, 12, 3, "obsidienne", 3); return t


def am_panneau(f):
    t = f.copie(); am_ombre(t, 5, 10, 15); t.rect(7, 9, 8, 15, "fer", 1); t.rect(1, 1, 14, 9, "fer", 2); t.rect(1, 1, 14, 1, "fer", 4); t.rect(2, 2, 13, 8, "marbre", 3)
    for y in (3, 5, 7): t.rect(4, y, 11 - (y == 5) * 3, y, "obsidienne", 1)
    return t


def am_armure(f):
    """Dans les salles, à la place des cyprès : une vieille armure de gardien."""
    t = f.copie(); am_ombre(t, 3, 12, 15); t.rect(5, 0, 10, 4, "fer", 3); t.rect(5, 0, 6, 4, "fer", 4); t.rect(5, 2, 10, 2, "noir", 0); t.met(6, 2, "rune", 2); t.met(9, 2, "rune", 2)
    t.rect(4, 5, 11, 10, "fer", 3); t.rect(4, 5, 5, 10, "fer", 4); t.rect(10, 5, 11, 10, "fer", 1); t.rect(2, 5, 3, 10, "fer", 2); t.rect(12, 5, 13, 10, "fer", 1); t.rect(7, 6, 8, 8, "bleu", 2)
    t.rect(5, 11, 6, 14, "fer", 2); t.rect(9, 11, 10, 14, "fer", 1); t.rect(14, 0, 14, 14, "bois", 3); t.rect(13, 0, 15, 1, "fer", 4)
    return t


def am_tonneau(f):
    """Dans les salles, à la place des buissons : un tonneau d'eau."""
    t = f.copie(); am_ombre(t, 3, 12, 15); t.rect(3, 4, 12, 14, "bois", 3); t.rect(3, 4, 4, 14, "bois", 5); t.rect(11, 4, 12, 14, "bois", 1); t.rect(3, 6, 12, 6, "fer", 3); t.rect(3, 11, 12, 11, "fer", 3)
    t.rect(4, 2, 11, 4, "bois", 5); t.rect(5, 3, 10, 3, "cristal", 1); t.met(6, 3, "cristal", 3)
    return t


AM_DALLE = ("FLEURS", "ARBRE", "BUISSON", "STATUE", "LAMPE", "REGISTRES", "COLONNE", "CAISSE", "TABLE", "LIT", "LUTRIN", "VIOLET", "PANNEAU")


def tuiles_ames(tuiles):
    S, P = am_sol(0), am_dalle()
    tuiles.update({"AM_SOL_1": am_sol(1), "AM_SOL_2": S, "AM_CHEMIN": am_chemin(), "AM_DALLE": P, "AM_VIDE_1": am_vide(1), "AM_VIDE_2": am_vide(0), "AM_BORD": am_bord(), "AM_PONT": am_pont(), "AM_MAISON": am_maison(S),
                   "AM_MUR_1": am_mur(0), "AM_MUR_2": am_mur(1), "AM_MUR_3": am_mur(2), "AM_MUR_DESSUS": am_mur_dessus(), "AM_BARRIERE": am_barriere(True), "AM_BARRIERE_B": am_barriere(False),
                   "AM_GRILLE": am_grille(True), "AM_GRILLE_B": am_grille(False), "AM_MUET": am_muet()})
    F = dict(FLEURS=am_fleurs, ARBRE=am_arbre, BUISSON=am_buisson, STATUE=am_statue, LAMPE=am_lampe, REGISTRES=am_registres, COLONNE=am_colonne, CAISSE=am_caisse, TABLE=am_table, LIT=am_lit, LUTRIN=am_lutrin, PANNEAU=am_panneau,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in AM_DALLE: tuiles["AM_" + n] = F[n](S); tuiles["AM_%s_M" % n] = F[n](P)
    tuiles["AM_ARBRE_M"], tuiles["AM_BUISSON_M"] = am_armure(P), am_tonneau(P)
    ponts_derives(tuiles, "AM_PONT")


NOMS += ["AM_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON MUR_1 MUR_2 MUR_3 MUR_DESSUS BARRIERE BARRIERE_B GRILLE GRILLE_B MUET").split()]
NOMS += ["AM_" + n for n in AM_DALLE] + ["AM_%s_M" % n for n in AM_DALLE]
NOMS += ["AM_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.56 : le Quartier des Ombres volées (chapitre 5, monde 3) : chaux blanche, ocre, bleu de volet — et pas une ombre par terre
# ---------------------------------------------------------------------------
def qo_sol(graine):
    """Des pavés de chaux, écrasés de soleil."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "toile", 3 if (x * 5 + y * 3 + graine * 7) % 12 else 2)
    for y in (0, 5, 11): t.rect(0, y, 15, y, "toile", 1)
    for (x, y0, y1) in (((4, 0, 5), (11, 5, 11), (6, 11, 15)) if graine else ((9, 0, 5), (3, 5, 11), (12, 11, 15))): t.rect(x, y0, x, y1, "toile", 1)
    return t


def qo_chemin():
    """Des carreaux de terre cuite."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "gres", 3 if (x // 8 + y // 8) % 2 else 2)
    for q in (0, 8): t.rect(q, 0, q, 15, "gres", 1); t.rect(0, q, 15, q, "gres", 1)
    for (x, y) in ((4, 4), (12, 12)): t.rect(x - 1, y - 1, x + 1, y + 1, "gres", 4)
    return t


def qo_dalle():
    """Un carrelage peint à la main, bleu et blanc."""
    t = Tuile(); t.rect(0, 0, 15, 15, "neige", 3)
    for q in (0, 8):
        for r in (0, 8):
            for k in range(4): t.met(q + 3 - k, r + k, "glace", 2); t.met(q + 4 + k, r + k, "glace", 2); t.met(q + 3 - k, r + 7 - k, "glace", 2); t.met(q + 4 + k, r + 7 - k, "glace", 2)
            t.rect(q + 3, r + 3, q + 4, r + 4, "or", 3)
    for q in (7, 15): t.rect(q, 0, q, 15, "neige", 1); t.rect(0, q, 15, q, "neige", 1)
    return t


def qo_plaque(lune):
    """Les plaques des jumelles : le soleil est pour nous, la lune est pour elle."""
    t = qo_dalle(); c = "violet" if lune else "or"
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if d < 50: t.met(x, y, c, 1 if d > 38 else 3 if not lune else 2)
            if not lune and d < 14: t.met(x, y, "flamme", 3)
            if lune and d < 26 and (x - 10) ** 2 + (y - 6) ** 2 > 18: t.met(x, y, "neige", 4)
    if not lune:
        for (x, y) in ((7, 2), (8, 13), (2, 8), (13, 7), (4, 4), (11, 4), (4, 11), (11, 11)): t.met(x, y, "flamme", 4)
    return t


def qo_vide(graine):
    """La mer, tellement claire qu'on voit le fond."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "glace", 2 if (x + y * 3 + graine) % 9 else 3)
    for (x, y, w) in (((2, 4, 5), (9, 11, 6)) if graine else ((6, 8, 6), (1, 13, 3))): t.rect(x, y, min(15, x + w), y, "glace", 4); t.rect(x + 1, y + 1, min(15, x + w - 1), y + 1, "glace", 1)
    return t


def qo_bord():
    t = qo_vide(0); t.rect(0, 0, 15, 2, "toile", 3); t.rect(0, 2, 15, 2, "toile", 1); t.rect(0, 3, 15, 7, "gres", 3)
    for x in (3, 8, 13): t.rect(x, 3, x, 7, "gres", 1)
    t.rect(0, 5, 15, 5, "gres", 2); t.rect(0, 8, 15, 8, "glace", 4); return t


def qo_pont():
    """Une jetée de bois blanchi."""
    t = qo_vide(0); t.rect(0, 3, 15, 12, "toile", 2)
    for x in range(0, 16, 4): t.rect(x, 3, x, 12, "toile", 0); t.rect(x + 1, 3, x + 1, 12, "toile", 3)
    t.rect(0, 2, 15, 2, "toile", 3); t.rect(0, 13, 15, 13, "bois", 3); return t


def qo_mur(k):
    """Une façade ocre ; un volet bleu, fermé ; une porte et son rideau de perles."""
    t = Tuile(); t.rect(0, 0, 15, 15, "gres", 4); t.rect(0, 0, 15, 2, "gres", 2); t.rect(0, 0, 15, 0, "gres", 3)
    for x in range(0, 16, 4): t.rect(x, 1, x + 1, 2, "gres", 1)
    t.rect(0, 13, 15, 15, "neige", 2); t.rect(0, 13, 15, 13, "neige", 3)
    if k == 1:
        t.rect(3, 4, 12, 11, "toit", 1)
        for x0 in (3, 8): t.rect(x0, 4, x0 + 4, 11, "toit", 3); [t.rect(x0 + 1, y, x0 + 3, y, "toit", 1) for y in (5, 7, 9)]
        t.rect(2, 12, 13, 12, "neige", 4); t.met(5, 11, "fleur_rose", 1); t.met(10, 11, "fleur_rose", 1); t.met(7, 11, "herbe", 3)
    if k == 2:
        t.rect(4, 4, 11, 15, "bois", 1)
        for x in range(4, 12, 2): [t.met(x, y, "or" if (x + y) % 4 else "rouge", 3) for y in range(4, 15)]
        t.rect(3, 3, 12, 3, "neige", 4)
    return t


def qo_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "gres", (1 if y % 5 == 4 else 3 if (x + (y // 5) * 2) % 5 < 2 else 2))
    return t


def qo_fleurs(f):
    """Des pétales de bougainvillier."""
    t = f.copie()
    for (x, y) in ((2, 3), (9, 5), (5, 11), (12, 12)): t.rect(x, y, x + 1, y + 1, "fleur_rose", 1); t.met(x, y, "fleur_rose", 2); t.met(x + 2, y + 1, "fleur_rose", 0)
    return t


def qo_arbre(f):
    """Un oranger, dans un grand pot."""
    t = f.copie(); t.rect(4, 11, 11, 15, "gres", 2); t.rect(4, 11, 11, 11, "gres", 4); t.rect(7, 8, 8, 11, "bois", 2)
    for y in range(0, 10):
        for x in range(1, 15):
            if ((x - 7.5) / 6.4) ** 2 + ((y - 4.6) / 5) ** 2 < 1: t.met(x, y, "herbe", 5 if x + y < 9 else 3 if x + y < 15 else 2)
    for (x, y) in ((4, 3), (9, 2), (11, 6), (6, 7)): t.rect(x, y, x + 1, y + 1, "flamme", 2); t.met(x, y, "flamme", 3)
    return t


def qo_buisson(f):
    """Un pot de géraniums."""
    t = f.copie(); t.rect(4, 9, 11, 14, "gres", 2); t.rect(3, 8, 12, 9, "gres", 4); t.rect(3, 4, 12, 7, "herbe", 3)
    for (x, y) in ((3, 3), (7, 2), (11, 4), (5, 5), (9, 5)): t.rect(x, y, x + 1, y + 1, "fleur_rose", 1); t.met(x, y, "fleur_rose", 2)
    return t


def qo_jarre(f):
    t = f.copie()
    for y in range(2, 15):
        w = 2 if y < 4 else 5 if 6 < y < 12 else 4
        t.rect(8 - w, y, 7 + w, y, "gres", 3); t.rect(8 - w, y, 8 - w + 1, y, "gres", 4); t.rect(6 + w, y, 7 + w, y, "gres", 1)
    t.rect(5, 2, 10, 2, "gres", 4); t.rect(3, 8, 12, 8, "bleu", 3); return t


def qo_lampe(f):
    """Une lampe de plus. Il y en a cent."""
    t = f.copie(); t.rect(7, 7, 8, 14, "toit", 1); t.rect(5, 14, 10, 15, "toit", 2); t.rect(4, 0, 11, 0, "toit", 1); t.rect(4, 7, 11, 7, "toit", 1); t.rect(4, 1, 11, 6, "flamme", 4); t.rect(6, 2, 9, 5, "neige", 4)
    for (x, y) in ((2, 1), (13, 1), (1, 4), (14, 4), (2, 7), (13, 7)): t.met(x, y, "flamme", 3)
    return t


def qo_linge(f):
    """Du linge qui sèche, tout seul, depuis longtemps."""
    t = f.copie(); t.rect(0, 1, 0, 15, "bois", 3); t.rect(15, 1, 15, 15, "bois", 3); t.rect(0, 2, 15, 2, "fer", 3)
    t.rect(2, 3, 6, 11, "draps", 3); t.rect(6, 3, 6, 11, "draps", 1); t.rect(8, 3, 13, 8, "bleu", 3); t.rect(8, 3, 13, 3, "bleu", 1); t.rect(8, 9, 9, 10, "bleu", 3); t.rect(12, 9, 13, 10, "bleu", 3); return t


def qo_parasol(f):
    t = f.copie(); t.rect(7, 6, 8, 14, "bois", 3); t.rect(5, 14, 10, 15, "marbre", 1)
    for y in range(0, 7):
        w = 2 + y
        for x in range(8 - w, 8 + w): t.met(max(0, min(15, x)), y, "rouge" if ((x + 8) // 3) % 2 else "neige", 3)
    return t


def qo_caisse(f):
    """Un cageot d'oranges."""
    t = f.copie(); t.rect(1, 7, 14, 14, "bois", 4); t.rect(1, 7, 14, 7, "bois", 6); t.rect(1, 10, 14, 10, "bois", 2); t.rect(1, 14, 14, 14, "bois", 1)
    for x in (2, 5, 8, 11): t.rect(x, 4, x + 2, 6, "flamme", 2); t.met(x, 4, "flamme", 3)
    return t


def qo_table(f):
    """Une table de café, deux verres."""
    t = f.copie(); t.rect(7, 9, 8, 14, "fer", 2); t.rect(4, 14, 11, 14, "fer", 3)
    for y in range(4, 10): w = 7 if 5 < y < 9 else 5; t.rect(8 - w, y, 7 + w, y, "neige", 3 if y < 9 else 1)
    t.rect(4, 2, 5, 6, "glace", 3); t.met(4, 4, "flamme", 3); t.rect(10, 3, 11, 7, "glace", 3); t.met(10, 5, "flamme", 3); return t


def qo_banc(f):
    t = f.copie(); t.rect(0, 6, 15, 9, "bleu", 3); t.rect(0, 6, 15, 6, "bleu", 1); t.rect(0, 9, 15, 10, "neige", 3); t.rect(0, 11, 15, 14, "neige", 2)
    for x in (3, 7, 11): t.rect(x, 7, x + 1, 8, "or", 3)
    return t


def qo_cadran(f):
    """Un cadran solaire : l'aiguille n'y fait plus d'ombre."""
    t = f.copie(); t.rect(6, 9, 9, 14, "marbre", 2); t.rect(4, 14, 11, 15, "marbre", 1)
    for y in range(3, 10):
        for x in range(1, 15):
            d = ((x - 7.5) / 7) ** 2 + ((y - 6) / 3.6) ** 2
            if d < 1: t.met(x, y, "marbre", 4 if d < .7 else 1)
    for (x, y) in ((7, 3), (12, 6), (3, 6), (7, 9), (10, 4), (4, 4)): t.met(x, y, "bleu", 1)
    t.rect(7, 1, 8, 6, "or", 3); t.met(9, 5, "or", 2); return t


def qo_maison(f):
    """Une maison blanche, volets fermés."""
    t = f.copie(); t.rect(1, 3, 14, 15, "neige", 3); t.rect(13, 3, 14, 15, "neige", 1); t.rect(0, 1, 15, 3, "gres", 3); t.rect(0, 1, 15, 1, "gres", 4)
    for x in range(0, 16, 3): t.met(x, 3, "gres", 1)
    t.rect(6, 9, 9, 15, "toit", 2); t.met(9, 12, "or", 4)
    for x in (2, 11): t.rect(x, 6, x + 2, 9, "toit", 3); t.rect(x, 7, x + 2, 7, "toit", 1); t.met(x + 1, 10, "fleur_rose", 1)
    return t


def qo_panneau(f):
    t = f.copie(); t.rect(7, 9, 8, 15, "bois", 3); t.rect(1, 1, 14, 9, "bleu", 1); t.rect(2, 2, 13, 8, "neige", 4)
    for y in (3, 5, 7): t.rect(4, y, 11 - (y == 7) * 4, y, "bleu", 3)
    return t


QO_DALLE = ("FLEURS", "ARBRE", "BUISSON", "JARRE", "LAMPE", "LINGE", "PARASOL", "CAISSE", "TABLE", "BANC", "CADRAN", "VIOLET", "PANNEAU")


def tuiles_midi(tuiles):
    S, P = qo_sol(0), qo_dalle()
    tuiles.update({"QO_SOL_1": S, "QO_SOL_2": qo_sol(1), "QO_CHEMIN": qo_chemin(), "QO_DALLE": P, "QO_VIDE_1": qo_vide(0), "QO_VIDE_2": qo_vide(1), "QO_BORD": qo_bord(), "QO_PONT": qo_pont(), "QO_MAISON": qo_maison(S),
                   "QO_MUR_1": qo_mur(0), "QO_MUR_2": qo_mur(1), "QO_MUR_3": qo_mur(2), "QO_MUR_DESSUS": qo_mur_dessus(), "QO_SOLEIL": qo_plaque(False), "QO_LUNE": qo_plaque(True)})
    F = dict(FLEURS=qo_fleurs, ARBRE=qo_arbre, BUISSON=qo_buisson, JARRE=qo_jarre, LAMPE=qo_lampe, LINGE=qo_linge, PARASOL=qo_parasol, CAISSE=qo_caisse, TABLE=qo_table, BANC=qo_banc, CADRAN=qo_cadran, PANNEAU=qo_panneau,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in QO_DALLE: tuiles["QO_" + n] = F[n](S); tuiles["QO_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "QO_PONT")


NOMS += ["QO_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON MUR_1 MUR_2 MUR_3 MUR_DESSUS SOLEIL LUNE").split()]
NOMS += ["QO_" + n for n in QO_DALLE] + ["QO_%s_M" % n for n in QO_DALLE]
NOMS += ["QO_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.57 : la Maison des Songes (chapitre 5, monde 4) : des couvertures cousues, du bois ciré, et la nuit tout autour
# ---------------------------------------------------------------------------
def sg_sol(k):
    """Une couverture en patchwork : deux carrés, qui alternent."""
    t = Tuile(); c, a, b = (("violet", 5, 4) if k else ("draps", 1, 0))
    for y in range(16):
        for x in range(16): t.met(x, y, c, a if (x + y) % 5 else b)
    for q in range(1, 16, 3): [t.met(x, y, "creme", 5) for (x, y) in ((q, 1), (q, 14), (1, q), (14, q))]
    if k: [t.met(x, y, "fleur_jaune", 1) for (x, y) in ((8, 5), (7, 7), (9, 7), (8, 8), (6, 6), (10, 6), (7, 9), (9, 9), (8, 6), (8, 7))]
    else: [t.met(x, y, "violet", 3) for (x, y) in ((6, 6), (9, 6), (6, 9), (9, 9), (7, 7), (8, 8), (8, 7), (7, 8))]
    t.rect(0, 15, 15, 15, c, max(0, b - 1)); t.rect(15, 0, 15, 15, c, max(0, b - 1)); return t


def sg_chemin():
    """Un tapis de laine, doux sous les pieds."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bleu", 2 if (x * 3 + y * 5) % 7 else 1)
    for (x, y) in ((4, 4), (12, 11)): t.rect(x - 1, y - 1, x + 1, y + 1, "or", 3); t.met(x + 1, y - 1, "bleu", 2); t.met(x, y - 1, "bleu", 2)
    for q in (0, 15): [t.met(x, q, "creme", 4) for x in range(0, 16, 2)]
    return t


def sg_dalle():
    """Un vieux parquet, qui sait où grincer."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bois", 5 if (x * 2 + (y // 4) * 7) % 11 else 4)
    for y in (3, 7, 11, 15): t.rect(0, y, 15, y, "bois", 2)
    for (x, y) in ((5, 0), (12, 4), (3, 8), (9, 12)): t.rect(x, y, x, y + 2, "bois", 3)
    return t


def sg_vide(graine):
    """La nuit, avec des nuages en oreillers."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "violet", 1 if (x * 3 + y * 7 + graine * 5) % 19 else 2)
    if graine:
        for y in range(8, 14):
            for x in range(2, 14):
                if ((x - 7.5) / 6) ** 2 + ((y - 11) / 3) ** 2 < 1: t.met(x, y, "violet", 4 if y < 11 else 3)
        t.met(11, 3, "or", 4)
    else: t.met(4, 5, "or", 4); t.met(12, 11, "neige", 4)
    return t


def sg_bord():
    """L'ourlet de la couverture, et ses franges."""
    t = sg_vide(0); t.rect(0, 0, 15, 3, "draps", 2); t.rect(0, 3, 15, 3, "draps", 0); [t.met(x, 1, "violet", 4) for x in range(1, 16, 3)]
    for x in range(1, 16, 3): t.rect(x, 4, x + 1, 8, "draps", 1); t.met(x, 9, "draps", 0)
    return t


def sg_pont():
    """Une échelle de corde, avec des plumes entre les barreaux."""
    t = sg_vide(0); t.rect(0, 3, 15, 12, "draps", 2)
    for x in range(0, 16, 4): t.rect(x, 3, x + 1, 12, "bois", 5); t.rect(x, 12, x + 1, 12, "bois", 3); t.rect(x + 2, 5, x + 3, 5, "neige", 4); t.rect(x + 2, 9, x + 3, 9, "draps", 0)
    for y in (2, 13): t.rect(0, y, 15, y, "or", 2)
    return t


def sg_mur(k):
    """Du papier peint à rayures ; une fenêtre et sa lune ; une étagère de peluches."""
    t = Tuile()
    for x in range(16): t.rect(x, 0, x, 11, "violet", 3 if (x // 2) % 2 else 4)
    t.rect(0, 0, 15, 1, "bois", 4); t.rect(0, 0, 15, 0, "bois", 6); t.rect(0, 11, 15, 15, "bois", 3); t.rect(0, 11, 15, 11, "bois", 6); t.rect(0, 15, 15, 15, "bois", 1)
    for x in (4, 11): t.rect(x, 12, x, 14, "bois", 2)
    if k == 1:
        t.rect(2, 2, 13, 10, "bois", 6); t.rect(3, 3, 12, 9, "violet", 0); t.rect(7, 3, 8, 9, "bois", 5)
        for (x, y) in ((10, 4), (11, 4), (9, 5), (10, 5), (9, 6), (10, 6), (10, 7), (11, 7)): t.met(x, y, "or", 4)
        t.met(4, 5, "neige", 4); t.met(5, 8, "neige", 3)
    if k == 2:
        t.rect(1, 9, 14, 10, "bois", 5); t.rect(1, 10, 14, 10, "bois", 2)
        t.rect(2, 5, 5, 8, "cuivre", 2); t.met(2, 4, "cuivre", 2); t.met(5, 4, "cuivre", 2); t.met(3, 6, "noir", 0); t.met(5, 6, "noir", 0)
        t.rect(7, 4, 9, 8, "draps", 3); t.rect(7, 2, 7, 4, "draps", 3); t.rect(9, 2, 9, 4, "draps", 3); t.met(7, 6, "noir", 0); t.met(9, 6, "noir", 0); t.rect(11, 6, 13, 8, "rouge", 3); t.rect(11, 6, 13, 6, "or", 3)
    return t


def sg_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "bois", 1)
    for y in (0, 5, 10): t.rect(0, y, 15, y, "bois", 2)
    for (x, y) in ((4, 1), (11, 6), (6, 11)): t.rect(x, y, x, y + 3, "bois", 0)
    return t


SG_COULEURS = (("rouge", 3, 4), ("or", 3, 4), ("bleu", 2, 3))


def sg_coussin(k):
    """Un coussin : tant que quelqu'un est dessus, les rideaux de sa couleur restent ouverts."""
    t = sg_dalle(); c, a, b = SG_COULEURS[k]
    for y in range(2, 15):
        for x in range(1, 15):
            if ((x - 7.5) / 7) ** 4 + ((y - 8) / 6.3) ** 4 < 1: t.met(x, y, c, a if y < 11 else a - 1)
    t.rect(4, 3, 9, 3, c, b); t.rect(7, 7, 8, 8, "creme", 5)
    for (x, y) in ((1, 2), (14, 2), (1, 14), (14, 14)): t.met(x, y, "or", 4); t.met(x, y - 1, "or", 3)
    return t


def sg_rideau(k, ferme):
    t = sg_dalle(); c, a, b = SG_COULEURS[k]; t.rect(0, 0, 15, 1, "bois", 6); t.rect(0, 1, 15, 1, "bois", 2)
    if ferme:
        for x in range(16): t.rect(x, 2, x, 14, c, (b, a, a - 1, a)[x % 4])
        t.rect(0, 13, 15, 13, "or", 3); [t.met(x, 14, "or", 2) for x in range(0, 16, 2)]; t.rect(0, 15, 15, 15, "bois", 1)
    else:
        for x in (0, 1, 14, 15): t.rect(x, 2, x, 14, c, a if x % 2 else a - 1)
        t.rect(0, 8, 1, 8, "or", 3); t.rect(14, 8, 15, 8, "or", 3)
    return t


def sg_ombre(t, x0, x1, y=14): t.rect(x0, y, x1, y, "violet", 1)


def sg_fleurs(f):
    """Des plumes : quelqu'un s'est battu à coups de polochon."""
    t = f.copie()
    for (x, y) in ((3, 4), (10, 6), (6, 11)): t.rect(x, y, x + 3, y, "neige", 4); t.rect(x + 1, y - 1, x + 2, y + 1, "neige", 3); t.met(x + 4, y + 1, "fer", 3)
    return t


def sg_arbre(f):
    """Un arbre à oreillers."""
    t = f.copie(); sg_ombre(t, 4, 11, 15); t.rect(7, 9, 8, 15, "bois", 3); t.met(6, 10, "bois", 3); t.met(9, 11, "bois", 3)
    for (x, y, c, n) in ((1, 4, "draps", 2), (9, 3, "fleur_rose", 2), (5, 0, "ciel", 3), (5, 6, "draps", 3)): t.rect(x, y, x + 5, y + 4, c, n); t.rect(x, y + 4, x + 5, y + 4, c, max(0, n - 1)); t.met(x, y, "or", 3); t.met(x + 5, y, "or", 3)
    return t


def sg_oreillers(f):
    t = f.copie(); sg_ombre(t, 1, 14, 15); t.rect(1, 9, 14, 14, "draps", 2); t.rect(1, 14, 14, 14, "draps", 0); t.rect(3, 5, 12, 9, "fleur_rose", 2); t.rect(3, 9, 12, 9, "fleur_rose", 1); t.rect(4, 2, 11, 5, "ciel", 3); t.rect(4, 5, 11, 5, "ciel", 1); t.rect(3, 10, 8, 10, "draps", 3); return t


def sg_laine(f):
    """Une énorme pelote."""
    t = f.copie(); sg_ombre(t, 3, 12, 15)
    for y in range(2, 15):
        for x in range(1, 15):
            d = (x - 7.5) ** 2 + (y - 8.5) ** 2
            if d < 40: t.met(x, y, "rouge", 4 if (x + y) % 4 == 0 else 3 if (x - y) % 5 else 2)
    t.rect(12, 14, 15, 14, "rouge", 3); return t


def sg_veilleuse(f):
    """Une veilleuse en forme de lune."""
    t = f.copie(); sg_ombre(t, 5, 10, 15); t.rect(7, 11, 8, 14, "bois", 5); t.rect(5, 14, 10, 14, "bois", 4)
    for y in range(0, 12):
        for x in range(2, 14):
            if (x - 7.5) ** 2 + (y - 5.5) ** 2 < 32 and (x - 11) ** 2 + (y - 4) ** 2 > 18: t.met(x, y, "flamme", 4 if x < 7 else 3)
    t.met(5, 5, "bois", 1); return t


def sg_contes(f):
    """Une pile de contes, lus cent fois."""
    t = f.copie(); sg_ombre(t, 1, 14, 15)
    for k, (d, c, w) in enumerate(((0, 1, 13), (1, 0, 11), (0, 3, 12), (2, 4, 10), (1, 2, 11))): y = 12 - k * 3; t.rect(1 + d, y, 1 + d + w, y + 2, "livre", c); t.rect(1 + d + w - 1, y, 1 + d + w, y + 2, "creme", 5); t.met(3 + d, y + 1, "or", 4)
    return t


def sg_paravent(f):
    t = f.copie(); sg_ombre(t, 0, 15, 15)
    for x in (0, 5, 10): t.rect(x, 0, x + 5, 14, "bois", 4); t.rect(x + 1, 1, x + 4, 13, "ciel", 3 if x == 5 else 2); t.met(x + 2, 4, "or", 4); t.met(x + 3, 9, "neige", 4)
    return t


def sg_jouets(f):
    t = f.copie(); sg_ombre(t, 1, 14, 15); t.rect(1, 7, 14, 14, "bois", 4); t.rect(1, 7, 14, 7, "bois", 6); t.rect(1, 14, 14, 14, "bois", 2); t.rect(6, 9, 9, 12, "rouge", 3); t.met(7, 10, "or", 4)
    t.rect(2, 3, 5, 6, "cuivre", 2); t.met(2, 2, "cuivre", 2); t.met(5, 2, "cuivre", 2); t.met(3, 4, "noir", 0); t.rect(8, 4, 10, 6, "bleu", 2); t.rect(11, 2, 12, 6, "or", 3); return t


def sg_table(f):
    """Une table de nuit : une tasse qui fume, une bougie."""
    t = f.copie(); sg_ombre(t, 2, 13, 15); t.rect(2, 6, 13, 14, "bois", 4); t.rect(1, 5, 14, 6, "bois", 6); t.rect(3, 9, 12, 9, "bois", 2); t.met(7, 11, "or", 4); t.met(8, 11, "or", 4)
    t.rect(3, 3, 6, 5, "neige", 4); t.met(7, 4, "neige", 3); t.met(4, 1, "neige", 2); t.met(5, 0, "neige", 2); t.rect(10, 2, 11, 5, "creme", 5); t.met(10, 1, "flamme", 3); t.met(10, 0, "flamme", 4); return t


def sg_lit(f):
    """Un lit tout prêt, un coin de drap replié."""
    t = f.copie(); sg_ombre(t, 1, 14, 15); t.rect(1, 0, 14, 14, "bois", 4); t.rect(1, 0, 14, 1, "bois", 6); t.rect(2, 2, 13, 5, "draps", 3); t.rect(3, 2, 12, 4, "neige", 4); t.rect(2, 6, 13, 13, "bleu", 2); t.rect(2, 6, 13, 6, "draps", 3); t.rect(2, 7, 7, 8, "draps", 3)
    for (x, y) in ((5, 11), (10, 9), (11, 12)): t.met(x, y, "or", 4)
    return t


def sg_reveil(f):
    """Un réveil sur son guéridon. Personne ne l'a remonté."""
    t = f.copie(); sg_ombre(t, 4, 11, 15); t.rect(7, 10, 8, 14, "bois", 4); t.rect(4, 14, 11, 14, "bois", 3); t.rect(3, 9, 12, 10, "bois", 6)
    for y in range(1, 9):
        for x in range(3, 13):
            d = (x - 7.5) ** 2 + (y - 5) ** 2
            if d < 18: t.met(x, y, "neige" if d < 10 else "rouge", 4 if d < 10 else 3)
    t.rect(7, 3, 7, 5, "noir", 0); t.met(8, 5, "noir", 0); t.met(9, 5, "noir", 0); t.rect(3, 0, 5, 1, "or", 4); t.rect(10, 0, 12, 1, "or", 4); return t


def sg_maison(f):
    """Une petite maison, coiffée d'un bonnet de nuit."""
    t = f.copie(); sg_ombre(t, 0, 15, 15); t.rect(2, 7, 13, 14, "creme", 5); t.rect(13, 7, 13, 14, "creme", 3)
    for y in range(1, 8): t.rect(max(0, 8 - y - 1), y, min(15, 7 + y + 1), y, "bleu", 2 if y % 3 else 3)
    t.rect(0, 7, 15, 7, "neige", 4); t.rect(12, 1, 14, 2, "bleu", 2); t.rect(14, 2, 15, 4, "neige", 4); t.rect(6, 10, 9, 14, "bois", 4); t.met(9, 12, "or", 4); t.rect(3, 9, 4, 11, "flamme", 3); t.rect(11, 9, 12, 11, "violet", 1); return t


def sg_panneau(f):
    t = f.copie(); sg_ombre(t, 5, 10, 15); t.rect(7, 9, 8, 15, "bois", 4); t.rect(1, 1, 14, 9, "bois", 5); t.rect(2, 2, 13, 8, "creme", 5)
    for y in (3, 5, 7): t.rect(4, y, 11 - (y == 5) * 4, y, "violet", 2)
    t.met(12, 3, "or", 3); return t


SG_DALLE = ("FLEURS", "ARBRE", "OREILLERS", "LAINE", "VEILLEUSE", "CONTES", "PARAVENT", "JOUETS", "TABLE", "LIT", "REVEIL", "VIOLET", "PANNEAU")


def tuiles_songe(tuiles):
    S, P = sg_sol(0), sg_dalle()
    tuiles.update({"SG_SOL_1": S, "SG_SOL_2": sg_sol(1), "SG_CHEMIN": sg_chemin(), "SG_DALLE": P, "SG_VIDE_1": sg_vide(1), "SG_VIDE_2": sg_vide(0), "SG_BORD": sg_bord(), "SG_PONT": sg_pont(), "SG_MAISON": sg_maison(S),
                   "SG_MUR_1": sg_mur(0), "SG_MUR_2": sg_mur(1), "SG_MUR_3": sg_mur(2), "SG_MUR_DESSUS": sg_mur_dessus()})
    for k in range(3): tuiles["SG_COUSSIN_%d" % (k + 1)] = sg_coussin(k); tuiles["SG_RIDEAU_%d" % (k + 1)] = sg_rideau(k, True); tuiles["SG_OUVERT_%d" % (k + 1)] = sg_rideau(k, False)
    F = dict(FLEURS=sg_fleurs, ARBRE=sg_arbre, OREILLERS=sg_oreillers, LAINE=sg_laine, VEILLEUSE=sg_veilleuse, CONTES=sg_contes, PARAVENT=sg_paravent, JOUETS=sg_jouets, TABLE=sg_table, LIT=sg_lit, REVEIL=sg_reveil, PANNEAU=sg_panneau,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in SG_DALLE: tuiles["SG_" + n] = F[n](S); tuiles["SG_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "SG_PONT")


NOMS += ["SG_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON MUR_1 MUR_2 MUR_3 MUR_DESSUS COUSSIN_1 COUSSIN_2 COUSSIN_3 RIDEAU_1 RIDEAU_2 RIDEAU_3 OUVERT_1 OUVERT_2 OUVERT_3").split()]
NOMS += ["SG_" + n for n in SG_DALLE] + ["SG_%s_M" % n for n in SG_DALLE]
NOMS += ["SG_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.58 : l'École de Magie, autrefois (chapitre 5, monde 5) : du bois qui sent la cire, de la craie, et une fin d'été
# ---------------------------------------------------------------------------
def ja_sol(k):
    """La pelouse de l'école, tondue en damier."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "herbe", (3 if k else 2) if (x * 5 + y * 3) % 9 else (4 if k else 3))
    for (x, y) in (((3, 5), (11, 10), (7, 13)) if k else ((5, 3), (12, 7), (2, 12))): t.met(x, y, "herbe", 5); t.met(x, y - 1, "herbe", 4)
    return t


def ja_chemin():
    """Des pavés clairs, usés par les récréations."""
    t = Tuile(); t.rect(0, 0, 15, 15, "gres", 2)
    for j in range(4):
        for i in range(-1, 3): x = i * 8 + (j % 2) * 4; t.rect(max(0, x), j * 4, min(15, x + 6), j * 4 + 2, "gres", 4); t.rect(max(0, x), j * 4, min(15, x + 6), j * 4, "gres", 5) if x + 6 >= 0 else None
    return t


def ja_dalle():
    """Le grand damier de l'école : crème et bleu, ciré tous les samedis."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            a = (x // 8 + y // 8) % 2; t.met(x, y, "ciel" if a else "creme", (2 if a else 5) if (x + y) % 8 else (3 if a else 4))
    for q in (7, 15): t.rect(0, q, 15, q, "creme", 3); t.rect(q, 0, q, 15, "creme", 3)
    return t


def ja_vide(k):
    """Les douves, vertes, avec des nénuphars."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bleu", 1 if (x + y * 5 + k * 3) % 13 else 2)
    if k: t.rect(4, 7, 9, 9, "herbe", 3); t.rect(5, 6, 8, 10, "herbe", 3); t.met(7, 7, "fleur_rose", 2); t.met(8, 7, "neige", 4); t.met(5, 9, "herbe", 1)
    else: t.rect(2, 4, 6, 4, "bleu", 3); t.rect(9, 11, 13, 11, "bleu", 3)
    return t


def ja_bord():
    t = ja_vide(0); t.rect(0, 0, 15, 5, "gres", 3); t.rect(0, 0, 15, 0, "gres", 5); t.rect(0, 5, 15, 5, "gres", 1)
    for x in (3, 9, 14): t.rect(x, 1, x, 4, "gres", 1)
    t.rect(0, 6, 15, 7, "bleu", 0); return t


def ja_pont():
    t = ja_vide(0); t.rect(0, 2, 15, 13, "bois", 4)
    for x in range(0, 16, 4): t.rect(x, 3, x, 12, "bois", 2)
    for y in (2, 13): t.rect(0, y, 15, y, "bois", 6)
    return t


def ja_mur(k):
    """Boiseries et papier vert ; une grande fenêtre ; un portrait qui regarde ailleurs."""
    t = Tuile(); t.rect(0, 0, 15, 9, "herbe", 1)
    for x in range(1, 16, 4): t.rect(x, 1, x, 9, "herbe", 2); t.met(x + 1, 4, "or", 2)
    t.rect(0, 0, 15, 1, "bois", 5); t.rect(0, 0, 15, 0, "bois", 6); t.rect(0, 10, 15, 15, "bois", 3); t.rect(0, 10, 15, 10, "bois", 6); t.rect(0, 15, 15, 15, "bois", 1)
    for x in (1, 9): t.rect(x, 11, x + 5, 14, "bois", 4); t.rect(x, 14, x + 5, 14, "bois", 2)
    if k == 1:
        t.rect(2, 1, 13, 10, "bois", 6); t.rect(3, 2, 12, 9, "ciel", 3); t.rect(3, 6, 12, 9, "ciel", 4); t.rect(7, 2, 8, 9, "bois", 5); t.rect(3, 5, 12, 5, "bois", 5); t.met(4, 3, "neige", 4); t.met(5, 3, "neige", 4)
    if k == 2:
        t.rect(3, 1, 12, 9, "or", 3); t.rect(3, 1, 12, 1, "or", 4); t.rect(4, 2, 11, 8, "violet", 1); t.rect(6, 3, 9, 5, "creme", 4); t.rect(6, 2, 9, 3, "bois", 2); t.met(8, 4, "noir", 0); t.met(6, 4, "noir", 0); t.rect(5, 6, 10, 8, "rouge", 2)
    return t


def ja_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "toit", 1)
    for j in range(4):
        for i in range(4): t.rect(i * 4 + (j % 2) * 2, j * 4 + 3, min(15, i * 4 + 2 + (j % 2) * 2), j * 4 + 3, "toit", 0); t.met(min(15, i * 4 + 1 + (j % 2) * 2), j * 4 + 1, "toit", 2)
    return t


JA_COULEURS = (("rouge", 3, 4), ("or", 3, 4), ("ciel", 2, 3))


def ja_plaque(k):
    """Une dalle qui s'enfonce : tant qu'un ami est dessus, la porte de sa couleur reste ouverte."""
    t = ja_dalle(); c, a, b = JA_COULEURS[k]; t.rect(1, 1, 14, 14, "gres", 1); t.rect(2, 2, 13, 12, c, a); t.rect(2, 2, 13, 2, c, b); t.rect(2, 12, 13, 13, c, a - 1)
    [t.rect(x, 5, x + 1, 9, "creme", 5) for x in (((7,), (5, 9), (4, 7, 10))[k])]; return t


def ja_porte(k, ferme):
    t = ja_dalle(); c, a, b = JA_COULEURS[k]; t.rect(0, 0, 15, 1, "bois", 6)
    if ferme:
        t.rect(0, 2, 15, 15, "bois", 2)
        for x in (1, 8): t.rect(x, 3, x + 6, 13, c, a); t.rect(x, 3, x + 6, 3, c, b); t.rect(x + 1, 5, x + 5, 8, c, a - 1); t.rect(x + 1, 10, x + 5, 12, c, a - 1)
        t.met(6, 9, "or", 4); t.met(9, 9, "or", 4)
    else:
        for x in (0, 13): t.rect(x, 2, x + 2, 15, c, a - 1); t.rect(x + 1, 3, x + 1, 13, c, a)
    return t


def ja_zone(k):
    """Ce qu'un seul des trois peut traverser : les étincelles (Seth), l'interdiction (Angel), le noir (Nox)."""
    t = ja_dalle()
    if k == 0:
        t.rect(0, 0, 15, 15, "fer", 2); t.rect(0, 0, 15, 0, "fer", 3); t.rect(0, 15, 15, 15, "fer", 1)
        for (p) in (((2, 1), (4, 4), (3, 6), (6, 9), (4, 11), (7, 14)), ((12, 1), (9, 4), (12, 7), (9, 10), (13, 14))):
            for (x0, y0), (x1, y1) in zip(p, p[1:]):
                for q in range(5): x, y = round(x0 + (x1 - x0) * q / 4), round(y0 + (y1 - y0) * q / 4); t.met(x, y, "flamme", 4); t.met(min(15, x + 1), y, "or", 3)
    elif k == 1:
        t.rect(0, 0, 15, 15, "rouge", 2)
        for y in range(16):
            for x in range(16):
                if (x + y) % 8 < 3: t.met(x, y, "creme", 5)
        for y in range(3, 13):
            for x in range(3, 13):
                d = (x - 7.5) ** 2 + (y - 7.5) ** 2
                if d < 24: t.met(x, y, "rouge", 3 if d > 13 else 4)
        t.rect(5, 7, 10, 8, "neige", 4)
    else:
        t.rect(0, 0, 15, 15, "violet", 0)
        for (x, y) in ((3, 3), (10, 2), (6, 8), (13, 10), (2, 13), (9, 13)): t.rect(x, y, x + 1, y, "violet", 2); t.met(x, y - 1, "violet", 1)
        t.rect(6, 5, 6, 5, "violet", 5); t.rect(9, 5, 9, 5, "violet", 5)
    return t


def ja_ombre(t, x0, x1, y=15): t.rect(x0, y, x1, y, "herbe", 0)


def ja_fleurs(f):
    """Des feuilles d'automne et des boulettes de papier."""
    t = f.copie()
    for (x, y, c, n) in ((3, 4, "flamme", 2), (11, 6, "cuivre", 2), (6, 12, "neige", 3), (12, 13, "flamme", 1)): t.rect(x, y, x + 1, y + 1, c, n); t.met(x + 2, y, c, max(0, n - 1))
    return t


def ja_arbre(f):
    """Un marronnier : on y grave des initiales."""
    t = f.copie(); ja_ombre(t, 3, 12); t.rect(6, 9, 9, 15, "bois", 3); t.rect(6, 9, 6, 15, "bois", 5); t.met(8, 12, "creme", 5)
    for y in range(0, 11):
        for x in range(0, 16):
            d = ((x - 7.5) / 7.6) ** 2 + ((y - 5) / 5.6) ** 2
            if d < 1: t.met(x, y, "cuivre" if (x * 3 + y * 5) % 7 < 2 else "flamme" if (x + y * 2) % 11 == 0 else "herbe", 3 if y < 4 else 2 if y < 8 else 1)
    return t


def ja_buisson(f):
    t = f.copie(); ja_ombre(t, 1, 14); t.rect(1, 5, 14, 14, "herbe", 2); t.rect(1, 5, 14, 6, "herbe", 4); t.rect(1, 13, 14, 14, "herbe", 1)
    for (x, y) in ((4, 8), (10, 10), (7, 12), (12, 7)): t.met(x, y, "herbe", 4); t.met(x + 1, y + 1, "herbe", 1)
    return t


def ja_malle(f):
    """Un tas de cartables."""
    t = f.copie(); ja_ombre(t, 1, 14); t.rect(1, 8, 9, 14, "cuivre", 2); t.rect(1, 8, 9, 10, "cuivre", 3); t.rect(4, 10, 6, 11, "or", 4); t.rect(7, 3, 14, 9, "bleu", 2); t.rect(7, 3, 14, 5, "bleu", 3); t.rect(10, 5, 11, 6, "or", 4); t.rect(10, 10, 14, 14, "rouge", 2); t.rect(10, 10, 14, 11, "rouge", 3); t.rect(3, 6, 6, 7, "bois", 2); return t


def ja_lampe(f):
    t = f.copie(); ja_ombre(t, 5, 10); t.rect(7, 7, 8, 14, "fer", 1); t.rect(5, 14, 10, 14, "fer", 2); t.rect(5, 1, 10, 7, "fer", 1); t.rect(6, 2, 9, 6, "flamme", 4); t.rect(7, 3, 8, 5, "neige", 4); t.rect(6, 0, 9, 0, "or", 3); return t


def ja_livres(f):
    """Une bibliothèque, un peu trop pleine."""
    t = f.copie(); t.rect(0, 0, 15, 15, "bois", 3); t.rect(0, 0, 15, 0, "bois", 6); r = random.Random(5)
    for y in (2, 9):
        x = 1
        while x < 14: w = r.choice((1, 2, 2)); h = r.randrange(2); t.rect(x, y + h, min(14, x + w - 1), y + 4, "livre", r.randrange(5)); x += w
        t.rect(0, y + 5, 15, y + 5, "bois", 5); t.rect(0, y + 6, 15, y + 6, "bois", 1)
    return t


def ja_armure(f):
    """Une armure de couloir, une plume au casque."""
    t = f.copie(); ja_ombre(t, 3, 12); t.rect(4, 14, 11, 15, "bois", 3); t.rect(5, 5, 10, 10, "fer", 3); t.rect(5, 5, 6, 10, "fer", 4); t.rect(3, 5, 4, 10, "fer", 2); t.rect(11, 5, 12, 10, "fer", 2); t.rect(5, 11, 6, 13, "fer", 2); t.rect(9, 11, 10, 13, "fer", 2)
    t.rect(5, 1, 10, 4, "fer", 3); t.rect(6, 3, 9, 3, "noir", 0); t.rect(7, 0, 9, 0, "rouge", 3); t.met(10, 0, "rouge", 4); t.rect(13, 1, 13, 14, "bois", 4); t.met(13, 0, "fer", 4); return t


def ja_coffre(f):
    """Un bocal, un crâne en plâtre, un globe : le bazar d'une salle de cours."""
    t = f.copie(); ja_ombre(t, 1, 14); t.rect(1, 9, 14, 14, "bois", 4); t.rect(0, 8, 15, 9, "bois", 6); t.rect(2, 11, 13, 11, "bois", 2)
    for y in range(1, 8):
        for x in range(1, 8):
            if (x - 4) ** 2 + (y - 4) ** 2 < 10: t.met(x, y, "bleu" if (x + y * 2) % 5 else "herbe", 3)
    t.rect(4, 7, 4, 8, "or", 3); t.rect(10, 3, 13, 7, "glace", 3); t.rect(10, 5, 13, 7, "herbe", 4); t.rect(10, 2, 13, 2, "bois", 5); return t


def ja_table(f):
    """Un pupitre, un encrier, un devoir pas fini."""
    t = f.copie(); ja_ombre(t, 1, 14); t.rect(1, 5, 14, 10, "bois", 5); t.rect(1, 5, 14, 5, "bois", 6); t.rect(1, 10, 14, 11, "bois", 3); t.rect(2, 12, 3, 14, "bois", 3); t.rect(12, 12, 13, 14, "bois", 3)
    t.rect(4, 6, 8, 9, "neige", 4); t.rect(5, 7, 7, 7, "bleu", 2); t.met(5, 8, "bleu", 2); t.rect(11, 4, 12, 6, "noir", 1); t.met(12, 2, "neige", 4); t.met(12, 3, "neige", 3); return t


def ja_lit(f):
    t = f.copie(); ja_ombre(t, 1, 14); t.rect(1, 0, 14, 14, "bois", 4); t.rect(1, 0, 14, 1, "bois", 6); t.rect(2, 2, 13, 5, "neige", 3); t.rect(3, 2, 12, 4, "neige", 4); t.rect(2, 6, 13, 13, "rouge", 2); t.rect(2, 6, 13, 7, "neige", 3)
    for y in (9, 12): t.rect(2, y, 13, y, "or", 3)
    return t


def ja_tableau(f):
    """Le tableau noir. Il reste toujours un mot mal effacé."""
    t = f.copie(); ja_ombre(t, 1, 14); t.rect(0, 1, 15, 11, "bois", 5); t.rect(1, 2, 14, 10, "herbe", 0); t.rect(2, 4, 8, 4, "neige", 3); t.rect(2, 6, 11, 6, "neige", 2); t.rect(2, 8, 6, 8, "neige", 3); t.met(12, 8, "neige", 2); t.met(13, 7, "neige", 2); t.rect(1, 11, 14, 11, "bois", 6); t.rect(4, 11, 5, 11, "neige", 4)
    for x in (2, 13): t.rect(x, 12, x, 15, "bois", 3)
    return t


def ja_maison(f):
    """Une maison du bourg : colombages et toit pointu."""
    t = f.copie(); ja_ombre(t, 0, 15); t.rect(1, 7, 14, 14, "creme", 5); t.rect(13, 7, 14, 14, "creme", 3)
    for y in range(0, 8): t.rect(max(0, 7 - y), y, min(15, 8 + y), y, "toit", 3 if y % 2 else 2)
    t.rect(1, 7, 14, 7, "bois", 3); t.rect(1, 11, 14, 11, "bois", 3); t.rect(1, 7, 1, 14, "bois", 3); t.rect(14, 7, 14, 14, "bois", 2); t.rect(6, 10, 9, 14, "bois", 4); t.met(9, 12, "or", 4); t.rect(3, 9, 4, 10, "flamme", 3); t.rect(11, 9, 12, 10, "flamme", 3); return t


def ja_panneau(f):
    t = f.copie(); ja_ombre(t, 5, 10); t.rect(7, 9, 8, 15, "bois", 4); t.rect(1, 1, 14, 9, "bois", 5); t.rect(1, 1, 14, 1, "bois", 6); t.rect(2, 2, 13, 8, "creme", 5)
    for y in (3, 5, 7): t.rect(4, y, 11 - (y == 5) * 4, y, "bleu", 1)
    t.met(12, 3, "rouge", 3); return t


def ja_racine(f):
    """Une racine rouge, tiède. Elle bat, tout doucement."""
    t = f.copie()
    for (p, c) in ((((0, 13), (3, 10), (6, 11), (8, 7), (12, 6), (15, 2)), 3), (((3, 10), (2, 5), (5, 1)), 2), (((8, 7), (10, 12), (14, 14)), 3), (((8, 7), (7, 3), (10, 0)), 2)):
        for (x0, y0), (x1, y1) in zip(p, p[1:]):
            for q in range(9): x, y = round(x0 + (x1 - x0) * q / 8), round(y0 + (y1 - y0) * q / 8); t.met(x, min(15, y + 1), "rouge", 0); t.met(min(15, x + 1), y, "rouge", 1); t.met(x, y, "rouge", c)
    t.rect(7, 6, 9, 8, "rouge", 4); t.met(8, 7, "flamme", 4); return t


def ja_veille(f):
    """La lanterne d'une ronde : elle tourne toute seule sur son pied."""
    t = f.copie(); ja_ombre(t, 4, 11); t.rect(6, 10, 9, 14, "cuivre", 2); t.rect(4, 14, 11, 14, "cuivre", 1); t.rect(4, 2, 11, 10, "cuivre", 3); t.rect(5, 4, 10, 8, "flamme", 4); t.rect(7, 5, 8, 7, "noir", 0); t.rect(6, 1, 9, 1, "cuivre", 4); t.met(7, 0, "or", 4); return t


def ja_regard(f):
    t = f.copie()
    for y in range(16):
        for x in range(16):
            if (x + y) % 2 == 0: t.met(x, y, "flamme", 3)
    return t


def ja_pot(f):
    """À l'intérieur : une plante en pot, que quelqu'un arrose trop."""
    t = f.copie(); ja_ombre(t, 4, 11); t.rect(4, 10, 11, 14, "cuivre", 2); t.rect(3, 9, 12, 10, "cuivre", 3); t.rect(10, 11, 11, 14, "cuivre", 1)
    for (x, y, w, h, n) in ((6, 1, 3, 8, 3), (2, 3, 4, 3, 2), (10, 2, 4, 3, 2), (1, 6, 5, 2, 3), (10, 6, 5, 2, 3), (4, 0, 2, 4, 4), (9, 0, 2, 3, 4)): t.rect(x, y, x + w - 1, y + h - 1, "herbe", n)
    for (x, y) in ((7, 3), (3, 4), (12, 3), (3, 7), (12, 7)): t.met(x, y, "herbe", 5)
    return t


def ja_banc(f):
    """À l'intérieur : un banc de bois ciré."""
    t = f.copie(); ja_ombre(t, 0, 15); t.rect(0, 5, 15, 9, "bois", 5); t.rect(0, 5, 15, 5, "bois", 6); t.rect(0, 9, 15, 10, "bois", 3); t.rect(1, 11, 3, 14, "bois", 3); t.rect(12, 11, 14, 14, "bois", 3); t.rect(3, 7, 5, 7, "bois", 4); t.rect(9, 6, 12, 6, "bois", 4); return t


def ja_grille(f):
    """Dehors : un portillon de fer, entrouvert."""
    t = f.copie(); ja_ombre(t, 0, 15)
    for x in (0, 13): t.rect(x, 2, x + 2, 15, "gres", 3); t.rect(x, 2, x, 15, "gres", 4); t.rect(x, 1, x + 2, 1, "gres", 5); t.met(x + 1, 0, "gres", 4)
    for x in (4, 6, 8, 10): t.rect(x, 3, x, 14, "noir", 1); t.met(x, 2, "or", 4)
    for y in (5, 12): t.rect(3, y, 11, y, "noir", 1)
    t.met(10, 9, "or", 4); return t


JA_DALLE = ("FLEURS", "ARBRE", "BUISSON", "MALLE", "LAMPE", "LIVRES", "ARMURE", "COFFRE", "TABLE", "LIT", "TABLEAU", "PANNEAU", "RACINE")


def tuiles_jadis(tuiles):
    S, P = ja_sol(0), ja_dalle()
    tuiles.update({"JA_SOL_1": S, "JA_SOL_2": ja_sol(1), "JA_CHEMIN": ja_chemin(), "JA_DALLE": P, "JA_VIDE_1": ja_vide(1), "JA_VIDE_2": ja_vide(0), "JA_BORD": ja_bord(), "JA_PONT": ja_pont(), "JA_MAISON": ja_maison(S),
                   "JA_MUR_1": ja_mur(0), "JA_MUR_2": ja_mur(1), "JA_MUR_3": ja_mur(2), "JA_MUR_DESSUS": ja_mur_dessus(), "JA_VEILLE": ja_veille(P), "JA_REGARD": ja_regard(P), "JA_VIOLET": sur_sol(tuiles["D_VIOLET"], d_sol(0), P)})
    for k in range(3): tuiles["JA_PLAQUE_%d" % (k + 1)] = ja_plaque(k); tuiles["JA_PORTE_%d" % (k + 1)] = ja_porte(k, True); tuiles["JA_OUVERT_%d" % (k + 1)] = ja_porte(k, False); tuiles["JA_ZONE_%d" % (k + 1)] = ja_zone(k)
    F = dict(FLEURS=ja_fleurs, ARBRE=ja_arbre, BUISSON=ja_buisson, MALLE=ja_malle, LAMPE=ja_lampe, LIVRES=ja_livres, ARMURE=ja_armure, COFFRE=ja_coffre, TABLE=ja_table, LIT=ja_lit, TABLEAU=ja_tableau, PANNEAU=ja_panneau, RACINE=ja_racine)
    for n in JA_DALLE: tuiles["JA_" + n] = F[n](S); tuiles["JA_%s_M" % n] = F[n](P)
    tuiles["JA_ARBRE_M"] = ja_pot(P); tuiles["JA_BUISSON_M"] = ja_banc(P); tuiles["JA_TABLEAU"] = ja_grille(S)
    ponts_derives(tuiles, "JA_PONT")


NOMS += ["JA_" + n for n in ("SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON MUR_1 MUR_2 MUR_3 MUR_DESSUS VEILLE REGARD VIOLET PLAQUE_1 PLAQUE_2 PLAQUE_3 PORTE_1 PORTE_2 PORTE_3 OUVERT_1 OUVERT_2 OUVERT_3 ZONE_1 ZONE_2 ZONE_3").split()]
NOMS += ["JA_" + n for n in JA_DALLE] + ["JA_%s_M" % n for n in JA_DALLE]
NOMS += ["JA_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.59 : la Montagne des Lampes (chapitre 5, monde 6) : de la neige, de l'ardoise, et des milliers de petites lumières
# ---------------------------------------------------------------------------
def mt_sol(k):
    """La neige : lisse, ou avec les pas de quelqu'un."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "neige", 3 if (x * 5 + y * 7) % 13 else 2)
    for (x, y) in ((3, 4), (11, 9), (7, 14)): t.rect(x, y, x + 2, y, "neige", 4)
    if k: [t.rect(x, y, x + 1, y + 2, "neige", 1) for (x, y) in ((4, 2), (9, 6), (5, 10))]
    return t


def mt_chemin():
    """Des planches posées sur la neige, une par veilleur."""
    t = mt_sol(0)
    for y in (0, 4, 8, 12): t.rect(1, y, 14, y + 2, "bois", 4); t.rect(1, y, 14, y, "bois", 5); t.rect(1, y + 3, 14, y + 3, "neige", 1); t.met(3, y + 1, "fer", 2); t.met(12, y + 1, "fer", 2)
    return t


def mt_dalle():
    """De l'ardoise, usée par des bottes."""
    t = Tuile(); t.rect(0, 0, 15, 15, "marbre", 0)
    for (x0, y0, x1, y1, n) in ((0, 0, 9, 6, 1), (11, 0, 15, 6, 0), (0, 8, 4, 14, 0), (6, 8, 15, 14, 1)):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): t.met(x, y, "fer", 4 if (x * 3 + y * 5 + n) % 9 == 0 else 3)
        t.rect(x0, y0, x1, y0, "fer", 4)
    for (a, b, c, d) in ((0, 7, 15, 7), (10, 0, 10, 6), (5, 8, 5, 14), (0, 15, 15, 15)): t.rect(a, b, c, d, "fer", 2)
    return t


def mt_vide(k):
    """La vallée, tout en bas : quelqu'un y a laissé une lumière."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bleu", 0 if (x * 3 + y * 5 + k) % 17 else 1)
    if k: t.rect(7, 7, 8, 8, "flamme", 3); [t.met(x, y, "flamme", 1) for (x, y) in ((6, 7), (9, 8), (7, 6), (8, 9))]
    return t


def mt_bord():
    t = mt_vide(0); t.rect(0, 0, 15, 2, "neige", 3); t.rect(0, 2, 15, 3, "neige", 1); t.rect(0, 4, 15, 9, "fer", 2)
    for x in (2, 7, 11): t.rect(x, 4, x + 1, 9 + x % 3, "fer", 3)
    for x in (4, 9, 13): t.rect(x, 3, x, 5 + x % 4, "glace", 4)
    return t


def mt_pont():
    t = mt_vide(0); t.rect(0, 3, 15, 12, "bois", 3)
    for x in range(0, 16, 4): t.rect(x, 3, x + 2, 12, "bois", 4); t.rect(x, 3, x + 2, 4, "neige", 4)
    for y in (1, 14): t.rect(0, y, 15, y, "gres", 3)
    return t


def mt_mur(k):
    """La paroi : nue ; une niche et sa lampe ; un nom gravé."""
    t = Tuile(); t.rect(0, 0, 15, 15, "fer", 2)
    for (x, y, w) in ((0, 3, 6), (8, 2, 7), (3, 8, 8), (12, 9, 4), (0, 12, 5), (7, 13, 7)): t.rect(x, y, min(15, x + w), y + 1, "fer", 3); t.rect(x, y + 2, min(15, x + w), y + 2, "fer", 1)
    t.rect(0, 0, 15, 1, "neige", 3); [t.met(x, 2, "neige", 2) for x in (1, 4, 5, 10, 14)]; t.rect(0, 15, 15, 15, "fer", 0)
    if k == 1: t.rect(4, 4, 11, 13, "fer", 0); t.rect(5, 3, 10, 3, "fer", 0); t.rect(6, 7, 9, 12, "or", 2); t.rect(7, 8, 8, 11, "flamme", 4); t.rect(6, 6, 9, 6, "or", 3); [t.met(x, y, "flamme", 1) for (x, y) in ((5, 9), (10, 9), (5, 11), (10, 11))]
    if k == 2: t.rect(2, 5, 13, 12, "fer", 4); t.rect(2, 12, 13, 12, "fer", 1); [t.rect(4, y, 4 + w, y, "fer", 1) for (y, w) in ((7, 7), (9, 4))]; t.met(11, 9, "or", 4)
    return t


def mt_mur_dessus():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "fer", 1 if (x * 7 + y * 3) % 11 else 2)
    for (x, y) in ((2, 3), (9, 6), (5, 12), (13, 13)): t.rect(x, y, x + 2, y, "neige", 1)
    return t


def mt_ombre(t, a, b, y=15): t.rect(a, y, b, y, "fer", 2)


def mt_fleurs(f):
    """Des perce-neige."""
    t = f.copie()
    for (x, y) in ((3, 5), (10, 3), (7, 11), (13, 12)): t.rect(x, y + 1, x, y + 3, "herbe", 3); t.rect(x - 1, y, x + 1, y, "neige", 4); t.met(x, y - 1, "ciel", 2)
    return t


def mt_sapin(f):
    t = f.copie(); mt_ombre(t, 3, 12); t.rect(7, 13, 8, 15, "bois", 3)
    for (y0, w, h) in ((0, 3, 4), (4, 5, 4), (8, 7, 5)):
        for j in range(h): a = 1 + (w - 1) * j // (h - 1); t.rect(8 - a, y0 + j, 7 + a, y0 + j, "herbe", 1 if j == h - 1 else 2)
        t.rect(7, y0, 8, y0, "neige", 4); t.rect(8 - w, y0 + h - 1, 9 - w, y0 + h - 1, "neige", 3); t.rect(5 + w, y0 + h - 2, 6 + w, y0 + h - 2, "neige", 4)
    return t


def mt_cairn(f):
    """Un cairn : chacun y pose une pierre en passant."""
    t = f.copie(); mt_ombre(t, 2, 13)
    for (x, y, w, h, n) in ((2, 11, 12, 4, 2), (3, 8, 9, 3, 3), (5, 5, 7, 3, 2), (6, 2, 4, 3, 3), (7, 0, 2, 2, 4)): t.rect(x, y, x + w - 1, y + h - 1, "fer", n); t.rect(x, y, x + w - 1, y, "neige" if y in (0, 11) else "fer", 3)
    return t


def mt_roche(f):
    t = f.copie(); mt_ombre(t, 1, 14)
    for y in range(4, 15):
        for x in range(1, 15):
            if ((x - 7.5) / 7) ** 2 + ((y - 9.5) / 5.6) ** 2 < 1: t.met(x, y, "fer", 4 if y < 7 else 3 if x < 9 else 2)
    t.rect(4, 4, 10, 5, "neige", 4); t.met(3, 5, "neige", 3); t.met(11, 5, "neige", 3); return t


def mt_lampe(f):
    """Une lampe de mineur, plantée au bord du chemin."""
    t = f.copie(); mt_ombre(t, 5, 10); t.rect(7, 9, 8, 14, "bois", 3); t.rect(5, 1, 10, 1, "cuivre", 3); t.rect(5, 2, 10, 8, "cuivre", 1); t.rect(6, 3, 9, 7, "flamme", 3); t.rect(7, 4, 8, 6, "flamme", 4); t.rect(5, 8, 10, 8, "cuivre", 3); t.met(7, 0, "fer", 4); return t


def mt_crochets(f):
    """Un râtelier : chaque crochet a un nom."""
    t = f.copie(); mt_ombre(t, 0, 15); t.rect(0, 2, 15, 4, "bois", 5); t.rect(0, 4, 15, 4, "bois", 3); t.rect(0, 2, 1, 15, "bois", 3); t.rect(14, 2, 15, 15, "bois", 3)
    for x in (3, 7, 11): t.met(x, 5, "fer", 4); t.rect(x - 1, 6, x + 1, 10, "cuivre", 2); t.met(x, 7, "flamme", 4); t.met(x, 8, "flamme", 3); t.rect(x - 1, 3, x + 1, 3, "creme", 5)
    t.rect(2, 13, 13, 13, "bois", 4); return t


def mt_glace(f):
    t = f.copie(); mt_ombre(t, 2, 13)
    for (x, y, w) in ((2, 8, 4), (5, 1, 5), (10, 5, 4)):
        for j in range(y, 15): a = min(w // 2, (j - y) // 2 + 1); t.rect(x + w // 2 - a, j, x + w // 2 + a - 1, j, "glace", 3); t.met(x + w // 2 - a, j, "glace", 4); t.met(x + w // 2 + a - 1, j, "glace", 2)
    return t


def mt_caisse(f):
    t = f.copie(); mt_ombre(t, 1, 14); t.rect(1, 5, 14, 14, "bois", 4); t.rect(1, 5, 14, 6, "bois", 6); t.rect(1, 14, 14, 14, "bois", 2); t.rect(1, 9, 14, 9, "bois", 3); t.rect(6, 7, 9, 12, "cuivre", 2); t.rect(2, 3, 6, 5, "gres", 3); t.rect(8, 2, 12, 5, "cuivre", 1); t.rect(9, 3, 11, 4, "flamme", 3); return t


def mt_table(f):
    """Une table basse, et un bol qui fume."""
    t = f.copie(); mt_ombre(t, 1, 14); t.rect(1, 6, 14, 10, "bois", 5); t.rect(1, 6, 14, 6, "bois", 6); t.rect(1, 10, 14, 11, "bois", 3); t.rect(2, 12, 3, 14, "bois", 3); t.rect(12, 12, 13, 14, "bois", 3); t.rect(4, 5, 9, 7, "rouge", 3); t.rect(5, 5, 8, 5, "flamme", 2); t.met(6, 3, "neige", 4); t.met(7, 1, "neige", 3); t.rect(11, 6, 12, 7, "neige", 4); return t


def mt_lit(f):
    t = f.copie(); mt_ombre(t, 1, 14); t.rect(1, 0, 14, 14, "bois", 4); t.rect(1, 0, 14, 1, "bois", 6); t.rect(2, 2, 13, 5, "neige", 4); t.rect(2, 6, 13, 13, "gres", 2); t.rect(2, 6, 13, 7, "creme", 5); [t.rect(x, 8, x, 13, "gres", 3) for x in (4, 8, 12)]; t.rect(2, 11, 13, 11, "gres", 1); return t


def mt_stele(f):
    """Une pierre levée, avec une lampe à ses pieds."""
    t = f.copie(); mt_ombre(t, 2, 13); t.rect(3, 2, 12, 14, "marbre", 1); t.rect(4, 1, 11, 1, "marbre", 2); t.rect(3, 2, 4, 14, "marbre", 2); t.rect(12, 2, 12, 14, "marbre", 0); [t.rect(6, y, 6 + w, y, "marbre", 0) for (y, w) in ((4, 4), (6, 3), (8, 4))]; t.rect(6, 11, 9, 14, "cuivre", 1); t.rect(7, 12, 8, 13, "flamme", 4); t.rect(4, 1, 8, 1, "neige", 4); return t


def mt_maison(f):
    """Un refuge de rondins, de la neige jusqu'aux gouttières."""
    t = f.copie(); mt_ombre(t, 0, 15); t.rect(1, 7, 14, 14, "bois", 4); [t.rect(1, y, 14, y, "bois", 2) for y in (9, 11, 13)]
    for y in range(0, 8): t.rect(max(0, 7 - y), y, min(15, 8 + y), y, "neige", 4 if y % 3 else 3)
    t.rect(0, 7, 15, 7, "neige", 1); t.rect(6, 10, 9, 14, "gres", 2); t.met(9, 12, "or", 4); t.rect(2, 9, 4, 11, "flamme", 3); t.rect(11, 9, 13, 11, "flamme", 3); return t


def mt_panneau(f):
    t = f.copie(); mt_ombre(t, 5, 10); t.rect(7, 9, 8, 15, "bois", 3); t.rect(1, 2, 14, 9, "bois", 4); t.rect(1, 1, 14, 2, "neige", 4); [t.rect(3, y, 12 - (y == 7) * 4, y, "creme", 5) for y in (4, 6)]; t.rect(3, 8, 8, 8, "creme", 4); return t


def mt_soeur(f, allumee):
    """Une grande lampe de cuivre, sur son socle : elle répond à ses voisines."""
    t = f.copie(); mt_ombre(t, 1, 14); t.rect(3, 12, 12, 14, "fer", 3); t.rect(3, 12, 12, 12, "fer", 4); t.rect(4, 2, 11, 11, "cuivre", 2 if allumee else 1); t.rect(5, 1, 10, 1, "cuivre", 3); t.rect(6, 0, 9, 0, "cuivre", 2); t.rect(4, 11, 11, 11, "cuivre", 3)
    t.rect(5, 3, 10, 10, "flamme" if allumee else "fer", 3 if allumee else 0)
    if allumee: t.rect(6, 5, 9, 10, "flamme", 4); t.rect(7, 3, 8, 5, "flamme", 4); [t.met(x, y, "flamme", 3) for (x, y) in ((2, 4), (13, 4), (1, 8), (14, 8), (2, 11), (13, 11))]
    else: t.rect(6, 9, 9, 10, "fer", 2); t.met(6, 4, "fer", 3); t.met(6, 5, "fer", 3)
    return t


MT_DALLE = ("FLEURS", "SAPIN", "CAIRN", "ROCHE", "LAMPE", "CROCHETS", "GLACE", "CAISSE", "TABLE", "LIT", "STELE", "VIOLET", "PANNEAU", "ETEINTE", "ALLUMEE")


def tuiles_lampes(tuiles):
    S, P = mt_sol(0), mt_dalle()
    tuiles.update({"MT_SOL_1": S, "MT_SOL_2": mt_sol(1), "MT_CHEMIN": mt_chemin(), "MT_DALLE": P, "MT_VIDE_1": mt_vide(1), "MT_VIDE_2": mt_vide(0), "MT_BORD": mt_bord(), "MT_PONT": mt_pont(), "MT_MAISON": mt_maison(S),
                   "MT_MUR_1": mt_mur(0), "MT_MUR_2": mt_mur(1), "MT_MUR_3": mt_mur(2), "MT_MUR_DESSUS": mt_mur_dessus()})
    F = dict(FLEURS=mt_fleurs, SAPIN=mt_sapin, CAIRN=mt_cairn, ROCHE=mt_roche, LAMPE=mt_lampe, CROCHETS=mt_crochets, GLACE=mt_glace, CAISSE=mt_caisse, TABLE=mt_table, LIT=mt_lit, STELE=mt_stele, PANNEAU=mt_panneau,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b), ETEINTE=lambda b: mt_soeur(b, False), ALLUMEE=lambda b: mt_soeur(b, True))
    for n in MT_DALLE: tuiles["MT_" + n] = F[n](S); tuiles["MT_%s_M" % n] = F[n](P)
    tuiles["MT_SAPIN_M"] = mt_glace(P)                                           # dedans, il n'y a pas de sapins
    ponts_derives(tuiles, "MT_PONT")


NOMS += ["MT_" + n for n in "SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON MUR_1 MUR_2 MUR_3 MUR_DESSUS".split()]
NOMS += ["MT_" + n for n in MT_DALLE] + ["MT_%s_M" % n for n in MT_DALLE]
NOMS += ["MT_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.60 : les Terres sans Loi (chapitre 5, monde 7) : de la terre rouge, des planches volées, et un drapeau par personne
# ---------------------------------------------------------------------------
def ts_sol(k):
    """De la terre rouge, craquelée."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "gres", 2 if (x * 7 + y * 5) % 11 else 3)
    for (x, y) in ((2, 5), (10, 3), (6, 12), (13, 10)): t.rect(x, y, x + 1, y, "gres", 4)
    if k: [t.met(x, y, "gres", 1) for (x, y) in ((3, 2), (4, 3), (5, 3), (6, 4), (7, 5), (7, 6), (8, 7), (9, 8), (9, 9), (10, 10), (5, 5), (4, 6), (10, 6), (11, 5), (12, 5))]
    return t


def ts_chemin():
    """Une piste, avec deux ornières."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "gres", 4 if (x * 3 + y * 5) % 7 else 3)
    for x in (3, 11): t.rect(x, 0, x + 1, 15, "gres", 3); [t.met(x, y, "gres", 2) for y in range(1, 16, 4)]
    return t


def ts_dalle():
    """Un plancher fait de vingt planchers."""
    t = Tuile()
    for k, (y, r, n) in enumerate(((0, "creme", 2), (4, "creme", 3), (8, "gres", 3), (12, "creme", 2))):
        t.rect(0, y, 15, y + 3, r, n); t.rect(0, y + 3, 15, y + 3, "creme", 0); X = (5, 11, 3, 8)[k]; t.rect(X, y, X, y + 2, "creme", 0); t.met(X - 2, y + 1, "fer", 1); t.met((X + 2) % 16, y + 1, "fer", 1)
    return t


def ts_vide(k):
    """Des nuages bas, couleur d'orage."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "marbre", 0 if (x + y * 3 + k * 5) % 9 else 1)
    for (x, y, w) in (((1, 4, 8), (8, 11, 6)) if k else ((4, 9, 7),)): t.rect(x, y, x + w, y + 1, "marbre", 2); t.rect(x + 2, y - 1, x + w - 2, y - 1, "marbre", 2)
    return t


def ts_bord():
    t = ts_vide(0); t.rect(0, 0, 15, 6, "gres", 1); t.rect(0, 0, 15, 1, "gres", 3)
    for (x, y) in ((2, 7), (3, 7), (3, 8), (8, 7), (9, 7), (9, 8), (9, 9), (13, 7)): t.met(x, y, "gres", 1)
    for x in (1, 6, 11): t.rect(x, 2, x + 2, 4, "gres", 2)
    return t


def ts_pont():
    t = ts_vide(0); t.rect(0, 3, 15, 12, "bois", 4)
    for x, r, n in ((0, "bois", 5), (4, "cuivre", 2), (8, "bois", 4), (12, "rouge", 2)): t.rect(x, 3, x + 2, 12, r, n); t.rect(x + 3, 3, x + 3, 12, "bois", 1)
    for y in (1, 14): t.rect(0, y, 15, y, "creme", 3)
    return t


def ts_mur(k):
    """Des planches clouées ; une affiche ; une fenêtre barrée."""
    t = Tuile()
    for j, (r, n) in enumerate((("bois", 4), ("bois", 3), ("cuivre", 1), ("bois", 4))): t.rect(0, j * 4, 15, j * 4 + 3, r, n); t.rect(0, j * 4 + 3, 15, j * 4 + 3, "bois", 1); t.met((j * 5 + 2) % 16, j * 4 + 1, "fer", 3); t.met((j * 7 + 9) % 16, j * 4 + 1, "fer", 3)
    t.rect(0, 0, 15, 0, "bois", 6)
    if k == 1: t.rect(3, 2, 12, 12, "creme", 5); t.rect(12, 2, 12, 12, "creme", 3); t.rect(5, 4, 10, 5, "rouge", 3); [t.rect(5, y, 10 - (y == 11) * 3, y, "bois", 2) for y in (7, 9, 11)]; t.met(7, 1, "fer", 4)
    if k == 2:
        t.rect(3, 2, 12, 11, "noir", 1); t.rect(3, 2, 12, 2, "flamme", 1)
        for q in range(10): t.met(3 + q, 3 + q * 8 // 10, "bois", 5); t.met(3 + q, 4 + q * 8 // 10, "bois", 4); t.met(12 - q, 3 + q * 8 // 10, "bois", 5)
    return t


def ts_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "gres", 0)
    for (x, y, w) in ((1, 3, 5), (8, 7, 6), (3, 12, 7)): t.rect(x, y, x + w, y, "gres", 1)
    return t


def ts_rosace():
    """Un carrefour : une dalle ronde, avec une flèche de chaque côté, et rien au milieu."""
    t = ts_dalle()
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if d < 50: t.met(x, y, "creme", 4 if d > 34 else 5)
            if 24 < d < 32: t.met(x, y, "rouge", 3)
    t.rect(6, 6, 9, 9, "rouge", 3); t.rect(7, 7, 8, 8, "creme", 5); return t


def ts_ombre(t, a, b, y=15): t.rect(a, y, b, y, "gres", 0)


def ts_fleurs(f):
    """Des cailloux, un os de poulet, un bouton."""
    t = f.copie(); t.rect(3, 4, 4, 5, "gres", 4); t.met(4, 5, "gres", 1); t.rect(10, 9, 13, 9, "creme", 5); t.met(10, 8, "creme", 5); t.met(13, 10, "creme", 5); t.rect(6, 12, 7, 13, "bleu", 3); t.met(6, 12, "bleu", 4); return t


def ts_arbre(f):
    """Un arbre mort, à qui l'on a noué des rubans."""
    t = f.copie(); ts_ombre(t, 4, 11); t.rect(7, 5, 8, 15, "bois", 2); t.met(6, 15, "bois", 2); t.met(9, 15, "bois", 2)
    for p in (((7, 8), (5, 6), (3, 5), (1, 2)), ((8, 7), (11, 5), (13, 2)), ((7, 5), (6, 2), (7, 0)), ((11, 5), (14, 6))):
        for (a, b), (c, d) in zip(p, p[1:]):
            for q in range(7): t.met(round(a + (c - a) * q / 6), round(b + (d - b) * q / 6), "bois", 2)
    for (x, y, c) in ((3, 6, "rouge"), (12, 6, "ciel"), (6, 3, "or")): t.rect(x, y, x, y + 3, c, 3); t.met(x + 1, y + 1, c, 2)
    return t


def ts_choux(f):
    t = f.copie(); ts_ombre(t, 2, 13)
    for y in range(3, 15):
        for x in range(1, 15):
            d = ((x - 7.5) / 7) ** 2 + ((y - 9) / 6) ** 2
            if d < 1: t.met(x, y, "herbe", 5 if d < .2 else 4 if (x + y) % 4 else 3) if d < .8 else t.met(x, y, "herbe", 2)
    [t.met(x, y, "neige", 4) for (x, y) in ((7, 6), (7, 8), (8, 10), (5, 9), (10, 8), (7, 12))]; return t


def ts_caisse(f):
    t = f.copie(); ts_ombre(t, 1, 14); t.rect(1, 6, 10, 14, "bois", 4); t.rect(1, 6, 10, 6, "bois", 6); t.rect(1, 10, 10, 10, "bois", 2); t.rect(8, 1, 14, 7, "cuivre", 2); t.rect(8, 1, 14, 1, "cuivre", 3); t.rect(11, 8, 14, 14, "bois", 3)
    for q in range(6): t.met(2 + q, 7 + q, "bois", 2)
    t.rect(10, 3, 12, 5, "rouge", 3); return t


def ts_torche(f):
    t = f.copie(); ts_ombre(t, 5, 10); t.rect(7, 8, 8, 14, "bois", 3); t.rect(5, 7, 10, 8, "fer", 2); t.rect(6, 3, 9, 7, "flamme", 2); t.rect(7, 1, 8, 6, "flamme", 3); t.rect(7, 4, 8, 6, "flamme", 4); t.met(6, 2, "flamme", 1); t.met(9, 0, "flamme", 1); return t


def ts_butin(f):
    """Une étagère de choses qui étaient à quelqu'un."""
    t = f.copie(); t.rect(0, 1, 15, 15, "bois", 3); t.rect(0, 1, 15, 1, "bois", 6); t.rect(1, 2, 14, 7, "bois", 1); t.rect(1, 9, 14, 14, "bois", 1); t.rect(0, 8, 15, 8, "bois", 5)
    t.rect(2, 4, 4, 7, "cuivre", 3); t.rect(6, 3, 9, 7, "toit", 3); t.rect(6, 3, 9, 3, "creme", 5); t.rect(11, 5, 13, 7, "or", 3); t.rect(2, 11, 6, 14, "rouge", 2); t.met(4, 10, "or", 4); t.rect(8, 12, 13, 14, "herbe", 4); t.rect(9, 11, 12, 11, "herbe", 5); return t


def ts_drapeau(f):
    t = f.copie(); ts_ombre(t, 2, 6); t.rect(3, 0, 4, 15, "bois", 4); t.met(3, 0, "or", 4); t.rect(5, 1, 14, 8, "toit", 2); [t.met(5 + q, 1 + abs((q % 6) - 3), "toit", 4) for q in range(10)]; t.rect(8, 4, 11, 7, "or", 3); t.rect(9, 5, 10, 6, "rouge", 3); t.rect(5, 8, 12, 8, "toit", 1); return t


def ts_coffre(f):
    t = f.copie(); ts_ombre(t, 1, 14); t.rect(1, 6, 14, 14, "bois", 4); t.rect(1, 4, 14, 7, "bois", 5); t.rect(1, 7, 14, 7, "bois", 1); t.rect(3, 4, 4, 14, "fer", 3); t.rect(11, 4, 12, 14, "fer", 3); t.rect(7, 7, 8, 10, "or", 3); t.rect(5, 3, 10, 4, "or", 4); t.met(6, 2, "or", 4); t.met(9, 2, "or", 3); return t


def ts_table(f):
    """Une partie de cartes. Personne n'est d'accord sur le jeu."""
    t = f.copie(); ts_ombre(t, 1, 14); t.rect(1, 5, 14, 10, "herbe", 1); t.rect(1, 5, 14, 5, "bois", 6); t.rect(1, 10, 14, 11, "bois", 3); t.rect(2, 12, 3, 14, "bois", 3); t.rect(12, 12, 13, 14, "bois", 3)
    for (x, y, c) in ((3, 6, "rouge"), (7, 7, "noir"), (11, 6, "rouge")): t.rect(x, y, x + 2, y + 2, "neige", 4); t.met(x + 1, y + 1, c, 3 if c == "rouge" else 0)
    return t


def ts_hamac(f):
    t = f.copie(); ts_ombre(t, 1, 14); t.rect(1, 1, 2, 15, "bois", 3); t.rect(13, 1, 14, 15, "bois", 3)
    for x in range(3, 13): y = 4 + int(6 * (1 - ((x - 7.5) / 5) ** 2)); t.rect(x, y - 2, x, y + 2, "ciel" if x % 3 else "neige", 2); t.met(x, y + 3, "bleu", 2)
    t.rect(4, 5, 6, 6, "creme", 5); return t


def ts_urne(f):
    """Une urne, avec une fente. La fente est toute neuve."""
    t = f.copie(); ts_ombre(t, 2, 13); t.rect(3, 6, 12, 14, "bois", 5); t.rect(2, 5, 13, 6, "bois", 6); t.rect(12, 7, 12, 14, "bois", 3); t.rect(5, 5, 10, 5, "noir", 0); t.rect(6, 1, 9, 5, "neige", 4); t.rect(7, 2, 8, 2, "bleu", 2); t.rect(5, 9, 10, 11, "creme", 5); t.rect(6, 10, 9, 10, "rouge", 3); return t


def ts_maison(f):
    """Une baraque : trois toits, aucun n'est le sien."""
    t = f.copie(); ts_ombre(t, 0, 15); t.rect(1, 7, 14, 14, "bois", 4); [t.rect(x, 7, x, 14, "bois", 2) for x in (4, 9, 12)]
    t.rect(0, 5, 6, 7, "toit", 3); t.rect(5, 3, 11, 6, "rouge", 2); t.rect(5, 3, 11, 3, "rouge", 4); t.rect(10, 5, 15, 7, "cuivre", 2); t.rect(0, 5, 6, 5, "toit", 4); t.rect(6, 9, 8, 14, "bois", 1); t.met(8, 12, "or", 4); t.rect(2, 9, 3, 11, "flamme", 3); t.rect(11, 9, 13, 11, "flamme", 2); t.rect(13, 0, 13, 5, "bois", 5); t.rect(14, 0, 15, 2, "ciel", 2); return t


def ts_panneau(f):
    """Un panneau. Il a servi plusieurs fois."""
    t = f.copie(); ts_ombre(t, 5, 10); t.rect(7, 9, 8, 15, "bois", 3); t.rect(1, 1, 14, 9, "bois", 5); t.rect(1, 9, 14, 9, "bois", 2); t.rect(3, 3, 12, 7, "creme", 5); t.rect(4, 4, 11, 4, "rouge", 3); t.rect(4, 6, 9, 6, "bois", 2); t.met(2, 2, "fer", 1); t.met(13, 2, "fer", 1); return t


def ts_barricade(f):
    t = f.copie(); ts_ombre(t, 0, 15); t.rect(0, 9, 15, 11, "bois", 4); t.rect(0, 9, 15, 9, "bois", 6)
    for q in range(13): t.rect(1 + q, 14 - q, 2 + q, 14 - q, "bois", 3); t.rect(13 - q, 14 - q, 14 - q, 14 - q, "bois", 5)
    for x in (3, 8, 12): t.met(x, 10, "fer", 4)
    return t


TS_DALLE = ("FLEURS", "ARBRE", "CHOUX", "CAISSE", "TORCHE", "BUTIN", "DRAPEAU", "COFFRE", "TABLE", "HAMAC", "URNE", "VIOLET", "PANNEAU", "BARRICADE")


def tuiles_sansloi(tuiles):
    S, P = ts_sol(0), ts_dalle()
    tuiles.update({"TS_SOL_1": S, "TS_SOL_2": ts_sol(1), "TS_CHEMIN": ts_chemin(), "TS_DALLE": P, "TS_VIDE_1": ts_vide(1), "TS_VIDE_2": ts_vide(0), "TS_BORD": ts_bord(), "TS_PONT": ts_pont(), "TS_MAISON": ts_maison(S), "TS_ROSACE": ts_rosace(),
                   "TS_MUR_1": ts_mur(0), "TS_MUR_2": ts_mur(1), "TS_MUR_3": ts_mur(2), "TS_MUR_DESSUS": ts_mur_dessus()})
    F = dict(FLEURS=ts_fleurs, ARBRE=ts_arbre, CHOUX=ts_choux, CAISSE=ts_caisse, TORCHE=ts_torche, BUTIN=ts_butin, DRAPEAU=ts_drapeau, COFFRE=ts_coffre, TABLE=ts_table, HAMAC=ts_hamac, URNE=ts_urne, PANNEAU=ts_panneau, BARRICADE=ts_barricade,
             VIOLET=lambda b: sur_sol(tuiles["D_VIOLET"], d_sol(0), b))
    for n in TS_DALLE: tuiles["TS_" + n] = F[n](S); tuiles["TS_%s_M" % n] = F[n](P)
    tuiles["TS_ARBRE_M"] = ts_drapeau(P)                                         # dedans : pas d'arbre, un drapeau de plus
    ponts_derives(tuiles, "TS_PONT")


NOMS += ["TS_" + n for n in "SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON ROSACE MUR_1 MUR_2 MUR_3 MUR_DESSUS".split()]
NOMS += ["TS_" + n for n in TS_DALLE] + ["TS_%s_M" % n for n in TS_DALLE]
NOMS += ["TS_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.61 : le Grand Tribunal (chapitre 5, lieu final) : du marbre clair, un tapis bordeaux, et du bois que des milliers de mains ont poli
# ---------------------------------------------------------------------------
def gt_marbre(k, a=4, b=3):
    """Des dalles de marbre ; une veine, de temps en temps."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "marbre", 1 if y == 15 or x == 15 else a if (x // 8 + y // 8) % 2 == 0 else b)
    t.rect(0, 0, 14, 0, "marbre", 5); t.rect(0, 0, 0, 14, "marbre", 5)
    if k: [t.met(x, y, "marbre", 2) for (x, y) in ((3, 13), (4, 12), (5, 11), (6, 11), (7, 10), (8, 9), (8, 8), (9, 7), (10, 6), (11, 6), (12, 5), (13, 4), (7, 11), (8, 12))]
    return t


def gt_tapis():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "rouge", 2 if (x + y) % 4 else 1)
    for (x, y) in ((3, 3), (11, 3), (7, 7), (3, 11), (11, 11)): t.met(x, y, "or", 2); [t.met(x + a, y + b, "rouge", 3) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    return t


def gt_parquet():
    """Un parquet à chevrons, ciré."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            u = (x + y) % 8 if (x // 8) % 2 == 0 else (x - y) % 8; t.met(x, y, "bois", 3 if u == 0 else 5 if u in (1, 2) else 4)
    return t


def gt_vide(k):
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bleu", 0 if (x * 5 + y * 3 + k) % 13 else 1)
    if k: t.met(4, 5, "neige", 3); t.met(11, 11, "or", 3)
    else: t.rect(2, 9, 9, 10, "bleu", 1); t.rect(4, 8, 7, 8, "bleu", 1)
    return t


def gt_bord():
    t = gt_vide(0); t.rect(0, 0, 15, 5, "marbre", 2); t.rect(0, 0, 15, 0, "marbre", 5); t.rect(0, 5, 15, 7, "marbre", 0); [t.rect(x, 1, x, 5, "marbre", 1) for x in (3, 9, 14)]; t.rect(0, 3, 15, 3, "or", 2); return t


def gt_pont():
    t = gt_vide(0); t.rect(0, 3, 15, 12, "marbre", 3); [t.rect(x, 3, x, 12, "marbre", 1) for x in (3, 7, 11, 15)]; t.rect(0, 6, 15, 9, "rouge", 2)
    for y in (2, 13): t.rect(0, y, 15, y, "or", 3)
    return t


def gt_rosace():
    t = gt_parquet()
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if d < 52: t.met(x, y, "or", 2 if d > 38 else 3 if d > 30 else 1)
            if d < 28: t.met(x, y, "rouge", 2 if d > 8 else 3)
    t.rect(7, 4, 8, 11, "or", 4); t.rect(4, 7, 11, 8, "or", 4); return t


def gt_mur(k):
    """Un lambris ; une fenêtre haute ; une balance gravée."""
    t = Tuile(); t.rect(0, 0, 15, 15, "bois", 3); t.rect(0, 0, 15, 1, "or", 3); t.rect(0, 2, 15, 2, "bois", 1); t.rect(0, 13, 15, 15, "bois", 2); t.rect(0, 13, 15, 13, "bois", 5)
    if k == 0:
        for x in (1, 9): t.rect(x, 4, x + 5, 11, "bois", 4); t.rect(x, 4, x + 5, 4, "bois", 5); t.rect(x, 11, x + 5, 11, "bois", 1); t.rect(x + 5, 4, x + 5, 11, "bois", 1)
    if k == 1:
        t.rect(3, 3, 12, 12, "bois", 1); t.rect(4, 4, 11, 12, "flamme", 3); t.rect(4, 4, 11, 5, "flamme", 4); t.rect(7, 3, 8, 12, "bois", 1); t.rect(4, 8, 11, 8, "bois", 1)
    if k == 2:
        t.rect(2, 4, 13, 12, "bois", 1); t.rect(7, 4, 8, 11, "or", 3); t.rect(3, 6, 12, 6, "or", 3); [t.rect(x, 7, x + 3, 9, "or", 2) for x in (2, 10)]; [t.rect(x, 9, x + 3, 9, "or", 4) for x in (2, 10)]; t.rect(5, 11, 10, 11, "or", 3)
    return t


def gt_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "bois", 0)
    for (x, y, w) in ((1, 3, 5), (8, 7, 6), (3, 12, 7)): t.rect(x, y, x + w, y, "bois", 1)
    return t


def gt_noir(k):
    """Du noir, épais comme de la laine."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "violet", 0 if (x * 3 + y * 5 + k * 7) % 9 else 1)
    for (x, y, w) in (((2, 4, 6), (8, 11, 5)) if k else ((1, 9, 7), (9, 3, 5))): t.rect(x, y, x + w, y + 1, "violet", 1); t.met(x + 1, y - 1, "violet", 2)
    return t


def gt_ombre(t, a, b, y=15): t.rect(a, y, b, y, "bois", 0)


def gt_fleurs(f):
    """Une feuille de papier tombée, un trombone."""
    t = f.copie(); t.rect(3, 4, 8, 10, "creme", 5); t.rect(4, 6, 7, 6, "marbre", 0); t.rect(4, 8, 6, 8, "marbre", 0); t.rect(8, 5, 8, 10, "creme", 3); t.rect(11, 11, 13, 11, "fer", 3); t.met(11, 12, "fer", 3); return t


def gt_colonne(f):
    t = f.copie(); gt_ombre(t, 1, 14); t.rect(4, 2, 11, 13, "marbre", 4); t.rect(4, 2, 5, 13, "marbre", 5); t.rect(10, 2, 11, 13, "marbre", 1); [t.rect(x, 3, x, 12, "marbre", 2) for x in (7, 9)]; t.rect(2, 0, 13, 2, "marbre", 5); t.rect(2, 2, 13, 2, "or", 3); t.rect(2, 12, 13, 14, "marbre", 3); t.rect(2, 12, 13, 12, "or", 3); return t


def gt_plante(f):
    t = f.copie(); gt_ombre(t, 4, 11); t.rect(5, 10, 10, 14, "rouge", 3); t.rect(4, 9, 11, 10, "or", 2)
    for (x, y, w) in ((3, 5, 3), (9, 4, 4), (6, 1, 3), (2, 2, 2), (11, 7, 2), (6, 6, 4)): t.rect(x, y, x + w, y + 2, "herbe", 3); t.rect(x, y, x + w - 1, y, "herbe", 5)
    return t


def gt_dossiers(f):
    """Une pile de dossiers. Elle penche depuis des années."""
    t = f.copie(); gt_ombre(t, 2, 13)
    for k, (x, c, n) in enumerate(((2, "rouge", 2), (3, "creme", 3), (1, "bleu", 2), (4, "creme", 4), (3, "herbe", 3), (5, "rouge", 3))): y = 13 - k * 2; t.rect(x, y, x + 9, y + 1, c, n); t.rect(x, y + 1, x + 9, y + 1, "creme", 5); t.rect(x + 9, y, x + 9, y + 1, c, max(0, n - 1))
    return t


def gt_lampe(f):
    t = f.copie(); gt_ombre(t, 4, 11); t.rect(7, 7, 8, 13, "or", 2); t.rect(5, 13, 10, 14, "or", 3); t.rect(3, 3, 12, 6, "herbe", 2); t.rect(4, 2, 11, 3, "herbe", 4); t.rect(4, 7, 11, 7, "flamme", 4); t.rect(3, 8, 12, 8, "flamme", 3); return t


def gt_etagere(f):
    t = f.copie(); t.rect(0, 0, 15, 15, "bois", 2); t.rect(0, 0, 15, 0, "bois", 5)
    for j, y in enumerate((1, 6, 11)):
        t.rect(1, y, 14, y + 3, "bois", 0); t.rect(0, y + 4, 15, y + 4, "bois", 4)
        for q in range(7): c, n = (("rouge", 3), ("creme", 4), ("bleu", 3), ("or", 2), ("herbe", 3), ("creme", 3))[(q * 5 + j * 2) % 6]; t.rect(1 + q * 2, y + (q * 3 + j) % 2, 1 + q * 2, y + 3, c, n)
    return t


def gt_banniere(f):
    t = f.copie(); gt_ombre(t, 6, 9); t.rect(7, 0, 8, 15, "or", 2); t.rect(2, 1, 13, 1, "or", 3); t.rect(3, 2, 12, 10, "bleu", 1); [t.rect(3 + q, 11 + (q if q < 5 else 9 - q) // 2, 3 + q, 12, "bleu", 0) for q in range(10)]; t.rect(7, 3, 8, 8, "or", 4); t.rect(5, 4, 10, 4, "or", 4); t.rect(4, 6, 6, 6, "or", 3); t.rect(9, 6, 11, 6, "or", 3); return t


def gt_brasero(f):
    t = f.copie(); gt_ombre(t, 3, 12); t.rect(4, 9, 11, 11, "or", 2); t.rect(3, 8, 12, 9, "or", 3); t.rect(7, 12, 8, 14, "or", 2); t.rect(5, 14, 10, 14, "or", 2); t.rect(5, 4, 10, 8, "flamme", 2); t.rect(6, 2, 9, 7, "flamme", 3); t.rect(7, 5, 8, 7, "flamme", 4); t.met(5, 2, "flamme", 1); t.met(8, 0, "flamme", 1); return t


def gt_table(f):
    t = f.copie(); gt_ombre(t, 1, 14); t.rect(1, 5, 14, 10, "bois", 4); t.rect(1, 5, 14, 5, "bois", 5); t.rect(1, 10, 14, 11, "bois", 1); t.rect(2, 12, 3, 14, "bois", 2); t.rect(12, 12, 13, 14, "bois", 2); t.rect(3, 6, 7, 9, "creme", 5); t.rect(4, 7, 6, 7, "marbre", 0); t.rect(10, 6, 11, 8, "bleu", 2); t.rect(11, 2, 11, 6, "neige", 4); return t


def gt_banc(f):
    t = f.copie(); gt_ombre(t, 0, 15); t.rect(0, 2, 15, 6, "bois", 3); t.rect(0, 2, 15, 2, "bois", 5); t.rect(0, 7, 15, 10, "rouge", 2); t.rect(0, 7, 15, 7, "rouge", 3); t.rect(0, 11, 15, 12, "bois", 2); [t.rect(x, 12, x + 1, 14, "bois", 1) for x in (1, 13)]; return t


def gt_barre(f):
    """La barre. Elle est très douce, à l'endroit des mains."""
    t = f.copie(); gt_ombre(t, 0, 15); t.rect(0, 5, 15, 8, "bois", 5); t.rect(0, 5, 15, 5, "or", 4); t.rect(4, 5, 11, 6, "creme", 3); t.rect(0, 8, 15, 8, "bois", 1); [t.rect(x, 9, x + 1, 14, "bois", 3) for x in (1, 5, 9, 13)]; t.rect(0, 13, 15, 14, "bois", 2); return t


def gt_violet(f):
    t = f.copie(); gt_ombre(t, 3, 12)
    for y in range(3, 15):
        for x in range(2, 14):
            d = ((x - 7.5) / 6) ** 2 + ((y - 9) / 6) ** 2
            if d < 1: t.met(x, y, "violet", 0 if d < .5 else 1 if (x + y) % 3 else 2)
    for x in (5, 9): t.rect(x, 7, x + 1, 9, "violet", 5)
    return t


def gt_panneau(f):
    t = f.copie(); gt_ombre(t, 4, 11); t.rect(7, 9, 8, 15, "or", 2); t.rect(1, 1, 14, 9, "or", 2); t.rect(2, 2, 13, 8, "creme", 5); t.rect(4, 4, 11, 4, "rouge", 2); t.rect(4, 6, 9, 6, "marbre", 0); return t


def gt_grille(f):
    t = f.copie(); gt_ombre(t, 0, 15); t.rect(0, 2, 15, 3, "or", 2); t.rect(0, 12, 15, 13, "or", 2); [t.rect(x, 0, x, 14, "or", 3) for x in (1, 5, 9, 13)]; [t.met(x, 0, "or", 4) for x in (1, 5, 9, 13)]; [t.rect(x, 7, x + 2, 7, "or", 1) for x in (2, 6, 10)]; return t


def gt_lanterne(f, a):
    t = f.copie(); gt_ombre(t, 4, 11); t.rect(5, 2, 10, 2, "or", 2); t.rect(7, 0, 8, 1, "or", 2); t.rect(4, 12, 11, 13, "or", 2); t.rect(5, 14, 10, 14, "or", 1)
    t.rect(5, 3, 10, 11, "flamme" if a else "noir", 3 if a else 1); t.rect(4, 3, 4, 11, "or", 3); t.rect(11, 3, 11, 11, "or", 1)
    if a: t.rect(6, 5, 9, 10, "flamme", 4); t.rect(7, 6, 8, 9, "neige", 4)
    else: t.rect(6, 4, 6, 6, "fer", 2); t.rect(7, 9, 8, 11, "fer", 1)
    return t


def gt_porte(f):
    """Une petite porte de loge, avec son écriteau."""
    t = f.copie(); t.rect(1, 0, 14, 15, "bois", 1); t.rect(3, 2, 12, 15, "bois", 4); t.rect(3, 2, 12, 2, "bois", 5); t.rect(5, 4, 10, 6, "creme", 5); t.rect(6, 5, 9, 5, "rouge", 2); t.rect(10, 9, 11, 10, "or", 4); t.rect(4, 8, 6, 13, "bois", 3); return t


CHIFFRES_GT = {1: "010110010010111", 2: "110001010100111", 3: "110001010001110", 4: "101101111001001", 5: "111100110001110", 6: "011100111101111", 7: "111001010010010", 8: "111101111101111", 9: "111101111001110"}


def gt_poids(n, cote, scelle):
    """Un poids de pierre et son nombre : bleu, il est pour ; doré, il est contre ; un sceau de plomb, et il ne bouge plus."""
    t = gt_parquet(); R = "bleu" if cote == "pour" else "or"; gt_ombre(t, 1, 14)
    t.rect(1, 4, 14, 14, R, 1); t.rect(2, 3, 13, 13, R, 2 if cote == "pour" else 3); t.rect(2, 3, 13, 3, R, 4); t.rect(6, 0, 9, 3, R, 1); t.rect(7, 1, 8, 2, R, 3)
    if scelle: [t.rect(a, b, a + 1, b + 1, "fer", 3) for a, b in ((1, 3), (13, 3), (1, 13), (13, 13))]; t.rect(2, 13, 13, 14, "fer", 2)
    for k, c in enumerate(CHIFFRES_GT[n]):
        if c == "1": x, y = 5 + (k % 3) * 2, 4 + (k // 3) * 2; t.rect(x, y, x + 1, y + 1, "neige" if cote == "pour" else "bois", 4 if cote == "pour" else 0)
    return t


GT_DALLE = ("FLEURS", "COLONNE", "PLANTE", "DOSSIERS", "LAMPE", "ETAGERE", "BANNIERE", "BRASERO", "TABLE", "BANC", "BARRE", "VIOLET", "PANNEAU", "GRILLE")


def tuiles_tribunal(tuiles):
    S, P = gt_marbre(0), gt_parquet()
    tuiles.update({"GT_SOL_1": S, "GT_SOL_2": gt_marbre(1), "GT_CHEMIN": gt_tapis(), "GT_DALLE": P, "GT_VIDE_1": gt_vide(1), "GT_VIDE_2": gt_vide(0), "GT_BORD": gt_bord(), "GT_PONT": gt_pont(), "GT_MAISON": gt_porte(S), "GT_ROSACE": gt_rosace(),
                   "GT_MUR_1": gt_mur(0), "GT_MUR_2": gt_mur(1), "GT_MUR_3": gt_mur(2), "GT_MUR_DESSUS": gt_mur_dessus(), "GT_NOIR_1": gt_noir(0), "GT_ETEINTE": gt_lanterne(P, 0), "GT_ALLUMEE": gt_lanterne(P, 1)})
    F = dict(FLEURS=gt_fleurs, COLONNE=gt_colonne, PLANTE=gt_plante, DOSSIERS=gt_dossiers, LAMPE=gt_lampe, ETAGERE=gt_etagere, BANNIERE=gt_banniere, BRASERO=gt_brasero, TABLE=gt_table, BANC=gt_banc, BARRE=gt_barre, VIOLET=gt_violet, PANNEAU=gt_panneau, GRILLE=gt_grille)
    for n in GT_DALLE: tuiles["GT_" + n] = F[n](S); tuiles["GT_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "GT_PONT")
    # les salles de pesée ont leur propre banque : trente-six poids, et l'essentiel autour
    for n in ("SOL_1", "CHEMIN", "DALLE", "MUR_1", "MUR_2", "MUR_3", "MUR_DESSUS", "LAMPE_M", "PANNEAU_M", "BANC_M", "COLONNE_M", "PLANTE_M"): tuiles["GP_" + n] = tuiles["GT_" + n].copie()
    for (l, c, s) in (("P", "pour", 0), ("C", "contre", 0), ("S", "pour", 1), ("T", "contre", 1)):
        for n in range(1, 10): tuiles["GP_POIDS_%s%d" % (l, n)] = gt_poids(n, c, s)


NOMS += ["GT_" + n for n in "SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON ROSACE NOIR_1 ETEINTE ALLUMEE MUR_1 MUR_2 MUR_3 MUR_DESSUS".split()]
NOMS += ["GT_" + n for n in GT_DALLE] + ["GT_%s_M" % n for n in GT_DALLE]
NOMS += ["GT_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]
NOMS += ["GP_" + n for n in "SOL_1 CHEMIN DALLE MUR_1 MUR_2 MUR_3 MUR_DESSUS LAMPE_M PANNEAU_M BANC_M COLONNE_M PLANTE_M".split()] + ["GP_POIDS_%s%d" % (l, n) for l in "PCST" for n in range(1, 10)]


# ---------------------------------------------------------------------------
# v0.62 : le Pays des Mille Fêtes (chapitre 6, monde 1) : des pavés roses pleins de confettis, de la toile rayée, et un lac tout noir
# ---------------------------------------------------------------------------
FE_CONF = (("rouge", 3), ("or", 3), ("ciel", 2), ("herbe", 4), ("violet", 5), ("neige", 4))


def fe_sol(k):
    """Des pavés, et ce qu'il reste de la fête d'hier."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            u = (x + (4 if (y // 4) % 2 else 0)) % 8; t.met(x, y, "creme", 1 if u == 7 or y % 4 == 3 else 3 if (x // 8 + y // 4) % 3 else 2)
    for q, (x, y) in enumerate(((2, 1), (9, 5), (5, 10), (13, 13)) if k == 0 else ((1, 6), (6, 2), (12, 3), (4, 13), (10, 9), (14, 6), (8, 14))): c, n = FE_CONF[(q * 2 + k) % 6]; t.rect(x, y, x + 1, y, c, n)
    return t


def fe_chemin():
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "rouge", 3 if (x // 4) % 2 else 2)
    for x in (0, 8): t.rect(x, 0, x, 15, "or", 2)
    return t


def fe_dalle():
    """Un plancher de bal, à damier."""
    t = Tuile()
    for y in range(16):
        for x in range(16): c = (x // 8 + y // 8) % 2; t.met(x, y, "bois", (5 if c else 4) if (y % 8) not in (7,) and (x % 8) not in (7,) else 3)
    return t


def fe_vide(k):
    """Un lac noir, et les lampions dedans, à l'envers."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bleu", 0)
    t.rect(1, 4, 6, 4, "bleu", 1); t.rect(8, 11, 14, 11, "bleu", 1)
    if k: t.rect(10, 3, 11, 4, "flamme", 3); t.rect(10, 6, 11, 6, "flamme", 2); t.rect(9, 8, 11, 8, "flamme", 1); t.rect(3, 11, 4, 11, "rouge", 2); t.met(3, 13, "rouge", 1)
    return t


def fe_bord():
    t = fe_vide(0); t.rect(0, 0, 15, 5, "bois", 3); t.rect(0, 0, 15, 0, "bois", 5); t.rect(0, 5, 15, 6, "bois", 1); [t.rect(x, 1, x, 9, "bois", 2) for x in (2, 13)]
    for q in range(5): c, n = FE_CONF[q]; t.rect(q * 3 + 1, 2, q * 3 + 2, 3, c, n)
    return t


def fe_pont():
    t = fe_vide(0); t.rect(0, 3, 15, 12, "bois", 4); [t.rect(x, 3, x, 12, "bois", 2) for x in (3, 7, 11, 15)]
    for y in (1, 14): t.rect(0, y, 15, y, "creme", 4)
    for q, x in enumerate((1, 5, 9, 13)): c, n = FE_CONF[q]; t.rect(x, 0, x + 1, 2, c, n); t.rect(x, 13, x + 1, 15, c, n)
    return t


def fe_mur(k):
    """De la toile de tente ; une fenêtre ronde ; une affiche."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "rouge" if (x // 4) % 2 else "creme", (3 if (x // 4) % 2 else 5) - (y > 11))
    for q in range(4): c = "or"; t.rect(q * 4, 0, q * 4 + 3, 2, c, 3); t.rect(q * 4 + 1, 3, q * 4 + 2, 4, c, 2)
    t.rect(0, 15, 15, 15, "bois", 1)
    if k == 1:
        for y in range(5, 14):
            for x in range(3, 13):
                d = (x - 7.5) ** 2 + (y - 9) ** 2
                if d < 20: t.met(x, y, "flamme" if d < 12 else "bois", (3 if d > 5 else 4) if d < 12 else 2)
    if k == 2: t.rect(3, 5, 12, 14, "bleu", 1); t.rect(4, 6, 11, 13, "bleu", 3); t.rect(6, 7, 9, 10, "or", 4); t.rect(5, 12, 10, 12, "neige", 4); t.met(5, 8, "or", 3); t.met(10, 8, "or", 3)
    return t


def fe_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "rouge", 0)
    for (x, y, w) in ((1, 3, 5), (8, 7, 6), (3, 12, 7)): t.rect(x, y, x + w, y, "rouge", 1)
    return t


def fe_rosace():
    t = fe_dalle()
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 7.5) ** 2; a = int((math.atan2(y - 7.5, x - 7.5) + math.pi) / (math.pi / 3)) % 6
            if d < 54: t.met(x, y, *(("creme", 5) if d > 40 else FE_CONF[a] if d > 9 else ("creme", 5)))
    return t


def fe_pas(n, allume):
    """Une dalle de danse : une couleur, et une empreinte de pied. Allumée, elle éblouit."""
    R, a, b = (("rouge", 2, 3), ("bleu", 2, 3), ("or", 1, 2), ("herbe", 2, 3))[n - 1]; t = Tuile(); t.rect(0, 0, 15, 15, "bois", 2); t.rect(1, 1, 14, 14, R, b if not allume else 4); t.rect(2, 2, 13, 13, R, a if not allume else b + 1)
    if allume: t.rect(4, 4, 11, 11, "neige", 4); t.rect(3, 6, 12, 9, "neige", 4); t.rect(6, 3, 9, 12, "neige", 4)
    c, n_ = (R, a) if allume else ("creme", 5)
    t.rect(6, 4, 8, 8, c, n_); t.rect(6, 10, 8, 11, c, n_); t.met(9, 5, c, n_); t.met(9, 6, c, n_); return t


def fe_ombre(t, a, b, y=15): t.rect(a, y, b, y, "bois", 1)


def fe_fleurs(f):
    """Un chapeau en papier, un serpentin."""
    t = f.copie(); [t.rect(5 - q // 2, 3 + q, 6 + q // 2, 3 + q, "ciel" if q % 2 else "rouge", 3) for q in range(6)]; t.met(5, 2, "or", 4)
    for q, x in enumerate(range(9, 15)): t.met(x, 11 + (q % 4 in (1, 2)), "or", 3); t.met(x, 12 + (q % 4 in (1, 2)), "violet", 4)
    return t


def fe_arbre(f):
    """Un arbre, avec des lampions à la place des fruits."""
    t = f.copie(); fe_ombre(t, 3, 12); t.rect(7, 9, 8, 14, "bois", 3)
    for y in range(0, 11):
        for x in range(1, 15):
            d = ((x - 7.5) / 7) ** 2 + ((y - 5) / 5.6) ** 2
            if d < 1: t.met(x, y, "herbe", 4 if (x + y * 2) % 5 == 0 else 3 if d < .6 else 2)
    for x, y, c in ((3, 4, "rouge"), (10, 3, "flamme"), (7, 7, "ciel"), (12, 7, "rouge")): t.rect(x, y, x + 1, y + 2, c, 3); t.met(x, y - 1, "bois", 1)
    return t


def fe_ballons(f):
    t = f.copie(); fe_ombre(t, 6, 9)
    for (x, y) in ((4, 9), (11, 8), (8, 6)): [t.met(round(x + (7.5 - x) * q / 6), round(y + (14 - y) * q / 6), "creme", 4) for q in range(7)]
    for x, y, c in ((1, 2, "rouge"), (9, 1, "or"), (5, 0, "bleu")): t.rect(x + 1, y, x + 4, y + 7, c, 3); t.rect(x, y + 1, x + 5, y + 5, c, 3); t.rect(x + 1, y + 1, x + 2, y + 2, "neige", 4); t.rect(x + 4, y + 3, x + 5, y + 5, c, 2)
    return t


def fe_cadeaux(f):
    t = f.copie(); fe_ombre(t, 1, 14); t.rect(1, 7, 9, 14, "bleu", 3); t.rect(4, 7, 5, 14, "or", 3); t.rect(1, 7, 9, 8, "bleu", 4); t.rect(3, 5, 6, 6, "or", 4); t.rect(8, 3, 14, 9, "rouge", 3); t.rect(11, 3, 11, 9, "neige", 4); t.rect(8, 5, 14, 5, "neige", 4); t.rect(10, 1, 12, 2, "neige", 4); t.rect(10, 10, 14, 14, "herbe", 3); t.rect(12, 10, 12, 14, "or", 3); return t


def fe_lampion(f):
    t = f.copie(); fe_ombre(t, 5, 10); t.rect(7, 9, 8, 14, "bois", 3); t.rect(7, 0, 8, 1, "bois", 3); t.rect(4, 2, 11, 9, "flamme", 2); t.rect(3, 3, 12, 8, "flamme", 2); t.rect(5, 3, 10, 8, "flamme", 3); t.rect(6, 4, 9, 7, "flamme", 4); [t.rect(3, y, 12, y, "flamme", 1) for y in (3, 6)]; t.rect(5, 1, 10, 1, "or", 2); t.rect(5, 10, 10, 10, "or", 2); return t


def fe_etal(f):
    t = f.copie(); fe_ombre(t, 0, 15); [t.rect(x, 0, x + 3, 5, "rouge" if (x // 4) % 2 else "neige", 3) for x in (0, 4, 8, 12)]; [t.rect(x + 1, 6, x + 2, 6, "rouge" if (x // 4) % 2 else "neige", 3) for x in (0, 4, 8, 12)]
    t.rect(1, 7, 1, 14, "bois", 3); t.rect(14, 7, 14, 14, "bois", 3); t.rect(0, 10, 15, 14, "bois", 4); t.rect(0, 10, 15, 10, "bois", 5); t.rect(3, 8, 5, 9, "or", 3); t.rect(7, 7, 8, 9, "herbe", 4); t.rect(10, 8, 12, 9, "rouge", 4); return t


def fe_fanion(f):
    t = f.copie(); fe_ombre(t, 1, 3); fe_ombre(t, 12, 14); t.rect(1, 0, 2, 14, "bois", 4); t.rect(13, 0, 14, 14, "bois", 4)
    for q in range(4): c, n = FE_CONF[q]; x = 2 + q * 3; y = 2 + (q in (1, 2)); t.rect(x, y, x + 2, y + 1, c, n); t.met(x + 1, y + 2, c, n); t.met(x + 1, y + 3, c, n)
    t.rect(2, 1, 13, 1, "creme", 4); return t


def fe_torche(f):
    t = f.copie(); fe_ombre(t, 3, 12); t.rect(6, 7, 9, 14, "bois", 3); t.rect(6, 7, 6, 14, "bois", 5); t.rect(4, 6, 11, 8, "or", 3); t.rect(5, 2, 10, 6, "flamme", 2); t.rect(6, 1, 9, 5, "flamme", 3); t.rect(7, 3, 8, 5, "flamme", 4); t.met(7, 0, "flamme", 2); t.met(10, 1, "flamme", 1); return t


def fe_table(f):
    """Une table de fête : une nappe, un gâteau, trois verres."""
    t = f.copie(); fe_ombre(t, 0, 15); t.rect(0, 6, 15, 12, "neige", 4); t.rect(0, 11, 15, 13, "neige", 2); [t.rect(x, 12, x + 1, 13, "rouge", 3) for x in (1, 5, 9, 13)]; t.rect(5, 3, 10, 7, "rouge", 4); t.rect(5, 3, 10, 3, "creme", 5); t.rect(5, 5, 10, 5, "creme", 5); t.rect(7, 1, 7, 2, "creme", 5); t.met(7, 0, "flamme", 4); t.rect(2, 7, 3, 9, "ciel", 2); t.rect(12, 7, 13, 9, "or", 3); return t


def fe_banc(f):
    t = f.copie(); fe_ombre(t, 1, 14); t.rect(1, 4, 14, 6, "ciel", 2); t.rect(1, 4, 14, 4, "neige", 4); t.rect(1, 8, 14, 10, "ciel", 2); t.rect(1, 10, 14, 11, "bleu", 2); [t.rect(x, 5, x + 1, 14, "bois", 3) for x in (2, 12)]; return t


def fe_portes(f):
    """Un pan du Calendrier : neuf petites portes, et un jour derrière chacune."""
    t = f.copie(); t.rect(0, 0, 15, 15, "bois", 2); t.rect(0, 0, 15, 0, "or", 3)
    for q in range(9): c, n = FE_CONF[(q * 4) % 6]; x, y = 1 + (q % 3) * 5, 2 + (q // 3) * 5; t.rect(x, y, x + 3, y + 3, c, n); t.rect(x, y + 3, x + 3, y + 3, "bois", 1); t.met(x + 3, y + 2, "or", 4)
    return t


def fe_blanc(f):
    """Un trou. Ce n'est pas du noir : il n'y a rien."""
    t = f.copie()
    for y in range(1, 16):
        for x in range(0, 16):
            d = ((x - 7.5) / 7.4) ** 2 + ((y - 8) / 7) ** 2 + (.12 if (x * 5 + y * 3) % 7 == 0 else 0)
            if d < 1: t.met(x, y, "marbre", 5 if d < .55 else 4 if d < .8 else 3)
    return t


def fe_panneau(f):
    t = f.copie(); fe_ombre(t, 5, 10); t.rect(7, 9, 8, 15, "bois", 3); t.rect(1, 1, 14, 9, "or", 3); t.rect(2, 2, 13, 8, "creme", 5); t.rect(4, 4, 11, 4, "rouge", 3); t.rect(4, 6, 9, 6, "bleu", 2); [t.met(x, 1, *FE_CONF[q]) for q, x in enumerate((2, 5, 8, 11))]; return t


def fe_manege(f):
    """Un cheval de bois, sur sa barre torsadée."""
    t = f.copie(); fe_ombre(t, 2, 13); [t.met(7 + (y // 2) % 2, y, "or", 4) for y in range(0, 15)]; [t.met(8 - (y // 2) % 2, y, "or", 2) for y in range(0, 15)]
    t.rect(3, 6, 12, 9, "neige", 4); t.rect(11, 3, 13, 7, "neige", 4); t.rect(13, 4, 14, 6, "neige", 3); t.rect(10, 2, 11, 5, "rouge", 3); t.met(12, 4, "bois", 0); t.rect(6, 5, 9, 7, "ciel", 2); [t.rect(x, 10, x, 13, "neige", 3) for x in (4, 6, 10, 12)]; t.rect(1, 6, 2, 10, "rouge", 3); t.rect(2, 14, 13, 14, "or", 2); return t


def fe_maison(f):
    t = f.copie(); fe_ombre(t, 0, 15); [t.rect(x, 6, x + 3, 14, "rouge" if (x // 4) % 2 else "creme", 3 if (x // 4) % 2 else 5) for x in (0, 4, 8, 12)]
    for q in range(6): t.rect(7 - q - 1, q, 8 + q + 1, q, "bleu", 3 if q % 2 else 2)
    t.rect(0, 6, 15, 6, "or", 3); t.rect(6, 9, 9, 14, "bois", 1); t.rect(7, 10, 8, 14, "flamme", 2); t.rect(7, 0, 8, 0, "or", 4); return t


FE_DALLE = ("FLEURS", "ARBRE", "BALLONS", "CADEAUX", "LAMPION", "ETAL", "FANION", "TORCHE", "TABLE", "BANC", "PORTES", "BLANC", "PANNEAU", "MANEGE")


def tuiles_fete(tuiles):
    S, P = fe_sol(0), fe_dalle()
    tuiles.update({"FE_SOL_1": S, "FE_SOL_2": fe_sol(1), "FE_CHEMIN": fe_chemin(), "FE_DALLE": P, "FE_VIDE_1": fe_vide(1), "FE_VIDE_2": fe_vide(0), "FE_BORD": fe_bord(), "FE_PONT": fe_pont(), "FE_MAISON": fe_maison(S), "FE_ROSACE": fe_rosace(),
                   "FE_MUR_1": fe_mur(0), "FE_MUR_2": fe_mur(1), "FE_MUR_3": fe_mur(2), "FE_MUR_DESSUS": fe_mur_dessus(), "FE_ETEINTE": gt_lanterne(S, 0), "FE_ALLUMEE": gt_lanterne(S, 1)})
    for n in range(1, 5): tuiles["FE_PAS_E%d" % n] = fe_pas(n, 0); tuiles["FE_PAS_A%d" % n] = fe_pas(n, 1)
    F = dict(FLEURS=fe_fleurs, ARBRE=fe_arbre, BALLONS=fe_ballons, CADEAUX=fe_cadeaux, LAMPION=fe_lampion, ETAL=fe_etal, FANION=fe_fanion, TORCHE=fe_torche, TABLE=fe_table, BANC=fe_banc, PORTES=fe_portes, BLANC=fe_blanc, PANNEAU=fe_panneau, MANEGE=fe_manege)
    for n in FE_DALLE: tuiles["FE_" + n] = F[n](S); tuiles["FE_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "FE_PONT")


NOMS += ["FE_" + n for n in "SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD MAISON ROSACE ETEINTE ALLUMEE MUR_1 MUR_2 MUR_3 MUR_DESSUS PAS_E1 PAS_E2 PAS_E3 PAS_E4 PAS_A1 PAS_A2 PAS_A3 PAS_A4".split()]
NOMS += ["FE_" + n for n in FE_DALLE] + ["FE_%s_M" % n for n in FE_DALLE]
NOMS += ["FE_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.63 : le Paquebot des Nuages (chapitre 6, monde 2) : du teck, du cuivre, une coque bleu nuit, et des nuages dessous
# ---------------------------------------------------------------------------
def pb_sol(k):
    """Le pont de teck : de longues lattes, et le joint noir entre elles."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "creme", 0 if y % 4 == 3 else 2 if (y // 4 + k) % 3 else 3)
    for y in range(4): t.rect((y * 7 + k * 5) % 16, y * 4, (y * 7 + k * 5) % 16, y * 4 + 2, "creme", 1)
    if k: t.met(3, 1, "or", 2); t.met(12, 9, "or", 2)
    return t


def pb_chemin():
    """Le tapis bleu de la compagnie, bordé d'or."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "bleu", 2 if (x + y) % 8 and (x - y) % 8 else 3)
    return t


def pb_dalle():
    """L'intérieur : un parquet en point de Hongrie."""
    t = Tuile()
    for y in range(16):
        for x in range(16):
            u = (y + (x % 8 if (x // 8) % 2 == 0 else 7 - x % 8)) % 6; t.met(x, y, "bois", 3 if u == 0 or x % 8 == 0 else 5 if u < 3 else 4)
    return t


def pb_vide(k):
    """La mer de nuages."""
    t = Tuile(); t.rect(0, 0, 15, 15, "ciel", 3)
    for y in range(16):
        for x in range(16):
            v = math.sin(x * .393) * 2.2 + math.sin(x * .785 + 1) * 1.1
            if 5 < y - v < 12: t.met(x, y, "ciel", 4)
            if 7 < y - v < 9.5: t.met(x, y, "neige", 3)
    if k:
        for (a, b, r) in ((4, 5, 3.4), (8, 4, 4.2), (12, 6, 3)):
            for y in range(16):
                for x in range(16):
                    d = ((x - a) ** 2 + ((y - b) * 1.3) ** 2) ** .5
                    if d < r: t.met(x, y, "neige", 4 if y <= b else 3)
    return t


def pb_bord():
    """Le flanc du bateau, avec ses hublots."""
    t = pb_vide(0); t.rect(0, 0, 15, 1, "neige", 4); t.rect(0, 2, 15, 2, "or", 2); t.rect(0, 3, 15, 13, "bleu", 1); t.rect(0, 3, 15, 4, "bleu", 2); t.rect(0, 12, 15, 13, "rouge", 2); t.rect(0, 14, 15, 14, "neige", 3)
    for x in (2, 10): t.rect(x + 1, 6, x + 2, 10, "or", 2); t.rect(x, 7, x + 3, 9, "or", 2); t.rect(x + 1, 7, x + 2, 9, "flamme", 3)
    return t


def pb_pont():
    """Une passerelle : deux filins blancs."""
    t = pb_vide(0); t.rect(0, 3, 15, 12, "bois", 4); [t.rect(x, 3, x, 12, "bois", 2) for x in (3, 7, 11, 15)]
    for y in (1, 14): t.rect(0, y, 15, y, "neige", 4)
    [t.rect(x, 0, x, 3, "or", 3) or t.rect(x, 12, x, 15, "or", 3) for x in (1, 9)]; return t


def pb_mur(k):
    """Une cloison blanche, une plinthe d'acajou ; un hublot ; une bouée au mur."""
    t = Tuile(); t.rect(0, 0, 15, 10, "neige", 4); t.rect(0, 0, 15, 1, "or", 2); t.rect(0, 2, 15, 2, "neige", 2); t.rect(0, 10, 15, 10, "or", 2); t.rect(0, 11, 15, 15, "bois", 3); t.rect(0, 15, 15, 15, "bois", 1); [t.rect(x, 12, x, 14, "bois", 2) for x in (0, 8)]; [t.met(x, 3, "neige", 2) for x in (1, 14)]
    if k:
        for y in range(2, 11):
            for x in range(3, 13):
                d = (x - 7.5) ** 2 + (y - 6) ** 2
                if d < 18:
                    if k == 1: t.met(x, y, "or" if d > 9 else "ciel", (3 if y < 6 else 1) if d > 9 else 4 if y > 6 else 3)
                    elif d > 4: t.met(x, y, "rouge" if (x > 7) == (y > 6) else "neige", 3)
    return t


def pb_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "bleu", 0)
    for (x, y, w) in ((1, 3, 5), (8, 7, 6), (3, 12, 7)): t.rect(x, y, x + w, y, "bleu", 1)
    return t


def pb_ombre(t, a, b, y=15): t.rect(a, y, b, y, "bois", 1)


def pb_fleurs(f):
    """Un cordage, bien lové."""
    t = f.copie()
    for y in range(16):
        for x in range(16):
            d = (((x - 7.5) / 1.25) ** 2 + (y - 9) ** 2) ** .5
            if d < 5.2: t.met(x, y, "creme", 1 if int(d * 1.2) % 2 else 4)
    t.rect(12, 11, 15, 11, "creme", 4); return t


def pb_palmier(f):
    t = f.copie(); pb_ombre(t, 3, 12); t.rect(4, 11, 11, 15, "or", 2); t.rect(4, 11, 11, 11, "or", 4); t.rect(7, 5, 8, 11, "bois", 3)
    for s in (-1, 1):
        for q, (dy, l) in enumerate(((0, 7), (-3, 6), (3, 5))): [t.met(round(7.5 + s * u), round(5 + dy + u * u * .09), "herbe", 4 if q == 1 else 3) or t.met(round(7.5 + s * u), round(6 + dy + u * u * .09), "herbe", 2) for u in range(l + 1)]
    return t


def pb_bouee(f):
    """Une bouée, sur son pied."""
    t = f.copie(); pb_ombre(t, 5, 10); t.rect(7, 11, 8, 15, "bois", 3)
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 6) ** 2
            if 8 < d < 38: t.met(x, y, "rouge" if abs(x - 7.5) > abs(y - 6) else "neige", 3 if y > 6 else 4)
    return t


def pb_valises(f):
    t = f.copie(); pb_ombre(t, 0, 15); t.rect(1, 9, 14, 15, "bois", 3); t.rect(1, 9, 14, 9, "bois", 5); [t.rect(x, 9, x + 1, 15, "or", 3) for x in (3, 11)]; t.rect(3, 3, 11, 8, "bleu", 3); t.rect(3, 3, 11, 3, "bleu", 4); t.rect(6, 1, 8, 2, "bois", 2); t.rect(5, 5, 6, 6, "rouge", 4); t.rect(12, 5, 15, 8, "rouge", 3); t.rect(6, 12, 8, 13, "ciel", 3); return t


def pb_lampe(f):
    """Une lampe de pont, en cuivre."""
    t = f.copie(); pb_ombre(t, 5, 10); t.rect(7, 8, 8, 15, "or", 2); t.rect(5, 14, 10, 15, "or", 2); t.rect(4, 1, 11, 7, "or", 3); t.rect(5, 2, 10, 6, "flamme", 3); t.rect(6, 3, 9, 5, "flamme", 4); t.rect(6, 0, 9, 0, "or", 4); t.rect(4, 7, 11, 7, "or", 1); return t


def pb_pavois(f):
    """Le grand pavois : des drapeaux qui disent quelque chose, à qui sait lire."""
    t = f.copie(); pb_ombre(t, 1, 3); pb_ombre(t, 12, 14); t.rect(1, 0, 2, 15, "neige", 3); t.rect(13, 0, 14, 15, "neige", 3); t.rect(2, 1, 13, 1, "bois", 2)
    for q, (a, n, b, m) in enumerate((("rouge", 3, "neige", 4), ("bleu", 3, "or", 4), ("or", 3, "rouge", 3))): x = 3 + q * 4; t.rect(x, 2, x + 2, 6, a, n); t.rect(x + 1, 3, x + 1, 5, b, m)
    return t


def pb_fourneau(f):
    t = f.copie(); pb_ombre(t, 0, 15); t.rect(1, 4, 14, 15, "bleu", 1); t.rect(0, 3, 15, 5, "or", 2); t.rect(3, 8, 12, 13, "bois", 0); t.rect(4, 9, 11, 13, "flamme", 1); t.rect(5, 10, 10, 13, "flamme", 2); t.rect(7, 11, 8, 13, "flamme", 4); t.rect(3, 0, 7, 3, "neige", 3); t.rect(10, 0, 12, 3, "bois", 3); t.met(5, 7, "or", 4); t.met(10, 7, "or", 4); return t


def pb_table(f):
    """Une petite table ronde, une nappe blanche, un croissant."""
    t = f.copie(); pb_ombre(t, 2, 13); t.rect(7, 11, 8, 15, "bois", 3)
    for y in range(3, 13):
        for x in range(1, 15):
            if ((x - 7.5) / 7) ** 2 + ((y - 7.5) / 4.6) ** 2 < 1: t.met(x, y, "neige", 4 if y < 10 else 2)
    t.rect(4, 6, 8, 7, "or", 3); t.met(3, 8, "or", 2); t.met(9, 8, "or", 2); t.rect(10, 4, 11, 7, "ciel", 2); t.rect(6, 4, 6, 5, "rouge", 4); return t


def pb_transat(f):
    """Une chaise longue."""
    t = f.copie(); pb_ombre(t, 2, 14)
    for q in range(11): t.rect(3, 2 + q, 12, 2 + q, "bleu" if (q // 2) % 2 else "neige", 3 if (q // 2) % 2 else 4)
    t.rect(2, 1, 2, 14, "bois", 4); t.rect(13, 1, 13, 14, "bois", 4); t.rect(2, 13, 13, 13, "bois", 3); t.rect(4, 2, 11, 3, "or", 4); return t


def pb_panneau(f):
    t = f.copie(); pb_ombre(t, 5, 10); t.rect(7, 9, 8, 15, "or", 1); t.rect(1, 1, 14, 9, "or", 2); t.rect(2, 2, 13, 8, "bleu", 1); t.rect(4, 4, 11, 4, "neige", 4); t.rect(4, 6, 9, 6, "or", 4); return t


def pb_chaloupe(f):
    """Une chaloupe, sous sa bâche."""
    t = f.copie(); pb_ombre(t, 1, 14)
    for y in range(3, 14):
        for x in range(16):
            if abs(x - 7.5) < 7.6 - max(0, y - 8) * .7: t.met(x, y, "neige", 4 if y < 10 else 3)
    t.rect(0, 3, 15, 4, "bois", 4); t.rect(2, 1, 13, 2, "rouge", 3); t.rect(5, 0, 10, 0, "rouge", 3); t.rect(1, 8, 14, 8, "rouge", 3); return t


def pb_couchette(f):
    """Un lit fait au carré."""
    t = f.copie(); t.rect(1, 0, 14, 15, "bois", 2); t.rect(2, 1, 13, 14, "neige", 4); t.rect(3, 1, 12, 4, "neige", 2); t.rect(4, 2, 11, 3, "neige", 4); t.rect(2, 6, 13, 14, "bleu", 3); t.rect(2, 6, 13, 7, "neige", 3); t.rect(6, 10, 9, 11, "or", 3); return t


def pb_comptoir(f):
    t = f.copie(); t.rect(0, 5, 15, 15, "bois", 3); t.rect(0, 4, 15, 6, "bois", 5); t.rect(0, 15, 15, 15, "bois", 1); t.rect(0, 12, 15, 12, "or", 2); [t.rect(x, 7, x, 11, "bois", 2) for x in (4, 11)]; t.rect(2, 1, 3, 4, "herbe", 3); t.rect(7, 2, 8, 4, "ciel", 4); t.rect(12, 0, 13, 4, "rouge", 3); return t


def pb_armoire(f):
    """Des livres, des casiers, des portes : ce qui se range."""
    t = f.copie(); t.rect(0, 0, 15, 15, "bois", 2); t.rect(0, 0, 15, 0, "bois", 5)
    for r in range(3):
        for q in range(7): c = ("rouge", "bleu", "or", "herbe", "neige")[(q * 3 + r * 2) % 5]; t.rect(1 + q * 2, 2 + r * 5 + (q * r) % 2, 2 + q * 2, 5 + r * 5, c, 2 + q % 2)
        t.rect(1, 6 + r * 5 if r < 2 else 15, 14, 6 + r * 5 if r < 2 else 15, "bois", 4)
    return t


def pb_machine(f):
    """Une roue dentée et un cadran."""
    t = f.copie(); t.rect(0, 0, 15, 15, "bleu", 0)
    for y in range(16):
        for x in range(16):
            dx, dy = x - 6.5, y - 8.5; d = (dx * dx + dy * dy) ** .5; a = math.atan2(dy, dx)
            if d < 5 or (d < 6.8 and math.cos(a * 8) > .1): t.met(x, y, "or", 1 if d > 5 else 3 if d > 3 else 2 if d > 1.5 else 0)
    t.rect(11, 1, 15, 5, "neige", 4); t.rect(13, 2, 13, 3, "rouge", 3); t.rect(14, 6, 15, 15, "or", 2); return t


def pb_fosse(k):
    """Le fond de cale ; une croix ; une caisse ; une caisse à sa place."""
    t = Tuile(); t.rect(0, 0, 15, 15, "bleu", 0); [t.rect(x, 0, x, 15, "bleu", 1) for x in (0, 8)]; t.rect(0, 0, 15, 0, "bleu", 1)
    if k == 1: [t.rect(3 + q, 3 + q, 4 + q, 3 + q, "rouge", 4) or t.rect(11 - q, 3 + q, 12 - q, 3 + q, "rouge", 4) for q in range(10)]
    if k > 1:
        t.rect(1, 1, 14, 14, "bois", 4 if k == 2 else 3); t.rect(1, 1, 14, 2, "bois", 5); t.rect(1, 13, 14, 14, "bois", 2); t.rect(1, 1, 2, 14, "bois", 5 if k == 2 else 4); t.rect(13, 1, 14, 14, "bois", 2); [t.rect(3, y, 12, y, "bois", 3 if k == 2 else 2) for y in (5, 9)]
        t.rect(5, 6, 10, 9, "rouge" if k == 2 else "herbe", 3 if k == 2 else 4)
        if k == 3: t.rect(0, 0, 15, 0, "herbe", 4); t.rect(0, 15, 15, 15, "herbe", 4); t.rect(0, 0, 0, 15, "herbe", 4); t.rect(15, 0, 15, 15, "herbe", 4)
    return t


def pb_pilier():
    t = Tuile(); t.rect(0, 0, 15, 15, "marbre", 1); t.rect(0, 0, 15, 1, "marbre", 3); t.rect(0, 14, 15, 15, "bleu", 0); [t.rect(x, y, x + 1, y + 1, "marbre", 3) for x in (2, 12) for y in (3, 11)]; t.rect(5, 5, 10, 10, "marbre", 2); return t


def pb_levier(d):
    """Un levier, et la flèche qui dit de quel côté on va pencher."""
    t = pb_dalle(); t.rect(1, 0, 14, 15, "or", 1); t.rect(2, 1, 13, 14, "bleu", 1); t.rect(2, 1, 13, 1, "or", 3)
    for q in range(6):
        for u in range(-q if q < 4 else -1, (q if q < 4 else 1) + 1):
            a, b = u, q * 1.6 - 4
            for e in (0, .8): x, y = {"H": (a, b + e), "B": (a, -b - e), "G": (b + e, a), "D": (-b - e, a)}[d]; t.met(int(8 + x), int(8 + y), "flamme", 4)
    return t


def pb_cloche():
    t = pb_dalle(); t.rect(2, 14, 13, 15, "bois", 2); t.rect(7, 0, 8, 2, "bois", 3)
    for y in range(2, 12): w = 2 + (y - 2) * .45; t.rect(round(7.5 - w), y, round(7.5 + w), y, "or", 4 if y < 5 else 3)
    t.rect(2, 11, 13, 12, "or", 2); t.rect(7, 13, 8, 13, "or", 4); t.rect(5, 5, 5, 10, "neige", 4); return t


PB_DEUX = ("FLEURS", "PALMIER", "BOUEE", "VALISES", "LAMPE", "PAVOIS", "FOURNEAU", "TABLE", "TRANSAT", "BLANC", "PANNEAU")
PB_DEDANS = ("COUCHETTE", "COMPTOIR", "ARMOIRE", "MACHINE")
PB_ROULIS = ("FOSSE", "CROIX", "CAISSE", "CAISSE_OK", "PILIER", "LEV_H", "LEV_B", "LEV_G", "LEV_D", "CLOCHE")


def tuiles_paquebot(tuiles):
    S, P = pb_sol(0), pb_dalle()
    tuiles.update({"PB_SOL_1": S, "PB_SOL_2": pb_sol(1), "PB_CHEMIN": pb_chemin(), "PB_DALLE": P, "PB_VIDE_1": pb_vide(1), "PB_VIDE_2": pb_vide(0), "PB_BORD": pb_bord(), "PB_PONT": pb_pont(), "PB_CHALOUPE": pb_chaloupe(S),
                   "PB_MUR_1": pb_mur(0), "PB_MUR_2": pb_mur(1), "PB_MUR_3": pb_mur(2), "PB_MUR_DESSUS": pb_mur_dessus(), "PB_FOSSE": pb_fosse(0), "PB_CROIX": pb_fosse(1), "PB_CAISSE": pb_fosse(2), "PB_CAISSE_OK": pb_fosse(3), "PB_PILIER": pb_pilier(), "PB_CLOCHE": pb_cloche()})
    for d in "HBGD": tuiles["PB_LEV_" + d] = pb_levier(d)
    F = dict(FLEURS=pb_fleurs, PALMIER=pb_palmier, BOUEE=pb_bouee, VALISES=pb_valises, LAMPE=pb_lampe, PAVOIS=pb_pavois, FOURNEAU=pb_fourneau, TABLE=pb_table, TRANSAT=pb_transat, BLANC=fe_blanc, PANNEAU=pb_panneau, COUCHETTE=pb_couchette, COMPTOIR=pb_comptoir, ARMOIRE=pb_armoire, MACHINE=pb_machine)
    for n in PB_DEUX: tuiles["PB_" + n] = F[n](S); tuiles["PB_%s_M" % n] = F[n](P)
    for n in PB_DEDANS: tuiles["PB_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "PB_PONT")


NOMS += ["PB_" + n for n in "SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD CHALOUPE MUR_1 MUR_2 MUR_3 MUR_DESSUS".split()]
NOMS += ["PB_" + n for n in PB_DEUX] + ["PB_%s_M" % n for n in PB_DEUX + PB_DEDANS] + ["PB_" + n for n in PB_ROULIS]
NOMS += ["PB_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.64 : le Théâtre du Ciel (chapitre 6, monde 3) : du velours, de l'or, des planches, et le ciel du soir dessous
# ---------------------------------------------------------------------------
def th_sol(k):
    """Un dallage de marbre rose, veiné."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "marbre", 2 if x % 8 == 7 or y % 8 == 7 else 4 if (x // 8 + y // 8) % 2 else 5)
    for (a, b, n) in (((1, 5, 4), (10, 11, 4)) if k == 0 else ((2, 12, 3), (9, 2, 5), (11, 13, 3))): [t.met(a + q, b - q // 2, "rouge", 4) for q in range(n) if (a + q) % 8 != 7 and (b - q // 2) % 8 != 7]
    return t


def th_chemin():
    """Le tapis rouge."""
    t = Tuile(); t.rect(0, 0, 15, 15, "rouge", 2)
    for y in range(16):
        for x in range(16):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0: t.met(x, y, "rouge", 3)
    for x, y in ((3, 4), (11, 4), (7, 12), (15, 12)): t.met(x, y, "or", 3)
    return t


def th_planches(n):
    """Les planches de la scène. n : sombres (0), normales (1), dans la lumière (2)."""
    t = Tuile(); a = (("bois", 1, 0), ("bois", 3, 2), ("flamme", 4, 3))[n]
    for y in range(16):
        for x in range(16): t.met(x, y, a[0], a[2] if y % 5 == 4 else a[1])
    for r in range(3): t.rect((r * 6 + 4) % 16, r * 5, (r * 6 + 4) % 16, r * 5 + 3, a[0], a[2])
    if n == 2: [t.met(x, y, "neige", 4) for x, y in ((2, 1), (9, 2), (5, 7), (13, 6), (11, 12), (3, 11))]
    if n == 1: [t.rect(x, y, x + 2, y, "bois", 4) for x, y in ((1, 1), (9, 6), (3, 11), (12, 12))]
    return t


def th_marque(n):
    t = th_planches(n); [t.rect(3 + q, 3 + q, 4 + q, 3 + q, "neige", 4 if n else 2) or t.rect(11 - q, 3 + q, 12 - q, 3 + q, "neige", 4 if n else 2) for q in range(10)]; return t


def th_vide(k):
    """Le ciel du soir, mauve, et de petits nuages roses."""
    t = Tuile(); t.rect(0, 0, 15, 15, "violet", 3); [t.rect(0, y, 15, y, "violet", 4) for y in (13, 14, 15)]
    t.met(3, 3, "neige", 4); t.met(12, 9, "neige", 3)
    if k: t.rect(4, 8, 12, 9, "neige", 3); t.rect(6, 6, 10, 7, "neige", 4); t.rect(3, 10, 13, 10, "rouge", 4)
    return t


def th_bord():
    """Une balustrade de marbre."""
    t = th_vide(0); t.rect(0, 0, 15, 1, "neige", 4); t.rect(0, 2, 15, 2, "marbre", 2); t.rect(0, 9, 15, 11, "neige", 3); t.rect(0, 11, 15, 11, "marbre", 1)
    for x in (2, 7, 12): t.rect(x, 3, x + 2, 8, "neige", 4); t.rect(x + 2, 3, x + 2, 8, "marbre", 2); t.rect(x - 1, 5, x + 3, 6, "neige", 4)
    return t


def th_pont():
    t = th_vide(0); t.rect(0, 3, 15, 12, "rouge", 2); t.rect(0, 3, 15, 3, "or", 3); t.rect(0, 12, 15, 12, "or", 3); [t.rect(x, 4, x, 11, "rouge", 3) for x in (3, 7, 11, 15)]
    for y in (1, 14): t.rect(0, y, 15, y, "or", 2)
    [t.rect(x, 0, x + 1, 2, "or", 3) or t.rect(x, 13, x + 1, 15, "or", 3) for x in (1, 9)]; return t


def th_mur(k):
    """Du damas rouge, une cimaise dorée ; une applique ; un miroir."""
    t = Tuile(); t.rect(0, 0, 15, 15, "rouge", 1)
    for y in range(3, 11):
        for x in range(16):
            if (abs(x % 8 - 3.5) + abs(y % 6 - 2.5)) < 2.2: t.met(x, y, "rouge", 2)
    t.rect(0, 0, 15, 1, "or", 3); t.rect(0, 2, 15, 2, "or", 1); t.rect(0, 11, 15, 11, "or", 2); t.rect(0, 12, 15, 15, "bois", 2); t.rect(0, 15, 15, 15, "bois", 0)
    if k == 1: t.rect(6, 7, 9, 9, "or", 2); t.rect(4, 6, 5, 8, "or", 3); t.rect(10, 6, 11, 8, "or", 3); [t.rect(x, 3, x + 1, 5, "flamme", 4) or t.met(x, 3, "flamme", 2) for x in (4, 10)]
    if k == 2: t.rect(3, 2, 12, 10, "or", 3); t.rect(4, 3, 11, 9, "ciel", 3); [t.met(5 + q, 8 - q, "neige", 4) for q in range(4)]; t.rect(9, 5, 10, 5, "neige", 4)
    return t


def th_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "rouge", 0)
    for (x, y, w) in ((1, 3, 5), (8, 7, 6), (3, 12, 7)): t.rect(x, y, x + w, y, "bois", 1)
    return t


def th_ombre(t, a, b, y=15): t.rect(a, y, b, y, "bois", 1)


def th_fleurs(f):
    """Des pétales, jetés à la fin."""
    t = f.copie(); [t.rect(x, y, x + 1, y, "rouge", n) or t.met(x, y + 1, "rouge", n - 1) for x, y, n in ((2, 3, 3), (10, 2, 4), (6, 8, 3), (13, 10, 3), (3, 12, 4))]; return t


def th_colonne(f):
    t = f.copie(); th_ombre(t, 2, 13); t.rect(2, 12, 13, 15, "marbre", 3); t.rect(2, 12, 13, 12, "neige", 4); t.rect(4, 0, 11, 11, "neige", 4); [t.rect(x, 0, x, 11, "marbre", 2) for x in (6, 9)]; t.rect(11, 0, 11, 11, "marbre", 1); t.rect(2, 0, 13, 1, "or", 3); return t


def th_roses(f):
    """Un bouquet, dans un vase."""
    t = f.copie(); th_ombre(t, 5, 10); t.rect(5, 9, 10, 15, "bleu", 3); t.rect(5, 9, 10, 9, "or", 3); t.rect(6, 11, 7, 13, "ciel", 4); t.rect(3, 5, 12, 8, "herbe", 2)
    for x, y in ((2, 3), (6, 1), (10, 2), (4, 6), (8, 5), (12, 6)): t.rect(x, y, x + 2, y + 2, "rouge", 3); t.met(x + 1, y + 1, "rouge", 1); t.met(x, y, "rouge", 4)
    return t


def th_malle(f):
    """Une malle d'osier, d'où dépasse une manche."""
    t = f.copie(); th_ombre(t, 1, 14); t.rect(1, 6, 14, 15, "creme", 2); [t.rect(x, 7 + (x // 2) % 2, x, 14, "creme", 3) for x in range(2, 14, 2)]; t.rect(1, 5, 14, 7, "creme", 1); t.rect(6, 7, 9, 9, "or", 3); t.rect(3, 2, 7, 5, "violet", 4); t.rect(9, 3, 12, 5, "rouge", 3); t.rect(2, 4, 3, 9, "violet", 4); t.met(2, 10, "neige", 4); return t


def th_torchere(f):
    """Un chandelier à cinq branches."""
    t = f.copie(); th_ombre(t, 4, 11); t.rect(7, 5, 8, 14, "or", 2); t.rect(4, 14, 11, 15, "or", 2); t.rect(2, 6, 13, 6, "or", 3); t.rect(4, 8, 11, 8, "or", 2)
    for x, y in ((2, 3), (5, 2), (7, 1), (10, 2), (13, 3)): t.rect(x, y + 1, x, y + 3, "neige", 4); t.met(x, y, "flamme", 4); t.met(x, y - 1, "flamme", 2)
    return t


def th_rideau_t(f):
    t = f.copie(); t.rect(0, 0, 15, 14, "rouge", 2); [t.rect(x, 1, x + 1, 13, "rouge", 3) for x in (1, 5, 9, 13)]; [t.rect(x, 1, x, 13, "rouge", 1) for x in (3, 7, 11, 15)]; t.rect(0, 0, 15, 1, "or", 3); t.rect(0, 13, 15, 14, "or", 3); [t.met(x, 15, "or", 2) for x in range(0, 16, 2)]; return t


def th_table(f):
    """Un guéridon, et deux masques."""
    t = f.copie(); th_ombre(t, 2, 13); t.rect(7, 10, 8, 15, "or", 1); t.rect(1, 6, 14, 10, "bois", 4); t.rect(1, 6, 14, 6, "bois", 5); t.rect(1, 10, 14, 10, "bois", 2); t.rect(3, 2, 6, 7, "neige", 4); t.met(4, 4, "bois", 0); t.met(6, 4, "bois", 0); t.rect(4, 6, 5, 6, "rouge", 3); t.rect(9, 3, 12, 8, "ciel", 3); t.met(9, 5, "bois", 0); t.met(11, 5, "bois", 0); t.rect(10, 7, 11, 7, "bleu", 1); return t


def th_fauteuil(f):
    """Un fauteuil de velours, vu de dos : il regarde la scène."""
    t = f.copie(); th_ombre(t, 2, 13); t.rect(3, 1, 12, 11, "rouge", 3); t.rect(4, 0, 11, 0, "or", 3); t.rect(2, 1, 2, 11, "or", 2); t.rect(13, 1, 13, 11, "or", 2); t.rect(5, 3, 10, 9, "rouge", 2); [t.met(x, y, "or", 3) for x in (6, 9) for y in (4, 7)]; t.rect(3, 12, 12, 13, "bois", 3); t.rect(3, 14, 4, 15, "bois", 2); t.rect(11, 14, 12, 15, "bois", 2); return t


def th_panneau(f):
    """Une affiche, dans son cadre."""
    t = f.copie(); th_ombre(t, 4, 11); t.rect(2, 0, 13, 13, "or", 2); t.rect(3, 1, 12, 12, "creme", 5); t.rect(5, 3, 10, 5, "or", 4); [t.met(x, 2, "or", 3) for x in (5, 7, 8, 10)]; t.rect(4, 7, 11, 7, "rouge", 3); t.rect(4, 9, 11, 10, "bleu", 3); t.rect(4, 14, 4, 15, "or", 1); t.rect(11, 14, 11, 15, "or", 1); return t


def th_statue(f):
    """Une muse de marbre, sur son socle."""
    t = f.copie(); th_ombre(t, 3, 12); t.rect(3, 11, 12, 15, "marbre", 3); t.rect(3, 11, 12, 11, "neige", 4); t.rect(6, 4, 9, 11, "neige", 4); t.rect(5, 6, 10, 10, "neige", 3); t.rect(6, 0, 9, 3, "neige", 4); t.rect(10, 1, 11, 6, "neige", 3); t.rect(11, 0, 13, 1, "or", 3); t.rect(8, 5, 9, 10, "marbre", 3); return t


def th_divan(f):
    """Un divan. Quelqu'un y dort, les cheveux répandus sur l'oreiller."""
    t = f.copie(); t.rect(1, 0, 14, 15, "or", 2); t.rect(2, 1, 13, 14, "neige", 4); t.rect(3, 1, 12, 5, "neige", 3); t.rect(3, 2, 12, 6, "rouge", 3); t.rect(4, 6, 5, 8, "rouge", 3); t.rect(10, 6, 11, 9, "rouge", 3); t.rect(6, 2, 9, 5, "creme", 5); t.rect(6, 2, 9, 2, "rouge", 3); t.met(6, 4, "bois", 1); t.met(9, 4, "bois", 1); t.rect(2, 8, 13, 14, "violet", 3); t.rect(2, 8, 13, 8, "neige", 4); t.rect(11, 9, 12, 10, "creme", 5); return t


def th_coiffeuse(f):
    """Une table de maquillage, son miroir, et des ampoules tout autour."""
    t = f.copie(); th_ombre(t, 0, 15); t.rect(1, 0, 14, 9, "or", 2); t.rect(3, 1, 12, 8, "ciel", 4); [t.met(5 + q, 7 - q, "neige", 4) for q in range(5)]
    for x, y in ((1, 1), (1, 4), (1, 7), (14, 1), (14, 4), (14, 7), (4, 0), (8, 0), (11, 0)): t.met(x, y, "flamme", 4)
    t.rect(0, 10, 15, 11, "bois", 5); t.rect(1, 12, 14, 15, "bois", 3); t.rect(3, 8, 4, 10, "rouge", 4); t.rect(10, 9, 12, 10, "neige", 4); t.met(7, 13, "or", 4); return t


def th_portant(f):
    """Un portant, et ce qui y pend."""
    t = f.copie(); th_ombre(t, 0, 15); t.rect(0, 1, 15, 1, "or", 3); t.rect(0, 1, 0, 15, "or", 2); t.rect(15, 1, 15, 15, "or", 2)
    for q, (c, n, h) in enumerate((("violet", 4, 12), ("or", 3, 10), ("bleu", 3, 13), ("rouge", 3, 11), ("herbe", 3, 12))): x = 1 + q * 3 - (q > 3); t.rect(x, 3, x + 2, h, c, n); t.rect(x + 2, 4, x + 2, h, c, n - 1); t.met(x + 1, 2, "neige", 3)
    return t


def th_decor(f):
    """Un arbre de décor : on voit la planche qui le tient."""
    t = f.copie(); th_ombre(t, 2, 14); t.rect(7, 9, 9, 15, "bois", 4); t.rect(12, 8, 13, 15, "creme", 3); [t.met(12 - q, 8 + q, "creme", 3) for q in range(4)]
    for y in range(0, 11):
        for x in range(1, 14):
            d = ((x - 7) / 6.4) ** 2 + ((y - 5) / 5.4) ** 2
            if d < 1: t.met(x, y, "herbe", 1 if d > .8 else 4 if (x // 3 + y // 3) % 2 else 3)
    return t


def th_poulie(f):
    """Des cordes, des poulies, un sac de sable."""
    t = f.copie(); th_ombre(t, 1, 14); t.rect(1, 0, 14, 1, "bois", 2); [t.rect(x, 2, x, 9, "creme", 3) for x in (3, 7, 12)]
    for x in (3, 12): t.rect(x - 1, 2, x + 1, 5, "or", 2); t.met(x, 3, "bois", 0)
    t.rect(5, 9, 9, 15, "creme", 2); t.rect(6, 8, 8, 9, "creme", 1); t.rect(5, 11, 9, 11, "rouge", 3); t.rect(11, 10, 14, 15, "creme", 3); t.rect(1, 12, 3, 15, "bois", 4); return t


TH_DEUX = ("FLEURS", "COLONNE", "ROSES", "MALLE", "TORCHERE", "RIDEAU", "TABLE", "FAUTEUIL", "BLANC", "PANNEAU")
TH_DEDANS = ("DIVAN", "COIFFEUSE", "PORTANT", "DECOR", "POULIE")


def tuiles_theatre(tuiles):
    S, P = th_sol(0), th_planches(1)
    tuiles.update({"TH_SOL_1": S, "TH_SOL_2": th_sol(1), "TH_CHEMIN": th_chemin(), "TH_DALLE": P, "TH_VIDE_1": th_vide(1), "TH_VIDE_2": th_vide(0), "TH_BORD": th_bord(), "TH_PONT": th_pont(), "TH_STATUE": th_statue(S),
                   "TH_MUR_1": th_mur(0), "TH_MUR_2": th_mur(1), "TH_MUR_3": th_mur(2), "TH_MUR_DESSUS": th_mur_dessus(), "TH_NOIR": th_planches(0), "TH_LUMIERE": th_planches(2), "TH_MARQUE": th_marque(2), "TH_MARQUE_N": th_marque(0), "TH_ETEINTE": gt_lanterne(P, 0), "TH_ALLUMEE": gt_lanterne(P, 1)})
    F = dict(FLEURS=th_fleurs, COLONNE=th_colonne, ROSES=th_roses, MALLE=th_malle, TORCHERE=th_torchere, RIDEAU=th_rideau_t, TABLE=th_table, FAUTEUIL=th_fauteuil, BLANC=fe_blanc, PANNEAU=th_panneau, DIVAN=th_divan, COIFFEUSE=th_coiffeuse, PORTANT=th_portant, DECOR=th_decor, POULIE=th_poulie)
    for n in TH_DEUX: tuiles["TH_" + n] = F[n](S); tuiles["TH_%s_M" % n] = F[n](P)
    for n in TH_DEDANS: tuiles["TH_%s_M" % n] = F[n](P)
    ponts_derives(tuiles, "TH_PONT")


NOMS += ["TH_" + n for n in "SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD STATUE MUR_1 MUR_2 MUR_3 MUR_DESSUS NOIR LUMIERE MARQUE MARQUE_N ETEINTE ALLUMEE".split()]
NOMS += ["TH_" + n for n in TH_DEUX] + ["TH_%s_M" % n for n in TH_DEUX + TH_DEDANS]
NOMS += ["TH_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.65 : la Forêt Blanche (chapitre 6, monde 4) : des bouleaux, de la neige bleutée, et des trous plus blancs qu'elle
# ---------------------------------------------------------------------------
def bl_sol(k):
    """De la neige."""
    t = Tuile(); t.rect(0, 0, 15, 15, "ciel", 4)
    for y in range(16):
        for x in range(16):
            v = math.sin(x * .393 + k * 2) + math.sin(y * .785 + x * .393 + k)
            if v > 1.1: t.met(x, y, "neige", 4)
    for x, y in (((3, 5), (11, 12), (8, 1)) if k == 0 else ((2, 10), (13, 4), (6, 7))): t.met(x, y, "ciel", 3)
    if k: t.rect(9, 10, 10, 10, "ciel", 3); t.rect(11, 12, 12, 12, "ciel", 3)
    return t


def bl_chemin():
    """De la neige tassée."""
    t = Tuile(); t.rect(0, 0, 15, 15, "ciel", 3)
    for (x, y) in ((2, 2), (6, 5), (11, 1), (13, 7), (4, 10), (9, 12), (14, 13), (1, 14)): t.rect(x, y, x + 1, y + 2, "ciel", 2); t.met(x, y - 1 if y else 0, "neige", 4)
    return t


def bl_dalle():
    """Un plancher de rondins."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "creme", 0 if y % 5 == 4 else 3 if y % 5 == 0 else 2)
    for r in range(3): t.rect((r * 5 + 3) % 16, r * 5, (r * 5 + 3) % 16, r * 5 + 3, "creme", 1); t.met((r * 7 + 9) % 16, r * 5 + 2, "bois", 3)
    return t


def bl_vide(k):
    """La brume, entre les arbres."""
    t = Tuile(); t.rect(0, 0, 15, 15, "marbre", 3)
    for y in range(16):
        for x in range(16):
            v = math.sin(x * .393) * 2 + math.sin(x * .785 + 2)
            if 3 < y - v < 7 or 11 < y + v < 14: t.met(x, y, "marbre", 4)
    if k: t.rect(4, 0, 5, 15, "marbre", 5); t.rect(12, 0, 12, 15, "marbre", 5); t.rect(4, 4, 5, 4, "marbre", 2); t.met(12, 9, "marbre", 2)
    return t


def bl_bord():
    """Un talus de neige."""
    t = bl_vide(0); t.rect(0, 0, 15, 3, "neige", 4); t.rect(0, 4, 15, 6, "ciel", 3); t.rect(0, 7, 15, 8, "bois", 3); t.rect(0, 9, 15, 9, "bois", 2)
    for x, h in ((1, 3), (5, 5), (9, 2), (13, 4)): t.rect(x, 7, x + 1, 7 + h, "neige", 4)
    return t


def bl_pont():
    """Un pont de bois, sous la neige."""
    t = bl_vide(0); t.rect(0, 3, 15, 12, "bois", 4); [t.rect(x, 3, x, 12, "bois", 2) for x in (3, 7, 11, 15)]; [t.rect(x, y, x + 1, y, "neige", 4) for x, y in ((1, 5), (5, 9), (9, 4), (13, 10))]
    for y in (1, 14): t.rect(0, y, 15, y, "neige", 4)
    [t.rect(x, 0, x + 1, 3, "bois", 3) or t.rect(x, 12, x + 1, 15, "bois", 3) for x in (1, 9)]; return t


def bl_mur(k):
    """Un mur de troncs clairs ; une petite fenêtre."""
    t = Tuile()
    for x in range(16): t.rect(x, 0, x, 15, "neige" if x % 4 in (1, 2) else "marbre", 3 if x % 4 in (1, 2) else 2 if x % 4 == 3 else 1)
    for x, y in ((1, 4), (6, 9), (9, 3), (13, 11), (2, 12), (10, 13)): t.rect(x, y, x + 1, y, "bois", 0)
    t.rect(0, 0, 15, 1, "neige", 4); t.rect(0, 15, 15, 15, "bois", 1)
    if k: t.rect(4, 4, 11, 11, "bois", 3); t.rect(5, 5, 10, 10, "flamme", 3); t.rect(5, 5, 6, 6, "flamme", 4); t.rect(7, 5, 8, 10, "bois", 3); t.rect(4, 12, 11, 12, "neige", 4)
    return t


def bl_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "marbre", 0)
    for (x, y, w) in ((1, 3, 5), (8, 7, 6), (3, 12, 7)): t.rect(x, y, x + w, y, "marbre", 1)
    return t


def bl_ombre(t, a, b, y=15): t.rect(a, y, b, y, "ciel", 2)


def bl_fleurs(f):
    """Des empreintes d'oiseau."""
    t = f.copie(); [t.met(x, y, "bleu", 3) or t.met(x - 1, y - 1, "bleu", 3) or t.met(x + 1, y - 1, "bleu", 3) or t.met(x, y - 2, "bleu", 3) for x, y in ((3, 13), (7, 9), (11, 5))]; return t


def bl_bouleau(f):
    """Un bouleau : un tronc clair, des traits noirs, et une cime de givre. (Pas d'ombre : personne n'en a, ici.)"""
    t = f.copie(); t.rect(6, 4, 9, 15, "neige", 4); t.rect(9, 4, 9, 15, "marbre", 2); [t.rect(x, y, x + 1, y, "bois", 0) for x, y in ((6, 7), (8, 10), (6, 12), (7, 14))]
    for y in range(0, 8):
        for x in range(0, 16):
            d = ((x - 7.5) / 7.6) ** 2 + ((y - 3) / 4.6) ** 2
            if d < 1 and (x * 3 + y * 5) % 7: t.met(x, y, "neige" if d < .55 else "ciel", 4 if d < .55 else 2)
    for q in range(4): t.met(3 + q, 3 + q // 2, "bois", 2); t.met(12 - q, 3 + q // 2, "bois", 2)
    return t


def bl_houx(f):
    """Un buisson de houx, et ses baies."""
    t = f.copie(); bl_ombre(t, 2, 13)
    for y in range(4, 15):
        for x in range(1, 15):
            if ((x - 7.5) / 6.8) ** 2 + ((y - 10) / 5) ** 2 < 1: t.met(x, y, "herbe", 1 if (x + y * 2) % 4 == 0 else 2)
    t.rect(4, 4, 11, 5, "neige", 4); t.rect(2, 7, 5, 7, "neige", 4); t.rect(10, 8, 13, 8, "neige", 4); [t.rect(x, y, x + 1, y + 1, "rouge", 3) for x, y in ((4, 9), (8, 7), (10, 11), (6, 12))]; return t


def bl_buches(f):
    t = f.copie(); bl_ombre(t, 0, 15)
    for x, y in ((0, 9), (5, 9), (10, 9), (2, 4), (8, 4)): t.rect(x + 1, y, x + 4, y + 5, "creme", 3); t.rect(x, y + 1, x + 5, y + 4, "creme", 3); t.rect(x + 1, y + 1, x + 4, y + 4, "creme", 4); t.rect(x + 2, y + 2, x + 3, y + 3, "creme", 1)
    t.rect(3, 3, 12, 3, "neige", 4); return t


def bl_lanterne(f):
    """Une lanterne, au bout d'une crosse de bois."""
    t = f.copie(); bl_ombre(t, 4, 8); t.rect(5, 1, 6, 15, "bois", 3); t.rect(5, 1, 12, 2, "bois", 3); t.rect(5, 0, 12, 0, "neige", 4); t.rect(9, 3, 13, 9, "or", 2); t.rect(10, 4, 12, 8, "flamme", 3); t.rect(11, 5, 11, 7, "flamme", 4); return t


def bl_table(f):
    """Une table basse, une théière, une tasse qui fume."""
    t = f.copie(); bl_ombre(t, 1, 14); t.rect(0, 8, 15, 11, "bois", 4); t.rect(0, 8, 15, 8, "bois", 5); [t.rect(x, 12, x + 1, 15, "bois", 3) for x in (1, 13)]; t.rect(3, 4, 8, 8, "bleu", 3); t.rect(4, 3, 7, 3, "bleu", 4); t.rect(9, 5, 10, 5, "bleu", 3); t.rect(11, 6, 13, 8, "neige", 4); t.met(12, 4, "neige", 3); t.met(11, 2, "neige", 3); return t


def bl_banc(f):
    t = f.copie(); bl_ombre(t, 1, 14); t.rect(1, 3, 14, 5, "bois", 4); t.rect(1, 7, 14, 10, "bois", 4); t.rect(1, 10, 14, 11, "bois", 2); t.rect(1, 2, 14, 3, "neige", 4); t.rect(2, 7, 8, 8, "neige", 4); [t.rect(x, 4, x + 1, 14, "bois", 3) for x in (2, 12)]; return t


def bl_panneau(f):
    t = f.copie(); bl_ombre(t, 5, 10); t.rect(7, 9, 8, 15, "bois", 3); t.rect(1, 2, 14, 9, "bois", 4); t.rect(2, 3, 13, 8, "bois", 5); t.rect(1, 1, 14, 2, "neige", 4); t.rect(4, 5, 11, 5, "bois", 1); t.rect(4, 7, 9, 7, "bois", 1); return t


def bl_cabane(f):
    """Une cabane, loin, avec de la lumière."""
    t = f.copie(); bl_ombre(t, 0, 15); t.rect(1, 7, 14, 15, "creme", 1); [t.rect(1, y, 14, y, "creme", 0) for y in (9, 12)]; t.rect(6, 9, 9, 15, "bois", 1); t.rect(11, 9, 12, 11, "flamme", 3); t.rect(3, 9, 4, 11, "flamme", 3)
    for q in range(7): t.rect(7 - q - 1, q, 8 + q + 1, q, "neige", 4 if q < 5 else 3)
    t.rect(11, 0, 12, 3, "bois", 3); return t


def bl_souche(f):
    t = f.copie(); bl_ombre(t, 2, 13); t.rect(3, 7, 12, 14, "neige", 3); t.rect(11, 7, 12, 14, "marbre", 2); t.rect(3, 5, 12, 8, "creme", 4); t.rect(5, 6, 10, 7, "creme", 2); t.rect(7, 6, 8, 6, "creme", 4); [t.rect(x, y, x + 1, y, "bois", 0) for x, y in ((4, 10), (8, 12))]; t.rect(2, 13, 4, 15, "neige", 3); return t


def bl_cloture(f):
    t = f.copie(); bl_ombre(t, 0, 15); t.rect(0, 7, 15, 8, "bois", 4); t.rect(0, 11, 15, 12, "bois", 4); [t.rect(x, 4, x + 1, 15, "bois", 3) or t.rect(x, 3, x + 1, 4, "neige", 4) for x in (2, 7, 12)]; t.rect(0, 6, 15, 6, "neige", 4); return t


def bl_feu(f):
    """Un feu, dans un cercle de pierres."""
    t = f.copie(); [t.rect(x, y, x + 2, y + 2, "marbre", 2) for x, y in ((1, 11), (4, 13), (8, 13), (12, 11), (1, 8), (12, 8))]; t.rect(4, 11, 11, 12, "bois", 3)
    t.rect(5, 4, 10, 11, "flamme", 1); t.rect(6, 2, 9, 11, "flamme", 2); t.rect(7, 5, 9, 11, "flamme", 3); t.rect(7, 8, 8, 11, "flamme", 4); t.met(7, 0, "flamme", 2); t.met(4, 6, "flamme", 1); t.met(11, 5, "flamme", 1); return t


def bl_fioles(f):
    """Une étagère de remèdes."""
    t = f.copie(); t.rect(0, 0, 15, 15, "bois", 3); t.rect(1, 1, 14, 14, "bois", 1)
    for r in range(3):
        for q in range(4): c, n = (("herbe", 3), ("rouge", 3), ("or", 3), ("ciel", 3), ("violet", 4))[(q * 2 + r * 3) % 5]; x, y = 2 + q * 3, 2 + r * 5; t.rect(x, y + 1, x + 1, y + 2, c, n); t.met(x, y, "neige", 4)
        t.rect(1, 4 + r * 5, 14, 4 + r * 5, "bois", 4)
    return t


def bl_lit(f):
    """Un lit, et un gros édredon."""
    t = f.copie(); t.rect(1, 0, 14, 15, "bois", 3); t.rect(2, 1, 13, 14, "neige", 4); t.rect(3, 1, 12, 4, "neige", 2); t.rect(4, 2, 11, 3, "neige", 4); t.rect(2, 6, 13, 14, "rouge", 3)
    for y in range(6, 15):
        for x in range(2, 14):
            if (x + y) % 6 == 0 or (x - y) % 6 == 0: t.met(x, y, "rouge", 4)
    t.rect(2, 6, 13, 6, "neige", 3); return t


def bl_cadran(d):
    """Un cadran solaire : l'aiguille montre où vont les ombres."""
    t = bl_sol(0)
    for y in range(16):
        for x in range(16):
            r = (x - 7.5) ** 2 + (y - 7.5) ** 2
            if r < 56: t.met(x, y, "marbre", 1 if r > 42 else 4 if r > 30 else 3)
    for a, b in ((7, 1), (14, 7), (7, 14), (1, 7)): t.rect(a, b, a + 1, b + 1 if b < 14 else b, "or", 3)
    for q in range(6):
        for u in range(-(q if q < 3 else 0), (q if q < 3 else 0) + 1):
            for e in (0, 1): a, b = u, q * 1.2 - 5; x, y = ((a, b), (-b, a), (a, -b), (b, a))[d]; X, Y = int(8 + x), int(8 + y); t.met(X, Y, "bleu", 1); (t.met(X - e, Y, "bleu", 1) if d in (0, 2) else t.met(X, Y - e, "bleu", 1)) if q > 2 else None
    return t


def bl_plein():
    """Le vrai blanc : il n'y a rien."""
    t = Tuile(); t.rect(0, 0, 15, 15, "neige", 4); [t.met(x, y, "marbre", 5) for x, y in ((3, 4), (11, 9), (6, 13))]; return t


def bl_ombre_t():
    """L'ombre d'un arbre, posée sur rien. Elle tient."""
    t = bl_plein()
    for y in range(16):
        for x in range(16):
            if 1 <= x <= 14 or (y % 5 < 3): t.met(x, y, "bleu", 3 if (x + y * 2) % 9 == 0 else 2)
    return t


def bl_sombre():
    """Dedans : on marche sur sa propre ombre."""
    t = Tuile(); t.rect(0, 0, 15, 15, "violet", 1); [t.met(x, y, "violet", 2) for x in range(16) for y in range(16) if (x * 3 + y * 7) % 11 == 0]; return t


def bl_dedans(k):
    """Ce qui est tombé là : une ombre assise ; une tige ; une chose perdue ; un ballon."""
    t = bl_plein()
    if k == 0: t.rect(6, 2, 10, 6, "bleu", 2); t.rect(5, 7, 11, 12, "bleu", 2); t.rect(3, 11, 13, 14, "bleu", 2); t.rect(4, 9, 5, 11, "bleu", 2); t.met(7, 4, "neige", 4); t.met(9, 4, "neige", 4)
    if k == 1: t.rect(3, 12, 12, 14, "herbe", 1); t.rect(4, 11, 11, 11, "herbe", 2); t.rect(7, 5, 7, 11, "marbre", 1); t.met(8, 4, "marbre", 1); t.met(9, 5, "marbre", 1); t.met(6, 8, "marbre", 1); t.met(5, 7, "marbre", 1)
    if k == 2: t.rect(3, 1, 12, 15, "bois", 3); t.rect(4, 2, 11, 15, "rouge", 3); t.rect(5, 3, 10, 7, "rouge", 4); t.rect(5, 9, 10, 14, "rouge", 4); t.met(10, 8, "or", 4)
    if k == 3: t.rect(5, 1, 10, 8, "rouge", 3); t.rect(4, 2, 11, 7, "rouge", 3); t.rect(6, 2, 7, 3, "neige", 4); [t.met(7 + (y // 2) % 2, y, "marbre", 1) for y in range(9, 16)]
    return t


BL_DEUX = ("FLEURS", "BOULEAU", "HOUX", "BUCHES", "LANTERNE", "TABLE", "BANC", "BLANC", "PANNEAU", "FEU")


def tuiles_blanche(tuiles):
    S, P = bl_sol(0), bl_dalle()
    tuiles.update({"BL_SOL_1": S, "BL_SOL_2": bl_sol(1), "BL_CHEMIN": bl_chemin(), "BL_DALLE": P, "BL_VIDE_1": bl_vide(1), "BL_VIDE_2": bl_vide(0), "BL_BORD": bl_bord(), "BL_PONT": bl_pont(), "BL_CABANE": bl_cabane(S), "BL_SOUCHE": bl_souche(S), "BL_CLOTURE": bl_cloture(S),
                   "BL_MUR_1": bl_mur(0), "BL_MUR_2": bl_mur(1), "BL_MUR_DESSUS": bl_mur_dessus(), "BL_FIOLES_M": bl_fioles(P), "BL_LIT_M": bl_lit(P), "BL_PLEIN": bl_plein(), "BL_OMBRE": bl_ombre_t(), "BL_SOMBRE": bl_sombre(), "BL_ASSISE": bl_dedans(0), "BL_TIGE": bl_dedans(1), "BL_PERDUE": bl_dedans(2), "BL_BALLON": bl_dedans(3)})
    m = tuiles["BL_SOL_1"].copie(); [m.met(x, y, "herbe", 3) for x in range(16) for y in range(16) if 26 < (x - 7.5) ** 2 + (y - 7.5) ** 2 < 46 or (x - 7.5) ** 2 + (y - 7.5) ** 2 < 6]; tuiles["BL_MARQUE"] = m
    for d, n in enumerate("HDBG"): tuiles["BL_CADRAN_" + n] = bl_cadran(d)
    F = dict(FLEURS=bl_fleurs, BOULEAU=bl_bouleau, HOUX=bl_houx, BUCHES=bl_buches, LANTERNE=bl_lanterne, TABLE=bl_table, BANC=bl_banc, BLANC=fe_blanc, PANNEAU=bl_panneau, FEU=bl_feu)
    for n in BL_DEUX: tuiles["BL_" + n] = F[n](S); tuiles["BL_%s_M" % n] = F[n](P)
    m = P.copie(); m.rect(4, 14, 11, 15, "bois", 2); m.rect(7, 2, 8, 14, "bois", 3); m.rect(2, 2, 13, 3, "bois", 4)      # dans les cabanes, pas d'arbres : une perche, et des herbes qui sèchent
    for x, c, n in ((2, "herbe", 3), (5, "rouge", 3), (10, "or", 3), (12, "herbe", 2)): m.rect(x, 4, x + 1, 9, c, n); m.met(x, 10, c, n); m.rect(x, 4, x + 1, 4, "creme", 4)
    tuiles["BL_BOULEAU_M"] = m
    ponts_derives(tuiles, "BL_PONT")


NOMS += ["BL_" + n for n in "SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 BORD CABANE SOUCHE CLOTURE MUR_1 MUR_2 MUR_DESSUS FIOLES_M LIT_M PLEIN OMBRE SOMBRE ASSISE TIGE PERDUE BALLON MARQUE CADRAN_H CADRAN_D CADRAN_B CADRAN_G".split()]
NOMS += ["BL_" + n for n in BL_DEUX] + ["BL_%s_M" % n for n in BL_DEUX]
NOMS += ["BL_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


# ---------------------------------------------------------------------------
# v0.66 : le Rivage (chapitre 6, monde 5) : du sable, des planches blanchies, des volets bleus ; et la mer, quand elle revient
# ---------------------------------------------------------------------------
def ri_sol(k):
    """Du sable sec."""
    t = Tuile(); t.rect(0, 0, 15, 15, "toile", 2)
    for y in range(16):
        for x in range(16):
            v = math.sin(y * .785 + math.sin(x * .393 + k * 2) * 1.3)
            if v > .8: t.met(x, y, "toile", 3)
            elif (x * 7 + y * 11 + k * 5) % 29 == 0: t.met(x, y, "toile", 1)
    if k: t.rect(4, 6, 5, 6, "creme", 5); t.met(11, 12, "corail", 4); t.met(12, 12, "creme", 5)
    return t


def ri_chemin():
    """Un caillebotis de planches."""
    t = ri_sol(0)
    for y in (1, 5, 9, 13): t.rect(0, y, 15, y + 2, "cendre", 5); t.rect(0, y, 15, y, "marbre", 2); t.rect(0, y + 2, 15, y + 2, "cendre", 3); t.met(3, y + 1, "cendre", 2); t.met(12, y + 1, "cendre", 2)
    return t


def ri_dalle():
    """Un plancher clair, lavé au sel."""
    t = Tuile()
    for y in range(16):
        for x in range(16): t.met(x, y, "creme", 1 if x % 5 == 4 else 4 if x % 5 == 0 else 3)
    for r in range(3): t.rect(r * 5, (r * 6 + 3) % 16, r * 5 + 3, (r * 6 + 3) % 16, "creme", 1); t.met(r * 5 + 2, (r * 7 + 9) % 16, "creme", 2)
    return t


def ri_vide(k):
    """Le fond de la mer, sans la mer : de la vase qui brille."""
    t = Tuile(); t.rect(0, 0, 15, 15, "vase", 3)
    for y in range(16):
        for x in range(16):
            v = math.sin(y * .785 + math.sin(x * .393) * 1.4)
            if v > .75: t.met(x, y, "vase", 4)
            elif v < -.85: t.met(x, y, "vase", 2)
    if k: t.rect(4, 6, 11, 9, "bleu", 3); t.rect(5, 5, 10, 10, "bleu", 3); t.rect(6, 6, 9, 7, "bleu", 4); t.met(6, 6, "neige", 4)
    return t


def ri_bord(mer):
    """Le bord de la dune."""
    t = ri_mer(0) if mer else ri_vide(0); t.rect(0, 0, 15, 2, "toile", 2); t.rect(0, 3, 15, 5, "toile", 1); t.rect(0, 6, 15, 7, "toile", 0)
    for x, h in ((1, 2), (5, 3), (9, 1), (13, 2)): t.rect(x, 7, x + 2, 7 + h, "toile", 0)
    if mer:
        for x in range(16): y = 9 + int(1.5 * math.sin(x * .785)); t.rect(x, y, x, y + 1, "neige", 4)
    return t


def ri_mer(k):
    """La mer."""
    t = Tuile(); t.rect(0, 0, 15, 15, "eau", 1)
    for y in range(16):
        for x in range(16):
            v = math.sin(x * .785 + k * 2) + math.sin(y * 1.18 + x * .393)
            if v > 1.2: t.met(x, y, "eau", 2)
    for x, y in (((2, 4), (9, 11)) if k == 0 else ((6, 7), (12, 2))): t.rect(x, y, x + 3, y, "eau", 3); t.rect(x + 1, y - 1, x + 2, y - 1, "eau", 4)
    return t


def ri_pont():
    """Un ponton."""
    t = ri_vide(0); t.rect(0, 3, 15, 12, "cendre", 4); [t.rect(x, 3, x, 12, "cendre", 1) for x in (3, 7, 11, 15)]; [t.rect(x, 3, x, 12, "cendre", 5) for x in (0, 4, 8, 12)]
    for y in (2, 13): t.rect(0, y, 15, y, "toile", 2)
    [t.rect(x, 0, x + 1, 3, "bois", 3) or t.rect(x, 12, x + 1, 15, "bois", 3) for x in (1, 9)]; return t


def ri_mur(k):
    """Un mur de planches blanches ; un volet bleu ; une bouée."""
    t = Tuile()
    for y in range(16): t.rect(0, y, 15, y, "neige" if y % 4 else "marbre", 3 if y % 4 else 1)
    t.rect(0, 0, 15, 1, "bleu", 3); t.rect(0, 15, 15, 15, "bleu", 1); [t.met(x, y, "marbre", 0) for x, y in ((2, 6), (13, 10), (5, 13))]
    if k == 1: t.rect(1, 3, 14, 12, "bleu", 2); t.rect(4, 3, 11, 12, "neige", 4); t.rect(5, 4, 10, 11, "ciel", 2); t.rect(5, 8, 10, 11, "toile", 3); t.rect(7, 4, 8, 11, "neige", 4); [t.rect(a, y, a + 1, y, "bleu", 1) for a in (1, 13) for y in (5, 7, 9)]
    if k == 2:
        for y in range(16):
            for x in range(16):
                d = (x - 7.5) ** 2 + (y - 7.5) ** 2
                if 8 < d < 30: t.met(x, y, "rouge" if (x < 6 or x > 9) and (y < 6 or y > 9) else "neige", 3 if (x < 6 or x > 9) and (y < 6 or y > 9) else 4)
    return t


def ri_mur_dessus():
    t = Tuile(); t.rect(0, 0, 15, 15, "bleu", 0); [t.rect(x, y, x + w, y, "bleu", 1) for x, y, w in ((1, 3, 5), (8, 7, 6), (3, 12, 7))]; return t


def ri_ombre(t, a, b, y=15): t.rect(a, y, b, y, "toile", 0)


def ri_fleurs(f):
    """Des coquillages."""
    t = f.copie()
    for x, y, c, n in ((3, 11, "corail", 4), (10, 6, "neige", 4), (12, 13, "fleur_rose", 2)): t.rect(x, y, x + 2, y + 1, c, n); t.met(x + 1, y - 1, c, n); t.met(x + 1, y + 1, "toile", 0)
    return t


def ri_oyats(f):
    """Des herbes de dune."""
    t = f.copie(); ri_ombre(t, 3, 12)
    for k, (x, d, h) in enumerate(((7, -5, 11), (8, 5, 12), (7, -2, 14), (8, 2, 14), (6, -6, 7), (9, 6, 8), (8, 0, 12))):
        for q in range(h): t.met(int(x + d * (q / h) ** 2), 14 - q, "mousse", 4 if k % 2 else 3 if q > h // 2 else 2)
    return t


def ri_bouee(f):
    """Une bouée, posée là."""
    t = f.copie(); ri_ombre(t, 2, 13)
    for y in range(16):
        for x in range(16):
            d = (x - 7.5) ** 2 + (y - 8.5) ** 2
            if 8 < d < 46: t.met(x, y, "rouge" if (x < 7) == (y < 8) else "neige", 3 if (x < 7) == (y < 8) else 4)
            elif 46 <= d < 52: t.met(x, y, "cendre", 2)
    return t


def ri_casiers(f):
    """Des casiers de pêche, et une corde."""
    t = f.copie(); ri_ombre(t, 0, 15)
    for x, y in ((1, 8), (8, 8), (4, 2)):
        t.rect(x, y, x + 6, y + 6, "bois", 5); t.rect(x + 1, y + 1, x + 5, y + 5, "bois", 1); [t.met(x + 1 + a, y + 1 + b, "bois", 5) for a in range(5) for b in range(5) if (a + b) % 2]
    t.rect(1, 15, 6, 15, "or", 2); return t


def ri_fanal(f):
    """Un fanal de quai."""
    t = f.copie(); ri_ombre(t, 4, 11); t.rect(7, 6, 8, 15, "fer", 1); t.rect(5, 14, 10, 15, "fer", 2); t.rect(4, 1, 11, 7, "fer", 1); t.rect(5, 2, 10, 6, "flamme", 3); t.rect(7, 3, 8, 5, "flamme", 4); t.rect(5, 0, 10, 0, "rouge", 3); return t


def ri_table(f):
    """Une nappe à carreaux, un pichet, une assiette."""
    t = f.copie(); ri_ombre(t, 1, 14); t.rect(0, 6, 15, 12, "neige", 4); [t.met(x, y, "bleu", 3) for x in range(16) for y in range(6, 13) if (x // 2 + y // 2) % 2]; t.rect(0, 12, 15, 12, "bleu", 2); [t.rect(x, 13, x + 1, 15, "bois", 3) for x in (1, 13)]
    t.rect(3, 2, 6, 8, "ciel", 2); t.rect(3, 2, 6, 3, "ciel", 4); t.rect(7, 4, 7, 6, "ciel", 2); t.rect(9, 7, 13, 9, "neige", 3); t.rect(10, 7, 12, 8, "or", 3); return t


def ri_transat(f):
    """Une chaise longue."""
    t = f.copie(); ri_ombre(t, 1, 14)
    for y in range(2, 14): t.rect(3, y, 12, y, "rouge" if (y // 2) % 2 else "neige", 3 if (y // 2) % 2 else 4)
    t.rect(2, 1, 13, 1, "bois", 5); t.rect(2, 1, 2, 15, "bois", 4); t.rect(13, 1, 13, 15, "bois", 4); t.rect(2, 13, 13, 13, "bois", 5); return t


def ri_panneau(f):
    t = f.copie(); ri_ombre(t, 5, 10); t.rect(7, 9, 8, 15, "cendre", 3); t.rect(1, 2, 14, 9, "bleu", 2); t.rect(2, 3, 13, 8, "neige", 4); t.rect(4, 5, 11, 5, "bleu", 1); t.rect(4, 7, 9, 7, "bleu", 1); return t


def ri_maison(f):
    """Une petite maison blanche, un toit bleu."""
    t = f.copie(); ri_ombre(t, 0, 15); t.rect(1, 6, 14, 15, "neige", 4); t.rect(12, 6, 14, 15, "neige", 2); t.rect(6, 10, 9, 15, "bleu", 2); t.met(8, 12, "or", 4); t.rect(3, 8, 4, 10, "ciel", 1); t.rect(11, 8, 12, 10, "ciel", 1)
    for q in range(6): t.rect(max(0, 5 - q), q, min(15, 10 + q), q, "bleu", 3 if q % 2 else 2)
    t.rect(11, 0, 12, 2, "brique", 4); return t


def ri_coque(f):
    """Une barque couchée."""
    t = f.copie(); ri_ombre(t, 1, 14)
    for y in range(4, 14): a = abs(y - 9) // 2 + (0 if y < 9 else (y - 9) // 2); t.rect(a, y, 15 - a, y, "bois", 5 if y < 6 else 3 if y % 3 else 2)
    t.rect(1, 4, 14, 5, "rouge", 3); t.rect(3, 6, 12, 7, "bois", 1); t.rect(5, 2, 5, 7, "bois", 4); t.rect(10, 2, 10, 7, "bois", 4); return t


def ri_filet(f):
    """Un filet qui sèche."""
    t = f.copie(); ri_ombre(t, 0, 15); [t.rect(x, 1, x + 1, 15, "cendre", 3) for x in (1, 13)]; t.rect(1, 2, 14, 2, "cendre", 4)
    for y in range(3, 13):
        for x in range(3, 13):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0: t.met(x, y, "toit", 3)
    for x in (3, 7, 11): t.rect(x, 12, x + 1, 13, "flamme", 1)
    return t


def ri_algue(f):
    """Des algues, tombées."""
    t = f.copie()
    for k in range(5):
        for q in range(15): x = 2 + k * 3 + int(1.6 * math.sin(q * .7 + k * 1.3)); t.rect(x, q + 1, x + 1, q + 1, "mousse", 2 if (q + k) % 3 else 3); t.met(x, q + 1, "mousse", 1)
    return t


def ri_corail(f):
    """Du corail."""
    t = f.copie(); ri_ombre(t, 4, 11); t.rect(7, 5, 8, 14, "corail", 2)
    for x, y, h in ((3, 3, 6), (12, 4, 5), (5, 1, 7), (10, 1, 7)): t.rect(x, y, x + 1, y + h, "corail", 3); t.met(x, y, "corail", 4); t.rect(min(x, 7), y + h, max(x, 8), y + h, "corail", 2)
    t.met(7, 3, "corail", 4); t.met(8, 4, "corail", 4); return t


def ri_ancre(f):
    """Une ancre."""
    t = f.copie(); ri_ombre(t, 2, 13); t.rect(7, 2, 8, 13, "fer", 3); t.rect(4, 4, 11, 5, "fer", 3); t.rect(6, 0, 9, 0, "fer", 3); t.rect(5, 1, 6, 2, "fer", 3); t.rect(9, 1, 10, 2, "fer", 3)
    for q in range(6): y = 13 - q * q // 5; t.rect(7 - q, y, 7 - q, y + 1, "fer", 2); t.rect(8 + q, y, 8 + q, y + 1, "fer", 2)
    t.rect(1, 7, 3, 8, "fer", 3); t.rect(12, 7, 14, 8, "fer", 3); return t


def ri_etagere(f):
    """Des boîtes, des bocaux, une petite boussole."""
    t = f.copie(); t.rect(0, 0, 15, 15, "bois", 3); t.rect(1, 1, 14, 14, "bois", 1)
    for r in range(3):
        for q in range(3): c, n = (("rouge", 3), ("ciel", 2), ("or", 3), ("neige", 4))[(q * 3 + r * 2) % 4]; x, y = 2 + q * 4, 1 + r * 5; t.rect(x, y + 1, x + 2, y + 2, c, n); t.rect(x, y + 1, x + 2, y + 1, "neige", 4)
        t.rect(1, 4 + r * 5, 14, 4 + r * 5, "bois", 5)
    return t


def ri_four(f):
    """Un four de brique."""
    t = f.copie(); t.rect(1, 1, 14, 15, "brique", 4); [t.rect(1, y, 14, y, "brique", 2) for y in (4, 8, 12)]; t.rect(4, 6, 11, 14, "fer", 1); t.rect(5, 8, 10, 13, "flamme", 1); t.rect(6, 9, 9, 13, "flamme", 2); t.rect(7, 11, 8, 13, "flamme", 3); t.rect(0, 0, 15, 1, "brique", 5); return t


def ri_lit(f):
    """Un lit, et une couverture bleue avec des vagues."""
    t = f.copie(); t.rect(1, 0, 14, 15, "cendre", 5); t.rect(2, 1, 13, 14, "neige", 4); t.rect(3, 1, 12, 4, "neige", 2); t.rect(4, 2, 11, 3, "neige", 4); t.rect(2, 6, 13, 14, "bleu", 3)
    for y in (8, 11, 14):
        for x in range(2, 14): t.met(x, y - (x % 4 in (1, 2)), "neige", 4)
    t.rect(2, 6, 13, 6, "neige", 3); return t


def ri_cloche(f):
    """Une cloche de marée, sur son poteau."""
    t = f.copie(); ri_ombre(t, 2, 13); t.rect(2, 1, 13, 2, "bois", 4); t.rect(2, 1, 3, 15, "bois", 3); t.rect(12, 1, 13, 15, "bois", 3)
    for y in range(3, 11): a = 1 if y < 4 else 2 if y < 8 else 3 if y < 10 else 4; t.rect(8 - a, y, 7 + a, y, "or", 3 if y < 9 else 2); t.met(8 - a, y, "or", 4)
    t.rect(7, 11, 8, 12, "or", 1); t.met(5, 14, "ciel", 2); t.met(10, 14, "ciel", 2); return t


def ri_passe():
    """Une passe de sable : à basse mer, elle est là."""
    t = Tuile(); t.rect(0, 0, 15, 15, "or", 3)
    for y in range(16):
        for x in range(16):
            if math.sin(y * .785 + math.sin(x * .785)) > .6: t.met(x, y, "or", 4)
    [t.met(x, y, "or", 2) for x, y in ((3, 3), (12, 6), (6, 11), (10, 14))]; return t


def ri_eau(): return ri_mer(1)


def ri_barque(ok):
    """Une barque : à mi-marée, elle flotte juste à la bonne hauteur. À sec, elle est couchée."""
    t = ri_mer(0) if ok else ri_vide(0)
    if ok: t.rect(1, 0, 14, 15, "rouge", 3); t.rect(2, 0, 13, 15, "bois", 5); [t.rect(2, y, 13, y, "bois", 3) for y in (3, 8, 13)]; t.rect(1, 0, 1, 15, "neige", 4); t.rect(14, 0, 14, 15, "neige", 4)
    else:
        for q in range(12): t.rect(2 + q // 2, 2 + q, 7 + q // 2, 2 + q, "rouge" if q % 11 == 0 else "bois", 2)
        t.rect(9, 3, 10, 13, "bois", 1)
    return t


def ri_ponton(ok):
    """Un ponton flottant : à pleine mer, il est au niveau. Sinon, il est tout en bas de ses poteaux."""
    t = ri_mer(0) if ok else ri_vide(0)
    if ok: t.rect(0, 0, 15, 15, "marbre", 3); [t.rect(0, y, 15, y, "marbre", 1) for y in (3, 7, 11, 15)]; [t.rect(x, y, x + 1, y + 1, "fer", 2) for x in (1, 13) for y in (1, 9)]
    for x, y in ((0, 0), (13, 0), (0, 11), (13, 11)): t.rect(x, y, x + 2, y + 4, "bois", 2 if not ok else 3); t.rect(x, y, x + 2, y, "bois", 5)
    if not ok: t.rect(3, 6, 12, 9, "cendre", 1); t.rect(3, 7, 12, 7, "cendre", 2)
    return t


def ri_porte(f):
    """Une porte de bois clair, entrouverte ; il y a de la lumière derrière."""
    t = f.copie(); t.rect(0, 0, 15, 15, "neige", 3); t.rect(2, 1, 13, 15, "creme", 0); t.rect(3, 2, 12, 15, "flamme", 3); t.rect(3, 2, 4, 15, "flamme", 4); t.rect(6, 2, 12, 15, "creme", 3); t.rect(6, 2, 6, 15, "creme", 1)
    t.rect(8, 4, 11, 7, "creme", 2); t.rect(8, 10, 11, 13, "creme", 2); t.met(7, 9, "or", 3); t.met(7, 8, "or", 4); return t


def ri_plante(f):
    """Une plante, dans un pot bleu."""
    t = f.copie(); t.rect(4, 15, 11, 15, "creme", 1); t.rect(5, 10, 10, 14, "bleu", 3); t.rect(4, 9, 11, 10, "bleu", 4); t.rect(5, 12, 10, 12, "neige", 4)
    for k, (d, h) in enumerate(((-6, 6), (6, 6), (-3, 8), (3, 8), (0, 9), (-7, 3), (7, 3))):
        for q in range(h): x = int(7.5 + d * (q / h)); t.rect(x, 8 - q, x + 1, 8 - q, "mousse", 3 if k % 2 else 2); t.met(x, 8 - q, "mousse", 4)
    return t


def ri_siege(f):
    """Une chaise dépareillée."""
    t = f.copie(); t.rect(3, 15, 12, 15, "creme", 1); t.rect(4, 1, 5, 14, "bois", 4); t.rect(10, 1, 11, 14, "bois", 4); [t.rect(5, y, 10, y + 1, "bois", 5) for y in (2, 5)]; t.rect(3, 8, 12, 11, "bois", 5); t.rect(3, 11, 12, 11, "bois", 2); t.rect(4, 8, 11, 9, "ciel", 2); return t


def ri_escalier(f):
    """Un escalier de bois ; la troisième marche craque."""
    t = f.copie()
    for k in range(5): t.rect(1 + k // 2, 13 - k * 3, 14 - k // 2, 15 - k * 3, "bois", 5 - k // 2); t.rect(1 + k // 2, 15 - k * 3, 14 - k // 2, 15 - k * 3, "bois", 1)
    t.rect(0, 0, 0, 15, "neige", 4); t.rect(15, 0, 15, 15, "neige", 4); return t


RI_DEUX = ("FLEURS", "OYATS", "BOUEE", "CASIERS", "FANAL", "TABLE", "TRANSAT", "BLANC", "PANNEAU")


def tuiles_rivage(tuiles):
    S, P = ri_sol(0), ri_dalle()
    tuiles.update({"RI_SOL_1": S, "RI_SOL_2": ri_sol(1), "RI_CHEMIN": ri_chemin(), "RI_DALLE": P, "RI_VIDE_1": ri_vide(1), "RI_VIDE_2": ri_vide(0), "RI_MER_1": ri_mer(0), "RI_MER_2": ri_mer(1), "RI_BORD": ri_bord(0), "RI_BORD_MER": ri_bord(1), "RI_PONT": ri_pont(),
                   "RI_MAISON": ri_maison(S), "RI_COQUE": ri_coque(S), "RI_FILET": ri_filet(S), "RI_ALGUE": ri_algue(S), "RI_CORAIL": ri_corail(S), "RI_ANCRE": ri_ancre(S), "RI_MUR_1": ri_mur(0), "RI_MUR_2": ri_mur(1), "RI_MUR_3": ri_mur(2), "RI_MUR_DESSUS": ri_mur_dessus(),
                   "RI_ETAGERE_M": ri_etagere(P), "RI_FOUR_M": ri_four(P), "RI_LIT_M": ri_lit(P), "RI_PORTE_M": ri_porte(P), "RI_ESCALIER_M": ri_escalier(P), "RI_CLOCHE": ri_cloche(S), "RI_PASSE": ri_passe(), "RI_EAU": ri_eau(), "RI_BARQUE_OK": ri_barque(1), "RI_BARQUE_SEC": ri_barque(0), "RI_PONTON": ri_ponton(1), "RI_PONTON_BAS": ri_ponton(0)})
    m = S.copie(); [m.met(x, y, "bleu", 3) for x in range(16) for y in range(16) if 26 < (x - 7.5) ** 2 + (y - 7.5) ** 2 < 46 or (x - 7.5) ** 2 + (y - 7.5) ** 2 < 6]; tuiles["RI_MARQUE"] = m
    F = dict(FLEURS=ri_fleurs, OYATS=ri_oyats, BOUEE=ri_bouee, CASIERS=ri_casiers, FANAL=ri_fanal, TABLE=ri_table, TRANSAT=ri_transat, BLANC=fe_blanc, PANNEAU=ri_panneau)
    for n in RI_DEUX: tuiles["RI_" + n] = F[n](S); tuiles["RI_%s_M" % n] = {"OYATS": ri_plante, "CASIERS": ri_siege}.get(n, F[n])(P)
    ponts_derives(tuiles, "RI_PONT")


NOMS += ["RI_" + n for n in "SOL_1 SOL_2 CHEMIN DALLE PONT PONT_V PONT_LH PONT_LV VIDE_1 VIDE_2 MER_1 MER_2 BORD BORD_MER MAISON COQUE FILET ALGUE CORAIL ANCRE MUR_1 MUR_2 MUR_3 MUR_DESSUS ETAGERE_M FOUR_M LIT_M PORTE_M ESCALIER_M CLOCHE PASSE EAU BARQUE_OK BARQUE_SEC PONTON PONTON_BAS MARQUE".split()]
NOMS += ["RI_" + n for n in RI_DEUX] + ["RI_%s_M" % n for n in RI_DEUX]
NOMS += ["RI_%s_%s" % (a, b) for a in ("RV", "RC", "RM") for b in ("HG", "HD", "BG", "BD")]


def ep_coussin(f):
    """Un coussin (v0.67)."""
    t = f.copie(); t.rect(2, 13, 14, 14, "bois", 1); t.rect(2, 5, 13, 12, "violet", 3); t.rect(3, 4, 12, 13, "violet", 3); t.rect(4, 5, 10, 7, "violet", 4); t.rect(3, 12, 12, 13, "violet", 1); [t.met(x, y, "or", 3) for x, y in ((2, 5), (13, 5), (2, 12), (13, 12), (7, 9), (8, 9))]; return t


def ep_boite(f):
    """Une boîte à biscuits."""
    t = f.copie(); t.rect(2, 14, 14, 15, "bois", 1); t.rect(2, 6, 13, 14, "rouge", 3); t.rect(2, 4, 13, 6, "rouge", 4); t.rect(2, 4, 13, 4, "or", 3); t.rect(6, 2, 9, 3, "or", 4); t.rect(2, 12, 13, 13, "rouge", 1); t.rect(5, 8, 10, 11, "neige", 4); t.rect(6, 9, 9, 10, "or", 2); return t


def ep_mur(k):
    """Le bois de la vingt-neuvième cachette : la fenêtre ronde ; la petite porte ; les traits au crayon."""
    t = Tuile()
    for x in range(16): t.rect(x, 0, x, 15, "bois", 2 if x % 4 == 3 else 4 if x % 4 == 0 else 3)
    t.rect(0, 0, 15, 1, "bois", 5); t.rect(0, 14, 15, 15, "bois", 1)
    if k == 0:
        for y in range(16):
            for x in range(16):
                d = (x - 7.5) ** 2 + (y - 7.5) ** 2
                if d < 26: t.met(x, y, "ciel" if y < 9 else "herbe", 3 if y < 9 else 2)
                elif d < 40: t.met(x, y, "or", 3 if x + y < 15 else 2)
        t.rect(7, 9, 8, 12, "creme", 3)
    if k == 1: t.rect(3, 4, 12, 15, "bois", 1); t.rect(4, 5, 11, 15, "creme", 2); t.rect(4, 5, 4, 15, "creme", 4); t.rect(6, 7, 9, 9, "creme", 1); t.met(10, 11, "or", 4); t.met(10, 12, "or", 2)
    if k == 2: [t.rect(2 + (q % 5) * 2, 3 + (q // 5) * 4, 2 + (q % 5) * 2, 5 + (q // 5) * 4, "neige", 4) for q in (0, 1, 3, 5, 9)]; [t.rect(1 + q * 2, 11, 1 + q * 2, 13, "neige", 4) for q in range(7)]
    return t


NOMS += ["EP_" + n for n in "TRANSAT NAPPE LANTERNE COUSSIN BOITE HUBLOT PORTILLON TRAITS".split()]
ARRONDIS = {'K': ('CIEL_1', 'HERBE_1', 'CHEMIN', None), 'J': ('FOURRE_1', 'SOL_1', 'CHEMIN', None), 'X': ('ABIME_1', 'SABLE_1', 'CHEMIN', 'DALLE'), 'G': ('VIDE_1', 'BOIS_1', 'CHEMIN', 'CARRELAGE'), 'U': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'Q': ('EAU_1', 'SABLE_1', 'CHEMIN', 'DALLE'), 'W': ('EAU_1', 'NEIGE_1', 'CHEMIN', 'GLACE'), 'H': ('FOSSE_1', 'TOLE_1', 'RAIL', 'PARQUET'), 'L': ('EAU_1', 'MOUSSE_1', 'PLANCHES', 'PLANCHER'), 'I': ('EAU_1', 'HERBE_1', 'DALLES', 'TEMPLE'), 'D': ('RAVIN_1', 'SOL_1', 'PISTE', 'DALLE'), 'P': ('VIDE_1', 'SOL_1', 'ALLEE', 'DAMIER'), 'Z': ('MER_1', 'PRE_1', 'CHEMIN', 'PLANCHER'), 'MQ': ('CANAL_1', 'PAVE_1', 'TAPIS', 'PARQUET'), 'BI': ('VIDE_1', 'SOL_1', 'TAPIS', 'PARQUET'), 'MI': ('VIDE_1', 'SOL_1', 'PLANCHES', 'TERRE'), 'BB': ('VIDE_1', 'SOL_1', 'CHEMIN', 'PLANCHER'), 'EC': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'RO': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'LM': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'CI': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'FG': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'BA': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'AM': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'QO': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'SG': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'JA': ('VIDE_1', 'SOL_1', 'CHEMIN', 'DALLE'), 'MT': ('VIDE_2', 'SOL_1', 'CHEMIN', 'DALLE'), 'TS': ('VIDE_2', 'SOL_1', 'CHEMIN', 'DALLE'), 'GT': ('VIDE_2', 'SOL_1', 'CHEMIN', 'DALLE'), 'FE': ('VIDE_2', 'SOL_1', 'CHEMIN', 'DALLE'), 'PB': ('VIDE_2', 'SOL_1', 'CHEMIN', 'DALLE'), 'TH': ('VIDE_2', 'SOL_1', 'CHEMIN', 'DALLE'), 'BL': ('VIDE_2', 'SOL_1', 'CHEMIN', 'DALLE'), 'RI': ('VIDE_2', 'SOL_1', 'CHEMIN', 'DALLE')}


def main():
    H = [herbe(1), herbe(2), herbe(3), herbe(4)]
    S = [paves(11), paves(12), paves(13)]
    tuiles = {}
    tuiles["HERBE_1"], tuiles["HERBE_2"], tuiles["HERBE_3"], tuiles["HERBE_4"] = H
    tuiles["HERBE_FLEURS"] = herbe(5, fleurs=4)
    tuiles["HERBE_FLEURS_2"] = herbe(6, fleurs=4, couleurs=("fleur_bleue", "fleur_blanche", "fleur_rose"))
    tuiles["HERBE_OMBRE"] = ombre_haut(herbe(7))
    tuiles["MUR_DESSUS"] = mur_dessus()
    tuiles["MUR_FACE"] = mur_face(1)
    tuiles["MUR_FACE_2"] = mur_face(2)
    tuiles["MUR_TORCHE"] = torche(mur_face(3))
    tuiles["MUR_FENETRE"] = fenetre(mur_face(4))
    tuiles["SOL_1"], tuiles["SOL_2"], tuiles["SOL_3"] = S
    tuiles["SOL_FISSURE"] = paves(14, fissure=True)
    tuiles["SOL_OMBRE"] = ombre_haut(paves(15))
    tuiles["SOL_LUMIERE"] = lumiere_sol(ombre_haut(paves(16)))
    for nom, cotes in (("H", "h"), ("B", "b"), ("G", "g"), ("D", "d"), ("COIN_HG", "hg"),
                       ("COIN_HD", "hd"), ("COIN_BG", "bg"), ("COIN_BD", "bd")):
        tuiles["SOL_BORD_" + nom if len(nom) == 1 else "SOL_" + nom] = bord_herbe(paves(50 + len(tuiles)), cotes, len(tuiles))
    tuiles["INTER_OFF"] = interrupteur(S[0], False)
    tuiles["INTER_ON"] = interrupteur(S[0], True)
    tuiles["PORTE_FERMEE"] = porte(False, mur_face(5))
    tuiles["PORTE_OUVERTE"] = porte(True, mur_face(5))
    tuiles["BUISSON"] = buisson(H[1])
    tuiles["ARENE_1"], tuiles["ARENE_2"] = arene(0), arene(1)
    tuiles["VIDE"] = vide()
    tuiles["BARRIERE"] = barriere()
    tuiles["BARRIERE_BRISEE"] = barriere(True)
    tuiles["SOL_CELLULE"] = sol_cellule()
    tuiles["RUNE"] = rune()
    tuiles["PILIER_HERBE"] = pilier(H[2])
    tuiles["PILIER_SOL"] = pilier(S[1])
    tuiles["TAPIS"] = tapis()
    tuiles["COFFRE"] = coffre(False, S[0])
    tuiles["COFFRE_OUVERT"] = coffre(True, S[0])
    tuiles["CRISTAL"] = cristal(S[2])
    tuiles["PLAQUE"] = plaque(mur_face(6))
    tuiles["ETAGERE"] = etagere()
    tuiles["CAISSE"] = caisse(S[1])
    tuiles["STATUE"] = statue(S[0])
    tuiles["HORLOGE"] = horloge(mur_face(7))
    tuiles["PORTE_CODE"] = porte_code(mur_face(8))
    tuiles["PORTE_SCELLEE"] = porte_scellee(mur_face(9))
    tuiles["ARBRE_HAUT"] = arbre_haut(H[0])
    tuiles["ARBRE_BAS"] = arbre_bas(H[3])
    tuiles["BANC"] = banc(H[2])
    HERBE_EP = H[2]                              # v0.67
    tuiles["GRILLE"] = grille(H[0])
    for q in ("HG", "HD", "BG", "BD"):
        tuiles["FONTAINE_" + q] = fontaine(q, S[(len(q) + ord(q[0])) % 3])
    # École de Magie
    tuiles["E_MUR_DESSUS"] = mur_dessus("ecole")
    tuiles["E_MUR_FACE"] = mur_face(1, "ecole")
    tuiles["E_MUR_FENETRE"] = fenetre(mur_face(1, "ecole"), "ecole")
    tuiles["E_MUR_TABLEAU"] = tableau(mur_face(1, "ecole"))
    tuiles["E_MUR_APPLIQUE"] = applique(mur_face(1, "ecole"))
    tuiles["E_DALLE_1"], tuiles["E_DALLE_2"] = dalle_ecole(1), dalle_ecole(2)
    tuiles["E_DALLE_OMBRE"] = ombre_haut(dalle_ecole(3))
    tuiles["PARQUET_1"], tuiles["PARQUET_2"] = parquet(1), parquet(2)
    tuiles["PARQUET_OMBRE"] = ombre_haut(parquet(3))
    tuiles["MARBRE_1"], tuiles["MARBRE_2"] = marbre(0), marbre(1)
    tuiles["MARBRE_OMBRE"] = ombre_haut(marbre(0))
    tuiles["BUREAU"] = bureau(parquet(4))
    tuiles["E_ETAGERE"] = etagere("ecole")
    tuiles["E_TAPIS"] = tapis("ecole")

    # Maison d'Angel
    P = parquet(5)
    tuiles["ESCALIER"] = escalier()
    tuiles["LIT_HAUT"] = lit("haut", P)
    tuiles["LIT_BAS"] = lit("bas", P)
    tuiles["TABLE"] = table(P)
    tuiles["CANAPE"] = canape(P)
    tuiles["ARMOIRE"] = armoire()
    tuiles["PIANO"] = piano(P)
    tuiles["PLANTE"] = plante(marbre(0))
    tuiles["BAIGNOIRE"] = baignoire(marbre(1))
    tuiles["TONNEAU"] = tonneau(paves(60))
    tuiles["CHEMINEE"] = cheminee()
    tuiles["MIROIR"] = miroir()
    tuiles["TABLEAU_PEINT"] = tableau_peint()
    tuiles["M_MUR_DESSUS"] = m_mur_dessus()
    tuiles["M_MUR_FACE"] = m_mur_face()
    tuiles["M_MUR_FENETRE"] = m_fenetre()
    tuiles["M_MUR_APPLIQUE"] = m_applique()
    tuiles["M_TAPIS"] = m_tapis()

    # Monde 1 : Archipel de Brumevent
    H = herbe(3)
    S = paves(81)
    tuiles["NUAGE_1"] = nuage(1)
    tuiles["NUAGE_2"] = nuage(2)
    tuiles["NUAGE_3"] = nuage(3)
    tuiles["FALAISE"] = falaise(4)
    tuiles["FALAISE_2"] = falaise(5)
    tuiles["PONT_H"] = pont(True)
    tuiles["PONT_V"] = pont(False)
    tuiles["PONT_LEVE"] = pont_leve()
    for q in ("HG", "HD", "BG", "BD"):
        tuiles["MOULIN_" + q] = moulin(q, False, H)
        tuiles["MOULIN_T_" + q] = moulin(q, True, H)
    tuiles["PORTAIL_PIERRE"] = portail_pierre(False, H)
    tuiles["PORTAIL_ACTIF"] = portail_pierre(True, H)
    tuiles["COURANT"] = courant()
    tuiles["TOIT"] = toit(False)
    tuiles["TOIT_BAS"] = toit(True)
    tuiles["MUR_BOIS"] = mur_bois(False)
    tuiles["MUR_BOIS_FENETRE"] = mur_bois(True)
    tuiles["ETAL"] = etal(S)
    tuiles["PUITS"] = puits(H)
    tuiles["ANCRE"] = ancre(False, paves(82))
    tuiles["ANCRE_BRISEE"] = ancre(True, paves(82))
    tuiles["B_MUR_DESSUS"] = b_mur_dessus()
    tuiles["B_MUR_LANTERNE"] = b_lanterne()
    tuiles["B_TAPIS"] = b_tapis()
    tuiles["B_FILET"] = b_filet(parquet(5))
    tuiles["B_CERF_VOLANT"] = b_cerf_volant(herbe(3))
    tuiles["B_FLOCON"] = b_flocon(herbe(3))
    tuiles["B_CHAPEAU"] = b_chapeau(herbe(3))
    # Monde 2 : Forêt de Cendrelune
    for i, g in enumerate((3, 11, 17)):
        tuiles["C_HERBE_%d" % (i + 1)] = teinter(herbe(g))
    tuiles["C_HERBE_FLEURS"] = teinter(herbe(23, fleurs=3, couleurs=("fleur_blanche",)))
    tuiles["C_SOL_1"] = c_sol(51)
    tuiles["C_SOL_2"] = c_sol(52)
    CH = tuiles["C_HERBE_1"]
    tuiles["C_ARBRE_HAUT"] = teinter(arbre_haut(herbe(3)))
    tuiles["C_ARBRE_BAS"] = teinter(arbre_bas(herbe(3)))
    tuiles["C_BUISSON"] = teinter(buisson(herbe(3)))
    tuiles["C_CHAMPI"] = c_champi(CH)
    tuiles["C_BRASERO"] = c_brasero(False, CH)
    tuiles["C_BRASERO_ALLUME"] = c_brasero(True, CH)
    tuiles["C_BRUME"] = c_brume()
    tuiles["C_LANTERNE"] = c_lanterne(CH)
    tuiles["C_RONCES"] = c_ronces(CH)
    tuiles["C_SOUCHE"] = c_souche(CH)
    tuiles["C_MARAIS"] = c_marais(1)
    tuiles["C_NENUPHAR"] = c_nenuphar()
    # Monde 3 : Cité des Reflets
    RP = r_pave(91)
    tuiles["R_PAVE_1"], tuiles["R_PAVE_2"] = RP, r_pave(92)
    tuiles["R_PAVE_OMBRE"] = r_pave(93, ombre=True)
    tuiles["R_EAU_1"], tuiles["R_EAU_2"] = r_eau(1), r_eau(2)
    tuiles["R_MUR_DESSUS"] = r_mur_dessus()
    tuiles["R_MUR_FACE"] = r_mur_face()
    tuiles["R_MUR_MIROIR"] = r_miroir_mur()
    tuiles["R_MUR_FENETRE"] = fenetre(r_mur_face())
    tuiles["R_MAISON"] = r_maison(False)
    tuiles["R_MAISON_FEN"] = r_maison(True)
    tuiles["R_TOIT"] = teinter(toit(False), {"toit": "violet"})
    tuiles["R_TOIT_BAS"] = teinter(toit(True), {"toit": "violet"})
    tuiles["R_REVERBERE"] = r_reverbere(RP)
    tuiles["R_MIROIR_SL"] = r_miroir(True, RP)
    tuiles["R_MIROIR_BS"] = r_miroir(False, RP)
    tuiles["R_PRISME"] = r_prisme(RP)
    tuiles["R_CIBLE"] = r_cible(False, RP)
    tuiles["R_CIBLE_ON"] = r_cible(True, RP)
    tuiles["R_RAYON_H"] = r_rayon(False, RP)
    tuiles["R_RAYON_V"] = r_rayon(True, RP)
    tuiles["R_RAYON_EAU_H"] = r_rayon(False, r_eau(1))
    tuiles["R_RAYON_EAU_V"] = r_rayon(True, r_eau(1))
    tuiles["R_VOILE"] = r_voile()
    tuiles["R_OMBRE_PERDUE"] = r_ombre_perdue(RP)
    # Monde 4 : Vallée des Sources
    SS = s_sol(1)
    tuiles["S_CASCADE_1"], tuiles["S_CASCADE_2"] = s_cascade(0), s_cascade(1)
    tuiles["S_EAU_GRISE"] = s_eau_grise()
    tuiles["S_SOURCE_TARIE"], tuiles["S_SOURCE_VIVE"] = s_bassin(False), s_bassin(True)
    tuiles["S_ROCHER"] = s_rocher(SS)
    tuiles["S_PLAQUE"] = s_plaque(SS)
    tuiles["S_PLAQUE_ROCHER"] = s_rocher(SS, plaque=True)
    tuiles["S_ROSEAUX"] = s_roseaux()
    tuiles["S_MUR_FACE"] = s_mur_face()
    tuiles["S_MUR_DESSUS"] = s_mur_dessus()
    tuiles["S_SOL_1"], tuiles["S_SOL_2"] = SS, s_sol(2)
    tuiles["S_TOIT"] = teinter(toit(False), {"toit": "mousse"})
    tuiles["S_TOIT_BAS"] = teinter(toit(True), {"toit": "mousse"})
    tuiles["S_CERF"] = s_cerf()
    # Monde 5 : Forges de Basalte
    FS = f_sol(1)
    tuiles["F_SOL_1"], tuiles["F_SOL_2"] = FS, f_sol(2)
    tuiles["F_MUR_FACE"] = f_mur_face()
    tuiles["F_MUR_DESSUS"] = f_mur_dessus()
    tuiles["F_LAVE_1"], tuiles["F_LAVE_2"] = f_lave(1), f_lave(2)
    tuiles["F_LAVE_FIGEE"] = f_lave_figee()
    tuiles["F_COULEE_1"], tuiles["F_COULEE_2"] = f_coulee(0), f_coulee(1)
    tuiles["F_ROC_FELE"] = f_roc_fele(FS)
    tuiles["F_MINERAI"] = f_minerai(FS)
    tuiles["F_TOIT"] = teinter(toit(False), {"toit": "basalte"})
    tuiles["F_TOIT_BAS"] = teinter(toit(True), {"toit": "basalte"})
    # Monde 6 : Plateau des Orages
    OS = o_sol(1)
    tuiles["O_SOL_1"], tuiles["O_SOL_2"] = OS, o_sol(2)
    tuiles["O_MUR_FACE"] = o_mur_face()
    tuiles["O_MUR_DESSUS"] = o_mur_dessus()
    tuiles["O_NUAGES"], tuiles["O_NUAGES_2"] = o_nuages(0), o_nuages(1)
    tuiles["O_DEFLECT_SL"], tuiles["O_DEFLECT_BS"] = o_deflecteur(True, OS), o_deflecteur(False, OS)
    tuiles["O_PYLONE"] = o_pylone(OS)
    tuiles["O_TOUR"], tuiles["O_TOUR_ON"] = o_tour(False, OS), o_tour(True, OS)
    tuiles["O_ARC_H"], tuiles["O_ARC_V"] = o_arc(False, OS), o_arc(True, OS)
    tuiles["O_SENTINELLE"] = o_sentinelle(OS)
    tuiles["O_BLE"] = o_ble()
    # Monde 7 : Bastion des Remparts
    VP = v_pave(0)
    tuiles["V_PAVE_1"], tuiles["V_PAVE_2"] = VP, v_pave(1)
    tuiles["V_MUR_FACE"], tuiles["V_MUR_DESSUS"] = v_mur_face(), v_mur_dessus()
    tuiles["V_CRENEAU"] = v_creneau()
    tuiles["V_BORNE"], tuiles["V_BORNE_ON"] = v_borne(False, VP), v_borne(True, VP)
    tuiles["V_HERSE"] = v_herse(VP)
    tuiles["V_BRECHE"] = v_breche(VP)
    tuiles["V_ETENDARD"] = v_etendard(VP)
    tuiles["V_TOIT"] = teinter(toit(False), {"toit": "fer"})
    tuiles["V_TOIT_BAS"] = teinter(toit(True), {"toit": "fer"})
    tuiles["V_TENTE"] = v_tente(VP)
    tuiles["V_LIT_SOIN"] = v_lit_soin()
    tuiles["V_SOLDAT"] = v_soldat(VP)
    tuiles["V_CHARRETTE"] = v_charrette(VP)
    tuiles["V_BAC_FLEURS"] = v_bac_fleurs(VP)
    # Monde 8 : Ruines du Sablier
    AD, AS = a_dalle(0), a_sable(0)
    tuiles["A_DALLE_1"], tuiles["A_DALLE_2"] = AD, a_dalle(2)
    tuiles["A_SABLE_1"], tuiles["A_SABLE_2"] = AS, a_sable(1)
    tuiles["A_MUR_FACE"], tuiles["A_MUR_DESSUS"] = a_mur_face(), a_mur_dessus()
    tuiles["A_MOUVANT_1"], tuiles["A_MOUVANT_2"] = a_mouvant(0), a_mouvant(1)
    tuiles["A_SCEAU"] = a_sceau(AD)
    tuiles["A_SABLIER"], tuiles["A_SABLIER_ON"] = a_sablier(False, AD), a_sablier(True, AD)
    tuiles["A_COLONNE"] = a_colonne(AS)
    tuiles["A_RIDEAU"] = a_rideau(AD)
    tuiles["A_FIGE"] = a_fige(AD)
    tuiles["A_PALMIER"] = a_palmier(AS)
    tuiles["A_JARRE"] = a_jarre(AD)
    tuiles["A_OBELISQUE"] = a_obelisque(AD)
    tuiles["A_AUVENT"] = a_auvent(AD)
    # Château de Nox
    ND = n_dalle(0)
    tuiles["N_DALLE_1"], tuiles["N_DALLE_2"] = ND, n_dalle(1)
    tuiles["N_MUR_FACE"], tuiles["N_MUR_DESSUS"] = n_mur_face(), n_mur_dessus()
    tuiles["N_VIDE_1"], tuiles["N_VIDE_2"] = n_vide(0), n_vide(1)
    tuiles["N_PIQUES_HAUT"], tuiles["N_PIQUES_BAS"] = n_piques(True, ND), n_piques(False, ND)
    tuiles["N_TORCHE"] = n_torche(ND)
    tuiles["N_STATUE"] = n_statue(ND)
    tuiles["N_BARRIERE"] = n_barriere(ND)
    tuiles["N_ORBE"] = n_orbe(ND)
    tuiles["N_TRONE"] = n_trone(ND)
    tuiles["N_CHANDELIER"] = n_chandelier(ND)
    tuiles["N_RIDEAU"] = n_rideau(ND)
    tuiles["N_FORME"] = n_forme(ND)
    tuiles["N_FELURE"] = n_felure(ND)
    # Laboratoires d'Angel
    YS = y_sol(0)
    tuiles["Y_SOL_1"], tuiles["Y_SOL_2"] = YS, y_sol(1)
    tuiles["Y_MUR_FACE"], tuiles["Y_MUR_DESSUS"] = y_mur_face(), y_mur_dessus()
    tuiles["Y_CUVE"], tuiles["Y_MACHINE"], tuiles["Y_FIOLES"] = y_cuve(YS), y_machine(YS), y_fioles(YS)
    tuiles["Y_EMETTEUR"] = y_emetteur(YS)
    tuiles["Y_RECEPTEUR"], tuiles["Y_RECEPTEUR_ON"] = y_recepteur(False, YS), y_recepteur(True, YS)
    tuiles["Y_MIROIR_SL"], tuiles["Y_MIROIR_BS"] = y_miroir(True, YS), y_miroir(False, YS)
    tuiles["Y_LASER_H"], tuiles["Y_LASER_V"] = y_laser(False, YS), y_laser(True, YS)
    tuiles["Y_CRISTAL"], tuiles["Y_PLANTE"], tuiles["Y_VIDE"] = y_cristal(YS), y_plante(YS), y_vide()
    YM = tuiles["Y_MUR_FACE"]
    tuiles["Y_SOL_OMBRE"], tuiles["Y_GRILLE"], tuiles["Y_CABLES"] = y_sol_ombre(YS), y_grille(YS), y_cables(YS)
    tuiles["Y_MUR_TABLEAU"], tuiles["Y_MUR_TUYAUX"] = y_mur_tableau(YM), y_mur_tuyaux(YM)
    tuiles["Y_MUR_ECRAN"], tuiles["Y_MUR_HUBLOT"], tuiles["Y_MUR_HORLOGE"] = y_mur_ecran(YM), y_mur_hublot(YM), y_mur_horloge(YM)
    tuiles["Y_PAILLASSE"], tuiles["Y_BUREAU"], tuiles["Y_LIVRES"] = y_paillasse(YS), y_bureau(YS), y_livres(YS)
    tuiles["Y_CAISSES"], tuiles["Y_BONBONNE"], tuiles["Y_ARMOIRE"] = y_caisses(YS), y_bonbonne(YS), y_armoire(YS)
    tuiles["Y_CONSOLE"], tuiles["Y_LAMPE"], tuiles["Y_TESLA"] = y_console(YS), y_lampe(YS), y_tesla(YS)
    tuiles["Y_SABLIER"], tuiles["Y_ENGRENAGES"] = y_sablier(YS), y_engrenages(YS)
    tuiles["Y_TUYAU_SOL"], tuiles["Y_TABOURET"] = y_tuyau_sol(YS), y_tabouret(YS)
    # Archipel Suspendu (dimension 1)
    KH = herbe(71, 0)
    tuiles["K_HERBE_1"], tuiles["K_HERBE_2"] = KH, herbe(72, 2)
    tuiles["K_HERBE_FLEURS"] = herbe(73, 5, ("fleur_bleue", "fleur_blanche"))
    tuiles["K_FLEURS"] = herbe(74, 9, ("fleur_bleue", "fleur_blanche", "fleur_rose"))
    tuiles["K_CHEMIN"], tuiles["K_PONT_NUAGE"], tuiles["K_PONT_BOIS"] = k_chemin(0), k_pont_nuage(), k_pont_bois()
    tuiles["K_CIEL_1"], tuiles["K_CIEL_2"], tuiles["K_FALAISE"] = k_ciel(0), k_ciel(1), k_falaise()
    tuiles["K_ARBRE"], tuiles["K_ARBUSTE"], tuiles["K_ROCHER"] = k_arbre(KH), k_arbuste(KH), k_rocher(KH)
    tuiles["K_HUTTE"], tuiles["K_MOULIN"], tuiles["K_NID"] = k_hutte(KH), k_moulin(KH), k_nid(KH)
    tuiles["K_LANTERNE"], tuiles["K_POTEAU"], tuiles["K_SOCLE"] = k_lanterne(KH), k_poteau(KH), k_socle(KH)
    tuiles["K_ETAL"], tuiles["K_MUR_FACE"], tuiles["K_MUR_DESSUS"] = k_etal(KH), k_mur_face(), k_mur_dessus()
    tuiles["K_DALLE"], tuiles["K_COURANT"], tuiles["K_GIROUETTE"] = k_dalle(0), k_courant(), k_girouette(KH)
    # Forêt de Verre (dimension 2)
    JS = j_sol(81)
    tuiles["J_SOL_1"], tuiles["J_SOL_2"], tuiles["J_SOL_FLEURS"] = JS, j_sol(82), j_sol(83, 4)
    tuiles["J_CHEMIN"], tuiles["J_PASSAGE"] = j_chemin(0), j_passage()
    tuiles["J_FOURRE_1"], tuiles["J_FOURRE_2"] = j_fourre(1), j_fourre(2)
    tuiles["J_ARBRE"], tuiles["J_ARBUSTE"], tuiles["J_ROCHER"] = j_arbre(JS), j_arbuste(JS), j_rocher(JS)
    tuiles["J_CLOCHE"], tuiles["J_HUTTE"], tuiles["J_LANTERNE"] = j_cloche(JS), j_hutte(JS), j_lanterne(JS)
    tuiles["J_SOCLE"], tuiles["J_ETAL"], tuiles["J_RACINE"] = j_socle(JS), j_etal(JS), j_racine(JS)
    tuiles["J_EMETTEUR"], tuiles["J_CIBLE"], tuiles["J_CIBLE_ON"] = j_emetteur(JS), j_cible(False, JS), j_cible(True, JS)
    tuiles["J_MIROIR_SL"], tuiles["J_MIROIR_BS"] = j_miroir(True, JS), j_miroir(False, JS)
    tuiles["J_RAYON_H"], tuiles["J_RAYON_V"] = j_rayon(False, JS), j_rayon(True, JS)
    tuiles["J_FISSURE"], tuiles["J_GRANDE_CLOCHE"] = j_fissure(JS), j_grande_cloche(JS)
    tuiles["J_MUR_FACE"], tuiles["J_MUR_DESSUS"] = j_mur_face(), j_mur_dessus()
    # Désert des Étoiles (dimension 3)
    XS = x_sable(0)
    tuiles["X_SABLE_1"], tuiles["X_SABLE_2"], tuiles["X_SABLE_ETOILES"] = XS, x_sable(1), x_sable(2, 4)
    tuiles["X_CHEMIN"], tuiles["X_PASSAGE"] = x_dalle(1), k_pont_nuage()
    tuiles["X_ABIME_1"], tuiles["X_ABIME_2"], tuiles["X_BORD"] = x_abime(0), x_abime(1), x_bord()
    tuiles["X_CACTUS"], tuiles["X_ROCHER"], tuiles["X_DUNE"] = x_cactus(XS), x_rocher(XS), x_dune(XS)
    tuiles["X_TENTE"], tuiles["X_LANTERNE"], tuiles["X_SOCLE"] = x_tente(XS), x_lanterne(XS), x_socle(XS)
    tuiles["X_ETAL"], tuiles["X_OBELISQUE"], tuiles["X_ASTROLABE"] = x_etal(XS), x_obelisque(XS), x_astrolabe(XS)
    tuiles["X_TELESCOPE"], tuiles["X_MUR_FACE"], tuiles["X_MUR_DESSUS"] = x_telescope(XS), x_mur_face(), x_mur_dessus()
    tuiles["X_DALLE"], tuiles["X_ETOILE_TOMBEE"], tuiles["X_ETOILE"] = x_dalle(0), x_etoile_tombee(XS), x_etoile(XS)
    tuiles["X_SOCLE_VIDE"], tuiles["X_SOCLE_ALLUME"] = x_socle_etoile(False, XS), x_socle_etoile(True, XS)
    tuiles["X_CARTE_CIEL"] = x_carte_ciel(XS)
    # Pays Géant (dimension 4)
    GB = g_bois(0)
    tuiles["G_BOIS_1"], tuiles["G_BOIS_2"], tuiles["G_TISSU"] = GB, g_bois(1), g_tissu()
    tuiles["G_CHEMIN"], tuiles["G_PONT"] = g_chemin(), g_pont()
    tuiles["G_VIDE_1"], tuiles["G_VIDE_2"], tuiles["G_BORD"] = g_vide(0), g_vide(1), g_bord()
    tuiles["G_BOBINE"], tuiles["G_DE_COUDRE"], tuiles["G_BOUTON"] = g_bobine(GB), g_de_coudre(GB), g_bouton(GB)
    tuiles["G_MAISON"], tuiles["G_BOUGIE"], tuiles["G_SOCLE"] = g_maison(GB), g_bougie(GB), g_socle(GB)
    tuiles["G_ETAL"], tuiles["G_CRAYON"], tuiles["G_TASSE"] = g_etal(GB), g_crayon(GB), g_tasse(GB)
    tuiles["G_DE_JEU"], tuiles["G_LIVRES"], tuiles["G_MONTRE"] = g_de_jeu(GB), g_livres(GB), g_montre(GB)
    tuiles["G_MUR_FACE"], tuiles["G_MUR_DESSUS"], tuiles["G_CARRELAGE"] = g_mur_face(), g_mur_dessus(), g_carrelage()
    tuiles["G_SUCRE"], tuiles["G_MARQUE"], tuiles["G_MARQUE_PLEINE"] = g_socle(GB), g_marque(False, GB), g_marque(True, GB)
    tuiles["G_EPINGLE"], tuiles["G_TOUCHE"] = g_epingle(GB), g_touche(GB)
    # Seuil Blanc (dimension 5)
    BS = b_sol(0)
    tuiles["U_SOL_1"], tuiles["U_SOL_2"], tuiles["U_SOL_FISSURE"] = BS, b_sol(5), b_sol(2, True)
    tuiles["U_CHEMIN"], tuiles["U_PONT"] = k_dalle(1), k_pont_nuage()
    tuiles["U_VIDE_1"], tuiles["U_VIDE_2"], tuiles["U_BORD"] = b_vide(0), b_vide(1), b_bord()
    tuiles["U_COLONNE"], tuiles["U_FRAGMENT"], tuiles["U_ROCHER"] = b_colonne(BS), b_fragment(BS), b_rocher(BS)
    tuiles["U_STELE"], tuiles["U_LAMPE"], tuiles["U_SOCLE"] = b_stele(BS), b_lampe(BS), b_socle(BS)
    tuiles["U_MIROIR"], tuiles["U_ARBRE"], tuiles["U_PORTE"] = b_miroir(BS), b_arbre(BS), b_porte(BS)
    tuiles["U_VIOLET"], tuiles["U_MUR_FACE"], tuiles["U_MUR_DESSUS"] = b_violet(BS), b_mur_face(), b_mur_dessus()
    tuiles["U_DALLE"], tuiles["U_POUSSE"] = k_dalle(0), b_pousse(BS)
    tuiles["U_MARQUE"], tuiles["U_MARQUE_PLEINE"] = b_marque(False, BS), b_marque(True, BS)
    # Abysses de Corail (chapitre 3, monde 1)
    QS = q_sable(0)
    tuiles["Q_SABLE_1"], tuiles["Q_SABLE_2"], tuiles["Q_SABLE_COQUILLES"] = QS, q_sable(4), q_sable(2, True)
    tuiles["Q_CHEMIN"], tuiles["Q_PONT"] = q_chemin(), q_pont()
    tuiles["Q_EAU_1"], tuiles["Q_EAU_2"], tuiles["Q_BORD"] = q_eau(0), q_eau(1), q_bord()
    tuiles["Q_CORAIL"], tuiles["Q_ALGUE"], tuiles["Q_ROCHER"] = q_corail(QS), q_algue(QS), q_rocher(QS)
    tuiles["Q_MAISON"], tuiles["Q_MEDUSE"], tuiles["Q_SOCLE"] = q_maison(QS), q_meduse(QS), q_socle(QS)
    tuiles["Q_ETAL"], tuiles["Q_EPAVE"], tuiles["Q_BULLES"] = q_etal(QS), q_epave(QS), q_bulles(QS)
    tuiles["Q_ANCRE"], tuiles["Q_OURSIN"], tuiles["Q_STATUE"] = q_ancre(QS), q_oursin(QS), q_statue(QS)
    tuiles["Q_VIOLET"], tuiles["Q_MUR_FACE"], tuiles["Q_MUR_DESSUS"] = q_violet(QS), q_mur_face(), q_mur_dessus()
    tuiles["Q_DALLE"], tuiles["Q_PERLE"] = q_dalle(), q_perle(QS)
    tuiles["Q_MARQUE"], tuiles["Q_MARQUE_PLEINE"] = q_marque(False, QS), q_marque(True, QS)
    tuiles["Q_CONQUE"] = q_conque(QS)
    # Glacebrume (chapitre 3, monde 2)
    WN, WG = w_neige(0), w_glace()
    tuiles["W_NEIGE_1"], tuiles["W_NEIGE_2"], tuiles["W_NEIGE_TRACES"] = WN, w_neige(5), w_neige(3, True)
    tuiles["W_CHEMIN"], tuiles["W_PONT"] = w_chemin(), w_pont()
    tuiles["W_EAU_1"], tuiles["W_EAU_2"], tuiles["W_BORD"] = w_eau(0), w_eau(1), w_bord()
    tuiles["W_SAPIN"], tuiles["W_SAPIN_PETIT"], tuiles["W_ROCHER"] = w_sapin(WN), w_sapin(WN, True), w_rocher(WN)
    tuiles["W_CHALET"], tuiles["W_LANTERNE"], tuiles["W_SOCLE"] = w_chalet(WN), w_lanterne(WN), w_socle(WN)
    tuiles["W_ETAL"], tuiles["W_TRAINEAU"], tuiles["W_CAIRN"] = w_etal(WN), w_traineau(WN), w_cairn(WN)
    tuiles["W_GLACON"], tuiles["W_BUISSON"], tuiles["W_STATUE"] = w_glacon(WN), w_buisson(WN), w_statue(WN)
    tuiles["W_VIOLET"], tuiles["W_TOTEM"] = w_violet(WN), w_totem(WN)
    tuiles["W_MUR_FACE"], tuiles["W_MUR_DESSUS"], tuiles["W_GLACE"] = w_mur_face(), w_mur_dessus(), WG
    tuiles["W_BLOC"], tuiles["W_MARQUE"], tuiles["W_MARQUE_PLEINE"] = w_bloc(WG), w_marque(False, WG), w_marque(True, WG)
    # Rouages (chapitre 3, monde 3)
    HT = h_tole(0)
    tuiles["H_TOLE_1"], tuiles["H_TOLE_2"], tuiles["H_GRILLE"], tuiles["H_RAIL"] = HT, h_tole(7), h_grille(), h_rail()
    tuiles["H_PASSERELLE"] = h_passerelle()
    tuiles["H_FOSSE_1"], tuiles["H_FOSSE_2"], tuiles["H_BORD"] = h_fosse(0), h_fosse(1), h_bord()
    tuiles["H_ENGRENAGE"], tuiles["H_TUYAUX"], tuiles["H_CAISSE_DECOR"] = h_engrenage(HT), h_tuyaux(HT), h_caisse(HT, True)
    tuiles["H_ATELIER"], tuiles["H_LAMPADAIRE"], tuiles["H_CHAUDIERE"] = h_atelier(HT), h_lampadaire(HT), h_chaudiere(HT)
    tuiles["H_ETABLI"], tuiles["H_AUTOMATE"], tuiles["H_EVENT"] = h_etabli(HT), h_automate(HT), h_event(HT)
    tuiles["H_PENDULE"], tuiles["H_RESSORT"], tuiles["H_STATUE"] = h_pendule(HT), h_ressort(HT), h_statue(HT)
    tuiles["H_VIOLET"], tuiles["H_CADRAN"] = h_violet(HT), h_cadran(HT)
    tuiles["H_MUR_FACE"], tuiles["H_MUR_DESSUS"], tuiles["H_PARQUET"] = h_mur_face(), h_mur_dessus(), h_parquet()
    HP = tuiles["H_PARQUET"]
    tuiles["H_CAISSE"], tuiles["H_MARQUE"], tuiles["H_MARQUE_PLEINE"] = h_caisse(HP), h_marque(False, HP), h_marque(True, HP)
    # Marais des Lucioles (chapitre 3, monde 4)
    LM = l_mousse(0)
    tuiles["L_MOUSSE_1"], tuiles["L_MOUSSE_2"], tuiles["L_VASE"], tuiles["L_PLANCHES"] = LM, l_mousse(5), l_vase(), l_planches()
    tuiles["L_PONT"] = l_pont()
    tuiles["L_EAU_1"], tuiles["L_EAU_2"], tuiles["L_BORD"] = l_eau(0), l_eau(1), l_bord()
    tuiles["L_SAULE"], tuiles["L_ROSEAUX"], tuiles["L_SOUCHE"] = l_saule(LM), l_roseaux(LM), l_souche(LM)
    tuiles["L_CABANE"], tuiles["L_LANTERNE"], tuiles["L_SOCLE"] = l_cabane(LM), l_lanterne(LM), l_socle(LM)
    tuiles["L_ETAL"], tuiles["L_BARQUE"], tuiles["L_NENUPHAR"] = l_etal(LM), l_barque(l_eau(0)), l_nenuphar(l_eau(1))
    tuiles["L_CHAMPI"], tuiles["L_LUCIOLES"], tuiles["L_TOTEM"] = l_champi(LM), l_lucioles(LM), l_totem(LM)
    tuiles["L_VIOLET"], tuiles["L_LANTERNE_PIERRE"] = l_violet(LM), l_lanterne_pierre(LM)
    tuiles["L_MUR_FACE"], tuiles["L_MUR_DESSUS"], tuiles["L_PLANCHER"] = l_mur_face(), l_mur_dessus(), l_planches()
    LP = tuiles["L_PLANCHER"]
    tuiles["L_TRONC"], tuiles["L_MARQUE"], tuiles["L_MARQUE_PLEINE"] = l_tronc(LP), l_marque(False, LP), l_marque(True, LP)
    # Jungle des Titans (chapitre 3, monde 5)
    IH = i_herbe(0)
    tuiles["I_HERBE_1"], tuiles["I_HERBE_2"], tuiles["I_FEUILLES"], tuiles["I_DALLES"] = IH, i_herbe(6), i_feuilles(), i_dalles()
    tuiles["I_PONT"] = i_pont()
    tuiles["I_EAU_1"], tuiles["I_EAU_2"], tuiles["I_BORD"] = i_eau(0), i_eau(1), i_bord()
    tuiles["I_ARBRE"], tuiles["I_FOUGERE"], tuiles["I_ROCHER"] = i_arbre(IH), i_fougere(IH), i_rocher(IH)
    tuiles["I_HUTTE"], tuiles["I_TORCHE"], tuiles["I_SOCLE"] = i_hutte(IH), i_torche(IH), i_socle(IH)
    tuiles["I_ETAL"], tuiles["I_TETE"], tuiles["I_FLEUR"] = i_etal(IH), i_tete(IH), i_fleur(IH)
    tuiles["I_COLONNE"], tuiles["I_BUISSON"], tuiles["I_STATUE"] = i_colonne(IH), i_buisson(IH), i_statue(IH)
    tuiles["I_VIOLET"], tuiles["I_FRESQUE"] = i_violet(IH), i_fresque(IH)
    tuiles["I_MUR_FACE"], tuiles["I_MUR_DESSUS"], tuiles["I_TEMPLE"] = i_mur_face(), i_mur_dessus(), i_temple()
    IT = tuiles["I_TEMPLE"]
    tuiles["I_BLOC"], tuiles["I_MARQUE"], tuiles["I_MARQUE_PLEINE"] = i_bloc(IT), i_marque(False, IT), i_marque(True, IT)
    # Canyons Rouges (chapitre 3, monde 6)
    DS = d_sol(0)
    tuiles["D_SOL_1"], tuiles["D_SOL_2"], tuiles["D_CAILLOUX"], tuiles["D_PISTE"] = DS, d_sol(6), d_cailloux(), d_piste()
    tuiles["D_PONT"] = d_pont()
    tuiles["D_RAVIN_1"], tuiles["D_RAVIN_2"], tuiles["D_BORD"] = d_ravin(0), d_ravin(1), d_bord()
    for (nom, f) in (("CACTUS", d_cactus), ("HERBES", d_herbes), ("ROCHER", d_rocher), ("TENTE", d_tente),
                     ("FANION", d_fanion), ("SOCLE", d_socle), ("ETAL", d_etal), ("CHARIOT", d_chariot),
                     ("CERF_VOLANT", d_cerf_volant), ("GIROUETTE", d_girouette), ("OS", d_os),
                     ("TOTEM", d_totem), ("VIOLET", d_violet), ("CLOCHE", d_cloche)):
        tuiles["D_" + nom] = f(DS)
    tuiles["D_MUR_FACE"], tuiles["D_MUR_DESSUS"], tuiles["D_DALLE"] = d_mur_face(), d_mur_dessus(), d_dalle()
    for sens in "NSEO":
        tuiles["D_VENT_" + sens] = d_vent(sens)
    tuiles["B_SOL_1"] = chemin_terre(83)
    tuiles["B_SOL_2"] = chemin_terre(84)

    # v0.41 : décor des donjons du chapitre 3, sur le sol dallé
    for n in ('Q_CORAIL', 'Q_STATUE', 'Q_MEDUSE'):
        tuiles[n + "_M"] = sur_sol(tuiles[n], tuiles["Q_SABLE_1"], tuiles["Q_DALLE"])
    for n in ('W_GLACON', 'W_STATUE', 'W_LANTERNE'):
        tuiles[n + "_M"] = sur_sol(tuiles[n], tuiles["W_NEIGE_1"], tuiles["W_GLACE"])
    for n in ('H_ENGRENAGE', 'H_PENDULE', 'H_STATUE', 'H_LAMPADAIRE'):
        tuiles[n + "_M"] = sur_sol(tuiles[n], tuiles["H_TOLE_1"], tuiles["H_PARQUET"])
    for n in ('L_CHAMPI', 'L_TOTEM', 'L_LANTERNE'):
        tuiles[n + "_M"] = sur_sol(tuiles[n], tuiles["L_MOUSSE_1"], tuiles["L_PLANCHER"])
    for n in ('I_COLONNE', 'I_STATUE', 'I_TORCHE'):
        tuiles[n + "_M"] = sur_sol(tuiles[n], tuiles["I_HERBE_1"], tuiles["I_TEMPLE"])
    for n in ('D_ROCHER', 'D_FANION', 'D_TOTEM', 'D_CERF_VOLANT', 'D_GIROUETTE', 'D_SOCLE', 'D_ETAL', 'D_CHARIOT', 'D_OS'):
        tuiles[n + "_M"] = sur_sol(tuiles[n], tuiles["D_SOL_1"], tuiles["D_DALLE"])
    # v0.37 : ponts verticaux et ponts larges (dérivés des tuiles de pont horizontales)
    tuiles["PONT_LH"] = pont_large(tuiles["PONT_H"])
    tuiles["PONT_LV"] = pont_tourne(pont_large(tuiles["PONT_H"]))
    for base in ("K_PONT_NUAGE", "J_PASSAGE", "X_PASSAGE", "G_PONT", "U_PONT", "Q_PONT", "W_PONT", "H_PASSERELLE", "L_PONT", "I_PONT", "D_PONT"):
        ponts_derives(tuiles, base)
    # v0.43 : la Geôle d'Obsidienne
    PS = p_sol(0)
    tuiles["P_SOL_1"], tuiles["P_SOL_2"], tuiles["P_FISSURE"], tuiles["P_ALLEE"] = PS, p_sol(1), p_fissure(), p_allee()
    tuiles["P_VIDE_1"], tuiles["P_VIDE_2"], tuiles["P_BORD"], tuiles["P_PONT"] = p_vide(0), p_vide(1), p_bord(), p_pont()
    ponts_derives(tuiles, "P_PONT")
    for nom, f in (("COLONNE", p_colonne), ("ECLATS", p_eclats), ("BLOC_BRISE", p_bloc_brise), ("LANTERNE", p_lanterne),
                   ("SOCLE", p_socle), ("SERRURE", p_serrure), ("CHAINES", p_chaines), ("CAGE", p_cage), ("FERS", p_fers),
                   ("STATUE", p_statue), ("STELE", p_stele), ("OEIL", p_oeil), ("REGARD", p_regard), ("BLOC", p_bloc)):
        tuiles["P_" + nom] = f(PS)
    tuiles["P_VIOLET"] = sur_sol(tuiles["D_VIOLET"], DS, PS)
    tuiles["P_CELLULE"], tuiles["P_MUR_FACE"], tuiles["P_MUR_DESSUS"], tuiles["P_DAMIER"] = p_cellule(), p_mur_face(), p_mur_dessus(), p_damier()
    tuiles["P_MARQUE"], tuiles["P_MARQUE_PLEINE"] = p_marque(PS, False), p_marque(PS, True)
    for sens in "NSEO":
        v = d_vent(sens); r = d_ravin(0); f = p_vide(0)
        tuiles["P_VENT_" + sens] = sur_sol(v, r, f)
    tuiles_masques(tuiles)                       # v0.45 : la Cité des Masques
    tuiles_livres(tuiles)                        # v0.46 : la Grande Bibliothèque
    tuiles_mine(tuiles)                          # v0.47 : Profonde-Veine
    tuiles_bambou(tuiles)                        # v0.48 : les Monts des Bambous
    tuiles_echo(tuiles)                          # v0.49 : le Vallon des Échos
    tuiles_ronce(tuiles)                         # v0.50 : le Royaume des Ronces
    tuiles_lame(tuiles)                          # v0.51 : le Champ des Lames
    tuiles_ciel(tuiles)                          # v0.52 : la montée vers la Forge
    tuiles_forge(tuiles)                         # v0.53 : la Forge des Étoiles
    tuiles_balance(tuiles)                       # v0.54 : la Cité des Balances
    tuiles_ames(tuiles)                          # v0.55 : la Prison des âmes
    tuiles_midi(tuiles)                          # v0.56 : le Quartier des Ombres volées
    tuiles_songe(tuiles)                         # v0.57 : la Maison des Songes
    M_ = tuiles["M_PARQUET_1"] if "M_PARQUET_1" in tuiles else tuiles["PARQUET_1"]                                                   # v0.67 : l'épilogue (la maison d'Angel)
    tuiles.update({"EP_TRANSAT": ri_transat(HERBE_EP), "EP_NAPPE": ri_table(HERBE_EP), "EP_LANTERNE": ri_fanal(HERBE_EP), "EP_COUSSIN": ep_coussin(M_), "EP_BOITE": ep_boite(M_), "EP_HUBLOT": ep_mur(0), "EP_PORTILLON": ep_mur(1), "EP_TRAITS": ep_mur(2)})
    tuiles_rivage(tuiles)                        # v0.66 : le Rivage
    tuiles_blanche(tuiles)                       # v0.65 : la Forêt Blanche
    tuiles_theatre(tuiles)                       # v0.64 : le Théâtre du Ciel
    tuiles_paquebot(tuiles)                      # v0.63 : le Paquebot des Nuages
    tuiles_fete(tuiles)                          # v0.62 : le Pays des Mille Fêtes
    tuiles_tribunal(tuiles)                      # v0.61 : le Grand Tribunal
    tuiles_sansloi(tuiles)                       # v0.60 : les Terres sans Loi
    tuiles_lampes(tuiles)                        # v0.59 : la Montagne des Lampes
    tuiles_jadis(tuiles)                         # v0.58 : l'École de Magie, autrefois
    tuiles_moisson(tuiles)                       # v0.44 : les Moissons d'Or
    # v0.42 : coins arrondis
    for pre, (vide_, sol_, chemin_, dalle_) in ARRONDIS.items():
        for c in ("HG", "HD", "BG", "BD"):
            tuiles["%s_RV_%s" % (pre, c)] = coin_rond(tuiles[pre + "_" + sol_], tuiles[pre + "_" + vide_], c, 7 if "H" in c else 5)
            tuiles["%s_RC_%s" % (pre, c)] = coin_rond(tuiles[pre + "_" + chemin_], tuiles[pre + "_" + sol_], c, 7)
            if dalle_: tuiles["%s_RM_%s" % (pre, c)] = coin_rond(tuiles[pre + "_" + dalle_], tuiles[pre + "_" + vide_], c, 7 if "H" in c else 5)

    # v0.23 : banques de tuiles par thème. Les tuiles propres à un thème partagent
    # les mêmes cases de la mémoire vidéo ; le jeu charge la banque du lieu.
    communes = {"R_EAU_1", "R_EAU_2", "S_ROCHER", "S_PLAQUE", "S_PLAQUE_ROCHER"}
    prefixes = BANQUES_PREFIXES
    banques = {}
    for n in NOMS:
        for theme, pre in prefixes.items():
            if n.startswith(pre) and n not in communes:
                banques.setdefault(theme, []).append(n)
    nb_communes = len(NOMS) - sum(len(v) for v in banques.values())
    plus_grande = max(len(v) for v in banques.values())
    if nb_communes + plus_grande > 224:
        raise SystemExit("trop de tuiles : %d communes + %d (banque) > 224" % (nb_communes, plus_grande))
    with open(os.path.join(RACINE, "graphismes", "decors_banques.txt"), "w") as f:
        for theme, v in banques.items():
            f.write(theme + " " + " ".join("T_" + n for n in v) + "\n")
    print("banques :", nb_communes, "tuiles communes +", plus_grande, "au plus par thème ;",
          ", ".join("%s %d" % (t, len(v)) for t, v in banques.items()))
    manquantes = [n for n in NOMS if n not in tuiles]
    if manquantes:
        raise SystemExit("tuiles manquantes : %s" % manquantes)
    bande = Image.new("RGB", (16 * len(NOMS), 16))
    for i, n in enumerate(NOMS):
        bande.paste(tuiles[n].image(), (i * 16, 0))
    bande.save(os.path.join(RACINE, "graphismes", "decors.png"))
    with open(os.path.join(RACINE, "graphismes", "decors.txt"), "w") as f:
        f.write("\n".join("T_" + n for n in NOMS) + "\n")
    with open(os.path.join(RACINE, "graphismes", "decors_anim.txt"), "w") as f:
        for rampe, groupe in ANIMEES.items():
            for c in R[rampe]:
                f.write("%s %d,%d,%d\n" % (groupe, c[0], c[1], c[2]))
    nb = len(set(bande.getdata()))
    if nb > 255:
        raise SystemExit("trop de couleurs dans les décors : %d" % nb)
    print("décors générés :", len(NOMS), "tuiles,", nb, "couleurs")


if __name__ == "__main__":
    main()
