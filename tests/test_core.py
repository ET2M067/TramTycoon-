"""Unit-тесты ядра: подсчёт километров и данные городов."""
import unittest

from core import get_track_dist_km, new_state, total_km
from data_cities import CITIES


class TotalKmTests(unittest.TestCase):
    """total_km считает только существующие станции и совпадает с попарным расчётом."""

    def setUp(self) -> None:
        self.s = new_state("tver", 1995, {"difficulty": "normal", "story": True})

    def test_matches_pairwise(self) -> None:
        expected = round(sum(get_track_dist_km(self.s, a, b)
                             for a, b in self.s["built_tracks"]), 1)
        self.assertEqual(total_km(self.s), expected)

    def test_ignores_unknown_stations(self) -> None:
        before = total_km(self.s)
        self.s["built_tracks"].append(["mos", "lom"])  # баг v1.5.1
        self.assertEqual(total_km(self.s), before)

    def test_stations_param_equivalent(self) -> None:
        from core import get_stations
        st = get_stations(self.s)
        a, b = self.s["built_tracks"][0]
        self.assertEqual(get_track_dist_km(self.s, a, b),
                         get_track_dist_km(self.s, a, b, st))


class CityDataTests(unittest.TestCase):
    """Целостность данных городов: все пути и маршруты ссылаются на станции."""

    def test_all_tracks_and_routes_valid(self) -> None:
        for cid, c in CITIES.items():
            st = set(c["stations"])
            for a, b in c["start_tracks"]:
                self.assertIn(a, st, f"{cid}: путь {a}-{b}")
                self.assertIn(b, st, f"{cid}: путь {a}-{b}")
            for r in c["start_routes"]:
                for stop in r["stops"]:
                    self.assertIn(stop, st, f"{cid}: маршрут {r['name']}")


if __name__ == "__main__":
    unittest.main()
