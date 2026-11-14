import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BASE_FRAME = ROOT / "projects" / "zero-dollar-city-p1" / "review" / "full" / "t30.50.jpg"
OUT_DIR = ROOT / "Output" / "cover pages"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "welcome_to_zero_dollar_city_part1_cover.png"

def make_thumbnail():
    print(f"Creating high-impact thumbnail from {BASE_FRAME}...")
    img = Image.open(BASE_FRAME).convert("RGBA")
    W, H = img.size # 1080 x 1920
    
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    
    # Top solid brand card masking the background pill
    draw.rounded_rectangle([W // 2 - 380, 45, W // 2 + 380, 135], radius=45, fill=(15, 23, 42, 255), outline=(0, 242, 254), width=4)
    
    # Bottom solid graphic hook card completely masking subtitle
    draw.rounded_rectangle([60, 1340, W - 60, 1720], radius=36, fill=(15, 23, 42, 250), outline=(255, 107, 0), width=5)
    
    # Fonts
    try:
        font_title = ImageFont.truetype("arialbd.ttf", 38)
        font_main = ImageFont.truetype("impact.ttf", 96)
        font_sub = ImageFont.truetype("impact.ttf", 90)
        font_tag = ImageFont.truetype("arialbd.ttf", 34)
    except:
        font_title = font_main = font_sub = font_tag = ImageFont.load_default()
        
    # Series title
    draw.text((W // 2, 90), "WELCOME TO ZERO DOLLAR CITY", fill=(0, 242, 254), font=font_title, anchor="mm")
    
    # Hook Text
    # Line 1: EVEN BREATHING
    y1 = 1425
    draw.text((W // 2, y1), "EVEN BREATHING", fill=(253, 224, 71), font=font_main, anchor="mm")
    
    # Line 2: COSTS MONEY?!
    y2 = 1535
    draw.text((W // 2, y2), "COSTS MONEY?!", fill=(239, 68, 68), font=font_sub, anchor="mm")
    
    # Bottom Episode Badge Pill
    draw.rounded_rectangle([W // 2 - 220, 1630, W // 2 + 220, 1695], radius=32, fill=(255, 107, 0, 255), outline=(255, 255, 255), width=3)
    draw.text((W // 2, 1662), "PART 1   •   FULL EPISODE", fill=(255, 255, 255), font=font_tag, anchor="mm")
    
    final_img = Image.alpha_composite(img, overlay).convert("RGB")
    final_img.save(OUT_PATH, "PNG", quality=95)
    print(f"[✓] Clean polished thumbnail saved to: {OUT_PATH}")

if __name__ == "__main__":
    make_thumbnail()
