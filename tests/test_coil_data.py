"""Keep all relay contacts on the same measured YX103 coil model."""

from pathlib import Path

import pytest

LIBRARY = Path(__file__).resolve().parents[1] / "spice" / "relay.lib"


@pytest.mark.parametrize("contact", ["A", "B", "C"])
def test_measured_coil(contact: str) -> None:
    model = LIBRARY.read_text(encoding="utf-8").split(f".subckt RELAY_{contact} ")[1]
    elements = {
        line.split()[0]: line.split()
        for line in model.split(".ends")[0].splitlines()
        if line.strip()
    }
    assert float(elements["Rcoil"][-1]) == pytest.approx(124.3)
    assert float(elements["Lcoil"][-1]) == pytest.approx(0.114)
