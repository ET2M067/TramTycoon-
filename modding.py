# modding.py — Tram Tycoon v1.5.1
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

def load_mods():
    data_trams.TRAMS.clear()
    data_trams.TRAMS.update(copy.deepcopy(_BASE_TRAMS))
    data_trams.TWO_CAB_TRAMS.clear()
    data_trams.TWO_CAB_TRAMS.update(_BASE_TWO_CAB)
    data_trams.NO_SME_TRAMS.clear()
    data_trams.NO_SME_TRAMS.update(_BASE_NO_SME)
    data_cities.CITIES.clear()
    data_cities.CITIES.update(copy.deepcopy(_BASE_CITIES))

    os.makedirs(MODS_DIR, exist_ok=True)
    for path in glob.glob(os.path.join(MODS_DIR, "*.json")):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            if "trams" in data:
                for k, v in data["trams"].items():
                    k = str(k)
                    vals = list(v)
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
                for k, v in data["cities"].items():
                    data_cities.CITIES[k] = v
        except Exception:
            pass

def save_city_mod(city_id, city_data):
    os.makedirs(MODS_DIR, exist_ok=True)
    path = os.path.join(MODS_DIR, f"user_{city_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"cities": {city_id: city_data}}, f, ensure_ascii=False, indent=2)
    data_cities.CITIES[city_id] = city_data
    return path