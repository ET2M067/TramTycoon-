"""Unit-тесты классических чит-кодов (core.apply_cheat).

Запуск из корня репозитория:  python -m unittest discover -v
"""
import copy
import unittest

from core import apply_cheat, calc_economy, new_state


def make_state(**overrides) -> dict:
    """Минимальное состояние, достаточное для применения чит-кодов."""
    state = {
        "money": 1000, "fleet": {}, "mayor": 50, "rep": 60,
        "year": 1995, "godmode": False,
    }
    state.update(overrides)
    return state


class ApplyCheatTests(unittest.TestCase):
    """Проверка эффектов каждого классического кода."""

    def test_mm95_adds_money(self) -> None:
        s = make_state()
        msg = apply_cheat(s, "mm95")
        self.assertEqual(s["money"], 51000)
        self.assertIn("50 000", msg)

    def test_tatra_adds_trams_to_existing_fleet(self) -> None:
        s = make_state(fleet={"3": 2, "7": 1, "8": 3})
        apply_cheat(s, "tatra")
        self.assertEqual(s["fleet"]["3"], 6)   # 2 + 4
        self.assertEqual(s["fleet"]["7"], 3)   # 1 + 2
        self.assertEqual(s["fleet"]["8"], 3)   # чужие модели не тронуты

    def test_tatra_on_empty_fleet(self) -> None:
        s = make_state()
        apply_cheat(s, "tatra")
        self.assertEqual(s["fleet"], {"3": 4, "7": 2})

    def test_mervse_resets_mayor_and_rep(self) -> None:
        s = make_state(mayor=87, rep=12)
        apply_cheat(s, "mervse")
        self.assertEqual(s["mayor"], 0)
        self.assertEqual(s["rep"], 100)

    def test_iddqd_toggles_both_ways(self) -> None:
        s = make_state()
        msg_on = apply_cheat(s, "iddqd")
        self.assertTrue(s["godmode"])
        self.assertIn("ВКЛ", msg_on)
        msg_off = apply_cheat(s, "iddqd")
        self.assertFalse(s["godmode"])
        self.assertIn("ВЫКЛ", msg_off)

    def test_iddqd_without_godmode_key(self) -> None:
        """Старые сохранения могут не содержать ключ godmode."""
        s = make_state()
        del s["godmode"]
        apply_cheat(s, "iddqd")
        self.assertTrue(s["godmode"])

    def test_vityaz_adds_two(self) -> None:
        s = make_state(fleet={"11": 1})
        apply_cheat(s, "vityaz")
        self.assertEqual(s["fleet"]["11"], 3)

    def test_year_fast_forward(self) -> None:
        s = make_state(year=1995)
        msg = apply_cheat(s, "year")
        self.assertEqual(s["year"], 2000)
        self.assertIn("2000", msg)

    def test_case_and_whitespace_insensitive(self) -> None:
        s = make_state()
        apply_cheat(s, "  MM95 \t")
        self.assertEqual(s["money"], 51000)

    def test_unknown_code_keeps_state(self) -> None:
        s = make_state(fleet={"3": 2})
        before = copy.deepcopy(s)
        msg = apply_cheat(s, "hesoyam")
        self.assertEqual(s, before)
        self.assertIn("Неизвестный код", msg)

    def test_empty_code_keeps_state(self) -> None:
        s = make_state()
        before = copy.deepcopy(s)
        apply_cheat(s, "   ")
        self.assertEqual(s, before)


class CheatIntegrationTests(unittest.TestCase):
    """Чит-коды на реальном состоянии из new_state (совместимость с ядром)."""

    def test_cheats_on_grozny_start(self) -> None:
        s = new_state("grozny", 1995, {"difficulty": "normal", "story": True})
        self.assertEqual(s["fleet"], {})  # Грозный стартует без вагонов
        apply_cheat(s, "tatra")
        apply_cheat(s, "vityaz")
        apply_cheat(s, "mm95")
        self.assertEqual(s["fleet"], {"3": 4, "7": 2, "11": 2})
        # Экономика должна считаться без ошибок после выдачи вагонов.
        income, upkeep, *_ = calc_economy(s)
        self.assertIsInstance(income, int)
        self.assertGreater(upkeep, 0)

    def test_year_unlocks_models(self) -> None:
        from data_trams import TRAMS
        s = new_state("tver", 1995, {"difficulty": "normal", "story": True})
        locked_before = {k for k, v in TRAMS.items() if s["year"] < v[5]}
        apply_cheat(s, "year")
        locked_after = {k for k, v in TRAMS.items() if s["year"] < v[5]}
        self.assertLess(len(locked_after), len(locked_before))


if __name__ == "__main__":
    unittest.main()
