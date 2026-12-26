"""contact sheet: contact.py out.jpg cols w h file..."""
import sys; from PIL import Image
o, n, w, h, *L = sys.argv[1:]; n, w, h = int(n), int(w), int(h); r = (len(L) + n - 1) // n; S = Image.new('RGB', (w * n, h * r), (30, 30, 30))
for i, p in enumerate(L): im = Image.open(p).convert('RGB'); im.thumbnail((w, h)); S.paste(im, (w * (i % n) + (w - im.width) // 2, h * (i // n) + (h - im.height) // 2))
S.save(o, quality=90); print(S.size)
