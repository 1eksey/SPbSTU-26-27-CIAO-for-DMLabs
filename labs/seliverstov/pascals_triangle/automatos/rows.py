from dataclasses import dataclass, field

from ciao import (Automaton, AutomatonContext, State, action, guard, Emit, provided_command, required_command, transition)
from ..contracts import Start, Frame, Result


@dataclass
class RowContext(AutomatonContext):
    ticks: int = 0
    args: Start = Start(0, 0)
    a: list[int] = field(default_factory=list)
    i: int = 0
    j: int = 0


class Rows(Automaton[RowContext]):
    idle = State(initial=True)
    wait = State()

    @provided_command
    def build_rows(self, request: Start) -> None: ...

    @provided_command
    def ret_row(self) -> None: ...

    @required_command
    def draw(self, row: Frame) -> None: ...

    @required_command
    def ret_rows(self, value: Result) -> None: ...

    @action(emit=draw)
    def base(self, ctx: RowContext, request: Start, emit: Emit) -> None:
        ctx.ticks = 0
        ctx.ticks += 5 
        ctx.args = request
        ctx.a = [1] * (request.k + 1)
        ctx.i, ctx.j = 1, 0
        emit(Frame(request, ticks=ctx.ticks))

    @guard
    def done(self, ctx: RowContext) -> bool:
        return ctx.i == ctx.args.m - ctx.args.k and ctx.j == ctx.args.k

    @action(emit=draw)
    def add(self, ctx: RowContext, emit: Emit) -> None:
        ctx.ticks += 2  
        if ctx.j == ctx.args.k:
            ctx.ticks += 1  
            ctx.i += 1
            ctx.j = 0
        ctx.ticks += 2  
        ctx.j += 1
        j = ctx.j
        above, left = ctx.a[j], ctx.a[j - 1]
        ctx.a[j] = above + left
        emit(Frame(ctx.args, ctx.i, j, above, left, ticks=ctx.ticks))

    @action(emit=ret_rows)
    def answer(self, ctx: RowContext, emit: Emit) -> None:
        ctx.ticks += 1
        emit(Result(ctx.a[-1], ctx.ticks))

    first = transition(source=idle, event=build_rows, actions=(base,), target=wait)
    restart = transition(source=wait, event=build_rows, actions=(base,), target=wait)
    finish = transition(source=wait, event=ret_row, guard=done, actions=(answer,), target=idle)
    step = transition(source=wait, event=ret_row, otherwise=True, actions=(add,), target=wait)
