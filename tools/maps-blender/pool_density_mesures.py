"""Mesures du lot « densite du decor » (python systeme : numpy + Pillow, pas Blender).
  python pool_density_mesures.py      -> reports/arenes-v1/style/mesures-densite.txt et mesures-densite.json
Lit reports/arenes-v1/style/rendus-densite/<AVANT|D1|D2|D3>/ : stats_eco0.json et stats_eco1.json (ecrits par pool_density.py), combat1_1600.png, masque_heros.png.
Mesures par niveau : triangles avant / apres economies, props, instances, appels de dessin, tient dans 80 000 ; contraste de luminance heros / sol (WCAG, normal et simulations de daltonisme)
reprises de tex_cartoon_mesures ; part de pixels tres detailles autour du heros ; lignes de vue ; sol de combat libre.
« Pixel tres detaille » = gradient de luminance (differences voisines, 0 a 1) superieur a 0,22, soit un bord net : encre, joint, motif a fort contraste ; mesure dans l'anneau de 18 a 130 px (1600 px de large)
autour du masque du heros, heros exclu. C'est la part de l'anneau qui « crie » autour de lui.
"""
import os, sys, json
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..')); sys.path.insert(0, HERE)
import tex_cartoon_mesures as M
REND = os.path.join(REPO, 'reports', 'arenes-v1', 'style', 'rendus-densite'); STYLE = os.path.join(REPO, 'reports', 'arenes-v1', 'style')
TAGS = ('AVANT', 'D1', 'D2', 'D3')
NAMES = {'AVANT': 'AVANT (rendu actuel, style B)', 'D1': 'D1 respire', 'D2': 'D2 fourni', 'D3': 'D3 plein de vie', 'D3_avant': 'D3 AVANT la passe (ancien D3)', 'D3_B1': 'D3 AVANT la passe B2 (palette B1, commit ca19910)', 'D3': 'D3 APRES la passe B2 (margelle moutarde/orange, textures lisses, signes nets, persos lisibles, appels de dessin reduits)'}

def luma(img): return img[..., 0] * 0.2126 + img[..., 1] * 0.7152 + img[..., 2] * 0.0722

def detail_share(path, mask_path, r0=18, r1=130, thr=0.22, scale=1.0):
    img = np.asarray(Image.open(path).convert('RGB'), np.float32) / 255; L = luma(img)
    gx = np.abs(np.diff(L, axis=1, prepend=L[:, :1])); gy = np.abs(np.diff(L, axis=0, prepend=L[:1, :])); g = np.maximum(gx, gy)
    a = np.asarray(Image.open(mask_path).convert('RGBA'))[..., 3] > 128
    if a.shape != L.shape: a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((L.shape[1], L.shape[0]))) > 128
    m = Image.fromarray((a * 255).astype(np.uint8))
    big = np.asarray(m.filter(ImageFilter.MaxFilter(int(2 * r1 * scale) | 1))) > 0; small = np.asarray(m.filter(ImageFilter.MaxFilter(int(2 * r0 * scale) | 1))) > 0
    ring = big & ~small & ~a
    return float((g[ring] > thr).mean() * 100), float((g > thr).mean() * 100)

