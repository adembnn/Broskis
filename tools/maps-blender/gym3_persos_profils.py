"""Profils des personnages du gymnase (lot A) : quel modele est quel type, quelle palette, quel signal, quelle taille.
Decisions (Adem, 2026-10-28) : couleurs des bots = option B de la planche bots-ABC (echelle de valeur par type + un signal clair par type), les memes que la piscine :
    Charger #6F6A64 (signal vert acide)   Shooter #2C2927 (signal creme)   Heavy #151312 (signal menthe, bouclier a liseré menthe)   Lobber #4A4541 (signal blanc)
Decisions du lot A (Claude, sur delegation d'Adem) :
  - les memes valeurs de palette et de proportions que `pool_bots.py` (piscine, branche proto/ar-artefacts) : Charger petit, Shooter grand et fin, Heavy massif ;
  - chaque case de la palette KayKit (8 x 4 cases de 128 x 256 px, degrade vertical) devient UN aplat : l'ombrage vient seulement de la lumiere et des normales lissees
    (les 3 bandes cuites de l'ancienne teinte tombaient au hasard sur les facettes : c'etait le « torse froisse » de D06) ;
  - le heros reste le chevalier repeint vermillon #AF430B (tissu ET armure), cuir / peau / cheveux / or gardent leur identite ; un autre modele de heros (The Local Kid) passe par le meme profil « hero ».
Aucun fichier lu hors des glb du depot, aucun reseau.
"""
import bpy, os
import numpy as np

HERO_HEX = '#AF430B'
INK_M = 0.048            # epaisseur du contour d'encre en METRES MONDE, la meme pour tous (D41) ; la coque est calculee en unites locales = INK_M / echelle de la racine

SPEC = {
    'hero':    dict(main=HERO_HEX, metal='same', model_tint=True),
    'charger': dict(main='#6F6A64', metal='#B9E21F', model='rogue_hooded', h=1.45, wx=1.00),
    'shooter': dict(main='#2C2927', metal='#F6E4B0', model='mage',         h=2.00, wx=0.85),
    'heavy':   dict(main='#151312', metal='#7FE0B0', model='barbarian',    h=2.40, wx=1.30, shield='#7FE0B0'),
    'lobber':  dict(main='#4A4541', metal='#F2F2F2', model='skeleton_mage', h=1.80, wx=1.00),
}
BOT_PROPORTIONS = True       # False : tailles et largeurs passees par l'appelant

# meshes du glb a ne jamais garder (armes, accessoires, volumes de service) ; le reste, hors os parent, est le corps
DROP = ('Helmet', 'Hat', 'Sword', 'Shield', 'Axe', 'Crossbow', 'Knife', 'Throwable', 'Mug', 'Wand', 'Staff', 'Spellbook', 'Icosphere', 'Cube', 'Plane', 'Sphere')
KEEP_EXTRA = ('Skull', 'Jaw', 'Eyes')      # le squelette n'a ni Head ni Body seuls : crane, machoire, yeux


def kind_of(model):
    """Type de profil d'un modele : bots par modele, tout le reste = heros."""
    for k, s in SPEC.items():
        if s.get('model') == model: return k
    return 'hero'


def profile(model, tint, height):
    k = kind_of(model); s = dict(SPEC[k]); s['kind'] = k
    if k == 'hero': s['main'] = tint or HERO_HEX; s['h'] = height; s['wx'] = 1.0
    elif not BOT_PROPORTIONS: s['h'] = height; s['wx'] = 1.0
    return s


def is_body_part(o):
    """Garde le corps : pas d'arme ni d'accessoire de la liste noire ; un maillage pose sur un os est un accessoire sauf la cape."""
    if o.type != 'MESH': return False
    n = o.name
    if any(k in n for k in KEEP_EXTRA): return True
    if any(k in n for k in DROP): return False
    if o.parent_type == 'BONE' and 'Cape' not in n: return False
    return True


def wants_shield(o, spec):
    return bool(spec.get('shield')) and 'Shield' in o.name and 'Round' in o.name


