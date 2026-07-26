"""Acceptance tests for the demonstration programmes.

These are the programmes the physical machine will run in Phase 7; each test
here fixes the expected final tape, so the behavioural simulator's output can
later be compared beat-for-beat against the bench.
"""

from turing1936.core import FiniteTape, Machine, Tape
from turing1936.programmes import (
    PROGRAMMES,
    binary_increment,
    busy_beaver_3,
    unary_addition,
    unary_increment,
)


def run(programme, tape: Tape) -> Machine:
    machine = Machine(programme.table, tape, state=programme.initial_state)
    machine.run(max_steps=10_000)
    return machine


class TestUnaryIncrement:
    def test_three_becomes_four(self) -> None:
        machine = run(unary_increment(), Tape([1, 1, 1]))
        assert machine.halted
        assert machine.tape.count(1) == 4

    def test_zero_becomes_one(self) -> None:
        machine = run(unary_increment(), Tape())
        assert machine.tape.count(1) == 1


class TestUnaryAddition:
    def test_three_plus_two_is_five(self) -> None:
        machine = run(unary_addition(), Tape([1, 1, 1, 0, 1, 1]))
        assert machine.halted
        assert machine.tape.count(1) == 5

    def test_one_plus_one_is_two(self) -> None:
        machine = run(unary_addition(), Tape([1, 0, 1]))
        assert machine.tape.count(1) == 2


class TestBinaryIncrement:
    def test_1011_becomes_1100(self) -> None:
        # Head starts on the least significant (rightmost) bit.
        tape = Tape([1, 0, 1, 1], position=3)
        machine = run(binary_increment(), tape)
        assert machine.halted
        assert machine.tape.snapshot(0, 4) == [1, 1, 0, 0]

    def test_all_ones_carries_out(self) -> None:
        tape = Tape([0, 1, 1, 1], position=3)
        machine = run(binary_increment(), tape)
        assert machine.tape.snapshot(0, 4) == [1, 0, 0, 0]


class TestBusyBeaver:
    def test_three_state_champion_writes_six_ones_and_halts(self) -> None:
        machine = run(busy_beaver_3(), Tape())
        assert machine.halted
        assert machine.tape.count(1) == 6

    def test_it_needs_more_than_a_dozen_steps(self) -> None:
        machine = run(busy_beaver_3(), Tape())
        assert machine.steps >= 13


class TestPhysicalFeasibility:
    def test_every_programme_fits_the_sixteen_cell_tape(self) -> None:
        """Phase 7 gate: each demonstration must run on the real carriage."""
        for programme in PROGRAMMES:
            tape = FiniteTape(
                size=16,
                initial=programme.demo_tape,
                position=programme.demo_position,
            )
            machine = Machine(
                programme.table, tape, state=programme.initial_state
            )
            machine.run(max_steps=10_000)
            assert machine.halted, programme.name

    def test_every_programme_fits_eight_states(self) -> None:
        for programme in PROGRAMMES:
            assert len(programme.table.states) <= 8, programme.name
