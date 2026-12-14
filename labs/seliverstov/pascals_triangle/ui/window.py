import tkinter as tk
from tkinter import ttk

from ..contracts import Frame, Start


from ...run_window import RunWindow


class Window(RunWindow):
    width, height = 88, 36

    def __init__(self, root):
        super().__init__(root, padding=16)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        bar = ttk.Frame(self)
        bar.grid(row=0, column=0, sticky="ew")
        self.inputs = []
        for label, default in (("m", 5), ("n", 3)):
            ttk.Label(bar, text=label).pack(side="left")
            box = ttk.Combobox(bar, state="readonly", width=4, values=list(range(25)))
            box.set(str(default))
            box.pack(side="left", padx=(6, 18))
            self.inputs.append(box)
        self.start = ttk.Button(bar, text="Начать")
        self.start.pack(side="left")
        self.step = ttk.Button(bar, text="Шаг", state="disabled")
        self.step.pack(side="left", padx=8)
        self.setup_run(bar, self.inputs)
        self.title = ttk.Label(self, text="Выберите m и n и нажмите «Начать».")
        self.title.grid(row=1, column=0, sticky="w", pady=12)
        self.canvas = tk.Canvas(self, bg="#f3f6fa", highlightthickness=0)
        self.canvas.grid(row=2, column=0, sticky="nsew")
        for axis, pos in (("x", (3, 0, "ew")), ("y", (2, 1, "ns"))):
            scroll = ttk.Scrollbar(self, orient="horizontal" if axis == "x" else "vertical",
                                   command=getattr(self.canvas, axis + "view"))
            scroll.grid(row=pos[0], column=pos[1], sticky=pos[2])
            self.canvas.configure(**{axis + "scrollcommand": scroll.set})
        self.canvas.bind("<MouseWheel>", lambda e: self.canvas.yview_scroll(
            -1 if e.delta > 0 else 1, "units"))
        self.caption = ttk.Label(self, font=("Segoe UI", 13, "bold"), foreground="#086855")
        self.caption.grid(row=4, column=0, sticky="w", pady=(12, 0))
        self.cells = {}

    def read_start(self) -> Start:
        return Start(*(int(box.get()) for box in self.inputs))

    def cell(self, i, j, value, color, ink="#172f47"):
        x, y = (j + 1) * self.width, (i + 1) * self.height
        c = self.canvas
        c.create_rectangle(x, y, x + self.width, y + self.height,
                           fill=color, outline="#d5dfe8")
        c.create_text(x + self.width / 2, y + self.height / 2, text=str(value),
                      fill=ink, font=("Consolas", 12, "bold"))

    def render(self, row: Frame):
        m, n, k = row.args.m, row.args.n, row.args.k
        r = m - k
        i, j = row.i, row.j
        c = self.canvas
        c.delete("all")
        self.start.configure(text="Заново")
        self.step.configure(text="Итог" if (i, j) == (r, k) else "Шаг")
        if k <= 1:
            self.cells.clear()
            self.title.configure(text=f"C({m}, {n})   •   Граничный случай")
            self.caption.configure(text=f"C({m}, {n}) = {row.result}")
            reason = "n > m" if n > m else ("n = 0 или n = m" if not k else "n = 1 или n = m − 1")
            c.configure(scrollregion=(0, 0, 440, 120))
            c.create_text(24, 36, anchor="w", text=reason, font=("Segoe UI", 14))
            return
        self.title.configure(text=f"C({m}, {n})     k = min({n}, {m} − {n}) = {k}"
                                  f"     Строки 0…{r}     Столбцы 0…{k}")
        if row.last:
            i, j = r, k
            text = f"C({m}, {n}) = {row.result}"
        elif not i:
            self.cells = {(0, b): 1 for b in range(k + 1)}
            self.cells.update({(a, 0): 1 for a in range(r + 1)})
            text = "Начальная строка и левый столбец заполнены единицами"
        else:
            self.cells[i, j] = row.above + row.left
            text = f"i = {i}    j = {j}       {row.above} + {row.left} = {self.cells[i, j]}"
        self.caption.configure(text=text)
        for a in range(-1, r + 1):
            for b in range(-1, k + 1):
                if min(a, b) < 0:
                    label = "i / j" if a == b else max(a, b)
                    self.cell(a, b, label, "#20334b", "white")
                elif i and (a, b) == (i, j):
                    self.cell(a, b, self.cells[a, b], "#08776e", "white")
                else:
                    operand = i and (a, b) in ((i - 1, j), (i, j - 1))
                    bg = "#ffda8b" if operand else ("#e3eef8" if not a*b else "white")
                    self.cell(a, b, self.cells.get((a, b), ""), bg)
        w, h = (k + 2) * self.width, (r + 2) * self.height
        c.configure(scrollregion=(0, 0, w, h))
        c.xview_moveto(max(0, ((j + 2) * self.width - c.winfo_width()) / w))
        c.yview_moveto(max(0, ((i + 2) * self.height - c.winfo_height()) / h))
