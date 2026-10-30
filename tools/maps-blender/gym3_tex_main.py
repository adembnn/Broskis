"""Textures du gymnase : assemblage des trois feuilles et de layout.json (lu par gym3.py ; liste des supports de texte). Sortie : tools/maps-blender/gym3-tex/.
"""
from gym3_tex_base import *
from gym3_tex_terrain import *
from gym3_tex_props import *
from gym3_tex_decals import *

def main():
    layout = {'terrain': {}, 'props': {}, 'decals': {}, 'city': {}, 'text': []}
    cell = 256
    terr = make_terrain(cell); tsheet = build_sheet(terr, TERRAIN)
    for name, fn, (ox, oy) in OPAQUE:
        arr = fn(); h_, w_ = arr.shape[:2]; tsheet[oy:oy + h_, ox:ox + w_] = arr; layout['terrain'][name] = [ox, oy, w_, h_]
    save_png(os.path.join(OUT, 'terrain.png'), tsheet)
    for i, k in enumerate(TERRAIN): layout['terrain'][k] = [(i % 4) * cell, (i // 4) * cell, cell, cell]
    layout['terrain_cells'] = list(TERRAIN)
    props = make_props(cell); save_png(os.path.join(OUT, 'props.png'), build_sheet(props, PROPS))
    for i, k in enumerate(PROPS): layout['props'][k] = [(i % 4) * cell, (i // 4) * cell, cell, cell]
    rx, ry_ = layout['props']['rubber'][:2]; layout['props']['ink'] = [rx + 8, ry_ + int(cell * 0.84), cell - 16, int(cell * 0.12)]      # sous-zone d'encre de la case 'rubber' (meme image, pas une famille de plus)
    arrs = {}
    for name, fn in DECALS:
        arrs[name] = fn()
        if name in SCALE: arrs[name] = resize(arrs[name], SCALE[name])
    pos = pack([(k, a.shape[1], a.shape[0]) for k, a in arrs.items()], 1024, 1024, pad=PAD)
    sheet = np.zeros((1024, 1024, 4))
    for k, (x, y, w, h) in pos.items():
        sheet[y:y + h, x:x + w] = arrs[k]; layout['decals'][k] = [x, y, w, h]
    save_png(os.path.join(OUT, 'decals.png'), sheet)
    layout['text'] = list(TEXTS)
    with open(os.path.join(OUT, 'layout.json'), 'w') as f: json.dump(layout, f, indent=1)
    print('gym3_tex: ok', {k: len(v) for k, v in layout.items()}, 'texts', TEXTS)
