"""Assemble les planches de Captain Keelhaul à partir des rendus Blender (concept_keelhaul.py).

    python tools/bosses/planche_keelhaul.py
Sorties : reports/bosses/design/keelhaul/planche-ABC.png et planche-C-developpement.png
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "..", "reports", "bosses", "design", "keelhaul")
R_ = os.path.join(D, "_rendus")
INK = (36, 22, 26)
PAPER = (246, 236, 214)
GOLD = (240, 190, 70)
RED = (214, 72, 62)
FONT = "C:/Windows/Fonts/"


def F(size, bold=True, impact=False):
    name = "impact.ttf" if impact else ("arialbd.ttf" if bold else "arial.ttf")
    return ImageFont.truetype(FONT + name, size)


def save(im, name):
    """PNG en palette de 256 couleurs : le rendu toon est en aplats, la planche pèse 3 à 4 fois moins."""
    im.convert("RGB").quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(
        os.path.join(D, name), optimize=True)


def img(name):
    return Image.open(os.path.join(R_, name)).convert("RGBA")


def fit(im, w, h=None):
    if h is None:
        h = int(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)


def header(W, title, sub, h=120):
    im = Image.new("RGB", (W, h), INK)
    d = ImageDraw.Draw(im)
    d.text((34, 18), title, font=F(44), fill=GOLD)
    d.text((36, 74), sub, font=F(24, False), fill=PAPER)
    return im


def label(d, xy, text, size=26, fill=INK, bold=True):
    d.text(xy, text, font=F(size, bold), fill=fill)


# ------------------------------------------------------------------ HUD du téléphone (calque de test, pas le vrai HUD)
def hud(im, boss_name="CAPTAIN KEELHAUL", hp=0.72):
    W, H = im.size
    k = W / 915
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    def c(x, y, r, fill, outline=None, w=0):
        d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=fill, outline=outline, width=int(w * k))
    # joystick flottant (repos translucide)
    c(110, 318, 62, (255, 255, 255, 50), (255, 255, 255, 120), 3)
    c(110, 318, 26, (255, 255, 255, 110))
    # FIRE, BLOCK, JUMP (stickers e1, simplifiés)
    c(836, 330, 54, (214, 72, 62, 235), (36, 22, 26, 255), 4)
    c(752, 246, 34, (246, 236, 214, 210), (36, 22, 26, 255), 3)
    c(744, 366, 27, (246, 236, 214, 210), (36, 22, 26, 255), 3)
    f = F(int(26 * k), impact=True)
    for (x, y, t) in ((836, 330, "FIRE"), (752, 246, "BLOCK"), (744, 366, "JUMP")):
        fs = F(int((26 if t == "FIRE" else 14 if t == "BLOCK" else 13) * k), impact=True)
        tw = d.textlength(t, font=fs)
        d.text((x * k - tw / 2, y * k - fs.size * 0.6), t, font=fs, fill=(36, 22, 26, 255) if t != "FIRE" else (255, 245, 230, 255))
    # barre du boss en haut au centre, encoche de phase à 50 %
    x0, x1, y0 = 287, 628, 30
    d.rounded_rectangle([x0 * k, y0 * k, x1 * k, (y0 + 16) * k], radius=int(8 * k), fill=(36, 22, 26, 230))
    d.rounded_rectangle([(x0 + 3) * k, (y0 + 3) * k, (x0 + 3 + (x1 - x0 - 6) * hp) * k, (y0 + 13) * k], radius=int(6 * k), fill=(232, 178, 58, 255))
    xm = (x0 + x1) / 2
    d.line([xm * k, (y0 - 3) * k, xm * k, (y0 + 19) * k], fill=(246, 236, 214, 255), width=int(3 * k))
    fs = F(int(14 * k), impact=True)
    tw = d.textlength(boss_name, font=fs)
    d.text((xm * k - tw / 2, (y0 - 21) * k), boss_name, font=fs, fill=(246, 236, 214, 255), stroke_width=int(3 * k), stroke_fill=(36, 22, 26, 255))
    # liste d'armes compacte (duel de boss) en haut à droite
    for i in range(3):
        cx = 830 + i * 0
        y = 26 + i * 40
        c(880, y + 14, 16 if i else 20, (246, 236, 214, 220), (214, 72, 62, 255) if i == 0 else (36, 22, 26, 255), 3)
    return Image.alpha_composite(im.convert("RGBA"), ov)


def measure_heights(lineup):
    """Hauteur (px) de chaque personnage de l'alignement : on cherche le contour sombre le plus haut par colonne."""
    px = lineup.convert("RGB").load()
    W, H = lineup.size
    floor_y = None
    tops = []
    xs = [(0, 420), (420, 980), (980, 1560), (1560, 2200)]
    for a, b in xs:
        top = H
        for x in range(a, b, 2):
            r0, g0, b0 = px[x, 4]
            for y in range(0, H):
                r, g, bb = px[x, y]
                if abs(r - r0) + abs(g - g0) + abs(bb - b0) > 60:
                    top = min(top, y)
                    break
        tops.append(top)
    return tops


