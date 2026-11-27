"""python grid.py out.png img1 img2 ... -> 3-column contact sheet (400x300 tiles)"""
import sys
from PIL import Image
out, fs = sys.argv[1], sys.argv[2:]
c = 3; r = (len(fs) + c - 1) // c
o = Image.new('RGB', (c * 400, r * 300))
for k, f in enumerate(fs):
    o.paste(Image.open(f).resize((400, 300)), ((k % c) * 400, (k // c) * 300))
o.save(out)
