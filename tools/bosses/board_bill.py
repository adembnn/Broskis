"""Assemble les planches de Big Bill Tornado à partir des rendus Blender et des captures du vrai moteur.

    python tools/bosses/board_bill.py
(après  blender --background --python tools/bosses/concept_bill.py  et  node tools/bosses/phone-check.mjs bill-concept)
"""
import os
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
D = os.path.join(REPO, "reports", "bosses", "design", "bill")
R = os.path.join(D, "_renders")
M = os.path.join(REPO, "reports", "bosses", "moteur", "bill-concept")
INK, PAPER, GOLD, SAND, MUTED = (30, 23, 20), (247, 238, 222), (242, 188, 60), (238, 224, 196), (190, 175, 160)
F = "C:/Windows/Fonts/"


def font(name, size):
    return ImageFont.truetype(F + name, size)


H1, H2, TX, SM = font("bahnschrift.ttf", 40), font("bahnschrift.ttf", 30), font("segoeui.ttf", 22), font("segoeui.ttf", 18)
BIG = font("bahnschrift.ttf", 120)


def fit(path, w=None, h=None):
    im = Image.open(path).convert("RGBA")
    if w and h:
        s = min(w / im.width, h / im.height)
    else:
        s = (w / im.width) if w else (h / im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def silhouette(path, h):
    """Silhouette pleine (alpha du rendu transparent), recadrée, à la hauteur demandée en pixels."""
    im = Image.open(path).convert("RGBA")
    a = im.split()[3].point(lambda v: 255 if v > 40 else 0)
    box = a.getbbox()
    a = a.crop(box)
    s = h / a.height
    a = a.resize((max(1, int(a.width * s)), h), Image.LANCZOS)
    out = Image.new("RGBA", a.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", a.size, INK + (255,)), (0, 0), a)
    return out


def header(img, title, sub):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, img.width, 120), fill=INK)
    d.text((32, 18), title, font=H1, fill=GOLD)
    d.text((32, 72), sub, font=TX, fill=PAPER)


DIRS = {
    "A": ("THE TIRE", "cercle", "Un tonneau de force. Sa ceinture EST un pneu à enjoliveur.",
          "Rond = sympathique : le défaut de Gary revient (« mignon »)."),
    "B": ("THE TORNADO", "triangle inversé", "Torse énorme, petites jambes, bras de gorille, banane argent.",
          "Recommandé : menace de loin, drôle de près, fait pour tourner."),
    "C": ("THE SHOP", "carré", "Le patron en bleu de travail rouge boutonné. Un frigo qui marche.",
          "Lisible mais raide : on lit un uniforme avant un catcheur."),
}


def board_abc():
    W = 2400
    rowh = 520
    img = Image.new("RGB", (W, 120 + 3 * rowh + 1100), PAPER)
    header(img, "Big Bill Tornado · 3 directions en 3D sur le squelette du jeu · rien de visuel n'est retenu",
           "Même échelle pour les trois (2,1 fois la hauteur du héros) · face, trois-quarts, dos · à droite : silhouette pleine à 110 px et 60 px (taille réelle sur téléphone), et de dos")
    d = ImageDraw.Draw(img)
    for i, (k, (name, shape, line, verdict)) in enumerate(DIRS.items()):
        y = 120 + i * rowh
        if k == "B":
            d.rectangle((0, y, W, y + rowh), fill=(252, 228, 196))
        d.text((30, y + 20), k, font=BIG, fill=INK)
        d.text((30, y + 160), name, font=H2, fill=INK)
        d.text((30, y + 200), f"forme : {shape}", font=TX, fill=(120, 90, 70))
        yy = y + 240
        for chunk in _wrap(line, 30):
            d.text((30, yy), chunk, font=TX, fill=INK)
            yy += 28
        yy += 10
        for chunk in _wrap(verdict, 30):
            d.text((30, yy), chunk, font=TX, fill=(178, 58, 46) if k == "B" else (110, 100, 95))
            yy += 28
        x = 400
        for v in ("front", "three4", "back"):
            im = fit(os.path.join(R, f"{k}_{v}.png"), h=rowh - 20)
            img.paste(im, (x, y + 10), im)
            x += im.width + 6
        # tests de silhouette
        sx = x + 30
        d.text((sx, y + 20), "silhouette", font=SM, fill=(120, 90, 70))
        for hh, lab, src in ((110, "110 px", "front"), (60, "60 px", "front"), (110, "dos", "back")):
            s = silhouette(os.path.join(R, f"{k}_sil_{src}.png"), hh)
            img.paste(s, (sx, y + 60 + (110 - hh)), s)
            d.text((sx, y + 180), lab, font=SM, fill=(120, 90, 70))
            sx += s.width + 26
    # rangée d'alignement
    y = 120 + 3 * rowh
    d.rectangle((0, y, W, y + 1100), fill=(244, 230, 206))
    d.text((30, y + 16), "Alignement à l'échelle : le héros (gabarit KayKit du jeu, en bleu) puis A, B, C", font=H2, fill=INK)
    lu = fit(os.path.join(R, "lineup.png"), w=W - 60)
    img.paste(lu, (30, y + 60), lu)
    k = lu.width / 1800
    for x, lab in ((0.0, "héros · 1,0"), (3.9, "A · 2,1"), (8.4, "B · 2,1"), (13.4, "C · 2,1")):
        px = 900 + (x - 7.0) * 1800 / 18.5
        d.text((30 + px * k - 40, y + 60 + lu.height - 20), lab, font=H2, fill=INK)
    out = os.path.join(D, "planche-ABC.png")
    img.save(out)
    print("->", out)