def planche_abc():
    W = 2400
    rows = []
    rows.append(header(W, "Captain Keelhaul · 3 directions en 3D · rien de visuel n'est retenu",
                       "Boss du chapitre 2 (piscine municipale vidée). Blocages Blender sur un mini-squelette aux noms du Rig_Medium. "
                       "Vues : face / trois-quarts / dos, silhouettes à 60 et 110 px."))
    info = {
        "A": ("A · FIGUREHEAD", "Le tonneau. La proue du bateau-décor est sanglée sur son ventre comme une cuirasse ;",
              "velours bleu, basques, ceinture. Phase 2 : il défait les sangles et charge avec."),
        "B": ("B · CURTAIN CALL", "Le rideau. Grand, épaules énormes, la redingote est le rideau de scène prune",
              "jusqu'aux chevilles, franges d'or. Phase 2 : il arrache le rideau (la nappe devient sa cape)."),
        "C": ("C · SHIPSHAPE  (recommandée)", "Le bateau-déguisement. Il porte le navire en papier mâché à la taille, avec",
              "bretelles, comme un costume de kermesse ; le torse sort de la coque comme un mât. Phase 2 : il arrache la proue."),
    }
    for k in "ABC":
        row = Image.new("RGB", (W, 760), PAPER)
        d = ImageDraw.Draw(row)
        t, l1, l2 = info[k]
        label(d, (34, 22), t, 34, RED if k == "C" else INK)
        label(d, (34, 70), l1, 21, INK, False)
        label(d, (34, 98), l2, 21, INK, False)
        x = 34
        for v in ("face", "trois-quarts", "dos"):
            v_im = fit(img(f"{k}_{v}.png").crop((40, 60, 720, 960)), 452, 600)
            row.paste(v_im.convert("RGB"), (x + 0, 140))
            x += 462
        # silhouettes : 110 px face, 110 px dos, 60 px face, sur fond de jeu moyen
        sx = 34 + 462 * 3 + 20
        label(d, (sx, 150), "Silhouettes (hauteur réelle à l'écran)", 20)
        for j, (v, hgt) in enumerate((("face", 110), ("dos", 110), ("profil", 110), ("face", 60))):
            s = img(f"{k}_sil_{v}.png")
            a = s.split()[-1]
            bbox = a.getbbox()
            a = a.crop(bbox)
            sil = Image.new("RGBA", a.size, INK + (255,))
            sil.putalpha(a)
            sil = fit(sil, int(sil.width * hgt / sil.height), hgt)
            bxs = sx + j * 230
            d.rounded_rectangle([bxs, 190, bxs + 210, 340], radius=10, fill=(196, 220, 228))
            row.paste(sil, (bxs + 105 - sil.width // 2, 330 - sil.height), sil)
            label(d, (bxs + 8, 346), f"{hgt} px · {v}", 17, INK, False)
        # et en couleur à 110 px
        for j, v in enumerate(("face", "trois-quarts")):
            s = img(f"{k}_{v}.png")
            al = img(f"{k}_sil_{v}.png").split()[-1]
            bbox = al.getbbox()
            s = s.crop(bbox)
            m = al.crop(bbox)
            s.putalpha(m)
            s = fit(s, int(s.width * 110 / s.height), 110)
            bxs = sx + j * 230
            d.rounded_rectangle([bxs, 400, bxs + 210, 550], radius=10, fill=(196, 220, 228))
            row.paste(s, (bxs + 105 - s.width // 2, 540 - s.height), s)
            label(d, (bxs + 8, 556), f"couleur 110 px · {v}", 17, INK, False)
        rows.append(row)
        rows.append(Image.new("RGB", (W, 6), INK))
    # alignement
    import json
    mes = json.load(open(os.path.join(R_, "mesures.json")))   # hauteurs Blender (chapeau compris, rame exclue)
    ln = img("alignement.png").convert("RGB")
    ppu = 2200 / 19.4                                          # px par unité (caméra ortho, ortho_scale 19,4)
    floor = 450 + int(2.6 * ppu)
    hero_h = mes["hero"]["hauteur"] * ppu
    d = ImageDraw.Draw(ln)
    for mult in (1, 2):
        y = floor - hero_h * mult
        for x in range(0, 2200, 24):
            d.line([x, y, x + 12, y], fill=(120, 80, 90), width=3)
        label(d, (14, y - 30), f"{mult},0 × héros", 22, (120, 80, 90))
    names = [("héros (gabarit KayKit)", "hero"), ("A", "A"), ("B", "B"), ("C", "C")]
    xs = [(0, 420), (420, 1000), (1000, 1520), (1520, 2200)]
    for i, (a, b) in enumerate(xs):
        n, key = names[i]
        r = mes[key]["hauteur"] / mes["hero"]["hauteur"]
        label(d, ((a + b) // 2 - 110, floor + 20), f"{n} · {r:.2f} ×".replace(".", ","), 26)
    tops = [round(mes[k]["hauteur"], 2) for k in ("hero", "A", "B", "C")]
    lnr = Image.new("RGB", (W, 120 + ln.height), PAPER)
    dd = ImageDraw.Draw(lnr)
    label(dd, (34, 24), "Alignement à l'échelle (caméra orthographique) : le héros = 1,0", 34)
    label(dd, (34, 72), "Hauteur chapeau compris. La rame dépasse : elle compte dans la silhouette, pas dans la hauteur.", 21, INK, False)
    lnr.paste(fit(ln, W - 200, int(ln.height * (W - 200) / ln.width)), (100, 120))
    rows.append(lnr)
    # téléphones
    ph = Image.new("RGB", (W, 640), INK)
    d = ImageDraw.Draw(ph)
    label(d, (34, 20), "Test téléphone 915×412 · caméra du jeu (RTVIEW : 6,5 m derrière, 3,6 m de haut, FOV 45°), boss à 6 m", 28, GOLD)
    label(d, (34, 60), "Piscine vidée bloquée en 3D, la nappe-pont posée dans le bol. HUD dessiné par-dessus (gabarit, pas le vrai HUD).", 20, PAPER, False)
    for i, k in enumerate("ABC"):
        p = hud(img(f"{k}_telephone.png"))
        p = fit(p, 770, 347)
        ph.paste(p.convert("RGB"), (24 + i * 790, 110))
        label(d, (24 + i * 790, 470), info[k][0], 24, GOLD)
    rows.append(ph)
    H = sum(r.height for r in rows)
    out = Image.new("RGB", (W, H), PAPER)
    y = 0
    for r in rows:
        out.paste(r, (0, y))
        y += r.height
    save(out, "planche-ABC.png")
    print("planche-ABC", out.size, "hauteurs px", tops, "héros", hero_h)


def planche_c():
    W = 2400
    rows = [header(W, "Captain Keelhaul · direction C « Shipshape » · développement · rien de visuel n'est retenu",
                   "Détail du costume, poses clés du coup de la nappe, charge à la rame, transition de phase, bélier, test téléphone.")]
    # rangée 1 : gros plan trois-quarts + tête face + tête dos
    r = Image.new("RGB", (W, 1020), PAPER)
    d = ImageDraw.Draw(r)
    big = fit(img("C_detail_tq.png"), 1100, 917)
    r.paste(big.convert("RGB"), (20, 80))
    label(d, (34, 22), "Trois-quarts avant · costume en matériaux de salle des fêtes", 30)
    t1 = fit(img("C_tete.png"), 620, 517)
    t2 = fit(img("C_detail_tq2.png"), 620, 517)
    r.paste(t1.convert("RGB"), (1140, 80))
    r.paste(t2.convert("RGB"), (1770, 80))
    label(d, (1150, 604), "Tête : napperon, sourcils en V, guidon", 20, INK, False)
    label(d, (1780, 604), "Autre côté : lettrage, hublots-assiettes", 20, INK, False)
    t3 = fit(img("C_tete_dos.png"), 620, 517).crop((0, 60, 620, 380))
    r.paste(t3.convert("RGB"), (1140, 640))
    label(d, (1150, 966), "Nuque : catogan noué d'une serviette", 20, INK, False)
    # profil en silhouette : l'angle où le bateau se lit
    al = img("C_sil_profil.png").split()[-1]
    bb = al.getbbox()
    al = al.crop(bb)
    sil = Image.new("RGBA", al.size, INK + (255,))
    sil.putalpha(al)
    k = min(580 / al.width, 300 / al.height)
    sil = fit(sil, int(al.width * k), int(al.height * k))
    d.rounded_rectangle([1770, 640, 2380, 960], radius=12, fill=(196, 220, 228))
    r.paste(sil, (2075 - sil.width // 2, 950 - sil.height), sil)
    label(d, (1780, 966), "Profil en silhouette : le bateau se lit", 20, INK, False)
    rows.append(r)
    # rangée 2 : coup de la nappe
    r = Image.new("RGB", (W, 900), PAPER)
    d = ImageDraw.Draw(r)
    label(d, (34, 20), "THE TABLECLOTH TRICK (le coup de la nappe) · alerte 1,1 s puis impact", 32, RED)
    a = fit(img("C_pose_nappe_anticipation.png"), 1170, 975)
    b = fit(img("C_pose_nappe_impact.png"), 1170, 975)
    r.paste(a.convert("RGB").crop((0, 80, 1170, 860)), (20, 80))
    r.paste(b.convert("RGB").crop((0, 80, 1170, 860)), (1210, 80))
    label(d, (34, 866), "1 · Anticipation (0 → 1,1 s) : accroupi, poings sur l'ourlet, il hurle « ALL HANDS! » ; les plis de tension convergent vers lui", 20, INK, False)
    label(d, (1224, 866), "2 · Impact : il se jette en arrière, la nappe fouette ; tout ce qui est debout glisse vers lui (saute !)", 20, INK, False)
    rows.append(r)
    # rangée 3 : rame, transition, bélier
    r = Image.new("RGB", (W, 760), PAPER)
    d = ImageDraw.Draw(r)
    label(d, (34, 20), "Phase 1 : ROW, ROW, RAM (la rame)   ·   Transition : il arrache la proue   ·   Phase 2 : le bélier", 30)
    for i, n in enumerate(("C_pose_rame.png", "C_pose_transition.png", "C_pose_belier.png")):
        p = fit(img(n), 780, 650)
        r.paste(p.convert("RGB"), (12 + i * 796, 76))
    rows.append(r)
    # rangée 4 : téléphone
    r = Image.new("RGB", (W, 640), INK)
    d = ImageDraw.Draw(r)
    label(d, (34, 18), "Téléphone 915×412 · à gauche la caméra actuelle du jeu, à droite la caméra « boss » proposée (8,5 m, 4,6 m de haut)", 26, GOLD)
    for i, n in enumerate(("C_telephone.png", "C_telephone_camboss.png")):
        p = fit(hud(img(n)), 1160, 522)
        r.paste(p.convert("RGB"), (24 + i * 1180, 80))
    rows.append(r)
    H = sum(x.height for x in rows)
    out = Image.new("RGB", (W, H), PAPER)
    y = 0
    for x in rows:
        out.paste(x, (0, y))
        y += x.height
    save(out, "planche-C-developpement.png")
    print("planche-C", out.size)


if __name__ == "__main__":
    import sys
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "abc"):
        planche_abc()
    if which in ("all", "c"):
        planche_c()
