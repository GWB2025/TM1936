# A Turing Machine in the Spirit of 1936

> **Earlier design.** The [V6.1 build record](v6.1.md) supersedes the tape, drive and feeler arrangements below. The [bridging contact prototype](../cad/Read-Head-A/README.txt) is the current read-head proposal.

**Design document — sixth edition**
*Prepared for Gordon Brindle · August 2026*

*Edition history. The first edition replaced the NXT brick and its sensing
and actuation with fully electromechanical equivalents. The second edition
narrowed the scope to the brick alone (the "surrogate brick"); the third
reverted to the first for simplicity; a fourth (electric-eye read head) was
drafted and withdrawn in favour of the contact feeler. This **fifth edition
aligns the document with Gordon's Studio 2.0 model** of the machine: the
MOVE and WRITE actions are performed by the model's two motor stations —
a rack-and-pinion tape drive and a motorised bit-flipper — in place of the
escapement magnets and write solenoids, which are preserved as Appendix C.
Reading remains by contact feeler, to be built on the writer's bridge.
Measured geometry from the model (LDraw export, 9 August 2026) is
incorporated throughout. The **sixth edition** adopts Gordon's choice of
standard relay: the modern 5 V miniature signal relay (YONGNENG
YX103-05VDC-1CS) in place of period GPO types, with the relay bus dropping
from 24 V to 5 V and the budget restated in single-changeover coils
(§5).*

---

## 1. Brief and guiding principles

The starting point is Soonho Kong's LEGO Turing machine (CMU), a single-tape
machine built from a LEGO Mindstorms NXT kit: a finite tape of mechanical
binary cells, a read/write head, and the NXT brick supplying the finite-state
control, motor drive, and sensing. Our brief is to keep the LEGO
electromechanics but to **replace every function of the NXT brick with
technology that would have been available, at least in principle, in 1936**
— the year of *On Computable Numbers*.

That single constraint drives the whole design, so it is worth being precise
about it.

**Permitted (all in industrial service by 1936):**

- Electromagnetic telephone-exchange relays (Strowger exchanges were forty
  years old; Post Office 3000-type relays date from the 1920s).
- Small DC motors, solenoids and electromagnets.
- Snap-action "micro" switches (invented 1932) and ordinary contact springs.
- Cams, camshafts, ratchets, escapements, single-revolution clutches — the
  standard teleprinter mechanisms of the day.
- Copper-oxide metal rectifiers (commercial from the late 1920s, used in
  tabulating machinery).
- Plugboards and patch cords (Hollerith/IBM tabulating practice).
- Indicator lamps, bells, buzzers.

**Forbidden:** anything with a junction or a program counter — transistors,
integrated circuits, microcontrollers, and (by our own choice, to keep the
machine honest) thermionic valves used as logic. The NXT brick, its firmware,
and its digital sensors all go.

**The grey area, decided now:** the LEGO NXT servo motors contain optical
encoders and are normally driven by the brick's H-bridges. A plain DC motor
is impeccably period technology, and an NXT motor *driven as a dumb DC motor
through relay contacts* is electrically indistinguishable from one. We
therefore permit LEGO motors as muscle, never as brains: no encoder wire is
connected to anything. All position sensing is by mechanical contact.

**Design philosophy:** the machine is, in essence, a very small telephone
exchange that computes. Every subsystem is designed bottom-up, each layer
tested before the next is built on it — electrically in **ngspice** where the
subsystem is a circuit, in **Python** where it is behaviour, and on the bench
where it is brass and ABS.

### 1.1 A note on the reference design

At the time of writing, the CMU page resists automated retrieval (it is stuck
in a redirect loop), so the description of the original machine here is from
prior knowledge of it and of its close relative, the 2012 CWI machine of van
den Bos and Landman: a finite tape of flip-over binary cells, a light sensor
to read, a motorised arm to write, and NXT-driven stepping of head or tape.
Where this document says "as in the original", treat it as provisional; a
saved copy or photographs of the page would let us true it up. Nothing in the
1936 controller design depends on those details.