def main(tags=TAGS, outname='mesures-densite'):
    out = {}; L = ['MESURES du lot densite du decor (python pool_density_mesures.py) · piscine, style B · rien de visuel n\'est retenu', '']
    L.append('Definitions : « avant economies » = scene sans les economies de triangles (eco=0) ; « apres » = avec (immeubles du fond en volumes simples sans faces dos au bassin, ciel 24x14, margelle sans biseau,')
    L.append('segments des cylindres, spheres et tubes plafonnes, contours d\'encre <= 3 cm supprimes). Triangles : comptage de pool.py (apres modificateurs, contours inclus, sans les personnages ; plafond R-C : 80 000).')
    L.append('« instances » = objets qui partagent le maillage d\'un autre (le jeu les dessine en InstancedMesh : moins d\'appels de dessin et de memoire, MAIS autant de triangles a l\'ecran).')
    L.append('Les couches D1 < D2 < D3 sont cumulatives (D2 = D1 + couche 2). AVANT = la piscine seule. Les 3 niveaux sont rendus APRES economies ; AVANT est rendu SANS (le rendu actuel).')
    L.append('')
    for t in tags:
        d = os.path.join(REND, t); s0 = json.load(open(os.path.join(d, 'stats_eco0.json'))); s1 = json.load(open(os.path.join(d, 'stats_eco1.json')))
        r = {'tag': t, 'tris_avant': s0['triangles'], 'tris_apres': s1['triangles'], 'props': s1['new_props'], 'instances': s1['new_instances'], 'meshes_uniques': s1['new_unique_meshes'],
             'tris_couche_avant': s0['new_tris_total'], 'tris_couche_apres': s1['new_tris_total'], 'tient_avant': s0['triangles'] <= 80000, 'tient_apres': s1['triangles'] <= 80000,
             'zones': s1['tris_by_zone'], 'appels_avant': s0['draw_calls_merged'], 'appels_apres': s1['draw_calls_merged'], 'appels_sans_fusion': s1['draw_calls_now'],
             'visible_combat1': s1['visible_tris']['combat1'], 'z0': s1['z0'], 'blockers': s1.get('sightline_blockers'), 'materiaux': s1.get('new_materials')}
        rd = os.path.join(REND, t) if t != 'AVANT' else os.path.join(REND, 'AVANT')
        o = M.render_measures(t, rd)
        r['contraste'] = {v: o.get('c_' + v) for v in M.VIEWS}; r['contour'] = {v: o.get('o_' + v) for v in M.VIEWS}; r['sat_moy'] = o['sat_moy']; r['val_moy'] = o['val_moy']; r['familles'] = o['familles']
        ring, frame = detail_share(os.path.join(rd, 'combat1_1600.png'), os.path.join(rd, 'masque_heros.png'))
        r['detail_anneau'] = ring; r['detail_image'] = frame
        ring2, _ = detail_share(os.path.join(rd, 'combat1_832x384.png'), os.path.join(rd, 'masque_heros.png'), 18 * 832 / 1600, 130 * 832 / 1600, scale=832 / 1600)
        r['detail_anneau_832'] = ring2
        out[t] = r
        L.append(f'[{NAMES[t]}]')
        L.append(f'  triangles : AVANT economies {r["tris_avant"]} -> APRES economies {r["tris_apres"]}  (plafond 80 000 : {"tenu" if r["tient_apres"] else "NON tenu"} apres, {"tenu" if r["tient_avant"] else "non tenu"} avant)')
        L.append(f'  couche ajoutee seule : {r["tris_couche_avant"]} -> {r["tris_couche_apres"]} triangles ; par zone apres : {r["zones"]}')
        L.append(f'  props ajoutes : {r["props"]} (dont {r["instances"]} instances d\'un maillage deja la ; {r["meshes_uniques"]} maillages uniques) ; triangles dans le champ de la camera combat1 (objets entiers) : {r["visible_combat1"]}')
        L.append(f'  appels de dessin (statiques fusionnes par materiau + 1 par maillage dynamique) : {r["appels_avant"]} -> {r["appels_apres"]} (plafond R-C 60 : {"tenu" if r["appels_apres"] <= 60 else "NON tenu"}) ; sans aucune fusion : {r["appels_sans_fusion"]}')
        L.append(f'  sol de combat : {r["z0"]["objects"]} objets au sol (carts et mouette compris), {r["z0"]["footprint_m2"]} m2 de boites englobantes = {r["z0"]["free_pct"]} % libre (cible >= 70 %) ; passages les plus etroits {r["z0"]["tightest_gaps"]} (cible >= 1,6 m)')
        if r['blockers'] is not None: L.append(f'  objets opaques > 1,2 m entre camera et combattants (hors guirlandes, fils et fanions fins) : combat1 {r["blockers"]["combat1"]} · combat3 {r["blockers"]["combat3"]} · affiche {r["blockers"]["affiche"]}')
        L.append(f'  contraste pull du heros / sol (WCAG, cible >= 3:1) : ' + ' | '.join(f'{v} {r["contraste"][v]:.2f}:1' for v in M.VIEWS if r['contraste'][v]))
        L.append(f'  contraste contour d\'encre du heros / sol : ' + ' | '.join(f'{v} {r["contour"][v]:.1f}:1' for v in M.VIEWS if r['contour'][v]))
        L.append(f'  pixels tres detailles : {r["detail_anneau"]:.1f} % de l\'anneau 18-130 px autour du heros (1600 px) ; {r["detail_anneau_832"]:.1f} % a 832 px ; {r["detail_image"]:.1f} % de l\'image entiere')
        L.append(f'  couleur : saturation moy {r["sat_moy"]:.0f} % | V moy {r["val_moy"]:.0f} % | familles de teinte {r["familles"]}')
        if r['materiaux']: L.append('  materiaux des objets ajoutes : ' + ', '.join(f'{k} ({v})' for k, v in r['materiaux'].items()) + '  (aucun aplat : seuls les emissifs et le contour d\'encre n\'ont pas d\'image)')
        L.append('')
    open(os.path.join(STYLE, outname + '.txt'), 'w', encoding='utf8').write('\n'.join(L) + '\n')
    json.dump(out, open(os.path.join(STYLE, outname + '.json'), 'w'), indent=1, default=lambda x: float(x) if hasattr(x, '__float__') else str(x))
    print('\n'.join(L))

if __name__ == '__main__':
    if len(sys.argv) > 2: main(tuple(sys.argv[1:3]), 'mesures-densite-D3')
    else: main()
