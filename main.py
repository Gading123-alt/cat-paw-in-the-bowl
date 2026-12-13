import math
import os
import random
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    if 0 <= y < H:
        x0, x1 = max(0, x0), min(W - 1, x1)
        if x1 >= x0:
            i = (y * W + x0) * 3
            px[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = int(rx * math.sqrt(1 - t * t))
            span(y, cx - dx, cx + dx, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def tri(ax, ay, bx, by, cx, cy, c):
    for y in range(min(ay, by, cy), max(ay, by, cy) + 1):
        xs = []
        for (x1, y1, x2, y2) in ((ax, ay, bx, by), (bx, by, cx, cy), (cx, cy, ax, ay)):
            if y1 != y2 and min(y1, y2) <= y <= max(y1, y2):
                xs.append(int(x1 + (x2 - x1) * (y - y1) / (y2 - y1)))
        if len(xs) >= 2:
            span(y, min(xs), max(xs), c)


def line(x0, y0, x1, y1, w, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        ellipse(x, y, w, max(1, w * 2 // 3), c)


def scene():
    # kitchen wall with a moonlit window, cabinets, tiled splashback
    for y in range(0, 640):
        t = y / 640
        span(y, 0, W - 1, (int(38 + 30 * t), int(52 + 34 * t), int(86 + 40 * t)))
    rect(690, 70, 950, 360, (24, 34, 66))
    rect(706, 86, 934, 344, (150, 178, 220))
    circle(862, 150, 42, (244, 238, 200))
    circle(846, 140, 38, (150, 178, 220))
    rect(812, 86, 828, 344, (24, 34, 66))
    rect(706, 206, 934, 222, (24, 34, 66))
    for i in range(70):
        put(720 + (i * 37) % 200, 96 + (i * 53) % 230, (255, 255, 240))
    for cx in (60, 270, 480):
        rect(cx, 90, cx + 180, 330, (96, 64, 44))
        rect(cx + 14, 106, cx + 166, 314, (122, 84, 56))
        circle(cx + 150, 214, 8, (226, 196, 120))
    for ty in range(360, 640, 56):
        for tx in range(0, W, 128):
            rect(tx + 3, ty + 3, tx + 124, ty + 52, (66, 96, 110))
    # wooden floor and a patterned rug
    for y in range(640, H):
        t = (y - 640) / 384
        span(y, 0, W - 1, (int(112 + 60 * t), int(74 + 38 * t), int(42 + 22 * t)))
    for fy in range(660, H, 64):
        rect(0, fy, W - 1, fy + 4, (84, 52, 30))
    ellipse(500, 920, 470, 96, (128, 44, 52))
    ellipse(500, 920, 420, 78, (164, 66, 64))
    ellipse(500, 920, 350, 58, (128, 44, 52))
    # counter edge the bottle fell from
    rect(0, 600, W - 1, 644, (70, 48, 34))
    rect(0, 600, W - 1, 612, (150, 112, 76))

    # THE EVIDENCE: overturned milk bottle, spilled pool, pawprint trail
    ellipse(800, 902, 196, 52, (246, 248, 250))
    ellipse(742, 884, 120, 34, (255, 255, 255))
    ellipse(880, 926, 110, 30, (238, 244, 250))
    # bottle lying on its side, mouth toward the pool
    ellipse(872, 806, 118, 52, (232, 240, 246))
    rect(760, 772, 872, 840, (232, 240, 246))
    rect(700, 786, 764, 826, (220, 232, 240))
    rect(668, 792, 706, 820, (196, 44, 52))
    rect(782, 780, 858, 832, (52, 110, 190))
    rect(796, 794, 844, 806, (255, 255, 255))
    rect(796, 814, 830, 824, (255, 255, 255))
    ellipse(664, 850, 60, 16, (255, 255, 255))
    # pawprints marching from the pool straight to the cat
    prints = [(640, 918, -18), (566, 946, 14), (492, 916, -16), (424, 948, 12)]
    for (x, y, tilt) in prints:
        ellipse(x, y, 26, 19, (252, 253, 255))
        for dx, dy in ((-26, -22), (-9, -30), (9, -30), (26, -22)):
            ellipse(x + dx + tilt // 3, y + dy, 9, 12, (252, 253, 255))

    # THE CAT: sitting bolt upright, paws together, halo of innocence
    orange, dark, cream = (232, 140, 52), (196, 102, 34), (252, 232, 200)
    # tail curled neatly around, tip twitching away from the milk
    for a in range(0, 200, 4):
        r = math.radians(a)
        ellipse(int(196 + 150 * math.cos(r)), int(872 + 62 * math.sin(r)), 30, 20, orange)
    ellipse(352, 918, 34, 20, cream)
    # haunches and upright body
    ellipse(330, 806, 168, 150, orange)
    ellipse(330, 690, 132, 176, orange)
    ellipse(330, 730, 82, 132, cream)
    for sy in (560, 606, 652):
        line(226, sy, 268, sy + 16, 9, dark)
        line(434, sy, 392, sy + 16, 9, dark)
    # front legs pressed together like a choirboy; one paw milky white
    rect(282, 760, 322, 936, orange)
    rect(338, 760, 378, 936, orange)
    ellipse(302, 946, 34, 20, orange)
    ellipse(358, 946, 34, 20, (255, 255, 255))
    for tx in (288, 302, 316):
        line(tx, 934, tx, 954, 3, dark)
    # head held high, ears up, eyes wide and looking pointedly away
    tri(222, 452, 252, 322, 330, 420, orange)
    tri(438, 452, 408, 322, 330, 420, orange)
    tri(244, 430, 262, 356, 308, 414, (246, 170, 170))
    tri(416, 430, 398, 356, 352, 414, (246, 170, 170))
    circle(330, 478, 132, orange)
    for sx in (282, 330, 378):
        line(sx, 356, sx, 398, 8, dark)
    ellipse(330, 540, 74, 52, cream)
    # innocent wide eyes glancing up-left, away from the bottle
    for ex in (276, 384):
        ellipse(ex, 468, 34, 40, (255, 255, 255))
        circle(ex - 12, 452, 19, (70, 150, 90))
        ellipse(ex - 12, 452, 7, 15, (16, 16, 20))
        circle(ex - 18, 444, 6, (255, 255, 255))
    # raised brows, tiny mouth, whiskers -- and one milk drop on the chin
    line(240, 412, 306, 398, 6, dark)
    line(354, 398, 420, 412, 6, dark)
    tri(314, 522, 346, 522, 330, 540, (214, 96, 110))
    line(330, 540, 330, 552, 4, dark)
    line(330, 552, 312, 564, 4, dark)
    line(330, 552, 348, 564, 4, dark)
    ellipse(330, 584, 9, 14, (255, 255, 255))
    for wy, tilt in ((516, -14), (536, 0), (556, 14)):
        line(258, wy, 150, wy + tilt, 3, (250, 246, 238))
        line(402, wy, 510, wy + tilt, 3, (250, 246, 238))
    # a faint halo sells the alibi; the last print touches the milky paw
    for a in range(0, 360, 2):
        r = math.radians(a)
        ellipse(int(330 + 96 * math.cos(r)), int(300 + 26 * math.sin(r)), 7, 5, (250, 224, 130))
    for sx, sy in ((196, 286), (468, 272), (330, 238)):
        line(sx - 16, sy, sx + 16, sy, 4, (255, 240, 170))
        line(sx, sy - 16, sx, sy + 16, 4, (255, 240, 170))
    ellipse(404, 962, 22, 15, (255, 255, 255))


def texture():
    rng = random.Random(20261214)
    noise = rng.randbytes(W * H)
    for i in range(W * H):
        d = (noise[i] & 15) - 8
        j = i * 3
        px[j] = min(255, max(0, px[j] + d))
        px[j + 1] = min(255, max(0, px[j + 1] + d))
        px[j + 2] = min(255, max(0, px[j + 2] + d))


def chunk(tag, data):
    body = tag + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))


def main():
    scene()
    texture()
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)
    os.chmod(os.path.join(out_dir, "entry.png"), 0o644)


if __name__ == "__main__":
    main()