# ------------------------------------------------------------------ palette
def _hexc(h): return np.array([int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def _hsv(c):
    mx, mn = float(c.max()), float(c.min()); d = mx - mn; s = d / mx if mx > 0 else 0.0
    if d == 0: return 0.0, s, mx
    r, g, b = c; h = (((g - b) / d) % 6 if mx == r else ((b - r) / d + 2 if mx == g else (r - g) / d + 4)) * 60
    return h, s, mx


def flat_palette(px, spec, mode='body', face=None):
    """px (H, W, 4) de haut en bas = palette KayKit (8 x 4 cases). Chaque case devient un aplat unique.
    mode 'body'   : tissu ssature -> main ; metal / gris -> signal (ou main pour le heros) ; peau, cuir, cheveux, or, blanc : identite gardee ; tres sombre : releve d'un cran.
    mode 'head'   : comme 'body' mais le gris reste gris (visage, capuche : le tissu sature prend la couleur du type).
    mode 'shield' : la case la plus utilisee par le bouclier (`face` = (rangee, colonne), la face plane) -> main ; toutes les autres (cercle, ombilic, sangles) -> signal : le bouclier noir porte un liseré clair."""
    H, W = px.shape[:2]; cw, ch = W // 8, H // 4
    out = px.copy(); main = _hexc(spec['main']); metal = None
    if spec.get('metal') == 'same': metal = main
    elif spec.get('metal'): metal = _hexc(spec['metal'])
    if mode == 'shield': metal = _hexc(spec['shield'])
    for r in range(4):
        for c in range(8):
            y0, x0 = r * ch, c * cw; blk = px[y0 + ch // 4:y0 + 3 * ch // 4, x0 + cw // 5:x0 + 4 * cw // 5, :3]
            base = np.median(blk.reshape(-1, 3), axis=0).astype(np.float32); h, s, v = _hsv(base)
            skin = 8 <= h <= 42 and 0.12 <= s <= 0.55 and v >= 0.70; brown = 5 <= h <= 45 and s >= 0.25 and v < 0.70; gold = 38 <= h <= 62 and s >= 0.55 and v >= 0.6
            gray = s < 0.30 and 0.28 <= v < 0.95
            if mode == 'shield':
                base = main.copy() if (r, c) == face else metal.copy()
            elif s >= 0.30 and not (skin or brown or gold): base = main.copy()
            elif gray and mode == 'body' and metal is not None: base = metal.copy()
            elif v < 0.28: base = np.clip(base + (0.30 - v) * 0.8, 0, 1)
            out[y0:y0 + ch, x0:x0 + cw, :3] = base
    out[..., 3] = 1.0
    return out


def source_image(objs):
    """Image de palette du premier maillage qui en porte une (la tete d'abord : meme image pour tout le personnage)."""
    src = None
    for o in objs:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].node_tree:
            for n in o.data.materials[0].node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and (src is None or 'Head' in o.name or 'Skull' in o.name): src = n.image
    return src


def palette_material(src, spec, mode, cache, face=None):
    key = f'char_{spec["kind"]}_{mode}_{spec["main"].lstrip("#")}_{src.name}_{face}'
    if key in cache: return cache[key]
    w, h = src.size; px = np.array(src.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    out = flat_palette(px, spec, mode, face)[::-1]
    img = bpy.data.images.new(key, w, h, alpha=True); img.colorspace_settings.name = 'sRGB'
    img.pixels.foreach_set(np.ascontiguousarray(out).ravel()); img.pack()
    m = bpy.data.materials.new('M_' + key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = img; tx.interpolation = 'Closest'; bs.inputs['Roughness'].default_value = 0.85
    for n_ in ('Specular IOR Level', 'Specular'):
        if n_ in bs.inputs: bs.inputs[n_].default_value = 0.0
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); nt.links.new(bs.outputs[0], o_.inputs[0])
    cache[key] = m; return m


def face_cell(me):
    """Case de palette (rangee, colonne) qui porte le plus de faces du maillage : la face plane d'un bouclier."""
    import collections
    uv = me.uv_layers.active.data; cnt = collections.Counter()
    for p in me.polygons:
        u = sum(uv[l].uv[0] for l in p.loop_indices) / p.loop_total; v = sum(uv[l].uv[1] for l in p.loop_indices) / p.loop_total
        cnt[(min(3, int((1 - v) * 4)), min(7, int(u * 8)))] += 1
    return cnt.most_common(1)[0][0]


def is_kaykit(img):
    """Palette KayKit (8 x 4 cases de degrade vertical : knight_texture, rogue_texture...) ? Un autre atlas (The Local Kid : LocalKid_main) garde ses materiaux et ses normales d'origine."""
    return img is not None and img.name.endswith('_texture')
