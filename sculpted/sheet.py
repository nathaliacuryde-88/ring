#!/usr/bin/env python3
"""Labelled overview of the renders in ./images -> images/overview.jpg"""
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")
NAMES = ["fold", "swell", "tide", "melt", "press", "shell"]
S, G = 560, 12
im = Image.new("RGB", (6 * S + 4 * G, 2 * (S + G) + G), "#f4efec")
f = ImageFont.load_default(size=40)
d = ImageDraw.Draw(im)
for i, n in enumerate(NAMES):
    x, y = G + (i % 3) * (2 * S + G), G + (i // 3) * (S + G)
    for j, v in enumerate(("top", "angle")):
        p = Image.open(f"{D}/{n}_{v}.png").convert("RGB").resize((S, S), Image.LANCZOS)
        im.paste(p, (x + j * S, y))
    d.text((x + 20, y + 12), f"{i + 1}  {n.capitalize()}", font=f, fill="white")
im.save(f"{D}/overview.jpg", quality=90)
