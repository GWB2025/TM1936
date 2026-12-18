"""Compare each step with the V6.1 Studio write test, using one-based cells."""

from turing1936.core import FiniteTape, Machine
from turing1936.programmes import write_test


class TestWriteCycle:
    def test_round_trip(self) -> None:
        programme = write_test()
        tape = FiniteTape(
            size=16,
            initial=programme.demo_tape,
            position=programme.demo_position,
        )
        machine = Machine(programme.table, tape, state=programme.initial_state)

        def check_pose(head: int, ones: set[int]) -> None:
            assert tape.position + 1 == head
            assert tape.snapshot(0, 16) == [int(i in ones) for i in range(1, 17)]

        check_pose(9, {8})
        for cell, ones in [(8, {8, 9}), (9, {9}), (8, set()), (9, {8})]:
            machine.step()
            check_pose(cell, ones)
        assert machine.halted
        assert machine.steps == 4

    def test_same_stroke_for_either_symbol(self) -> None:
        table = write_test().table
        for state in table.states:
            assert table.lookup(state, 0) == table.lookup(state, 1)
