"""Face du chevalet de Nigel (lot 3) : texte net a la resolution demandee. Python systeme (numpy + Pillow), pas Blender.
Usage : python pool_accessoires_sign.py <largeur px> <hauteur px> <sortie.png>
Reutilise Pen / panel / C de pool_signs_b2.py (lus, jamais modifies) ; police Lilita One (OFL) comme tous les titres du jeu.
"""
import sys, os, importlib.util
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('sg', os.path.join(HERE, 'pool_signs_b2.py')); sg = importlib.util.module_from_spec(spec); spec.loader.exec_module(sg)
W, H, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
k = W / 300.0
p = sg.Pen(W, H); sg.panel(p, W, H, sg.C['cream'], border=sg.C['tealD'], band=0.3, ink=int(5 * k), edge=int(8 * k), r=int(18 * k))
p.text(W / 2, H * 0.22, 'TONIGHT', 30 * k, sg.C['blue'], 2.6 * k); p.text(W / 2, H * 0.50, 'SOLD OUT', 48 * k, sg.C['coral'], 3.6 * k); p.text(W / 2, H * 0.80, '14 / 14', 34 * k, sg.C['blue'], 2.6 * k)
a = p.done(); bg = np.array(sg.C['cream'], np.float32) / 255
rgb = a[..., :3] * a[..., 3:4] + (1 - a[..., 3:4]) * bg
Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(out)
