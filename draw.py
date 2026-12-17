#!/usr/bin/env python3
"""Draw 'Proud of the Lopsided Loaf' — a tiny flour-dusted kitchen robot
proudly holding a hilariously lopsided sourdough overhead.

Bold flat illustration drawn entirely in code with PIL. Rendered at 4x
supersample (4096x4096) and downscaled with LANCZOS to 1024x1024 for
smooth edges. Deterministic: fixed seed, no external assets.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFilter

S = 4                      # supersample factor
W = 1024 * S
OUT = "entry.png"

INK = (35, 64, 74)         # deep teal-brown outline
CREAM = (255, 243, 220)
MINT = (168, 230, 207)
MINT_D = (110, 199, 168)
MINT_DD = (74, 160, 135)
TEAL = (127, 200, 188)
TEAL_L = (178, 226, 214)
FACE = (32, 54, 64)
PINK = (255, 138, 150)
PINK_D = (240, 100, 118)
GOLD = (238, 172, 84)
GOLD_L = (252, 205, 125)
GOLD_D = (196, 116, 44)
CRUST = (160, 84, 32)
WHITE = (255, 252, 246)
WOOD = (201, 123, 74)
WOOD_D = (165, 92, 50)


def P(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def smooth(pts, closed=True, samples=14):
    """Catmull-Rom through pts -> dense polygon points (1024-space)."""
    pts = list(pts)
    if closed:
        ext = [pts[-1]] + pts + [pts[0], pts[1]]
    else:
        ext = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def poly(d, pts, fill=None, outline=None, width=0):
    d.polygon([P(x, y) for x, y in pts], fill=fill)
    if outline and width:
        d.line([P(x, y) for x, y in pts] + [P(*pts[0])],
               fill=outline, width=width * S, joint="curve")


def line(d, pts, fill, width):
    d.line([P(x, y) for x, y in pts], fill=fill, width=width * S, joint="curve")
    for x, y in (pts[0], pts[-1]):          # round caps
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def ell(d, x0, y0, x1, y1, fill=None, outline=None, width=0):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=width * S if width else 1)


def vgrad(size, top, bottom):
    img = Image.new("RGB", (1, size))
    for y in range(size):
        t = y / max(size - 1, 1)
        img.putpixel((0, y), tuple(int(top[k] + (bottom[k] - top[k]) * t)
                                   for k in range(3)))
    return img.resize((size, size))


def clipped_gradient(mask_pts, top, bottom, bbox):
    """Vertical gradient clipped to a polygon; returns RGBA layer."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    grad = vgrad(W, top, bottom).convert("RGBA")
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon([P(x, y) for x, y in mask_pts], fill=255)
    layer.paste(grad, (0, 0), mask)
    return layer


def soft_blob(cx, cy, rx, ry, color, alpha, blur=26):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
                                  fill=color + (alpha,))
    return layer.filter(ImageFilter.GaussianBlur(blur * S // 2))


def heart_pts(cx, cy, size):
    pts = []
    for i in range(60):
        t = 2 * math.pi * i / 60
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 16, cy - y * size / 16))
    return pts


