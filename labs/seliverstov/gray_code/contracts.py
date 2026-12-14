from dataclasses import dataclass

MAX_BITS = 12


@dataclass(frozen=True)
class Start:
    n: int

    def __post_init__(self):
        if not 1 <= self.n <= MAX_BITS:
            raise ValueError("Недопустимая разрядность")


@dataclass(frozen=True)
class Row:
    i: int
    bits: tuple[int, ...]
    q: int
    p: int

    ticks: int = 0

    @property
    def last(self) -> bool:
        return self.i == (1 << len(self.bits)) - 1
