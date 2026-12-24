import math, random
from data_trams import TRAMS, TWO_CAB_TRAMS, NO_SME_TRAMS
from data_cities import CITIES
from data_news import NEWS_EVENTS
from i18n import tr

def get_stations(s):
    st = dict(CITIES[s["city"]]["stations"])
    st.update(s.get("custom_stations", {}))
    return st

def get_track_dist_km(s: dict, a: str, b: str, st: dict = None) -> float:
    """Расстояние между станциями a и b, км (минимум 1.2).

    ``st`` — необязательный уже полученный словарь станций, чтобы не
    копировать его повторно в циклах (например, в total_km).
    """
    if st is None:
        st = get_stations(s)
    _, x1, y1, _ = st[a]; _, x2, y2, _ = st[b]
    return round(max(1.2, math.hypot(x2 - x1, y2 - y1) / 110.0), 1)

def total_km(s: dict) -> float:
    """Суммарная длина построенных путей, км (станции берутся один раз)."""
    st = get_stations(s)
    return round(sum(get_track_dist_km(s, a, b, st) for a, b in s["built_tracks"]
                     if a in st and b in st), 1)

def can_route_turnaround(s, route):
    stops = route["stops"]
    if len(stops) < 2: return False
    assigned = route.get("assigned", {})
    if not assigned: return False
    ta = set(s.get("turnarounds", []))
    if stops[0] in ta and stops[-1] in ta: return True
    return all(k in TWO_CAB_TRAMS for k in assigned)

def get_assigned_counts(s):
    used = {}
    for r in s["routes"]:
        for k, cnt in r.get("assigned", {}).items():
            used[k] = used.get(k, 0) + cnt
    return used

def start_fleet(year):
    if year < 1947: return {"13": 8}
    if year < 1951: return {"29": 8}
    if year < 1955: return {"26": 8}
    if year < 1958: return {"27": 8}
    if year < 1963: return {"30": 8}
    if year < 1966: return {"31": 8}
    if year < 1969: return {"1": 8}
    if year < 1970: return {"2": 8}
    return {"3": 5, "2": 3}

def new_state(city_id, year, settings):
    c = CITIES[city_id]
    is_grozny = (city_id == "grozny")
    diff = settings.get("difficulty", "normal")
    dmult = 1.0 if diff == "normal" else (1.5 if diff == "easy" else 0.7)
    fleet = {} if is_grozny else start_fleet(year)
    money = int((38000 if is_grozny else 20000) * dmult)
    turnarounds = []
    if not is_grozny:
        for r in c["start_routes"]:
            if r["stops"]:
                turnarounds += [r["stops"][0], r["stops"][-1]]
    turnarounds = list(set(turnarounds))
    main_model = next(iter(fleet), None)
    remaining = fleet.get(main_model, 0) if main_model else 0
    routes = []
    for r in c["start_routes"]:
        assigned = {}
        if main_model and remaining > 0:
            take = min(2, remaining)
            assigned[main_model] = take
            remaining -= take
        routes.append({
            "name": r["name"], "stops": list(r["stops"]), "color": r["color"],
            "assigned": assigned, "trams": sum(assigned.values()), "sme": False,
        })
    return {
        "version": "1.5.2", "city": city_id, "year": year, "month": 1, "day": 1,
        "money": money, "rep": 65, "fleet": fleet,
        "built_tracks": [list(p) for p in c["start_tracks"]],
        "routes": routes, "turnarounds": turnarounds,
        "mayor": 15 if year >= 1991 else 0, "guards": 2,
        "sub_lvl": 1, "trk_lvl": 1, "plt_lvl": 0,
        "low_floor": False, "async_motors": False, "godmode": False,
        "tisu": False, "sleeperless": False, "dedicated_lanes": False,
        "news_key": "welcome", "news_mod": "none", "won": False,
        "difficulty": diff, "story": settings.get("story", True),
        "mayor_phase": 0,
    }

