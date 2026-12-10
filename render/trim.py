"""Crop empty margins from README renders (white background or transparent), keeping a small border."""
import sys
from PIL import Image, ImageChops

PAD = 24
for path in sys.argv[1:]:
    im = Image.open(path)
    if im.mode == "RGBA" and im.getextrema()[3][0] < 255:
        box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    else:
        rgb = im.convert("RGB")
        diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, (255, 255, 255))).convert("L")
        box = diff.point(lambda d: 255 if d > 6 else 0).getbbox()
    if not box:
        continue
    l, t, r, b = box
    box = (max(l - PAD, 0), max(t - PAD, 0), min(r + PAD, im.width), min(b + PAD, im.height))
    im.crop(box).save(path, optimize=True)
    print(f"{path}: {im.size} -> {(box[2]-box[0], box[3]-box[1])}")
