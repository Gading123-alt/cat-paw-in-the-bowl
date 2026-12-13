import math
import os
import struct
import zlib

W = H = 1024
rows = [bytearray(W * 3) for _ in range(H)]


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        r = rows[y]
        r[x * 3:x * 3 + 3] = bytes(c)


def span(y, x0, x1, c):
    if 0 <= y < H:
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 >= x0:
            rows[y][x0 * 3:(x1 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = int(rx * math.sqrt(1 - t * t))
            span(y, cx - dx, cx + dx, c)


def ring(cx, cy, rx, ry, thick, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = int(rx * math.sqrt(1 - t * t))
            span(y, cx - dx, cx - dx + thick, c)
            span(y, cx + dx - thick, cx + dx, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                xs.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)


def thick_line(x0, y0, x1, y1, r, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        x = x0 + (x1 - x0) * i // steps
        y = y0 + (y1 - y0) * i // steps
        ellipse(x, y, r, r, c)


def arc(cx, cy, rx, ry, a0, a1, r, c):
    steps = 90
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)), r, r, c)


def background():
    for y in range(H):
        t = y / H
        if y < 700:
            c = (int(168 - 60 * t), int(205 - 55 * t), int(190 - 40 * t))
        else:
            c = (int(150 - 30 * t), int(104 - 22 * t), int(66 - 14 * t))
        span(y, 0, W - 1, c)
    # window light, left
    rect(60, 70, 330, 430, (236, 242, 214))
    rect(60, 70, 330, 92, (110, 84, 58))
    rect(60, 408, 330, 430, (110, 84, 58))
    rect(60, 70, 82, 430, (110, 84, 58))
    rect(308, 70, 330, 430, (110, 84, 58))
    rect(186, 70, 204, 430, (110, 84, 58))
    ellipse(140, 160, 52, 52, (250, 214, 110))
    poly([(330, 430), (760, 700), (430, 700), (120, 430)], (224, 226, 188))
    # crooked picture frame, right wall: it has seen things
    poly([(760, 96), (950, 128), (928, 300), (738, 268)], (96, 66, 44))
    poly([(782, 124), (926, 148), (910, 274), (764, 248)], (188, 216, 222))
    ellipse(846, 196, 44, 34, (240, 150, 90))
    poly([(806, 168), (820, 132), (844, 160)], (240, 150, 90))
    poly([(862, 158), (890, 130), (894, 168)], (240, 150, 90))
    # table planks
    for i, y in enumerate(range(712, H, 62)):
        rect(0, y, W - 1, y + 5, (96, 64, 40))
    for x in range(40, W, 170):
        rect(x, 712, x + 4, H - 1, (112, 76, 48))


def bowl_and_glass():
    # empty fishbowl: glass, sloshing water, gravel, one plant, no fish
    ellipse(672, 648, 196, 178, (176, 220, 232))
    ellipse(672, 676, 178, 140, (116, 190, 216))
    ellipse(672, 560, 150, 34, (150, 208, 226))
    ring(672, 648, 196, 178, 10, (226, 244, 248))
    ellipse(672, 500, 132, 30, (232, 248, 250))
    ellipse(672, 502, 116, 22, (196, 232, 240))
    for gx, gy, gc in [(590, 780, (240, 200, 120)), (640, 798, (226, 150, 110)),
                       (700, 786, (250, 226, 150)), (748, 800, (210, 170, 120)),
                       (612, 806, (200, 180, 160)), (724, 812, (240, 210, 140))]:
        ellipse(gx, gy, 26, 13, gc)
    thick_line(756, 790, 742, 640, 7, (70, 160, 110))
    thick_line(756, 790, 782, 660, 7, (88, 178, 122))
    thick_line(756, 790, 720, 690, 6, (60, 146, 100))
    # drinking glass far right: the goldfish, alive, staring
    poly([(884, 600), (992, 600), (978, 820), (898, 820)], (206, 234, 240))
    poly([(892, 648), (984, 648), (978, 820), (898, 820)], (140, 202, 226))
    ellipse(938, 736, 40, 26, (248, 146, 52))
    poly([(972, 736), (1002, 712), (1002, 760)], (248, 146, 52))
    ellipse(922, 730, 7, 7, (30, 30, 34))
    ellipse(920, 728, 2, 2, (255, 255, 255))
    for bx, by in [(910, 690), (958, 676), (936, 664), (922, 640)]:
        ring(bx, by, 8, 8, 3, (240, 250, 252))
    # drip trail from bowl rim to the glass: the relocation route
    for dx, dy in [(856, 560), (872, 596), (884, 632)]:
        ellipse(dx, dy, 7, 11, (150, 212, 232))
    rect(884, 594, 992, 606, (240, 250, 252))


def cat():
    orange = (242, 156, 78)
    dark = (204, 112, 52)
    cream = (252, 238, 216)
    # tail curled neatly around the evidence
    arc(330, 800, 190, 84, 0.15, 2.9, 30, orange)
    arc(330, 800, 190, 84, 0.5, 1.1, 30, dark)
    arc(330, 800, 190, 84, 1.7, 2.2, 30, dark)
    # sitting body, prim and upright
    ellipse(348, 690, 168, 190, orange)
    ellipse(348, 730, 96, 140, cream)
    for sx, sy in [(232, 640), (226, 706), (464, 640), (470, 706)]:
        thick_line(sx, sy, sx + (34 if sx < 348 else -34), sy + 12, 11, dark)
    # neat front leg
    thick_line(292, 760, 292, 862, 34, orange)
    ellipse(292, 872, 46, 24, cream)
    # the guilty arm: shoulder to inside the bowl, paw still in the water
    thick_line(452, 700, 596, 606, 36, orange)
    thick_line(500, 668, 532, 644, 38, dark)
    ellipse(612, 598, 44, 34, cream)
    for tx in (586, 610, 634):
        ellipse(tx, 576, 11, 14, cream)
    arc(612, 596, 74, 20, 0.2, 2.9, 5, (240, 252, 255))
    arc(612, 612, 96, 24, 0.2, 2.9, 4, (214, 242, 250))
    # halo of innocence, worn a little too proudly
    arc(348, 196, 86, 24, 0, 6.28, 9, (250, 222, 120))
    # head: composed, calm, blameless, a little too calm
    poly([(238, 330), (262, 196), (348, 282)], orange)
    poly([(458, 330), (434, 196), (348, 282)], orange)
    poly([(262, 312), (276, 238), (322, 286)], (248, 178, 168))
    poly([(434, 312), (420, 238), (374, 286)], (248, 178, 168))
    ellipse(348, 404, 158, 138, orange)
    ellipse(348, 470, 88, 66, cream)
    for sx in (300, 348, 396):
        thick_line(sx, 278, sx, 322, 10, dark)
    # closed innocent eyes, tiny satisfied smile
    arc(288, 398, 34, 20, 0.25, 2.9, 6, (52, 38, 30))
    arc(408, 398, 34, 20, 0.25, 2.9, 6, (52, 38, 30))
    poly([(334, 448), (362, 448), (348, 466)], (232, 120, 128))
    arc(330, 466, 20, 14, 0.3, 2.6, 5, (52, 38, 30))
    arc(366, 466, 20, 14, 0.5, 2.85, 5, (52, 38, 30))
    ellipse(252, 452, 30, 16, (248, 178, 150))
    ellipse(444, 452, 30, 16, (248, 178, 150))
    for wy, tilt in [(440, -14), (462, 0), (484, 14)]:
        thick_line(238, wy, 128, wy + tilt, 4, (250, 248, 240))
        thick_line(458, wy, 568, wy + tilt, 4, (250, 248, 240))


def pawprints():
    wet = (120, 196, 224)
    for cx, cy, s in [(560, 884, 1.0), (486, 918, 0.9), (404, 946, 0.8)]:
        ellipse(cx, cy, int(26 * s), int(20 * s), wet)
        for dx in (-24, -8, 8, 24):
            ellipse(cx + int(dx * s), cy - int(26 * s),
                    int(8 * s), int(11 * s), wet)


def grain():
    state = 20261213
    for y in range(H):
        r = rows[y]
        for x in range(W):
            state = (state * 1103515245 + 12345) & 0x7FFFFFFF
            d = ((state >> 16) % 13) - 6
            for k in range(3):
                v = r[x * 3 + k] + d
                r[x * 3 + k] = 0 if v < 0 else 255 if v > 255 else v


def write_png(path):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    background()
    bowl_and_glass()
    cat()
    pawprints()
    grain()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
