from PIL import Image
import numpy as np

cuts = ['t2.00', 't5.50', 't9.00', 't13.50', 't16.50', 't18.50']
print("=== REVISION 04 ANALYSIS ===")
for c in cuts:
    im = Image.open(f"projects/baseline-test-rev04/review/key_cuts/{c}.jpg")
    w, h = im.size
    crop_center = im.crop((int(w*0.15), int(h*0.20), int(w*0.85), int(h*0.80)))
    arr = np.array(crop_center)
    
    skin_mask = (arr[:, :, 0] > 190) & (arr[:, :, 1] > 150) & (arr[:, :, 1] < 235) & (arr[:, :, 2] > 120) & (arr[:, :, 2] < 195)
    orange_mask = (arr[:, :, 0] > 190) & (arr[:, :, 1] > 70) & (arr[:, :, 1] < 150) & (arr[:, :, 2] < 50)
    white_mask = (arr[:, :, 0] > 235) & (arr[:, :, 1] > 235) & (arr[:, :, 2] > 235)
    
    print(f"  {c}: Skin={skin_mask.sum():6d} | Orange Jacket={orange_mask.sum():6d} | Eye White={white_mask.sum():5d}")

