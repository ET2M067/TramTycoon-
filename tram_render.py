import math
from data_trams import TRAMS, TWO_CAB_TRAMS, TRAM_LENGTHS

def tram_length(model_id: str) -> int:
    """Длина кузова в пикселях: сначала данные (в т.ч. из модов), затем эвристика."""
    length = TRAM_LENGTHS.get(model_id)
    if isinstance(length, (int, float)) and length > 0:
        return int(length)
    name = TRAMS.get(model_id, ("",))[0]
    if "3-секц" in name or "Невский" in name or "Лев" in name or "KT8D5" in name:
        return 34
    if "гармошка" in name or "челнок" in name or model_id in TWO_CAB_TRAMS:
        return 26
    return 20

def draw_tram(canvas, x, y, angle, color, model_id):
    L = tram_length(model_id); W = 8
    ca, sa = math.cos(angle), math.sin(angle)
    def pt(dx, dy): return (x + dx*ca - dy*sa, y + dx*sa + dy*ca)
    # тень
    sh = [pt(-L/2-1, -W/2-1), pt(L/2+1, -W/2-1), pt(L/2+1, W/2+1), pt(-L/2-1, W/2+1)]
    canvas.create_polygon(*[c for p in sh for c in p], fill="#111", outline="", tags="tram")
    # корпус
    body = [pt(-L/2, -W/2), pt(L/2, -W/2), pt(L/2, W/2), pt(-L/2, W/2)]
    canvas.create_polygon(*[c for p in body for c in p], fill=color, outline="#111", width=1, tags="tram")
    # крыша
    roof = [pt(-L/2+2, -W/2+1), pt(L/2-2, -W/2+1), pt(L/2-2, -W/2+2), pt(-L/2+2, -W/2+2)]
    canvas.create_polygon(*[c for p in roof for c in p], fill="#222", outline="", tags="tram")
    # окна
    n = max(3, int(L / 6))
    for i in range(n):
        wx = -L/2 + 4 + i * (L-8)/(n-1) if n > 1 else 0
        win = [pt(wx-1.5, -W/2+2.5), pt(wx+1.5, -W/2+2.5), pt(wx+1.5, W/2-2.5), pt(wx-1.5, W/2-2.5)]
        canvas.create_polygon(*[c for p in win for c in p], fill="#a8dadc", outline="", tags="tram")
    # двери (посередине)
    d = [pt(-1, -W/2+1), pt(1, -W/2+1), pt(1, W/2-1), pt(-1, W/2-1)]
    canvas.create_polygon(*[c for p in d for c in p], fill="#495057", outline="", tags="tram")
    # пантограф
    p1 = pt(0, -W/2); p2 = pt(0, -W/2 - 5)
    canvas.create_line(p1[0], p1[1], p2[0], p2[1], fill="#ccc", width=1, tags="tram")
    # фары
    for dx in (-L/2+2, L/2-2):
        f = pt(dx, 0)
        canvas.create_oval(f[0]-1.5, f[1]-1.5, f[0]+1.5, f[1]+1.5, fill="#ffe066", outline="", tags="tram")