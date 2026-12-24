"""Unit-тесты валидации модов (modding.load_mods)."""
import json
import os
import tempfile
import unittest

import modding
import data_trams
import data_cities
from tram_render import tram_length


class LoadModsTests(unittest.TestCase):
    """Моды грузятся с валидацией; битые записи не ломают игру."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self._old_dir = modding.MODS_DIR
        modding.MODS_DIR = self.tmp.name
        self.addCleanup(self._restore)

    def _restore(self) -> None:
        modding.MODS_DIR = self._old_dir
        modding.load_mods()  # вернуть базовые данные

    def _mod(self, name: str, data) -> None:
        with open(os.path.join(self.tmp.name, name), "w", encoding="utf-8") as f:
            json.dump(data, f)

    def test_clean_dir_no_errors(self) -> None:
        self.assertEqual(modding.load_mods(), [])

    def test_valid_tram_mod(self) -> None:
        self._mod("t.json", {"trams": {"99": ["Тест", 1000, 100, 80, 200, 1990, "#fff"]}})
        errors = modding.load_mods()
        self.assertEqual(errors, [])
        self.assertEqual(data_trams.TRAMS["99"][0], "Тест")

    def test_short_tram_rejected(self) -> None:
        self._mod("t.json", {"trams": {"99": ["Тест", 1000, 100]}})
        errors = modding.load_mods()
        self.assertEqual(len(errors), 1)
        self.assertIn("t.json", errors[0])
        self.assertNotIn("99", data_trams.TRAMS)

    def test_non_numeric_tram_rejected(self) -> None:
        self._mod("t.json", {"trams": {"99": ["Тест", "дорого", 100, 80, 200, 1990, "#fff"]}})
        errors = modding.load_mods()
        self.assertEqual(len(errors), 1)
        self.assertNotIn("99", data_trams.TRAMS)

    def test_broken_json_does_not_kill_other_mods(self) -> None:
        with open(os.path.join(self.tmp.name, "bad.json"), "w") as f:
            f.write("{oops")
        self._mod("good.json", {"trams": {"98": ["Ок", 1, 2, 3, 4, 1990, "#000"]}})
        errors = modding.load_mods()
        self.assertEqual(len(errors), 1)
        self.assertIn("bad.json", errors[0])
        self.assertIn("98", data_trams.TRAMS)

    def test_bad_city_rejected(self) -> None:
        self._mod("c.json", {"cities": {"x": {"name": "Без станций"}}})
        errors = modding.load_mods()
        self.assertEqual(len(errors), 1)
        self.assertNotIn("x", data_cities.CITIES)

    def test_valid_city_loaded(self) -> None:
        city = {"stations": {"a": ("А", 0, 0, 10)},
                "start_tracks": [], "start_routes": []}
        self._mod("c.json", {"cities": {"x": city}})
        self.assertEqual(modding.load_mods(), [])
        self.assertIn("x", data_cities.CITIES)

    def test_lengths_mod(self) -> None:
        self._mod("l.json", {"lengths": {"99": 40, "bad": -5}})
        errors = modding.load_mods()
        self.assertEqual(len(errors), 1)
        self.assertEqual(data_trams.TRAM_LENGTHS["99"], 40)
        self.assertEqual(tram_length("99"), 40)

    def test_base_data_restored_on_reload(self) -> None:
        self._mod("t.json", {"trams": {"99": ["Тест", 1, 2, 3, 4, 1990, "#fff"]}})
        modding.load_mods()
        os.remove(os.path.join(self.tmp.name, "t.json"))
        modding.load_mods()
        self.assertNotIn("99", data_trams.TRAMS)


if __name__ == "__main__":
    unittest.main()
