import tkinter as tk
from tkinter import ttk

from ..contracts import Frame, Start


from ...run_window import RunWindow


class Window(RunWindow):
    def __init__(self, root):
        super().__init__(root, padding=16)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)
        bar = ttk.Frame(self)
        bar.grid(row=0, column=0, sticky="ew")
        ttk.Label(bar, text="Веса A, B, C, …").pack(side="left")
        self.text = tk.StringVar(value="35 25 20 12 8")
        self.entry = ttk.Entry(bar, textvariable=self.text)
        self.entry.pack(side="left", fill="x", expand=True, padx=10)
        self.start = ttk.Button(bar, text="Начать")
        self.start.pack(side="left")
        self.step = ttk.Button(bar, text="Шаг", state="disabled")
        self.step.pack(side="left", padx=(8, 0))
        self.setup_run(bar, [self.entry])
        self.hint = ttk.Label(self)
        self.hint.grid(row=1, column=0, sticky="w", pady=6)
        self.title = ttk.Label(self, text="Введите данные и нажмите «Начать».",
                               font=("Segoe UI", 11, "bold"))
        self.title.grid(row=2, column=0, sticky="w", pady=(6, 10))
        self.canvas = tk.Canvas(self, bg="#f4f7fb", highlightthickness=0)
        self.canvas.grid(row=3, column=0, sticky="nsew")
        for axis, pos in (("x", (4, 0, "ew")), ("y", (3, 1, "ns"))):
            scroll = ttk.Scrollbar(self, orient="horizontal" if axis == "x" else "vertical",
                                   command=getattr(self.canvas, axis + "view"))
            scroll.grid(row=pos[0], column=pos[1], sticky=pos[2])
            self.canvas.configure(**{axis + "scrollcommand": scroll.set})
        self.canvas.bind("<MouseWheel>", lambda e: self.canvas.yview_scroll(
            -1 if e.delta > 0 else 1, "units"))
        self.sums = ttk.Label(self, font=("Segoe UI", 11), foreground="#155e59")
        self.sums.grid(row=5, column=0, sticky="w", pady=(10, 4))
        self.status = ttk.Label(self)
        self.status.grid(row=6, column=0, sticky="w")
        self.text.trace_add("write", self.validate_input)
        self.validate_input()

    def validate_input(self, *_):
        try:
            self.read_start()
        except ValueError as error:
            self.start.configure(state="disabled")
            self.finish.configure(state="disabled")
            self.hint.configure(text=str(error), foreground="#a02a23")
        else:
            self.start.configure(state="normal")
            self.finish.configure(state="normal")
            self.hint.configure(text="2–16 весов или вероятностей через пробел. Изменения применяются при запуске.",
                                foreground="#52667c")

    def read_start(self) -> Start:
        return Start.parse(self.text.get())

    def cell(self, x, y, width, value, bg, ink):
        self.canvas.create_rectangle(x, y, x + width, y + 34, fill=bg, outline="#d6e0ea")
        self.canvas.create_text(x + width / 2, y + 17, text=str(value), fill=ink,
                                font=("Consolas", 11, "bold"))

    def render(self, row: Frame):
        c = self.canvas
        c.delete("all")
        p = row.args.weights
        n, total = len(p), sum(p)
        part = row.active
        count = max(4, max(map(len, row.codes)))
        widths = [48, 80, 120, 46, 180] + [42] * count
        labels = ["i", "Символ", "P[i]", "ℓ", "Код"] + [f"k{j+1}" for j in range(count)]
        x = 0
        for width, label in zip(widths, labels):
            self.cell(x, 0, width, label, "#20334b", "white")
            x += width
        for i, code in enumerate(row.codes, 1):
            active = part and part.b <= i <= part.e
            pale, dark = ("#d5f3eb", "#08776e") if i <= row.m else ("#ffebcc", "#a14d05")
            values = [i, row.args.names[i-1], f"{p[i-1]/total:.6g}", len(code), code or "—"]
            values += list(code.ljust(count))
            x = 0
            for col, (width, value) in enumerate(zip(widths, values)):
                fresh = active and col == 4 + part.k
                bg = dark if fresh else (pale if active else "white")
                self.cell(x, 34*i, width, value, bg, "white" if fresh else "#20334b")
                x += width
        height = 34 * (n + 1)
        c.configure(scrollregion=(0, 0, x, height))
        if part:
            b, e, m = part.b, part.e, row.m
            c.create_line(0, m*34+34, x, m*34+34, fill="#233e5d", width=2)
            self.title.configure(text=f"Шаг {n-1-remaining_splits(row)} из {n-1}     [{b}…{e}]     m = {m}     k = {part.k}")
            left, right = sum(p[b-1:m]), sum(p[m:e])
            self.sums.configure(text=f"0   [{b}…{m}]   Σ = {left/total:.6g}        "
                                     f"1   [{m+1}…{e}]   Σ = {right/total:.6g}        "
                                     f"Δ = {abs(left-right)/total:.6g}")
            c.yview_moveto(max(0, min((b-1)*34, m*34-c.winfo_height()/2) / height))
            c.xview_moveto(max(0, (x-c.winfo_width()) / x))
        else:
            self.title.configure(text="Символы упорядочены по убыванию вероятности")
            self.sums.configure(text="Зелёная группа получит бит 0, оранжевая — бит 1.")
            c.xview_moveto(0)
            c.yview_moveto(0)
        if row.last:
            mean = sum(w*len(code) for w, code in zip(p, row.codes)) / total
            message = f"Готово. Средняя длина кода — {mean:.6g} бит на символ."
        else:
            top = row.pending[-1]
            message = f"Следующий отрезок [{top.b}…{top.e}]     В стеке отрезков — {len(row.pending)}"
        self.status.configure(text=message)
        self.start.configure(text="Заново")


def remaining_splits(row: Frame) -> int:
    return sum(s.e - s.b for s in row.pending)
