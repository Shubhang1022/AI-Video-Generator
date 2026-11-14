from PIL import Image
import numpy as np

im = Image.open('references/inspect_cuts/sub_sample_ref1.jpg')
arr = np.array(im)
# Find text bbox
white_mask = (arr[:, :, 0] > 220) & (arr[:, :, 1] > 220) & (arr[:, :, 2] > 220)
y_indices, x_indices = np.where(white_mask)
if len(y_indices) > 0:
    min_y, max_y = y_indices.min(), y_indices.max()
    min_x, max_x = x_indices.min(), x_indices.max()
    print(f"Subtitle bounding box in cropped area: y=[{min_y}, {max_y}] (height: {max_y - min_y}px), x=[{min_x}, {max_x}] (width: {max_x - min_x}px)")
    # Sample font height per line
    line_slices = []
    # Count white pixels per row
    row_counts = white_mask.sum(axis=1)
    active_rows = np.where(row_counts > 10)[0]
    print(f"Active text row span: {len(active_rows)} rows active out of {arr.shape[0]}")

