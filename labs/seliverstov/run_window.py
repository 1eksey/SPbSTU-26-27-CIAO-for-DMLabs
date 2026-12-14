from tkinter import messagebox, ttk

from ciao.visualization.ui import UIErrorInfo


class RunWindow(ttk.Frame):
    def setup_run(self, bar, fields):
        self.fields = fields
        self.running = False
        self.auto = False
        self.job = None

        self.start_event = ttk.Button(self)
        self.step_event = ttk.Button(self)
        self.start.configure(command=self.begin)
        self.step.configure(command=self.advance)
        self.finish = ttk.Button(bar, text="До конца", command=self.run_all)
        self.finish.pack(side="left", padx=4)
        self.counter = ttk.Label(self, text="Тики: 0")
        self.counter.grid(row=8, column=0, sticky="w", pady=(6, 0))

    def lock(self, active):
        self.running = active
        for field in self.fields:
            field.state(["disabled"] if active else ["!disabled"])
        self.start.configure(state="disabled" if active else "normal")
        self.step.configure(state="disabled")
        self.finish.configure(state="disabled" if active else "normal")

    def begin(self):
        self.lock(True)
        self.counter.configure(text="Тики: 0")
        self.start_event.invoke()

    def advance(self):
        self.job = None
        self.step.configure(state="disabled")
        self.finish.configure(state="disabled")
        self.step_event.invoke()

    def run_all(self):
        self.auto = True
        if self.running:
            self.advance()
        else:
            self.begin()

    def receive(self, row):
        self.render(row)
        self.counter.configure(text=f"Тики: {row.ticks}")
        if row.last:
            self.auto = False
            self.lock(False)
        elif self.auto:
            self.job = self.after_idle(self.advance)
        else:
            self.step.configure(state="normal")
            self.finish.configure(state="normal")

    def show_error(self, error: UIErrorInfo):
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None
        self.auto = False
        self.lock(False)
        messagebox.showerror(error.title, error.message, parent=self)
