"""Specification for the behavioural Machine.

One ``step()`` is one camshaft revolution: read, decode, write, move,
transfer. ``run()`` cranks until HALT or a step budget is exhausted.
"""

import pytest

from turing1936.core import (
    HALT,
    Machine,
    MaxStepsExceeded,
    Move,
    Rule,
    Tape,
    TransitionTable,
)


def right_filler() -> TransitionTable:
    """Move right over ones, write a final one, halt."""
    return TransitionTable(
        {
            ("A", 1): Rule(write=1, move=Move.RIGHT, next_state="A"),
            ("A", 0): Rule(write=1, move=Move.RIGHT, next_state=HALT),
        }
    )


class TestMachine:
    def test_starts_in_initial_state_not_halted(self) -> None:
        machine = Machine(right_filler(), Tape([1]))
        assert machine.state == "A"
        assert not machine.halted
        assert machine.steps == 0

    def test_single_step_applies_the_rule(self) -> None:
        machine = Machine(right_filler(), Tape([1, 0]))
        machine.step()
        assert machine.steps == 1
        assert machine.state == "A"
        assert machine.tape.read() == 0  # moved right onto the blank

    def test_runs_to_halt(self) -> None:
        machine = Machine(right_filler(), Tape([1, 1, 1]))
        machine.run(max_steps=100)
        assert machine.halted
        assert machine.tape.count(1) == 4

    def test_stepping_a_halted_machine_is_an_error(self) -> None:
        machine = Machine(right_filler(), Tape([]))
        machine.run(max_steps=10)
        with pytest.raises(RuntimeError):
            machine.step()

    def test_run_enforces_the_step_budget(self) -> None:
        looper = TransitionTable(
            {
                ("A", 0): Rule(0, Move.RIGHT, "B"),
                ("A", 1): Rule(1, Move.RIGHT, "B"),
                ("B", 0): Rule(0, Move.LEFT, "A"),
                ("B", 1): Rule(1, Move.LEFT, "A"),
            }
        )
        machine = Machine(looper, Tape())
        with pytest.raises(MaxStepsExceeded):
            machine.run(max_steps=25)

    def test_trace_reports_every_step(self) -> None:
        machine = Machine(right_filler(), Tape([1, 1]))
        trace = list(machine.trace(max_steps=100))
        assert len(trace) == 3  # two ones crossed, one final write
        assert machine.halted
