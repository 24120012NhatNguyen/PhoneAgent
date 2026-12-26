"""Ghép ảnh RGBA lên nền tím để soi viền tách nền. Dùng: to_bang.py ra.jpg ảnh..."""
import sys, os
from PIL import Image, ImageDraw
ims = [Image.open(p).convert("RGBA") for p in sys.argv[2:]]
W, H, cols = 500, 400, 4
sheet = Image.new("RGB", (W * cols, H * ((len(ims) + cols - 1) // cols)), (150, 40, 160))
for i, (im, p) in enumerate(zip(ims, sys.argv[2:])):
    im.thumbnail((W, H))
    x, y = (i % cols) * W, (i // cols) * H
    sheet.paste(im, (x, y), im)
    ImageDraw.Draw(sheet).text((x + 4, y + 4), os.path.basename(p), fill=(255, 255, 0))
sheet.save(sys.argv[1], quality=90)
