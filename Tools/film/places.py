"""Cuts a Poly Haven HDR panorama into what the page loads.
places.py <in.hdr> <id> <public/places>
  base.webp   4096 x 2048, the whole place
  env.webp    256 x 128, for lighting the camera
  t/<x>_<y>.webp   16 x 8 sharp tiles of 1024 px (plus a 2 px rim), loaded only where you look
All values are light, not colour codes: y = (v / (v + 1)) ^ (1 / 2.2), so 8 bits reach 9 stops over grey."""
import sys, os, json, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
src, pid, out = sys.argv[1:4]; O = f'{out}/{pid}'; os.makedirs(O + '/t', exist_ok=True)
rng = np.random.default_rng(1)
def enc(v):
    v = np.clip(v, 0, None); y = (v / (v + 1)) ** (1 / 2.2) * 255
    return np.clip(y + rng.random(y.shape[:2] + (1,), np.float32) - .5 + .5, 0, 255).astype(np.uint8)
def save(a, p, q): Image.fromarray(a).save(p, 'WEBP', quality=q, method=4)
im = cv2.imread(src, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32)
W, H = 16384, 8192
small = cv2.resize(im, (1024, 512), interpolation=cv2.INTER_AREA)
lat = np.cos((np.arange(512) + .5) / 512 * np.pi - np.pi / 2)[:, None]
Y = small @ np.array([.2126, .7152, .0722], np.float32); band = slice(150, 370)
gain = .18 / np.exp((np.log(np.clip(Y[band], 1e-5, None)) * lat[band]).sum() / (lat[band].sum() * 1024))
im *= gain
save(enc(cv2.resize(im, (4096, 2048), interpolation=cv2.INTER_AREA)), O + '/base.webp', 82)
save(enc(cv2.resize(im, (256, 128), interpolation=cv2.INTER_AREA)), O + '/env.webp', 92)
if im.shape[1] != W: im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
def tile(a):
    x, y = a; X = np.arange(x * 1024 - 2, x * 1024 + 1026) % W; Yy = np.clip(np.arange(y * 1024 - 2, y * 1024 + 1026), 0, H - 1)
    t = im[Yy[0]:Yy[-1] + 1][np.clip(Yy - Yy[0], 0, None)][:, X] if x in (0, 15) else im[Yy][:, X[0]:X[-1] + 1]
    save(enc(t), f'{O}/t/{x}_{y}.webp', 80); return os.path.getsize(f'{O}/t/{x}_{y}.webp')
with ThreadPoolExecutor(4) as e: s = list(e.map(tile, [(x, y) for y in range(8) for x in range(16)]))
print(json.dumps(dict(id=pid, gain=float(gain), base=os.path.getsize(O + '/base.webp'), tiles=sum(s), biggest=max(s))))