def _wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def board_dev():
    W = 2400
    img = Image.new("RGB", (W, 120 + 810 + 810 + 560), PAPER)
    header(img, "Big Bill Tornado · direction B poussée · poses clés sur le squelette du jeu · rien de visuel n'est retenu",
           "Airplane Spin (phase 1) et transition de phase · en bas : un GLB de concept chargé dans le VRAI moteur, téléphone 915×412, caméra de combat normale")
    d = ImageDraw.Draw(img)
    row1 = [("pose_spin_wind", "1 · ALERTE 1,0 s : cercle orange au sol, flèches qui tournent ; il s'enroule, bras écartés, sourire de champion"),
            ("pose_spin", "2 · AIRPLANE SPIN : 2,5 s de rotation, aspire chaises, canettes, cônes (et les bots) ; lâcher en éventail = fenêtre de parade"),
            ("pose_dizzy", "3 · ÉTOURDI 2 s : il chancelle, yeux en spirale, banane effondrée ; il prend le double")]
    row2 = [("pose_rip", "4 · TRANSITION (50 %) : il arrache la corde du haut, le tendeur saute ; vapeur, rugissement"),
            ("pose_lasso", "5 · PHASE 2 : banane défaite, bretelle cassée, la corde devient un lasso qui te tire vers lui")]
    for r, row in enumerate((row1, row2)):
        y = 120 + r * 810
        x = 20
        cw = (W - 40) // 3
        for name, cap in row:
            im = fit(os.path.join(R, name + ".png"), w=cw - 12)
            img.paste(im, (x, y + 10), im)
            yy = y + 10 + im.height + 6
            for chunk in _wrap(cap, 62):
                d.text((x + 6, yy), chunk, font=SM, fill=INK)
                yy += 24
            x += cw
        if r == 1:
            # le mot de Nigel et la règle lisible du combat
            tx = 20 + 2 * cw + 10
            lines = ["Ce que le joueur apprend :", "", "phase 1 : te déplacer hors du cercle,", "parer AU LÂCHER (renvoi sur Bill),",
                     "frapper pendant les 2 s d'étourdi.", "", "phase 2 : la corde balaie au ras du sol", "pendant le spin : SAUTER (corde à sauter),",
                     "parer le lasso = Bill trébuche.", "", "Nigel : « Bill! That rope is RENTED! »"]
            yy = y + 30
            for l in lines:
                d.text((tx, yy), l, font=TX, fill=INK if not l.startswith("Nigel") else (178, 58, 46))
                yy += 32
    y = 120 + 2 * 810
    d.rectangle((0, y, W, y + 560), fill=INK)
    d.text((30, y + 14), "Vrai moteur (Three.js), téléphone en paysage, GLB de concept à 2,1 × le héros, clips KayKit du jeu", font=H2, fill=GOLD)
    caps = ["De loin : la silhouette en V et la banane blanche se lisent ; il domine le héros.",
            "De près : la tête sort du cadre (sous la carte du boss) : il faudra reculer la caméra en duel de boss.",
            "Risque vu au 1er essai : les contours des pièces qui se chevauchent font des taches sombres. Le modèle final sera UN seul mesh skinné."]
    x = 20
    for i, (f, cap) in enumerate(zip(("phone-0.png", "phone-1.png", "phone-3.png"), caps)):
        p = os.path.join(M, f)
        if not os.path.exists(p):
            continue
        im = fit(p, w=(W - 60) // 3)
        img.paste(im, (x, y + 64), im)
        yy = y + 70 + im.height
        for chunk in _wrap(cap, 62):
            d.text((x + 4, yy), chunk, font=SM, fill=PAPER)
            yy += 24
        x += im.width + 10
    out = os.path.join(D, "planche-B-poses-moteur.png")
    img.save(out)
    print("->", out)


board_abc()
board_dev()