The mechanics, however, are no longer provisional at all: **Gordon's Studio
2.0 model is the ground truth**, and this edition is written to it. Measured
from the LDraw export: cell pitch 4 studs (80 LDU, 32 mm); a 16-cell tape
roughly 38 studs long carrying a continuous 40-stud gear rack on its
underside; a 32-cell rail and bridge assembly about 106 studs long on
trestles, giving the tape free travel for all 16 cells to pass the head;
two NXT motors — the tape-drive station gearing into the rack near the
rail's centre, and the writer ("twiddle stick") on a bridge about 16 studs
to its right; bits as pivoted black levers on friction pins at each cell,
standing proud of the tape in one state and lying flat in the other.

---

## 2. The machine being built

A single-tape, two-symbol Turing machine:

| Property | Value | Rationale |
|---|---|---|
| Alphabet | {0, 1}, blank = 0 | Matches the original's binary cells; two-position mechanical bit is trivially bistable |
| States | up to 8 (3-bit relay register) + HALT | Enough for the classic demonstration programmes; 3 relays keep the decoder small |
| Moves | Left, Right (one cell per step) | Standard |
| Tape | 16 cells at 4-stud (32 mm) pitch on a 32-cell rail | As modelled in Studio 2.0; the rail gives the full tape free travel past the fixed head |
| Speed | one full step every 2–4 seconds | Set by the camshaft; watchable, and gentle on contacts |

Target demonstration programmes, in order of ambition: unary increment,
unary addition, binary increment (counter), and the 3-state busy beaver —
all of which fit comfortably in 8 states and 16 cells.

---

## 3. System architecture

Six subsystems, each with a clean electrical or mechanical interface to its
neighbours:

```
                    ┌─────────────────────────────┐
                    │   PLUGBOARD (programme)      │
                    │   16 jacks → action buses    │
                    └──────────┬──────────────────┘
                               │ patch cords + rectifiers
┌──────────────┐   ┌───────────┴───────────────┐   ┌──────────────────┐
│  READ HEAD   │──▶│   RELAY CONTROLLER        │──▶│  WRITE + DRIVE   │
│  contact     │   │  symbol latch · state     │   │  writer motor,   │
│  feeler      │   │  register · decoder tree  │   │  rack-drive      │
└──────┬───────┘   │  · bus relays             │   │  motor           │
       │           └───────────┬───────────────┘   └────────┬─────────┘
       │                       │                            │
┌──────┴────────────────────────────────────────────────────┴─────────┐
│                    TAPE  (16 bistable LEGO cells on a carriage)      │
└──────────────────────────────────────────────────────────────────────┘
                    ┌─────────────────────────────┐
                    │  SEQUENCER: motor-driven     │
                    │  camshaft, 5 beats + interlocks
                    └─────────────────────────────┘
                    ┌─────────────────────────────┐
                    │  POWER: 5 V relay + 9 V motor│
                    └─────────────────────────────┘
```

One Turing step = one revolution of the camshaft, in five beats:

1. **READ** — the feeler is lowered onto the current cell; a raised bit
   closes the feeler contact and operates the symbol latch **S**.
2. **DECODE & PLAN** — the decoder tree (contacts on the state register and
   on S) feeds exactly one of 16 plugboard jacks; the patch cords operate the
   action bus relays (write, move, pending-next-state), which latch.
3. **WRITE** — if the latched write order differs from the bit just read, a
   cam contact runs the **writer motor** until the write-index contact
   signals one complete flip of the twiddle stick; the beat is skipped
   entirely when no change is ordered.
4. **MOVE** — the **rack-drive motor** runs left or right per ML/MR until
   the cell-index contact closes at the next 4-stud pitch and the detent
   seats; that contact *interlocks* the camshaft — it will not pass this
   beat until the tape has arrived.
5. **TRANSFER & RESET** — with the decoder disconnected by a cam contact,
   the pending-state relays are copied into the state register, all latches
   are released, and the cycle repeats — unless the HALT bus relay has
   operated, which opens the motor circuit and lights the halt lamp.

The two-phase state update in beat 5 (pending register → main register,
never both connected at once) is the relay-era answer to the race that would
otherwise occur when the decoder's inputs change while it is still driving
the buses. It is exactly the master–slave discipline of later flip-flops,
executed with 1920s parts.

