# main.py — Tram Tycoon v1.5.2
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import json, os, sys, random, math, time, glob

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

from settings import load_settings, save_settings
from modding import load_mods
from saves import list_saves, load_save, slot_path
from i18n import tr, set_language, LANGUAGES, month_name, STRINGS
from data_trams import TRAMS, TWO_CAB_TRAMS, NO_SME_TRAMS
from data_cities import CITIES
from data_news import NEWS_EVENTS
from core import (new_state, calc_economy, total_km, get_stations, get_track_dist_km,
                  can_route_turnaround, get_assigned_counts, mayor_phase, apply_cheat)
from tutorial import show_tutorial
from map_editor import MapEditor
from tram_render import draw_tram

VERSION = "1.5.2"
SAVE_FILES = [
    os.path.join(BASE_DIR, f"tram_tycoon_v{VERSION}.json"),
    os.path.join(BASE_DIR, "tram_tycoon_v1.5.1.json"),
    os.path.join(BASE_DIR, "tram_tycoon_v1.5.0.json"),
    os.path.join(BASE_DIR, "tram_tycoon.json"),
]
SAVE_FILE = SAVE_FILES[0]

MODS_DISABLED_DIR = os.path.join(BASE_DIR, "mods", "disabled")


def mod_files() -> list:
    """Список модов парами (путь, включён): включённые в mods/, выключенные в mods/disabled/."""
    out = []
    mods_dir = os.path.join(BASE_DIR, "mods")
    for enabled, directory in ((True, mods_dir), (False, MODS_DISABLED_DIR)):
        for path in sorted(glob.glob(os.path.join(directory, "*.json"))):
            out.append((path, enabled))
    return out


def toggle_mod(path: str) -> str:
    """Перенести файл мода между mods/ и mods/disabled/; вернуть новый путь.

    Файл не удаляется: выключение обратимо. При совпадении имён в целевой
    папке добавляется суффикс _1, _2, ... чтобы ничего не перезаписать.
    """
    fname = os.path.basename(path)
    enabled = os.path.dirname(os.path.abspath(path)) != MODS_DISABLED_DIR
    dest_dir = MODS_DISABLED_DIR if enabled else os.path.join(BASE_DIR, "mods")
    os.makedirs(dest_dir, exist_ok=True)
    base, ext = os.path.splitext(fname)
    dest = os.path.join(dest_dir, fname)
    i = 1
    while os.path.exists(dest):
        dest = os.path.join(dest_dir, f"{base}_{i}{ext}")
        i += 1
    os.rename(path, dest)
    return dest

EXTRA = {
"ru": {
 "routes.new": "➕ Новый маршрут",
 "routes.save_draft": "✅ Сохранить черновик ({n} ост.)",
 "routes.cancel_draft": "❌ Отменить черновик",
 "routes.sme": "🔗 СМЕ", "routes.sme_tag": " [СМЕ +10%]", "routes.sme_off": "СМЕ выкл",
 "routes.sme_on": "🔗 На {name} включена сцепка по СМЕ (+10% надёжности)!",
 "routes.sme_off_msg": "🔓 На {name} расцеплены поезда СМЕ.",
 "routes.sme_need2": "Для СМЕ нужно минимум 2 вагона на маршруте!",
 "routes.sme_forbid": "На маршруте есть «Львёнок» или «Витязь-М» — сцеплять их по СМЕ нельзя!",
 "routes.draft_hint": "🗺️ СОЗДАНИЕ МАРШРУТА: кликайте по соединённым станциям, затем снова откройте «Маршруты»",
 "routes.del_confirm": "Удалить маршрут «{name}»?",
 "depot.hint": "Нажмите «Купить» на карточке (или двойной клик). Страницы переключаются кнопками ⬅️ / ➡️",
 "depot.page": "Стр. {p} / {m}", "depot.upkeep": "Расход: {v}р",
 "depot.cap_short": "Мест: {v}", "depot.rel_short": "Над: {v}%",
 "depot.bonus_line": "Бонусы надёжности: асинхр. +{a}%, СМЕ +{s}%, ТИСУ +{t}%",
 "hud.sub_risk": "⚡ Подстанции: Ур.{lvl} (риск {risk}%)",
 "hud.trk_risk": "🔩 Пути: Ур.{lvl} (сход {risk}%)",
 "hud.plt_full": "🚏 Платформы: Ур.{lvl}",
 "upg.desc_sub": "ниже риск сбоев", "upg.desc_trk": "ниже риск схода",
 "upg.desc_plt": "+5% доход, +3% любовь", "upg.buy_btn": "Купить {v}р",
 "mayor.cur": "Давление мэра: {m}% | Охрана: {g} чел. | Касса: {cash} руб.",
 "mayor.guard_desc": "👮 Нанять охрану путей (900р) — -7% к шансу диверсий за каждого",
 "mayor.article_desc": "📰 Статья в газету (1500р) — -20% давление мэра, +8% любовь",
 "mayor.strike_desc": "✊ Забастовка (бесплатно, от 40% любви) — -35% мэр, -10% любовь",
 "btn.cancel_mode": "❌ Сброс режима", "btn.tutorial": "🎓 Обучение",
 "cheat.prompt": "Введите чит-код (латиницей, регистр не важен):",
 "menu.choose_save": "🗂 Выбрать сохранение",
 "btn.save_slot": "🗂",
 "hud.log_title": "📋 Сводка диспетчера",
 "saves.title": "🗂 Сохранения",
 "saves.name": "Файл", "saves.city": "Город", "saves.year": "Год",
 "saves.money": "Касса", "saves.date": "Дата",
 "saves.load": "📂 Загрузить", "saves.delete": "🗑 Удалить",
 "saves.empty": "Сохранений пока нет.",
 "saves.confirm_delete": "Удалить сохранение «{name}»?",
 "saves.name_prompt": "Имя слота сохранения (буквы, цифры, _):",
 "saves.slot_saved": "💾 Сохранено в слот: {name}",
 "menu.mods_manage": "🧩 Моды: вкл/выкл",
 "mods.title": "🧩 Управление модами",
 "mods.on": "включён", "mods.off": "выключен",
 "mods.enable": "✅ Включить", "mods.disable": "⏻ Выключить",
 "mods.empty": "Модов нет. Положите .json в папку mods/.",
 "mode.track_short": "🛤️ Рельсы: клик по 1-й станции, затем по 2-й (700р/км)",
 "mode.station_short": "🚏 Остановка: клик в любое место карты (1200р)",
 "mode.turn_short": "🔄 Круг: клик по станции (2600р)",
 "saved_ok": "💾 Игра сохранена!",
 "station_built": "🚏 Построена остановка «{name}» (поток {pax} пасс/ч)!",
 "turn_built": "🔄 Построен оборотный круг на ст. «{name}» за 2600 руб.!",
 "track_built": "🛤️ Проложена линия {a} — {b} ({km} км за {cost}р)!",
 "daily_log": "--- {d} {m} {y}: выручка {p:+d} руб. (на линии {act} ваг.) ---",
},
"en": {
 "routes.new": "➕ New route", "routes.save_draft": "✅ Save draft ({n} stops)",
 "routes.cancel_draft": "❌ Cancel draft", "routes.sme": "🔗 MU",
 "routes.sme_tag": " [MU +10%]", "routes.sme_off": "MU off",
 "routes.sme_on": "🔗 Multiple-unit enabled on {name} (+10% reliability)!",
 "routes.sme_off_msg": "🔓 Multiple-unit disabled on {name}.",
 "routes.sme_need2": "At least 2 trams are needed for MU!",
 "routes.sme_forbid": "Lvionok and Vityaz-M cannot be coupled as MU!",
 "routes.draft_hint": "🗺️ NEW ROUTE: click connected stations, then open Routes again",
 "routes.del_confirm": 'Delete route "{name}"?',
 "depot.hint": "Use Buy on a card (or double-click). Change pages with ⬅️ / ➡️",
 "depot.page": "Page {p} / {m}", "depot.upkeep": "Upkeep: {v}",
 "depot.cap_short": "Seats: {v}", "depot.rel_short": "Rel: {v}%",
 "depot.bonus_line": "Reliability bonuses: async +{a}%, MU +{s}%, TISU +{t}%",
 "hud.sub_risk": "⚡ Substations: Lv.{lvl} (risk {risk}%)",
 "hud.trk_risk": "🔩 Tracks: Lv.{lvl} (derail {risk}%)",
 "hud.plt_full": "🚏 Platforms: Lv.{lvl}",
 "upg.desc_sub": "lower failure risk", "upg.desc_trk": "lower derail risk",
 "upg.desc_plt": "+5% income, +3% love", "upg.buy_btn": "Buy {v}",
 "mayor.cur": "Mayor pressure: {m}% | Guards: {g} | Cash: {cash} RUB",
 "mayor.guard_desc": "👮 Hire guards (900) — -7% sabotage chance each",
 "mayor.article_desc": "📰 Newspaper article (1500) — -20% mayor, +8% love",
 "mayor.strike_desc": "✊ Strike (free, love ≥ 40%) — -35% mayor, -10% love",
 "btn.cancel_mode": "❌ Reset mode", "btn.tutorial": "🎓 Tutorial",
 "cheat.prompt": "Enter cheat code (Latin letters, case-insensitive):",
 "menu.choose_save": "🗂 Choose save",
 "btn.save_slot": "🗂",
 "hud.log_title": "📋 Dispatcher log",
 "saves.title": "🗂 Saves",
 "saves.name": "File", "saves.city": "City", "saves.year": "Year",
 "saves.money": "Cash", "saves.date": "Date",
 "saves.load": "📂 Load", "saves.delete": "🗑 Delete",
 "saves.empty": "No saves yet.",
 "saves.confirm_delete": 'Delete save "{name}"?',
 "saves.name_prompt": "Save slot name (letters, digits, _):",
 "saves.slot_saved": "💾 Saved to slot: {name}",
 "menu.mods_manage": "🧩 Mods: on/off",
 "mods.title": "🧩 Mod manager",
 "mods.on": "enabled", "mods.off": "disabled",
 "mods.enable": "✅ Enable", "mods.disable": "⏻ Disable",
 "mods.empty": "No mods. Put .json files into the mods/ folder.",
 "mode.track_short": "🛤️ Tracks: click station A, then B (700/km)",
 "mode.station_short": "🚏 Station: click anywhere on map (1200)",
 "mode.turn_short": "🔄 Loop: click a station (2600)",
 "saved_ok": "💾 Game saved!",
 "station_built": '🚏 Station "{name}" built (ridership {pax}/h)!',
 "turn_built": '🔄 Turnaround loop built at "{name}" for 2600!',
 "track_built": "🛤️ Track {a} — {b} built ({km} km for {cost})!",
 "daily_log": "--- {d} {m} {y}: profit {p:+d} (active {act} trams) ---",
},
}
for _lang in ("es", "zh", "ja"):
    EXTRA[_lang] = dict(EXTRA["en"])
