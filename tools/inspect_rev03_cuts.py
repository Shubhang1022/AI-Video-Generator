from PIL import Image
import numpy as np
import glob

files = sorted(glob.glob("projects/baseline-test-rev03/review/key_cuts/*.jpg"))
for f in files:
    im = Image.open(f)
    arr = np.array(im)
    print(f"{f}: size={im.size}, mean_rgb={arr.mean(axis=(0,1)).round(1)}")