---

## 4. Subsystem designs

### 4.1 Tape and cells

**Moving tape, fixed head — as built in the Studio model.** The tape is a
rigid 16-cell carriage running along a 32-cell rail-and-bridge assembly on
trestles; the head stations (writer, and the feeler to come) and all wiring
are **fixed to the frame**, so nothing electrical travels. The rail's length
— about 106 studs against the tape's 38 — gives the full tape free passage
under the head in both directions.

Each **cell** is a mechanical bit on a 4-stud (32 mm) pitch: a pivoted
black lever on a friction pin that either **stands proud (1)** or **lies
flat (0)** — Kong's arrangement, held in position by pin friction, so the
tape keeps its contents with the power off, like a punched tape would.
(Should friction prove marginal after many flips, an over-centre rubber
band per cell makes the bit positively bistable — a documented upgrade,
not a present need.)

**Stepping.** The tape carries a continuous **gear rack** (40 studs) on its
underside; the **rack-drive motor** near the rail's centre gears into it
and runs, in either direction, under relay control. Precision comes from
mechanics, not the motor: a sprung **detent** drops into an index feature
at each 4-stud pitch, and a **cell-index contact** closes only when seated
— the interlock signal for beat 4. The row of stub pins already spaced at
cell pitch along the tape's flank is a ready-made index track for the
detent lever to ride. End-of-tape stops close **limit contacts** that halt
the machine with an alarm lamp rather than driving the rack off its
pinion.

### 4.2 Read head — the contact feeler

Reading is by touch, as in a teleprinter transmitter. A pivoted feeler lever
is lowered by cam action during beat 1; if the bit under it is raised, the
lever is lifted and a pair of contact springs close, operating the symbol
latch S through them. If the bit is lowered, the feeler drops into free space
and the contacts stay open — S stays released, and "released S" *is* the
symbol 0. The feeler is lifted clear of the tape for the rest of the cycle so
the carriage can move freely.

No amplifier, no photocell, no calibration: a bit is a lump of plastic and
reading it is feeling for the lump.

**Placement — on the writer's bridge.** Read and write must act on the
*same cell*: the machine reads a cell, then may overwrite that very cell in
the same step, so a feeler offset from the twiddle stick by even one cell
would break the cycle. The feeler gantry therefore mounts on (or hard
against) the writer's bridge, probing the cell the twiddle stick flips.
The bridge tower in the Studio model has room for the pivot and the cam
lift; the geometry to verify in Studio is a few millimetres of decisive
overtravel on a standing bit, clear air over a flat one, and full lift
clearance before the rack drive runs. The full build specification —
mechanism, measured dimensions, electrical wiring, the Studio sign-off
checklist and the Phase 6 acceptance tests — is
[`docs/feeler-gantry.md`](feeler-gantry.md).

### 4.3 Relay controller

The heart of the machine, on a rack (or plywood panel) of telephone relays.

- **Symbol latch S** — 1 relay, operated by the feeler, held through its own
  contact until beat 5.
- **State register Q1 Q2 Q3** — 3 latching relays encoding the current state
  (up to 8 states).
- **Pending register P1 P2 P3** — 3 relays set from the plugboard's
  next-state buses during beat 2, copied into Q during beat 5.
- **Decoder tree** — a pyramid of changeover (form-C) contacts on Q1, Q2,
  Q3 and S: a single 5 V feed enters the root and emerges on exactly one of
  16 output lines, one per (state, symbol) pair. A changeover tree is
  naturally one-hot and needs no rectifiers *within* the tree. It requires
  4 changeover springsets on each of Q1–Q3 and 8 on S's level — where a relay
  runs out of springsets, a repeater relay in parallel with its coil supplies
  more (budget: 3 repeaters).
- **Action bus relays** — W1 (write a one), W0 (write a nought), ML (move
  left), MR (move right), HALT: 5 relays, each operated from the plugboard
  and latched until beat 5. W1 and W0 are both explicit; a step that operates
  neither leaves the cell alone, and a step that operates both is a wiring
  fault caught by an alarm circuit (both closed → buzzer).

