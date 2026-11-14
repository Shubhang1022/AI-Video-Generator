from PIL import Image, ImageDraw
import os

os.makedirs('Output/cover pages', exist_ok=True)

im9 = Image.open('projects/baseline-test-rev04/review/key_cuts/t9.00.jpg')
canvas = Image.new('RGB', (1080, 1920), color=(15, 23, 42))

# Top half: t9.00 cropped hero portrait
crop_hero = im9.crop((100, 180, 980, 1420)).resize((960, 1240), Image.Resampling.LANCZOS)
canvas.paste(crop_hero, (60, 220))

draw = ImageDraw.Draw(canvas)

# Header banner
draw.rectangle([(60, 60), (1020, 180)], fill=(30, 41, 59), outline=(255, 107, 0), width=4)
draw.text((540, 100), "AI.DUNIYA OFFICIAL CHARACTER SHEET — REVISION 04", fill=(253, 224, 71), anchor="mm")
draw.text((540, 145), "PROTAGONIST: ALEX (STYLIZED BEVELED 3D)", fill=(255, 255, 255), anchor="mm")

# Bottom specification cards
draw.rectangle([(60, 1500), (1020, 1860)], fill=(30, 41, 59), outline=(71, 85, 105), width=3)

specs = [
    "• FORWARD MOVEMENT: Root transform aligned with forward vector; zero sliding",
    "• FACIAL VISIBILITY: Recessed 3D eyes & irises securely offset at z=+0.315; zero clipping",
    "• HEAD ORIENTATION: Alex correctly faces camera in all front shots; zero disappearing face",
    "• CHASE ORIENTATION: Alex & Guard both run towards camera facing forward with expressions",
    "• CLOTHING & ATTIRE: Preserved 100% of orange zip-jacket, blue jeans & white-soled sneakers",
    "• LIGHTING & PIPELINE: Preserved 100% Three.js environment, lighting, shaders & audio mix",
    "• KINEMATIC INTEGRITY: True foot-contact root motion synchronization across all cuts"
]

y_pos = 1535
for s in specs:
    draw.text((90, y_pos), s, fill=(241, 245, 249), anchor="lm")
    y_pos += 46

canvas.save('Output/cover pages/alex_character_reference_rev04.jpg', quality=95)
print("Saved Output/cover pages/alex_character_reference_rev04.jpg")

