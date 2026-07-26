"""Behavioural model of the machine: tape, transition table, and Machine.

This layer answers "is the programme right?" — it knows nothing of relays or
volts. The vocabulary deliberately mirrors the hardware of the design
document: the transition table is the plugboard, ``plugging_chart`` emits the
cord list for the panel, and ``FiniteTape`` is the 16-cell LEGO carriage with
its end-stop contacts.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from enum import Enum

HALT = "HALT"

_MAX_STATES = 8  # three state-register relays


class TapeEndError(RuntimeError):
    """The carriage hit an end stop — the physical limit contact has tripped."""


class UndefinedTransitionError(KeyError):
    """No cord is plugged for this (state, symbol) jack."""


class MaxStepsExceeded(RuntimeError):
    """The step budget ran out before the HALT relay operated."""


class Move(Enum):
    """One cell pitch of carriage travel."""

    LEFT = "L"
    RIGHT = "R"


def _check_symbol(symbol: int) -> int:
    if symbol not in (0, 1):
        raise ValueError(f"symbol must be 0 or 1, got {symbol!r}")
    return symbol


@dataclass(frozen=True)
class Rule:
    """One plugged rule: what to write, where to move, which state next."""

    write: int
    move: Move
    next_state: str

    def __post_init__(self) -> None:
        _check_symbol(self.write)


class Tape:
    """An unbounded binary tape, blank (0) everywhere it has not been written."""

    def __init__(
        self, initial: Iterable[int] = (), *, position: int = 0
    ) -> None:
        self._cells: dict[int, int] = {
            i: _check_symbol(s) for i, s in enumerate(initial)
        }
        self._position = position

    @property
    def position(self) -> int:
        """Current head position (cell index)."""
        return self._position

    def read(self) -> int:
        """Return the symbol under the head."""
        return self._cells.get(self._position, 0)

    def write(self, symbol: int) -> None:
        """Set the symbol under the head."""
        self._cells[self._position] = _check_symbol(symbol)

    def move(self, move: Move) -> None:
        """Step the head one cell left or right."""
        self._position += 1 if move is Move.RIGHT else -1

    def count(self, symbol: int) -> int:
        """Count cells holding ``symbol`` (for 0, only cells ever visited)."""
        _check_symbol(symbol)
        return sum(1 for value in self._cells.values() if value == symbol)

    def snapshot(self, start: int, length: int) -> list[int]:
        """Return ``length`` symbols beginning at cell ``start``."""
        return [self._cells.get(i, 0) for i in range(start, start + length)]

    def render(self) -> str:
        """Render the written extent, head cell in [brackets]."""
        if not self._cells:
            return f"[{self.read()}]"
        low = min(min(self._cells), self._position)
        high = max(max(self._cells), self._position)
        parts = []
        for i in range(low, high + 1):
            cell = str(self._cells.get(i, 0))
            parts.append(f"[{cell}]" if i == self._position else cell)
        return "".join(parts)


class FiniteTape(Tape):
    """The physical carriage: ``size`` cells and real end stops."""

    def __init__(
        self, size: int, initial: Iterable[int] = (), *, position: int = 0
    ) -> None:
        initial = list(initial)
        if len(initial) > size:
            raise ValueError("initial contents longer than the tape")
        if not 0 <= position < size:
            raise ValueError("head must start on the tape")
        super().__init__(initial, position=position)
        self._size = size

    def move(self, move: Move) -> None:
        """Step the carriage, tripping ``TapeEndError`` at either end stop."""
        target = self.position + (1 if move is Move.RIGHT else -1)
        if not 0 <= target < self._size:
            raise TapeEndError(
                f"carriage driven off the {'right' if target > 0 else 'left'}"
                f" end at cell {target}"
            )
        super().move(move)


class TransitionTable:
    """The plugboard: a mapping from (state, read symbol) to a ``Rule``."""

    def __init__(self, rules: Mapping[tuple[str, int], Rule]) -> None:
        for state, symbol in rules:
            _check_symbol(symbol)
            if state == HALT:
                raise ValueError("HALT has no outgoing rules")
        self._rules = dict(rules)
        states = sorted({state for state, _ in self._rules})
        if len(states) > _MAX_STATES:
            raise ValueError(
                f"{len(states)} states exceed the {_MAX_STATES}-state register"
            )
        self._states = tuple(states)
        known = set(states) | {HALT}
        for (state, symbol), rule in self._rules.items():
            if rule.next_state not in known:
                raise ValueError(
                    f"rule {state}/{symbol} names undefined state"
                    f" {rule.next_state!r}"
                )

    @property
    def states(self) -> tuple[str, ...]:
        """All non-HALT states, in panel (alphabetical) order."""
        return self._states

    def lookup(self, state: str, symbol: int) -> Rule:
        """Return the rule for this jack, or raise ``UndefinedTransitionError``."""
        try:
            return self._rules[(state, _check_symbol(symbol))]
        except KeyError as exc:
            raise UndefinedTransitionError(
                f"no cord plugged for {state}/{symbol}"
            ) from exc

    def state_code(self, state: str) -> tuple[int, int, int]:
        """Binary code (P1, P2, P3) of ``state`` in the pending register."""
        number = self._states.index(state)
        return (number & 1, (number >> 1) & 1, (number >> 2) & 1)

    def plugging_chart(self) -> str:
        """Emit the cord list for the physical plugboard, one line per rule.

        Each line names a decoded jack (state/symbol) and the bus jacks its
        cords run to: W1 or W0, ML or MR, HALT or the set-P cords encoding
        the next state. This is the document the builder follows at the
        panel — the software and the machine execute the same artefact.
        """
        lines = []
        for (state, symbol), rule in sorted(self._rules.items()):
            cords = ["W1" if rule.write else "W0"]
            cords.append("MR" if rule.move is Move.RIGHT else "ML")
            if rule.next_state == HALT:
                cords.append("HALT")
            else:
                code = self.state_code(rule.next_state)
                cords.extend(
                    f"P{i + 1}" for i, bit in enumerate(code) if bit
                )
            lines.append(f"{state}/{symbol}: " + ", ".join(cords))
        return "\n".join(lines)


class Machine:
    """The whole machine: one ``step()`` per camshaft revolution."""

    def __init__(
        self, table: TransitionTable, tape: Tape, *, state: str = "A"
    ) -> None:
        self.table = table
        self.tape = tape
        self.state = state
        self.steps = 0

    @property
    def halted(self) -> bool:
        """True once the HALT relay has operated."""
        return self.state == HALT

    def step(self) -> Rule:
        """Execute one full beat cycle: read, decode, write, move, transfer."""
        if self.halted:
            raise RuntimeError("the machine has halted; reset to run again")
        rule = self.table.lookup(self.state, self.tape.read())
        self.tape.write(rule.write)
        self.tape.move(rule.move)
        self.state = rule.next_state
        self.steps += 1
        return rule

    def run(self, *, max_steps: int) -> None:
        """Crank until HALT, or raise ``MaxStepsExceeded``."""
        for _ in self.trace(max_steps=max_steps):
            pass

    def trace(self, *, max_steps: int) -> Iterator[Rule]:
        """Yield the rule applied at each step until HALT."""
        while not self.halted:
            if self.steps >= max_steps:
                raise MaxStepsExceeded(f"no HALT within {max_steps} steps")
            yield self.step()
