from ciao import AutomatonObject, Connection, Program
from .automatos.controller import Controller, GrayContext
from .automatos.view import View, ViewContext


def build_program():
    c = AutomatonObject("controller", Controller, GrayContext())
    v = AutomatonObject("view", View, ViewContext())
    program = Program(objects=(c, v), connections=(
        Connection((v, View.start), (c, Controller.start)),
        Connection((v, View.ret_comp), (c, Controller.ret_comp)),
        Connection((c, Controller.advance), (c, Controller.tick)),
        Connection((c, Controller.draw), (v, View.draw)),
    ))
    return program, v
