# make_icon.py — генератор иконки Tram Tycoon v1.5.0 (чистый Python)
import math, struct, zlib, os

W = 512  # рисуем 512x512, затем уменьшаем для сглаживания
buf = bytearray(W * W * 4)

def hex_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

def set_px(x, y, r, g, b, a=255):
    if 0 <= x < W and 0 <= y < W:
        i = (y * W + x) * 4
        buf[i] = r; buf[i+1] = g; buf[i+2] = b; buf[i+3] = a

def fill_poly(pts, color, alpha=255):
    r, g, b = hex_rgb(color) if isinstance(color, str) else color
    ys = [p[1] for p in pts]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(W - 1, int(math.ceil(max(ys))))
    n = len(pts)
    for y in range(y0, y1 + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                t = (yc - y1p) / (y2p - y1p)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.ceil(xs[i] - 0.5)))
            xb = min(W - 1, int(math.floor(xs[i+1] - 0.5)))
            for x in range(xa, xb + 1):
                set_px(x, y, r, g, b, alpha)

def rounded_rect(x0, y0, x1, y1, rad, color, seg=12):
    pts = []
    # top-left
    for i in range(seg + 1):
        a = math.pi + (math.pi / 2) * (i / seg)
        pts.append((x0 + rad + math.cos(a) * rad, y0 + rad + math.sin(a) * rad))
    # top-right
    for i in range(seg + 1):
        a = 1.5 * math.pi + (math.pi / 2) * (i / seg)
        pts.append((x1 - rad + math.cos(a) * rad, y0 + rad + math.sin(a) * rad))
    # bottom-right
    for i in range(seg + 1):
        a = 0 + (math.pi / 2) * (i / seg)
        pts.append((x1 - rad + math.cos(a) * rad, y1 - rad + math.sin(a) * rad))
    # bottom-left
    for i in range(seg + 1):
        a = 0.5 * math.pi + (math.pi / 2) * (i / seg)
        pts.append((x0 + rad + math.cos(a) * rad, y1 - rad + math.sin(a) * rad))
    fill_poly(pts, color)

def circle(cx, cy, r, color, seg=48):
    pts = [(cx + math.cos(2 * math.pi * i / seg) * r,
            cy + math.sin(2 * math.pi * i / seg) * r) for i in range(seg)]
    fill_poly(pts, color)

def thick_line(x1, y1, x2, y2, width, color):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L * width / 2, dx / L * width / 2
    fill_poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
               (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)

# ---------- ФОН / ЗНАЧОК ----------
rounded_rect(16, 16, 496, 496, 112, "#f57c20")      # внешняя оранжевая рамка
rounded_rect(30, 30, 482, 482, 98, "#f9e2af")       # тонкая золотая линия
rounded_rect(40, 40, 472, 472, 90, "#141824")       # тёмная подложка
circle(256, 260, 175, "#1b2333")                    # лёгкий фон-ореол

# ---------- РЕЛЬСЫ И ШПАЛЫ (ИДУТ НА ПРЯМУЮ) ----------
def gauge(y):
    # ширина колеи в перспективе: сверху 42, снизу 96
    return 42 + (y - 335) * (96 - 42) / (468 - 335)

def sleeper(y, thick):
    g = gauge(y)
    xl, xr = 256 - g, 256 + g
    ext = 18 + (y - 335) * 0.14
    fill_poly([(xl - ext, y - thick / 2), (xr + ext, y - thick / 2),
               (xr + ext + 2, y + thick / 2), (xl - ext - 2, y + thick / 2)], "#4a3b31")
    fill_poly([(xl - ext, y - thick / 2), (xr + ext, y - thick / 2),
               (xr + ext, y - thick / 2 + 3), (xl - ext, y - thick / 2 + 3)], "#6b5747")

for sy, st in [(348, 6), (364, 7), (384, 8), (408, 10), (436, 12), (462, 15)]:
    sleeper(sy, st)

def rail(side):
    pts = []
    for y in range(335, 469, 6):
        g = gauge(y)
        w = 6 + (y - 335) * 0.075
        cx = 256 + side * g
        pts.append((cx, y - w / 2))
    for y in range(468, 334, -6):
        g = gauge(y)
        w = 6 + (y - 335) * 0.075
        cx = 256 + side * g
        pts.append((cx, y + w / 2))
    fill_poly(pts, "#343a40")
    # блик рельса
    pts2 = []
    for y in range(336, 467, 8):
        g = gauge(y)
        w = (6 + (y - 335) * 0.075) * 0.45
        cx = 256 + side * g
        pts2.append((cx, y - w / 2))
    for y in range(466, 335, -8):
        g = gauge(y)
        w = (6 + (y - 335) * 0.075) * 0.45
        cx = 256 + side * g
        pts2.append((cx, y + w / 2))
    fill_poly(pts2, "#ced4da")

rail(-1)
rail(1)

# ---------- ПАНТОГРАФ ----------
thick_line(198, 128, 256, 100, 7, "#adb5bd")
thick_line(314, 128, 256, 100, 7, "#adb5bd")
thick_line(256, 100, 190, 72, 7, "#adb5bd")
thick_line(256, 100, 322, 72, 7, "#adb5bd")
thick_line(176, 66, 336, 66, 10, "#e9ecef")
thick_line(176, 70, 336, 70, 4, "#495057")
thick_line(176, 66, 164, 75, 6, "#e9ecef")
thick_line(336, 66, 348, 75, 6, "#e9ecef")
circle(256, 100, 6, "#dee2e6")
# изоляторы на крыше
rounded_rect(200, 122, 214, 136, 4, "#f9e2af")
rounded_rect(298, 122, 312, 136, 4, "#f9e2af")

