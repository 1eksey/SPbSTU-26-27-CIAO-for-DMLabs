from dataclasses import dataclass, field

from ciao import (AutomatonContext, ControllerAutomaton, Emit, State, action, provided_command, required_command, transition)
from ..contracts import Median, Frame, Search, Segment, Start


@dataclass
class Context(AutomatonContext):
    ticks: int = 0
    args: Start = Start((), ())
    codes: list[str] = field(default_factory=list)
    stack: list[Segment] = field(default_factory=list)


class Controller(ControllerAutomaton[Context]):
    idle = State(initial=True)
    wait = State()
    wait_med = State()

    @provided_command
    def start(self, request: Start) -> None: ...

    @provided_command
    def ret_comp(self) -> None: ...

    @provided_command
    def ret_med(self, result: Median) -> None: ...

    @required_command
    def med(self, query: Search) -> None: ...

    @required_command
    def draw(self, row: Frame) -> None: ...

    @action(emit=draw)
    def initialize(self, ctx: Context, request: Start, emit: Emit) -> None:
        ctx.ticks = 0
        ctx.ticks += 2
        ctx.args = request
        n = len(request.weights)
        ctx.codes = [""] * n
        ctx.stack = [Segment(1, n, 1)]
        emit(Frame(request, tuple(ctx.codes), tuple(ctx.stack), ticks=ctx.ticks))

    @action(emit=med)
    def ask(self, ctx: Context, emit: Emit) -> None:
        emit(Search(ctx.stack[-1], ctx.args.weights))

    @action(emit=draw)
    def split(self, ctx: Context, result: Median, emit: Emit) -> None:
        m = result.m
        ctx.ticks += result.ticks + 1  
        part = ctx.stack.pop()
        b, e, k = part.b, part.e, part.k
        for i in range(b, e + 1):
            ctx.ticks += 3  
            ctx.codes[i-1] += "0" if i <= m else "1"
        ctx.ticks += 3  
        if m + 1 < e:
            ctx.ticks += 1  
            ctx.stack.append(Segment(m+1, e, k+1))
        if b < m:
            ctx.ticks += 1 
            ctx.stack.append(Segment(b, m, k+1))
        ctx.ticks += 1 
        emit(Frame(ctx.args, tuple(ctx.codes), tuple(ctx.stack), part, m, ctx.ticks))

    first = transition(source=idle, event=start, actions=(initialize,), target=wait)
    restart = transition(source=wait, event=start, actions=(initialize,), target=wait)
    step = transition(source=wait, event=ret_comp, actions=(ask,), target=wait_med)
    publish = transition(source=wait_med, event=ret_med, actions=(split,), target=wait)
