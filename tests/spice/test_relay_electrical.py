"""Phase 1–2 electrical acceptance tests (§7 of the design document).

These run real ngspice simulations of the relay subcircuit and the
self-holding latch, and assert the numbers a bench characterisation of a
24 V telephone relay should reproduce.
"""

import pytest

from .conftest import requires_ngspice

pytestmark = [pytest.mark.spice, requires_ngspice]


class TestPullInDropOut:
    """Deck: slow voltage ramp 0→24→0 V across the coil, lamp on the contact.

    Acceptance (§7 Phase 1): pull-in between 14 and 18 V on the rising ramp,
    drop-out between 4 and 8 V on the falling ramp — and hysteresis, i.e.
    drop-out strictly below pull-in.
    """

    def test_thresholds_and_hysteresis(self, run_deck) -> None:
        result = run_deck("pullin.cir", "pullin.out")
        t_close = result.first_crossing("v(out)", 12.0, rising=True)
        t_open = result.first_crossing("v(out)", 12.0, rising=False)
        assert t_close is not None, "contact never closed"
        assert t_open is not None, "contact never opened"
        pull_in = result.at("v(ctrl)", t_close)
        drop_out = result.at("v(ctrl)", t_open)
        assert 14.0 <= pull_in <= 18.0, f"pull-in at {pull_in:.1f} V"
        assert 4.0 <= drop_out <= 8.0, f"drop-out at {drop_out:.1f} V"
        assert drop_out < pull_in

    def test_contact_is_open_before_energisation(self, run_deck) -> None:
        result = run_deck("pullin.cir", "pullin.out")
        assert result.at("v(out)", 1e-3) < 1.0


class TestPhotoRead:
    """Deck: the §4.2 read chain, cell → photo relay → symbol relay S.

    The selenium cell is a current source (dark 30 µA, bright 300 µA) working
    the sensitive photo relay, whose contact operates S from the 24 V bus.

    Acceptance (§7 Phase 1): S released in the dark, operated in the bright,
    released again in the dark, and operated again on the second bright
    window — clean, repeatable switching with hysteresis between the levels.
    """

    def test_symbol_relay_follows_illumination(self, run_deck) -> None:
        result = run_deck("photoread.cir", "photoread.out")
        assert result.at("v(out)", 25e-3) < 1.0  # dark: S released
        assert result.at("v(out)", 120e-3) > 18.0  # bright: S operated
        assert result.at("v(out)", 220e-3) < 1.0  # dark again: S released
        assert result.at("v(out)", 290e-3) > 18.0  # bright again: repeatable

    def test_response_is_prompt(self, run_deck) -> None:
        """S must operate well inside the READ beat's dwell (< 25 ms)."""
        result = run_deck("photoread.cir", "photoread.out")
        t_on = result.first_crossing("v(out)", 12.0, rising=True)
        assert t_on is not None
        assert 50e-3 < t_on < 75e-3


class TestLatch:
    """Deck: start button pulsed 10–30 ms; stop contact opens 200–250 ms.

    Acceptance (§7 Phase 2): operated by the start pulse, still operated long
    after it ends, released by the stop contact, and *still* released after
    the stop contact recloses.
    """

    def test_operate_hold_release(self, run_deck) -> None:
        result = run_deck("latch.cir", "latch.out")
        assert result.at("v(h)", 5e-3) < 1.0  # nothing before start
        assert result.at("v(h)", 100e-3) > 18.0  # held, start long gone
        assert result.at("v(h)", 300e-3) < 1.0  # stop released it
        assert result.at("v(h)", 380e-3) < 1.0  # stop reclosed: still out
