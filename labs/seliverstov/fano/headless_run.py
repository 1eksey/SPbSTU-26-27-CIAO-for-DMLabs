from ciao import Runtime
from .automatos.view import View
from .contracts import Start
from .program import build_program


def frames(text):
    program, view = build_program()
    runtime = Runtime(program)
    runtime.send(view, View.init_clicked, Start.parse(text))
    while True:
        runtime.run()
        row = runtime.snapshot(view).context.current
        yield row
        if row.last:
            break
        runtime.send(view, View.next_clicked)


if __name__ == "__main__":
    for frame in frames("35 25 20 12 8"):
        print(frame)
