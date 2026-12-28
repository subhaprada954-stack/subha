"""Generate crisp, supersampled (1200->600) sunlit botanical & pictorial PNG assets
for Cotton Sahayak so the entire app works offline with clear, unmistakable visuals.

Replace any PNG in frontend/public/images/ with real field photographs anytime
using the same filename.
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "frontend" / "public" / "images"
OUT.mkdir(parents=True, exist_ok=True)

S = 1200  # supersample size
FINAL = 600


def new_canvas(top_rgb: tuple[int, int, int], bot_rgb: tuple[int, int, int]) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGBA", (S, S))
    draw = ImageDraw.Draw(img)
    for y in range(S):
        t = y / (S - 1)
        r = int(top_rgb[0] * (1 - t) + bot_rgb[0] * t)
        g = int(top_rgb[1] * (1 - t) + bot_rgb[1] * t)
        b = int(top_rgb[2] * (1 - t) + bot_rgb[2] * t)
        draw.line([(0, y), (S, y)], fill=(r, g, b, 255))
    return img, draw


def save(img: Image.Image, name: str) -> None:
    out = img.convert("RGB").resize((FINAL, FINAL), Image.Resampling.LANCZOS)
    out.save(OUT / f"{name}.png", format="PNG", optimize=True)


def draw_cotton_leaf(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    scale: float = 1.0,
    fill=(46, 139, 55, 255),
    edge=(26, 88, 34, 255),
    vein=(168, 224, 145, 255),
    curl: bool = False,
) -> None:
    # 5-lobed cotton leaf polygon
    pts_raw = [
        (0, -340), (70, -180), (220, -230), (195, -60),
        (340, -10), (200, 120), (245, 260), (65, 210),
        (0, 290), (-65, 210), (-245, 260), (-200, 120),
        (-340, -10), (-195, -60), (-220, -230), (-70, -180),
    ]
    pts = []
    for x, y in pts_raw:
        if curl:
            x = int(x * 0.72 + (30 if y > 0 else -10))
            y = int(y * 0.85 + abs(x) * 0.14)
        pts.append((cx + int(x * scale), cy + int(y * scale)))

    # Soft drop shadow
    sh = [(x + 18, y + 26) for x, y in pts]
    draw.polygon(sh, fill=(0, 0, 0, 55))
    draw.polygon(pts, fill=fill, outline=edge)
    draw.line(pts + [pts[0]], fill=edge, width=int(12 * scale), joint="curve")

    # Petiole / stem
    draw.line([(cx, cy + int(220 * scale)), (cx - int(18 * scale), cy + int(430 * scale))], fill=(72, 110, 42, 255), width=int(24 * scale))

    # Main veins
    vw = max(6, int((16 if curl else 11) * scale))
    for ex, ey in [(0, -290), (190, -180), (-190, -180), (280, -5), (-280, -5), (190, 200), (-190, 200)]:
        if curl:
            ex = int(ex * 0.68)
            ey = int(ey * 0.82)
        draw.line([(cx, cy + int(170 * scale)), (cx + int(ex * scale), cy + int(ey * scale))], fill=vein, width=vw)


def draw_soil_line(draw: ImageDraw.ImageDraw, y_level: int, wet: bool = False) -> None:
    color = (62, 42, 26, 255) if not wet else (38, 28, 22, 255)
    draw.rectangle([(0, y_level), (S, S)], fill=color)
    for i in range(0, S, 48):
        draw.ellipse([(i - 20, y_level - 18), (i + 56, y_level + 36)], fill=color)
    if wet:
        draw.ellipse([(140, y_level + 24), (560, y_level + 92)], fill=(70, 145, 195, 190))
        draw.ellipse([(660, y_level + 42), (1080, y_level + 114)], fill=(70, 145, 195, 180))


def draw_boll(draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: float = 1.0, open_fluff: bool = True, dark: bool = False) -> None:
    # Green calyx sepals
    sep_col = (44, 96, 38, 255) if not dark else (76, 62, 34, 255)
    for ang in (-0.8, 0.0, 0.8, 1.5, -1.5):
        px = cx + int(math.sin(ang) * 260 * scale)
        py = cy + int(math.cos(ang) * 250 * scale)
        draw.polygon(
            [
                (cx - int(55 * scale), cy + int(140 * scale)),
                (px, py),
                (cx + int(55 * scale), cy + int(140 * scale)),
            ],
            fill=sep_col,
        )
    # Stem
    draw.line([(cx, cy + int(220 * scale)), (cx, cy + int(420 * scale))], fill=(72, 108, 40, 255), width=int(26 * scale))

    if open_fluff:
        fluff = (248, 249, 250, 255) if not dark else (150, 132, 112, 255)
        edge = (205, 210, 215, 255) if not dark else (86, 64, 48, 255)
        for ox, oy, r in [(-125, -45, 145), (125, -45, 145), (0, -145, 155), (-70, 75, 130), (70, 75, 130)]:
            x0 = cx + int((ox - r) * scale)
            y0 = cy + int((oy - r) * scale)
            x1 = cx + int((ox + r) * scale)
            y1 = cy + int((oy + r) * scale)
            draw.ellipse([(x0, y0), (x1, y1)], fill=fluff, outline=edge, width=int(8 * scale))
    else:
        body = (62, 128, 46, 255) if not dark else (92, 60, 40, 255)
        draw.ellipse(
            [
                (cx - int(220 * scale), cy - int(240 * scale)),
                (cx + int(220 * scale), cy + int(210 * scale)),
            ],
            fill=body,
            outline=(38, 80, 28, 255),
            width=int(12 * scale),
        )
        # boll suture lines
        draw.arc([(cx - int(170 * scale), cy - int(210 * scale)), (cx + int(170 * scale), cy + int(180 * scale))], 210, 330, fill=(38, 70, 28, 255), width=8)
        draw.line([(cx, cy - int(230 * scale)), (cx, cy + int(200 * scale))], fill=(38, 70, 28, 255), width=8)


def draw_badge(draw: ImageDraw.ImageDraw, kind: str) -> None:
    """Subtle top-right corner icon badge (bug for pest, shield/alert for safety)."""
    if kind == "pest":
        draw.ellipse([(980, 50), (1140, 210)], fill=(220, 38, 38, 255), outline=(255, 255, 255, 255), width=12)
        # Simple bug glyph
        draw.ellipse([(1032, 96), (1088, 168)], fill=(255, 255, 255, 255))
        draw.ellipse([(1042, 76), (1078, 108)], fill=(255, 255, 255, 255))
        for ly in (110, 132, 154):
            draw.line([(1012, ly), (1108, ly)], fill=(255, 255, 255, 255), width=9)


def generate_parts() -> None:
    # 1. Leaf
    img, d = new_canvas((212, 245, 218), (144, 210, 156))
    draw_cotton_leaf(d, 600, 580, 1.15)
    save(img, "part_leaf")

    # 2. Stem
    img, d = new_canvas((225, 245, 215), (176, 214, 158))
    d.polygon([(545, 1180), (575, 140), (635, 140), (675, 1180)], fill=(86, 128, 52, 255), outline=(48, 82, 28, 255))
    d.line([(610, 820), (340, 540)], fill=(86, 128, 52, 255), width=36)
    d.line([(620, 620), (880, 340)], fill=(86, 128, 52, 255), width=32)
    draw_cotton_leaf(d, 310, 510, 0.42)
    draw_cotton_leaf(d, 900, 320, 0.42)
    d.rectangle([(560, 140), (655, 1180)], outline=(48, 82, 28, 255), width=10)
    save(img, "part_stem")

    # 3. Root
    img, d = new_canvas((245, 234, 214), (206, 180, 146))
    draw_soil_line(d, 320)
    d.polygon([(550, 120), (650, 120), (630, 360), (570, 360)], fill=(76, 130, 50, 255))
    # Taproot + side roots
    d.line([(600, 330), (600, 990)], fill=(238, 218, 182, 255), width=42)
    for y0, dx, dy in [(420, -230, 130), (470, 250, 120), (580, -270, 180), (630, 240, 170), (740, -190, 170), (780, 170, 160), (860, -110, 130), (890, 120, 120)]:
        d.line([(600, y0), (600 + dx, y0 + dy)], fill=(232, 208, 168, 255), width=20)
        d.line([(600 + dx // 2, y0 + dy // 2), (600 + dx, y0 + dy + 65)], fill=(224, 198, 155, 255), width=11)
    save(img, "part_root")

    # 4. Boll
    img, d = new_canvas((214, 242, 252), (168, 218, 178))
    draw_boll(d, 600, 560, 1.25, open_fluff=True)
    save(img, "part_boll")

    # 5. Seed
    img, d = new_canvas((245, 232, 206), (218, 192, 148))
    d.ellipse([(140, 260), (1060, 960)], fill=(190, 146, 98, 255), outline=(128, 90, 52, 255), width=18)
    seeds = [
        (430, 520, 18), (600, 480, -12), (760, 520, 25),
        (360, 680, -22), (520, 660, 10), (680, 670, -16), (830, 690, 20),
        (480, 810, 8), (660, 820, -14),
    ]
    for sx, sy, ang in seeds:
        d.ellipse([(sx - 78, sy - 54), (sx + 78, sy + 54)], fill=(242, 236, 224, 255), outline=(168, 154, 134, 255), width=10)
        d.ellipse([(sx - 42, sy - 26), (sx + 42, sy + 26)], fill=(120, 92, 66, 255))
    save(img, "part_seed")

    # 6. Seedling
    img, d = new_canvas((214, 242, 255), (186, 228, 180))
    draw_soil_line(d, 740)
    d.line([(600, 760), (600, 430)], fill=(64, 156, 56, 255), width=32)
    # Two bright cotyledon leaves
    d.ellipse([(330, 320), (610, 500)], fill=(78, 184, 62, 255), outline=(36, 108, 32, 255), width=12)
    d.ellipse([(590, 320), (870, 500)], fill=(78, 184, 62, 255), outline=(36, 108, 32, 255), width=12)
    d.ellipse([(520, 230), (680, 400)], fill=(104, 206, 80, 255), outline=(42, 120, 34, 255), width=10)
    save(img, "part_seedling")


def generate_diseases_and_pests() -> None:
    # Seed rot / damping-off
    img, d = new_canvas((240, 228, 208), (195, 178, 156))
    draw_soil_line(d, 680, wet=True)
    d.line([(600, 690), (420, 530)], fill=(116, 86, 50, 255), width=28)
    d.ellipse([(390, 650), (620, 720)], fill=(54, 34, 22, 255))
    d.ellipse([(270, 430), (460, 540)], fill=(142, 146, 68, 255), outline=(74, 72, 34, 255), width=10)
    d.ellipse([(730, 760), (920, 865)], fill=(66, 46, 32, 255), outline=(140, 128, 110, 255), width=12)
    save(img, "dis_seed_rot")

    # Seedling blight
    img, d = new_canvas((246, 238, 212), (212, 222, 184))
    draw_soil_line(d, 760)
    d.line([(600, 770), (600, 430)], fill=(96, 146, 60, 255), width=32)
    d.ellipse([(568, 560), (632, 685)], fill=(102, 56, 30, 255))
    d.ellipse([(320, 320), (605, 500)], fill=(112, 156, 58, 255), outline=(58, 88, 28, 255), width=12)
    d.ellipse([(410, 370), (495, 445)], fill=(116, 64, 34, 255))
    d.ellipse([(595, 320), (880, 500)], fill=(122, 160, 60, 255), outline=(58, 88, 28, 255), width=12)
    d.ellipse([(695, 385), (785, 455)], fill=(108, 60, 32, 255))
    save(img, "dis_seedling_blight")

    # Bacterial blight (angular dark spots)
    img, d = new_canvas((235, 245, 220), (190, 222, 174))
    draw_cotton_leaf(d, 600, 580, 1.15)
    spots = [
        [(460, 470), (540, 445), (565, 520), (490, 545)],
        [(650, 510), (745, 495), (755, 580), (665, 595)],
        [(520, 610), (610, 590), (620, 675), (535, 695)],
        [(390, 600), (455, 585), (470, 650), (400, 670)],
        [(685, 650), (760, 640), (765, 705), (695, 715)],
        [(575, 340), (635, 325), (645, 395), (585, 405)],
    ]
    for poly in spots:
        d.polygon(poly, fill=(44, 34, 28, 240), outline=(145, 118, 52, 255))
    save(img, "dis_bacterial_blight")

    # Alternaria leaf spot (concentric rings)
    img, d = new_canvas((242, 246, 214), (196, 214, 158))
    draw_cotton_leaf(d, 600, 580, 1.15, fill=(68, 146, 56, 255))
    for cx, cy, r in [(475, 495, 76), (710, 540, 82), (565, 665, 68), (640, 395, 56), (430, 660, 48)]:
        d.ellipse([(cx - r, cy - r), (cx + r, cy + r)], fill=(198, 168, 62, 255))
        r2 = int(r * 0.78)
        d.ellipse([(cx - r2, cy - r2), (cx + r2, cy + r2)], fill=(116, 66, 36, 255))
        r3 = int(r * 0.5)
        d.ellipse([(cx - r3, cy - r3), (cx + r3, cy + r3)], fill=(166, 108, 62, 255))
        r4 = int(r * 0.25)
        d.ellipse([(cx - r4, cy - r4), (cx + r4, cy + r4)], fill=(86, 48, 26, 255))
    save(img, "dis_alternaria")

    # Grey mildew (white powdery underside)
    img, d = new_canvas((228, 238, 228), (182, 208, 186))
    draw_cotton_leaf(d, 600, 580, 1.15, fill=(92, 158, 92, 255))
    for cx, cy, r in [(490, 490, 88), (690, 520, 96), (570, 670, 92), (430, 640, 64), (725, 680, 72), (610, 360, 66)]:
        for k in range(3):
            ox = cx + (k - 1) * 20
            oy = cy + (1 if k == 1 else -1) * 14
            rr = int(r * (0.9 - k * 0.14))
            d.ellipse([(ox - rr, oy - rr), (ox + rr, oy + rr)], fill=(242, 246, 244, 185))
    save(img, "dis_grey_mildew")

    # Cotton leaf curl virus
    img, d = new_canvas((250, 236, 214), (222, 198, 162))
    draw_cotton_leaf(d, 600, 580, 1.12, fill=(102, 160, 52, 255), vein=(222, 238, 128, 255), curl=True)
    save(img, "dis_leaf_curl")

    # Fusarium wilt (split stem brown streak)
    img, d = new_canvas((246, 232, 210), (218, 190, 152))
    # Outer green split halves
    d.rounded_rectangle([(390, 160), (810, 1060)], radius=90, fill=(92, 134, 52, 255), outline=(50, 78, 28, 255), width=16)
    d.rounded_rectangle([(460, 200), (740, 1020)], radius=55, fill=(238, 224, 182, 255))
    # Dark brown vascular streaks inside
    for x in (520, 565, 635, 680):
        d.line([(x, 220), (x, 1000)], fill=(106, 54, 24, 255), width=26)
    # Yellow drooping leaf accents
    d.ellipse([(150, 320), (410, 480)], fill=(214, 186, 58, 255), outline=(126, 102, 28, 255), width=12)
    d.ellipse([(790, 420), (1050, 580)], fill=(214, 186, 58, 255), outline=(126, 102, 28, 255), width=12)
    save(img, "dis_fusarium_wilt")

    # Root rot
    img, d = new_canvas((244, 228, 214), (206, 174, 150))
    draw_soil_line(d, 340)
    d.polygon([(550, 110), (650, 110), (632, 360), (568, 360)], fill=(120, 102, 54, 255))
    d.line([(600, 330), (600, 990)], fill=(58, 36, 26, 255), width=48)
    for y0, dx, dy in [(430, -240, 150), (490, 250, 140), (610, -240, 180), (660, 220, 170), (790, -160, 150), (830, 150, 140)]:
        d.line([(600, y0), (600 + dx, y0 + dy)], fill=(48, 30, 22, 255), width=24)
    # Peeling bark strips
    d.line([(565, 450), (485, 620)], fill=(138, 106, 78, 255), width=14)
    d.line([(635, 500), (710, 660)], fill=(138, 106, 78, 255), width=14)
    save(img, "dis_root_rot")

    # Boll rot
    img, d = new_canvas((236, 232, 222), (186, 182, 168))
    draw_boll(d, 600, 560, 1.25, open_fluff=True, dark=True)
    for cx, cy, r in [(540, 480, 74), (675, 560, 82), (560, 635, 62)]:
        d.ellipse([(cx - r, cy - r), (cx + r, cy + r)], fill=(52, 40, 34, 200))
    save(img, "dis_boll_rot")

    # PEST 1: Pink Bollworm
    img, d = new_canvas((254, 232, 228), (236, 198, 190))
    draw_boll(d, 600, 560, 1.2, open_fluff=True)
    # Pink segmented caterpillar curving across boll
    for i in range(9):
        t = i / 8
        bx = int(420 + t * 380)
        by = int(600 - math.sin(t * math.pi) * 140)
        r = 38 if i not in (0, 8) else 32
        d.ellipse([(bx - r, by - r), (bx + r, by + r)], fill=(238, 102, 138, 255), outline=(146, 36, 68, 255), width=8)
    d.ellipse([(780, 580), (824, 624)], fill=(78, 32, 32, 255))
    draw_badge(d, "pest")
    save(img, "pest_pink_bollworm")

    # PEST 2: Whitefly
    img, d = new_canvas((224, 240, 226), (176, 212, 184))
    draw_cotton_leaf(d, 600, 580, 1.15)
    flies = [(480, 470), (610, 420), (720, 510), (540, 590), (690, 650), (430, 640), (620, 720), (760, 390), (500, 370), (650, 560)]
    for fx, fy in flies:
        d.polygon([(fx, fy), (fx - 40, fy - 24), (fx - 12, fy + 26)], fill=(255, 255, 255, 250), outline=(160, 175, 170, 255))
        d.polygon([(fx, fy), (fx + 40, fy - 24), (fx + 12, fy + 26)], fill=(255, 255, 255, 250), outline=(160, 175, 170, 255))
        d.ellipse([(fx - 9, fy - 12), (fx + 9, fy + 16)], fill=(242, 218, 118, 255))
    draw_badge(d, "pest")
    save(img, "pest_whitefly")

    # PEST 3: Aphids & Jassids
    img, d = new_canvas((246, 244, 212), (212, 218, 152))
    draw_cotton_leaf(d, 600, 580, 1.15, fill=(76, 156, 54, 255), edge=(186, 146, 36, 255))
    bugs = [(450, 500), (495, 535), (535, 480), (675, 520), (720, 565), (650, 590), (540, 665), (595, 700), (645, 655)]
    for bx, by in bugs:
        d.ellipse([(bx - 22, by - 16), (bx + 22, by + 16)], fill=(38, 62, 34, 255), outline=(180, 224, 96, 255), width=5)
        d.line([(bx - 28, by), (bx + 28, by)], fill=(38, 62, 34, 255), width=5)
    # Yellowing hopper-burn edge accents
    for ax, ay in [(260, 560), (930, 560), (400, 350), (800, 350)]:
        d.ellipse([(ax - 46, ay - 30), (ax + 46, ay + 30)], fill=(228, 190, 44, 150))
    draw_badge(d, "pest")
    save(img, "pest_aphids_jassids")

    # PEST 4: Thrips
    img, d = new_canvas((236, 244, 238), (192, 212, 198))
    draw_cotton_leaf(d, 600, 580, 1.15, fill=(84, 156, 86, 255))
    # Silvery scratched patches
    for sx, sy, w, h in [(430, 470, 150, 46), (620, 540, 170, 50), (490, 650, 190, 48)]:
        d.rounded_rectangle([(sx, sy), (sx + w, sy + h)], radius=24, fill=(228, 236, 242, 185))
    # Slender dark thrips insects
    for tx, ty in [(500, 495), (700, 565), (580, 675), (650, 430)]:
        d.rounded_rectangle([(tx - 38, ty - 9), (tx + 38, ty + 9)], radius=9, fill=(68, 52, 30, 255))
    draw_badge(d, "pest")
    save(img, "pest_thrips")

    # PEST 5: American Bollworm
    img, d = new_canvas((252, 238, 214), (228, 204, 160))
    draw_boll(d, 600, 560, 1.22, open_fluff=False)
    # Dark round bored hole
    d.ellipse([(530, 490), (670, 630)], fill=(38, 28, 20, 255), outline=(146, 112, 58, 255), width=12)
    # Green/olive caterpillar emerging from hole
    for i in range(8):
        t = i / 7
        bx = int(600 + t * 240)
        by = int(555 + math.sin(t * math.pi * 1.4) * 55)
        r = 36
        col = (94, 176, 54, 255) if i % 2 == 0 else (126, 196, 68, 255)
        d.ellipse([(bx - r, by - r), (bx + r, by + r)], fill=col, outline=(46, 92, 24, 255), width=7)
    draw_badge(d, "pest")
    save(img, "pest_american_bollworm")


def generate_steps_and_safety() -> None:
    def icon_card(name: str, bg_top, bg_bot, draw_fn) -> None:
        img, d = new_canvas(bg_top, bg_bot)
        # Clean circular white badge in center for instant sunlight readability
        d.ellipse([(150, 150), (1050, 1050)], fill=(255, 255, 255, 245), outline=(22, 101, 52, 255), width=22)
        draw_fn(d)
        save(img, name)

    # step_remove
    def s_remove(d: ImageDraw.ImageDraw) -> None:
        draw_cotton_leaf(d, 560, 560, 0.72, fill=(138, 128, 62, 255))
        d.line([(360, 360), (840, 840)], fill=(220, 38, 38, 255), width=52)
        d.line([(840, 360), (360, 840)], fill=(220, 38, 38, 255), width=52)

    icon_card("step_remove", (254, 242, 242), (254, 226, 226), s_remove)

    # step_water
    def s_water(d: ImageDraw.ImageDraw) -> None:
        d.polygon([(600, 290), (410, 650), (790, 650)], fill=(37, 99, 235, 255))
        d.ellipse([(410, 500), (790, 860)], fill=(37, 99, 235, 255))
        d.ellipse([(500, 590), (590, 720)], fill=(147, 197, 253, 255))

    icon_card("step_water", (239, 246, 255), (219, 234, 254), s_water)

    # step_trap (yellow sticky trap)
    def s_trap(d: ImageDraw.ImageDraw) -> None:
        d.line([(600, 760), (600, 960)], fill=(110, 76, 40, 255), width=28)
        d.rounded_rectangle([(390, 300), (810, 780)], radius=36, fill=(250, 204, 21, 255), outline=(161, 98, 7, 255), width=20)
        for bx, by in [(480, 440), (660, 490), (550, 610), (710, 660)]:
            d.ellipse([(bx - 24, by - 16), (bx + 24, by + 16)], fill=(48, 36, 28, 255))

    icon_card("step_trap", (254, 249, 195), (254, 240, 138), s_trap)

    # step_neem
    def s_neem(d: ImageDraw.ImageDraw) -> None:
        d.ellipse([(420, 310), (780, 890)], fill=(22, 163, 74, 255), outline=(20, 83, 45, 255), width=18)
        d.line([(600, 340), (600, 930)], fill=(187, 247, 208, 255), width=20)
        for y in (470, 590, 710):
            d.line([(600, y), (485, y - 55)], fill=(187, 247, 208, 255), width=12)
            d.line([(600, y), (715, y - 55)], fill=(187, 247, 208, 255), width=12)

    icon_card("step_neem", (240, 253, 244), (220, 252, 231), s_neem)

    # step_call_expert
    def s_call(d: ImageDraw.ImageDraw) -> None:
        d.arc([(350, 330), (850, 830)], 215, 325, fill=(22, 163, 74, 255), width=38)
        d.rounded_rectangle([(340, 530), (470, 760)], radius=34, fill=(22, 163, 74, 255))
        d.rounded_rectangle([(730, 530), (860, 760)], radius=34, fill=(22, 163, 74, 255))
        d.rounded_rectangle([(520, 760), (700, 850)], radius=24, fill=(21, 128, 61, 255))
        d.line([(780, 720), (660, 810)], fill=(21, 128, 61, 255), width=28)

    icon_card("step_call_expert", (240, 253, 244), (187, 247, 208), s_call)

    # step_photo
    def s_photo(d: ImageDraw.ImageDraw) -> None:
        d.rounded_rectangle([(300, 420), (900, 820)], radius=48, fill=(217, 119, 6, 255), outline=(146, 64, 14, 255), width=18)
        d.rounded_rectangle([(460, 340), (740, 440)], radius=24, fill=(217, 119, 6, 255))
        d.ellipse([(470, 490), (730, 750)], fill=(255, 255, 255, 255), outline=(146, 64, 14, 255), width=22)
        d.ellipse([(525, 545), (675, 695)], fill=(30, 64, 175, 255))

    icon_card("step_photo", (255, 251, 235), (254, 243, 199), s_photo)

    # step_seed_clean
    def s_seed_clean(d: ImageDraw.ImageDraw) -> None:
        for sx, sy in [(470, 560), (720, 560), (600, 710)]:
            d.ellipse([(sx - 92, sy - 66), (sx + 92, sy + 66)], fill=(245, 238, 224, 255), outline=(120, 92, 60, 255), width=14)
        # Green check mark
        d.line([(470, 400), (565, 495), (765, 295)], fill=(22, 163, 74, 255), width=42)

    icon_card("step_seed_clean", (240, 253, 244), (220, 252, 231), s_seed_clean)

    # step_burn_debris
    def s_debris(d: ImageDraw.ImageDraw) -> None:
        d.rounded_rectangle([(390, 430), (810, 860)], radius=32, fill=(100, 116, 139, 255))
        d.rounded_rectangle([(340, 360), (860, 440)], radius=22, fill=(71, 85, 105, 255))
        d.rounded_rectangle([(520, 300), (680, 370)], radius=20, fill=(71, 85, 105, 255))
        for x in (490, 600, 710):
            d.line([(x, 520), (x, 780)], fill=(241, 245, 249, 255), width=26)

    icon_card("step_burn_debris", (248, 250, 252), (226, 232, 240), s_debris)

    # --- 6 PESTICIDE SAFETY ICONS ---
    def safe_card(name: str, draw_fn) -> None:
        img, d = new_canvas((254, 243, 199), (254, 215, 170))
        d.ellipse([(130, 130), (1070, 1070)], fill=(255, 255, 255, 250), outline=(220, 38, 38, 255), width=26)
        draw_fn(d)
        save(img, name)

    # safe_gloves
    def sf_gloves(d: ImageDraw.ImageDraw) -> None:
        col = (29, 78, 216, 255)
        d.rounded_rectangle([(430, 520), (770, 860)], radius=70, fill=col)
        for fx in (455, 535, 615, 695):
            d.rounded_rectangle([(fx, 310), (fx + 64, 570)], radius=32, fill=col)
        d.rounded_rectangle([(340, 550), (470, 690)], radius=34, fill=col)

    safe_card("safe_gloves", sf_gloves)

    # safe_mask
    def sf_mask(d: ImageDraw.ImageDraw) -> None:
        d.rounded_rectangle([(350, 460), (850, 760)], radius=64, fill=(14, 165, 233, 255), outline=(3, 105, 161, 255), width=18)
        d.line([(350, 510), (240, 450)], fill=(3, 105, 161, 255), width=22)
        d.line([(350, 700), (240, 750)], fill=(3, 105, 161, 255), width=22)
        d.line([(850, 510), (960, 450)], fill=(3, 105, 161, 255), width=22)
        d.line([(850, 700), (960, 750)], fill=(3, 105, 161, 255), width=22)
        for y in (555, 615, 675):
            d.line([(410, y), (790, y)], fill=(224, 242, 254, 255), width=14)

    safe_card("safe_mask", sf_mask)

    # safe_goggles
    def sf_goggles(d: ImageDraw.ImageDraw) -> None:
        d.rounded_rectangle([(290, 480), (570, 710)], radius=56, fill=(186, 230, 253, 255), outline=(15, 23, 42, 255), width=26)
        d.rounded_rectangle([(630, 480), (910, 710)], radius=56, fill=(186, 230, 253, 255), outline=(15, 23, 42, 255), width=26)
        d.line([(570, 595), (630, 595)], fill=(15, 23, 42, 255), width=28)

    safe_card("safe_goggles", sf_goggles)

    # safe_wind
    def sf_wind(d: ImageDraw.ImageDraw) -> None:
        for y, endx in [(440, 820), (595, 900), (750, 760)]:
            d.line([(290, y), (endx, y)], fill=(14, 116, 144, 255), width=36)
            d.polygon([(endx - 20, y - 54), (endx + 64, y), (endx - 20, y + 54)], fill=(14, 116, 144, 255))

    safe_card("safe_wind", sf_wind)

    # safe_children
    def sf_children(d: ImageDraw.ImageDraw) -> None:
        # Spray bottle
        d.rounded_rectangle([(490, 450), (710, 830)], radius=38, fill=(217, 119, 6, 255))
        d.rectangle([(555, 350), (645, 450)], fill=(120, 53, 15, 255))
        # Red prohibition circle & slash
        d.ellipse([(270, 270), (930, 930)], outline=(220, 38, 38, 255), width=42)
        d.line([(365, 365), (835, 835)], fill=(220, 38, 38, 255), width=42)

    safe_card("safe_children", sf_children)

    # safe_wash
    def sf_wash(d: ImageDraw.ImageDraw) -> None:
        # Water drops + bubbles
        for cx, cy, r, c in [
            (460, 420, 62, (56, 189, 248, 255)),
            (600, 360, 76, (37, 99, 235, 255)),
            (740, 440, 58, (56, 189, 248, 255)),
        ]:
            d.ellipse([(cx - r, cy - r), (cx + r, cy + r)], fill=c)
        # Clean hands bar + soap
        d.rounded_rectangle([(340, 610), (860, 760)], radius=60, fill=(22, 163, 74, 255))
        d.rounded_rectangle([(485, 530), (715, 650)], radius=40, fill=(244, 114, 182, 255), outline=(190, 24, 93, 255), width=14)

    safe_card("safe_wash", sf_wash)


if __name__ == "__main__":
    generate_parts()
    generate_diseases_and_pests()
    generate_steps_and_safety()
    print(f"Generated {len(list(OUT.glob('*.png')))} PNG assets in {OUT}")
