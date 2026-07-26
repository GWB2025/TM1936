# turing1936

A LEGO Turing machine whose NXT brick is replaced by 1936 technology:
telephone relays, a plugboard programme store, a camshaft sequencer, and a
contact-feeler read head. The full design and phased build plan are in
[`docs/design.md`](docs/design.md).

Three models of the one machine, kept in agreement by tests:

| Layer | Where | Question it answers |
|---|---|---|
| Behavioural | `src/turing1936/core.py`, `programmes.py` | Is the programme right? |
| Structural | `src/turing1936/relay/` | Does this arrangement of relays implement it? |
| Electrical | `spice/*.cir` + `tests/spice/` | Does it work as volts and milliseconds? |

## Quick start

```sh
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
pytest                 # everything, including ngspice runs if installed
pytest -m 'not spice'  # logic layers only, no ngspice needed
ruff check src tests
```

`ngspice` must be on the PATH for the electrical tests (`apt install ngspice`
or `brew install ngspice`); without it they are skipped, not failed.

## Printing a plugging chart

The transition table *is* the plugboard. To get the cord list for the panel:

```sh
python -c "from turing1936.programmes import busy_beaver_3; print(busy_beaver_3().plugging_chart())"
```

## Layout

```
docs/design.md      the design document (read this first)
src/turing1936/     behavioural + structural models
spice/              relay subcircuits and test decks
tests/              the specifications, written before the code
```

Development follows the phase plan in the design document, section 7: no
phase begins until its predecessor's acceptance tests pass.
