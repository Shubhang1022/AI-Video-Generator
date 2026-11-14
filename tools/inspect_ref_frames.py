from PIL import Image
import glob
import numpy as np

files = sorted(glob.glob("references/frames/*.jpg"))
print(f"Total reference frames: {len(files)}")
for f in files[:8]:
    im = Image.open(f)
    print(f"{f}: size={im.size}")

