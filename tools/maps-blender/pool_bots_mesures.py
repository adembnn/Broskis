"""Mesures des 3 options de couleurs des bots (pool_bots_abc.py). Ecrit reports/arenes-v1/style/mesures-bots-abc.{json,txt}.
Deux mesures par bot et par mode de vision (normal, protan, deutan, tritan ; Machado 2009, severite 1,0) :
  - DESIGN : teinte de base du tissu (celle des specs) contre le sol aqua mesure sur le rendu 832x384 (mediane des pixels du sol dans un anneau autour du bot) et contre la teinte du heros ;
  - RENDU : mediane des pixels du tronc et des jambes du bot (masque transparent 832x384 ; contour d'encre compris, tete et pieds exclus) contre la meme mediane du sol.
Contraste bot/sol = rapport WCAG de luminances relatives (seuil de la fiche : 3:1). Bot/heros = ecart CIEDE2000 (seuil choisi ici : 20 ; un rapport de luminance ne dit rien de deux teintes de meme luminosite).
Lancer : python -I pool_bots_mesures.py   (apres pool_bots_abc.py x 3 ; les masques sont lus dans $BOTS_MASKS, defaut : dossier temporaire)."""
import os, sys, json
import numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from bots_cvd import *
REPO = os.path.abspath(os.path.join(HERE, '..', '..')); STY = os.path.join(REPO, 'reports', 'arenes-v1', 'style'); BO = os.path.join(STY, 'bots-abc')
MASKS = os.environ.get('BOTS_MASKS', os.path.join(os.environ.get('TEMP', '/tmp'), 'bots_masks'))
TYPES = ('charger', 'shooter', 'heavy', 'lobber')
SEUIL_SOL, SEUIL_HEROS = 3.0, 20.0
ACTUEL = dict(charger='#3FA34D', shooter='#EDE3C4', heavy='#4D4742')      # provisoires (pool_density.CHARS_B2)

def load_rgb(p): return np.asarray(Image.open(p).convert('RGB'), np.float64) / 255
def mask_rgba(opt, nm): return np.asarray(Image.open(os.path.join(MASKS, '%s_%s.png' % (opt, nm))).convert('RGBA'), np.float64) / 255
def mask_of(opt, nm): return mask_rgba(opt, nm)[..., 3] > 0.5
def visible_of(opt, nm, img, vide, others):
    """Pixels du bot vraiment visibles : dans son masque, differents du meme rendu SANS aucun perso (sinon un decor est devant), et hors des masques des autres persos."""
    a = mask_rgba(opt, nm)[..., 3] > 0.5; diff = np.abs(img - vide).max(axis=2) > 0.08; return a & diff & ~others
def dilate(m, r):
    im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * r + 1)); return np.asarray(im) > 127

def med(img, m): return np.median(img[m], axis=0)
REFROWS = {}      # lignes de reference par bot : boite de l'option A (sans accessoire en C qui decalerait les pourcentages)
def torso(m, nm):
    """Masque restreint au tronc et aux jambes (35 % a 85 % de la hauteur de la boite du bot dans l'option A) : la tete (peau, cheveux) et les pieds ne faussent pas la mediane du tissu."""
    if nm not in REFROWS:
        ys, _ = np.nonzero(mask_of('A', nm)); y0, y1 = ys.min(), ys.max(); h = y1 - y0 + 1; REFROWS[nm] = (int(y0 + 0.35 * h), int(y0 + 0.85 * h) + 1)
    r0, r1 = REFROWS[nm]; out = np.zeros_like(m); out[r0:r1] = m[r0:r1]; return out if out.sum() > 20 else m

