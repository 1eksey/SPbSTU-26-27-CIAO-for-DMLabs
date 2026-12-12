from ciao import Runtime
from .automatos.view import View
from .contracts import Start
from .program import build_program


def frames(m, n):
    program, view = build_program()
    runtime = Runtime(program)
    runtime.send(view, View.init_clicked, Start(m, n))
    while True:
        runtime.run()
        row = runtime.snapshot(view).context.current
        yield row
        if row.last:
            break
        runtime.send(view, View.next_clicked)


if __name__ == "__main__":
    for frame in frames(5, 3):
        print(frame)
