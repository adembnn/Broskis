"""Planche avant / apres du lot 1 (python systeme : Pillow). Usage : python tex_cartoon_planche.py <dossier_avant> <dossier_apres> <sortie.jpg>
Les dossiers contiennent les rendus isoles de tex_cartoon_rendus.py (NNN_nom_a.png). Une ligne par fiche : avant | apres, recadrage a 100 % (pas de reduction)."""
import sys, os
from PIL import Image, ImageDraw
ROWS = [('000 terrain (plage)', '000_static_terrain_a', (0, 380, 520, 768)), ('004 stands', '004_static_stands_c', (0, 330, 768, 768)),
        ('009 snack', '009_static_snack_a', (60, 120, 768, 768)), ('037 vending', '037_static_vending_a', (60, 0, 700, 768)),
        ('038 sign_swim', '038_static_sign_swim_a', (200, 0, 600, 400)), ('099 easel', '099_phys_easel_a', (40, 40, 680, 740))]

def main(av, ap, out):
    tiles = []
    for lab, n, box in ROWS:
        A = Image.open(os.path.join(av, n + '.png')).convert('RGB').crop(box); B = Image.open(os.path.join(ap, n + '.png')).convert('RGB').crop(box); tiles.append((lab, A, B))
    W = max(a.width for _, a, _ in tiles) * 2 + 20; H = sum(a.height + 28 for _, a, _ in tiles)
    im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im); y = 0
    for lab, A, B in tiles:
        d.text((6, y + 6), lab + '   AVANT (gauche)  |  APRES (droite)', fill=(0, 0, 0)); y += 28
        im.paste(A, (0, y)); im.paste(B, (A.width + 20, y)); y += A.height
    im.save(out, quality=88); print(out, im.size)

if __name__ == '__main__': main(*sys.argv[1:4])
