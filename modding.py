# modding.py — Tram Tycoon v1.5.2
"""Загрузка модов из JSON с валидацией и диагностикой ошибок.

Формат мода (все ключи необязательны):
  {"trams": {id: [имя, цена, вместимость, надёжность, расход, год, цвет,
                two_cab?, no_sme?]},
   "cities": {id: {...карта...}},
   "lengths": {id: длина_кузова_в_пикселях}}
"""
import json, os, glob, sys, copy
import data_trams, data_cities

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODS_DIR = os.path.join(BASE_DIR, "mods")

_BASE_TRAMS = copy.deepcopy(data_trams.TRAMS)
_BASE_TWO_CAB = set(data_trams.TWO_CAB_TRAMS)
_BASE_NO_SME = set(data_trams.NO_SME_TRAMS)
_BASE_CITIES = copy.deepcopy(data_cities.CITIES)
_BASE_LENGTHS = copy.deepcopy(data_trams.TRAM_LENGTHS)


def _validate_tram(vals: list) -> bool:
    """Трамвай: минимум 7 полей, имя-строка, числа в полях 1..5, цвет-строка."""
    if len(vals) < 7:
        return False
    if not isinstance(vals[0], str) or not isinstance(vals[6], str):
        return False
    return all(isinstance(v, (int, float)) and not isinstance(v, bool)
               for v in vals[1:6])


def _validate_city(c: dict) -> bool:
    """Карта: словарь со stations (словарь), start_tracks и start_routes (списки)."""
    return (isinstance(c, dict)
            and isinstance(c.get("stations"), dict)
            and isinstance(c.get("start_tracks"), list)
            and isinstance(c.get("start_routes"), list))


def load_mods() -> list:
    """Перечитать моды из MODS_DIR поверх базовых данных.

    Возвращает список сообщений об ошибках (пустой, если всё загружено).
    Некорректные записи пропускаются, не ломая остальные моды и игру.
    """
    errors = []
    data_trams.TRAMS.clear()
    data_trams.TRAMS.update(copy.deepcopy(_BASE_TRAMS))
    data_trams.TWO_CAB_TRAMS.clear()
    data_trams.TWO_CAB_TRAMS.update(_BASE_TWO_CAB)
    data_trams.NO_SME_TRAMS.clear()
    data_trams.NO_SME_TRAMS.update(_BASE_NO_SME)
    data_trams.TRAM_LENGTHS.clear()
    data_trams.TRAM_LENGTHS.update(copy.deepcopy(_BASE_LENGTHS))
    data_cities.CITIES.clear()
    data_cities.CITIES.update(copy.deepcopy(_BASE_CITIES))

    os.makedirs(MODS_DIR, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(MODS_DIR, "*.json"))):
        fname = os.path.basename(path)
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:
            errors.append(f"{fname}: не читается ({e})")
            continue
        if not isinstance(data, dict):
            errors.append(f"{fname}: ожидался JSON-объект")
            continue
        if "trams" in data:
            if not isinstance(data["trams"], dict):
                errors.append(f"{fname}: 'trams' должен быть объектом")
            else:
                for k, v in data["trams"].items():
                    k = str(k)
                    vals = list(v) if isinstance(v, (list, tuple)) else []
                    if not _validate_tram(vals):
                        errors.append(f"{fname}: трамвай '{k}' отклонён "
                                      f"(нужно 7+ полей: имя, 5 чисел, цвет)")
                        continue
                    two_cab = vals[7] if len(vals) > 7 else False
                    no_sme = vals[8] if len(vals) > 8 else False
                    data_trams.TRAMS[k] = tuple(vals[:7])
                    if two_cab:
                        data_trams.TWO_CAB_TRAMS.add(k)
                    else:
                        data_trams.TWO_CAB_TRAMS.discard(k)
                    if no_sme:
                        data_trams.NO_SME_TRAMS.add(k)
                    else:
                        data_trams.NO_SME_TRAMS.discard(k)
        if "cities" in data:
            if not isinstance(data["cities"], dict):
                errors.append(f"{fname}: 'cities' должен быть объектом")
            else:
                for k, v in data["cities"].items():
                    if not _validate_city(v):
                        errors.append(f"{fname}: город '{k}' отклонён "
                                      f"(нужны stations, start_tracks, start_routes)")
                        continue
                    data_cities.CITIES[k] = copy.deepcopy(v)
        if "lengths" in data:
            if not isinstance(data["lengths"], dict):
                errors.append(f"{fname}: 'lengths' должен быть объектом")
            else:
                for k, v in data["lengths"].items():
                    if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
                        data_trams.TRAM_LENGTHS[str(k)] = int(v)
                    else:
                        errors.append(f"{fname}: длина '{k}' должна быть числом > 0")
    return errors


def save_city_mod(city_id, city_data):
    os.makedirs(MODS_DIR, exist_ok=True)
    path = os.path.join(MODS_DIR, f"user_{city_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"cities": {city_id: city_data}}, f, ensure_ascii=False, indent=2)
    data_cities.CITIES[city_id] = city_data
    return path
