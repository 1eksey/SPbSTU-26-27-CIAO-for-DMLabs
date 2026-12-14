from dataclasses import dataclass

from ciao import (Automaton, AutomatonContext, Emit, State, action, provided_command, required_command, transition)
from ..contracts import Search, Median


@dataclass
class MedContext(AutomatonContext):
    m: int = 0


class Med(Automaton[MedContext]):
    idle = State(initial=True)

    @provided_command
    def med(self, query: Search) -> None: ...

    @required_command
    def ret_med(self, result: Median) -> None: ...

    @action(emit=ret_med)
    def scan(self, ctx: MedContext, query: Search, emit: Emit) -> None:
        # Номера позиций в протоколе начинаются с единицы.
        b, e = query.part.b, query.part.e
        ticks = 1 
        total = 0
        for weight in query.weights[b-1:e]:
            ticks += 2 
            total += weight
        ticks += 2 
        best = total
        left = 0
        for q in range(b, e):
            ticks += 4 
            left += query.weights[q-1]
            diff = abs(2 * left - total)
            if diff < best:
                ticks += 1  
                ctx.m, best = q, diff
        emit(Median(ctx.m, ticks + 1))  

    search = transition(source=idle, event=med, actions=(scan,), target=idle)
