#!/usr/bin/env python3
"""Plan du nichoir en bois : cotes, débit et dessins SVG (bibliothèque standard).

Toutes les cotes sont en millimètres. Repère :
  x : largeur, de la face sud (x=0, côté bas du toit) à la face nord (x=190) ;
  y : profondeur, de la façade est (y=0, trou d'envol) au dos ouest (y=190) ;
  z : hauteur, depuis le dessous du fond (z=0).
Le toit monopente descend vers le sud à 45° ; la pente est donc visible de face.

Usage : python tools/plan_nichoir.py        (régénère docs/plans/)
        python tools/plan_nichoir.py --check (vérifie sans écrire)
"""
import argparse
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SORTIE = ROOT / 'docs' / 'plans'

# --- Paramètres --------------------------------------------------------------
E = 25                    # épaisseur des planches (LPO : 2 cm conseillé)
INT = 140                 # fond intérieur 14 × 14 cm (charbonnière, LPO)
H_CHAMBRE = 230           # hauteur intérieure 23 cm (LPO)
TROU = 32                 # charbonnière 32 mm ; 28 mm pour réserver aux mésanges bleues
TROU_AXE = 170            # axe du trou au-dessus du dessus du fond (LPO : 17 cm)
PENTE = 45                # degrés
H_SUD = 310               # hauteur extérieure de la façade côté sud (bas du toit)
JEU_PORTE = 3             # côté sud raccourci pour pivoter sous le toit
JEU_LATERAL = 1           # jeu de la porte de chaque côté (bois qui gonfle)
Z_PIVOT = 290             # axe des vis pivots de la porte, à E/2 du bord sud
TRAPPE = (75, 155, 290, 350)  # ouverture technique en façade
MARGE_PLAQUE = 10            # la plaque de fermeture déborde de 10 tout autour
AERATION_FACADE = (145, 400)  # trous Ø8 grillagés (x, z)
AERATION_DOS = (60, 330)
Z_BLOC_HAUT = E + TROU_AXE + 45        # haut du bloc d'entrée (90 × 90 centré sur le trou)
TOIT_L, TOIT_P = 320, 250  # toit : longueur dans la pente × largeur (est-ouest)
DEBORD_SUD = 30           # débord du toit en bas de pente
PANNEAU = (274, 223, 4)   # Voltaic P110 : long, large, épaisseur
CALE_PANNEAU = 10         # entretoises sous le panneau
TRAIT_SCIE = 3
PLANCHE_L, PLANCHE_P = 2500, 195
MIN_MAGASIN = 100
COUPES = ((850, 510, 340, 150, 150, 100), (330, 330, 650))
ZONE_LIBRE_SUD = 65

EXT = INT + 2 * E                         # 190 : largeur et profondeur extérieures
Z_FOND = E                                # dessus du fond
Z_PLAFOND = Z_FOND + H_CHAMBRE            # 255 : dessous de la cloison
Z_CLOISON = Z_PLAFOND + E                 # 280 : dessus de la cloison
Z_TROU = Z_FOND + TROU_AXE                # 195
T = math.tan(math.radians(PENTE))


def z_toit(x):
    """Dessous du toit à l'abscisse x (plan passant par les arêtes hautes extérieures)."""
    return H_SUD + x * T


H_NORD = z_toit(EXT)                      # 500


def angle_ouverture_porte():
    """Angle (degrés) auquel la porte sud touche l'arête du débord sud du toit."""
    u = math.radians(PENTE)
    ex, ez = -DEBORD_SUD * math.cos(u), H_SUD - DEBORD_SUD * math.sin(u)   # arête basse du toit
    xp, zp = E / 2, Z_PIVOT
    h = z_toit(E) - JEU_PORTE
    for deg in range(0, 91):
        a = math.radians(deg)
        # point de l'arête ramené dans le repère de la porte (rotation inverse)
        dx, dz = ex - xp, ez - zp
        x = xp + dx * math.cos(a) - dz * math.sin(a)
        z = zp + dx * math.sin(a) + dz * math.cos(a)
        if 0 <= x <= E and 0 <= z <= h:
            return deg
    return 90


