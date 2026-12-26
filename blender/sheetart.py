"""2D drawing in millimetres for prints, engravings and moulded marks. Runs in blender/build/venv (pillow, numpy, scipy).
A Sheet covers one face of a camera: <name>_c.png (paint, straight alpha) and <name>_h.png (16 bit height, .5 = 0, +-HM mm)."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = f'{ROOT}/art/tex'; os.makedirs(OUT, exist_ok=True); HM = .5
SF = '/System/Library/Fonts/'; SU = SF + 'Supplemental/'
FONTS = dict(helv=(SF + 'HelveticaNeue.ttc', 0), helvb=(SF + 'HelveticaNeue.ttc', 1), helvm=(SF + 'HelveticaNeue.ttc', 10), helvcb=(SF + 'HelveticaNeue.ttc', 4), din=(SU + 'DIN Alternate Bold.ttf', 0), dinc=(SU + 'DIN Condensed Bold.ttf', 0), futura=(SU + 'Futura.ttc', 0), futurab=(SU + 'Futura.ttc', 2), futurac=(SU + 'Futura.ttc', 3), gill=(SU + 'GillSans.ttc', 0), gillb=(SU + 'GillSans.ttc', 1), avenir=(SF + 'Avenir Next.ttc', 0), avenirb=(SF + 'Avenir Next.ttc', 2), arialr=(SU + 'Arial Rounded Bold.ttf', 0), copper=(SU + 'Copperplate.ttc', 0), opt=(SF + 'Optima.ttc', 0))
def hexc(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)
class Sheet:
    def __init__(s, name, w, h, pp=30, ss=2):
        s.name, s.w, s.h, s.pp, s.ss = name, w, h, pp, ss; s.k = pp * ss; s.W, s.H = round(w * s.k), round(h * s.k)
        s.c = np.zeros((s.H, s.W, 3), 'f4'); s.a = np.zeros((s.H, s.W), 'f4'); s.z = np.zeros((s.H, s.W), 'f4')
    def px(s, x, y): return ((x + s.w / 2) * s.k, (s.h / 2 - y) * s.k)
    def put(s, m, x0, y0, col=None, h=None, a=1., soft=0., mode='set'):
        """m: 0-1 mask placed with its corner at pixel x0, y0"""
        if soft: p = int(soft * s.k * 3) + 1; m = nd.gaussian_filter(np.pad(m, p), soft * s.k); x0 -= p; y0 -= p
        x0, y0 = int(round(x0)), int(round(y0)); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(s.W, x0 + m.shape[1]), min(s.H, y0 + m.shape[0])
        if X1 <= X0 or Y1 <= Y0: return
        m = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; q = (slice(Y0, Y1), slice(X0, X1))
        if col is not None:
            k = m * a; c = np.array(hexc(col), 'f4') / 255; A = s.a[q]; o = k + A * (1 - k); s.c[q] = np.where(o[..., None] > 1e-4, (c * k[..., None] + s.c[q] * (A * (1 - k))[..., None]) / np.maximum(o, 1e-4)[..., None], s.c[q]); s.a[q] = o
        if h is not None: s.z[q] = s.z[q] * (1 - m) + h * m if mode == 'set' else s.z[q] + h * m
    def shape(s, fn, x0, y0, x1, y1, **kw):
        """fn(draw, P) draws white with P mapping mm to pixels of a crop"""
        a, b = s.px(x0, y1); c, d = s.px(x1, y0); a, b = math.floor(a) - 4, math.floor(b) - 4; im = Image.new('L', (math.ceil(c) - a + 4, math.ceil(d) - b + 4)); fn(ImageDraw.Draw(im), lambda x, y: (s.px(x, y)[0] - a, s.px(x, y)[1] - b)); s.put(np.asarray(im, 'f4') / 255, a, b, **kw)
    def poly(s, P, **kw): X, Y = [p[0] for p in P], [p[1] for p in P]; s.shape(lambda d, q: d.polygon([q(*p) for p in P], fill=255), min(X), min(Y), max(X), max(Y), **kw)
    def line(s, P, w, closed=False, **kw):
        X, Y = [p[0] for p in P], [p[1] for p in P]
        def f(d, q):
            Q = [q(*p) for p in P] + ([q(*P[0])] if closed else []); d.line(Q, fill=255, width=max(1, round(w * s.k)), joint='curve'); r = w * s.k / 2
            for x, y in Q: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        s.shape(f, min(X) - w, min(Y) - w, max(X) + w, max(Y) + w, **kw)
    def disc(s, x, y, r, r1=None, **kw):
        def f(d, q):
            a, b = q(x - r, y + r); c, e = q(x + r, y - r); d.ellipse((a, b, c, e), fill=255)
            if r1: a, b = q(x - r1, y + r1); c, e = q(x + r1, y - r1); d.ellipse((a, b, c, e), fill=0)
        s.shape(f, x - r, y - r, x + r, y + r, **kw)
    def arc(s, x, y, r, a0, a1, w, **kw): n = max(4, int(abs(a1 - a0) / 3)); s.line([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], w, **kw)
    def rrect(s, x, y, ww, hh, r, ring=0, **kw):
        def f(d, q):
            a, b = q(x - ww / 2, y + hh / 2); c, e = q(x + ww / 2, y - hh / 2); d.rounded_rectangle((a, b, c, e), r * s.k, fill=255)
            if ring: a, b = q(x - ww / 2 + ring, y + hh / 2 - ring); c, e = q(x + ww / 2 - ring, y - hh / 2 + ring); d.rounded_rectangle((a, b, c, e), max(0, r - ring) * s.k, fill=0)
        s.shape(f, x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2, **kw)
    def glyphs(s, t, size, font, track=0., sx=1.):
        """mask of a line of text; size = cap height in mm. Returns mask, width mm"""
        p, i = FONTS[font]; cap = ImageFont.truetype(p, 1000, index=i).getbbox('H'); f = ImageFont.truetype(p, max(4, round(size * s.k * 1000 / (cap[3] - cap[1]))), index=i); x = 0; pos = []
        for ch in t: pos.append(x); x += f.getlength(ch) + track * s.k
        W = max(1, math.ceil(x - track * s.k)) + 8; base = f.getbbox('H'); hh = base[3] - base[1]; pad = round(hh * .5); im = Image.new('L', (W, hh + 2 * pad)); d = ImageDraw.Draw(im)
        for ch, q in zip(t, pos): d.text((q + 4, pad - base[1]), ch, fill=255, font=f)
        if sx != 1: im = im.resize((max(1, round(im.width * sx)), im.height), Image.LANCZOS)
        return im, hh, pad
    def text(s, t, x, y, size, font='helv', track=0., anchor='m', rot=0., sx=1., **kw):
        """y = middle of the capitals; anchor l, m, r"""
        im, hh, pad = s.glyphs(t, size, font, track, sx); w = im.width
        if rot:
            q = max(im.size) * 2; c = Image.new('L', (q, q)); ox = {'l': 4, 'm': w / 2, 'r': w - 4}[anchor]; c.paste(im, (round(q / 2 - ox), q // 2 - im.height // 2)); im = c.rotate(rot, Image.BICUBIC); a, b = s.px(x, y); s.put(np.asarray(im, 'f4') / 255, a - q / 2, b - q / 2, **kw)
        else: a, b = s.px(x, y); s.put(np.asarray(im, 'f4') / 255, a - {'l': 4, 'm': w / 2, 'r': w - 4}[anchor], b - im.height / 2, **kw)
        return (w - 8) / s.k
    def ring(s, t, x, y, r, mid, size, font='helv', track=0., inside=False, **kw):
        """text on a circle, centred on angle mid (deg, 90 = top), letters outward (inside: read from the middle, feet out)"""
        p, i = FONTS[font]; cap = ImageFont.truetype(p, 1000, index=i).getbbox('H'); f = ImageFont.truetype(p, max(4, round(size * s.k * 1000 / (cap[3] - cap[1]))), index=i); L = [f.getlength(ch) / s.k + track for ch in t]; tot = sum(L) - track; at = -tot / 2; sg = 1 if inside else -1
        for ch, l in zip(t, L): m = at + (l - track) / 2; at += l; a = mid + sg * math.degrees(m / r); (ch != ' ') and s.text(ch, x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), size, font, rot=a - 90 + (180 if inside else 0), **kw)
    def noise(s, sc, seed=0):
        r = np.random.default_rng(seed); n = r.random((max(4, int(s.h / sc) + 4), max(4, int(s.w / sc) + 4))).astype('f4'); return np.clip(nd.zoom(n, (s.H / (n.shape[0] - 1) * 1.01, s.W / (n.shape[1] - 1) * 1.01), order=3)[:s.H, :s.W], 0, 1)
    def save(s, blur=.02, h=True):
        W, H = round(s.w * s.pp), round(s.h * s.pp); a = np.asarray(Image.fromarray(s.a).resize((W, H), Image.BOX)); c = np.stack([np.asarray(Image.fromarray(s.c[..., i] * s.a).resize((W, H), Image.BOX)) for i in range(3)], -1) / np.maximum(a, 1e-4)[..., None]
        if (a > .02).any() and (a < .02).any(): i = nd.distance_transform_edt(a < .02, return_indices=True, return_distances=False); c = c[i[0], i[1]]      # ink colour carried under the clear texels
        Image.fromarray((np.clip(np.dstack([c, a]), 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(f'{OUT}/{s.name}_c.png', compress_level=4)
        if h: z = np.asarray(Image.fromarray(nd.gaussian_filter(s.z, blur * s.k)).resize((W, H), Image.BOX)); Image.fromarray((np.clip(z / HM / 2 + .5, 0, 1) * 65535).astype('u2')).save(f'{OUT}/{s.name}_h.png', compress_level=4)
        print(s.name, W, H, 'ink', round(float(a.mean()), 3), 'h', round(float(s.z.min()), 2), round(float(s.z.max()), 2), flush=True)
# ------------------------------------------------ small symbols, each about size mm high at x, y
def bolt(s, x, y, z, **kw): s.poly([(x + z * a, y + z * b) for a, b in ((.12, .5), (-.26, -.06), (-.03, -.06), (-.14, -.5), (.26, .12), (.03, .12), (.2, .5))], **kw)
def flower(s, x, y, z, **kw):
    for i in range(3): a = math.radians(90 + (i - 1) * 62); s.disc(x + z * .22 * math.cos(a), y + z * .1 + z * .22 * math.sin(a), z * .17, **kw)
    s.line([(x, y + z * .05), (x, y - z * .45)], z * .09, **kw); s.poly([(x, y - z * .42), (x - z * .36, y - z * .1), (x - z * .1, y - z * .16)], **kw); s.poly([(x, y - z * .42), (x + z * .36, y - z * .1), (x + z * .1, y - z * .16)], **kw)
def timer(s, x, y, z, **kw): s.arc(x, y, z * .4, 120, 420, z * .1, **kw); s.line([(x, y), (x - z * .2, y + z * .22)], z * .1, **kw); s.line([(x, y + z * .4), (x, y + z * .25)], z * .1, **kw)
def trash(s, x, y, z, **kw): s.poly([(x - z * .28, y + z * .22), (x + z * .28, y + z * .22), (x + z * .2, y - z * .48), (x - z * .2, y - z * .48)], **kw); s.rrect(x, y + z * .34, z * .7, z * .12, z * .04, **kw); s.rrect(x, y + z * .45, z * .24, z * .12, z * .04, **kw)
def play(s, x, y, z, **kw): s.rrect(x, y, z * 1.25, z, z * .14, ring=z * .1, **kw); s.poly([(x - z * .2, y + z * .27), (x - z * .2, y - z * .27), (x + z * .3, y)], **kw)
def cam(s, x, y, z, **kw): s.rrect(x, y - z * .06, z * 1.2, z * .74, z * .12, **kw); s.rrect(x - z * .12, y + z * .34, z * .42, z * .2, z * .05, **kw)
def movie(s, x, y, z, **kw): s.rrect(x - z * .12, y - z * .1, z * .86, z * .6, z * .1, **kw); s.poly([(x + z * .34, y - z * .1), (x + z * .64, y + z * .16), (x + z * .64, y - z * .36)], **kw); s.disc(x - z * .36, y + z * .34, z * .18, **kw); s.disc(x + z * .06, y + z * .34, z * .18, **kw)
def mount(s, x, y, z, **kw): s.poly([(x - z * .62, y - z * .4), (x - z * .18, y + z * .4), (x + z * .1, y - z * .08), (x + z * .26, y + z * .16), (x + z * .62, y - z * .4)], **kw)
def face(s, x, y, z, **kw): s.disc(x, y + z * .18, z * .22, **kw); s.poly([(x - z * .42, y - z * .46), (x - z * .3, y - z * .1), (x + z * .3, y - z * .1), (x + z * .42, y - z * .46)], **kw)
def moon(s, x, y, z, bg=None, **kw): s.poly([(x + z * .5 * math.cos(math.radians(a)), y + z * .5 * math.sin(math.radians(a))) for a in range(60, 301, 8)] + [(x + z * .2 + z * .42 * math.cos(math.radians(a)), y + z * .42 * math.sin(math.radians(a))) for a in range(270, 89, -8)], **kw)
def run(*F):
    """each sheet in its own process"""
    import multiprocessing as mp
    c = mp.get_context('fork'); P = [c.Process(target=f) for f in F]; [p.start() for p in P]; [p.join() for p in P]
    if any(p.exitcode for p in P): raise SystemExit('a sheet failed')
