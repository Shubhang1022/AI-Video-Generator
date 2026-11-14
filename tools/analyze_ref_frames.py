from PIL import Image
import numpy as np
import glob

cuts = sorted(glob.glob("references/inspect_cuts/*.jpg"))
for c in cuts:
    im = Image.open(c)
    w, h = im.size
    arr = np.array(im)
    top_half = arr[:h//2, :]
    bot_half = arr[h//2:, :]
    print(f"=== {c} ===")
    print(f"  Dimensions: {w}x{h}")
    print(f"  Mean RGB Top: {top_half.mean(axis=(0,1)).round(1)} | Bottom: {bot_half.mean(axis=(0,1)).round(1)}")
    # Check bottom 25% for subtitles (white/yellow pixels)
    sub_band = arr[int(h*0.75):int(h*0.92), :]
    bright_pixels = np.sum((sub_band[:, :, 0] > 200) & (sub_band[:, :, 1] > 200) & (sub_band[:, :, 2] > 200))
    yellow_pixels = np.sum((sub_band[:, :, 0] > 200) & (sub_band[:, :, 1] > 180) & (sub_band[:, :, 2] < 100))
    print(f"  Subtitles detection in band: Bright(white)={bright_pixels}, Yellow={yellow_pixels}")

