"""Makes thumbnails and KHA Movie FX.drfx (run: .venv/bin/python package.py).

Thumbnails are simple title cards drawn here, with no footage or artwork from anywhere else.
"""
import os
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build

# background, accent
LOOKS = [
    ((28, 28, 30), (200, 200, 200)), ((36, 34, 24), (196, 44, 30)), ((38, 24, 34), (220, 20, 40)),
    ((24, 22, 18), (240, 225, 190)), ((10, 10, 14), (170, 8, 10)), ((214, 166, 48), (245, 243, 232)),
    ((66, 130, 130), (210, 30, 40)), ((140, 135, 122), (25, 22, 18)), ((22, 12, 52), (176, 148, 250)),
    ((207, 201, 176), (44, 38, 28)), ((190, 14, 28), (250, 248, 246)), ((40, 56, 62), (242, 240, 220)),
    ((128, 8, 6), (228, 220, 200)), ((224, 221, 218), (204, 26, 22)), ((4, 4, 4), (240, 20, 40)),
    ((46, 48, 56), (236, 236, 232)), ((150, 92, 40), (246, 182, 56)), ((40, 26, 46), (250, 236, 210)),
    ((86, 66, 44), (244, 154, 10)), ((90, 4, 12), (232, 226, 218)), ((32, 36, 28), (248, 92, 14)),
    ((28, 44, 52), (255, 40, 10)), ((30, 8, 10), (255, 8, 16)), ((70, 70, 72), (255, 40, 10)),
    ((60, 2, 4), (230, 224, 220)), ((232, 240, 232), (40, 180, 60)), ((40, 40, 44), (238, 238, 236)),
    ((180, 160, 146), (252, 184, 68)), ((22, 20, 20), (196, 44, 38)), ((16, 26, 30), (170, 0, 6)),
]
FONT = "/System/Library/Fonts/Helvetica.ttc"


def thumbnail(i, path):
    bg, accent = LOOKS[i - 1]
    im = Image.new("RGB", (416, 234), bg)
    d = ImageDraw.Draw(im)
    label = build.EFFECTS[i - 1][0].upper()
    size = 56
    while ImageFont.truetype(FONT, size, index=1).getlength(label) > 372:
        size -= 2
    d.rectangle([22, 22, 70, 30], fill=accent)
    d.text((22, 42), "KHA MOVIE FX  %02d" % i, font=ImageFont.truetype(FONT, 22, index=1), fill=accent)
    d.text((22, 196), label, font=ImageFont.truetype(FONT, size, index=1), fill=accent, anchor="ls")
    im.save(path)


def main():
    out = os.path.join(build.ROOT, "KHA Movie FX.drfx")
    thumbs = os.path.join(build.ROOT, "Thumbnails")
    os.makedirs(thumbs, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for i in range(1, len(build.EFFECTS) + 1):
            name = build.title(i)
            png = os.path.join(thumbs, name + ".png")
            thumbnail(i, png)
            z.write(os.path.join(build.OUT, name + ".setting"), "Edit/Effects/KHA Movie FX/%s.setting" % name)
            z.write(png, "Edit/Effects/KHA Movie FX/%s.png" % name)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
