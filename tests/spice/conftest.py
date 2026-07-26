"""Harness for the electrical tests: run ngspice in batch, parse ``wrdata``."""

from __future__ import annotations

import shutil
import subprocess
from bisect import bisect_left
from dataclasses import dataclass
from pathlib import Path

import pytest

SPICE_DIR = Path(__file__).resolve().parents[2] / "spice"

requires_ngspice = pytest.mark.skipif(
    shutil.which("ngspice") is None, reason="ngspice not on PATH"
)


@dataclass(frozen=True)
class SpiceResult:
    """Parsed ``wrdata`` output: a shared time base and named traces."""

    time: list[float]
    traces: dict[str, list[float]]

    def at(self, name: str, t: float) -> float:
        """Return the value of trace ``name`` at the sample nearest ``t``."""
        i = bisect_left(self.time, t)
        i = min(i, len(self.time) - 1)
        if i > 0 and abs(self.time[i - 1] - t) < abs(self.time[i] - t):
            i -= 1
        return self.traces[name][i]

    def first_crossing(
        self, name: str, level: float, *, rising: bool = True
    ) -> float | None:
        """Time at which trace ``name`` first crosses ``level``."""
        values = self.traces[name]
        for i in range(1, len(values)):
            if rising and values[i - 1] < level <= values[i]:
                return self.time[i]
            if not rising and values[i - 1] > level >= values[i]:
                return self.time[i]
        return None


def parse_wrdata(path: Path) -> SpiceResult:
    """Parse a wrdata file written with wr_singlescale + wr_vecnames."""
    lines = path.read_text().strip().splitlines()
    names = lines[0].split()
    rows = [[float(x) for x in line.split()] for line in lines[1:]]
    columns = list(zip(*rows, strict=True))
    data = dict(zip(names, columns, strict=True))
    time_name = names[0]
    return SpiceResult(
        time=list(data[time_name]),
        traces={k: list(v) for k, v in data.items() if k != time_name},
    )


@pytest.fixture
def run_deck(tmp_path: Path):
    """Run a named deck from ``spice/`` in a scratch directory."""

    def _run(deck_name: str, output_name: str) -> SpiceResult:
        for source in SPICE_DIR.iterdir():
            if source.suffix in {".cir", ".lib"}:
                shutil.copy(source, tmp_path / source.name)
        completed = subprocess.run(
            ["ngspice", "-b", deck_name],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=120,
        )
        output = tmp_path / output_name
        if not output.exists():
            raise AssertionError(
                f"ngspice produced no {output_name}:\n"
                f"stdout:\n{completed.stdout}\nstderr:\n{completed.stderr}"
            )
        return parse_wrdata(output)

    return _run
