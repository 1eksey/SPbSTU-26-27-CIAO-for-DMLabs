import tkinter as tk

from ciao import FactoryPayloadSource, Runtime
from ciao.visualization.tkinter_connection import TkConnection
from .automatos.view import View
from .contracts import Start
from .program import build_program
from .ui.window import Window


def main():
    program, view = build_program()
    runtime = Runtime(program)
    root = tk.Tk()
    root.title("Алгоритм Фано")
    root.geometry("940x590")
    root.minsize(760, 420)
    window = Window(root)
    window.pack(fill="both", expand=True)
    connection = TkConnection(root, runtime, window)
    connection.bind_event(window.start_event, (view, View.init_clicked),
                          payload_source=FactoryPayloadSource(Start, window.read_start))
    connection.bind_event(window.step_event, (view, View.next_clicked))
    connection.bind_command((view, View.render), window.receive)
    root.mainloop()


if __name__ == "__main__":
    main()
