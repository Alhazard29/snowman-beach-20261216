#!/usr/bin/env python3
"""Snowman ice-cream seller whose first customer is the sun itself.
Procedural raster art, Python standard library only. Renders at 2x and
box-downscales to exactly 1024x1024, writing /output/entry.png.
"""
import math, os, struct, zlib

SS = 2
W = H = 1024 * SS
OUT = "/output/entry.png"
buf = bytearray(W * H * 3)

def C(hexs):
    return bytes((int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16)))

NAVY = C("#173a5e"); WHITE = C("#ffffff"); SNOWSH = C("#cfeaf7")
SKINPINK = C("#ffb3c2")

def span(y, x0, x1, col):
    if y < 0 or y >= H: return
    x0 = max(0, int(x0)); x1 = min(W - 1, int(x1))
    if x1 < x0: return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = col * (x1 - x0 + 1)

def rect(x, y, w, h, col):
    for yy in range(int(y * SS), int((y + h) * SS)):
        span(yy, x * SS, (x + w) * SS - 1, col)

def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, cx - dx, cx + dx, col)

def ellipse_ring(cx, cy, rx, ry, thick, col):
    cx, cy, rx, ry, th = cx*SS, cy*SS, rx*SS, ry*SS, thick*SS
    irx, iry = rx - th, ry - th
    for yy in range(int(cy - ry), int(cy + ry) + 1):
        t = (yy - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t * t)
        ti = (yy - cy) / iry if iry else 9
        if abs(ti) < 1:
            dxi = irx * math.sqrt(1 - ti * ti)
            span(yy, cx - dx, cx - dxi, col); span(yy, cx + dxi, cx + dx, col)
        else:
            span(yy, cx - dx, cx + dx, col)

def circle(cx, cy, r, col): ellipse(cx, cy, r, r, col)

def polygon(pts, col):
    p = [(x * SS, y * SS) for x, y in pts]
    ys = [q[1] for q in p]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(p)):
            x1, y1 = p[i]; x2, y2 = p[(i + 1) % len(p)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i], xs[i + 1], col)

def line(x1, y1, x2, y2, w, col):
    d = max(abs(x2 - x1), abs(y2 - y1), 1)
    steps = int(d * 2) + 1
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)

def polyline(pts, w, col):
    for a, b in zip(pts, pts[1:]): line(a[0], a[1], b[0], b[1], w, col)

def arc(cx, cy, rx, ry, a0, a1, w, col):
    pts = []
    for i in range(41):
        a = math.radians(a0 + (a1 - a0) * i / 40)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, w, col)

def outlined_ellipse(cx, cy, rx, ry, fill, ow=7):
    ellipse(cx, cy, rx + ow / 2, ry + ow / 2, NAVY)
    ellipse(cx, cy, rx, ry, fill)

def drop(cx, cy, s, col):
    polygon([(cx, cy - s), (cx - s * .62, cy + s * .35), (cx + s * .62, cy + s * .35)], col)
    ellipse(cx, cy + s * .38, s * .62, s * .58, col)

