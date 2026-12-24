# saves.py — Tram Tycoon v1.5.2
"""Управление сохранениями: слоты, список, загрузка с миграцией.

Автосохранение (цепочка SAVE_FILES в main.py) не меняется; слоты — это
дополнительные файлы ``tram_tycoon_slot_<имя>.json`` рядом с игрой.
"""
import glob
import json
import os
import re

from core import get_stations
from data_cities import CITIES

SAVE_GLOB = "tram_tycoon*.json"
SLOT_PREFIX = "tram_tycoon_slot_"

# Значения по умолчанию для старых сохранений (миграция v1.5.0 → v1.5.2).
MIGRATION_DEFAULTS = [
    ("turnarounds", []), ("custom_stations", {}),
    ("difficulty", "normal"), ("story", True),
    ("mayor_phase", 0), ("won", False),
    ("sub_lvl", 1), ("trk_lvl", 1), ("plt_lvl", 0),
    ("low_floor", False), ("async_motors", False), ("godmode", False),
    ("tisu", False), ("sleeperless", False), ("dedicated_lanes", False),
    ("news_key", "welcome"), ("news_mod", "none"),
    ("mayor", 0), ("guards", 2), ("rep", 65), ("money", 20000),
    ("built_tracks", []), ("routes", []), ("fleet", {}),
]


def sanitize_slot_name(name: str) -> str:
    """Имя слота → безопасный фрагмент имени файла (буквы/цифры/_/-, ≤40)."""
    name = (name or "").strip()
    name = re.sub(r"[^\w\- ]+", "", name, flags=re.UNICODE)
    name = re.sub(r"\s+", "_", name).strip("_")
    return name[:40]


def slot_path(base_dir: str, name: str) -> str:
    """Путь файла слота; ValueError, если имя пустое после очистки."""
    safe = sanitize_slot_name(name)
    if not safe:
        raise ValueError("empty slot name")
    return os.path.join(base_dir, f"{SLOT_PREFIX}{safe}.json")


def list_saves(base_dir: str) -> list:
    """Список сохранений (новые сверху): path, name, city, year, money, mtime.

    Нечитаемые и повреждённые файлы молча пропускаются.
    """
    out = []
    for path in glob.glob(os.path.join(base_dir, SAVE_GLOB)):
        try:
            with open(path, encoding="utf-8") as f:
                s = json.load(f)
            if not isinstance(s, dict) or "city" not in s:
                continue
            out.append({
                "path": path, "name": os.path.basename(path),
                "city": s.get("city", "?"), "year": s.get("year", "?"),
                "money": s.get("money", 0), "mtime": os.path.getmtime(path),
            })
        except Exception:
            continue
    out.sort(key=lambda d: d["mtime"], reverse=True)
    return out


def load_save(path: str) -> dict:
    """Загрузить состояние: миграция умолчаний + очистка битых путей.

    Пути с несуществующими станциями (баг данных Твери в v1.5.1) удаляются,
    чтобы мусор не жил в сохранении вечно.
    """
    with open(path, encoding="utf-8") as f:
        s = json.load(f)
    if not isinstance(s, dict):
        raise ValueError("bad save format")
    for k, v in MIGRATION_DEFAULTS:
        s.setdefault(k, v)
    if s.get("city") in CITIES:
        st = get_stations(s)
        s["built_tracks"] = [list(p) for p in s["built_tracks"]
                             if isinstance(p, (list, tuple)) and len(p) == 2
                             and p[0] in st and p[1] in st]
    return s
