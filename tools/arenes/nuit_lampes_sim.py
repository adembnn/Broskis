"""Simule la visibilité des lampes de poteaux dans le cadre aux 4 caps et 2 tailles (caméras relevées par nuit-cameras.mjs).
Usage : python -I tools/arenes/nuit_lampes_sim.py cameras.json hauteur_lampe x1,z1 x2,z2 ...   (un point dans le cadre : |x| et |y| < 0,94 en coordonnées normalisées, devant la caméra)"""
import sys, json
import numpy as np
cams = json.load(open(sys.argv[1])); h = float(sys.argv[2]); poles = [tuple(map(float, a.split(','))) for a in sys.argv[3:]]
def vis(vp, p):
    v = vp @ np.array([p[0], p[1], p[2], 1.0])
    if v[3] <= 0: return False
    return abs(v[0] / v[3]) < 0.94 and abs(v[1] / v[3]) < 0.94
worst = 99
for c in cams:
    vp = np.array(c['vues'][0]['vp']).reshape(4, 4, order='F')
    n = [vis(vp, (x, h, z)) for x, z in poles]; worst = min(worst, sum(n))
    print(c['w'], c['cap'], sum(n), ''.join('X' if k else '.' for k in n))
print('minimum', worst)
