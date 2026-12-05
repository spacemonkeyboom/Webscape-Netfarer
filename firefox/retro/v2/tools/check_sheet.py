"""Verify a Grok sheet: real PNG, size, magenta background share, no embedded text chunks.
Run: python3 -I check_sheet.py <sheet.png>"""
import sys
from PIL import Image
p = sys.argv[1]
with open(p, "rb") as f:
    head = f.read(8)
print("png signature ok:", head == b"\x89PNG\r\n\x1a\n")
im = Image.open(p)
im.verify()
im = Image.open(p)
print("format", im.format, "size", im.size, "mode", im.mode)
print("info keys (text chunks):", {k: (str(v)[:80]) for k, v in im.info.items()})
im = im.convert("RGB")
px = im.load(); w, h = im.size; mag = 0
for y in range(0, h, 2):
    for x in range(0, w, 2):
        r, g, b = px[x, y]
        if r > 200 and b > 200 and g < 80: mag += 1
print("magenta share %.2f" % (mag / ((w // 2) * (h // 2))))
