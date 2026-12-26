"""Contact sheet: HDR scenes through every film map, the same sums the page does (no grain). sheet.py <luts> <hdr dir> <out.jpg>"""
import sys, json, glob, os, numpy as np, cv2
from scipy.ndimage import map_coordinates
L, H, OUT = sys.argv[1:4]; N = 33
def lut(k, n): return np.fromfile(f'{L}/{k}.{n}.f32', np.float32).reshape(N, N, N, 3)
def look(t, x):  # x rgb 0..1, t[b,g,r]
    c = [np.clip(x[..., i], 0, 1) * (N - 1) for i in (2, 1, 0)]
    return np.stack([map_coordinates(t[..., k], c, order=1, mode='nearest') for k in range(3)], -1)
def view(img, yaw, pitch, fov, w, h):
    f = w / 2 / np.tan(np.radians(fov / 2)); x, y = np.meshgrid(np.arange(w) - w / 2 + .5, h / 2 - np.arange(h) - .5)
    d = np.stack([x, y, -np.full_like(x, f)], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True)
    p, a = np.radians(pitch), np.radians(yaw)
    dy = d[..., 1] * np.cos(p) - d[..., 2] * np.sin(p) * -1; dz = d[..., 2] * np.cos(p) - d[..., 1] * np.sin(p) * -1
    dy = d[..., 1] * np.cos(p) - d[..., 2] * np.sin(p); dz = d[..., 1] * np.sin(p) + d[..., 2] * np.cos(p)
    X = d[..., 0] * np.cos(a) + dz * np.sin(a); Z = -d[..., 0] * np.sin(a) + dz * np.cos(a)
    u = (np.arctan2(X, -Z) / (2 * np.pi) + .5) * img.shape[1]; v = np.arccos(np.clip(dy, -1, 1)) / np.pi * img.shape[0]
    return cv2.remap(img, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
V = dict(christmas_photo_studio_01=(85, -4, 55), venice_sunset=(20, 2, 60), vignaioli_night=(-35, 2, 60), urban_street_04=(-40, 3, 60), sunny_vondelpark=(10, 4, 60), artist_workshop=(60, 2, 60))
films = ['plain'] + [os.path.basename(f)[:-5] for f in sorted(glob.glob(L + '/*.json'))]
w, h = 330, 220; S = np.zeros((h * len(V) , w * len(films), 3), np.float32)
for r, (n, (yaw, pi, fov)) in enumerate(V.items()):
    im = cv2.imread(f'{H}/{n}_4k.hdr', cv2.IMREAD_UNCHANGED)[..., ::-1]; im = cv2.GaussianBlur(im, (0, 0), 1.2)
    x = view(im, yaw, pi, fov, w, h); Y = x @ [.2126, .7152, .0722]
    x = x * .18 / np.exp(np.mean(np.log(np.clip(Y, 1e-4, None)))) * .9
    for c, k in enumerate(films):
        if k == 'plain': o = np.clip(x, 0, 1) ** (1 / 2.2)
        else:
            g = (np.log2(np.clip(x, 1e-6, None) / .18) + 10) / 18; o = look(lut(k, 'P'), look(lut(k, 'D'), g))
        S[r * h:(r + 1) * h, c * w:(c + 1) * w] = o
S = (np.clip(S, 0, 1) * 255).astype(np.uint8)[..., ::-1].copy()
for c, k in enumerate(films): cv2.putText(S, k, (c * w + 8, 20), 0, .6, (255, 255, 255), 2)
half = (len(films) + 1) // 2 * w
cv2.imwrite(OUT.replace('.jpg', '1.jpg'), S[:, :half], [1, 90]); cv2.imwrite(OUT.replace('.jpg', '2.jpg'), S[:, half:], [1, 90]); print(S.shape)
