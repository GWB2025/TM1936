"""Phase 1–2 electrical acceptance tests (§7 of the design document).

These run real ngspice simulations of the relay subcircuit and the
self-holding latch, and assert the numbers a bench characterisation of the
5 V YX103 relay (design document §5) should reproduce.
"""

import pytest

from .conftest import requires_ngspice

pytestmark = [pytest.mark.spice, requires_ngspice]


class TestPullInDropOut:
    """Deck: slow voltage ramp 0→5→0 V across the coil, lamp on the contact.

    Acceptance (§7 Phase 1): pull-in between 3.2 and 4.2 V on the rising
    ramp (nominal ~75 % of 5 V), drop-out between 0.3 and 1.2 V on the
    falling ramp — and hysteresis, i.e. drop-out strictly below pull-in.
    """

    def test_thresholds_and_hysteresis(self, run_deck) -> None:
        result = run_deck("pullin.cir", "pullin.out")
        t_close = result.first_crossing("v(out)", 2.5, rising=True)
        t_open = result.first_crossing("v(out)", 2.5, rising=False)
        assert t_close is not None, "contact never closed"
        assert t_open is not None, "contact never opened"
        pull_in = result.at("v(ctrl)", t_close)
        drop_out = result.at("v(ctrl)", t_open)
        assert 3.2 <= pull_in <= 4.2, f"pull-in at {pull_in:.2f} V"
        assert 0.3 <= drop_out <= 1.2, f"drop-out at {drop_out:.2f} V"
        assert drop_out < pull_in

    def test_contact_is_open_before_energisation(self, run_deck) -> None:
        result = run_deck("pullin.cir", "pullin.out")
        assert result.at("v(out)", 1e-3) < 0.5


class TestLatch:
    """Deck: start button pulsed 10–30 ms; stop contact opens 200–250 ms.

    Acceptance (§7 Phase 2): operated by the start pulse, still operated long
    after it ends, released by the stop contact, and *still* released after
    the stop contact recloses.
    """

    def test_operate_hold_release(self, run_deck) -> None:
        result = run_deck("latch.cir", "latch.out")
        assert result.at("v(h)", 5e-3) < 0.5  # nothing before start
        assert result.at("v(h)", 100e-3) > 4.0  # held, start long gone
        assert result.at("v(h)", 300e-3) < 0.5  # stop released it
        assert result.at("v(h)", 380e-3) < 0.5  # stop reclosed: still out
