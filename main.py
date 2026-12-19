"""Night Shift Operator mission patch: a crescent moon wearing an operator
headset, drawn as a bold retro screen-print emblem. Stdlib only."""
import math
import os
import struct
import zlib
from pathlib import Path

S = 2
W = 1024 * S
NAVY = (8, 24, 52)
INNER = (13, 44, 78)
CREAM = (250, 231, 184)
ORANGE = (244, 124, 32)
RED = (214, 48, 49)
TEAL = (24, 160, 166)
DARK = (10, 30, 58)
px = bytearray(bytes(NAVY) * W * W)


def span(y, x0, x1, c):
    y = int(round(y * S))
    if y < 0 or y >= W:
        return
    a = max(0, int(round(x0 * S)))
    b = min(W - 1, int(round(x1 * S)))
    if b < a:
        return
    i = (y * W + a) * 3
    px[i:i + (b - a + 1) * 3] = bytes(c) * (b - a + 1)


def rect(x0, y0, x1, y1, c):
    y = y0
    while y <= y1:
        span(y, x0, x1, c)
        y += 0.5


def ellipse(cx, cy, rx, ry, c):
    y = cy - ry
    while y <= cy + ry:
        t = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1 - t * t))
        span(y, cx - dx, cx + dx, c)
        y += 0.5


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, r, thick, c):
    y = cy - r
    while y <= cy + r:
        t = (y - cy) / r
        dx = r * math.sqrt(max(0.0, 1 - t * t))
        ri = r - thick
        if abs(y - cy) < ri:
            ti = (y - cy) / ri
            di = ri * math.sqrt(max(0.0, 1 - ti * ti))
            span(y, cx - dx, cx - di, c)
            span(y, cx + di, cx + dx, c)
        else:
            span(y, cx - dx, cx + dx, c)
        y += 0.5


def stamp_line(x0, y0, x1, y1, r, c):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
    for i in range(n + 1):
        t = i / n
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, c)


def arc(cx, cy, r, a0, a1, thick, c):
    n = max(8, int(abs(a1 - a0) * r / 3))
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        circle(cx + r * math.cos(a), cy + r * math.sin(a), thick / 2, c)


def polygon(points, c):
    ys = [p[1] for p in points]
    y = min(ys)
    while y <= max(ys):
        hits = []
        for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                hits.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        hits.sort()
        for i in range(0, len(hits) - 1, 2):
            span(y, hits[i], hits[i + 1], c)
        y += 0.5


def sparkle(cx, cy, r, c):
    w = r * 0.22
    polygon([(cx, cy - r), (cx + w, cy - w), (cx + r, cy), (cx + w, cy + w),
             (cx, cy + r), (cx - w, cy + w), (cx - r, cy), (cx - w, cy - w)], c)


GLYPHS = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    " ": ["00000"] * 7,
}


def text(s, cx, cy, unit, c):
    width = (len(s) * 6 - 1) * unit
    x = cx - width / 2
    y = cy - 3.5 * unit
    for ch in s:
        for row, line in enumerate(GLYPHS[ch]):
            for col, bit in enumerate(line):
                if bit == "1":
                    rect(x + col * unit, y + row * unit,
                         x + (col + 1) * unit, y + (row + 1) * unit, c)
        x += 6 * unit


def draw():
    # sparse stars on the navy ground
    for i in range(90):
        x = (i * 173 + 41) % 1024
        y = (i * 271 + 67) % 1024
        if math.hypot(x - 512, y - 462) > 455:
            circle(x, y, 3 if i % 5 else 5, (90, 120, 165))
    # patch body with stitched ring
    circle(512, 462, 440, CREAM)
    circle(512, 462, 404, INNER)
    for i in range(56):
        a = math.radians(i * 360 / 56)
        if i % 2 == 0:
            circle(512 + 422 * math.cos(a), 462 + 422 * math.sin(a), 7, ORANGE)
    # halftone dots low inside the patch
    for row in range(4):
        for col in range(14):
            x = 250 + col * 40 + (20 if row % 2 else 0)
            y = 690 + row * 26
            if math.hypot(x - 512, y - 462) < 385:
                circle(x, y, 5, (28, 74, 112))
    # crescent moon, offset shadow first
    circle(472, 452, 295, (10, 62, 84))
    circle(607, 382, 255, INNER)
    circle(455, 435, 295, CREAM)
    circle(590, 365, 255, INNER)
    # craters on the thick limb
    circle(268, 585, 30, (238, 205, 145))
    circle(300, 300, 22, (238, 205, 145))
    circle(235, 445, 16, (238, 205, 145))
    # headset: headband over the moon, ear cup, boom mic
    arc(455, 435, 312, 168, 342, 36, ORANGE)
    arc(455, 435, 312, 168, 342, 14, RED)
    circle(742, 300, 34, ORANGE)
    circle(742, 300, 18, TEAL)
    circle(238, 478, 86, TEAL)
    circle(238, 478, 86 - 18, ORANGE)
    circle(238, 478, 40, CREAM)
    circle(238, 478, 18, RED)
    # boom mic curving to the mouth, red tip
    pts = [(285, 540), (330, 588), (390, 626), (460, 648), (528, 642)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        stamp_line(x0, y0, x1, y1, 13, DARK)
    circle(545, 640, 34, RED)
    circle(545, 640, 34 - 12, ORANGE)
    # one wide-awake AI eye on the limb
    ellipse(352, 418, 62, 42, (255, 252, 240))
    circle(366, 418, 27, ORANGE)
    circle(366, 418, 13, DARK)
    circle(375, 408, 6, (255, 255, 255))
    arc(352, 414, 62, 205, 335, 9, DARK)
    ellipse(322, 520, 34, 17, (246, 166, 96))
    arc(408, 528, 52, 25, 130, 11, DARK)
    # signal sparkles in the open sky of the crescent
    sparkle(735, 520, 58, ORANGE)
    sparkle(812, 392, 34, CREAM)
    sparkle(800, 610, 20, CREAM)
    circle(690, 430, 9, CREAM)
    circle(770, 700, 8, ORANGE)
    # 03:00 pill
    rect(407, 96, 617, 164, RED)
    circle(407, 130, 34, RED)
    circle(617, 130, 34, RED)
    text("03:00", 512, 130, 6, CREAM)
    # banner with the shift name in big block letters
    polygon([(112, 812), (168, 772), (168, 918), (112, 878)], (168, 36, 36))
    polygon([(912, 812), (856, 772), (856, 918), (912, 878)], (168, 36, 36))
    rect(152, 772, 872, 918, ORANGE)
    rect(152, 772, 872, 788, RED)
    rect(152, 902, 872, 918, RED)
    text("NIGHT SHIFT", 512, 848, 10, (255, 248, 226))


def png_bytes():
    draw()
    out = bytearray()
    for y in range(1024):
        out.append(0)
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for k in range(3):
                out.append((px[i0 + k] + px[i0 + 3 + k] +
                            px[i1 + k] + px[i1 + 3 + k]) // 4)
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(out), 9)) +
            chunk(b"IEND", b""))


def main():
    dest = os.environ.get("ENTRY_OUT")
    if not dest:
        folder = os.environ.get("MAKEFUN_OUTPUT_DIR")
        dest = str(Path(folder) / "entry.png") if folder else "/output/entry.png"
    path = Path(dest)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(png_bytes())
    except OSError:
        Path("entry.png").write_bytes(png_bytes())
    print("wrote", dest)


if __name__ == "__main__":
    main()
