#!/usr/bin/env python3
"""make_og.py — deterministic 1200x630 share card for Second Sips (Santa Barbara CA).
PIL draws the real headline (Georgia serif, tea-room register); geometry asserts
guarantee the headline fits its box and no text crosses the bottom margin; an ink-ratio
guard blocks an under-filled card. The shop publishes no phone — meta line is
address · email · domain only. Run: python3 make_og.py  -> public/og.png
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "public", "og.png")

W, H = 1200, 630
INK = (30, 42, 31)      # deep tea ink
INK2 = (43, 62, 46)
MATCHA = (60, 107, 69)
BRASS = (217, 180, 92)
CREAM = (247, 242, 229)
WHITE = (255, 253, 247)
SAGE = (227, 234, 214)

SERIF = ["/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
         "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
         "/System/Library/Fonts/Georgia Bold.ttf",
         "/System/Library/Fonts/Supplemental/Georgia.ttf",
         "/System/Library/Fonts/Helvetica.ttc"]
SANS = ["/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSDisplay.ttf",
        "/Library/Fonts/Arial.ttf"]


def load(paths, size):
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


STREET = "1230 State St, Suite C"
EMAIL = "hello@" + "seconds" + "ips.com"

img = Image.new("RGB", (W, H), INK)
# vertical ink->ink2 gradient
grad = Image.new("RGB", (W, H))
gd = ImageDraw.Draw(grad)
for y in range(H):
    t = y / (H - 1)
    c = tuple(round(INK[i] + (INK2[i] - INK[i]) * t) for i in range(3))
    gd.line([(0, y), (W, y)], fill=c)
img = grad
# matcha glow lower-left (whisked-foam halo)
glow = Image.new("RGB", (W, H), INK)
gld = ImageDraw.Draw(glow)
gld.ellipse((-360, 240, 420, 900), fill=MATCHA)
glow = glow.filter(ImageFilter.GaussianBlur(170))
img = Image.blend(img, glow, 0.42)
# sage halo top-right, faint
glow2 = Image.new("RGB", (W, H), INK)
gld2 = ImageDraw.Draw(glow2)
gld2.ellipse((860, -320, 1560, 320), fill=SAGE)
glow2 = glow2.filter(ImageFilter.GaussianBlur(190))
img = Image.blend(img, glow2, 0.18)

d = ImageDraw.Draw(img)

f_kick = load(SANS, 24)
f_h1 = load(SERIF, 104)
f_sub = load(SANS, 34)
f_meta = load(SANS, 25)
f_stamp1 = load(SERIF, 30)
f_stamp2 = load(SERIF, 44)

LM = 80
maxw = W - LM * 2
# stamp column reserved right of the headline; headline wraps inside the narrow column
TW = 800


def tw(txt, f):
    return d.textbbox((0, 0), txt, font=f)[2]


# kicker (kept short of the stamp column too)
kick = "SPECIALTY MATCHA · CURATED VINTAGE"
kick_w = tw(kick, f_kick)
assert kick_w <= TW, "kicker overflow"
d.text((LM, 82), kick, font=f_kick, fill=BRASS)

# headline auto-shrink, wraps to <=2 lines inside the text column
H1 = "MATCHA, POURED WITH INTENTION."
size = 104
while size > 40:
    f_try = load(SERIF, size)
    words = H1.split()
    lines = []
    cur = ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if tw(cand, f_try) <= TW:
            cur = cand
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    if len(lines) <= 2 and all(tw(l_, f_try) <= TW for l_ in lines):
        f_h1 = f_try
        break
    size -= 4
else:
    raise SystemExit("headline never fit")
assert len(lines) <= 2, "headline lines"
y = 128
for l_ in lines:
    d.text((LM, y), l_, font=f_h1, fill=WHITE)
    y += int(size * 1.12)
hy_end = y

# sub line
sub = "A matcha bar and a curated vintage rack, on State Street."
size_s = 34
while size_s > 20:
    f_try = load(SANS, size_s)
    if tw(sub, f_try) <= maxw:
        f_sub = f_try
        break
    size_s -= 2
else:
    raise SystemExit("sub never fit")
assert tw(sub, f_sub) <= maxw, "sub overflow"
d.text((LM, hy_end + 30), sub, font=f_sub, fill=CREAM)

# brass rule + meta
rule_y = hy_end + 30 + size_s + 28
d.rectangle((LM, rule_y, LM + 120, rule_y + 6), fill=BRASS)
meta = f"{STREET} · {EMAIL} · secondsips.com"
assert tw(meta, f_meta) <= maxw, "meta overflow"
d.text((LM, rule_y + 24), meta, font=f_meta, fill=(203, 210, 190))

# opening-day stamp: double ring, right side
cx, cy, rr = W - LM - 108, 170, 104
f_stamp1 = load(SERIF, 26)
f_stamp2 = load(SERIF, 40)
d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=BRASS, width=4)
d.ellipse((cx - rr + 10, cy - rr + 10, cx + rr - 10, cy + rr - 10), outline=BRASS, width=1)
t1 = "OPENING"
t2 = "DEC 1"
t3 = "2026"
tb = d.textbbox((0, 0), t1, font=f_stamp1)
d.text((cx - (tb[2] - tb[0]) / 2 - tb[0], cy - 64), t1, font=f_stamp1, fill=CREAM)
tb = d.textbbox((0, 0), t2, font=f_stamp2)
assert (tb[2] - tb[0]) / 2 <= 80, "stamp DEC1 too wide for inner ring"
d.text((cx - (tb[2] - tb[0]) / 2 - tb[0], cy - 24), t2, font=f_stamp2, fill=WHITE)
tb = d.textbbox((0, 0), t3, font=f_stamp2)
assert (tb[2] - tb[0]) / 2 <= 70, "stamp 2026 too wide for inner ring bottom"
d.text((cx - (tb[2] - tb[0]) / 2 - tb[0], cy + 22), t3, font=f_stamp2, fill=WHITE)

# bottom brass band
d.rectangle((0, H - 12, W, H), fill=BRASS)

# geometry asserts: stamp box (x>=908) vs headline text column (x<=LM+TW=880) never intersect;
# nothing below H-24 except the band
assert LM + TW + 20 <= cx - rr, "stamp/headline column collision"
assert rule_y + 24 + 32 <= H - 24, "meta crosses bottom margin"
assert hy_end <= H - 140, "headline too tall"
assert cy + rr < H - 60, "stamp crosses bottom"

# ink-ratio guard: block an under-filled card
small = img.convert("L").resize((240, 126))
ink = sum(1 for px in small.getdata() if px > 60)
ratio = ink / (240 * 126)
assert 0.12 < ratio < 0.97, f"ink ratio off: {ratio:.3f}"

img.save(OUT, "PNG")
print(f"OG OK {W}x630 ink_ratio={ratio:.3f} h1_size={size} -> {OUT}")
