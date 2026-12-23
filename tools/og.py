"""Image de partage (1200×630). Usage : python3 tools/og.py [en]  (depuis la racine du site)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys
EN = 'en' in sys.argv[1:]
F = os.path.join(os.environ.get('FONT_DIR', 'fonts'), 'PlusJakartaSans_%s.ttf')
W, H = 1200, 630
bg = Image.new('RGBA', (W, H), (244, 243, 248, 255))
for (x, y, r, c) in [(1000, 120, 380, (184, 245, 220)), (640, 700, 320, (221, 215, 255))]:
    l = Image.new('RGBA', (W, H), c + (0,))
    ImageDraw.Draw(l).ellipse((x - r, y - r, x + r, y + r), fill=c + (230,))
    bg = Image.alpha_composite(bg, l.filter(ImageFilter.GaussianBlur(110)))
d = ImageDraw.Draw(bg)
big = ImageFont.truetype(F % '800ExtraBold', 92)
d.text((72, 168), 'Can you' if EN else 'Tu peux', font=big, fill=(20, 19, 27))
d.text((72, 270), 'eat this?' if EN else 'manger ça ?', font=big, fill=(20, 19, 27))
d.text((74, 398), 'Gluten or lactose: just snap a photo.' if EN else 'Gluten ou lactose : une photo suffit.', font=ImageFont.truetype(F % '600SemiBold', 33), fill=(94, 93, 112))
ic = Image.open('public/app/icon.png').convert('RGBA').resize((72, 72))
m = Image.new('L', (72, 72), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 71, 71), 17, fill=255)
bg.paste(ic, (72, 66), m)
d.text((160, 76), 'Belli', font=ImageFont.truetype(F % '800ExtraBold', 40), fill=(20, 19, 27))
sh = Image.open('tools/og-en-screen.webp' if EN else 'public/app/scan-nems.webp').convert('RGB')
pw = 300; ph = int(pw * 1311 / 640); sh = sh.resize((pw, ph), Image.LANCZOS)
fr = Image.new('RGBA', (pw + 24, ph + 24), (0, 0, 0, 0))
ImageDraw.Draw(fr).rounded_rectangle((0, 0, pw + 23, ph + 23), 50, fill=(20, 19, 27, 255))
sm = Image.new('L', (pw, ph), 0); ImageDraw.Draw(sm).rounded_rectangle((0, 0, pw - 1, ph - 1), 40, fill=255)
fr.paste(sh, (12, 12), sm)
shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle((815, 100, 815 + pw + 24, 100 + ph + 24), 50, fill=(20, 19, 27, 60))
bg = Image.alpha_composite(bg, shadow.filter(ImageFilter.GaussianBlur(28)))
bg.alpha_composite(fr, (800, 70))
bg.convert('RGB').save('public/og-en.png' if EN else 'public/og.png', optimize=True)
