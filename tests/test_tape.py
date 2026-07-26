"""Specification for the tape models.

``Tape`` is the behavioural (unbounded) tape of the abstract machine;
``FiniteTape`` mirrors the physical 16-cell LEGO carriage and objects when a
programme runs off either end, exactly as the real end-stop contacts would.
"""

import pytest

from turing1936.core import FiniteTape, Move, Tape, TapeEndError


class TestTape:
    def test_blank_tape_reads_zero_everywhere(self) -> None:
        tape = Tape()
        assert tape.read() == 0
        tape.move(Move.LEFT)
        assert tape.read() == 0

    def test_initial_contents_are_laid_out_from_position_zero(self) -> None:
        tape = Tape([1, 0, 1])
        assert tape.read() == 1
        tape.move(Move.RIGHT)
        assert tape.read() == 0
        tape.move(Move.RIGHT)
        assert tape.read() == 1

    def test_write_then_read_back(self) -> None:
        tape = Tape()
        tape.write(1)
        assert tape.read() == 1
        tape.write(0)
        assert tape.read() == 0

    def test_only_binary_symbols_are_accepted(self) -> None:
        tape = Tape()
        with pytest.raises(ValueError):
            tape.write(2)
        with pytest.raises(ValueError):
            Tape([0, 3, 1])

    def test_moves_are_inverse_of_each_other(self) -> None:
        tape = Tape([1])
        tape.move(Move.LEFT)
        tape.move(Move.RIGHT)
        assert tape.read() == 1

    def test_count_ones(self) -> None:
        tape = Tape([1, 0, 1, 1])
        assert tape.count(1) == 3
        assert tape.count(0) >= 1

    def test_render_shows_head_position(self) -> None:
        tape = Tape([1, 0, 1])
        tape.move(Move.RIGHT)
        assert "[0]" in tape.render()


class TestFiniteTape:
    def test_running_off_the_right_end_trips_the_limit_contact(self) -> None:
        tape = FiniteTape(size=4, initial=[1, 1, 1, 1])
        for _ in range(3):
            tape.move(Move.RIGHT)
        with pytest.raises(TapeEndError):
            tape.move(Move.RIGHT)

    def test_running_off_the_left_end_trips_the_limit_contact(self) -> None:
        tape = FiniteTape(size=4)
        with pytest.raises(TapeEndError):
            tape.move(Move.LEFT)

    def test_behaves_as_a_tape_within_its_bounds(self) -> None:
        tape = FiniteTape(size=16, initial=[1, 1, 1])
        assert tape.read() == 1
        tape.move(Move.RIGHT)
        tape.write(0)
        assert tape.read() == 0
