# The wreck's one texture (2048 x 1024): hull unrolled (from the 737-800's own paint, lettering removed), wings, tail, nacelle, and a plain white corner.
import sys, numpy as np; from PIL import Image, ImageDraw, ImageFilter
W, OUT = sys.argv[1:3]; rng = np.random.default_rng(3); SS = 2
def n2(w, h, sx, sy, seed): r = np.random.default_rng(seed); a = Image.fromarray(np.uint8(r.random((max(2, int(h / sy)), max(2, int(w / sx)))) * 255)).resize((w, h), Image.BICUBIC); return np.asarray(a).astype(float) / 127.5 - 1
hull = np.asarray(Image.open(W + '/hulltex.png').convert('RGB')).astype(float).copy(); H, WW = 608, 2048
X = lambda z: (z + 19.71) / 39.42 * 2048; Y = lambda a: (a + np.pi) / (2 * np.pi) * 608
def patch(x0, y0, x1, y1, m=14): # paint over by blending the columns left and right
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1)); L, R = hull[y0:y1, x0 - m:x0].mean(1), hull[y0:y1, x1:x1 + m].mean(1); t = np.linspace(0, 1, x1 - x0)[None, :, None]; hull[y0:y1, x0:x1] = L[:, None] * (1 - t) + R[:, None] * t
patch(1345, 100, 1518, 130); patch(1345, 474, 1518, 503) # type name on both sides
patch(1008, 16, 1080, 100); patch(1008, 508, 1080, 590) # the wells of the main wheels
patch(854, 396, 934, 452, 3) # untidy patch around the right exits: paint it clean and outline the two hatches
def patchv(x0, y0, x1, y1, m=3): # the same with the rows above and below
    a, b = hull[y0 - m:y0, x0:x1].mean(0), hull[y1:y1 + m, x0:x1].mean(0); t = np.linspace(0, 1, y1 - y0)[:, None, None]; hull[y0:y1, x0:x1] = a[None] * (1 - t) + b[None] * t
for q in ((595, 138, 613, 154), (596, 449, 615, 465), (337, 0, 350, 108), (337, 496, 351, 608), (68, 114, 84, 134), (70, 465, 87, 485), (354, 123, 361, 157), (355, 447, 362, 480), (427, 123, 436, 157), (428, 447, 438, 480)): patch(*q, 4) # little signs and lines
for q in ((238, 120, 307, 137), (240, 464, 252, 484), (293, 466, 309, 484), (494, 566, 560, 584), (1624, 72, 1692, 106), (1624, 494, 1636, 518), (1678, 506, 1694, 532), (1350, 566, 1416, 584)): patchv(*q) # black bars at the doors
raw = np.asarray(Image.open(W + '/hulltex.png').convert('L')).astype(float); wins = []
for row in (176, 430): # the cabin windows are holes in the metal now: paint them smaller and crisp, for the far version only
    dark = raw[row - 14:row + 15].min(0) < 60; x = 330
    while x < 1530:
        if dark[x]:
            y = x
            while dark[y]: y += 1
            c = (x + y) / 2
            if 6 < y - x < 20 and not (X(-3.3) < c < X(-1.7)): col = raw[row - 30:row + 30, int(c)] < 90; wins.append((c, row - 30 + np.nonzero(col)[0].mean() + .5))
            x = y
        x += 1
for x, y in wins: patch(x - 10, y - 14, x + 11, y + 15, 3)
im = Image.fromarray(np.uint8(hull)); d = ImageDraw.Draw(im)
for x, y in wins: d.rounded_rectangle((x - 4, y - 6.5, x + 4, y + 6.5), 3, fill=(26, 31, 38))
for z0, z1 in ((-3.09, -2.64), (-2.35, -1.90)): d.rounded_rectangle((X(z0), 402, X(z1), 446), 5, outline=(150, 152, 154))
for z in (-2.865, -2.125): d.rounded_rectangle((X(z) - 6, 418, X(z) + 6, 435), 4, fill=(30, 36, 44))
band = np.asarray(im).astype(float); m = (band.max(2) < 62) & (np.indices((H, WW))[1] < 168) & (np.abs(np.indices((H, WW))[0] - 300) < 125); m = np.asarray(Image.fromarray(np.uint8(m * 255)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.6))).astype(float)[..., None] / 255; band = band * (1 - m) + np.array([184, 186, 188]) * m # window posts of the flight deck
hull = band; g = n2(WW, H, 60, 8, 1) * .5 + n2(WW, H, 14, 3, 2) * .5; belly = np.clip(np.abs(np.linspace(-1, 1, H)) * 1.6 - .75, 0, 1)[:, None]; hull = hull * (1 - .16 * (belly * (.55 + .45 * g))[..., None] * np.array([.8, .95, 1.15])); hull *= (.90 + .016 * n2(WW, H, 90, 60, 5) - .05 * np.clip(n2(WW, H, 120, 5, 6) + n2(WW, H, 9, 40, 7) * .5 - .3, 0, 1))[..., None]
im = Image.new('RGB', (2048, 1024), (255, 255, 255)); im.paste(Image.fromarray(np.uint8(np.clip(hull, 0, 255))), (0, 0))