def x_max_porte_ouverte():
    """Abscisse maximale atteinte par le haut de la porte pendant l'ouverture."""
    xp, zp = E / 2, Z_PIVOT
    coins = [(0, H_SUD - JEU_PORTE), (E, z_toit(E) - JEU_PORTE)]
    xmax = 0
    for deg10 in range(0, angle_ouverture_porte() * 10 + 1):
        a = math.radians(deg10 / 10)
        for x, z in coins:
            xmax = max(xmax, xp + (x - xp) * math.cos(a) + (z - zp) * math.sin(a))
    return xmax


def pieces():
    """Liste des pièces finies. 'h_haute'/'h_basse' : biseau à 45° en tête."""
    return [
        dict(nom='Façade (est)', qte=1, l=EXT, h=H_NORD, ep=E,
             note=f'trapèze : {H_SUD:g} côté sud, {H_NORD:g} côté nord ; trou Ø{TROU} axe à {Z_TROU} du bas ; trappe technique et aération'),
        dict(nom='Dos (ouest)', qte=1, l=EXT, h=H_NORD, ep=E,
             note='même trapèze que la façade ; aération ; côté support, rien ne dépasse'),
        dict(nom='Côté sud (porte pivotante)', qte=1, l=INT - 2 * JEU_LATERAL, h=z_toit(E) - JEU_PORTE, ep=E,
             note=f'biseau 45° en tête : {z_toit(E) - JEU_PORTE:g} face intérieure, {H_SUD - JEU_PORTE:g} face extérieure'),
        dict(nom='Côté nord', qte=1, l=INT, h=H_NORD, ep=E,
             note=f'biseau 45° en tête : {H_NORD:g} face extérieure, {z_toit(EXT - E):g} face intérieure ; passe-câble vers la batterie'),
        dict(nom='Fond', qte=1, l=INT, h=INT, ep=E, note='4 trous Ø5 près des angles'),
        dict(nom='Cloison (plafond de la chambre)', qte=1, l=INT, h=INT, ep=E,
             note='passages caméra, micro et capteur PIR'),
        dict(nom='Toit', qte=1, l=TOIT_L, h=TOIT_P, ep=E,
             note='assemblage de deux demi-toits de 320 × 125, membrane EPDM continue'),
        dict(nom='Bloc d’entrée', qte=1, l=90, h=90, ep=E,
             note=f'trou Ø{TROU} aligné (tunnel d’entrée)'),
        dict(nom='Plaque de trappe', qte=1, l=TRAPPE[1] - TRAPPE[0] + 2 * MARGE_PLAQUE,
             h=TRAPPE[3] - TRAPPE[2] + 2 * MARGE_PLAQUE, ep=10,
             note='contreplaqué marine ou planche de 10 ; joint mousse'),
        dict(nom='Barre de fixation', qte=1, l=40, h=600, ep=E, note='vissée au milieu du dos (LPO)'),
    ]


def debit():
    """Débit magasin, traits de scie estimés et flan minimal à l'atelier."""
    return dict(flan_facade_dos=math.ceil(H_SUD + H_NORD + TRAIT_SCIE * math.sqrt(2)),
                coupes=COUPES, chutes=tuple(PLANCHE_L - sum(c) - len(c)*TRAIT_SCIE for c in COUPES),
                planche_toit=(TOIT_L, TOIT_P), barre=(40, 600), plaque_10mm=(100, 80))