### 4.4 Plugboard — the programme

The transition table lives on a patch panel, tabulating-machine style:

- **16 output jacks**, one per decoded (state, symbol) line, in a 8×2 grid
  labelled by state letter and read symbol.
- **Bus jacks**: W1, W0, ML, MR, HALT, and set-P1, set-P2, set-P3 (the
  binary code of the next state), each multipled across several jack
  positions for convenience.
- A **rule** is programmed by plugging cords from one decoded jack to each
  bus it should operate — typically three cords per rule (write, move, next
  state bits).

**The sneak-path problem, and its 1936 solution.** Two cords from different
decoded jacks may legitimately land on the same bus coil. Current arriving at
that coil from the active jack can then run *backwards* up the other cord to
its (idle) decoded jack, and onwards down any *other* cord plugged there into
a bus that should not operate. This is the classic score-board sneak circuit,
and the period cure is the one the tabulator engineers used: a
**copper-oxide rectifier in every cord** (in the plug body), so current flows
from jack to bus only. Copper-oxide units are obtainable from vintage
suppliers; during development, and in the ngspice model, a modern silicon
diode is an electrically conservative stand-in (its forward drop is *lower*,
so if the circuit works with copper oxide's ~1 V-per-element drop it works
with silicon). The purist alternative — one line relay per decoded jack with
a separate contact per bus, no rectifiers anywhere — costs 16 extra relays
and is documented in Appendix A as an upgrade path.

### 4.5 Sequencer

A **motor-driven camshaft**, exactly as in a teleprinter: one dumb DC motor
(an NXT motor, dumbly driven) turns a LEGO camshaft through a worm reduction,
one revolution per Turing step. Five cam lobes close the beat contacts in
order (READ, DECODE, WRITE, MOVE, TRANSFER/RESET), with generous dwell and
guaranteed non-overlap between DECODE-feed and TRANSFER (the two contacts
whose overlap would cause the state race).

**Motor stations.** The two NXT motors of the Studio model are driven as
dumb DC machines from a 9 V motor bus through relay contacts: the
rack-drive motor through a run relay and a reversing contactor (a DPDT
relay swapping armature polarity for left/right), the writer motor through
a run relay only. No encoder wire on either is connected to anything;
position truth comes from the index contacts.

Three interlocks gate the shaft, implemented as relay-held motor control:

- the **write interlock** — beat 3 holds until the write-index contact
  reports one complete twiddle-stick revolution (and is skipped when
  neither W1 nor W0 differs from the bit read);
- the **move interlock** — the shaft may not leave beat 4 until the
  cell-index contact has closed with the detent seated;
- the **halt interlock** — if HALT latched in beat 2, the shaft completes
  the revolution and the motor circuit opens at top-dead-centre.

A hand crank on the camshaft (a LEGO crank on the same shaft) allows
single-stepping the whole machine with the motor unpowered — this is the
bench-test mode used throughout the bottom-up build, and it is also the
correct way to demonstrate the machine to an audience, one beat at a time.

### 4.6 Power

Two rails (the two-tap transformer of exchange practice, or simply two
bench supplies): a **5 V DC relay bus** for the controller and plugboard —
the coil voltage of the chosen relays — and a **9 V DC motor bus** for the
three NXT motors (their design voltage). Budget the 5 V rail generously:
parallel-coil groups mean twenty-odd coils can be up at once, so a 5 V,
3 A supply gives comfortable headroom. The supply is outside the "brains"
and offends nobody, so any bench PSU serves during development.

