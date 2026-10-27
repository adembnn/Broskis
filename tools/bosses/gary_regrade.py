"""Re-compose l'atlas de Gary depuis les passes cuites (1 s), avec un autre grade de compensation du moteur.
    blender --background --python tools/bosses/gary_regrade.py -- [--hue 16] [--sat 1.15] [--boost 0.8] [--lift 0] [--tint r,g,b] [--out png]
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_kit as mk
import gary_tex as gt

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
g = {k: float(A[A.index("--" + k) + 1]) for k in ("hue", "sat", "boost", "lift", "gamma") if "--" + k in A}
if "--tint" in A:
    g["tint"] = tuple(float(x) for x in A[A.index("--tint") + 1].split(","))
out_dir = os.path.join(mk.REPO, "assets-src", "bosses", "gary")
p = gt.recompose(None, "gary", out_dir, g)
if "--out" in A:
    import shutil
    shutil.copy(p, A[A.index("--out") + 1])
print("[regrade]", g, p, flush=True)
os._exit(0)
