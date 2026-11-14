# Let's inspect the 6 key review frames we extracted in rev03
from PIL import Image
import numpy as np

# Let's crop Alex's head area in each of the 6 key frames to see where his face is
cuts = ['t2.00', 't5.50', 't9.00', 't13.50', 't16.50', 't18.50']
for c in cuts:
    im = Image.open(f"projects/baseline-test-rev03/review/key_cuts/{c}.jpg")
    # Save a crop of the center area (around Alex)
    w, h = im.size
    crop_center = im.crop((int(w*0.2), int(h*0.25), int(w*0.8), int(h*0.75)))
    crop_center.save(f"projects/baseline-test-rev03/review/key_cuts/crop_{c}.jpg")
    print(f"Cropped {c}")

