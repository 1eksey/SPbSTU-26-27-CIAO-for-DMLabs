from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Start:
    names: tuple[str, ...]
    weights: tuple[int, ...]

    @classmethod
    def parse(cls, text: str):
        parts = text.split()
        if not 2 <= len(parts) <= 16:
            raise ValueError("Введите от 2 до 16 весов через пробел.")
        items = []
        for i, part in enumerate(parts):
            if not re.fullmatch(r"[0-9]{1,8}([.,][0-9]{1,8})?", part):
                raise ValueError("Нужны положительные числа, до 8 цифр с каждой стороны запятой.")
            whole, _, frac = part.replace(",", ".").partition(".")
            weight = int(whole + frac.ljust(8, "0"))
            if not weight:
                raise ValueError("Все веса должны быть больше нуля.")
            items.append((chr(65 + i), weight))
        items.sort(key=lambda pair: -pair[1])
        return cls(tuple(a for a, _ in items), tuple(w for _, w in items))


@dataclass(frozen=True)
class Segment:
    b: int
    e: int
    k: int


@dataclass(frozen=True)
class Search:
    part: Segment
    weights: tuple[int, ...]


@dataclass(frozen=True)
class Frame:
    args: Start
    codes: tuple[str, ...]
    pending: tuple[Segment, ...]
    active: Segment | None = None
    m: int = 0

    ticks: int = 0

    @property
    def last(self):
        return not self.pending


@dataclass(frozen=True)
class Median:
    m: int
    ticks: int