for _lang, _d in EXTRA.items():
    STRINGS.setdefault(_lang, {}).update(_d)


def city_display_name(cid):
    c = CITIES.get(cid, {})
    if c.get("name"):
        return c["name"]
    key = f"city.{cid}.name"
    val = tr(key)
    return val if val != key else cid

def city_display_desc(cid):
    c = CITIES.get(cid, {})
    if c.get("desc"):
        return c["desc"]
    key = f"city.{cid}.desc"
    val = tr(key)
    return val if val != key else ""


class App:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg="#11111b")
        self.fullscreen = False
        self.settings = load_settings()
        set_language(self.settings["language"])
        mod_errors = load_mods()
        self.root.title(f"{tr('app.title')} v{VERSION}")
        if mod_errors:
            messagebox.showwarning(tr("menu.mods_reload"), "\n".join(mod_errors))
        try:
            self.root.state("zoomed")
        except Exception:
            self.root.geometry("1360x860")
        self.root.bind("<F11>", self.toggle_fs)
        self.popups = []
        self.show_menu()

    def toggle_fs(self, event=None):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def show_menu(self):
        self.clear()
        self.root.title(f"{tr('app.title')} v{VERSION}")
        self.root.unbind("<Escape>")
        c = tk.Frame(self.root, bg="#11111b"); c.pack(expand=True)
        tk.Label(c, text=tr("app.title"), font=("Segoe UI", 38, "bold"),
                 fg="#f9e2af", bg="#11111b").pack(pady=(8, 4))
        tk.Label(c, text=tr("app.subtitle"), font=("Segoe UI", 14),
                 fg="#a6adc8", bg="#11111b").pack(pady=(0, 20))

        card = tk.Frame(c, bg="#1e1e2e", padx=34, pady=24,
                        highlightbackground="#45475a", highlightthickness=2)
        card.pack()

        tk.Label(card, text=tr("menu.city"), font=("Segoe UI", 12, "bold"),
                 fg="#89b4fa", bg="#1e1e2e").pack(anchor="w")
        city_ids = list(CITIES.keys())
        self.city_var = tk.StringVar(value=city_display_name(city_ids[0]))
        ccb = ttk.Combobox(card, textvariable=self.city_var,
                           values=[city_display_name(x) for x in city_ids],
                           state="readonly", font=("Segoe UI", 11))
        ccb.pack(fill="x", pady=(3, 6))
        ccb.bind("<<ComboboxSelected>>", self.on_city)
        self.city_desc = tk.Label(card, text=city_display_desc(city_ids[0]),
                                  font=("Segoe UI", 10, "italic"), fg="#cdd6f4",
                                  bg="#181825", padx=12, pady=8,
                                  wraplength=580, justify="left")
        self.city_desc.pack(fill="x", pady=(0, 12))

        tk.Label(card, text=tr("menu.year"), font=("Segoe UI", 12, "bold"),
                 fg="#89b4fa", bg="#1e1e2e").pack(anchor="w")
        yf = tk.Frame(card, bg="#1e1e2e"); yf.pack(fill="x", pady=(3, 14))
        self.year_var = tk.StringVar(value="1995")
        tk.Entry(yf, textvariable=self.year_var, width=8,
                 font=("Segoe UI", 13, "bold"), bg="#313244", fg="#a6e3a1",
                 insertbackground="white", relief="flat",
                 justify="center").pack(side="left", padx=(0, 8))
        for py in ("1933", "1955", "1970", "1985", "1995", "2008", "2024"):
            tk.Button(yf, text=py, command=lambda y=py: self.year_var.set(y),
                      bg="#313244", fg="#cdd6f4", font=("Segoe UI", 9, "bold"),
                      relief="flat", padx=8, pady=4,
                      cursor="hand2").pack(side="left", padx=2)

        bcfg = {"font": ("Segoe UI", 11, "bold"), "relief": "flat",
                "pady": 8, "padx": 18, "cursor": "hand2"}
        tk.Button(card, text=tr("menu.new_game"), command=self.start_new,
                  bg="#a6e3a1", fg="#11111b", **bcfg).pack(fill="x", pady=3)
        has_save = any(os.path.exists(p) for p in SAVE_FILES) or list_saves(BASE_DIR)
        if has_save:
            tk.Button(card, text=tr("menu.load_game"), command=self.load_game,
                      bg="#89b4fa", fg="#11111b", **bcfg).pack(fill="x", pady=3)
            tk.Button(card, text=tr("menu.choose_save"), command=self.choose_save,
                      bg="#74c7ec", fg="#11111b", **bcfg).pack(fill="x", pady=3)
        tk.Button(card, text=tr("menu.tutorial"),
                  command=lambda: show_tutorial(self.root),
                  bg="#cba6f7", fg="#11111b", **bcfg).pack(fill="x", pady=3)

        r1 = tk.Frame(card, bg="#1e1e2e"); r1.pack(fill="x", pady=3)
        tk.Button(r1, text=tr("menu.settings"), command=self.open_settings,
                  bg="#f9e2af", fg="#11111b", **bcfg).pack(side="left", expand=True, fill="x", padx=2)
        tk.Button(r1, text=tr("menu.credits"), command=self.open_credits,
                  bg="#94e2d5", fg="#11111b", **bcfg).pack(side="left", expand=True, fill="x", padx=2)

        r2 = tk.Frame(card, bg="#1e1e2e"); r2.pack(fill="x", pady=3)
        tk.Button(r2, text=tr("menu.editor"), command=self.open_editor,
                  bg="#fab387", fg="#11111b", **bcfg).pack(side="left", expand=True, fill="x", padx=2)
        tk.Button(r2, text=tr("menu.mods_reload"), command=self.reload_mods,
                  bg="#b4befe", fg="#11111b", **bcfg).pack(side="left", expand=True, fill="x", padx=2)
        tk.Button(r2, text=tr("menu.mods_manage"), command=self.open_mod_manager,
                  bg="#f5c2e7", fg="#11111b", **bcfg).pack(side="left", expand=True, fill="x", padx=2)

        tk.Button(card, text=tr("menu.exit"), command=self.root.destroy,
                  bg="#f38ba8", fg="#11111b", **bcfg).pack(fill="x", pady=(8, 0))

        ft = tk.Frame(self.root, bg="#11111b"); ft.pack(side="bottom", fill="x", padx=15, pady=6)
        tk.Label(ft, text=tr("menu.footer"), font=("Segoe UI", 9),
                 fg="#6c7086", bg="#11111b").pack(side="left")
        tk.Label(ft, text=f"v{VERSION}", font=("Segoe UI", 10, "bold"),
                 fg="#f9e2af", bg="#11111b").pack(side="right")

    def on_city(self, event=None):
        for cid in CITIES:
            if city_display_name(cid) == self.city_var.get():
                self.city_desc.config(text=city_display_desc(cid))
                break

    def start_new(self):
        try:
            y = int(self.year_var.get().strip())
            if not (1933 <= y <= 2050):
                raise ValueError
        except ValueError:
            messagebox.showwarning(tr("msg.error"), tr("menu.year"))
            return
        cid = next((c for c in CITIES if city_display_name(c) == self.city_var.get()),
                   list(CITIES.keys())[0])
        self.launch(new_state(cid, y, self.settings))

    def load_game(self):
        path = next((p for p in SAVE_FILES if os.path.exists(p)), None)
        if not path:
            return
        self.load_path(path)

    def load_path(self, path):
        """Загрузить сохранение по пути (с миграцией) и запустить игру."""
        try:
            s = load_save(path)
        except Exception as e:
            messagebox.showerror(tr("msg.error"), str(e)); return
        self.launch(s)

    def choose_save(self):
        """Диалог выбора сохранения: список слотов и автосейвов."""
        saves = list_saves(BASE_DIR)
        if not saves:
            messagebox.showinfo(tr("saves.title"), tr("saves.empty"))
            return
        win = tk.Toplevel(self.root)
        win.title(tr("saves.title")); win.geometry("640x360")
        win.configure(bg="#1e1e2e"); win.bind("<Escape>", lambda e: win.destroy())
        cols = ("name", "city", "year", "money", "date")
        tree = ttk.Treeview(win, columns=cols, show="headings", height=10)
        for col, text in zip(cols, (tr("saves.name"), tr("saves.city"),
                                    tr("saves.year"), tr("saves.money"),
                                    tr("saves.date"))):
            tree.heading(col, text=text)
            tree.column(col, width=110 if col != "name" else 220, anchor="w")
        for i, sv in enumerate(saves):
            when = time.strftime("%Y-%m-%d %H:%M", time.localtime(sv["mtime"]))
            tree.insert("", "end", iid=str(i),
                        values=(sv["name"], city_display_name(sv["city"]),
                                sv["year"], sv["money"], when))
        tree.pack(fill="both", expand=True, padx=12, pady=12)
        tree.selection_set("0")

        def selected():
            sel = tree.selection()
            return saves[int(sel[0])] if sel else None

        def do_load():
            sv = selected()
            if sv:
                win.destroy(); self.load_path(sv["path"])

        def do_delete():
            sv = selected()
            if not sv:
                return
            if messagebox.askyesno(tr("saves.delete"),
                                   tr("saves.confirm_delete", name=sv["name"]),
                                   parent=win):
                try:
                    os.remove(sv["path"])
                except Exception as e:
                    messagebox.showerror(tr("msg.error"), str(e), parent=win)
                    return
                win.destroy(); self.choose_save()

        bf = tk.Frame(win, bg="#1e1e2e"); bf.pack(pady=(0, 12))
        b = {"font": ("Segoe UI", 10, "bold"), "relief": "flat",
             "padx": 14, "pady": 6, "cursor": "hand2"}
        tk.Button(bf, text=tr("saves.load"), command=do_load,
                  bg="#a6e3a1", fg="#11111b", **b).pack(side="left", padx=6)
        tk.Button(bf, text=tr("saves.delete"), command=do_delete,
                  bg="#f38ba8", fg="#11111b", **b).pack(side="left", padx=6)
        tk.Button(bf, text=tr("btn.close"), command=win.destroy,
                  bg="#89b4fa", fg="#11111b", **b).pack(side="left", padx=6)
        tree.bind("<Double-1>", lambda e: do_load())

    def launch(self, s):
        self.clear()
        self.game = GameSession(self.root, s, self.show_menu)

    def open_settings(self):
        win = tk.Toplevel(self.root)
        win.title(tr("settings.title")); win.geometry("460x360")
        win.configure(bg="#1e1e2e"); win.bind("<Escape>", lambda e: win.destroy())

        tk.Label(win, text=tr("settings.lang"), fg="#89b4fa", bg="#1e1e2e",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(16, 2))
        lang_var = tk.StringVar(value=LANGUAGES[self.settings["language"]])
        tk.OptionMenu(win, lang_var, *LANGUAGES.values()).pack(fill="x", padx=20)

        tk.Label(win, text=tr("settings.diff"), fg="#89b4fa", bg="#1e1e2e",
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=20, pady=(14, 2))
        diff_var = tk.StringVar(value=self.settings["difficulty"])
        df = tk.Frame(win, bg="#1e1e2e"); df.pack(fill="x", padx=20)
        for code in ("easy", "normal", "hard"):
            tk.Radiobutton(df, text=tr(f"diff.{code}"), variable=diff_var,
                           value=code, bg="#1e1e2e", fg="#cdd6f4",
                           selectcolor="#313244",
                           font=("Segoe UI", 10, "bold")).pack(side="left", padx=6)

        story_var = tk.BooleanVar(value=self.settings["story"])
        tk.Checkbutton(win, text=tr("settings.story"), variable=story_var,
                       bg="#1e1e2e", fg="#cdd6f4", selectcolor="#313244",
                       font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=14)

        def save():
            for code, nm in LANGUAGES.items():
                if nm == lang_var.get():
                    self.settings["language"] = code
                    set_language(code)
                    break
            self.settings["difficulty"] = diff_var.get()
            self.settings["story"] = story_var.get()
            save_settings(self.settings)
            win.destroy(); self.show_menu()

        b = tk.Frame(win, bg="#1e1e2e"); b.pack(pady=14)
        tk.Button(b, text=tr("settings.save"), command=save, bg="#a6e3a1",
                  fg="#11111b", font=("Segoe UI", 10, "bold"), relief="flat",
                  padx=14, pady=6, cursor="hand2").pack(side="left", padx=6)
        tk.Button(b, text=tr("settings.cancel"), command=win.destroy, bg="#f38ba8",
                  fg="#11111b", font=("Segoe UI", 10, "bold"), relief="flat",
                  padx=14, pady=6, cursor="hand2").pack(side="left", padx=6)

    def open_credits(self):
        win = tk.Toplevel(self.root)
        win.title(tr("credits.title")); win.geometry("560x380")
        win.configure(bg="#1e1e2e"); win.bind("<Escape>", lambda e: win.destroy())
        tk.Label(win, text=tr("credits.text"), fg="#cdd6f4", bg="#1e1e2e",
                 font=("Segoe UI", 11), justify="left",
                 wraplength=520).pack(padx=20, pady=20)
        tk.Button(win, text=tr("btn.close"), command=win.destroy, bg="#89b4fa",
                  fg="#11111b", font=("Segoe UI", 10, "bold"), relief="flat",
                  padx=14, pady=6).pack(pady=10)

    def open_editor(self):
        MapEditor(self.root, self.show_menu)

    def reload_mods(self):
        errors = load_mods()
        if errors:
            messagebox.showwarning(tr("menu.mods_reload"), "\n".join(errors))
        self.show_menu()

    def open_mod_manager(self):
        """Менеджер модов: включение/выключение без удаления файлов."""
        win = tk.Toplevel(self.root)
        win.title(tr("mods.title")); win.geometry("520x420")
        win.configure(bg="#1e1e2e")
        body = tk.Frame(win, bg="#1e1e2e")
        body.pack(fill="both", expand=True, padx=16, pady=12)

        def close():
            win.destroy(); self.show_menu()

        win.bind("<Escape>", lambda e: close())
        win.protocol("WM_DELETE_WINDOW", close)

        def rebuild():
            for w in body.winfo_children():
                w.destroy()
            entries = mod_files()
            if not entries:
                tk.Label(body, text=tr("mods.empty"), fg="#a6adc8", bg="#1e1e2e",
                         font=("Segoe UI", 11)).pack(pady=20)
            for path, enabled in entries:
                row = tk.Frame(body, bg="#181825"); row.pack(fill="x", pady=3)
                state = tr("mods.on") if enabled else tr("mods.off")
                tk.Label(row, text=f"{os.path.basename(path)}  —  {state}",
                         fg="#cdd6f4" if enabled else "#6c7086", bg="#181825",
                         font=("Segoe UI", 10), anchor="w").pack(side="left", padx=8, pady=6)

                def flip(p=path):
                    toggle_mod(p)
                    errors = load_mods()
                    if errors:
                        messagebox.showwarning(tr("mods.title"), "\n".join(errors))
                    rebuild()

                tk.Button(row, text=tr("mods.disable") if enabled else tr("mods.enable"),
                          command=flip, bg="#f38ba8" if enabled else "#a6e3a1",
                          fg="#11111b", font=("Segoe UI", 9, "bold"), relief="flat",
                          padx=10, pady=4, cursor="hand2").pack(side="right", padx=8)
            tk.Button(body, text=tr("btn.close"), command=close, bg="#89b4fa",
                      fg="#11111b", font=("Segoe UI", 10, "bold"), relief="flat",
                      padx=14, pady=6, cursor="hand2").pack(pady=10)

        rebuild()


