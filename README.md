# TM1936 — a Turing machine in the spirit of 1936

**What if a Turing machine had been built the year the paper was published?**

This project builds a working [Turing machine](https://en.wikipedia.org/wiki/Turing_machine) out of LEGO — based on Soonho Kong's LEGO Mindstorms NXT build — with one strict rule: the NXT brick, the modern computer at the heart of the original, is replaced entirely by technology available in **1936**, the year Alan Turing published *On Computable Numbers*. No microcontrollers, no transistors, no integrated circuits. The machine is controlled instead by telephone-exchange relays, a plugboard of patch cords, and a motor-driven camshaft — in essence, a very small telephone exchange that computes.

The virtual build in Studio 2.0

## The machine in brief

- The **tape** is a 16-cell LEGO carriage riding along a rail. Each cell holds one binary digit as a small pivoted lever: standing up means 1, lying flat means 0\. A gear rack underneath lets a motor drive the tape left or right, one 32 mm cell at a time.  
- The **head** is fixed to the frame. It *reads* by touch — a feeler lever is lowered onto the cell, and a standing bit lifts it and closes a contact, exactly as a teleprinter feels a punched tape. It *writes* with a motorised flipper that knocks the bit lever over or stands it up.  
- The **controller** is a rack of about two dozen telephone relays: a register remembering the machine's state, a latch remembering the symbol just read, and a contact tree that selects one line for each state-and-symbol combination.  
- The **programme** is not stored in any memory — it is *plugged*, on a patch panel, one cord per action, exactly as tabulating machines were programmed in the 1930s. Rewiring the plugboard reprogrammes the machine.  
- A **camshaft**, turned by a motor, sequences each step of the machine in five beats — read, decode, write, move, update state — and interlock contacts stop it dead if the mechanics haven't finished moving.

LEGO motors are permitted as plain DC motors (electric motors are impeccably 1936); their encoders are never connected. Where genuine 1930s parts are impractical, declared *modern equivalents* stand in — a silicon diode for a copper-oxide rectifier, a modern relay for a Post Office 3000-type — chosen so that a 1936 engineer could read the circuit diagram and recognise every element's role.

The full design — architecture, circuit techniques, part budgets, risks, and a phased, test-driven build plan — is in [`docs/design.md`](http://docs/design.md). It is worth reading first.

## What is in this repository

| Path | Contents |
| :---- | :---- |
| `docs/design.md` | The design document (fifth edition) — read this first |
| `cad/` | The Studio 2.0 model of the machine (`.io`) and its LDraw export |
| `images/` | Renders of the virtual build |
| `src/turing1936/` | Python models of the machine (see below) |
| `spice/` | ngspice circuit models of the relay hardware |
| `tests/` | The test suite — written before the code it tests |

Three models of the same machine keep each other honest:

1. **Behavioural** (`src/turing1936/core.py`, `programmes.py`) — a clean Turing machine simulator. Answers: *is the programme right?*  
2. **Structural** (`src/turing1936/relay/`) — relays as switching elements, proving properties of the actual circuits: that the decoder selects exactly one line, that the two-phase state update cannot race. Answers: *does this arrangement of relays implement the behaviour?*  
3. **Electrical** (`spice/`, run via `tests/spice/`) — ngspice simulations of the real circuits: coil currents, pull-in and drop-out voltages, latch timing. Answers: *does it work as volts and milliseconds?*

The transition tables are defined once, in `programmes.py`, and every layer consumes them. The same definitions print the **plugging chart** — the list of which cord goes in which jack — so the simulation and the physical plugboard are two executions of the same artefact.

## Running the software

Requires Python 3.11+ and, for the electrical tests, [ngspice](https://ngspice.sourceforge.io/) on the PATH (`apt install ngspice` or `brew install ngspice`; without it those tests are skipped, not failed).

python \-m venv .venv && . .venv/bin/activate   \# Windows: .venv\\Scripts\\activate

pip install \-e '.\[dev\]'

pytest                 \# run everything

pytest \-m 'not spice'  \# logic layers only, no ngspice needed

ruff check src tests   \# lint

To print the plugging chart for a programme — here, the 3-state busy beaver, which writes six ones in fourteen steps and halts:

python \-c "from turing1936.programmes import busy\_beaver\_3; print(busy\_beaver\_3().plugging\_chart())"

## Project status

The design is complete to fifth edition and the mechanical layout exists as a Studio 2.0 model (`cad/`). Software Phases 0–2 of the build plan are done: the behavioural simulator, the structural relay proofs, and the first electrical decks all pass. Next come the register and decoder circuit decks, the sequencer model, and then the bench: characterising real relays and building the first physical cell. The full phase plan, with acceptance tests for each stage, is §7 of the design document.

## Acknowledgements

- **Soonho Kong**, whose [LEGO Turing machine](http://www.cs.cmu.edu/~soonhok/building-a-lego-turing-machine.html) and its companion post on programming Turing machines are the basis of this build's mechanical design.  
- **Jeroen van den Bos and Davy Landman** (CWI Amsterdam), whose 2012 LEGO Turing machine — built for the Turing centenary — is a close relative of Kong's design and an influence on this one.  
- **Alan Turing**, for *On Computable Numbers, with an Application to the Entscheidungsproblem* (1936), the paper this project is built in honour of.  
- The generations of **telephone, telegraph and tabulating-machine engineers** whose techniques — self-holding relays, contact trees, plugboards, cam sequencing, interlocks — turn out to be everything a Turing machine needs.  
- The design and software were developed collaboratively with **Claude** (Anthropic), including the relay circuit design, the simulations and this documentation.  
- Modelled in [BrickLink Studio](https://www.bricklink.com/v3/studio/download.page); circuits simulated with [ngspice](https://ngspice.sourceforge.io/).

*LEGO® and Mindstorms® are trademarks of the LEGO Group, which does not sponsor, authorise or endorse this project.*  

## AI assistance

This project includes contributions developed by Gordon Brindle with assistance
from OpenAI's ChatGPT, particularly with software implementation and
documentation. Gordon directs the project and makes the final design and
development decisions.