Contact protection, the 5 V way: a **flyback diode across every coil**
(the modern equivalent of the exchange engineer's spark-quench, and
already admitted as the copper-oxide rectifier's descendant) tames the
inductive kick; an RC network (100 Ω + 0.1 µF) across contacts that break
the motor circuits handles the heavier loads. At 5 V, contact arcing is a
far smaller enemy than it was at 24 V — one of the quiet benefits of
Gordon's relay choice.

---

## 5. Relay and actuator budget

**The standard relay** (Gordon's choice, August 2026): **YONGNENG
YX103-05VDC-1CS** (LCSC part C19193868) — a 5 V miniature signal relay:
one changeover contact (SPDT), 200 mW coil (~125 Ω, 40 mA at 5 V), 3 A
contacts, operate ~10 ms, release ~4 ms, DIP-6 package. It is the
modern equivalent of the exchange relay under the project's rule: same
job, same principle, no gain or logic hidden inside.

One consequence restates the whole budget: the design was drawn for
multi-pole relays (a 3000-type or MY4 offers four or more springsets),
but the YX103 gives **one changeover per coil**. The period cure is
already in this document — where a relay runs out of springsets, parallel
another coil with it — so each *logical* relay simply becomes a small
group of YX103s with their coils in parallel, acting as one. Counting
contacts rather than relays:

| Logical element | Contacts required | YX103 coils |
|---|---|---|
| Symbol latch S | 8 decoder tree + 1 hold + 2 write-compare | 11 |
| State register Q1, Q2, Q3 | tree 4/2/1 + 1 hold each | 10 |
| Pending register P1–P3 | 1 transfer + 1 hold each | 6 |
| Bus relays W1, W0 | 1 hold + 1 compare + 1 alarm each | 6 |
| Bus relays ML, MR | 1 hold + 1 contactor feed each | 4 |
| Bus relay HALT | hold + motor stop + lamp | 3 |
| Sequencer/interlocks/alarm | — | ~8 |
| Motor control | drive run 1, reversing contactor 2, writer run 1 | 4 |
| **Coils total** | | **~52 — buy 70** |
| DC motors | | 3 (the model's rack-drive and writer, plus the camshaft — NXT motors as dumb DC) |
| Cord rectifiers | one per cord, ~3 cords × 16 rules | ~50 × **Schottky** (see below) |
| Flyback diodes | one per coil | ~70 × 1N4148 |
| Micro/limit/index contact sets | cell index/detent, write index, 2 end stops, feeler, cam beats | ~9 |

Exact coil counts get settled in the Phase 3–5 detailed schematics; buy
seventy and stop counting — at LCSC prices the entire relay complement
costs less than two Post Office relays at auction, and a failed unit is a
plug-in-and-forget replacement.

Three 5 V-specific engineering notes:

- **Cord rectifiers must be Schottky** (e.g. 1N5819). A silicon diode's
  ~0.7 V drop is 14 % of a 5 V bus, leaving ~4.3 V at a coil that pulls
  in at ~3.75 V — legal but thin. A Schottky's ~0.3 V leaves ~4.7 V and
  restores the margin.
- **Parallel-coil currents add.** The symbol latch group is the worst
  case: ~11 coils × 40 mA ≈ 0.45 A through the feeler's contact — well
  within a microswitch's rating, but wire that path accordingly.
- **Contact rating** is 3 A: ample for coils and lamps, adequate for the
  NXT motors (well under 1 A running); parallel a second contact on the
  reversing contactor's feed if bench measurements show stall currents
  near the limit.

---

## 6. Software architecture

Three models of the same machine, kept in agreement by tests — this is the
project's central discipline:

| Layer | Model | Tool | Answers |
|---|---|---|---|
| Behavioural | `turing1936.core` — Tape, TransitionTable, Machine | Python + pytest | "Is the programme right?" |
| Structural | `turing1936.relay` — relays, contacts, networks, the actual controller schematic | Python + pytest | "Does this arrangement of relays implement the behaviour?" |
| Electrical | `spice/` — ngspice decks of the same circuits | ngspice, driven from pytest | "Does it work as volts and milliseconds?" |

Conventions: Python ≥ 3.11, `src/` layout, PEP 8 via `ruff`, type hints
throughout, dataclasses and enums for domain types, **tests written before
implementations** (each module's test file states the specification), no
repetition of the transition tables between layers — programmes are defined
once in `turing1936.programmes` and every layer consumes them (DRY).

The structural layer is deliberately simple: relays as boolean devices with
operate/release delays in a discrete-event loop. Its purpose is not physics
(ngspice does physics) but *logic of the schematic* — e.g. proving the
decoder tree is one-hot for all 16 input combinations, or reproducing the
state-update race when the two-phase transfer is deliberately mis-wired
(a test that must fail correctly).

Equivalence testing ties the layers together: run a programme on the
behavioural machine and on the structural controller model, beat by beat,
and assert identical tape and state traces.

### 6.1 ngspice modelling

A relay is a subcircuit: coil = series R–L (125 Ω, ~0.1 H for the 5 V
YX103, τ ≈ 0.8 ms electrical, ~10 ms operate including mechanics);
contacts = current-controlled switches sensing true coil current with
**hysteresis** for pull-in (~30 mA, ≈3.75 V equivalent) and drop-out
(~5 mA, ≈0.6 V) — the essential nonlinearity of a relay.
Form-A (make), form-B (break) and form-C (changeover, break-before-make via
offset thresholds) variants live in `spice/relay.lib`. Cords' rectifiers are
standard diode models; the motors are R–L loads behind the run and
reversing contacts; cam contacts are `PULSE`-driven switches.

Each electrical test is a `.cir` deck run in batch mode (`ngspice -b`) from a
pytest harness that parses `wrdata` output and asserts numerically: pull-in
voltage between 3.2 and 4.2 V, drop-out between 0.3 and 1.2 V, latch still operated
100 ms after the start pulse ends, released within 20 ms of the stop contact
opening, and so on. Electrical tests are ordinary tests in the suite: `pytest`
runs everything.

---

## 7. The build plan — bottom-up, test-driven

Every phase has an explicit acceptance test, and no phase begins until its
predecessor's tests pass. Bench tests are performed with the hand crank and a
lamp board before any motor is connected.

**Phase 0 — Workshop.** Repository, Python environment, ngspice, this
document. *Accept:* `pytest` runs green on the empty suite; ngspice executes
a trivial deck.

**Phase 1 — The relay as a component.** ngspice subcircuit; bench
characterisation of one real relay (measure actual pull-in/drop-out and coil
resistance, feed the numbers back into `relay.lib` so the model matches *your*
relays). *Accept:* spice tests for pull-in, drop-out, operate time; measured
values within the model's tolerance bands.

**Phase 2 — Logic elements.** Series/parallel contact networks (AND/OR),
the self-holding latch, the alarm (W1·W0) circuit. Structural model of the
same. *Accept:* spice latch test (operate–hold–release); structural and
spice behaviour agree.

**Phase 3 — Registers.** Symbol latch; 3-bit pending and main state
registers; two-phase transfer. *Accept:* structural test proves transfer is
race-free, and a deliberately single-phase variant fails the same test;
spice deck of one register bit pair transfers correctly.

**Phase 4 — Decoder and plugboard.** 16-way changeover tree; cord + rectifier
model; bus relays. *Accept:* structural one-hot proof over all 16 states;
spice sneak-path test — a three-cord configuration that falsely operates a
bus *without* rectifiers and is clean *with* them (the test that justifies
every rectifier you solder).

**Phase 5 — Sequencer and motor drive.** Camshaft beat contacts (modelled
as timed switches), write/move/halt interlocks, and the motor-control
relays: run relays and the reversing contactor into a motor-like R–L load.
*Accept:* structural full-cycle test: beats fire in order, DECODE and
TRANSFER never overlap, the cycle stalls until the index contacts close,
HALT stops at top-dead-centre; spice test of the contactor reversing
cleanly with spark-quench across its contacts.

**Phase 6 — Mechanics.** Built from the Studio model: the feeler gantry
added to the writer's bridge, the detent and cell-index contact fitted to
the drive station, the write-index contact to the twiddle stick, limit
stops at the rail ends. Bench-test only — crank and lamp board, motors
jogged from a button box before any relay drives them. *Accept:* 100
consecutive read/write/move beats without a misread, a missed flip, a
half-step or an overrun; ~10⁴ bit flips without a cell losing its
friction hold.

**Phase 7 — Integration.** Controller rack + plugboard + head + 16-cell
tape + motor. Programmes in increasing order: unary increment, unary
addition, binary counter, busy beaver. *Accept:* each programme's final tape
matches the behavioural simulator's prediction, from the same plugging chart
the software printed.

The software deliverable grows with the phases: by Phase 7 the simulator can
emit, for any programme, a **plugging chart** (which cord goes where) — the
software and the machine are then two executions of the same artefact.

---

## 8. Risks and open questions

- **Contact reliability at the feeler** is the classic weakness of
  touch-reading; teleprinters solved it with twin contacts in parallel and
  wiping action. Adopt both if misreads appear in Phase 6.
- **Drive overrun** — the rack motor must stop within the detent's capture
  range once the index contact opens the run relay; motor inertia says run
  it slowly (gear it down, or series resistance) and let the detent do the
  final placement. If overrun persists, a dynamic-braking contact (shorting
  the armature through a resistor on stop) is period practice and one relay
  contact.
- **Index contact bounce** — the interlocks must see one clean closure per
  pitch/flip; wiping contacts plus the RC quench across the sensing relay
  coil tame it, and the camshaft dwell absorbs settling time.
- **Same-cell alignment** — feeler and twiddle stick must agree on which
  cell they address (§4.2); fix it in Studio before building, and make it a
  Phase 6 acceptance check.
- **Coil-count creep** — the single-changeover budget of §5 is an
  estimate; the Phase 3–5 schematics will find contacts it forgot. Buying
  seventy relays against ~52 budgeted absorbs this; the risk is bench
  space and wiring neatness, not money. A relay-group per DIN terminal
  block keeps it tractable.
- **The original page** remains unrecovered, but matters less now: the
  Studio model is the mechanical ground truth, and its geometry is
  measured into this edition.
- **Uniselector upgrade** — state register and decoder could later be
  replaced by a single uniselector for a more exchange-like machine; the
  plugboard interface is unchanged. Deferred.

## Appendix A — rectifier-free plugboard

One line relay per decoded jack (16 relays), each with one contact per bus it
must operate; cords then carry only coil current and no bus node ever
connects two cords. Fully isolated, no rectifiers, heavier and costlier.
Interface-compatible with §4.4; adopt only if the rectifier cords misbehave.

## Appendix B — the surrogate-brick variant (second edition, retired)

The second edition kept the original LEGO build, motors and sensors, and
replaced only the brick: a relay rack behind a breakout panel presenting
NXT-compatible ports, with the NXT motors run as dumb DC machines on a 9 V
bus (encoders unconnected, position from a retrofit indexing cam and limit
contacts), touch sensors driven via a sensitive relay, and the NXT light
sensor — the one part semiconductors made unkeepable — replaced by a lamp,
a selenium photocell and a sensitive telegraph-type relay reading the
original optical tape. It was retired for simplicity (the read chain is the
machine's most delicate circuit, and the festoon loom to a travelling head
its least tidy construction), but it remains a sound, tested design: the
`RELAY_PHOTO` model and `photoread.cir` deck from that edition are kept in
the repository's history should it ever be revived.

## Appendix C — solenoid actuation (first/third editions, retired)

Before the Studio model fixed the mechanics, the design actuated with
dedicated electromagnets: two short-stroke write solenoids (raise/lower)
fired by cam contacts, and a ratchet-and-pawl escapement stepping the
carriage one pitch per magnet pulse, direction chosen by a second pawl set.
Its virtues are inherent single-step precision (an escapement cannot
overrun) and no motor control relays; its costs are four extra
electromagnets and rebuilding two stations the model already has. Retired
in favour of the model's motor stations; the interlock discipline (index
contacts gating the camshaft) is identical in both, so the controller is
unchanged if this variant is ever revisited.

## Sources

- Soonho Kong, *Building a LEGO Turing Machine* and *Programming Turing
  Machines* — http://www.cs.cmu.edu/~soonhok/building-a-lego-turing-machine.html
  (currently unfetchable by automation; description used here from prior
  knowledge, to be verified)
- Jeroen van den Bos & Davy Landman's LEGO Turing machine (CWI, 2012) —
  the closely related design widely described in the press.
- Post Office 3000-type relay and teleprinter cam/clutch practice —
  standard references, e.g. *Telephony* (Atkinson), teleprinter service
  manuals.