def verifications():
    """Contrôles chiffrés : retourne une liste de (libellé, ok, détail)."""
    res = []
    res.append(('Fond intérieur ≥ 12 × 12 cm (LPO)', INT >= 120, f'{INT} × {INT}'))
    res.append(('Hauteur intérieure 23 cm (LPO)', Z_PLAFOND - Z_FOND == 230, f'{Z_PLAFOND - Z_FOND}'))
    bas_trou = Z_TROU - TROU / 2 - Z_FOND
    res.append(('Bas du trou ≥ 15 cm au-dessus du fond (LPO)', bas_trou >= 150, f'{bas_trou:g}'))
    res.append(('Trou sous la cloison', Z_TROU + TROU / 2 < Z_PLAFOND - 20,
                f'haut du trou {Z_TROU + TROU / 2:g}, cloison {Z_PLAFOND}'))
    res.append(('Trou dans la façade côté sud (hauteur mini)', Z_TROU + TROU / 2 < H_SUD, ''))
    tech_sud = z_toit(E) - Z_CLOISON
    res.append(('Compartiment technique ≥ 40 mm au point bas', tech_sud >= 40, f'{tech_sud:g}'))
    res.append(('Pivot de la porte entre cloison et toit', Z_CLOISON < Z_PIVOT < H_SUD - JEU_PORTE - 10,
                f'pivot {Z_PIVOT}, cloison {Z_CLOISON}, haut de porte {H_SUD - JEU_PORTE}'))
    x1, x2, z1, z2 = TRAPPE
    res.append(('Trappe technique en façade, au-dessus de la cloison, ≥ 25 de bois sous le toit',
                E < x1 < x2 < EXT - E and z1 > Z_CLOISON + 5 and z2 <= z_toit(x1) - 25,
                f'{x2 - x1} × {z2 - z1}, haut {z2}, toit à {z_toit(x1):g} au-dessus'))
    m = MARGE_PLAQUE
    res.append(('Plaque de trappe sous le débord du toit et au-dessus du bloc d’entrée',
                z2 + m <= z_toit(x1 - m) - 10 and z1 - m > Z_BLOC_HAUT and x2 + m <= EXT,
                f'plaque {x2 - x1 + 2 * m} × {z2 - z1 + 2 * m}, de x {x1 - m} à {x2 + m}, z {z1 - m} à {z2 + m}'))
    xm = x_max_porte_ouverte()
    for nom, (xa, za) in {'de la façade': AERATION_FACADE, 'du dos': AERATION_DOS}.items():
        ok = E + 4 < xa < EXT - E - 4 and Z_CLOISON + 4 < za < z_toit(xa) - 15
        if nom == 'de la façade':
            ok = ok and not (x1 - m - 4 < xa < x2 + m + 4 and z1 - m - 4 < za < z2 + m + 4)
        res.append((f'Aération Ø8 {nom} dans le compartiment, sous le toit', ok, f'x {xa}, z {za}'))
    res.append(('Trappe et plaque hors de la zone balayée par la porte', x1 - m > xm + 5,
                f'porte jusqu’à x {xm:.1f}, plaque dès x {x1 - m}'))
    a = angle_ouverture_porte()
    res.append(('Porte ouvrable d’au moins 60°', a >= 60, f'butée sur le débord du toit vers {a}°'))
    pente_box = EXT / math.cos(math.radians(PENTE))
    debord_nord = TOIT_L - DEBORD_SUD - pente_box
    res.append(('Toit couvre la boîte dans la pente', debord_nord >= 10,
                f'longueur boîte {pente_box:.1f}, débords sud {DEBORD_SUD} / nord {debord_nord:.1f}'))
    res.append(('Toit déborde à l’est et à l’ouest', TOIT_P > EXT, f'{(TOIT_P - EXT) / 2:g} de chaque côté'))
    ml, mp = (TOIT_L - PANNEAU[0]) / 2, (TOIT_P - PANNEAU[1]) / 2
    res.append(('Panneau P110 entièrement sur le toit', ml >= 10 and mp >= 10,
                f'marges {ml:g} (pente) et {mp:g} (largeur)'))
    d = debit()
    res.append(('Débit magasin : deux planches et minimum 100 mm',
                len(COUPES) == 2 and all(n >= MIN_MAGASIN for c in COUPES for n in c)
                and all(n >= 0 for n in d['chutes']), str(d['chutes'])))
    res.append(('Débit atelier : toutes les pièces tiennent dans les flans',
                PLANCHE_P >= EXT and COUPES[0][0] >= d['flan_facade_dos']
                and COUPES[0][1] >= H_NORD and COUPES[0][2] >= z_toit(E)-JEU_PORTE
                and min(COUPES[0][3:5]) >= INT and COUPES[0][5] >= 90
                and min(COUPES[1][:2]) >= TOIT_L and PLANCHE_P >= TOIT_P/2
                and COUPES[1][2] >= 600, 'flans magasin confirmés'))
    res.append(('Zone libre au sud du compartiment', ZONE_LIBRE_SUD >= xm + 5,
                f'{ZONE_LIBRE_SUD} mm ; balayage {xm:.1f} mm'))
    return res