class GameSession:
    def __init__(self, root, s, back_cb):
        self.root = root; self.s = s; self.back_cb = back_cb
        self.city_id = s["city"]
        self.city_data = CITIES.get(self.city_id, {})
        self.mode = "view"; self.selected = None; self.hover = None
        self.draft = []; self.anims = []
        if self.city_id == "spb":
            self.cam_x, self.cam_y = -930, -520
        else:
            self.cam_x, self.cam_y = 0, 0
        self.popups = []; self.anim_id = None; self.alive = True
        self._last_buy = 0.0

        self.build_ui()
        self.root.bind("<KeyPress>", self.on_key)
        self.root.bind("<Escape>", self.on_escape)
        self.redraw(); self.init_trams(); self.update_ui(); self.animate()

    def add_popup(self, win):
        self.popups.append(win)
        win.bind("<Escape>", lambda e: win.destroy())

    def close_popups(self):
        for p in list(self.popups):
            try: p.destroy()
            except Exception: pass
        self.popups = []

    def on_escape(self, event=None):
        if self.popups:
            self.close_popups(); return
        if self.mode != "view" or self.draft:
            self.set_mode("view", force=True)
            self.selected = None; self.hover = None
            self.lbl_mode.config(text=tr("mode.view"), fg="#89b4fa")
            self.redraw()

    def build_ui(self):
        top = tk.Frame(self.root, bg="#181825", pady=8, padx=14); top.pack(fill="x")
        self.lbl_stats = tk.Label(top, text="", font=("Segoe UI", 10, "bold"),
                                  fg="#cdd6f4", bg="#181825", justify="left")
        self.lbl_stats.pack(side="left")

        rt = tk.Frame(top, bg="#181825"); rt.pack(side="right")
        b = {"font": ("Segoe UI", 10, "bold"), "relief": "flat",
             "padx": 10, "pady": 5, "cursor": "hand2"}
        tk.Button(rt, text=tr("btn.menu"), command=self.confirm_menu,
                  bg="#313244", fg="#f38ba8", **b).pack(side="right", padx=3)
        tk.Button(rt, text=tr("btn.cheat"), command=self.cheat,
                  bg="#313244", fg="#f9e2af", **b).pack(side="right", padx=3)
        tk.Button(rt, text=tr("btn.save"), command=self.save,
                  bg="#313244", fg="#a6e3a1", **b).pack(side="right", padx=3)
        tk.Button(rt, text=tr("btn.save_slot"), command=self.save_slot,
                  bg="#313244", fg="#74c7ec", **b).pack(side="right", padx=3)

        nb = tk.Frame(self.root, bg="#1e1e2e", pady=4, padx=14); nb.pack(fill="x")
        self.lbl_news = tk.Label(nb, text="", font=("Segoe UI", 9, "bold"),
                                 fg="#f9e2af", bg="#1e1e2e", anchor="w")
        self.lbl_news.pack(fill="x")

        self.lbl_mode = tk.Label(self.root, text=tr("mode.view"),
                                 font=("Segoe UI", 10, "bold"),
                                 fg="#89b4fa", bg="#11111b", pady=5)
        self.lbl_mode.pack(fill="x")

        mid = tk.Frame(self.root, bg="#1e1e2e", pady=8, padx=10)
        mid.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(mid, bg="#22333b", highlightthickness=2,
                                highlightbackground="#45475a", cursor="hand2")
        self.canvas.pack(side="left", fill="both", expand=True, padx=(0, 8))
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<Motion>", self.on_motion)

        lf = tk.Frame(mid, bg="#181825", width=360)
        lf.pack(side="right", fill="y"); lf.pack_propagate(False)
        tk.Label(lf, text=tr("hud.log_title"), font=("Segoe UI", 10, "bold"),
                 fg="#89b4fa", bg="#181825").pack(pady=5)
        log_wrap = tk.Frame(lf, bg="#181825")
        log_wrap.pack(fill="both", expand=True, padx=6, pady=6)
        sb = tk.Scrollbar(log_wrap); sb.pack(side="right", fill="y")
        self.log_box = tk.Text(log_wrap, bg="#11111b", fg="#cdd6f4",
                               font=("Consolas", 9), state="disabled",
                               wrap="word", relief="flat", padx=8, pady=8,
                               yscrollcommand=sb.set)
        self.log_box.pack(side="left", fill="both", expand=True)
        sb.config(command=self.log_box.yview)

        bot = tk.Frame(self.root, bg="#181825", pady=8, padx=12); bot.pack(fill="x")
        bb = {"font": ("Segoe UI", 10, "bold"), "relief": "flat",
              "pady": 8, "padx": 14, "cursor": "hand2"}

        row1 = tk.Frame(bot, bg="#181825"); row1.pack(fill="x", pady=(0, 5))
        tk.Button(row1, text=tr("btn.depot"), command=self.open_depot,
                  bg="#89b4fa", fg="#11111b", **bb).pack(side="left", padx=4)
        tk.Button(row1, text=tr("btn.routes"), command=self.open_routes,
                  bg="#94e2d5", fg="#11111b", **bb).pack(side="left", padx=4)
        tk.Button(row1, text=tr("btn.upgrades"), command=self.open_upgrades,
                  bg="#f9e2af", fg="#11111b", **bb).pack(side="left", padx=4)
        tk.Button(row1, text=tr("btn.mayor"), command=self.open_mayor,
                  bg="#f38ba8", fg="#11111b", **bb).pack(side="left", padx=4)
        tk.Button(row1, text=tr("btn.tutorial"),
                  command=lambda: show_tutorial(self.root),
                  bg="#cba6f7", fg="#11111b", **bb).pack(side="left", padx=4)

        row2 = tk.Frame(bot, bg="#181825"); row2.pack(fill="x")
        self.mode_btns = {}
        colors = {"build_track": "#cba6f7", "build_station": "#fab387",
                  "build_turnaround": "#f5c2e7"}
        titles = {"build_track": tr("btn.build_track"),
                  "build_station": tr("btn.build_station"),
                  "build_turnaround": tr("btn.build_turnaround")}
        for m in ("build_track", "build_station", "build_turnaround"):
            btn = tk.Button(row2, text=titles[m], command=lambda mm=m: self.set_mode(mm),
                            bg=colors[m], fg="#11111b", **bb)
            btn.pack(side="left", padx=4); self.mode_btns[m] = btn

        self.btn_cancel_mode = tk.Button(row2, text=tr("btn.cancel_mode"),
                                         command=lambda: self.set_mode("view", force=True),
                                         bg="#45475a", fg="#cdd6f4", **bb)
        self.btn_cancel_mode.pack(side="left", padx=4)
        self.btn_cancel_mode.pack_forget()

        tk.Button(row2, text=tr("btn.next_day"), command=self.next_day,
                  bg="#a6e3a1", fg="#11111b", font=("Segoe UI", 11, "bold"),
                  relief="flat", pady=8, padx=22,
                  cursor="hand2").pack(side="right", padx=4)

    def set_mode(self, m, force=False):
        if not force and self.mode == m:
            self.mode = "view"
        else:
            self.mode = m
        if self.mode != "build_route":
            self.draft = []
        self.selected = None; self.hover = None
        if self.mode == "view":
            self.lbl_mode.config(text=tr("mode.view"), fg="#89b4fa")
        elif self.mode == "build_track":
            self.lbl_mode.config(text=tr("mode.track_short"), fg="#cba6f7")
        elif self.mode == "build_station":
            self.lbl_mode.config(text=tr("mode.station_short"), fg="#fab387")
        elif self.mode == "build_turnaround":
            self.lbl_mode.config(text=tr("mode.turn_short"), fg="#f5c2e7")
        elif self.mode == "build_route":
            self.lbl_mode.config(text=tr("routes.draft_hint"), fg="#94e2d5")
        colors = {"build_track": "#cba6f7", "build_station": "#fab387",
                  "build_turnaround": "#f5c2e7"}
        for k, btn in self.mode_btns.items():
            if k == self.mode:
                btn.config(bg="#f9e2af", fg="#11111b")
            else:
                btn.config(bg=colors[k], fg="#11111b")
        if self.mode != "view":
            self.btn_cancel_mode.pack(side="left", padx=4)
        else:
            self.btn_cancel_mode.pack_forget()
        self.redraw()

    def on_key(self, event):
        if isinstance(event.widget, tk.Entry):
            return
        k = event.keysym.lower()
        ch = event.char.lower() if event.char else ""
        st = 50; moved = False
        if k in ("w", "up") or ch in ("w", "ц"):
            self.cam_y = min(400, self.cam_y + st); moved = True
        elif k in ("s", "down") or ch in ("s", "ы"):
            self.cam_y = max(-1200, self.cam_y - st); moved = True
        elif k in ("a", "left") or ch in ("a", "ф"):
            self.cam_x = min(400, self.cam_x + st); moved = True
        elif k in ("d", "right") or ch in ("d", "в"):
            self.cam_x = max(-1800, self.cam_x - st); moved = True
        if moved:
            self.redraw()

    def on_motion(self, event):
        if self.mode == "build_track" and self.selected:
            self.hover = (event.x, event.y)
            self.redraw_preview()

    def redraw_preview(self):
        self.canvas.delete("preview")
        if self.mode != "build_track" or not self.selected or not self.hover:
            return
        st = get_stations(self.s)
        if self.selected not in st: return
        ox, oy = self.cam_x, self.cam_y
        _, x1, y1, _ = st[self.selected]
        hx, hy = self.hover
        self.canvas.create_line(x1 + ox, y1 + oy, hx, hy,
                                fill="#cba6f7", width=3, dash=(6, 4), tags="preview")
        dist = round(max(1.2, math.hypot(hx - (x1 + ox),
                                         hy - (y1 + oy)) / 110.0), 1)
        self.canvas.create_text((x1 + ox + hx) / 2, (y1 + oy + hy) / 2 - 12,
                                text=f"~{dist} км ({int(dist * 700)}р)",
                                fill="#f9e2af", font=("Segoe UI", 8, "bold"),
                                tags="preview")

    def on_click(self, event):
        st = get_stations(self.s)
        clicked = None
        for code, (_, x, y, _) in st.items():
            if math.hypot(event.x - (x + self.cam_x),
                          event.y - (y + self.cam_y)) <= 20:
                clicked = code; break

        if self.mode == "build_station":
            if clicked:
                messagebox.showwarning(tr("msg.error"), tr("msg.already")); return
            if self.s["money"] < 1200:
                messagebox.showwarning(tr("msg.error"), tr("msg.no_money")); return
            name = simpledialog.askstring(tr("btn.build_station"), tr("msg.station_name"))
            if not name: return
            sid = f"cst_{random.randint(1000, 9999)}"
            pax = random.randint(85, 145)
            self.s.setdefault("custom_stations", {})[sid] = [
                name.strip(), int(event.x - self.cam_x),
                int(event.y - self.cam_y), pax]
            self.s["money"] -= 1200
            self.log(tr("station_built", name=name.strip(), pax=pax))
            self.redraw(); self.update_ui(); return

        if not clicked: return

        if self.mode == "build_turnaround":
            ta = self.s.setdefault("turnarounds", [])
            if clicked in ta:
                messagebox.showinfo(tr("msg.error"), tr("msg.already")); return
            if self.s["money"] < 2600:
                messagebox.showwarning(tr("msg.error"), tr("msg.no_money")); return
            self.s["money"] -= 2600; ta.append(clicked)
            self.log(tr("turn_built", name=st[clicked][0]))
            self.redraw(); self.init_trams(); self.update_ui(); return

        if self.mode == "build_track":
            if self.selected is None:
                self.selected = clicked
                self.lbl_mode.config(text=f"{tr('mode.track_short')}: {st[clicked][0]} → ...")
            elif self.selected == clicked:
                self.selected = None; self.hover = None
                self.lbl_mode.config(text=tr("mode.track_short"))
            else:
                a, b = self.selected, clicked
                built = {frozenset(p) for p in self.s["built_tracks"]}
                if frozenset([a, b]) in built:
                    messagebox.showinfo(tr("msg.error"), tr("msg.already"))
                else:
                    dist = get_track_dist_km(self.s, a, b)
                    cost = int(dist * 700)
                    if self.s["money"] >= cost:
                        self.s["money"] -= cost
                        self.s["built_tracks"].append([a, b])
                        self.log(tr("track_built", a=st[a][0], b=st[b][0],
                                    km=dist, cost=cost))
                        self.update_ui()
                    else:
                        messagebox.showwarning(tr("msg.error"), tr("msg.no_money"))
                self.selected = None; self.hover = None
            self.redraw(); return

        if self.mode == "build_route":
            if not self.draft:
                self.draft.append(clicked)
                self.lbl_mode.config(text=f"{tr('routes.draft_hint')}: {st[clicked][0]} → ...")
            else:
                last = self.draft[-1]
                if clicked == last: return
                built = {frozenset(p) for p in self.s["built_tracks"]}
                if frozenset([last, clicked]) in built:
                    self.draft.append(clicked)
                    names = " → ".join(st[c][0] for c in self.draft)
                    self.lbl_mode.config(text=f"{tr('routes.draft_hint')}: {names}")
                else:
                    messagebox.showwarning(tr("msg.error"), tr("msg.no_rails"))
            self.redraw()

    def redraw(self):
        self.canvas.delete("all")
        self.canvas.delete("preview")
        ox, oy = self.cam_x, self.cam_y
        for gx in range(0, 2700, 100):
            self.canvas.create_line(gx + ox, oy, gx + ox, 1100 + oy, fill="#283941")
        for gy in range(0, 1100, 100):
            self.canvas.create_line(ox, gy + oy, 2700 + ox, gy + oy, fill="#283941")
        for poly in self.city_data.get("water", []):
            pts = [poly[i] + ox if i % 2 == 0 else poly[i] + oy
                   for i in range(len(poly))]
            self.canvas.create_polygon(*pts, fill="#1d3557",
                                       outline="#457b9d", width=3, smooth=True)
        for txt, lx, ly in self.city_data.get("labels", []):
            self.canvas.create_text(lx + ox, ly + oy, text=txt,
                                    fill="#5c7684", font=("Segoe UI", 10, "bold"))

        st = get_stations(self.s)
        for a, b in self.s["built_tracks"]:
            if a not in st or b not in st: continue
            _, x1, y1, _ = st[a]; _, x2, y2, _ = st[b]
            self.canvas.create_line(x1 + ox, y1 + oy, x2 + ox, y2 + oy,
                                    fill="#adb5bd", width=5)
            self.canvas.create_line(x1 + ox, y1 + oy, x2 + ox, y2 + oy,
                                    fill="#495057", width=2, dash=(4, 4))

        if self.mode == "build_route" and len(self.draft) > 1:
            for i in range(len(self.draft) - 1):
                a, b = self.draft[i], self.draft[i + 1]
                if a in st and b in st:
                    _, x1, y1, _ = st[a]; _, x2, y2, _ = st[b]
                    self.canvas.create_line(x1 + ox, y1 + oy, x2 + ox, y2 + oy,
                                            fill="#a6e3a1", width=4)

        ta = set(self.s.get("turnarounds", []))
        rep_mult = 0.6 + (self.s["rep"] / 100.0)
        news_mult = 1.2 if self.s.get("news_mod") == "boom" else 1.0

        for code, (name, x, y, base_pax) in st.items():
            sx, sy = x + ox, y + oy
            pax = int(base_pax * rep_mult * news_mult)
            fill_c = "#a6e3a1" if (code == self.selected or code in self.draft) else "#f4a261"
            if code in ta:
                self.canvas.create_oval(sx - 16, sy - 16, sx + 16, sy + 16,
                                        outline="#f5c2e7", width=3)
                self.canvas.create_oval(sx - 13, sy - 13, sx + 13, sy + 13,
                                        outline="#495057", width=1, dash=(2, 2))
            r_pax = 11 + min(10, pax // 25)
            self.canvas.create_oval(sx - r_pax, sy - r_pax, sx + r_pax, sy + r_pax,
                                    outline="#f9e2af", width=1, dash=(2, 2))
            self.canvas.create_oval(sx - 9, sy - 9, sx + 9, sy + 9,
                                    fill=fill_c, outline="#11111b", width=2)
            loop_tag = " 🔄" if code in ta else ""
            self.canvas.create_text(sx, sy - 21, text=name + loop_tag,
                                    fill="#f1faee", font=("Segoe UI", 9, "bold"))
            self.canvas.create_text(sx, sy + 20, text=f"👥 {pax} пасс/ч",
                                    fill="#a8dadc", font=("Segoe UI", 8, "bold"))
        self.redraw_preview()

    def init_trams(self):
        self.anims = []
        st = get_stations(self.s)
        built = {frozenset(p) for p in self.s["built_tracks"]}
        for r in self.s["routes"]:
            if r.get("trams", 0) <= 0 or not can_route_turnaround(self.s, r):
                continue
            valid = [r["stops"][0]]
            for i in range(len(r["stops"]) - 1):
                if frozenset([r["stops"][i], r["stops"][i + 1]]) in built:
                    valid.append(r["stops"][i + 1])
                else:
                    break
            if len(valid) < 2: continue
            loop = valid + valid[-2:0:-1]
            models = []
            for k, cnt in r.get("assigned", {}).items():
                if k in TRAMS:
                    models += [k] * cnt
            if not models:
                models = ["3"] * r.get("trams", 0)
            for i, model in enumerate(models):
                if model not in TRAMS: continue
                self.anims.append({
                    "loop": loop, "seg": i % len(loop),
                    "prog": (i * 0.35) % 1.0, "model": model,
                    "color": TRAMS[model][6]
                })

    def animate(self):
        if not self.alive: return
        try:
            if not self.canvas.winfo_exists(): return
        except tk.TclError:
            return
        self.canvas.delete("tram")
        st = get_stations(self.s)
        ox, oy = self.cam_x, self.cam_y
        for t in self.anims:
            loop = t["loop"]
            if len(loop) < 2: continue
            a = loop[t["seg"] % len(loop)]
            b = loop[(t["seg"] + 1) % len(loop)]
            if a not in st or b not in st: continue
            _, x1, y1, _ = st[a]; _, x2, y2, _ = st[b]
            t["prog"] += 0.02
            if t["prog"] >= 1.0:
                t["prog"] = 0.0
                t["seg"] = (t["seg"] + 1) % len(loop)
            x = x1 + (x2 - x1) * t["prog"]
            y = y1 + (y2 - y1) * t["prog"]
            ang = math.atan2(y2 - y1, x2 - x1)
            draw_tram(self.canvas, x + ox, y + oy, ang, t["color"], t["model"])
        try:
            self.anim_id = self.root.after(100, self.animate)
        except Exception:
            pass

    def log(self, text):
        self.log_box.config(state="normal")
        self.log_box.insert("end", text + "\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def update_ui(self):
        inc, upk, sr, trk, tot, act, pax = calc_economy(self.s)
        km = total_km(self.s)
        m = month_name(self.s["month"])
        cname = city_display_name(self.city_id)
        self.lbl_stats.config(text=(
            f"{tr('hud.city', city=cname)}  |  "
            f"{tr('hud.date', d=self.s['day'], m=m, y=self.s['year'])}  |  "
            f"{tr('hud.money', v=int(self.s['money']))}  |  "
            f"{tr('hud.rep', v=self.s['rep'])}\n"
            f"{tr('hud.km', v=km)}  |  {tr('hud.pax', v=pax)}  |  "
            f"{tr('hud.mayor', v=self.s['mayor'])}  |  "
            f"{tr('hud.guards', v=self.s['guards'])}\n"
            f"{tr('hud.sub_risk', lvl=self.s['sub_lvl'], risk=sr)}  |  "
            f"{tr('hud.trk_risk', lvl=self.s['trk_lvl'], risk=trk)}  |  "
            f"{tr('hud.plt_full', lvl=self.s['plt_lvl'])}\n"
            f"{tr('hud.trams', a=act, b=tot)}  |  "
            f"{tr('hud.routes', v=len(self.s['routes']))}  |  "
            f"{tr('hud.profit', v=inc - upk)} (+{inc}/-{upk})"
        ))
        self.lbl_news.config(text="📰 " + self.news_text())

    def news_text(self):
        key = self.s.get("news_key", "welcome")
        if key == "welcome":
            return tr("welcome", city=city_display_name(self.city_id), year=self.s["year"])
        val = tr(f"news.{key}")
        return val if val != f"news.{key}" else key

    def open_depot(self):
        win = tk.Toplevel(self.root)
        win.title(tr("depot.title", year=self.s["year"]))
        win.geometry("1120x720"); win.configure(bg="#1e1e2e")
        self.add_popup(win)

        rel_a = 6 if self.s["async_motors"] else 0
        rel_s = 10 if any(r.get("sme") for r in self.s["routes"]) else 0
        rel_t = 4 if self.s.get("tisu") else 0
        rel_b = rel_a + rel_s + rel_t

        page_state = {"one": 0, "two": 0}
        PER_PAGE_ONE = 9; PER_PAGE_TWO = 6

        tk.Label(win, text=tr("hud.money", v=int(self.s["money"])),
                 font=("Segoe UI", 12, "bold"), fg="#f9e2af",
                 bg="#1e1e2e").pack(pady=(10, 2))
        tk.Label(win, text=tr("depot.bonus_line", a=rel_a, s=rel_s, t=rel_t),
                 font=("Segoe UI", 9), fg="#a6adc8",
                 bg="#1e1e2e").pack()
        tk.Label(win, text=tr("depot.hint"), font=("Segoe UI", 9),
                 fg="#89b4fa", bg="#1e1e2e").pack(pady=(0, 6))

        nb = ttk.Notebook(win); nb.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        tab1 = tk.Frame(nb, bg="#1e1e2e"); tab2 = tk.Frame(nb, bg="#1e1e2e")
        nb.add(tab1, text=tr("depot.one_cab"))
        nb.add(tab2, text=tr("depot.two_cab"))

        one_items = [(k, v) for k, v in TRAMS.items() if k not in TWO_CAB_TRAMS]
        two_items = [(k, v) for k, v in TRAMS.items() if k in TWO_CAB_TRAMS]

        def buy_tram(m):
            now = time.time()
            if now - self._last_buy < 0.15:
                return
            self._last_buy = now
            name, price, cap, rel, upk, min_year, _ = TRAMS[m]
            if self.s["year"] < min_year: return
            if self.s["money"] >= price:
                self.s["money"] -= price
                self.s["fleet"][m] = self.s["fleet"].get(m, 0) + 1
                self.log(f"✅ {name}")
                self.update_ui(); refresh_all()
            else:
                messagebox.showwarning(tr("msg.error"), tr("msg.no_money"), parent=win)

        def sell_tram(m):
            used = get_assigned_counts(self.s).get(m, 0)
            in_depot = self.s["fleet"].get(m, 0)
            if in_depot <= used:
                messagebox.showwarning(tr("msg.error"), tr("msg.on_line"), parent=win); return
            if in_depot > 0:
                self.s["fleet"][m] -= 1
                refund = TRAMS[m][1] // 2
                self.s["money"] += refund
                self.log(f"♻️ {TRAMS[m][0]} (+{refund}р)")
                self.init_trams(); self.update_ui(); refresh_all()

        def build_tab(tab, items, group, per_page, title):
            for w in tab.winfo_children(): w.destroy()
            max_p = max(1, (len(items) + per_page - 1) // per_page)
            p = page_state[group] % max_p
            hdr = tk.Frame(tab, bg="#1e1e2e", pady=8, padx=10); hdr.pack(fill="x")
            tk.Label(hdr, text=title, font=("Segoe UI", 11, "bold"),
                     fg="#89b4fa", bg="#1e1e2e").pack(side="left")
            nav = tk.Frame(hdr, bg="#1e1e2e"); nav.pack(side="right")
            tk.Button(nav, text="⬅️",
                      command=lambda: change_page(tab, items, group, per_page, title, -1, max_p),
                      bg="#313244", fg="#cdd6f4", font=("Segoe UI", 11, "bold"),
                      relief="flat", padx=12, pady=4, cursor="hand2").pack(side="left", padx=3)
            tk.Label(nav, text=tr("depot.page", p=p + 1, m=max_p),
                     fg="#f9e2af", bg="#1e1e2e",
                     font=("Segoe UI", 10, "bold")).pack(side="left", padx=8)
            tk.Button(nav, text="➡️",
                      command=lambda: change_page(tab, items, group, per_page, title, 1, max_p),
                      bg="#313244", fg="#cdd6f4", font=("Segoe UI", 11, "bold"),
                      relief="flat", padx=12, pady=4, cursor="hand2").pack(side="left", padx=3)

            grid = tk.Frame(tab, bg="#1e1e2e")
            grid.pack(fill="both", expand=True, padx=8, pady=4)
            for c in range(3): grid.columnconfigure(c, weight=1)
            slice_items = items[p * per_page:(p + 1) * per_page]
            for idx, (k, v) in enumerate(slice_items):
                name, price, cap, rel_base, upk, min_year, _ = v
                count = self.s["fleet"].get(k, 0)
                card = tk.Frame(grid, bg="#181825", padx=12, pady=10,
                                highlightbackground="#313244", highlightthickness=1)
                card.grid(row=idx // 3, column=idx % 3, sticky="nsew", padx=5, pady=5)
                if self.s["year"] < min_year:
                    lbl = tk.Label(card, text=tr("depot.locked", name=name, y=min_year),
                                   fg="#6c7086", bg="#181825",
                                   font=("Segoe UI", 10, "bold"),
                                   wraplength=280, justify="left")
                    lbl.pack(anchor="w")
                else:
                    rel = min(99, rel_base + rel_b)
                    lbl = tk.Label(card, text=name, fg="#f9e2af", bg="#181825",
                                   font=("Segoe UI", 10, "bold"),
                                   wraplength=280, justify="left")
                    lbl.pack(anchor="w")
                    l2 = tk.Label(card, text=f"{tr('depot.cap_short', v=cap)}  |  {tr('depot.rel_short', v=rel)}",
                                  fg="#cdd6f4", bg="#181825", font=("Segoe UI", 9))
                    l2.pack(anchor="w")
                    l3 = tk.Label(card, text=f"{tr('depot.upkeep', v=upk)}  |  {tr('depot.col.cnt')}: {count}",
                                  fg="#a6adc8", bg="#181825", font=("Segoe UI", 9, "bold"))
                    l3.pack(anchor="w")
                    bf = tk.Frame(card, bg="#181825"); bf.pack(fill="x", pady=(8, 0))
                    tk.Button(bf, text=f"{tr('btn.buy')} ({price}р)",
                              command=lambda m=k: buy_tram(m),
                              bg="#a6e3a1", fg="#11111b", font=("Segoe UI", 9, "bold"),
                              relief="flat", padx=8, pady=4, cursor="hand2").pack(side="left", padx=2)
                    if count > 0:
                        tk.Button(bf, text=f"{tr('btn.sell')} (+{price // 2}р)",
                                  command=lambda m=k: sell_tram(m),
                                  bg="#f38ba8", fg="#11111b", font=("Segoe UI", 9, "bold"),
                                  relief="flat", padx=8, pady=4, cursor="hand2").pack(side="left", padx=2)
                    for w in (card, lbl, l2, l3):
                        w.bind("<Double-1>", lambda e, m=k: buy_tram(m))

        def change_page(tab, items, group, per_page, title, delta, max_p):
            page_state[group] = (page_state[group] + delta) % max_p
            build_tab(tab, items, group, per_page, title)

        def refresh_all():
            build_tab(tab1, one_items, "one", PER_PAGE_ONE, tr("depot.one_cab"))
            build_tab(tab2, two_items, "two", PER_PAGE_TWO, tr("depot.two_cab"))

        refresh_all()

    def open_routes(self):
        win = tk.Toplevel(self.root)
        win.title(tr("routes.title")); win.geometry("920x620")
        win.configure(bg="#1e1e2e"); self.add_popup(win)
        st = get_stations(self.s)

        def start_new_route():
            win.destroy()
            self.mode = "build_route"
            self.draft = []; self.selected = None; self.hover = None
            self.set_mode("build_route", force=True)
            self.log(tr("routes.draft_hint"))

        def save_draft_route():
            if len(self.draft) < 2:
                messagebox.showwarning(tr("msg.error"), tr("routes.draft_hint"), parent=win); return
            name = simpledialog.askstring(tr("routes.new"), tr("msg.route_name"), parent=win)
            if not name: return
            colors = ["#f77f00", "#00b4d8", "#a6e3a1", "#f38ba8",
                      "#cba6f7", "#fcbf49", "#e63946"]
            self.s["routes"].append({"name": name.strip(), "stops": list(self.draft),
                                     "assigned": {}, "trams": 0, "sme": False,
                                     "color": random.choice(colors)})
            self.draft = []; self.mode = "view"
            self.lbl_mode.config(text=tr("mode.view"), fg="#89b4fa")
            self.log(f"🗺️ {name.strip()}")
            self.redraw(); self.init_trams(); self.update_ui(); refresh()

        def delete_route(idx):
            name = self.s["routes"][idx]["name"]
            if not messagebox.askyesno(tr("routes.title"), tr("routes.del_confirm", name=name), parent=win):
                return
            self.s["routes"].pop(idx)
            self.log(f"❌ {name}")
            self.init_trams(); self.update_ui(); refresh()

        def toggle_sme(idx):
            r = self.s["routes"][idx]
            r.setdefault("assigned", {})
            if not r.get("sme", False):
                if sum(r["assigned"].values()) < 2:
                    messagebox.showwarning(tr("msg.error"), tr("routes.sme_need2"), parent=win); return
                if any(k in NO_SME_TRAMS for k in r["assigned"]):
                    messagebox.showwarning(tr("msg.error"), tr("routes.sme_forbid"), parent=win); return
                r["sme"] = True
                self.log(tr("routes.sme_on", name=r["name"]))
            else:
                r["sme"] = False
                self.log(tr("routes.sme_off_msg", name=r["name"]))
            self.init_trams(); self.update_ui(); refresh()

        def refresh():
            for w in win.winfo_children(): w.destroy()
            tot = sum(self.s["fleet"].values())
            used = sum(r.get("trams", 0) for r in self.s["routes"])
            tk.Label(win, text=tr("routes.on_line", a=used, b=tot),
                     font=("Segoe UI", 11, "bold"), fg="#94e2d5", bg="#1e1e2e").pack(pady=8)

            top = tk.Frame(win, bg="#1e1e2e"); top.pack(pady=4)
            tk.Button(top, text=tr("routes.new"), command=start_new_route,
                      bg="#89b4fa", fg="#11111b", font=("Segoe UI", 10, "bold"),
                      relief="flat", padx=12, pady=6, cursor="hand2").pack(side="left", padx=5)
            if len(self.draft) >= 2:
                tk.Button(top, text=tr("routes.save_draft", n=len(self.draft)),
                          command=save_draft_route, bg="#a6e3a1", fg="#11111b",
                          font=("Segoe UI", 10, "bold"), relief="flat",
                          padx=12, pady=6, cursor="hand2").pack(side="left", padx=5)
            if self.draft:
                tk.Button(top, text=tr("routes.cancel_draft"),
                          command=lambda: (setattr(self, "draft", []),
                                           self.set_mode("view", force=True),
                                           win.destroy()),
                          bg="#f38ba8", fg="#11111b", font=("Segoe UI", 10, "bold"),
                          relief="flat", padx=12, pady=6, cursor="hand2").pack(side="left", padx=5)

            for i, r in enumerate(self.s["routes"]):
                r.setdefault("assigned", {})
                row = tk.Frame(win, bg="#181825", pady=8, padx=10)
                row.pack(fill="x", padx=12, pady=4)
                path = " → ".join(st[c][0] for c in r["stops"] if c in st)
                models = ", ".join(
                    f"{TRAMS[k][0].split(' (')[0]} x{c}"
                    for k, c in r["assigned"].items() if k in TRAMS
                ) or tr("routes.empty")
                sme_tag = tr("routes.sme_tag") if r.get("sme") else ""
                warn = "" if can_route_turnaround(self.s, r) else " " + tr("routes.no_loop")
                tk.Label(row, text=f"{r['name']}{sme_tag}{warn}: {path}\n{models}",
                         fg="#cdd6f4", bg="#181825", font=("Segoe UI", 9),
                         justify="left", wraplength=600).pack(side="left")
                tk.Button(row, text="🗑️", command=lambda idx=i: delete_route(idx),
                          bg="#f38ba8", fg="#11111b", font=("Segoe UI", 9, "bold"),
                          relief="flat", padx=8, pady=4, cursor="hand2").pack(side="right", padx=2)
                tk.Button(row, text=tr("routes.sme"), command=lambda idx=i: toggle_sme(idx),
                          bg="#cba6f7" if r.get("sme") else "#45475a",
                          fg="#11111b" if r.get("sme") else "#cdd6f4",
                          font=("Segoe UI", 9, "bold"), relief="flat",
                          padx=8, pady=4, cursor="hand2").pack(side="right", padx=2)
                tk.Button(row, text=tr("routes.stock"),
                          command=lambda idx=i: self.open_stock(win, idx, refresh),
                          bg="#a6e3a1", fg="#11111b", font=("Segoe UI", 9, "bold"),
                          relief="flat", padx=8, pady=4, cursor="hand2").pack(side="right", padx=2)
        refresh()

    def open_stock(self, parent, idx, on_change=None):
        r = self.s["routes"][idx]
        sub = tk.Toplevel(parent)
        sub.title(tr("routes.stock")); sub.geometry("780x540")
        sub.configure(bg="#1e1e2e"); self.add_popup(sub)

        def refresh():
            for w in sub.winfo_children(): w.destroy()
            ta = set(self.s.get("turnarounds", []))
            has_loops = bool(r["stops"]) and (r["stops"][0] in ta and r["stops"][-1] in ta)
            tk.Label(sub, text=tr("routes.has_loop") if has_loops else tr("routes.no_loop"),
                     font=("Segoe UI", 10, "bold"),
                     fg="#a6e3a1" if has_loops else "#f38ba8",
                     bg="#1e1e2e").pack(pady=(8, 2))
            sme_txt = tr("routes.sme_tag") if r.get("sme") else tr("routes.sme_off")
            tk.Label(sub, text=sme_txt, font=("Segoe UI", 9, "bold"),
                     fg="#cba6f7", bg="#1e1e2e").pack(pady=(0, 6))
            used_all = get_assigned_counts(self.s)
            any_found = False
            for k in list(self.s["fleet"].keys()):
                if self.s["fleet"].get(k, 0) <= 0 or k not in TRAMS: continue
                any_found = True
                name, price, cap, rel_base, upk, min_year, color = TRAMS[k]
                on_this = r["assigned"].get(k, 0)
                free = self.s["fleet"][k] - used_all.get(k, 0)
                cab_tag = " [2-каб.]" if k in TWO_CAB_TRAMS else " [1-каб.]"
                row = tk.Frame(sub, bg="#181825", pady=6, padx=10)
                row.pack(fill="x", padx=14, pady=3)
                tk.Label(row,
                         text=f"{name}{cab_tag} | {tr('depot.cap_short', v=cap)} | "
                              f"{tr('depot.upkeep', v=upk)} | ×{on_this} (свободно: {free})",
                         fg="#cdd6f4", bg="#181825", font=("Segoe UI", 9)).pack(side="left")
                tk.Button(row, text="+1",
                          command=lambda m=k: self.mod_tram(r, m, 1, has_loops, refresh, sub, on_change),
                          bg="#a6e3a1", fg="#11111b", font=("Segoe UI", 9, "bold"),
                          relief="flat", width=4, cursor="hand2").pack(side="right", padx=2)
                tk.Button(row, text="-1",
                          command=lambda m=k: self.mod_tram(r, m, -1, has_loops, refresh, sub, on_change),
                          bg="#f9e2af", fg="#11111b", font=("Segoe UI", 9, "bold"),
                          relief="flat", width=4, cursor="hand2").pack(side="right", padx=2)
            if not any_found:
                tk.Label(sub, text=tr("routes.empty"), fg="#cdd6f4",
                         bg="#1e1e2e", font=("Segoe UI", 10)).pack(pady=30)
        refresh()

    def mod_tram(self, r, model_id, delta, has_loops, refresh, parent, on_change=None):
        used_all = get_assigned_counts(self.s)
        free = self.s["fleet"].get(model_id, 0) - used_all.get(model_id, 0)
        cur = r["assigned"].get(model_id, 0)
        if delta > 0:
            if free <= 0:
                messagebox.showwarning(tr("msg.error"), tr("msg.no_free"), parent=parent); return
            if not has_loops and model_id not in TWO_CAB_TRAMS:
                messagebox.showwarning(tr("msg.error"), tr("msg.no_turnaround"), parent=parent); return
            if r.get("sme") and model_id in NO_SME_TRAMS:
                messagebox.showwarning(tr("msg.error"), tr("routes.sme_forbid"), parent=parent); return
            r["assigned"][model_id] = cur + 1
        else:
            if cur <= 0: return
            if cur == 1:
                del r["assigned"][model_id]
            else:
                r["assigned"][model_id] = cur - 1
        r["trams"] = sum(r["assigned"].values())
        if r.get("sme") and r["trams"] < 2:
            r["sme"] = False
            self.log(tr("routes.sme_off_msg", name=r["name"]))
        self.init_trams()
        self.update_ui()
        refresh()
        if on_change:
            on_change()

    def open_upgrades(self):
        win = tk.Toplevel(self.root)
        win.title(tr("upg.title")); win.geometry("680x560")
        win.configure(bg="#1e1e2e"); self.add_popup(win)

        def refresh():
            for w in win.winfo_children(): w.destroy()
            tk.Label(win, text=tr("hud.money", v=int(self.s["money"])),
                     font=("Segoe UI", 12, "bold"), fg="#f9e2af",
                     bg="#1e1e2e").pack(pady=8)

            def buy_level(key, label, desc, max_lvl, base_cost):
                row = tk.Frame(win, bg="#181825", pady=10, padx=12)
                row.pack(fill="x", padx=14, pady=4)
                lvl = self.s[key]
                cost = int(base_cost * (lvl ** 1.4))
                tk.Label(row, text=f"{label}  —  {desc}", fg="#cdd6f4",
                         bg="#181825", font=("Segoe UI", 10, "bold")).pack(side="left")
                if lvl >= max_lvl:
                    tk.Label(row, text=tr("upg.max"), fg="#a6e3a1", bg="#181825",
                             font=("Segoe UI", 9, "bold")).pack(side="right", padx=6)
                else:
                    def do():
                        c = int(base_cost * (self.s[key] ** 1.4))
                        if self.s["money"] < c:
                            messagebox.showwarning(tr("msg.error"), tr("msg.no_money"), parent=win); return
                        self.s["money"] -= c
                        self.s[key] += 1
                        self.update_ui(); refresh()
                    tk.Button(row, text=tr("upg.buy_btn", v=cost), command=do,
                              bg="#a6e3a1", fg="#11111b", font=("Segoe UI", 9, "bold"),
                              relief="flat", padx=10, pady=4, cursor="hand2").pack(side="right", padx=4)

            buy_level("sub_lvl", tr("upg.sub", lvl=self.s["sub_lvl"]), tr("upg.desc_sub"), 5, 4000)
            buy_level("trk_lvl", tr("upg.trk", lvl=self.s["trk_lvl"]), tr("upg.desc_trk"), 5, 3500)
            buy_level("plt_lvl", tr("upg.plt", lvl=self.s["plt_lvl"]), tr("upg.desc_plt"), 5, 3000)

            for key, title, cost in [
                ("low_floor", tr("upg.low"), 15000),
                ("async_motors", tr("upg.async"), 12000),
                ("tisu", tr("upg.tisu"), 18000),
                ("sleeperless", tr("upg.sleeperless"), 14000),
                ("dedicated_lanes", tr("upg.dedicated"), 10000),
            ]:
                row = tk.Frame(win, bg="#181825", pady=8, padx=12)
                row.pack(fill="x", padx=14, pady=4)
                tk.Label(row, text=title, fg="#cdd6f4", bg="#181825",
                         font=("Segoe UI", 10, "bold")).pack(side="left")
                if self.s.get(key):
                    tk.Label(row, text=tr("upg.owned"), fg="#a6e3a1",
                             bg="#181825", font=("Segoe UI", 9, "bold")).pack(side="right", padx=6)
                else:
                    def buy_one(k=key, c=cost):
                        if self.s["money"] < c:
                            messagebox.showwarning(tr("msg.error"), tr("msg.no_money"), parent=win); return
                        self.s["money"] -= c
                        self.s[k] = True
                        self.update_ui(); refresh()
                    tk.Button(row, text=tr("upg.buy_btn", v=cost), command=buy_one,
                              bg="#89b4fa", fg="#11111b", font=("Segoe UI", 9, "bold"),
                              relief="flat", padx=10, pady=4, cursor="hand2").pack(side="right", padx=4)
        refresh()

    def open_mayor(self):
        win = tk.Toplevel(self.root)
        win.title(tr("mayor.title")); win.geometry("620x420")
        win.configure(bg="#1e1e2e"); self.add_popup(win)

        def refresh():
            for w in win.winfo_children(): w.destroy()
            tk.Label(win,
                     text=tr("mayor.cur", m=self.s["mayor"], g=self.s["guards"], cash=int(self.s["money"])),
                     font=("Segoe UI", 11, "bold"), fg="#f38ba8", bg="#1e1e2e").pack(pady=12)
            ph = mayor_phase(self.s["mayor"])
            tk.Label(win, text=tr(f"story.phase{ph}"), font=("Segoe UI", 10, "bold"),
                     fg="#f9e2af", bg="#1e1e2e").pack(pady=(0, 12))

            def hire_guard():
                if self.s["money"] < 900:
                    messagebox.showwarning(tr("msg.error"), tr("msg.no_money"), parent=win); return
                self.s["money"] -= 900
                self.s["guards"] += 1
                self.update_ui(); refresh()

            def article():
                if self.s["money"] < 1500:
                    messagebox.showwarning(tr("msg.error"), tr("msg.no_money"), parent=win); return
                self.s["money"] -= 1500
                self.s["mayor"] = max(0, self.s["mayor"] - 20)
                self.s["rep"] = min(100, self.s["rep"] + 8)
                self.s["mayor_phase"] = mayor_phase(self.s["mayor"])
                self.update_ui(); refresh()

            def strike():
                if self.s["rep"] < 40:
                    messagebox.showwarning(tr("msg.error"), tr("msg.no_money"), parent=win); return
                self.s["mayor"] = max(0, self.s["mayor"] - 35)
                self.s["rep"] = max(0, self.s["rep"] - 10)
                self.s["mayor_phase"] = mayor_phase(self.s["mayor"])
                self.update_ui(); refresh()

            for desc, cmd, bg in [
                (tr("mayor.guard_desc"), hire_guard, "#a6e3a1"),
                (tr("mayor.article_desc"), article, "#89b4fa"),
                (tr("mayor.strike_desc"), strike, "#f9e2af"),
            ]:
                tk.Button(win, text=desc, command=cmd, bg=bg, fg="#11111b",
                          font=("Segoe UI", 10, "bold"), relief="flat",
                          padx=12, pady=10, cursor="hand2", wraplength=560,
                          justify="left").pack(fill="x", padx=20, pady=6)
        refresh()

    def next_day(self):
        inc, upk, sr, trk, tot, act, pax = calc_economy(self.s)
        profit = (inc - upk) if not self.s.get("godmode") else abs(inc) + 5000
        self.s["money"] += profit
        d = self.s["day"]; m = month_name(self.s["month"]); y = self.s["year"]
        self.log(tr("daily_log", d=d, m=m, y=y, p=profit, act=act))

        # Случайные сбои/сходы
        if not self.s.get("godmode"):
            if random.randint(1, 100) <= max(1, sr // 8):
                loss = min(2000, max(0, int(self.s["money"] * 0.05)))
                self.s["money"] -= loss
                self.s["rep"] = max(0, self.s["rep"] - 2)
                self.log(f"⚠️ Сбой подстанции: -{loss}р, -2% любви")
            if random.randint(1, 100) <= max(1, trk // 8):
                loss = min(2500, max(0, int(self.s["money"] * 0.06)))
                self.s["money"] -= loss
                self.s["rep"] = max(0, self.s["rep"] - 3)
                self.log(f"⚠️ Сход вагона: -{loss}р, -3% любви")

        # Сюжет/мэр
        if self.s.get("story"):
            growth = max(0.0, 0.5 - self.s["guards"] * 0.05)
            if self.s["mayor"] >= 30:
                growth *= 1.5
            self.s["mayor"] = min(100.0, self.s["mayor"] + growth)
            self.s["mayor_phase"] = mayor_phase(self.s["mayor"])

        # Случайная новость
        if random.random() < 0.15:
            era = "ussr" if y <= 1991 else "post"
            pool = [ev for ev in NEWS_EVENTS if ev[2] in ("all", era)]
            if pool:
                key, _, _ = random.choice(pool)
                self.s["news_key"] = key
                if key == "rep_up_15":
                    self.s["rep"] = min(100, self.s["rep"] + 15)
                elif key == "rep_up_10":
                    self.s["rep"] = min(100, self.s["rep"] + 10)
                elif key == "mayor_down":
                    self.s["mayor"] = max(0, self.s["mayor"] - 10)
                    self.s["mayor_phase"] = mayor_phase(self.s["mayor"])
                elif key == "grant":
                    self.s["money"] += 8000
                elif key == "admin_remove":
                    self.s["mayor"] = min(100, self.s["mayor"] + 15)
                    self.s["mayor_phase"] = mayor_phase(self.s["mayor"])
                elif key == "ussr_worst":
                    self.s["rep"] = max(0, self.s["rep"] - 5)
                else:
                    self.s["news_mod"] = key if key in ("elec_up", "boom", "comp", "cheap_fix",
                                                        "ussr_best", "gensec_ride",
                                                        "gup_auto_bankrupt", "gup_trolley_bankrupt") else "none"

        # Дата
        self.s["day"] += 1
        if self.s["day"] > 30:
            self.s["day"] = 1
            self.s["month"] += 1
            if self.s["month"] > 12:
                self.s["month"] = 1
                self.s["year"] += 1

        # Проверка победы/поражения
        if self.s["mayor"] >= 100:
            messagebox.showerror(tr("msg.defeat"), tr("msg.defeat"))
            self.confirm_menu(skip_ask=True)
            return
        if not self.s.get("won") and (self.s["rep"] >= 95 and self.s["mayor"] <= 15 or self.s["year"] >= 2050):
            self.s["won"] = True
            ep = tr("epilogue.text", city=city_display_name(self.city_id), year=self.s["year"],
                    money=int(self.s["money"]), km=total_km(self.s), rep=self.s["rep"],
                    trams=sum(self.s["fleet"].values()), routes=len(self.s["routes"]))
            messagebox.showinfo(tr("epilogue.title"), ep)

        self.redraw()
        self.init_trams()
        self.update_ui()

    def save(self):
        try:
            self.s["version"] = VERSION
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.s, f, ensure_ascii=False, indent=2)
            self.log(tr("saved_ok"))
            messagebox.showinfo(tr("msg.saved"), tr("saved_ok"))
        except Exception as e:
            messagebox.showerror(tr("msg.error"), str(e))

    def save_slot(self):
        """Сохранить игру в именованный слот (выбор сохранений в меню)."""
        name = simpledialog.askstring(tr("btn.save_slot"), tr("saves.name_prompt"))
        if not name:
            return
        try:
            path = slot_path(BASE_DIR, name)
            self.s["version"] = VERSION
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.s, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror(tr("msg.error"), str(e))
            return
        self.log(tr("saves.slot_saved", name=os.path.basename(path)))
        messagebox.showinfo(tr("msg.saved"),
                            tr("saves.slot_saved", name=os.path.basename(path)))

    def cheat(self):
        """Классическое чит-меню: ввод чит-кода латиницей (кнопка «⌨️»).

        Список кодов — в README и в docstring ``core.apply_cheat``.
        """
        code = simpledialog.askstring(tr("btn.cheat"), tr("cheat.prompt"))
        if not code:
            return
        self.log(apply_cheat(self.s, code))
        self.update_ui()

    def confirm_menu(self, skip_ask=False):
        if not skip_ask:
            if not messagebox.askyesno(tr("btn.menu"), tr("msg.confirm_exit")):
                return
            self.save()
        self.alive = False
        if self.anim_id:
            try: self.root.after_cancel(self.anim_id)
            except Exception: pass
        self.close_popups()
        self.root.unbind("<KeyPress>")
        self.root.unbind("<Escape>")
        self.back_cb()
def show_splash(root: tk.Tk, duration_ms: int = 3000) -> None:
    """Заставка перед игрой: чёрный экран с титрами проекта.

    Закрывается кликом, любой клавишей или через ``duration_ms``.
    """
    splash = tk.Toplevel(root)
    splash.overrideredirect(True)
    splash.attributes("-topmost", True)
    splash.configure(bg="#000000")
    w = splash.winfo_screenwidth(); h = splash.winfo_screenheight()
    splash.geometry(f"{w}x{h}+0+0")
    tk.Label(splash, text="ET2M 067", font=("Segoe UI", 54, "bold"),
             fg="#f9e2af", bg="#000000").place(relx=0.5, rely=0.42, anchor="center")
    tk.Label(splash, text="QWEN \\ DEEPSEEK \\ Google AI",
             font=("Segoe UI", 16), fg="#a6adc8",
             bg="#000000").place(relx=0.5, rely=0.55, anchor="center")
    tk.Label(splash, text=f"v{VERSION} by ЭТ2М067",
             font=("Segoe UI", 12, "bold"), fg="#6c7086",
             bg="#000000").place(relx=0.5, rely=0.95, anchor="center")

    def close(event=None):
        try:
            splash.destroy()
        except Exception:
            pass

    splash.bind("<Button-1>", close)
    splash.bind("<KeyPress>", close)
    splash.after(duration_ms, close)
    splash.focus_set()


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    show_splash(root)
    root.mainloop()
