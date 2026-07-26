"""Specification for the transition table — the software twin of the plugboard.

A ``TransitionTable`` maps (state, read symbol) to a ``Rule``; the physical
machine realises exactly the same mapping as patch cords from decoded jacks to
action buses. The ``plugging_chart`` method closes the loop: it emits the cord
list a builder would follow at the panel.
"""

import pytest

from turing1936.core import (
    HALT,
    Move,
    Rule,
    TransitionTable,
    UndefinedTransitionError,
)


def simple_table() -> TransitionTable:
    return TransitionTable(
        {
            ("A", 1): Rule(write=1, move=Move.RIGHT, next_state="A"),
            ("A", 0): Rule(write=1, move=Move.RIGHT, next_state=HALT),
        }
    )


class TestTransitionTable:
    def test_lookup_returns_the_rule(self) -> None:
        rule = simple_table().lookup("A", 1)
        assert rule == Rule(write=1, move=Move.RIGHT, next_state="A")

    def test_missing_transition_raises(self) -> None:
        with pytest.raises(UndefinedTransitionError):
            simple_table().lookup("B", 0)

    def test_states_excludes_halt(self) -> None:
        assert simple_table().states == ("A",)

    def test_rejects_non_binary_symbols(self) -> None:
        with pytest.raises(ValueError):
            TransitionTable({("A", 2): Rule(1, Move.LEFT, HALT)})
        with pytest.raises(ValueError):
            TransitionTable({("A", 0): Rule(7, Move.LEFT, HALT)})

    def test_rejects_more_than_eight_states(self) -> None:
        """The state register has three relays: eight states is the ceiling."""
        rules = {
            (chr(ord("A") + i), 0): Rule(1, Move.RIGHT, HALT) for i in range(9)
        }
        with pytest.raises(ValueError):
            TransitionTable(rules)

    def test_rejects_undefined_next_state(self) -> None:
        with pytest.raises(ValueError):
            TransitionTable({("A", 0): Rule(1, Move.RIGHT, "Z")})


class TestPluggingChart:
    def test_chart_lists_one_line_per_rule(self) -> None:
        chart = simple_table().plugging_chart()
        assert "A/1" in chart and "A/0" in chart

    def test_chart_routes_to_the_expected_buses(self) -> None:
        chart = simple_table().plugging_chart()
        # A/1: write 1, move right, stay in A (state code 000: no set-P cords)
        # A/0: write 1, move right, HALT bus
        assert "W1" in chart
        assert "MR" in chart
        assert "HALT" in chart

    def test_next_state_cords_follow_the_binary_code(self) -> None:
        table = TransitionTable(
            {
                ("A", 0): Rule(1, Move.RIGHT, "B"),
                ("B", 0): Rule(0, Move.LEFT, HALT),
                ("B", 1): Rule(1, Move.LEFT, "A"),
            }
        )
        chart = table.plugging_chart()
        # B is state number 1 -> code 001 -> exactly one set-P cord (P1).
        a0_line = next(line for line in chart.splitlines() if "A/0" in line)
        assert "P1" in a0_line
