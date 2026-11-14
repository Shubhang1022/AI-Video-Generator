from PIL import Image
import numpy as np

cuts = ['t2.00', 't5.50', 't9.00', 't13.50', 't16.50', 't18.50']
for c in cuts:
    im = Image.open(f"projects/baseline-test-rev03/review/key_cuts/crop_{c}.jpg")
    arr = np.array(im)
    # Check skin pixels (R > 200, G in 160-220, B in 130-190)
    skin_mask = (arr[:, :, 0] > 190) & (arr[:, :, 1] > 150) & (arr[:, :, 1] < 230) & (arr[:, :, 2] > 120) & (arr[:, :, 2] < 195)
    # Check orange jacket pixels (R > 200, G in 80-140, B < 50)
    orange_mask = (arr[:, :, 0] > 190) & (arr[:, :, 1] > 70) & (arr[:, :, 1] < 150) & (arr[:, :, 2] < 50)
    # Check eye white pixels (R > 240, G > 240, B > 240)
    white_mask = (arr[:, :, 0] > 235) & (arr[:, :, 1] > 235) & (arr[:, :, 2] > 235)
    print(f"=== {c} ===")
    print(f"  Skin Pixels: {skin_mask.sum()} | Orange Jacket: {orange_mask.sum()} | Eye White: {white_mask.sum()}")

