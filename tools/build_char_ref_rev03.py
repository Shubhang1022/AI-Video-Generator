from PIL import Image, ImageDraw, ImageFont
import os

os.makedirs('Output/cover pages', exist_ok=True)

im9 = Image.open('projects/baseline-test-rev03/review/key_cuts/t9.00.jpg')
im2 = Image.open('projects/baseline-test-rev03/review/key_cuts/t2.00.jpg')

canvas = Image.new('RGB', (1080, 1920), color=(15, 23, 42))

# Top half: t9.00 cropped hero portrait
crop_hero = im9.crop((100, 180, 980, 1420)).resize((960, 1240), Image.Resampling.LANCZOS)
canvas.paste(crop_hero, (60, 220))

draw = ImageDraw.Draw(canvas)

# Header banner
draw.rectangle([(60, 60), (1020, 180)], fill=(30, 41, 59), outline=(255, 107, 0), width=4)
draw.text((540, 100), "AI.DUNIYA OFFICIAL CHARACTER SHEET — REVISION 03", fill=(253, 224, 71), anchor="mm")
draw.text((540, 145), "PROTAGONIST: ALEX (STYLIZED BEVELED 3D)", fill=(255, 255, 255), anchor="mm")

# Bottom specification cards
draw.rectangle([(60, 1500), (1020, 1860)], fill=(30, 41, 59), outline=(71, 85, 105), width=3)

specs = [
    "• MODELING: Refined beveled geometry with smooth neck cylinder & shoulder seams",
    "• HEAD & FACE: Recessed 3D cartoon eye sockets, irises & glints, articulated brow bars",
    "• FACIAL RIG: Deformable cheek balloon inflation (2.1x) + screaming mouth aperture",
    "• OUTERWEAR: Vibrant safety orange hooded zip-jacket (#FF6B00), 3D hood & zipper",
    "• TROUSERS: Royal blue denim jeans (#1D4ED8) with double orange stitched outseams",
    "• FOOTWEAR: Chunky slate sneakers (#0F172A) with thick white rubber cupsole (#FFFFFF)",
    "• WRISTWEAR: High-tech smartwatch with glowing cyan holographic balance HUD (#00F2FE)"
]

y_pos = 1535
for s in specs:
    draw.text((90, y_pos), s, fill=(241, 245, 249), anchor="lm")
    y_pos += 46

canvas.save('Output/cover pages/alex_character_reference_rev03.jpg', quality=95)
print("Saved Output/cover pages/alex_character_reference_rev03.jpg")

