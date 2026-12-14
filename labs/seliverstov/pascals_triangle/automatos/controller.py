from dataclasses import dataclass

from ciao import (AutomatonContext, ControllerAutomaton, State, action, provided_command, required_command, transition, Emits, Emit)
from ..contracts import Start, Frame, Result


@dataclass
class BoundsContext(AutomatonContext):
    args: Start = Start(0, 0)


class Bounds(ControllerAutomaton[BoundsContext]):
    idle = State(initial=True)
    waiting = State()

    @provided_command
    def start(self, request: Start) -> None: ...

    @provided_command
    def ret_rows(self, value: Result) -> None: ...

    @required_command
    def build_rows(self, request: Start) -> None: ...

    @required_command
    def draw_result(self, row: Frame) -> None: ...

    @action(emits=(build_rows, draw_result))
    def check(self, ctx: BoundsContext, request: Start, emits: Emits) -> None:
        ctx.args = request
        m, n = request.m, request.n

        if n == 1 or m == n + 1:
            ticks, value = 2, m
        elif n > m:
            ticks, value = 3, 0
        elif n == m or n == 0:
            ticks, value = 4, 1
        else:
            emits[self.build_rows](request)
            return
        emits[self.draw_result](Frame(request, result=value, ticks=ticks))

    @action(emit=draw_result)
    def answer(self, ctx: BoundsContext, value: Result, emit: Emit) -> None:
        emit(Frame(ctx.args, result=value.value, ticks=value.ticks))

    begin = transition(source=idle, event=start, actions=(check,), target=waiting)
    restart = transition(source=waiting, event=start, actions=(check,), target=waiting)
    finish = transition(source=waiting, event=ret_rows, actions=(answer,), target=idle)
