"""Assemble les 72 colonnes de tools/arenes/fond-tour.mjs en une bande dépliée de 360° (le panorama tel que le moteur le dessine). Usage : python -I tools/arenes/fond_tour.py <dossier colonnes> <sortie.png>
Mesure aussi la marche de luminosité entre colonnes voisines (écart moyen des colonnes de bord) et repère les 3 plus grosses marches."""
import sys, os, glob
import numpy as np
from PIL import Image
d, out = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(os.path.join(d, '[0-9][0-9].png')))
cols = [np.asarray(Image.open(f).convert('RGB')) for f in fs]
strip = np.concatenate(cols, 1)
Image.fromarray(strip).save(out)
steps = []
for i in range(len(cols)):
    a, b = cols[i][:, -1].astype(float), cols[(i + 1) % len(cols)][:, 0].astype(float)
    steps.append(float(np.abs(a - b).mean()))
inner = [float(np.abs(c[:, 1:].astype(float) - c[:, :-1].astype(float)).mean()) for c in cols]
print('bande', strip.shape, 'marche moyenne entre colonnes', round(float(np.mean(steps)), 2), 'variation moyenne dans une colonne', round(float(np.mean(inner)), 2))
top = sorted(range(len(steps)), key=lambda i: -steps[i])[:5]
print('plus grosses marches (colonne -> suivante, ecart 0-255):', [(i, round(steps[i], 1)) for i in top])
