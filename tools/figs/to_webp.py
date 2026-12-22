# render_fdm.js が /tmp に作ったPNGを images/column/*.webp にする
import glob, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for f in sorted(glob.glob("/tmp/fdm-*.png")):
    out = os.path.join(ROOT, "images", "column", os.path.basename(f)[:-4] + ".webp")
    im = Image.open(f).convert("RGB"); im.save(out, quality=86); print(out, im.size)