def calc_economy(s):
    risks = {1: 20, 2: 14, 3: 8, 4: 4, 5: 1}
    total_trams = sum(s["fleet"].values())
    km = total_km(s)
    st = get_stations(s)
    built = {frozenset(p) for p in s["built_tracks"]}
    working = 0; total_cap = 0; covered = set()
    has_sme = any(r.get("sme") for r in s["routes"])
    for r in s["routes"]:
        assigned = r.get("assigned", {})
        if sum(assigned.values()) <= 0: continue
        if not can_route_turnaround(s, r): continue
        valid = [r["stops"][0]]
        for i in range(len(r["stops"]) - 1):
            if frozenset([r["stops"][i], r["stops"][i + 1]]) in built:
                valid.append(r["stops"][i + 1])
            else:
                break
        if len(valid) >= 2:
            covered.update(valid)
            sme_m = 1.10 if r.get("sme") else 1.0
            for k, cnt in assigned.items():
                if k not in TRAMS: continue
                real = min(cnt, s["fleet"].get(k, 0))
                working += cnt
                total_cap += int(TRAMS[k][2] * real * sme_m)
    active = min(total_trams, working)
    base_pax = sum(st[x][3] for x in covered if x in st)
    n = s.get("news_mod", "none")
    bonus = 100 if n == "gensec_ride" else (70 if n == "gup_auto_bankrupt" else (50 if n == "gup_trolley_bankrupt" else 0))
    pax_mult_n = 1.5 if n == "ussr_best" else 1.0
    total_pax = int((base_pax + bonus) * pax_mult_n) if active > 0 else 0
    cap = int(total_cap * (1.10 if s["low_floor"] else 1.0))
    elec = 1.10 if n == "elec_up" else 1.0
    tisu = 0.85 if s.get("tisu") else 1.0
    sleep = 0.90 if s.get("sleeperless") else 1.0
    upkeep_sum = 0
    for k, v in s["fleet"].items():
        if k in TRAMS and v > 0:
            upkeep_sum += TRAMS[k][4] * v
    upkeep = int(upkeep_sum * (0.75 if s["async_motors"] else 1.0) * tisu * sleep * elec) + s["guards"] * 250
    eff = min(1.0, km / max(1.0, active * 2.2))
    pax_mult = 1.0 + total_pax / 1200.0
    news_inc = 1.20 if n == "boom" else (0.90 if n == "comp" else 1.0)
    ded = 1.15 if s.get("dedicated_lanes") else 1.0
    income = int(cap * 6.5 * eff * pax_mult * news_inc * ded * (1.0 + s["plt_lvl"] * 0.05) * (s["rep"] / 50))
    sr = risks.get(int(s["sub_lvl"]), 1)
    trk = risks.get(int(s["trk_lvl"]), 1)
    if s.get("sleeperless"):
        trk = max(1, trk - 2)
    if has_sme:
        sr = max(1, sr - 1)
        trk = max(1, trk - 1)
    return income, upkeep, sr, trk, total_trams, active, total_pax

def news_text(s):
    key = s.get("news_key", "welcome")
    if key == "welcome":
        c = CITIES.get(s["city"], {})
        cname = c.get("name") or tr(f"city.{s['city']}.name")
        if cname == f"city.{s['city']}.name":
            cname = s["city"]
        return tr("welcome", city=cname, year=s["year"])
    return tr(f"news.{key}")

def mayor_phase(m):
    if m < 30: return 0
    if m < 60: return 1
    if m < 90: return 2
    return 3

def apply_cheat(s: dict, code: str) -> str:
    """Применить классический чит-код к состоянию игры ``s`` (мутирует его).

    Коды вводятся латиницей, регистр и пробелы по краям не важны:
      * mm95   — +50 000 рублей в кассу;
      * tatra  — +4 вагона Tatra T3SU и +2 вагона ЛВС-86Т;
      * mervse — давление мэра 0%, любовь жителей 100%;
      * iddqd  — переключить бессмертие (godmode);
      * vityaz — +2 вагона «Витязь-М» (71-931М);
      * year   — перемотка времени на +5 лет (открывает новые модели).

    Возвращает сообщение для игрового лога. Неизвестный код не меняет
    состояние. Совместимо с модами: выданные вагоны хранятся в ``fleet``
    по строковым ID, как при обычной покупке.
    """
    code = code.strip().lower()
    if code == "mm95":
        s["money"] += 50000
        return "💰 [ЧИТ] +50 000 руб.!"
    if code == "tatra":
        s["fleet"]["3"] = s["fleet"].get("3", 0) + 4
        s["fleet"]["7"] = s["fleet"].get("7", 0) + 2
        return "🚋 [ЧИТ] +4 Tatra T3SU и +2 ЛВС-86Т!"
    if code == "mervse":
        s["mayor"] = 0
        s["rep"] = 100
        return "🏛️ [ЧИТ] Мэр в отставке! Любовь 100%!"
    if code == "iddqd":
        s["godmode"] = not s.get("godmode", False)
        return f"👑 [ЧИТ] Бессмертие: {'ВКЛ' if s['godmode'] else 'ВЫКЛ'}"
    if code == "vityaz":
        s["fleet"]["11"] = s["fleet"].get("11", 0) + 2
        return "🚄 [ЧИТ] В депо прибыли 2 новеньких «Витязь-М»!"
    if code == "year":
        s["year"] += 5
        return f"⏩ [ЧИТ] Перемотка времени! Наступил {s['year']} год."
    return "❓ Неизвестный код."
