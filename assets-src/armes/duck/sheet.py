import sys, os
from PIL import Image
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "previews")
tag = sys.argv[1]
names = [f"{tag}_{v}.png" for v in ("front", "three4", "side", "back")]
ims = [Image.open(os.path.join(d, n)) for n in names if os.path.exists(os.path.join(d, n))]
w, h = ims[0].size
sheet = Image.new("RGB", (w * 2, h * 2))
for k, im in enumerate(ims):
    sheet.paste(im.convert("RGB"), ((k % 2) * w, (k // 2) * h))
sheet.save(os.path.join(d, f"sheet_{tag}.png"))