# --- Dessins SVG ------------------------------------------------------------
# Les gabarits sont versionnés avec le générateur ; cotes issues des paramètres.
GABARITS = {
    'vue-facade.svg': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 665"><rect width="720" height="665" fill="#fff"/><g font-family="sans-serif" font-size="12" fill="#222"><text x="20" y="25" font-size="17" font-weight="bold">Façade est — bois {e} mm</text><g transform="translate(100 590) scale(1 -1)"><polygon points="0,0 {ext},0 {ext},{hn} 0,{hs}" fill="#e8cfa0" stroke="#674a2c"/><rect x="{e}" y="0" width="{inner}" height="{e}" fill="none" stroke="#674a2c" stroke-dasharray="4 3"/><rect x="{e}" y="{zp}" width="{inner}" height="{e}" fill="none" stroke="#674a2c" stroke-dasharray="4 3"/><line x1="{e}" y1="{zf}" x2="{e}" y2="{zp}" stroke="#674a2c" stroke-dasharray="4 3"/><line x1="{ix}" y1="{zf}" x2="{ix}" y2="{zp}" stroke="#674a2c" stroke-dasharray="4 3"/><rect x="{bx}" y="{bz}" width="90" height="90" fill="#e8cfa0" stroke="#674a2c"/><circle cx="{cx}" cy="{zt}" r="{r}" fill="#fff" stroke="#674a2c"/><rect x="{px}" y="{pz}" width="{pw}" height="{ph}" fill="#e8cfa0" stroke="#674a2c"/><rect x="{t1}" y="{t3}" width="{tw}" height="{th}" fill="none" stroke="#674a2c" stroke-dasharray="4 3"/><circle cx="{avx}" cy="{avz}" r="4" fill="#fff" stroke="#674a2c"/><circle cx="{pivotx}" cy="{pivotz}" r="2" fill="#a33b2d"/><g transform="translate({roofx} {roofz}) rotate(45)"><rect x="0" y="0" width="{tl}" height="{e}" fill="#e8cfa0" stroke="#674a2c"/><rect x="{ml}" y="{off}" width="{panl}" height="4" fill="#25456b" stroke="#111"/></g></g><line x1="100" y1="610" x2="290" y2="610" stroke="#a33b2d"/><text x="195" y="628" text-anchor="middle">{ext} mm</text><line x1="70" y1="590" x2="70" y2="280" stroke="#a33b2d"/><text x="62" y="435" text-anchor="end">{hs} mm</text><line x1="320" y1="590" x2="320" y2="90" stroke="#a33b2d"/><text x="330" y="340" >{hn} mm</text><text x="382" y="120" >Toit {tl} × {tp} · pente 45°</text><text x="382" y="144" >Bois massif non traité : {e} mm</text><text x="382" y="168" >Chambre {inner} × {inner} × {hch}</text><text x="382" y="192" >Fond z=0 à {zf} ; cloison z={zp} à {zc}</text><text x="382" y="216" >Pivot x={pivotx} ; z={pivotz}</text><text x="382" y="240" >Trou Ø{hole} : x={cx} ; z={zt}</text><text x="382" y="264" >Bloc 90 × 90, centré sur le trou</text><text x="382" y="288" >Trappe {tw} × {th} : x={t1} ; z={t3}</text><text x="382" y="312" >Plaque {pw} × {ph} × 10</text><text x="382" y="336" >Aération Ø8 : x={avx} ; z={avz}</text><text x="382" y="370" >Origine : bord sud, dessous du fond</text><text x="382" y="394" >x vers le nord, z vers le haut</text><text x="20" y="651" >Sud (bas du toit) à gauche · Nord à droite · Cotes en mm · Ne pas imprimer à l’échelle</text></g></svg>
""",
    'vue-dos.svg': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 665"><rect width="720" height="665" fill="#fff"/><g font-family="sans-serif" font-size="12" fill="#222"><text x="20" y="25" font-size="17" font-weight="bold">Dos ouest — bois {e} mm</text><g transform="translate(100 590) scale(1 -1)"><polygon points="0,0 {ext},0 {ext},{hn} 0,{hs}" fill="#e8cfa0" stroke="#674a2c"/><rect x="{e}" y="0" width="{inner}" height="{e}" fill="none" stroke="#674a2c" stroke-dasharray="4 3"/><rect x="{e}" y="{zp}" width="{inner}" height="{e}" fill="none" stroke="#674a2c" stroke-dasharray="4 3"/><line x1="{e}" y1="{zf}" x2="{e}" y2="{zp}" stroke="#674a2c" stroke-dasharray="4 3"/><line x1="{ix}" y1="{zf}" x2="{ix}" y2="{zp}" stroke="#674a2c" stroke-dasharray="4 3"/><circle cx="{dx}" cy="{dz}" r="4" fill="#fff" stroke="#674a2c"/><circle cx="{pivotx}" cy="{pivotz}" r="2" fill="#a33b2d"/><g transform="translate({roofx} {roofz}) rotate(45)"><rect x="0" y="0" width="{tl}" height="{e}" fill="#e8cfa0" stroke="#674a2c"/><rect x="{ml}" y="{off}" width="{panl}" height="4" fill="#25456b" stroke="#111"/></g></g><line x1="100" y1="610" x2="290" y2="610" stroke="#a33b2d"/><text x="195" y="628" text-anchor="middle">{ext} mm</text><line x1="70" y1="590" x2="70" y2="280" stroke="#a33b2d"/><text x="62" y="435" text-anchor="end">{hs} mm</text><line x1="320" y1="590" x2="320" y2="90" stroke="#a33b2d"/><text x="330" y="340" >{hn} mm</text><text x="382" y="120" >Toit {tl} × {tp} · pente 45°</text><text x="382" y="144" >Bois massif non traité : {e} mm</text><text x="382" y="168" >Chambre {inner} × {inner} × {hch}</text><text x="382" y="192" >Fond z=0 à {zf} ; cloison z={zp} à {zc}</text><text x="382" y="216" >Pivot x={pivotx} ; z={pivotz}</text><text x="382" y="240" >Aération Ø8 : x={dx} ; z={dz}</text><text x="382" y="264" >Barre centrale 40 × 600 × {e}</text><text x="382" y="370" >Origine : bord sud, dessous du fond</text><text x="382" y="394" >x vers le nord, z vers le haut</text><text x="20" y="651" >Sud (bas du toit) à gauche · Nord à droite · Cotes en mm · Ne pas imprimer à l’échelle</text></g></svg>
""",
    'debit.svg': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 510"><rect width="900" height="510" fill="#fff"/><g font-family="sans-serif" font-size="12" fill="#222"><text x="20" y="25" font-size="17" font-weight="bold">Débit atelier — pièces finies, bois {e} mm</text><text x="20" y="51" >Flan magasin 850 × 195 : refendre à {ext} ; deux trapèzes tête-bêche (minimum {flan} mm).</text><g transform="translate(30 70) scale(.8)"><polygon points="0,0 {hs},0 {hn},{ext} 0,{ext}" fill="#e8cfa0" stroke="#674a2c"/><polygon points="314.25,0 814.25,0 814.25,{ext} 504.25,{ext}" fill="#e8cfa0" stroke="#674a2c"/><text x="100" y="95" >Façade</text><text x="650" y="95" >Dos</text></g><text x="30" y="245" >Hauteurs {hs}/{hn} · largeur {ext} · écart entre traits ≈ 4,25 mm (scie 3 mm à 45°)</text><g transform="translate(30 270) scale(.36)"><rect x="0" y="0" width="{hn}" height="{inner}" fill="#e8cfa0" stroke="#674a2c"/><rect x="515" y="0" width="{southh}" height="{doorw}" fill="#e8cfa0" stroke="#674a2c"/><rect x="862" y="0" width="{inner}" height="{inner}" fill="#e8cfa0" stroke="#674a2c"/><rect x="1017" y="0" width="{inner}" height="{inner}" fill="#e8cfa0" stroke="#674a2c"/><rect x="1172" y="0" width="90" height="90" fill="#e8cfa0" stroke="#674a2c"/><rect x="1277" y="0" width="600" height="40" fill="#e8cfa0" stroke="#674a2c"/></g><text x="30" y="340" >Nord {inner} × {hn}       Sud {doorw} × {southh}       Fond et cloison {inner} × {inner}       Bloc 90 × 90       Barre 40 × 600</text><g transform="translate(30 365) scale(.35)"><rect x="0" y="0" width="{tl}" height="{half}" fill="#e8cfa0" stroke="#674a2c"/><rect x="335" y="0" width="{tl}" height="{half}" fill="#e8cfa0" stroke="#674a2c"/><rect x="670" y="0" width="100" height="80" fill="#e8cfa0" stroke="#674a2c"/></g><text x="30" y="433" >Deux demi-toits {tl} × {half} ; assemblage {tl} × {tp} · Plaque de trappe 100 × 80 × 10 (hors planches)</text><text x="30" y="475" >Biseaux en tête : nord {hn}/{northlow}, sud {southh}/{southlow}, sur épaisseur {e}. Cotes en mm.</text></g></svg>
""",
    'cloison.svg': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 550 350"><rect width="550" height="350" fill="#fff"/><g font-family="sans-serif" font-size="12" fill="#222"><text x="20" y="25" font-size="17" font-weight="bold">Cloison technique — {inner} × {inner} × {e} mm</text><g transform="translate(40 65)"><rect x="0" y="0" width="{inner}" height="{inner}" fill="#e8cfa0" stroke="#674a2c"/><rect x="0" y="0" width="{localzone}" height="{inner}" fill="#f5d6c9" stroke="#a33b2d" stroke-dasharray="4 3"/><circle cx="70" cy="70" r="7" fill="#fff" stroke="#674a2c"/><circle cx="95" cy="105" r="6" fill="#fff" stroke="#674a2c"/><circle cx="115" cy="15" r="2" fill="#fff" stroke="#674a2c"/></g><text x="40" y="55" >Sud → Nord</text><text x="40" y="225" >{inner} mm</text><text x="215" y="80" >Épaisseur {e} ; dessous z={zp}, dessus z={zc}</text><text x="215" y="106" >Bande sud libre : {localzone} mm sur la cloison</text><text x="215" y="132" >soit x &lt; {zone} mm depuis l’extérieur.</text><text x="215" y="158" >Objectif Ø14 indicatif (centre).</text><text x="215" y="184" >PIR et micro : positions indicatives.</text><text x="215" y="210" >Percer après réception et essai du matériel.</text><text x="40" y="270" >Vérifier le champ de l’objectif et l’absence d’obstruction par le bois.</text><text x="40" y="300" >Aucun câble ni pointe dans la chambre ; capteur et objectif affleurants.</text></g></svg>
""",
    'toit.svg': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 390"><rect width="650" height="390" fill="#fff"/><g font-family="sans-serif" font-size="12" fill="#222"><text x="20" y="25" font-size="17" font-weight="bold">Toit — {tl} × {tp} × {e} mm</text><g transform="translate(40 65)"><rect x="0" y="0" width="{tl}" height="{tp}" fill="#e8cfa0" stroke="#674a2c"/><line x1="0" y1="{half}" x2="{tl}" y2="{half}" stroke="#674a2c" stroke-dasharray="5 3"/><rect x="{ml}" y="{mp}" width="{panl}" height="{panp}" fill="#25456b" fill-opacity=".72" stroke="#111"/><text x="160" y="115" text-anchor="middle" fill="#fff">P110 {panl} × {panp}</text><text x="160" y="137" text-anchor="middle" fill="#fff">joint des demi-toits</text></g><text x="40" y="55" >Sud → Nord · longueur dans la pente</text><text x="390" y="85" >Deux pièces {tl} × {half}</text><text x="390" y="110" >Épaisseur {e} mm</text><text x="390" y="135" >Marges panneau {ml} / {mp} mm</text><text x="390" y="160" >Cales {cal} mm</text><text x="390" y="185" >Membrane EPDM continue</text><text x="390" y="210" >Débords latéraux 30 mm</text><text x="390" y="235" >Sud 30 ; nord ≈21,3 mm</text><text x="40" y="345" >{tl} mm dans la pente · {tp} mm de large · inclinaison 45°</text></g></svg>
""",
    'cotes.svg': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 650"><rect width="700" height="650" fill="#fff"/><g font-family="sans-serif" font-size="12" fill="#222"><text x="20" y="25" font-size="17" font-weight="bold">Côtés nord et sud — bois {e} mm</text><g transform="translate(60 555) scale(1 -1)"><rect x="0" y="0" width="{inner}" height="{hn}" fill="#e8cfa0" stroke="#674a2c"/><rect x="200" y="0" width="{doorw}" height="{southh}" fill="#e8cfa0" stroke="#674a2c"/><line x1="0" y1="{northlow}" x2="{inner}" y2="{northlow}" stroke="#a33b2d" stroke-dasharray="4 3"/><line x1="200" y1="{southlow}" x2="338" y2="{southlow}" stroke="#a33b2d" stroke-dasharray="4 3"/><circle cx="70" cy="350" r="6.25" fill="#fff" stroke="#674a2c"/><line x1="200" y1="{pivotz}" x2="338" y2="{pivotz}" stroke="#a33b2d" stroke-dasharray="4 3"/></g><text x="60" y="580" >Nord {inner} × {hn}</text><text x="260" y="580" >Sud {doorw} × {southh}</text><text x="420" y="85" >Biseaux en tête, 45° :</text><g transform="translate(450 165) scale(2 -2)"><polygon points="0,0 {e},0 {e},50 0,25" fill="#e8cfa0" stroke="#674a2c"/></g><text x="420" y="190" >Différence de hauteur : {e} mm</text><text x="420" y="225" >Nord : extérieur {hn}, intérieur {northlow}</text><text x="420" y="250" >Sud : extérieur {southlow}, intérieur {southh}</text><text x="420" y="285" >Pivots z={pivotz} ; x={pivotx}</text><text x="420" y="310" >Jeu latéral 1 mm de chaque côté</text><text x="420" y="335" >Jeu vertical 3 mm</text><text x="420" y="360" >Ouverture théorique ≈{angle}°</text><text x="420" y="385" >Nord : PG7, Ø12,5 vers z=350</text><text x="60" y="625" >Vues de face des pièces avant montage, lignes pointillées = biseau / pivot. Cotes en mm.</text></g></svg>
""",
    'debit-magasin-25mm.svg': """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 355"><rect width="1000" height="355" fill="#171717"/><g font-family="sans-serif"><text x="30" y="35" fill="white" font-size="24" font-weight="bold">Débit magasin — 2 planches 2500 × 195 × 25 mm</text><text x="30" y="75" fill="white" font-size="20" font-weight="bold">Planche 1</text><rect x="30" y="90" width="317.6" height="44" rx="3" fill="#e6bf91"/><text x="189.8" y="117" fill="#211c16" font-size="17" font-weight="bold" text-anchor="middle">850</text><text x="189.8" y="153" fill="white" font-size="13" text-anchor="middle">Façade/dos</text><rect x="350.728" y="90" width="189.76" height="44" rx="3" fill="#c79565"/><text x="446.608" y="117" fill="#211c16" font-size="17" font-weight="bold" text-anchor="middle">510</text><text x="446.608" y="153" fill="white" font-size="13" text-anchor="middle">Nord</text><rect x="543.616" y="90" width="125.84" height="44" rx="3" fill="#e6bf91"/><text x="607.536" y="117" fill="#211c16" font-size="17" font-weight="bold" text-anchor="middle">340</text><text x="607.536" y="153" fill="white" font-size="13" text-anchor="middle">Sud</text><rect x="672.584" y="90" width="54.4" height="44" rx="3" fill="#c79565"/><text x="700.784" y="117" fill="#211c16" font-size="12" font-weight="bold" text-anchor="middle">150</text><text x="700.784" y="153" fill="white" font-size="10" text-anchor="middle">Fond</text><rect x="730.112" y="90" width="54.4" height="44" rx="3" fill="#e6bf91"/><text x="758.312" y="117" fill="#211c16" font-size="12" font-weight="bold" text-anchor="middle">150</text><text x="758.312" y="153" fill="white" font-size="10" text-anchor="middle">Cloison</text><rect x="787.64" y="90" width="35.6" height="44" rx="3" fill="#c79565"/><text x="806.4399999999999" y="117" fill="#211c16" font-size="12" font-weight="bold" text-anchor="middle">100</text><text x="806.4399999999999" y="153" fill="white" font-size="10" text-anchor="middle">Bloc</text><rect x="826.3679999999999" y="90" width="141.632" height="44" rx="3" fill="#b8b8b8"/><text x="898.184" y="117" fill="#211c16" font-size="17" font-weight="bold" text-anchor="middle">≈{reserve1}</text><text x="898.184" y="153" fill="white" font-size="13" text-anchor="middle">Réserve</text><text x="30" y="195" fill="white" font-size="20" font-weight="bold">Planche 2</text><rect x="30" y="210" width="122.08" height="44" rx="3" fill="#e6bf91"/><text x="92.03999999999999" y="237" fill="#211c16" font-size="17" font-weight="bold" text-anchor="middle">330</text><text x="92.03999999999999" y="273" fill="white" font-size="13" text-anchor="middle">Demi-toit</text><rect x="155.208" y="210" width="122.08" height="44" rx="3" fill="#c79565"/><text x="217.248" y="237" fill="#211c16" font-size="17" font-weight="bold" text-anchor="middle">330</text><text x="217.248" y="273" fill="white" font-size="13" text-anchor="middle">Demi-toit</text><rect x="280.416" y="210" width="242.4" height="44" rx="3" fill="#e6bf91"/><text x="402.616" y="237" fill="#211c16" font-size="17" font-weight="bold" text-anchor="middle">650</text><text x="402.616" y="273" fill="white" font-size="13" text-anchor="middle">Fixation</text><rect x="525.944" y="210" width="442.056" height="44" rx="3" fill="#b8b8b8"/><text x="747.972" y="237" fill="#211c16" font-size="17" font-weight="bold" text-anchor="middle">≈{reserve2}</text><text x="747.972" y="273" fill="white" font-size="13" text-anchor="middle">Réserve</text><text x="30" y="330" fill="#ddd" font-size="16">Largeur complète 195 mm · Minimum 100 mm · Traits de scie estimés à 3 mm · Garder les chutes</text></g></svg>
""",
}


