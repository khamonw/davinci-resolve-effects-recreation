"""usage: compare.py out.jpg 1,2,3 [frames] - reference row above ours."""
import os
import sys
from PIL import Image, ImageDraw

nums = [int(x) for x in sys.argv[2].split(',')]
frames = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '9,16,36,60,108').split(',')]
W, H = 384, 216
S = Image.new('RGB', (W * len(frames), len(nums) * (2 * H + 20)), (255, 0, 255))
d = ImageDraw.Draw(S)
for r, i in enumerate(nums):
    y = r * (2 * H + 20)
    d.rectangle([0, y, S.width, y + 20], fill=(0, 0, 0))
    d.text((8, y + 5), 'effect %02d  frames %s   (top original, bottom ours)' % (i, frames), fill=(255, 255, 0))
    for k, f in enumerate(frames):
        for row, path in enumerate(('/tmp/khamfx/ref/%02d_%d.png' % (i, f), '/tmp/khamfx/out/%02d_%d.png' % (i, f))):
            if os.path.exists(path):
                S.paste(Image.open(path).convert('RGB').resize((W, H)), (k * W, y + 20 + row * H))
S.save(sys.argv[1], quality=85)
