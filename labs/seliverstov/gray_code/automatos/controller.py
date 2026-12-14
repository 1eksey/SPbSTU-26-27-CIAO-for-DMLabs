from dataclasses import dataclass, field

from ciao import (AutomatonContext, ControllerAutomaton, Emit, State, action, guard, provided_command, required_command, transition)
from ..contracts import Row, Start


@dataclass
class GrayContext(AutomatonContext):
    ticks: int = 0
    bits: list[int] = field(default_factory=list)
    i: int = 0
    j: int = 0
    q: int = 0
    p: int = 0


class Controller(ControllerAutomaton[GrayContext]):
    idle = State(initial=True)
    wait = State()
    calc_q = State()
    flip = State()

    @provided_command
    def start(self, request: Start) -> None: ...

    @provided_command
    def ret_comp(self) -> None: ...

    @provided_command
    def tick(self) -> None: ...

    @required_command
    def advance(self) -> None: ...

    @required_command
    def draw(self, row: Row) -> None: ...

    @action
    def initialize(self, ctx: GrayContext, request: Start) -> None:
        ctx.ticks = 0
        ctx.ticks += 1 
        ctx.bits = [0] * request.n
        ctx.i = ctx.j = ctx.q = ctx.p = 0

    @action
    def begin(self, ctx: GrayContext) -> None:
        ctx.ticks += 1 
        ctx.i += 1
        ctx.j = ctx.i
        ctx.q = 1

    @guard
    def even(self, ctx: GrayContext) -> bool:
        return ctx.j % 2 == 0

    @action
    def divide(self, ctx: GrayContext) -> None:
        ctx.ticks += 2  
        ctx.j //= 2
        ctx.q += 1

    @action
    def invert(self, ctx: GrayContext) -> None:
        ctx.ticks += 3 
        ctx.p = len(ctx.bits) + 1 - ctx.q
        ctx.bits[ctx.p - 1] ^= 1

    @action(emit=advance)
    def schedule(self, ctx: GrayContext, emit: Emit) -> None:
        emit()

    @action(emit=draw)
    def publish(self, ctx: GrayContext, emit: Emit) -> None:
        emit(Row(ctx.i, tuple(ctx.bits), ctx.q, ctx.p, ctx.ticks))

    first = transition(source=idle, event=start, actions=(initialize, publish), target=wait)
    restart = transition(source=wait, event=start, actions=(initialize, publish), target=wait)
    resume = transition(source=wait, event=ret_comp, actions=(begin, schedule), target=calc_q)
    loop = transition(source=calc_q, event=tick, guard=even,
                      actions=(divide, schedule), target=calc_q)
    exit_loop = transition(source=calc_q, event=tick, otherwise=True,
                           actions=(schedule,), target=flip)
    yield_row = transition(source=flip, event=tick, actions=(invert, publish), target=wait)