# wing, top then bottom: span 1.45..16.95 left to right, chord front to back. 1200 x 128 each
def wing(top):
    w, h = 1200 * SS, 128 * SS; a = Image.new('RGB', (w, h), (176, 180, 183)); d = ImageDraw.Draw(a); sx = lambda x: (x - 1.45) / 15.5 * w; cy = lambda c: (.06 + .88 * c) * h; ln = (118, 121, 124); ds = ImageDraw.Draw
    d.rectangle((0, 0, w, cy(.075)), fill=(196, 198, 200)); d.line((0, cy(.075), w, cy(.075)), fill=ln, width=2)
    if top:
        for x in (4.0, 5.7, 7.9, 10.4, 13.2, 16.2): d.line((sx(x), 0, sx(x), cy(.11)), fill=ln, width=2)
        d.line((0, cy(.62), sx(12.6), cy(.62)), fill=ln, width=2); d.line((0, cy(.77), sx(12.6), cy(.77)), fill=(90, 92, 94), width=3)
        for i, x in enumerate(np.linspace(2.4, 12.4, 9)): d.line((sx(x), cy(.62), sx(x), cy(.77)), fill=ln, width=2)
        d.rectangle((sx(12.7), cy(.74), sx(16.3), h), outline=ln, width=2)
        d.line((sx(2.2), cy(.16), sx(15.6), cy(.16)), fill=(70, 70, 70), width=2); d.line((sx(2.2), cy(.58), sx(12.4), cy(.58)), fill=(70, 70, 70), width=2) # no step lines
    else:
        d.line((0, cy(.66), sx(12.6), cy(.66)), fill=ln, width=2); d.rectangle((sx(12.7), cy(.74), sx(16.3), h), outline=ln, width=2)
        for x in np.arange(2.6, 15.6, .62): d.ellipse((sx(x) - 13 * SS, cy(.36) - 5 * SS, sx(x) + 13 * SS, cy(.36) + 5 * SS), outline=(132, 135, 138), width=2)
    for x in np.arange(1.6, 16.9, .62): d.line((sx(x), cy(.12), sx(x), cy(.60)), fill=(168, 172, 175), width=1)
    for c in (.22, .34, .46): d.line((0, cy(c), w, cy(c)), fill=(168, 172, 175), width=1)
    p = np.asarray(a).astype(float); s = n2(w, h, 7, 60, 7) * .55 + n2(w, h, 26, 90, 8) * .45; fade = np.linspace(.2, 1, h)[:, None]; p *= (1 - .085 * np.clip(s + .3, 0, 1) * fade - .03 * n2(w, h, 160, 40, 9))[..., None]
    return Image.fromarray(np.uint8(np.clip(p, 0, 255))).resize((1200, 128), Image.LANCZOS)
im.paste(wing(True), (0, 612)); im.paste(wing(False), (0, 744))
# tailplane and fin: 420 x 128 each
def tail(fin):
    w, h = 420 * SS, 128 * SS; a = Image.new('RGB', (w, h), (226, 226, 226) if fin else (188, 191, 193)); d = ImageDraw.Draw(a); ln = (140, 142, 145); d.rectangle((0, 0, w, h * .07), fill=(205, 207, 208)); d.line((0, h * .07, w, h * .07), fill=ln, width=2); d.line((0, h * .70, w, h * .70), fill=(150, 152, 155), width=3)
    for x in np.linspace(.06, .97, 12): d.line((w * x, h * .08, w * x, h * .69), fill=(214, 214, 214) if fin else (178, 181, 184), width=1)
    for x in (.33, .66): d.line((w * x, h * .7, w * x, h), fill=ln, width=2)
    p = np.asarray(a).astype(float); p *= (1 - .05 * np.clip(n2(w, h, 8, 60, 17 + fin), 0, 1))[..., None]; return Image.fromarray(np.uint8(np.clip(p, 0, 255))).resize((420, 128), Image.LANCZOS)
