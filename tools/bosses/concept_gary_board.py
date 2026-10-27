"""Assemble les planches de concept de Gary (fiche #16) à partir des rendus Blender de concept_gary.py.

    python tools/bosses/concept_gary_board.py
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..", "..", "reports", "bosses", "design", "gary")
F = os.path.join(D, "_frames")
INK, PAPER, ACCENT, MUTED = (38, 28, 24), (247, 238, 222), (216, 71, 60), (120, 100, 88)


def font(size, bold=True):
    for n in (("segoeuib.ttf" if bold else "segoeui.ttf"), "arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(os.path.join("C:/Windows/Fonts", n), size)
        except OSError:
            continue
    return ImageFont.load_default()


def fit(path, h):
    im = Image.open(path).convert("RGB")
    return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)


def info(d):
    return json.load(open(os.path.join(F, f"{d}_info.json")))


DIRS = {
    "A": ("A · LA POIRE XXL", "Costume d'occasion trop grand, rembourré. Cercle/poire, masse en bas. Le sourire de mascotte figé fait peur."),
    "B": ("B · LE GRIL  (recommandée)", "v2 après critique DA : poutre en V, projecteurs allumés à hauteur des yeux, tête enfoncée, pancarte devant. Alerte au sol = rond de projecteur."),
    "C": ("C · LE TAS DE TAPIS", "Bourré de tapis de gym, marche sur les poings, une main de mousse « #1 » pointée sur toi. Horizontal, gorille."),
}


def hud(im, box, hero_box):
    """HUD de principe du combat de boss (fiche #4 : barre du boss en haut au centre, FIRE/BLOCK/JUMP, joystick)."""
    d = ImageDraw.Draw(im, "RGBA")
    W, H = im.size
    # barre du boss
    bw = 330
    x0 = (W - bw) // 2
    d.rounded_rectangle((x0 - 4, 8, x0 + bw + 4, 44), 10, fill=(247, 238, 222, 235), outline=INK, width=3)
    d.text((W // 2, 18), "GARY THE MUSKRAT", fill=INK, font=font(14), anchor="mm")
    d.rounded_rectangle((x0 + 8, 28, x0 + bw - 8, 38), 5, fill=(80, 60, 50, 255))
    d.rounded_rectangle((x0 + 8, 28, x0 + 8 + int((bw - 16) * .82), 38), 5, fill=ACCENT)
    d.line((x0 + bw // 2, 26, x0 + bw // 2, 40), fill=INK, width=2)   # seuil de phase (50 %)
    # joystick
    d.ellipse((40, H - 150, 160, H - 30), outline=(255, 255, 255, 170), width=4, fill=(255, 255, 255, 40))
    d.ellipse((78, H - 112, 122, H - 68), fill=(216, 71, 60, 220), outline=INK, width=3)
    # boutons
    d.ellipse((W - 125, H - 125, W - 25, H - 25), fill=ACCENT, outline=INK, width=4)
    d.text((W - 75, H - 75), "FIRE", fill=PAPER, font=font(20), anchor="mm")
    d.ellipse((W - 115, H - 215, W - 55, H - 155), fill=PAPER, outline=INK, width=3)
    d.text((W - 85, H - 185), "BLOCK", fill=INK, font=font(12), anchor="mm")
    d.ellipse((W - 185, H - 80, W - 135, H - 30), fill=PAPER, outline=INK, width=3)
    d.text((W - 160, H - 55), "JUMP", fill=INK, font=font(11), anchor="mm")
    for i in range(3):   # liste d'armes (objets seuls), compacte en duel de boss
        x = W - 52 - i * 44
        d.rounded_rectangle((x, 10, x + 38, 48), 8, fill=PAPER, outline=ACCENT if i == 0 else INK, width=3)
    # mesure
    bx0, by0, bx1, by1 = box
    hy0, hy1 = hero_box[1], hero_box[3]
    d.line((bx1 + 14, by0, bx1 + 14, by1), fill=(30, 120, 220, 255), width=3)
    d.line((bx1 + 8, by0, bx1 + 20, by0), fill=(30, 120, 220, 255), width=3)
    d.line((bx1 + 8, by1, bx1 + 20, by1), fill=(30, 120, 220, 255), width=3)
    def label(xy, t, anchor):
        f = font(15)
        bb = d.textbbox(xy, t, font=f, anchor=anchor)
        d.rounded_rectangle((bb[0] - 6, bb[1] - 4, bb[2] + 6, bb[3] + 4), 6, fill=(255, 255, 255, 235),
                            outline=(30, 120, 220, 255), width=2)
        d.text(xy, t, fill=(30, 120, 220, 255), font=f, anchor=anchor)
    label((bx1 + 30, (by0 + by1) / 2), f"boss {round(by1 - by0)} px", "lm")
    label((hero_box[0] - 14, (hy0 + hy1) / 2), f"héros {round(hy1 - hy0)} px", "rm")
    return im


def board_abc():
    h = 430
    pad = 24
    rows = []
    for k in "ABC":
        ims = [fit(os.path.join(F, f"{k}_{v}.png"), h) for v in ("front", "34", "back", "lineup")]
        rows.append(ims)
    width = max(sum(i.width for i in r) for r in rows) + pad * 2 + 6 * 3
    head = 120
    cap = 74
    H = head + len(rows) * (h + cap + 18) + 40
    B = Image.new("RGB", (width, H), (33, 24, 20))
    d = ImageDraw.Draw(B)
    d.text((pad, 26), "Gary the Muskrat · 3 directions de silhouette en 3D (squelette du jeu, poses par rotations d'os)",
           fill=(242, 194, 78), font=font(30))
    d.text((pad, 72), "face · trois-quarts · dos · alignement à l'échelle avec The Local Kid (2,15 m). Blocage de concept, "
           "rien de visuel n'est retenu.", fill=(230, 220, 205), font=font(19, False))
    y = head
    for k, r in zip("ABC", rows):
        inf = info(k)
        t, sub = DIRS[k]
        d.text((pad, y), t, fill=(242, 194, 78) if k == "B" else PAPER, font=font(24))
        d.text((pad, y + 34), f"{sub}   ·   {inf['ratio_h']}× la hauteur du héros · ~{inf['tris'] // 1000} k triangles "
               f"de blocage (textes à peindre en texture)", fill=(215, 205, 190), font=font(16, False))
        x = pad
        for im in r:
            B.paste(im, (x, y + cap))
            x += im.width + 6
        y += h + cap + 18
    B.save(os.path.join(D, "planche-ABC.png"))


def board_phone():
    rows = []
    for k in "ABC":
        im = Image.open(os.path.join(F, f"{k}_phone.png")).convert("RGB")
        inf = info(k)
        rows.append((k, hud(im, inf["phone_bbox"], inf["phone_hero_bbox"])))
    pad = 20
    W = 915 * 2 + pad * 3
    head = 96
    H = head + 2 * (412 + 50) + pad
    B = Image.new("RGB", (W, H), (33, 24, 20))
    d = ImageDraw.Draw(B)
    d.text((pad, 20), "Test « écran de téléphone 915×412 » : caméra du jeu (6,5 m derrière, 3,6 m de haut, FOV 45°), boss à 7 m",
           fill=(242, 194, 78), font=font(24))
    d.text((pad, 58), "Gymnase sommaire, ring 16 m, 14 fans en carton. HUD de principe (fiche #4). Constat : à 7 m la tête du boss "
           "touche la barre de vie, la caméra du duel de boss doit reculer.",
           fill=(230, 220, 205), font=font(17, False))
    for i, (k, im) in enumerate(rows):
        x = pad + (i % 2) * (915 + pad)
        y = head + (i // 2) * (412 + 50)
        d.text((x, y), DIRS[k][0], fill=(242, 194, 78) if k == "B" else PAPER, font=font(20))
        B.paste(im, (x, y + 32))
    # la 4e case : B sans HUD, pour lire la silhouette nue
    x, y = pad + 915 + pad, head + 412 + 50
    d.text((x, y), "B sans HUD (silhouette nue)", fill=PAPER, font=font(20))
    B.paste(Image.open(os.path.join(F, "B_phone.png")).convert("RGB"), (x, y + 32))
    B.save(os.path.join(D, "test-telephone.png"))


def board_keys():
    pad = 22
    big = [("K_sig_antic.png", "SPOTLIGHT DROP · anticipation (1,0 s)",
            "Les 2 PAR se braquent sur toi : rond blanc au sol, anneau rouge à crans. Il se dresse, bras au ciel."),
           ("K_sig_impact.png", "SPOTLIGHT DROP · impact puis étourdi 2 s",
            "Plat ventre dans le rond. Les 2 PAR restent braqués au plafond : 2 colonnes = frappe."),
           ("K_phase.png", "Transition de phase (sous 50 %)",
            "La tête de mousse saute et roule (objet physique). Dessous : Gary, casquette STAFF."),
           ("K_p2_34.png", "Phase 2 · garde",
            "Plus vif. Le PAR gauche arraché de la poutre, balancé au bout de sa rallonge comme un fléau."),
           ("K_p2_back.png", "Phase 2 · dos", "« PAY ME, NIGEL », le 00, la queue scotchée, un projecteur en moins sur la poutre.")]
    h = 470
    ims = [fit(os.path.join(F, f), h) for f, _, _ in big]
    W = max(ims[0].width + ims[1].width, ims[2].width + ims[3].width) + pad * 3
    head = 100
    cap = 70
    rows = [(ims[0:2], big[0:2]), (ims[2:4], big[2:4]), (ims[4:5], big[4:5])]
    H = head + len(rows) * (h + cap + 16) + 20
    B = Image.new("RGB", (W, H), (33, 24, 20))
    d = ImageDraw.Draw(B)
    d.text((pad, 22), "Direction B · LE GRIL : poses clés de l'attaque signature et de la transition de phase",
           fill=(242, 194, 78), font=font(28))
    d.text((pad, 64), "Vraies rotations d'os du squelette KayKit (proportions de boss), rendu toon de concept.",
           fill=(230, 220, 205), font=font(18, False))
    y = head
    for row_ims, row_txt in rows:
        x = pad
        for im, (_, t, sub) in zip(row_ims, row_txt):
            d.text((x, y), t, fill=PAPER, font=font(21))
            d.text((x, y + 30), sub, fill=(215, 205, 190), font=font(15, False))
            B.paste(im, (x, y + cap))
            x += im.width + pad
        y += h + cap + 16
    B.save(os.path.join(D, "planche-B-poses.png"))


if __name__ == "__main__":
    board_abc()
    board_phone()
    board_keys()
    print("planches ->", os.path.abspath(D))

