from ciao import Runtime
from .automatos.view import View
from .contracts import Start
from .program import build_program


def rows(n):
    program, view = build_program()
    runtime = Runtime(program)
    runtime.send(view, View.init_clicked, Start(n))
    while True:
        runtime.run()
        row = runtime.snapshot(view).context.current
        yield row
        if row.last:
            break
        runtime.send(view, View.next_clicked)


if __name__ == "__main__":
    for row in rows(3):
        print(row.i, *row.bits, "p =", row.p)