im.paste(tail(True), (1212, 612)); im.paste(tail(False), (1212, 744))
# nacelle unrolled: 390 wide (front to back) x 260 (round)
w, h = 390 * SS, 260 * SS; a = Image.new('RGB', (w, h), (222, 223, 223)); d = ImageDraw.Draw(a); ln = (130, 132, 134); d.rectangle((0, 0, w * .07, h), fill=(190, 192, 194))
for x in (.07, .34, .66): d.line((w * x, 0, w * x, h), fill=ln, width=3)
for y in (.0, .5, .995): d.line((w * .34, h * y, w, h * y), fill=ln, width=3)
for y in (.25, .75):
    d.rounded_rectangle((w * .42, h * y - 22, w * .52, h * y + 22), 8, outline=ln, width=2); d.ellipse((w * .57, h * y - 14, w * .61, h * y + 14), outline=ln, width=2)
    for k in range(4): d.rectangle((w * .36, h * (y - .12) + k * 30, w * .385, h * (y - .12) + k * 30 + 5), fill=(170, 40, 36))
    d.line((w * .345, h * (y - .2), w * .345, h * (y + .2)), fill=(178, 44, 40), width=5)
p = np.asarray(a).astype(float); p *= (1 - .07 * np.clip(n2(w, h, 70, 6, 27), 0, 1) - .04 * n2(w, h, 12, 12, 28))[..., None]; im.paste(Image.fromarray(np.uint8(np.clip(p, 0, 255))).resize((390, 260), Image.LANCZOS), (1650, 612))
# doors of the nose gear, 330 x 110 each: outside white with its stencils, inside grey with a data plate
from PIL import ImageFont; font = lambda k: ImageFont.load_default(k * SS)
w, h = 330 * SS, 110 * SS; a = Image.new('RGB', (w, h), (216, 217, 216)); d = ImageDraw.Draw(a); red = (176, 38, 34); d.rectangle((5, 5, w - 6, h - 6), outline=(140, 142, 143), width=2)
for x in np.arange(18, w - 10, 15): [d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(158, 160, 161)) for y in (16, h - 17)]
for y in np.arange(18, h - 10, 15): [d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(158, 160, 161)) for x in (16, w // 2, w - 17)]
d.text((w * .56, h * .24), 'KEEP CLEAR', font=font(13), fill=red); d.text((w * .56, h * .42), 'DOOR CLOSES WITH FORCE', font=font(7), fill=red); d.line((w * .56, h * .22, w * .93, h * .22), fill=red, width=4); d.text((w * .56, h * .66), 'NO HAND HOLD', font=font(8), fill=(40, 42, 44)); d.rounded_rectangle((w * .30, h * .30, w * .43, h * .70), 8, outline=(120, 122, 124), width=3); [d.ellipse((x - 4, y - 4, x + 4, y + 4), outline=(110, 112, 114), width=2) for x in (w * .32, w * .41) for y in (h * .36, h * .64)]; d.text((w * .08, h * .40), '1L', font=font(24), fill=(52, 54, 56))
p = np.asarray(a).astype(float); p *= (1 - .10 * np.clip(n2(w, h, 80, 8, 31), 0, 1) - .06 * n2(w, h, 20, 14, 32) - .05 * np.linspace(0, 1, h)[:, None])[..., None]; im.paste(Image.fromarray(np.uint8(np.clip(p, 0, 255))).resize((330, 110), Image.LANCZOS), (0, 890))
a = Image.new('RGB', (w, h), (166, 170, 160)); d = ImageDraw.Draw(a)
for x in np.arange(12, w, 18): [d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(112, 116, 108)) for y in (14, h // 2, h - 15)]
d.rectangle((w * .62, h * .60, w * .72, h * .80), fill=(196, 197, 190), outline=(90, 92, 88)); [d.line((w * .63, h * (.65 + .04 * k), w * .705, h * (.65 + .04 * k)), fill=(70, 72, 70), width=2) for k in range(3)]; d.line((0, h * .30, w, h * .33), fill=(60, 58, 54), width=5); [d.rectangle((x, h * .27, x + 12, h * .36), fill=(120, 122, 118)) for x in np.arange(30, w, 130)]
p = np.asarray(a).astype(float); s_ = np.clip(n2(w, h, 60, 5, 33) + n2(w, h, 9, 40, 34) * .6, 0, 1); p *= (1 - .16 * s_)[..., None] * np.array([1, .98, .92]); im.paste(Image.fromarray(np.uint8(np.clip(p, 0, 255))).resize((330, 110), Image.LANCZOS), (334, 890))
im.save(W + '/atlas.png'); im.save(OUT, quality=80, method=6)
import os; print('texture KB', os.path.getsize(OUT) >> 10)