def main():
    rng = random.Random(20261217)
    img = vgrad(W, (255, 246, 226), (255, 224, 178)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # ---- backdrop: one big teal kitchen arch --------------------------
    arch = smooth([(150, 880), (150, 360), (240, 170), (512, 92),
                   (784, 170), (874, 360), (874, 880)], closed=False)
    arch_fill = arch + [(874, 880), (150, 880)]
    img.alpha_composite(clipped_gradient(arch_fill, TEAL_L, TEAL, None))
    d = ImageDraw.Draw(img, "RGBA")
    line(d, arch, (94, 168, 154), 10)
    # a few tile dots on the arch wall (quiet texture, not clutter)
    for gx in range(220, 850, 105):
        for gy in range(300, 800, 105):
            if 330 < gx < 700 and gy > 380:
                continue
            ell(d, gx - 5, gy - 5, gx + 5, gy + 5, fill=(255, 255, 255, 70))

    # ---- counter ------------------------------------------------------
    d.rectangle(box(0, 848, 1024, 1024), fill=WOOD)
    d.rectangle(box(0, 848, 1024, 878), fill=(222, 152, 96))
    d.rectangle(box(0, 876, 1024, 884), fill=WOOD_D)
    for gx in (120, 360, 640, 880):        # plank seams
        line(d, [(gx, 890), (gx - 26, 1024)], (150, 82, 44, 120), 5)

    # contact shadow under robot
    img.alpha_composite(soft_blob(512, 892, 265, 42, (90, 45, 20), 110))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- flour sack at the feet (left) --------------------------------
    sack = smooth([(104, 884), (104, 800), (134, 752), (196, 740),
                   (254, 756), (272, 806), (268, 884)])
    poly(d, sack, fill=(250, 238, 214), outline=INK, width=6)
    fold = smooth([(140, 752), (196, 738), (248, 754), (240, 786),
                   (196, 776), (150, 788)])
    poly(d, fold, fill=(240, 222, 188), outline=INK, width=5)
    ell(d, 158, 726, 238, 762, fill=WHITE, outline=INK, width=5)  # flour mound
    # little wheat sprig printed on the sack (no text)
    line(d, [(196, 862), (196, 800)], GOLD_D, 6)
    for i, dy in enumerate(range(806, 856, 13)):
        line(d, [(196, dy), (176, dy - 14)], GOLD_D, 6)
        line(d, [(196, dy), (216, dy - 14)], GOLD_D, 6)
    # spilled flour puddle by the sack
    ell(d, 96, 872, 300, 904, fill=(255, 252, 244, 200))

    # ---- arms raised overhead (behind loaf, in front of arch) ---------
    # left arm reaches up to the big ballooned side, right arm stretches
    # far out to prop up the drooping side — the effort is the joke.
    def tube(pts, w_out, w_in):
        curve = smooth(pts, closed=False, samples=24)
        for w, col in ((w_out, INK), (w_in, MINT)):
            left, right = [], []
            for i, (x, y) in enumerate(curve):
                x0, y0 = curve[max(i - 1, 0)]
                x1, y1 = curve[min(i + 1, len(curve) - 1)]
                dx, dy = x1 - x0, y1 - y0
                n = math.hypot(dx, dy) or 1
                left.append((x - dy / n * w / 2, y + dx / n * w / 2))
                right.append((x + dy / n * w / 2, y - dx / n * w / 2))
            poly(d, left + right[::-1], fill=col)
            for x, y in (curve[0], curve[-1]):
                ell(d, x - w / 2, y - w / 2, x + w / 2, y + w / 2, fill=col)
    tube([(368, 640), (292, 520), (262, 408), (300, 330)], 66, 50)
    tube([(656, 640), (752, 552), (800, 500), (806, 478)], 66, 50)

    # ---- robot body: one round mint egg -------------------------------
    body = smooth([(512, 428), (648, 452), (716, 566), (706, 716),
                   (620, 836), (512, 862), (404, 836), (318, 716),
                   (308, 566), (376, 452)])
    img.alpha_composite(clipped_gradient(body, (196, 242, 222), MINT_D, None))
    d = ImageDraw.Draw(img, "RGBA")
    poly(d, body, outline=INK, width=8)
    # cream belly panel
    belly = smooth([(512, 660), (612, 684), (636, 762), (580, 838),
                    (512, 850), (444, 838), (388, 762), (412, 684)])
    poly(d, belly, fill=(255, 248, 230), outline=(120, 190, 165), width=5)
    # belly button light + tiny heart light (earnest little details)
    ell(d, 496, 742, 528, 774, fill=PINK, outline=INK, width=4)
    poly(d, heart_pts(512, 706, 17), fill=PINK_D)
    # side ear caps / antenna knobs
    for cx in (312, 712):
        ell(d, cx - 30, 560, cx + 30, 640, fill=MINT_DD, outline=INK, width=6)
        ell(d, cx - 13, 584, cx + 13, 616, fill=PINK, outline=INK, width=4)

    # feet: two stubby shoes planted wide with effort
    for cx, tilt in ((408, -8), (616, 8)):
        shoe = smooth([(cx - 74, 884), (cx - 78, 838), (cx - 30, 818),
                       (cx + 44, 822), (cx + 78, 848), (cx + 76, 884)])
        poly(d, shoe, fill=(58, 96, 110), outline=INK, width=7)
        line(d, [(cx - 70, 866), (cx + 72, 866)], (255, 214, 150), 9)

    # ---- face screen ---------------------------------------------------
    face = smooth([(512, 474), (616, 490), (650, 560), (626, 640),
                   (512, 668), (398, 640), (374, 560), (408, 490)])
    img.alpha_composite(clipped_gradient(face, (64, 102, 114), (40, 68, 80), None))
    d = ImageDraw.Draw(img, "RGBA")
    poly(d, face, outline=INK, width=7)
    # glossy screen sheen

    # huge glossy eyes looking UP at the loaf in pride
    for cx in (448, 576):
        ell(d, cx - 47, 500, cx + 47, 606, fill=WHITE, outline=INK, width=6)
        ell(d, cx - 27, 496, cx + 27, 560, fill=(24, 38, 48))   # iris high
        ell(d, cx - 15, 500, cx + 9, 530, fill=WHITE)           # big sparkle
        ell(d, cx + 8, 532, cx + 22, 548, fill=(190, 230, 255))  # small sparkle
    # raised proud brows
    line(d, smooth([(408, 486), (448, 468), (488, 484)], closed=False), INK, 11)
    line(d, smooth([(536, 484), (576, 468), (616, 486)], closed=False), INK, 11)
    # small open 'ooh' smile of pride
    mouth = smooth([(484, 618), (512, 610), (540, 618), (534, 648),
                    (512, 660), (490, 648)])
    poly(d, mouth, fill=(120, 44, 52), outline=INK, width=5)
    ell(d, 496, 636, 528, 656, fill=PINK)
    # rosy cheek lights
    for cx in (396, 628):
        img.alpha_composite(soft_blob(cx, 614, 34, 24, PINK, 200, blur=16))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- tilted chef hat, slipping off one side -----------------------
    hat_layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat_layer)
    for (cx, cy, r) in ((372, 404, 56), (432, 378, 66), (492, 402, 54)):
        ell(hd, cx - r, cy - r, cx + r, cy + r, fill=WHITE, outline=INK, width=7)
    band = smooth([(330, 448), (432, 428), (536, 446), (530, 492),
                   (432, 476), (338, 494)])
    poly(hd, band, fill=(255, 248, 232), outline=INK, width=7)
    line(hd, [(352, 470), (514, 452)], (226, 210, 182), 6)
    hat_layer = hat_layer.rotate(20, resample=Image.BICUBIC,
                                 center=P(372, 470))
    img.alpha_composite(hat_layer)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- THE LOAF: ballooned left, drooping sad right ------------------
    loaf = smooth([
        (176, 348), (126, 272), (150, 176), (252, 104), (396, 76),
        (522, 100), (606, 158), (652, 232), (706, 306), (790, 372),
        (858, 420), (878, 472), (830, 508), (748, 482), (662, 428),
        (560, 386), (452, 364), (330, 356), (232, 356)])
    # warm glow behind the loaf
    img.alpha_composite(soft_blob(500, 250, 420, 190, (255, 196, 110), 90, blur=40))
    img.alpha_composite(clipped_gradient(loaf, GOLD_L, GOLD_D, None))
    d = ImageDraw.Draw(img, "RGBA")
    poly(d, loaf, outline=CRUST, width=9)
    # crust shading: darker belly band along the bottom
    belly_band = smooth([(200, 330), (370, 350), (560, 380), (714, 442),
                         (842, 492), (850, 462), (740, 440), (600, 378),
                         (420, 344), (266, 328)])
    poly(d, belly_band, fill=(196, 116, 44, 110))
    # glossy highlight sweeping over the big dome
    hl = smooth([(216, 222), (300, 130), (446, 104), (402, 166),
                 (282, 224), (224, 262)])
    poly(d, hl, fill=(255, 240, 205, 120))
    # score marks: three proud slashes on the balloon, one sad slit on droop
    for (x, y, ln, ang) in ((292, 200, 96, -34), (414, 160, 104, -27),
                            (530, 182, 88, -19)):
        dx, dy = math.cos(math.radians(ang)) * ln / 2, \
            math.sin(math.radians(ang)) * ln / 2
        slash = smooth([(x - dx, y - dy + 14), (x, y - 16), (x + dx, y + dy + 10),
                        (x, y + 20)])
        poly(d, slash, fill=(255, 236, 196), outline=(196, 116, 44), width=4)
    sad = smooth([(730, 396), (788, 436), (826, 472), (778, 452), (734, 422)])
    poly(d, sad, fill=(255, 232, 188), outline=(196, 116, 44), width=4)
    crease = smooth([(656, 262), (682, 330), (706, 392)], closed=False)
    line(d, crease, (170, 92, 36, 110), 6)
    # a flour dusting still sitting on the crust
    for _ in range(26):
        x = rng.uniform(190, 640)
        y = rng.uniform(105, 250) + (x - 190) * 0.10
        r = rng.uniform(2, 5.5)
        ell(d, x - r, y - r, x + r, y + r, fill=(255, 250, 238, 120))

    # ---- hands gripping the loaf from underneath ----------------------
    for (cx, cy) in ((302, 356), (806, 486)):
        ell(d, cx - 44, cy - 36, cx + 44, cy + 40, fill=MINT,
            outline=INK, width=7)
        for fx in (-26, 0, 26):      # stubby fingers curled over the crust
            ell(d, cx + fx - 13, cy - 44, cx + fx + 13, cy - 12,
                fill=MINT, outline=INK, width=5)

    # ---- flour all over the robot (unmistakable) -----------------------
    def flour_patch(cx, cy, r, n=26):
        for _ in range(n):
            a = rng.uniform(0, 2 * math.pi)
            rr = r * math.sqrt(rng.uniform(0, 1))
            x, y = cx + rr * math.cos(a), cy + rr * 0.72 * math.sin(a)
            s = rng.uniform(2.5, 7.5)
            ell(d, x - s, y - s, x + s, y + s, fill=(255, 253, 247, 235))
    flour_patch(512, 440, 110, 30)     # crown of the head (above face)
    flour_patch(372, 612, 40, 16)      # left cheek edge
    flour_patch(654, 608, 40, 16)      # right cheek edge
    flour_patch(344, 676, 58, 22)      # left shoulder
    flour_patch(684, 672, 58, 22)      # right shoulder
    flour_patch(512, 812, 88, 20)      # belly front
    flour_patch(408, 858, 56, 16)      # left shoe
    flour_patch(616, 858, 56, 16)      # right shoe
    flour_patch(300, 336, 38, 12)      # left hand
    # drifting flour motes in the air around the robot
    for _ in range(38):
        x = rng.uniform(150, 880)
        y = rng.uniform(360, 830)
        if 340 < x < 690 and 450 < y < 850:
            continue
        r = rng.uniform(2.5, 6)
        ell(d, x - r, y - r, x + r, y + r, fill=(255, 253, 247, 170))
    # dust puffs kicked up at the feet
    for (cx, cy, r) in ((300, 876, 44), (724, 876, 48), (512, 892, 60)):
        img.alpha_composite(soft_blob(cx, cy, r, r * 0.45,
                                      (255, 252, 244), 170, blur=18))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- steam curling into a tiny heart -------------------------------
    for (x0, y0, sway) in ((300, 92, -16), (452, 72, 14), (596, 118, -12)):
        pts = [(x0 + sway * math.sin(t * 3.0), y0 - t * 44)
               for t in [i / 24 for i in range(25)]]
        line(d, pts, (255, 255, 255, 185), 9)
    poly(d, heart_pts(512, 46, 26), fill=PINK, outline=PINK_D, width=4)
    ell(d, 494, 30, 508, 44, fill=(255, 255, 255, 190))

    # gentle vignette to seat the scene
    vig = Image.new("L", (W, W), 0)
    ImageDraw.Draw(vig).ellipse(box(-260, -260, 1284, 1284), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(90 * S // 2))
    dark = Image.new("RGBA", (W, W), (120, 70, 30, 255))
    img = Image.composite(img, Image.blend(img, dark, 0.16), vig)

    final = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    final.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} {final.size}")


if __name__ == "__main__":
    main()
