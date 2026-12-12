from ciao import AutomatonObject, Connection, Program
from .automatos.controller import Context, Controller
from .automatos.med import Med, MedContext
from .automatos.view import View, ViewContext


def build_program():
    c = AutomatonObject("controller", Controller, Context())
    m = AutomatonObject("med", Med, MedContext())
    v = AutomatonObject("view", View, ViewContext())
    program = Program(objects=(c, m, v), connections=(
        Connection((v, View.start), (c, Controller.start)),
        Connection((v, View.ret_comp), (c, Controller.ret_comp)),
        Connection((c, Controller.med), (m, Med.med)),
        Connection((m, Med.ret_med), (c, Controller.ret_med)),
        Connection((c, Controller.draw), (v, View.draw)),
    ))
    return program, v