def main():
    res = {}; lines = []
    for opt in 'ABC':
        spec = json.load(open(os.path.join(BO, opt, 'specs.json'), encoding='utf8')); img = load_rgb(os.path.join(BO, opt, 'jeu_832x384.png'))
        masks = {nm: mask_of(opt, nm) for nm in ('hero',) + TYPES}; vide = load_rgb(os.path.join(MASKS, '%s_vide.png' % opt)); allm = ('hero',) + TYPES
        vis = {nm: visible_of(opt, nm, img, vide, np.any([masks[o] for o in allm if o != nm], axis=0)) for nm in allm}; anymask = np.zeros_like(masks['hero'])
        for m in masks.values(): anymask |= m
        hero_tint = hex2rgb(spec['hero']); hero_px = med(img, torso(vis['hero'], 'hero')); R = {}
        for typ in TYPES:
            m = masks[typ]; ring = dilate(m, 9) & ~dilate(m, 3) & ~dilate(anymask, 3)
            # sol : on ne garde que les pixels d'anneau « aqua » (b > r + 0,15) pour ne pas mesurer le decor derriere un bot (mur, cordes, margelle)
            ring &= (img[..., 2] > img[..., 0] + 0.15) & (img[..., 1] > 0.55)
            floor_px = med(img, ring) if ring.sum() > 30 else np.array([136, 236, 255]) / 255
            bot_px = med(img, torso(vis[typ], typ)); r_vis = round(float(vis[typ].sum() / max(m.sum(), 1)), 2); sp = spec['specs'][typ]; tints = [sp['main']] + ([sp['alt']] if sp.get('alt') else [])
            r = dict(visible=r_vis, px_bot=int(m.sum()), px_anneau=int(ring.sum()), sol_rendu=rgb2hex(floor_px), bot_rendu=rgb2hex(bot_px), teintes=tints, modes={})
            for mode in MODES:
                sf, sb, sh = simulate(floor_px, mode), simulate(bot_px, mode), simulate(hero_tint, mode)
                d = dict(design_vs_sol=[round(contrast(simulate(hex2rgb(t), mode), sf), 2) for t in tints], rendu_vs_sol=round(contrast(sb, sf), 2),
                         design_vs_heros=[round(de2000(simulate(hex2rgb(t), mode), sh), 1) for t in tints], rendu_vs_heros=round(de2000(sb, simulate(hero_px, mode)), 1))
                r['modes'][mode] = d
            R[typ] = r
        # ecart minimal entre deux types de bots (teinte principale) par mode
        pair = {}
        for mode in MODES:
            best = (1e9, None)
            for i, a in enumerate(TYPES):
                for b in TYPES[i + 1:]:
                    dd = de2000(simulate(hex2rgb(spec['specs'][a]['main']), mode), simulate(hex2rgb(spec['specs'][b]['main']), mode))
                    if dd < best[0]: best = (dd, a + '/' + b)
            pair[mode] = (round(best[0], 1), best[1])
        res[opt] = dict(bots=R, ecart_min_entre_bots=pair, hero_rendu=rgb2hex(hero_px))
    # reference : les teintes provisoires actuelles, niveau design seulement (sol = mediane du sol de l'option A)
    ref = {}; spec = json.load(open(os.path.join(BO, 'A', 'specs.json'), encoding='utf8')); fl = hex2rgb(res['A']['bots']['charger']['sol_rendu']); hero_tint = hex2rgb(spec['hero'])
    for typ, c in ACTUEL.items():
        ref[typ] = {mode: dict(vs_sol=round(contrast(simulate(hex2rgb(c), mode), simulate(fl, mode)), 2), vs_heros=round(de2000(simulate(hex2rgb(c), mode), simulate(hero_tint, mode)), 1)) for mode in MODES}
    res['actuel_provisoire'] = ref
    json.dump(res, open(os.path.join(STY, 'mesures-bots-abc.json'), 'w'), indent=1, ensure_ascii=False)
    # tableau texte
    L = ['Mesures des couleurs de bots, 4 modes de vision. Seuils : bot/sol >= %.0f:1 (WCAG), bot/heros >= %.0f (CIEDE2000, seuil choisi). Rien de visuel n\'est retenu.' % (SEUIL_SOL, SEUIL_HEROS),
         'heros = teinte %s ; sol = mediane des pixels aqua autour du bot sur le rendu 832x384 ; "design" = teinte de base du tissu, "rendu" = mediane des pixels du tronc et des jambes du bot (ombres et contour compris).' % spec['hero'], '']
    for opt in 'ABC':
        L.append('=== Option %s ===' % opt)
        L.append('%-8s %-9s %-7s | %s' % ('bot', 'teinte', 'sol', ' | '.join('%-23s' % m for m in MODES)))
        L.append('%-8s %-9s %-7s | %s' % ('', '', '', ' | '.join('sol    heros(dE)  rendu' for m in MODES)))
        for typ in TYPES:
            r = res[opt]['bots'][typ]
            for j, t in enumerate(r['teintes']):
                cells = []
                for m in MODES:
                    d = r['modes'][m]; ok = d['design_vs_sol'][j] >= SEUIL_SOL and d['design_vs_heros'][j] >= SEUIL_HEROS and (j > 0 or d['rendu_vs_sol'] >= SEUIL_SOL)
                    cells.append('%4.1f:1 %5.1f  %4.1f:1%s' % (d['design_vs_sol'][j], d['design_vs_heros'][j], d['rendu_vs_sol'], ' ' if ok else '!') if j == 0 else '%4.1f:1 %5.1f%s' % (d['design_vs_sol'][j], d['design_vs_heros'][j], ' ' if ok else '!') + '        ')
                L.append('%-8s %-9s %-7s | %s' % (typ + ('' if j == 0 else ' bas'), t, r['sol_rendu'] if j == 0 else '', ' | '.join('%-23s' % c for c in cells)))
        L.append('ecart minimal entre deux types de bots (dE00, teinte principale) : ' + ' ; '.join('%s %s (%s)' % (m, *res[opt]['ecart_min_entre_bots'][m]) for m in MODES))
        L.append('rendu bot/heros (dE00, medianes de pixels) : ' + ' ; '.join('%s %s' % (typ, '/'.join('%.0f' % res[opt]['bots'][typ]['modes'][m]['rendu_vs_heros'] for m in MODES)) for typ in TYPES) + '   (ordre des modes : ' + '/'.join(MODES) + ')')
        L.append('')
    L.append('=== Reference : teintes provisoires actuelles (design seulement) ===')
    for typ, c in ACTUEL.items(): L.append('%-8s %-9s %s' % (typ, c, ' | '.join('%s sol %.1f:1 heros %.0f' % (m, ref[typ][m]['vs_sol'], ref[typ][m]['vs_heros']) for m in MODES)))
    L += ['', '"!" = sous un seuil. Colonnes : sol = contraste de luminance teinte/sol ; heros(dE) = ecart de couleur teinte/heros ; rendu = contraste de luminance mediane du bot/sol.']
    open(os.path.join(STY, 'mesures-bots-abc.txt'), 'w', encoding='utf8').write('\n'.join(L)); print('\n'.join(L))

main()