def fichiers():
    valeurs = dict(
        e=E,
        ext=EXT,
        hs=H_SUD,
        hn=round(H_NORD),
        inner=INT,
        hch=H_CHAMBRE,
        zf=Z_FOND,
        zp=Z_PLAFOND,
        zc=Z_CLOISON,
        zt=Z_TROU,
        cx=EXT//2,
        r=TROU//2,
        hole=TROU,
        ix=EXT-E,
        t1=TRAPPE[0],
        t3=TRAPPE[2],
        tw=TRAPPE[1]-TRAPPE[0],
        th=TRAPPE[3]-TRAPPE[2],
        px=TRAPPE[0]-MARGE_PLAQUE,
        pz=TRAPPE[2]-MARGE_PLAQUE,
        pw=TRAPPE[1]-TRAPPE[0]+2*MARGE_PLAQUE,
        ph=TRAPPE[3]-TRAPPE[2]+2*MARGE_PLAQUE,
        bx=EXT//2-45,
        bz=Z_TROU-45,
        avx=AERATION_FACADE[0],
        avz=AERATION_FACADE[1],
        dx=AERATION_DOS[0],
        dz=AERATION_DOS[1],
        pivotx=E/2,
        pivotz=Z_PIVOT,
        southh=round(z_toit(E)-JEU_PORTE),
        southlow=H_SUD-JEU_PORTE,
        northlow=round(z_toit(EXT-E)),
        doorw=INT-2*JEU_LATERAL,
        tl=TOIT_L,
        tp=TOIT_P,
        half=TOIT_P//2,
        flan=debit()['flan_facade_dos'],
        zone=ZONE_LIBRE_SUD,
        localzone=ZONE_LIBRE_SUD-E,
        ml=(TOIT_L-PANNEAU[0])//2,
        mp=(TOIT_P-PANNEAU[1])/2,
        panl=PANNEAU[0],
        panp=PANNEAU[1],
        cal=CALE_PANNEAU,
        off=E+CALE_PANNEAU,
        roofx=f'{-DEBORD_SUD/math.sqrt(2):.1f}',
        roofz=f'{H_SUD-DEBORD_SUD/math.sqrt(2):.1f}',
        angle=angle_ouverture_porte(),
        reserve1=debit()['chutes'][0],
        reserve2=debit()['chutes'][1],
    )
    return {nom: gabarit.format(**valeurs) for nom, gabarit in GABARITS.items()}


def vue_facade():
    return fichiers()['vue-facade.svg']


def vue_debit():
    return fichiers()['debit.svg']


def vue_cloison():
    return fichiers()['cloison.svg']


def vue_toit():
    return fichiers()['toit.svg']


def main():
    ap = argparse.ArgumentParser(description='Plan du nichoir en bois')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    ko = [v for v in verifications() if not v[1]]
    for lib, ok, det in verifications():
        print(('OK ' if ok else 'KO ') + lib + (f' — {det}' if det else ''))
    print('Débit :', debit())
    ecart = []
    for nom, contenu in fichiers().items():
        f = SORTIE / nom
        if a.check:
            if not f.exists() or f.read_text(encoding='utf-8') != contenu:
                ecart.append(nom)
        else:
            SORTIE.mkdir(parents=True, exist_ok=True)
            f.write_text(contenu, encoding='utf-8')
    if ecart:
        print('SVG à régénérer :', ', '.join(ecart))
    sys.exit(1 if ko or ecart else 0)


if __name__ == '__main__':
    main()
