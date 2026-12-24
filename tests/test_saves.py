"""Unit-тесты управления сохранениями (saves.py)."""
import json
import os
import tempfile
import time
import unittest

from saves import list_saves, load_save, sanitize_slot_name, slot_path


class SlotNameTests(unittest.TestCase):
    """Очистка имён слотов от опасных символов."""

    def test_spaces_and_punctuation(self) -> None:
        self.assertEqual(sanitize_slot_name("  My Save 1! "), "My_Save_1")

    def test_path_traversal_stripped(self) -> None:
        self.assertEqual(sanitize_slot_name("../../evil"), "evil")

    def test_unicode_letters_kept(self) -> None:
        self.assertEqual(sanitize_slot_name("Тверь 1995"), "Тверь_1995")

    def test_empty_and_length_limit(self) -> None:
        self.assertEqual(sanitize_slot_name("!!!"), "")
        self.assertEqual(len(sanitize_slot_name("x" * 100)), 40)

    def test_slot_path(self) -> None:
        p = slot_path("/game", "test 1")
        self.assertEqual(p, os.path.join("/game", "tram_tycoon_slot_test_1.json"))
        with self.assertRaises(ValueError):
            slot_path("/game", "???")


class ListSavesTests(unittest.TestCase):
    """Список сохранений: только валидные, новые сверху."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = self.tmp.name

    def _write(self, name: str, data, mtime: float = None) -> str:
        path = os.path.join(self.dir, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        if mtime is not None:
            os.utime(path, (mtime, mtime))
        return path

    def test_lists_and_sorts(self) -> None:
        old = self._write("tram_tycoon_v1.5.0.json",
                          {"city": "tver", "year": 1990, "money": 100}, mtime=1000)
        new = self._write("tram_tycoon_slot_test.json",
                          {"city": "spb_old", "year": 2000, "money": 500}, mtime=2000)
        self._write("tram_tycoon_broken.json", {"no_city": True})
        with open(os.path.join(self.dir, "tram_tycoon_bad.json"), "w") as f:
            f.write("{not json")
        self._write("settings.json", {"language": "ru"})  # не сохранение
        saves = list_saves(self.dir)
        self.assertEqual([s["path"] for s in saves], [new, old])
        self.assertEqual(saves[0]["city"], "spb_old")
        self.assertEqual(saves[1]["money"], 100)

    def test_empty_dir(self) -> None:
        self.assertEqual(list_saves(self.dir), [])


class LoadSaveTests(unittest.TestCase):
    """Миграция старых сохранений и очистка битых путей."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "tram_tycoon_v1.5.0.json")

    def _write(self, data: dict) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def test_defaults_added(self) -> None:
        self._write({"city": "tver", "year": 1995, "month": 1, "day": 1})
        s = load_save(self.path)
        self.assertEqual(s["godmode"], False)
        self.assertEqual(s["guards"], 2)
        self.assertEqual(s["fleet"], {})

    def test_bad_tracks_removed(self) -> None:
        self._write({"city": "tver", "year": 1995, "month": 1, "day": 1,
                     "built_tracks": [["mig", "vag"], ["mos", "lom"], ["x", "y"]]})
        s = load_save(self.path)
        self.assertEqual(s["built_tracks"], [["mig", "vag"]])

    def test_custom_stations_respected(self) -> None:
        self._write({"city": "tver", "year": 1995, "month": 1, "day": 1,
                     "custom_stations": {"my": ("Моя", 10, 10, 50)},
                     "built_tracks": [["mig", "my"]]})
        s = load_save(self.path)
        self.assertEqual(s["built_tracks"], [["mig", "my"]])

    def test_unknown_city_keeps_tracks(self) -> None:
        self._write({"city": "mod_city_gone", "year": 1995, "month": 1, "day": 1,
                     "built_tracks": [["a", "b"]]})
        s = load_save(self.path)
        self.assertEqual(s["built_tracks"], [["a", "b"]])


if __name__ == "__main__":
    unittest.main()
