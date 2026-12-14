from dataclasses import dataclass


@dataclass(frozen=True)
class Start:
    m: int
    n: int

    @property
    def k(self):
        return min(self.n, self.m - self.n)


@dataclass(frozen=True)
class Frame:
    args: Start
    i: int = 0
    j: int = 0
    above: int = 0
    left: int = 0
    result: int | None = None

    ticks: int = 0

    @property
    def last(self):
        return self.result is not None


@dataclass(frozen=True)
class Result:
    value: int
    ticks: int
