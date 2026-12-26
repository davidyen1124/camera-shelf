"""look at a sheet on a plain ground: seeart.py name [bg hex] [x0 y0 x1 y1 in mm from the left top] -> build/look/art.png"""
import sys; from PIL import Image; import numpy as np; from sheetart import OUT, ROOT, hexc
im = Image.open(f'{OUT}/{sys.argv[1]}_c.png'); b = Image.new('RGB', im.size, hexc(sys.argv[2] if len(sys.argv) > 2 else '#b4b2ac')); b.paste(im, (0, 0), im)
b.thumbnail((1400, 1400)); b.save(f'{ROOT}/blender/build/look/art.png'); print(b.size)