def starfish(cx, cy, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * .45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    polygon(pts, NAVY)
    pts2 = [(cx + (x - cx) * .88, cy + (y - cy) * .88) for x, y in pts]
    polygon(pts2, col)
    circle(cx, cy, r * .16, C("#fff0d6"))

def draw():
    # ---- sky gradient ----
    top, bot = (43, 176, 232), (190, 240, 255)
    for y in range(0, 640):
        t = y / 640
        col = bytes(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        for yy in range(y * SS, (y + 1) * SS):
            span(yy, 0, W - 1, col)
    # distant clouds
    for cx, cy, s in [(150, 120, 1.0), (430, 80, .7)]:
        for dx, dy, r in [(-55, 8, 34), (0, -12, 46), (58, 8, 36), (0, 14, 42)]:
            ellipse(cx + dx * s, cy + dy * s, r * s, r * .62 * s, C("#eaf9ff"))
    # ---- sea + sand ----
    rect(0, 545, 1024, 165, C("#1598b8"))
    rect(0, 545, 1024, 26, C("#35c4d8"))
    for row, yy in enumerate((600, 645, 685)):
        pts = [(x, yy + 9 * math.sin(x / 55 + row * 2)) for x in range(-10, 1040, 22)]
        polyline(pts, 7, C("#bff3f7"))
    rect(0, 690, 1024, 334, C("#ffd98c"))
    ellipse(512, 1010, 760, 345, C("#ffe3a3"))          # sand
    ellipse(512, 1035, 760, 345, C("#ffd98c"))
    arc(512, 1010, 745, 330, 180, 360, 10, C("#fff6da"))  # foam edge
    for cx, cy in [(90, 880), (940, 900), (860, 790)]:
        ellipse(cx, cy, 70, 14, C("#f4c978"))

    # ---- THE SUN: the customer ----
    sx, sy = 782, 238
    for i in range(12):                                   # rays
        a = i * math.pi / 6 + .18
        long = 228 if i % 2 == 0 else 196
        bx, by = sx + 128 * math.cos(a), sy + 128 * math.sin(a)
        tx, ty = sx + long * math.cos(a), sy + long * math.sin(a)
        px, py = -math.sin(a) * 30, math.cos(a) * 30
        polygon([(bx + px, by + py), (tx, ty), (bx - px, by - py)], C("#ff9d1c"))
    circle(sx, sy, 152, C("#ffb52e"))
    circle(sx - 14, sy - 16, 140, C("#ffd23f"))
    ellipse_ring(sx, sy, 150, 150, 7, C("#e07b12"))
    # sun face, gazing down-left at the cone, delighted
    ellipse(sx - 62, sy + 42, 30, 20, C("#ff9d76"))       # cheeks
    ellipse(sx + 78, sy + 42, 30, 20, C("#ff9d76"))
    for ex in (sx - 52, sx + 52):
        ellipse(ex, sy - 28, 17, 24, WHITE)
        circle(ex - 8, sy - 12, 10, NAVY)
        circle(ex - 11, sy - 17, 3.5, WHITE)
    arc(sx - 52, sy - 62, 26, 16, 200, 335, 8, C("#b35c08"))   # brows
    arc(sx + 52, sy - 62, 26, 16, 205, 340, 8, C("#b35c08"))
    ellipse(sx - 10, sy + 48, 46, 38, C("#8a3b12"))       # open happy mouth
    ellipse(sx - 10, sy + 66, 30, 18, C("#ff7d8a"))       # tongue
    # sun's ray-arm reaching down-left, holding a gold coin out to pay
    polyline([(sx - 110, sy + 104), (688, 420), (676, 492)], 34, C("#ff9d1c"))
    polyline([(sx - 110, sy + 104), (688, 420), (676, 492)], 24, C("#ffb52e"))
    circle(674, 500, 27, C("#ffb52e"))                    # hand
    outlined_ellipse(676, 548, 36, 36, C("#ffd94d"), 6)   # coin, clear of cone
    ellipse_ring(676, 548, 23, 23, 5, C("#e0a812"))
    circle(676, 548, 7, C("#e0a812"))
    for dx, dy in [(-56, -30), (54, -36), (50, 42)]:      # coin sparkles
        cx, cy = 676 + dx, 548 + dy
        line(cx - 12, cy, cx + 12, cy, 6, WHITE); line(cx, cy - 12, cx, cy + 12, 6, WHITE)
    # heat squiggles drifting from sun toward snowman
    for ox, oy in [(520, 250), (470, 330), (560, 160)]:
        pts = [(ox + 14 * math.sin(t / 9), oy + t) for t in range(0, 74, 8)]
        polyline(pts, 7, C("#ff8a3d"))

    # ---- puddle + shadows ----
    ellipse(348, 946, 285, 58, C("#a8dcf2"))
    ellipse(348, 938, 255, 46, C("#d3f1fc"))
    ellipse(660, 920, 190, 34, C("#f0c273"))

    # ---- SNOWMAN seller ----
    # slumping body (melting: wider, lower, lopsided)
    outlined_ellipse(348, 812, 196, 152, WHITE, 8)
    ellipse(438, 868, 104, 84, SNOWSH)                    # shade side
    ellipse(326, 786, 152, 124, WHITE)
    for bx, by in [(352, 742), (358, 806), (366, 868)]:   # coal buttons sliding
        circle(bx, by, 13, NAVY)
    # apron
    line(300, 716, 292, 772, 9, NAVY); line(404, 712, 412, 766, 9, NAVY)
    polygon([(282, 768), (424, 758), (442, 902), (266, 908)], C("#fff7ea"))
    polyline([(282, 768), (424, 758), (442, 902), (266, 908), (282, 768)], 6, NAVY)
    polygon([(316, 840), (394, 837), (398, 892), (320, 895)], C("#ffe9c9"))
    polyline([(316, 840), (394, 837), (398, 892), (320, 895), (316, 840)], 4, C("#d9a05b"))
    polygon([(342, 852), (370, 852), (356, 884)], C("#e8a856"))
    circle(356, 846, 14, C("#ff8fab"))
    # head, big and expressive, melting at the edges
    outlined_ellipse(348, 540, 152, 146, WHITE, 8)
    ellipse(436, 600, 66, 84, SNOWSH)
    ellipse(332, 526, 130, 130, WHITE)
    for dx, ln in [(-128, 66), (128, 84), (-62, 44)]:     # melt drips off head
        ellipse(348 + dx, 622 + ln / 2, 19, ln / 2 + 16, C("#e3f4fc"))
    drop(348, 716, 22, C("#bfe9fa"))                      # chin drip
    # vendor cap: striped dome sliding sideways off his head
    dome = [(348 + 138 * math.cos(math.radians(a)), 468 + 96 * math.sin(math.radians(a)))
            for a in range(185, 356, 10)]
    polygon(dome + [(486, 478), (214, 492)], C("#ff5964"))
    for i, xx in enumerate((272, 322, 372, 422)):
        polygon([(xx, 408 + abs(i - 1.5) * 22), (xx + 26, 408 + abs(i - 1.5) * 22),
                 (xx + 32, 484), (xx + 4, 486)], WHITE)
    polyline(dome + [(486, 478), (214, 492), dome[0]], 7, NAVY)
    ellipse(492, 482, 58, 17, C("#e63946"))               # brim, front right
    ellipse_ring(492, 482, 58, 17, 6, NAVY)
    circle(350, 376, 20, C("#ffd23f")); ellipse_ring(350, 376, 20, 20, 5, NAVY)
    # scarf, drooping
    ellipse(352, 678, 128, 38, C("#2ec4b6"))
    ellipse_ring(352, 678, 128, 38, 6, NAVY)
    polygon([(436, 688), (482, 696), (512, 786), (466, 800), (448, 742)], C("#2ec4b6"))
    polyline([(436, 688), (482, 696), (512, 786), (466, 800), (448, 742)], 6, NAVY)
    for i in range(3):
        line(452 + i * 7, 730 + i * 22, 494 + i * 6, 722 + i * 22, 8, C("#ffd23f"))
    for fx, fy in [(472, 798), (488, 794), (504, 788)]:
        line(fx, fy, fx + 4, fy + 20, 6, C("#2ec4b6"))
    # face: huge strained grin, pretending everything is fine
    ellipse(262, 596, 34, 22, SKINPINK); ellipse(448, 584, 34, 22, SKINPINK)
    # left eye squeezed shut in effort; right eye wide, glancing at sun
    arc(292, 528, 30, 22, 15, 165, 11, NAVY)
    ellipse(408, 518, 24, 32, WHITE); ellipse_ring(408, 518, 24, 32, 6, NAVY)
    circle(420, 506, 12, NAVY); circle(424, 501, 4, WHITE)
    arc(292, 502, 34, 18, 200, 340, 9, NAVY)              # raised brows
    arc(408, 490, 34, 18, 205, 345, 9, NAVY)
    # drooping carrot nose pointing down-right
    polygon([(352, 548), (478, 612), (360, 592)], C("#ff7b1c"))
    polyline([(352, 548), (478, 612), (360, 592)], 6, C("#c65308"))
    for t in (.35, .55, .75):
        x = 352 + (478 - 352) * t; y = 548 + (612 - 548) * t
        line(x, y, x - 6, y + 22 * (1 - t), 5, C("#c65308"))
    drop(486, 626, 15, C("#bfe9fa"))                      # drip off nose tip
    # clenched-teeth grin, stretched wide
    grin = [(262, 612), (320, 602), (396, 600), (452, 606), (444, 644),
            (404, 670), (336, 676), (286, 662), (266, 638)]
    polygon(grin, WHITE)
    polyline(grin + [grin[0]], 8, NAVY)
    for x in (316, 362, 408):
        line(x, 604, x - 3, 668, 5, C("#b7d8e6"))
    arc(357, 596, 92, 52, 18, 162, 5, C("#b7d8e6"))
    arc(252, 606, 16, 20, 300, 60, 7, NAVY); arc(462, 600, 16, 20, 120, 240, 7, NAVY)
    # sweat drops flying
    for cx, cy, s in [(196, 470, 24), (168, 560, 19), (508, 470, 20), (150, 660, 16)]:
        drop(cx, cy, s, C("#57c8f2"))
    # left stick arm holding his melting head steady
    polyline([(200, 764), (126, 664), (212, 588)], 15, C("#7a4a21"))
    for fx, fy in [(216, 538), (244, 550), (254, 580)]:
        line(212, 588, fx, fy, 10, C("#7a4a21"))
    # right stick arm raised, handing the cone up toward the sun
    polyline([(500, 748), (566, 640), (566, 548)], 15, C("#7a4a21"))
    for fx, fy in [(548, 528), (586, 528)]:
        line(566, 552, fx, fy, 10, C("#7a4a21"))

    # ---- the cone being served (between snowman and sun) ----
    polygon([(522, 512), (612, 512), (567, 622)], C("#e8a856"))
    polyline([(522, 512), (612, 512), (567, 622), (522, 512)], 7, C("#a86a24"))
    for i in range(-2, 3):
        line(567 + i * 20 - 26, 516, 567 + i * 8 + 18, 600, 4, C("#c07f33"))
        line(567 + i * 20 + 26, 516, 567 + i * 8 - 18, 600, 4, C("#c07f33"))
    circle(567, 478, 58, C("#ff8fab"))                    # pink scoop
    ellipse_ring(567, 478, 58, 58, 6, C("#d95d84"))
    ellipse(540, 452, 22, 15, C("#ffc2d4"))
    drop(610, 528, 17, C("#ff8fab"))                      # scoop drip
    circle(567, 414, 17, C("#e63946")); ellipse_ring(567, 414, 17, 17, 5, NAVY)
    arc(567, 398, 14, 12, 250, 350, 6, C("#5a8f3e"))
    # the scoop is melting too: a second drip off its left side, a falling
    # pink drop below the cone tip, and a bright glint across the coin
    drop(528, 536, 14, C("#ff8fab"))
    drop(600, 618, 8, C("#ffb3c2"))
    drop(600, 652, 13, C("#ff8fab"))
    line(656, 532, 680, 510, 7, WHITE)
    circle(688, 524, 4, WHITE)

    # ---- ice-cream cart ----
    rect(596, 726, 248, 150, C("#ff5964"))
    rect(596, 726, 248, 34, WHITE)
    for i in range(5):
        rect(612 + i * 48, 726, 24, 34, C("#ff5964"))
    polyline([(596, 726), (844, 726), (844, 876), (596, 876), (596, 726)], 8, NAVY)
    ellipse(720, 812, 58, 40, WHITE)                     # cart badge scoop
    polygon([(692, 826), (748, 826), (720, 866)], C("#e8a856"))
    circle(720, 800, 30, C("#7fe0c3")); ellipse_ring(720, 800, 30, 30, 5, NAVY)
    for wx in (646, 796):                                 # wheels
        circle(wx, 896, 34, NAVY); circle(wx, 896, 20, C("#ffd23f"))
        circle(wx, 896, 7, NAVY)
    line(844, 770, 902, 742, 13, NAVY)                    # push handle
    # tubs of flavours on top
    for i, col in enumerate(["#ff8fab", "#7fe0c3", "#8a5a33", "#ffe066"]):
        tx = 622 + i * 58
        rect(tx, 686, 50, 42, C("#dfe9ee"))
        polyline([(tx, 686), (tx + 50, 686), (tx + 50, 728), (tx, 728), (tx, 686)], 5, NAVY)
        ellipse(tx + 25, 684, 28, 19, C(col))
        ellipse_ring(tx + 25, 684, 28, 19, 4, NAVY)
        circle(tx + 25, 668, 15, C(col))
    # stack of spare cones
    for i in range(3):
        polygon([(858, 700 - i * 16), (894, 700 - i * 16), (876, 756 - i * 16)], C("#e8a856"))
        polyline([(858, 700 - i * 16), (894, 700 - i * 16), (876, 756 - i * 16)], 5, C("#a86a24"))

    # ---- beach dressing ----
    starfish(112, 952, 44, C("#ff9d5c"))
    starfish(930, 972, 36, C("#ff7d9c"))
    ellipse(908, 856, 34, 24, C("#fff1f6")); ellipse_ring(908, 856, 34, 24, 5, C("#e58bb0"))
    for i in range(-2, 3):
        line(908, 874, 908 + i * 13, 840, 4, C("#e58bb0"))
    polygon([(70, 800), (140, 800), (130, 876), (80, 876)], C("#2ec4b6"))  # bucket
    polyline([(70, 800), (140, 800), (130, 876), (80, 876), (70, 800)], 6, NAVY)
    arc(105, 800, 36, 30, 180, 360, 7, NAVY)
    ellipse(105, 800, 36, 11, C("#ffe3a3"))

def main():
    draw()
    # box-downscale SS x SS -> 1024x1024
    ow = oh = 1024
    raw = bytearray()
    for y in range(oh):
        raw.append(0)
        for x in range(ow):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * W + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", ow, oh, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(png)
    os.chmod(OUT, 0o644)

if __name__ == "__main__":
    main()
