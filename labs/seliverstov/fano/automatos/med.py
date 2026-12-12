from dataclasses import dataclass

from ciao import (Automaton, AutomatonContext, Emit, State, action, provided_command, required_command, transition)
from ..contracts import Search


@dataclass
class MedContext(AutomatonContext):
    m: int = 0


class Med(Automaton[MedContext]):
    idle = State(initial=True)

    @provided_command
    def med(self, query: Search) -> None: ...

    @required_command
    def ret_med(self, m: int) -> None: ...

    @action(emit=ret_med)
    def scan(self, ctx: MedContext, query: Search, emit: Emit) -> None:
        # Номера позиций в протоколе начинаются с единицы.
        b, e = query.part.b, query.part.e
        total = sum(query.weights[b-1:e])
        best = total
        left = 0
        for q in range(b, e):
            left += query.weights[q-1]
            diff = abs(2 * left - total)
            if diff < best:
                ctx.m, best = q, diff
        emit(ctx.m)

    search = transition(source=idle, event=med, actions=(scan,), target=idle)
