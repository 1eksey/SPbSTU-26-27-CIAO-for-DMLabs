from dataclasses import dataclass

from ciao import (AutomatonContext, ViewAutomaton, State, Emit, action, guard, provided_command, required_command, transition)
from ..contracts import Frame, Start


@dataclass
class ViewContext(AutomatonContext):
    current: Frame | None = None


class View(ViewAutomaton[ViewContext]):
    idle = State(initial=True)
    pending = State()
    ready = State()
    completed = State()

    @provided_command(external=True)
    def init_clicked(self, request: Start) -> None: ...

    @provided_command(external=True)
    def next_clicked(self) -> None: ...

    @provided_command
    def draw(self, row: Frame) -> None: ...

    @required_command
    def start(self, request: Start) -> None: ...

    @required_command
    def ret_comp(self) -> None: ...

    @required_command(external=True)
    def render(self, row: Frame) -> None: ...

    @action(emit=start)
    def launch(self, ctx: ViewContext, request: Start, emit: Emit) -> None:
        emit(request)

    @action(emit=ret_comp)
    def resume(self, ctx: ViewContext, emit: Emit) -> None:
        emit()

    @guard
    def last(self, ctx: ViewContext, row: Frame) -> bool:
        return row.last

    @action(emit=render)
    def show(self, ctx: ViewContext, row: Frame, emit: Emit) -> None:
        ctx.current = row
        emit(row)

    first = transition(source=idle, event=init_clicked, actions=(launch,), target=pending)
    restart = transition(source=ready, event=init_clicked, actions=(launch,), target=pending)
    again = transition(source=completed, event=init_clicked, actions=(launch,), target=pending)
    step = transition(source=ready, event=next_clicked, actions=(resume,), target=pending)
    finish = transition(source=pending, event=draw, guard=last, actions=(show,), target=completed)
    display = transition(source=pending, event=draw, otherwise=True, actions=(show,), target=ready)
