"""Assemble les planches de Rink Rat Rhonda (fiche #16) à partir des rendus Blender de concept_rhonda.py.

    python tools/bosses/planche_rhonda.py

Entrée : tools/bosses/_cache/rhonda/*.png (non commité). Sortie : reports/bosses/design/rhonda/*.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "_cache", "rhonda")
OUT = os.path.join(HERE, "..", "..", "reports", "bosses", "design", "rhonda")
os.makedirs(OUT, exist_ok=True)

INK = (36, 26, 22)
PAPER = (246, 238, 222)
MUST = (242, 181, 48)
PINK = (240, 88, 143)
GREY = (120, 104, 92)


def font(size, bold=False):
    for f in (("bahnschrift.ttf", "seguisb.ttf") if bold else ("segoeui.ttf", "arial.ttf")):
        p = os.path.join("C:/Windows/Fonts", f)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def img(name, crop=None, w=None):
    im = Image.open(os.path.join(RAW, name + ".png")).convert("RGB")
    if crop:
        im = im.crop(crop)
    if w:
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    return im


def header(d, W, title, sub, h=120):
    d.rectangle((0, 0, W, h), fill=INK)
    d.text((32, 18), title, font=font(46, True), fill=MUST)
    d.text((34, 76), sub, font=font(24), fill=PAPER)


def wrap(d, xy, text, f, width, fill=INK, gap=6):
    x, y = xy
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            t = (line + " " + word).strip()
            if d.textlength(t, font=f) > width:
                d.text((x, y), line, font=f, fill=fill)
                y += f.size + gap
                line = word
            else:
                line = t
        d.text((x, y), line, font=f, fill=fill)
        y += f.size + gap
    return y


# ------------------------------------------------------------------ planche 1 : A / B / C + line-up
DIRS = [
    ("A", "A · JAMMER QUEEN  (recommandée)",
     "Triangle pointe en bas : un V d'épaulières crème qui montent au menton, taille fine, jambes longues, patins "
     "énormes. Maillot framboise (le jaune est réservé à l'alerte au sol), une seule grande étoile de jammer sur le casque. "
     "Poids sur un patin, l'autre sur le frein, elle te désigne du doigt. Ses munitions pendent à l'épaule : "
     "une paire de patins de location (pointures 9 et 11)."),
    ("B", "B · THE OWNER  (écartée)",
     "Cercle : la patronne du Rollerdrome depuis 1977, blouson satin orange, sifflet, choucroute argentée "
     "sous un casque minuscule. Se lit de loin, mais c'est une boule molle (le défaut de Gary) et son comique "
     "repose trop sur la silhouette."),
    ("C", "C · POOL SHARK  (écartée)",
     "Coin : couchée sur l'élan, casque aérodynamique à aileron (le requin du bassin), queue de cheval, "
     "combinaison citron. La meilleure dynamique, mais fine et vide de face, là où la caméra du jeu la voit. "
     "On lui prend l'élan penché pour les clips de glisse de A."),
]
CROP = (90, 110, 670, 950)
TW = 400
rows = []
for tag, title, txt in DIRS:
    ims = [img(f"turn_{tag}_{v}", CROP, TW) for v in ("front", "three4", "back")]
    rows.append((title, txt, ims))
W = 32 + 3 * (TW + 12) + 520
row_h = rows[0][2][0].height + 24
line = img("lineup", (0, 60, 2400, 1150), W - 64)
sil = img("lineup_sil", (0, 420, 2400, 1150), W - 64)
H = 120 + len(rows) * row_h + 70 + line.height + 150 + sil.height + 60
P1 = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(P1)
header(d, W, "Rink Rat Rhonda · 3 directions en 3D · rien de visuel n'est retenu",
       "Boss du chapitre 2 (la piscine vidée) · squelette KayKit Rig_Medium du jeu · face / trois-quarts / dos")
y = 132
for title, txt, ims in rows:
    x = 32
    for im in ims:
        P1.paste(im, (x, y))
        x += TW + 12
    d.text((x + 10, y + 20), title, font=font(30, True), fill=PINK if "recommandée" in title else INK)
    wrap(d, (x + 10, y + 70), txt, font(22), 480)
    y += row_h
d.text((32, y + 10), "À l'échelle du héros (gabarit KayKit, sweat rouge) : A 2,1 ×, B 1,9 ×, C 2,0 × sa hauteur",
       font=font(30, True), fill=INK)
y += 64
P1.paste(line, (32, y))
y += line.height + 16
y = wrap(d, (32, y), "Les traits du mur = la taille du héros × 0,5 / 1 / 1,5 / 2 / 2,5. Mesures prises sur la pose, roues au sol, "
         "phase 1, jusqu'au sommet du chignon pour A (ses épaulières sont plus bas, vers 1,5 ×).", font(22), W - 64, GREY)
d.text((32, y + 8), "Les mêmes en silhouette noire : la forme seule doit dire triangle / cercle / coin", font=font(26, True), fill=INK)
y += 52
P1.paste(sil, (32, y))
P1.save(os.path.join(OUT, "planche-ABC.png"), optimize=True)

# ------------------------------------------------------------------ planche 2 : test téléphone 915×412 (caméra du jeu)
PH_W = 915


def hud(im, label):
    """HUD de principe (A3) posé sur le rendu, pour juger ce qui reste visible. Pas un design."""
    im = im.resize((PH_W, 412), Image.LANCZOS)
    o = Image.new("RGBA", im.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(o)
    g.ellipse((40, 270, 170, 400), outline=(255, 255, 255, 170), width=4)
    g.ellipse((85, 315, 125, 355), fill=(255, 255, 255, 140))
    g.ellipse((790, 290, 895, 395), fill=(224, 69, 43, 210))
    g.ellipse((715, 340, 770, 395), fill=(255, 255, 255, 160))
    g.ellipse((820, 205, 880, 265), fill=(255, 255, 255, 160))
    g.rounded_rectangle((300, 12, 615, 34), 8, fill=(36, 26, 22, 200))
    g.rounded_rectangle((304, 16, 560, 30), 6, fill=(240, 88, 143, 230))
    g.text((310, 36), "RINK RAT RHONDA", font=font(15, True), fill=(255, 255, 255, 230))
    for k in range(3):
        g.rounded_rectangle((830, 12 + k * 46, 900, 52 + k * 46), 8, fill=(246, 238, 222, 200))
    im = Image.alpha_composite(im.convert("RGBA"), o).convert("RGB")
    dd = ImageDraw.Draw(im)
    dd.rectangle((0, 0, PH_W - 1, 411), outline=INK, width=3)
    dd.text((10, 8), label, font=font(16, True), fill=(255, 255, 255))
    return im


PX = {}
log = os.path.join(RAW, "phone_px.txt")
if os.path.exists(log):
    for ln in open(log, encoding="utf-8"):
        k, v = ln.split()
        PX[k] = v
W2 = 32 + 2 * (PH_W + 20)
H2 = 120 + 4 * (412 + 60) + 190
P2 = Image.new("RGB", (W2, H2), PAPER)
d = ImageDraw.Draw(P2)
header(d, W2, "Test écran de téléphone 915 × 412 · caméra du jeu, boss à l'échelle",
       "RTVIEW : 45° vertical, 6,5 m derrière le héros, 3,6 m au-dessus, 2 m à droite · grand bain de la piscine (−1,2 m)")
y = 132
for tag in ("A", "B", "C"):
    x = 32
    for lab, dist in (("near", "7,5 m"), ("far", "13 m")):
        px = PX.get(f"{tag}_{lab}", "?")
        P2.paste(hud(img(f"phone_{tag}_{lab}"), f"{tag} · héros à {dist} du boss · boss = {px} px de haut"), (x, y))
        x += PH_W + 20
    y += 412 + 60
P2.paste(hud(img("phone_A_alert"), "A · alerte du dash : couloir jaune à chevrons, bulle qui gonfle (héros à 12 m)"), (32, y))
P2.paste(hud(img("phone_A_p2"), "A · phase 2 : sans casque, lunettes miroir, roues allumées (7,5 m)"), (32 + PH_W + 20, y))
y += 412 + 60
wrap(d, (32, y - 40), "Repère : la fiche #16 visait 60 à 110 px pour un boss lu à coup sûr. Les trois dépassent 100 px même à 13 m. "
     "Problème trouvé : à 7,5 m, le haut du boss (chignon) passe sous la barre de vie du HUD. Il faut soit une caméra « duel de boss » "
     "un peu plus haute ou plus loin, soit la barre du boss plus fine. Le jaune ne sert plus qu'à l'alerte : le maillot de A est "
     "framboise. Le héros ici est le gabarit KayKit (pas encore The Local Kid). HUD = principe A3, pas un design.",
     font(22), W2 - 64)
P2.save(os.path.join(OUT, "planche-telephone.png"), optimize=True)

# ------------------------------------------------------------------ planche 3 : développement de A
W3 = 1880
P3 = Image.new("RGB", (W3, 2700), PAPER)
d = ImageDraw.Draw(P3)
header(d, W3, "A · Jammer Queen · développement (poses clés rendues en 3D)",
       "Dash « Drop-In » : alerte au sol puis impact · transition de phase · fenêtre d'étourdissement · visages")
cw = (W3 - 32 * 2 - 20) // 2
y = 132
pairs = [
    ("dev_dash_antic", "1 · DROP-IN, anticipation (1,1 s)",
     "Sur la margelle du grand bain, accroupie, poids en arrière. La bulle de chewing-gum gonfle : c'est le minuteur. "
     "Au sol, le couloir jaune se pose de ses roues jusqu'à toi et ses chevrons se remplissent. Clé : sortir du couloir."),
    ("dev_dash_impact", "2 · DROP-IN, impact (cadrage de la caméra du jeu)",
     "POP : elle plonge dans le bassin, couchée sur l'élan, épaulière devant. Ses roues laissent des traces de gomme "
     "qui restent jusqu'à la fin du combat. Si tu es sorti du couloir, elle file jusqu'au mur d'en face et chute : "
     "1,8 s d'étourdissement."),
]
for i, (n, t, txt) in enumerate(pairs):
    im = img(n, (100, 120, 1400, 1000) if n == "dev_dash_antic" else (180, 0, 1650, 824), cw)
    x = 32 + i * (cw + 20)
    P3.paste(im, (x, y))
    d.text((x, y + im.height + 10), t, font=font(26, True), fill=INK)
    wrap(d, (x, y + im.height + 48), txt, font(20), cw)
y += img("dev_dash_antic", (100, 120, 1400, 1000), cw).height + 190
im = img("dev_phase_transition", (150, 60, 1400, 1000), cw)
P3.paste(im, (32, y))
d.text((32, y + im.height + 10), "3 · TRANSITION DE PHASE (sous 50 %)", font=font(26, True), fill=PINK)
wrap(d, (32, y + im.height + 48),
     "Elle arrache son casque et te le lance (il roule ensuite dans le bassin comme objet du décor). Elle met ses "
     "lunettes miroir de soirée disco, les roues s'allument en rose. Sa coiffure ne change pas : le gag, c'est le geste. "
     "Nigel : « The helmet is OFF! That was a RENTAL! »", font(20), cw)
x = 32 + cw + 20
sw = (cw - 16) // 2
for k, n in enumerate(("dev_phase2_front", "dev_phase2_back")):
    pim = img(n, (90, 110, 670, 950), sw)
    P3.paste(pim, (x + k * (sw + 16), y))
d.text((x, y + pim.height + 10), "Phase 2 en pied : sans casque, bandeau, lunettes miroir, roues allumées", font=font(22, True), fill=INK)
y += max(im.height, pim.height) + 170
im = img("dev_stun_lace", (100, 100, 900, 900), 560)
P3.paste(im, (32, y))
d.text((32, y + im.height + 10), "4 · FENÊTRE APRÈS LE LANCER (1,5 s)", font=font(24, True), fill=INK)
wrap(d, (32, y + im.height + 44), "Sur un patin, l'autre levé devant elle, elle relace. Tu frappes double.", font(20), 560)
x = 32 + 560 + 24
fw = (W3 - x - 32 - 2 * 16) // 3
for k, (n, t) in enumerate((("face_smug", "repos : regard en coin, sourcil levé"),
                            ("face_bubble", "anticipation : la bulle gonfle"),
                            ("face_p2", "phase 2 : lunettes miroir"))):
    fim = img(n, (80, 40, 640, 600), fw)
    P3.paste(fim, (x + k * (fw + 16), y))
    d.text((x + k * (fw + 16), y + fim.height + 8), t, font=font(19), fill=INK)
y += max(im.height, fim.height) + 120
P3 = P3.crop((0, 0, W3, y))
P3.save(os.path.join(OUT, "planche-A-developpement.png"), optimize=True)
print("planches ->", os.path.abspath(OUT))
