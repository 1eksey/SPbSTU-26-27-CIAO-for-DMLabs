import tkinter as tk
from tkinter import ttk

from ..contracts import MAX_BITS, Row, Start


from ...run_window import RunWindow


class Window(RunWindow):
    height = 32

    def __init__(self, root):
        super().__init__(root, padding=16)
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)
        bar = ttk.Frame(self)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        ttk.Label(bar, text="Число битов").pack(side="left")
        self.size = ttk.Combobox(bar, state="readonly", width=4,
                                 values=list(range(1, MAX_BITS + 1)))
        self.size.set("3")
        self.size.pack(side="left", padx=10)
        self.start = ttk.Button(bar, text="Начать")
        self.start.pack(side="left")
        self.step = ttk.Button(bar, text="Шаг", state="disabled")
        self.step.pack(side="left", padx=8)
        self.setup_run(bar, [self.size])
        self.history = []
        self.columns = tk.BooleanVar(value=True)
        ttk.Checkbutton(bar, text="По столбцам", variable=self.columns,
                        command=self.redraw).pack(side="right")
        self.header = tk.Canvas(self, height=self.height, highlightthickness=0)
        self.header.grid(row=1, column=0, sticky="ew")
        self.body = ttk.Frame(self)
        self.table = tk.Canvas(self.body, bg="white", highlightthickness=0)
        self.side = tk.Canvas(self.body, width=58, highlightthickness=0)
        self.body.grid(row=2, column=0, sticky="nsew")
        self.side.pack(side="left", fill="y")
        self.table.pack(side="left", fill="both", expand=True)
        self.horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.table.xview)
        self.table.configure(xscrollcommand=self.horizontal.set)
        scroll = ttk.Scrollbar(self, command=self.table.yview)
        self.scroll = scroll
        scroll.grid(row=2, column=1, sticky="ns")
        self.table.configure(yscrollcommand=self.sync_scroll, yscrollincrement=self.height)
        self.side.bind("<MouseWheel>", self.wheel)
        self.table.bind("<MouseWheel>", self.wheel)
        self.status = ttk.Label(self, text="Выберите число битов и нажмите «Начать».")
        self.status.grid(row=4, column=0, sticky="w", pady=(12, 0))

    def wheel(self, event):
        if self.columns.get():
            self.table.xview_scroll(-1 if event.delta > 0 else 1, "units")
            return
        self.table.yview_scroll(-1 if event.delta > 0 else 1, "units")

    def read_start(self) -> Start:
        return Start(int(self.size.get()))

    def cell(self, canvas, x, y, width, value, bg, fg):
        canvas.create_rectangle(x, y, x + width, y + self.height,
                                fill=bg, outline="#dce4ec")
        canvas.create_text(x + width / 2, y + self.height / 2, text=str(value),
                           fill=fg, font=("Consolas", 12, "bold"))

    def redraw(self):
        for canvas in (self.table, self.side, self.header):
            canvas.delete("all")
        self.table.configure(scrollregion=(0, 0, 0, 0))
        self.table.xview_moveto(0)
        self.table.yview_moveto(0)
        if not self.history:
            return
        n = len(self.history[0].bits)
        self.height = 32
        if self.columns.get():
            self.header.grid_remove()
            self.horizontal.grid(row=3, column=0, sticky="ew")
            self.width = 56
            for k in range(n + 1):
                self.cell(self.side, 0, k * self.height, 58, f"G{k}" if k else "i",
                          "#20334b", "white")
            self.side.configure(scrollregion=(0, 0, 58, (n + 1) * self.height),
                                yscrollincrement=self.height)
            self.side.yview_moveto(0)
        else:
            self.header.grid()
            self.horizontal.grid_remove()
            self.width = min(90, (self.winfo_width() - 130) // n)
            self.cell(self.header, 0, 0, 58, "i", "#20334b", "white")
            for k in range(n):
                self.cell(self.header, 58 + k * self.width, 0, self.width,
                          f"G{k+1}", "#20334b", "white")
        for row in self.history:
            self.paint(row)
        self.follow(self.history[-1])

    def paint(self, row):
        vertical = self.columns.get()
        x, y = (row.i * self.width, 0) if vertical else (0, row.i * self.height)
        self.cell(self.table if vertical else self.side, x, y,
                  self.width if vertical else 58, row.i, "#edf2f7", "#43566d")
        for k, bit in enumerate(row.bits):
            changed = k + 1 == row.p
            self.cell(self.table, x if vertical else k * self.width, (k + 1) * self.height if vertical else y, self.width, bit,
                      "#08776e" if changed else "white",
                      "white" if changed else "#20334b")

    def follow(self, row):
        n = len(row.bits)
        if self.columns.get():
            self.table.configure(scrollregion=(0, 0, (row.i + 1) * self.width, (n + 1) * self.height))
            self.table.xview_moveto(1)
        else:
            bottom = (row.i + 1) * self.height
            self.table.configure(scrollregion=(0, 0, n * self.width, bottom))
            self.side.configure(scrollregion=(0, 0, 58, bottom), yscrollincrement=self.height)
            self.table.yview_moveto(1)

    def sync_scroll(self, first, last):
        self.scroll.set(first, last)
        self.side.yview_moveto(first)

    def render(self, row: Row):
        n = len(row.bits)
        if row.i == 0:
            self.history = [row]
            self.redraw()
            self.start.configure(text="Заново")
        else:
            self.history.append(row)
            self.paint(row)
            self.follow(row)
        detail = "Начальное слово" if not row.i else f"Q(i) = {row.q}    Изменён G{row.p}"
        end = "    Готово" if row.last else ""
        self.status.configure(text=f"{row.i + 1} из {1 << n}    {detail}{end}")
