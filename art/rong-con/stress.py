"""Bốn góc khó trên từng dáng."""

import sys

from poses import poses
from studio import WORK, Image, build, ground, render

parts = build()
sheet = Image.new("RGB", (1320, 1980))
for i, params in enumerate(poses):
    for j, (yaw, tilt) in enumerate([(85, 6), (-50, 8), (135, 7), (0, 77)]):
        im = render(parts, params, yaw, tilt, size=330)
        sheet.paste(ground(im), (330 * j, 330 * i))
sheet.save(WORK / f"v{sys.argv[1]}.jpg", quality=90)
