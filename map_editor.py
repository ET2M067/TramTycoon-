import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import data_cities
from i18n import tr
from modding import save_city_mod

class MapEditor(tk.Toplevel):
    def __init__(self, parent, on_save):
        super().__init__(parent)
        self.title(tr("menu.editor")); self.geometry("900x650"); self.configure(bg="#1e1e2e")
        self.on_save = on_save
        self.stations = {}
        self.tracks = []
        self.mode = "view"
        self.sel = None
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Configure>", lambda e: self.redraw() if e.widget == self else None)

        top = tk.Frame(self, bg="#181825", pady=6, padx=10); top.pack(fill="x")
        self.lbl = tk.Label(top, text="", fg="#cdd6f4", bg="#181825", font=("Segoe UI", 9, "bold")); self.lbl.pack(side="left")
        for text, m in [("➕ " + tr("btn.build_station"), "add"), ("🛤️ " + tr("btn.build_track"), "link"),
                        ("🗑️", "del")]:
            tk.Button(top, text=text, command=lambda mm=m: self.set_mode(mm), bg="#89b4fa", fg="#11111b",
                      font=("Segoe UI", 9, "bold"), relief="flat", padx=8, pady=4).pack(side="right", padx=3)
        tk.Button(top, text=tr("settings.save"), command=self.save, bg="#a6e3a1", fg="#11111b",
                  font=("Segoe UI", 9, "bold"), relief="flat", padx=8, pady=4).pack(side="right", padx=3)
        self.canvas = tk.Canvas(self, bg="#22333b", highlightthickness=2, highlightbackground="#45475a")
        self.canvas.pack(fill="both", expand=True, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.on_click)
        self.redraw()

    def set_mode(self, m):
        self.mode = m; self.sel = None
        self.lbl.config(text={"add": tr("editor.add"),
                              "link": tr("editor.link"),
                              "del": tr("editor.del")}.get(m, ""))
        self.redraw()

    def on_click(self, e):
        hit = None
        for k, v in self.stations.items():
            if abs(e.x - v[1]) <= 18 and abs(e.y - v[2]) <= 18:
                hit = k; break
        if self.mode == "add":
            if hit: return
            name = simpledialog.askstring(tr("btn.build_station"), tr("msg.station_name"), parent=self)
            if not name: return
            k = f"st{len(self.stations)+1}"
            self.stations[k] = [name.strip(), e.x, e.y, random.randint(80, 150)]
            self.redraw()
        elif self.mode == "link":
            if not hit: return
            if self.sel is None: self.sel = hit
            elif self.sel != hit:
                self.tracks.append([self.sel, hit]); self.sel = None; self.redraw()
        elif self.mode == "del":
            if hit:
                self.stations.pop(hit, None)
                self.tracks = [t for t in self.tracks if hit not in t]
                self.redraw()

    def redraw(self):
        self.canvas.delete("all")
        w = max(900, self.canvas.winfo_width())
        h = max(650, self.canvas.winfo_height())
        for i in range(0, w, 50): self.canvas.create_line(i, 0, i, h, fill="#2a3d45")
        for j in range(0, h, 50): self.canvas.create_line(0, j, w, j, fill="#2a3d45")
        for a, b in self.tracks:
            if a in self.stations and b in self.stations:
                _, x1, y1, _ = self.stations[a]; _, x2, y2, _ = self.stations[b]
                self.canvas.create_line(x1, y1, x2, y2, fill="#adb5bd", width=5)
        for k, (name, x, y, pax) in self.stations.items():
            c = "#a6e3a1" if k == self.sel else "#f4a261"
            self.canvas.create_oval(x-9, y-9, x+9, y+9, fill=c, outline="#111", width=2)
            self.canvas.create_text(x, y-18, text=name, fill="#f1faee", font=("Segoe UI", 8, "bold"))

    def save(self):
        if len(self.stations) < 2:
            messagebox.showwarning(tr("msg.error"), tr("editor.min2"), parent=self); return
        cid = simpledialog.askstring(tr("settings.save"), tr("editor.id"), parent=self)
        if not cid: return
        cid = cid.strip().lower().replace(" ", "_")
        if cid in data_cities.CITIES:
            if not messagebox.askyesno(tr("settings.save"), tr("editor.overwrite", cid=cid), parent=self):
                return
        cname = simpledialog.askstring(tr("settings.save"), tr("editor.name"), parent=self) or cid
        data = {
            "name": cname.strip(),
            "desc": "",
            "stations": {k: [v[0], v[1], v[2], v[3]] for k, v in self.stations.items()},
            "start_tracks": [list(t) for t in self.tracks],
            "start_routes": [], "water": [], "labels": [],
        }
        save_city_mod(cid, data)
        messagebox.showinfo(tr("msg.saved"), tr("editor.saved", cid=cid), parent=self)
        self.on_save()