# ---------- КРЫША ----------
rounded_rect(148, 128, 364, 162, 18, "#2d333b")
rounded_rect(154, 130, 358, 141, 8, "#f9e2af")

# ---------- КУЗОВ ----------
# основная красно-жёлтая часть (с сужением книзу)
fill_poly([(136, 156), (376, 156), (368, 305), (354, 330),
           (158, 330), (144, 305)], "#d62828")
# боковые тени
fill_poly([(136, 156), (156, 156), (162, 330), (158, 330), (144, 305)], "#a4161a")
fill_poly([(376, 156), (356, 156), (350, 330), (354, 330), (368, 305)], "#a4161a")

# жёлтая полоса
fill_poly([(144, 258), (368, 258), (366, 294), (146, 294)], "#fcbf49")
fill_poly([(144, 258), (368, 258), (368, 264), (144, 264)], "#f9e2af")
fill_poly([(146, 288), (366, 288), (366, 294), (146, 294)], "#e09f3e")

# ---------- МАРШРУТНОЕ ТАБЛО ----------
rounded_rect(188, 146, 324, 170, 6, "#11111b")
fill_poly([(232, 153), (280, 153), (280, 158), (237, 158), (237, 162),
           (275, 162), (275, 167), (232, 167), (232, 162), (270, 162),
           (270, 158), (232, 158)], "#ffb703")  # цифра 5

# ---------- ЛОБОВЫЕ СТЁКЛА ----------
rounded_rect(146, 172, 366, 248, 14, "#161a22")
# левое стекло
rounded_rect(160, 180, 248, 240, 10, "#90e0ef")
fill_poly([(172, 180), (196, 180), (182, 240), (160, 240), (160, 222)], "#caf0f8")
fill_poly([(212, 180), (220, 180), (202, 240), (194, 240)], "#caf0f8")
# правое стекло
rounded_rect(264, 180, 352, 240, 10, "#90e0ef")
fill_poly([(276, 180), (300, 180), (286, 240), (264, 240), (264, 222)], "#caf0f8")
fill_poly([(316, 180), (324, 180), (306, 240), (298, 240)], "#caf0f8")
# дворники
thick_line(204, 238, 226, 204, 4, "#1b1f27")
thick_line(308, 238, 330, 204, 4, "#1b1f27")
# центральная стойка
rounded_rect(248, 174, 264, 246, 3, "#1b1f27")

# боковые зеркала
thick_line(136, 206, 120, 198, 5, "#2d333b")
rounded_rect(106, 184, 122, 216, 5, "#2d333b")
rounded_rect(109, 188, 119, 212, 3, "#90e0ef")
thick_line(376, 206, 392, 198, 5, "#2d333b")
rounded_rect(390, 184, 406, 216, 5, "#2d333b")
rounded_rect(393, 188, 403, 212, 3, "#90e0ef")

# габаритные огни
circle(156, 186, 7, "#ff9f1c")
circle(356, 186, 7, "#ff9f1c")
circle(156, 186, 3, "#fff3b0")
circle(356, 186, 3, "#fff3b0")

# ---------- НИЖНЯЯ ЧАСТЬ, ФАРЫ, БАМПЕР ----------
rounded_rect(150, 328, 362, 346, 8, "#22262e")
# фаркоп / сцепка
rounded_rect(236, 334, 276, 354, 6, "#1b1f27")
rounded_rect(248, 338, 264, 352, 4, "#adb5bd")

# фары
for cx in (180, 332):
    circle(cx, 310, 22, "#1b1f27")
    circle(cx, 310, 16, "#ffd166")
    circle(cx, 310, 11, "#fff3b0")
    circle(cx - 4, 306, 4, "#ffffff")
# центральная табличка
rounded_rect(224, 300, 288, 320, 5, "#22262e")
rounded_rect(230, 304, 282, 316, 3, "#495057")

# ---------- ЭКСПОРТ PNG / ICO ----------
def make_rgba(size):
    if size == W:
        return buf
    scale = W // size
    out = bytearray(size * size * 4)
    for y in range(size):
        for x in range(size):
            rs = gs = bs = as_ = 0
            for dy in range(scale):
                for dx in range(scale):
                    i = ((y * scale + dy) * W + (x * scale + dx)) * 4
                    a = buf[i+3]
                    rs += buf[i] * a
                    gs += buf[i+1] * a
                    bs += buf[i+2] * a
                    as_ += a
            n = scale * scale
            oi = (y * size + x) * 4
            if as_ == 0:
                out[oi:oi+4] = b"\x00\x00\x00\x00"
            else:
                out[oi] = rs // as_
                out[oi+1] = gs // as_
                out[oi+2] = bs // as_
                out[oi+3] = as_ // n
    return out

def png_bytes(size):
    rgba = make_rgba(size)
    raw = bytearray()
    for y in range(size):
        raw.append(0)
        raw.extend(rgba[y * size * 4:(y + 1) * size * 4])
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png

def write_png(path, size=256):
    with open(path, "wb") as f:
        f.write(png_bytes(size))

def write_ico(path, sizes=(256, 128, 64, 48, 32, 16)):
    entries = [(s, png_bytes(s)) for s in sizes]
    header = struct.pack("<HHH", 0, 1, len(entries))
    body = bytearray()
    offset = 6 + 16 * len(entries)
    for s, data in entries:
        w = 0 if s >= 256 else s
        h = 0 if s >= 256 else s
        body += struct.pack("<BBBBHHII", w, h, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    with open(path, "wb") as f:
        f.write(header + body + b"".join(d for _, d in entries))

if __name__ == "__main__":
    write_png("icon.png", 256)
    write_ico("icon.ico")
    print("Готово: icon.png и icon.ico созданы!")