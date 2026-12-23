# TM1936 · Turing Machine Challenge

Could a machine built with 1936 switching technology run a Turing programme? This project uses a LEGO Technic carriage for memory, a reversible arm to write each bit and a proposed relay controller with a plugboard for the programme. Two EV3 motors provide motion. The design leaves out the EV3 computer, colour sensor and encoder feedback.

![V6.1 Studio model showing the 16 flags, yellow write arm and orange Geneva wheel](images/v6.1.png)

**18 December 2026 · Mechanical prototype.** The [763-part V6.1 model](cad/v6.1/Turing_Machine_v6_1_Geneva.io) is the build reference. [Read Head A](cad/Read-Head-A/Turing-V6.1-Read-Head-A.io) adds two contact pairs for trials. The physical checks for gravity seating and contact reliability are still open.

## Try the four-step write test

[Watch the 18-second V6.1 write test on YouTube](https://www.youtube.com/watch?v=74JV9HC0hmU). The silent animation shows the yellow arm setting and clearing the flags as the Geneva drive indexes the tape.

For background, watch [How a LEGO Turing Machine Reads Its Tape and Chooses the Next Move](https://www.youtube.com/watch?v=VTbnFSHNx7U) on YouTube (7:16). It shows how a mechanical design uses pins and a perforated table to select an instruction. TM1936 uses relays for that task.

Download the [V6.1 interactive demonstration](https://raw.githubusercontent.com/GWB2025/TM1936/master/demos/Turing_Machine_V6_1_Interactive.html) and open the saved HTML file in a browser. If the link shows source text, use **Save Page As** or download the repository ZIP and open the file from `demos/`. The graphics are embedded.

Start with **Write test**. Only cell 8 holds a one and cell 9 is under the head. The arm sets 9, clears 8, clears 9 and sets 8 again. After four indexes, the tape and writer are back at the start. The same demonstration also includes a tape sweep and Busy Beaver programmes. It simulates movement and reads the symbols from memory.

## Build and test

| Task | Files |
| --- | --- |
| Check the Geneva drive by hand | [59-part rig](cad/geneva/Geneva_40mm_Hand_Test_Rig.io) · [24 illustrated steps](docs/workshop/Geneva_Hand_Test_Build.pdf) · [hand-test guide](docs/workshop/Geneva_Hand_Test_Guide.pdf) · [interactive rig](demos/Geneva_Interactive.html) |
| Inspect the two bespoke drive parts | [Crank](cad/geneva/geneva_crank.step) · [four-slot wheel](cad/geneva/geneva_wheel.step) |
| Assemble the tape guides and writer | [V6.1 Studio model](cad/v6.1/Turing_Machine_v6_1_Geneva.io) · [workshop notes and parts changes](docs/workshop/Turing_V6_1_Workshop.pdf) |
| Trial the reader on cell 9 | [Six-sheet guide](cad/Read-Head-A/Read-Head-A-Workshop.pdf) · [fabrication files](cad/Read-Head-A/) · [state 0](cad/Read-Head-A/Detail/RH-A-State-0.io) · [state 1](cad/Read-Head-A/Detail/RH-A-State-1.io) |
| Check the engineering assumptions | [Build record, dimensions and test criteria](docs/v6.1.md) · [relay models](spice/) · [software tests](tests/) |

To get everything together, use **Code → Download ZIP**. Open the `.io` files in [BrickLink Studio](https://www.bricklink.com/v3/studio/download.page). Keep custom parts in their saved positions. The contact springs in the model are static.

## Run the simulations

Use Python 3.11 or later. An installed `ngspice` on the search path enables the electrical tests. Without it, pytest skips those three tests.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest
python -c "from turing1936.programmes import write_test; print(write_test().plugging_chart())"
```

The [behavioural simulator](src/turing1936/core.py) runs the [programmes](src/turing1936/programmes.py) and prints plugboard connections. The [relay network](src/turing1936/relay/) checks switching logic. The [ngspice decks](spice/) model relay pickup, release and self-holding. The [read-head calculation](cad/Read-Head-A/Calculation/) has its own NumPy tests.

## Earlier work

The [sixth-edition design](docs/design.md) explains the relay architecture. Its NXT geometry and the [feeler gantry](docs/feeler-gantry.md) belong to the earlier build, alongside the original models at the top of `cad/`. The [V6 prototype](cad/history/Turing_Machine_v6_Geneva_Prototype.io) and its [Busy Beaver demo](demos/Busy_Beaver_V6.html) predate the reversible V6.1 write arm.

## Acknowledgements

- **Markus Schwagenscheidt**, whose [four-state Busy Beaver machine](https://youtu.be/OJ4dDiIwCbc) informed the EV3 mechanism.
- **Soonho Kong**, whose [LEGO Turing machine](http://www.cs.cmu.edu/~soonhok/building-a-lego-turing-machine.html) and its companion post on programming Turing machines inspired the earlier NXT design.
- **Jeroen van den Bos and Davy Landman** (CWI Amsterdam), whose 2012 LEGO Turing machine — built for the Turing centenary — is a close relative of Kong's design and an influence on this one.
- **Alan Turing**, for *On Computable Numbers, with an Application to the Entscheidungsproblem* (1936), the paper this project is built in honour of.
- The generations of **telephone, telegraph and tabulating-machine engineers** whose techniques — self-holding relays, contact trees, plugboards, cam sequencing, interlocks — turn out to be everything a Turing machine needs.
- The design and software were developed collaboratively with **Claude** (Anthropic), including the relay circuit design, the simulations and this documentation.
- Modelled in [BrickLink Studio](https://www.bricklink.com/v3/studio/download.page) with circuit simulations in [ngspice](https://ngspice.sourceforge.io/).

*LEGO® and Mindstorms® are trademarks of the LEGO Group, which does not sponsor, authorise or endorse this project.*

## AI assistance

This project includes contributions developed by Gordon Brindle with assistance
from OpenAI's ChatGPT, particularly with software implementation and
documentation. Gordon directs the project and makes the final design and
development decisions.
