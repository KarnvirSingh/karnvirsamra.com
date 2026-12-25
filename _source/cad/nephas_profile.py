"""Outline of Nephas for the lathe in index.html (NEPHAS and THROAT), from the cut-out engine.webp.
The flange is 6.0 in across; heights are metres above the flange top, which bolts to the engine adapter."""
import numpy as np, json
from PIL import Image
from scipy.ndimage import median_filter
a = np.array(Image.open('engine.webp').convert('RGBA'))[:, :, 3]
H, W = a.shape; cx = 125.5; ftop = 214; pxm = 0.0762 / 106.5
w = np.zeros(H)
for y in range(H):
    xs = np.where(a[y] > 110)[0]
    if len(xs): w[y] = min(cx - xs.min(), xs.max() - cx)   # narrower side, so side fittings drop out
bot = np.arange(H - 45, H); yexit = bot[np.argmax(w[bot])]
ws = median_filter(w, size=9)
ys = list(range(150, yexit, 5)) + [yexit]
prof = [[round(float(ws[y]) * pxm, 4), round(-(y - ftop) * pxm, 4)] for y in ys]
prof[-1][0] = round(float(w[yexit]) * pxm, 4)
throat = min((i for i, (r, y) in enumerate(prof) if y < -0.15), key=lambda i: prof[i][0])
print('const NEPHAS=' + json.dumps(prof, separators=(',', ':')) + ';')
print('const THROAT=%d;' % throat)
