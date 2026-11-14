from PIL import Image, ImageDraw, ImageFont
import os

os.makedirs('Output/cover pages', exist_ok=True)

# Load front reaction frame (t=9.0s) and full body walk frame (t=2.0s)
im9 = Image.open('projects/baseline-test-rev02/review/key_cuts/t9.00.jpg')
im2 = Image.open('projects/baseline-test-rev02/review/key_cuts/t2.00.jpg')

# We can create a 1080x1920 character showcase card
canvas = Image.new('RGB', (1080, 1920), color=(15, 23, 42))

# Top half: t9.00 cropped hero portrait
crop_hero = im9.crop((120, 200, 960, 1440)).resize((960, 1240), Image.Resampling.LANCZOS)
canvas.paste(crop_hero, (60, 220))

draw = ImageDraw.Draw(canvas)

# Header banner
draw.rectangle([(60, 60), (1020, 180)], fill=(30, 41, 59), outline=(255, 107, 0), width=4)
draw.text((540, 100), "AI.DUNIYA OFFICIAL CHARACTER SHEET", fill=(253, 224, 71), anchor="mm")
draw.text((540, 145), "PROTAGONIST: ALEX (STYLIZED BEVELED 3D)", fill=(255, 255, 255), anchor="mm")

# Bottom specification cards
draw.rectangle([(60, 1500), (1020, 1860)], fill=(30, 41, 59), outline=(71, 85, 105), width=3)

specs = [
    "• MODELING: Smooth beveled blocky 3D geometry with micro-rounded edges",
    "• OUTERWEAR: Vibrant safety orange hooded zip-jacket (#FF6B00) with zipper & cords",
    "• UNDERSHIRT: Inset charcoal black crewneck T-shirt (#18181B)",
    "• TROUSERS: Royal blue denim jeans (#2563EB) with stitched outseam highlights",
    "• FOOTWEAR: Chunky slate sneakers (#111827) with beveled white rubber soles (#FFFFFF)",
    "• WRISTWEAR: High-tech smartwatch with glowing cyan holographic balance HUD (#00F2FE)",
    "• FACIAL RIG: Articulated 3D eyes, tilting brows, balloon cheek-puff morph & scream cavity"
]

y_pos = 1535
for s in specs:
    draw.text((90, y_pos), s, fill=(241, 245, 249), anchor="lm")
    y_pos += 46

canvas.save('Output/cover pages/alex_character_reference_rev02.jpg', quality=95)
print("Saved Output/cover pages/alex_character_reference_rev02.jpg")

