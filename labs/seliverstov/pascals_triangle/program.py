from ciao import AutomatonObject, Connection, Program
from .automatos.controller import Bounds, BoundsContext
from .automatos.rows import Rows, RowContext
from .automatos.view import View, ViewContext


def build_program():
    b = AutomatonObject("bounds", Bounds, BoundsContext())
    r = AutomatonObject("rows", Rows, RowContext())
    v = AutomatonObject("view", View, ViewContext())
    program = Program(objects=(b, r, v), connections=(
        Connection((v, View.start), (b, Bounds.start)),
        Connection((b, Bounds.build_rows), (r, Rows.build_rows)),
        Connection((r, Rows.draw), (v, View.draw)),
        Connection((v, View.ret_row), (r, Rows.ret_row)),
        Connection((r, Rows.ret_rows), (b, Bounds.ret_rows)),
        Connection((b, Bounds.draw_result), (v, View.draw)),
    ))
    return program, v
