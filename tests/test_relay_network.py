"""Specification for the structural (relay-level) model.

Relays here are boolean devices with a one-tick operate/release delay,
updated synchronously until the network settles. The model's job is to prove
properties of the *schematic* — one-hot decoding, latch behaviour, and the
necessity of the two-phase state transfer — not to do physics (ngspice does
physics).
"""

import itertools

import pytest

from turing1936.relay.decoder import decode
from turing1936.relay.network import (
    Circuit,
    OscillationError,
    nc,
    no,
    parallel,
    series,
)


class TestContactAlgebra:
    def test_series_is_and(self) -> None:
        f = series(no("A"), no("B"))
        assert f({"A": True, "B": True})
        assert not f({"A": True, "B": False})

    def test_parallel_is_or(self) -> None:
        f = parallel(no("A"), no("B"))
        assert f({"A": False, "B": True})
        assert not f({"A": False, "B": False})

    def test_break_contact_is_not(self) -> None:
        f = nc("A")
        assert f({"A": False})
        assert not f({"A": True})


class TestLatch:
    """The self-holding circuit of §4.3: coil = stop · (start + own contact)."""

    def build(self) -> Circuit:
        circuit = Circuit()
        circuit.add_input("start")
        circuit.add_input("stop_open")
        circuit.add_relay(
            "HOLD",
            coil=series(nc("stop_open"), parallel(no("start"), no("HOLD"))),
        )
        return circuit

    def test_operates_on_start(self) -> None:
        c = self.build()
        c.set_inputs(start=True, stop_open=False)
        c.settle()
        assert c.is_operated("HOLD")

    def test_holds_after_start_released(self) -> None:
        c = self.build()
        c.set_inputs(start=True, stop_open=False)
        c.settle()
        c.set_inputs(start=False)
        c.settle()
        assert c.is_operated("HOLD")

    def test_releases_on_stop(self) -> None:
        c = self.build()
        c.set_inputs(start=True, stop_open=False)
        c.settle()
        c.set_inputs(start=False, stop_open=True)
        c.settle()
        assert not c.is_operated("HOLD")
        c.set_inputs(stop_open=False)  # stop contact recloses
        c.settle()
        assert not c.is_operated("HOLD")  # and the latch stays released


class TestDecoderTree:
    """§4.3: a changeover tree on Q1 Q2 Q3 and S must be one-hot, always."""

    def test_exactly_one_line_energised_for_every_input(self) -> None:
        for q1, q2, q3, s in itertools.product((False, True), repeat=4):
            lines = decode(q1, q2, q3, s)
            assert sum(lines) == 1

    def test_the_energised_line_is_the_binary_index(self) -> None:
        for q1, q2, q3, s in itertools.product((False, True), repeat=4):
            lines = decode(q1, q2, q3, s)
            index = (int(q3) << 3) | (int(q2) << 2) | (int(q1) << 1) | int(s)
            assert lines.index(True) == index


class TestTwoPhaseTransfer:
    """§3 beat 5: the race is real, and the two-phase discipline removes it.

    The hostile case is a rule whose next-state bit is the complement of the
    current state bit. Single-phase (decoder live while the register updates)
    must oscillate; two-phase must settle.
    """

    def test_single_phase_update_oscillates(self) -> None:
        c = Circuit()
        c.add_relay("Q1", coil=nc("Q1"))  # decoder output fed straight back
        with pytest.raises(OscillationError):
            c.settle()

    def test_two_phase_update_settles(self) -> None:
        c = Circuit()
        c.add_input("beat2")  # decode & plan: P captures f(Q)
        c.add_input("beat5")  # transfer: Q copies P
        c.add_input("reset")  # end of beat 5: pending register cleared
        c.add_relay(
            "P1",
            coil=parallel(
                series(no("beat2"), nc("Q1")),  # plan: next = not current
                series(no("P1"), nc("reset")),  # hold until reset
            ),
        )
        c.add_relay(
            "Q1",
            coil=parallel(
                series(no("beat5"), no("P1")),  # transfer
                series(no("Q1"), nc("beat5")),  # hold between transfers
            ),
        )
        # One full machine cycle, Q1 starting released.
        c.set_inputs(beat2=True, beat5=False, reset=False)
        c.settle()
        assert c.is_operated("P1")
        c.set_inputs(beat2=False)
        c.settle()
        c.set_inputs(beat5=True)
        c.settle()
        assert c.is_operated("Q1")
        c.set_inputs(beat5=False, reset=True)
        c.settle()
        assert c.is_operated("Q1")  # state held: toggled, no oscillation
        assert not c.is_operated("P1")  # pending register cleared for next beat
