"""The demonstration programme library (single source of truth — DRY).

Every layer consumes these definitions: the behavioural tests, the future
structural co-simulation, and the plugging charts pinned beside the physical
plugboard. Each programme carries a demonstration tape known to fit the
16-cell carriage (verified by test).
"""

from __future__ import annotations

from dataclasses import dataclass

from .core import HALT, Move, Rule, TransitionTable

_L, _R = Move.LEFT, Move.RIGHT


@dataclass(frozen=True)
class Programme:
    """A named machine programme plus its bench demonstration setup."""

    name: str
    table: TransitionTable
    initial_state: str = "A"
    demo_tape: tuple[int, ...] = ()
    demo_position: int = 0

    def plugging_chart(self) -> str:
        """The cord list for this programme (see ``TransitionTable``)."""
        return self.table.plugging_chart()


def unary_increment() -> Programme:
    """N ones become n+1 ones: run right, append a one."""
    return Programme(
        name="unary increment",
        table=TransitionTable(
            {
                ("A", 1): Rule(1, _R, "A"),
                ("A", 0): Rule(1, _R, HALT),
            }
        ),
        demo_tape=(1, 1, 1),
    )


def unary_addition() -> Programme:
    """M ones, a gap, n ones become m+n ones: fill the gap, trim the end."""
    return Programme(
        name="unary addition",
        table=TransitionTable(
            {
                ("A", 1): Rule(1, _R, "A"),  # cross the first block
                ("A", 0): Rule(1, _R, "B"),  # fill the separator
                ("B", 1): Rule(1, _R, "B"),  # cross the second block
                ("B", 0): Rule(0, _L, "C"),  # step back from the end
                ("C", 1): Rule(0, _L, "D"),  # trim the surplus one
                ("D", 1): Rule(1, _L, HALT),
                ("D", 0): Rule(0, _L, HALT),
            }
        ),
        demo_tape=(1, 1, 1, 0, 1, 1),
    )


def binary_increment() -> Programme:
    """Add one to a binary number; the head starts on the least significant bit."""
    return Programme(
        name="binary increment",
        table=TransitionTable(
            {
                ("A", 1): Rule(0, _L, "A"),  # carry ripples left
                ("A", 0): Rule(1, _R, HALT),  # carry absorbed
            }
        ),
        demo_tape=(1, 0, 1, 1),
        demo_position=3,
    )


def busy_beaver_3() -> Programme:
    """The 3-state busy beaver champion: six ones in fourteen steps."""
    return Programme(
        name="3-state busy beaver",
        table=TransitionTable(
            {
                ("A", 0): Rule(1, _R, "B"),
                ("A", 1): Rule(1, _R, HALT),
                ("B", 0): Rule(0, _R, "C"),
                ("B", 1): Rule(1, _R, "B"),
                ("C", 0): Rule(1, _L, "C"),
                ("C", 1): Rule(1, _L, "A"),
            }
        ),
        demo_tape=(),
        demo_position=4,
    )


def write_test() -> Programme:
    """Exercise both strokes and restore the V6.1 Studio pose in four steps."""
    strokes = {
        "A": Rule(1, _L, "B"),
        "B": Rule(0, _R, "C"),
        "C": Rule(0, _L, "D"),
        "D": Rule(1, _R, HALT),
    }
    return Programme(
        name="V6.1 write test",
        table=TransitionTable(
            {(state, bit): rule for state, rule in strokes.items() for bit in (0, 1)}
        ),
        # Studio numbers the cells 1–16. Python uses indices 0–15.
        demo_tape=(0,) * 7 + (1,) + (0,) * 8,
        demo_position=8,
    )


PROGRAMMES: tuple[Programme, ...] = (
    unary_increment(),
    unary_addition(),
    binary_increment(),
    busy_beaver_3(),
    write_test(),
)
