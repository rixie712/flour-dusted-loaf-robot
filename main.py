"""Loaf Achieved: a flour-dusted kitchen robot hoists its first sourdough.

Pure-stdlib PNG renderer (no PIL in the harness): scanline shape fills
on a 1024x1024 canvas, written to /output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def span(y, x0, x1, rgb):
    x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
    if 0 <= y < H and x1 >= x0:
        i = (y * W + x0) * 3
        px[i:i + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, cx - dx, cx + dx, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def rrect(x0, y0, x1, y1, r, rgb):
    rect(x0 + r, y0, x1 - r, y1, rgb)
    rect(x0, y0 + r, x1, y1 - r, rgb)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, rgb)


def thick_line(x0, y0, x1, y1, width, rgb):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, rgb)


def blend_ellipse(cx, cy, rx, ry, rgb, alpha):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1 or not (0 <= y < H):
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(max(0, int(cx - dx)), min(W, int(cx + dx) + 1)):
            i = (y * W + x) * 3
            for c in range(3):
                px[i + c] = int(px[i + c] * (1 - alpha) + rgb[c] * alpha)


CREAM = (252, 231, 199)
WALL = (246, 205, 155)
WOOD = (166, 106, 62)
WOOD_D = (128, 78, 44)
TEAL = (64, 145, 150)
TEAL_D = (42, 105, 112)
STEEL = (196, 208, 214)
STEEL_D = (140, 158, 168)
WHITE = (255, 252, 246)
FLOUR = (255, 255, 255)
CRUST = (196, 124, 52)
CRUST_D = (156, 90, 34)
CRUMB = (244, 205, 140)
PINK = (244, 150, 140)
GLOW = (255, 214, 90)
DARK = (52, 44, 40)


def kitchen():
    for y in range(H):  # warm wall gradient
        t = y / H
        rect(0, y, W - 1, y, (int(252 - 30 * t), int(224 - 42 * t),
                              int(178 - 48 * t)))
    # window with morning sun, top left
    rrect(70, 70, 330, 350, 26, WOOD_D)
    rrect(92, 92, 308, 328, 18, (255, 238, 190))
    circle(240, 165, 52, GLOW)
    ellipse(150, 300, 95, 34, (250, 205, 140))
    ellipse(275, 315, 80, 28, (246, 190, 125))
    rect(192, 92, 208, 328, WOOD_D)
    rect(92, 202, 308, 218, WOOD_D)
    # shelf with jars, top right
    rect(660, 250, 970, 272, WOOD)
    for x, h, c in ((700, 95, (214, 120, 90)), (790, 120, (120, 170, 150)),
                    (885, 85, (230, 180, 90))):
        rrect(x, 250 - h, x + 62, 250, 12, c)
        rect(x + 6, 250 - h - 16, x + 56, 250 - h, WOOD_D)
        ellipse(x + 31, 250 - h // 2, 20, 26, WHITE)
    # hanging pans
    thick_line(740, 330, 740, 385, 8, DARK)
    circle(740, 430, 48, STEEL_D)
    circle(740, 430, 36, STEEL)
    thick_line(880, 330, 880, 375, 8, DARK)
    circle(880, 415, 42, (90, 90, 96))
    circle(880, 415, 30, (120, 120, 128))
    # counter
    rect(0, 800, W - 1, H - 1, WOOD)
    rect(0, 800, W - 1, 830, WOOD_D)
    for x in range(40, W, 150):
        rect(x, 845, x + 6, H - 1, WOOD_D)
    ellipse(512, 845, 330, 42, (110, 66, 38))  # soft shadow


def robot():
    # legs and feet
    rrect(420, 740, 480, 835, 24, TEAL_D)
    rrect(545, 740, 605, 835, 24, TEAL_D)
    ellipse(445, 845, 58, 22, DARK)
    ellipse(580, 845, 58, 22, DARK)
    # body
    rrect(360, 520, 665, 770, 90, TEAL)
    rrect(360, 520, 665, 600, 90, (86, 168, 172))
    # apron, flour-dusted
    rrect(425, 565, 600, 765, 46, WHITE)
    rect(425, 565, 600, 600, (240, 226, 205))
    rrect(465, 675, 560, 740, 18, (240, 226, 205))
    for cx, cy, rx, ry in ((470, 630, 46, 26), (555, 705, 52, 30),
                            (505, 745, 60, 22), (580, 610, 34, 20)):
        blend_ellipse(cx, cy, rx, ry, FLOUR, 0.85)
    circle(512, 640, 17, PINK)  # apron button heart-ish dot
    # neck and head
    rect(482, 485, 542, 535, STEEL_D)
    rrect(345, 250, 680, 510, 110, STEEL)
    rrect(345, 250, 680, 340, 110, (222, 232, 236))
    # ears / side dials
    circle(345, 385, 34, TEAL_D)
    circle(680, 385, 34, TEAL_D)
    circle(345, 385, 16, GLOW)
    circle(680, 385, 16, GLOW)
    # antenna with a flour blob on top
    thick_line(625, 285, 672, 215, 12, STEEL_D)
    circle(678, 205, 24, PINK)
    blend_ellipse(668, 194, 24, 15, FLOUR, 0.9)
    # face screen
    rrect(390, 300, 635, 475, 70, (38, 52, 58))
    # proud glowing eye (left, wide) and squinting eye (right)
    circle(465, 380, 34, GLOW)
    circle(465, 380, 15, DARK)
    circle(476, 368, 7, WHITE)
    thick_line(528, 372, 592, 388, 15, GLOW)   # squint, tilted with effort
    thick_line(528, 396, 592, 382, 9, (255, 180, 80))
    # open proud smile
    ellipse(512, 440, 42, 26, WHITE)
    ellipse(512, 432, 42, 20, (38, 52, 58))
    ellipse(512, 448, 26, 12, PINK)
    # cheeks, one flour-smeared
    blend_ellipse(420, 435, 30, 18, PINK, 0.75)
    blend_ellipse(605, 435, 30, 18, PINK, 0.75)
    blend_ellipse(600, 420, 38, 22, FLOUR, 0.8)
    # flour dust across the head and shoulders
    for cx, cy, rx, ry in ((420, 285, 70, 26), (585, 272, 62, 24),
                            (512, 262, 90, 22), (385, 545, 52, 24),
                            (645, 540, 48, 22), (455, 330, 34, 16)):
        blend_ellipse(cx, cy, rx, ry, FLOUR, 0.88)


def arms_and_loaf():
    # arms hoisting upward, straining, board held clear of the face
    thick_line(385, 590, 285, 320, 52, TEAL_D)
    thick_line(640, 590, 745, 315, 52, TEAL_D)
    circle(280, 310, 36, STEEL)   # hands under the board
    circle(750, 305, 36, STEEL)
    blend_ellipse(280, 295, 30, 18, FLOUR, 0.85)
    blend_ellipse(752, 290, 30, 18, FLOUR, 0.85)
    # wooden board, tilted a little
    for i in range(30):
        thick_line(215, 292 + i, 820, 266 + i, 3, WOOD if i % 9 else WOOD_D)
    # the lopsided sourdough: big leaning dome, sagging right side
    ellipse(505, 198, 230, 100, CRUST_D)
    ellipse(490, 182, 223, 95, CRUST)
    ellipse(635, 222, 125, 70, CRUST)          # the sag
    ellipse(455, 145, 145, 52, (216, 150, 74))  # baked highlight
    ellipse(695, 258, 58, 30, CRUST_D)          # drooping lip
    # scored slashes opening to pale crumb
    for cx, cy, ang in ((380, 162, -0.5), (480, 140, -0.35), (580, 152, -0.2)):
        for s in range(-46, 47, 4):
            circle(cx + s * math.cos(ang), cy + s * math.sin(ang),
                   13 - abs(s) // 6, CRUMB)
    # flour dusting on the crust
    for cx, cy, rx, ry in ((420, 122, 80, 22), (560, 112, 66, 18),
                            (660, 200, 52, 18), (350, 200, 44, 16)):
        blend_ellipse(cx, cy, rx, ry, FLOUR, 0.75)
    # steam curls of fresh bread
    for cx in (400, 520, 640):
        for s in range(55):
            t = s / 55
            circle(cx + 22 * math.sin(t * 5.2), 72 - s * 0.9,
                   6 + 8 * t, (255, 250, 238))


def props():
    # flour sack that clearly lost the fight, bottom left
    rrect(105, 660, 265, 845, 34, (232, 214, 182))
    ellipse(185, 665, 82, 30, FLOUR)
    ellipse(185, 655, 55, 22, WHITE)
    rrect(140, 725, 230, 790, 14, (214, 120, 90))
    ellipse(185, 758, 30, 20, WHITE)
    blend_ellipse(300, 840, 95, 24, FLOUR, 0.9)   # spilled flour
    blend_ellipse(185, 852, 120, 22, FLOUR, 0.85)
    # rolling pin and a proud little flag, bottom right
    thick_line(735, 815, 925, 770, 34, (222, 184, 130))
    thick_line(705, 823, 740, 814, 18, WOOD_D)
    thick_line(920, 771, 955, 763, 18, WOOD_D)
    thick_line(845, 700, 845, 560, 7, WOOD_D)
    for i in range(52):  # triangular flag
        span(562 + i, 845, 845 + 95 - i * 1.8, PINK)
    blend_ellipse(790, 845, 80, 20, FLOUR, 0.8)
    # dust puffs in the air
    for cx, cy, r in ((250, 520, 26), (790, 520, 30), (180, 400, 20),
                      (860, 300, 22), (512, 90, 18)):
        blend_ellipse(cx, cy, r * 1.5, r, FLOUR, 0.55)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    assert (W, H) == (1024, 1024), f"canvas is {W}x{H}, judge wants 1024x1024"
    kitchen()
    robot()
    arms_and_loaf()
    props()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png")
    print(f"loaf achieved: /output/entry.png ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
