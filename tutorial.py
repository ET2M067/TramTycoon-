import tkinter as tk
from i18n import tr

PAGES = 5
def show_tutorial(root):
    win = tk.Toplevel(root); win.title(tr("tut.title")); win.geometry("640x420"); win.configure(bg="#1e1e2e")
    win.bind("<Escape>", lambda e: win.destroy())
    st = {"p": 0}
    def refresh():
        for w in win.winfo_children(): w.destroy()
        p = st["p"] + 1
        tk.Label(win, text=tr(f"tut.page{p}.title"), font=("Segoe UI", 16, "bold"), fg="#f9e2af", bg="#1e1e2e").pack(pady=(20,10))
        tk.Label(win, text=tr(f"tut.page{p}.text"), font=("Segoe UI", 11), fg="#cdd6f4", bg="#1e1e2e", wraplength=560, justify="left").pack(padx=20, pady=10, fill="both", expand=True)
        tk.Label(win, text=tr("tut.page_of", i=p, n=PAGES), fg="#6c7086", bg="#1e1e2e").pack()
        b = tk.Frame(win, bg="#1e1e2e"); b.pack(pady=12)
        if st["p"] > 0:
            tk.Button(b, text=tr("tut.prev"), command=lambda: (st.__setitem__("p", st["p"]-1), refresh()), bg="#313244", fg="#cdd6f4", font=("Segoe UI", 10, "bold"), relief="flat", padx=12, pady=6).pack(side="left", padx=6)
        if st["p"] < PAGES-1:
            tk.Button(b, text=tr("tut.next"), command=lambda: (st.__setitem__("p", st["p"]+1), refresh()), bg="#89b4fa", fg="#11111b", font=("Segoe UI", 10, "bold"), relief="flat", padx=12, pady=6).pack(side="left", padx=6)
        else:
            tk.Button(b, text=tr("tut.close"), command=win.destroy, bg="#a6e3a1", fg="#11111b", font=("Segoe UI", 10, "bold"), relief="flat", padx=12, pady=6).pack(side="left", padx=6)
    refresh()