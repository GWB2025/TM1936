# A Turing Machine in the Spirit of 1936

**Design document — fourth edition**
*Prepared for Gordon Brindle · July 2026*

*Edition history. The first edition replaced the NXT brick and its sensing
and actuation with fully electromechanical equivalents, reading by contact
feeler. The second edition narrowed the scope to the brick alone (the
"surrogate brick", with a selenium read chain); the third reverted to the
first for simplicity. This fourth edition keeps the first/third-edition
architecture throughout — with one substitution: the read head is now an
**"electric eye"** — a beam-interruption lamp/photocell/sensitive-relay
chain in 1930s industrial style, built from declared modern equivalents
(§1.1). It suits the tape as modelled in Studio 2.0, which follows Soonho
Kong's build. The contact-feeler head remains the documented fallback
(Appendix B).*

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
- Selenium **photocells** and the "electric eye" — lamp, photocell and
  sensitive relay as a beam-interruption detector (door openers, counters
  and burglar alarms of the early 1930s; Weston "photronic" cells).
- Plugboards and patch cords (Hollerith/IBM tabulating practice).
- Indicator lamps, bells, buzzers.

A note on the **"magic eye"**, since the name invites confusion: the magic
eye proper (RCA 6E5, 1935) is a *tuning-indicator valve* — a display, not a
sensor; it cannot see anything. The sensing device of the era is the
*electric eye* above, and that is what reads the tape (§4.2). A magic-eye
valve displaying the symbol relay's state would be a handsome period
flourish — but it is a thermionic valve wanting a ~200 V supply, so it is
noted here as an optional ornament and kept out of the design proper.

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

### 1.1 Modern equivalents policy

The rule (Gordon, July 2026): the machine is controlled by **the types of
electromechanical parts available circa 1936, built from modern
equivalents**. A modern part qualifies as an equivalent when it does the
same job by the same principle, with no gain, logic or programme hidden
inside it. The declared equivalences:

| 1936 part | Modern equivalent | Why it is honest |
|---|---|---|
| BPO 3000-type telephone relay | Omron MY4 24 VDC (4-pole changeover) | Same device, newer springs |
| Sensitive telegraph-type relay | Reed relay / milliamp-class signal relay | Same job: operated by a feeble current |
| Copper-oxide rectifier | Silicon diode (1N4007) | Copper oxide *was* a semiconductor rectifier |
| Selenium photocell | Small silicon solar cell (e.g. a 5 V mini panel) | Selenium cells *were* semiconductor photovoltaics; silicon is the direct descendant, merely stronger |
| Exciter/pilot lamp | Warm-white LED or grain-of-wheat bulb | A steady light source; no signal passes through it |
| GPO key switches, microswitches | Modern microswitches | The snap-action switch is a 1932 invention anyway |

Explicitly *not* equivalents: phototransistors (gain), comparators and
op-amps (amplifying logic), microcontrollers (the whole point). The test is
always: could a 1936 engineer look at the circuit diagram and recognise
every element's role?

### 1.2 A note on the reference design

At the time of writing, the CMU page resists automated retrieval (it is stuck
in a redirect loop), so the description of the original machine here is from
prior knowledge of it and of its close relative, the 2012 CWI machine of van
den Bos and Landman: a finite tape of flip-over binary cells, a light sensor
to read, a motorised arm to write, and NXT-driven stepping of head or tape.
Where this document says "as in the original", treat it as provisional; a
saved copy or photographs of the page would let us true it up. Nothing in the
1936 controller design depends on those details.

Better still, the mechanics are no longer hypothetical: Gordon has modelled
the machine in **Studio 2.0** — a 16-cell tape after Soonho Kong's build,
stepping one cell left or right and flipping a bit, lacking only the read
assembly this edition specifies. Renders or the exported model would let the
read-gantry geometry of §4.2 be checked against the real cell pitch and bit
throw before anything is bought.

---

## 2. The machine being built

A single-tape, two-symbol Turing machine:

| Property | Value | Rationale |
|---|---|---|
| Alphabet | {0, 1}, blank = 0 | Matches the original's binary cells; two-position mechanical bit is trivially bistable |
| States | up to 8 (3-bit relay register) + HALT | Enough for the classic demonstration programmes; 3 relays keep the decoder small |
| Moves | Left, Right (one cell per step) | Standard |
| Tape | 16 cells initially, extensible in 8-cell modules | Finite, as in the original; the design imposes no upper limit beyond bench length |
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
│  electric eye│   │  symbol latch · state     │   │  solenoids,      │
│  lamp · cell │   │  register · decoder tree  │   │  escapement,     │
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
                    │  POWER: 24 V DC supply       │
                    └─────────────────────────────┘
```

One Turing step = one revolution of the camshaft, in five beats:

1. **READ** — a cam contact connects the eye relay to the symbol latch:
   if the current cell's vane is clear of the beam, light falls on the
   photocell, the eye relay is operated, and the symbol latch **S** operates
   and holds. A blocked beam leaves S released — "released S" *is* one of
   the two symbols (§4.2 fixes the polarity).
2. **DECODE & PLAN** — the decoder tree (contacts on the state register and
   on S) feeds exactly one of 16 plugboard jacks; the patch cords operate the
   action bus relays (write, move, pending-next-state), which latch.
3. **WRITE** — a cam contact fires the raise or lower solenoid if the
   latched write order differs from the bit under the head.
4. **MOVE** — the escapement magnet steps the tape carriage one cell pitch
   left or right; a detent contact confirms arrival and *interlocks* the
   camshaft — it will not pass this beat until the tape is seated.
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

**Moving tape, fixed head.** The original moves parts under NXT control with
trailing cables to the brick. With an electromechanical head (lamp, cell and
two solenoids) a travelling head would drag a loom of a dozen wires; instead
the head, solenoids and all wiring are **fixed to the frame**, and the tape
is a rigid LEGO carriage running on rails beneath them. This is the single
biggest departure from the original, and it is pure engineering gain.

Each **cell** is a bistable mechanical bit on a 4-stud (32 mm) pitch: a
short LEGO lever/axle that is either **raised (1)** or **lowered (0)**, held
in whichever position it last took by an over-centre spring (a rubber band
across a pivot — crude, cheap, and genuinely bistable, so the tape holds its
contents with the power off, like a punched tape would). Sixteen cells on a
studded beam make the first tape; further 8-cell modules clip on the ends.
Each bit additionally carries a small **vane** — a tile or flag on the
moving element — which stands in the read station's light path in one
position and clears it in the other. (In the Studio 2.0 model, whatever
element flips is the natural vane carrier; the read gantry of §4.2 is then
dimensioned around its throw.)

**Stepping.** The carriage is stepped by a ratchet-and-pawl **escapement**:
one solenoid pulse advances it exactly one pitch; a second pawl set, driven
by the other direction magnet, steps it back. A sprung detent drops into a
notch at each pitch and closes the **detent contact** — the interlock signal
for beat 4. End-of-tape stops close **limit contacts** that halt the machine
with an alarm lamp rather than derailing the carriage.

### 4.2 Read head — the electric eye

Reading is by interrupted light beam, exactly as in the electric-eye door
openers and counters of the early 1930s. The head is a fixed **gantry**
straddling the tape at the read station:

- **Source** — a steady lamp (modern equivalent: a warm-white LED or
  grain-of-wheat bulb on its own supply tap) on one side of the tape, aimed
  through a collimating hole — a Technic pin hole or a short axle-tube makes
  a fine aperture.
- **Beam path** — across the cell position, through the gap the bit's vane
  sweeps. **Transmissive, not reflective**: the vane either blocks the beam
  or clears it, so the contrast is total and no surface colour, paint or
  ambient calibration is involved.
- **Detector** — a small silicon solar cell (the selenium cell's modern
  equivalent, §1.1) recessed in a shrouded pocket on the far side, facing
  the source. Recessing it a few studs deep in a dark-tiled tube makes the
  gantry indifferent to room light.
- **Eye relay** — the cell works a sensitive relay directly (modern
  equivalent: a low-voltage reed or milliamp-class signal relay), no
  amplifier of any kind: photovoltaic cell straight into coil, the pure
  1930s "light relay" topology. A series rheostat sets the operate margin
  on the bench. The eye relay's contact operates the symbol latch S from
  the 24 V bus during the READ beat's cam window.

**Polarity.** Choose vane-blocks-beam ≙ 1 (dark = one, light = nought) or
the reverse — whichever the Studio geometry makes mechanically cleaner; the
plugboard neither knows nor cares, and a single changeover contact on the
eye relay swaps the convention in wiring if ever needed.

**Numbers to design to** (verified in the `eyeread.cir` model, then to be
re-measured on the bench in Phase 1): a 5 V-class mini solar panel a few
centimetres from a bright source delivers several milliamps into a
low-resistance coil — the model uses 10 mA lit, 0.2 mA blocked, against an
eye relay operating at 6 mA and releasing at 2.5 mA, giving comfortable
margin in both directions. The read is gated by the camshaft during the
dwell, when the carriage is seated on its detent, so the beam is sampled
only with the vane at rest.

Timing is generous: the whole chain settles in milliseconds against a READ
beat hundreds of milliseconds long.

### 4.3 Relay controller

The heart of the machine, on a rack (or plywood panel) of telephone relays.

- **Symbol latch S** — 1 relay, operated by the eye relay's contact, held
  through its own contact until beat 5.
- **State register Q1 Q2 Q3** — 3 latching relays encoding the current state
  (up to 8 states).
- **Pending register P1 P2 P3** — 3 relays set from the plugboard's
  next-state buses during beat 2, copied into Q during beat 5.
- **Decoder tree** — a pyramid of changeover (form-C) contacts on Q1, Q2,
  Q3 and S: a single 24 V feed enters the root and emerges on exactly one of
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

Two interlocks gate the shaft, implemented as relay-held motor control:

- the **move interlock** — the shaft may not leave beat 4 until the tape
  detent contact has closed;
- the **halt interlock** — if HALT latched in beat 2, the shaft completes
  the revolution and the motor circuit opens at top-dead-centre.

A hand crank on the camshaft (a LEGO crank on the same shaft) allows
single-stepping the whole machine with the motor unpowered — this is the
bench-test mode used throughout the bottom-up build, and it is also the
correct way to demonstrate the machine to an audience, one beat at a time.

### 4.6 Power

A single 24 V DC bus (Post Office exchange practice; relays and solenoids for
24 V are plentiful). Period-correct supply is a mains transformer with a
metal-rectifier stack; a large capacitor is not even required — relays do
not mind ripple. During development an ordinary bench PSU is used, since the
supply is outside the "brains" and offends nobody. Every coil and every
inductive contact load gets an **RC spark-quench network** across the
breaking contact (typically 100 Ω + 0.1 µF) — 1930s practice, and it is what
keeps the contacts alive.

---

## 5. Relay and actuator budget

| Item | Qty | Notes |
|---|---|---|
| Symbol latch S | 1 | needs ≥8 springsets or 1 repeater |
| State register Q1–Q3 | 3 | ≥4 changeover springsets each |
| Pending register P1–P3 | 3 | |
| Bus relays W1 W0 ML MR HALT | 5 | |
| Decoder repeaters | 3 | as springset budget requires |
| Sequencer/interlock/alarm | 5 | motor hold, move interlock, halt, alarm, spare |
| **Relays total** | **20** | **buy 30**: spares matter more than pounds |
| Solenoids: write-raise, write-lower | 2 | ~24 V pull type, short stroke |
| Escapement magnets: left, right | 2 | |
| DC motor (camshaft) | 1 | NXT motor as dumb DC |
| Copper-oxide rectifiers (or Si stand-ins) | ~50 | one per cord; ~3 cords × 16 rules |
| Eye relay (sensitive, milliamp-class) | 1 | reed/signal relay as modern equivalent |
| Solar cell + source lamp/LED | 1 + 1 | 5 V-class mini panel; shrouded gantry |
| Micro/limit/detent contact sets | ~7 | detent, 2 end stops, cam beats |

Suggested relay: genuine **BPO 3000-type** from surplus dealers for the
final machine (they are the 1936 article, and beautiful); **Omron MY4 24 VDC**
(4-pole changeover, socketed) as cheap, plentiful development stand-ins with
identical logical behaviour. Design and test with MY4s; re-terminate onto
3000-types at leisure.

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

A relay is a subcircuit: coil = series R–L (500 Ω, 0.5 H typical for a 24 V
telephone relay, τ ≈ 1 ms, operate in a few ms); contacts = current-controlled
switches sensing true coil current with **hysteresis** for pull-in (~16 V
equivalent) and drop-out (~6 V) — the essential nonlinearity of a relay.
Form-A (make), form-B (break) and form-C (changeover, break-before-make via
offset thresholds) variants live in `spice/relay.lib`, alongside
`RELAY_EYE`, the milliamp-class eye relay. The solar cell is modelled as an
illumination-driven current source with an internal shunt (lit and blocked
levels from the Phase 1 bench measurements); cords' rectifiers are standard
diode models; solenoids are bigger R–L; cam contacts are `PULSE`-driven
switches.

Each electrical test is a `.cir` deck run in batch mode (`ngspice -b`) from a
pytest harness that parses `wrdata` output and asserts numerically: pull-in
voltage between 14 and 18 V, drop-out between 4 and 8 V, latch still operated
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

**Phase 1 — Components characterised.** ngspice subcircuits; bench
characterisation of one real relay (measure actual pull-in/drop-out and coil
resistance) and of the **eye chain** (lit and blocked cell currents through
the real gantry, lamp and vane), the numbers fed back into `relay.lib` so
the models match *your* parts. *Accept:* spice tests for pull-in, drop-out,
operate time and eye-read margins; measured values within the models'
tolerance bands.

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

**Phase 5 — Sequencer.** Camshaft beat contacts (modelled as timed switches),
move and halt interlocks. *Accept:* structural full-cycle test: beats fire in
order, DECODE and TRANSFER never overlap, cycle stalls until detent closes,
HALT stops at top-dead-centre.

**Phase 6 — Mechanics.** LEGO, from the Studio 2.0 model: one tape cell
(bistable, ~10⁴ flip endurance by hand) with its vane, the read gantry over
it (eye relay follows the vane), solenoids flip it, escapement steps a
4-cell carriage against the detent. This phase is bench-test only — crank
and lamp board. *Accept:* 100 consecutive hand-cranked read/write/move
beats without a misread or half-step, with the room lights on and off (the
shrouding test).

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

- **The eye chain's margins** rest on geometry: beam alignment, vane throw
  and shrouding. All three are fixed in the Studio model before purchase,
  and Phase 1 measures the real currents before Phase 6 trusts them. If
  margins disappoint: brighter source, closer cell, deeper shroud — and
  ultimately Appendix B's contact feeler, which needs no photons at all.
- **Vane rest position** — the beam is only meaningful with the carriage
  seated; the cam gating of the READ beat plus the detent interlock make a
  mid-flight vane unreadable by construction. Keep it that way.
- **Escapement bounce** — the carriage must settle within the MOVE dwell;
  if not, lengthen the dwell (slower camshaft) or stiffen the detent.
- **Springset budget** on small relays may force more repeaters than
  budgeted; the MY4's 4 poles make this manageable in development.
- **The original page** should be recovered (screenshot or saved HTML) to
  confirm cell pitch, tape length and any mechanism worth copying outright.
- **Uniselector upgrade** — state register and decoder could later be
  replaced by a single uniselector for a more exchange-like machine; the
  plugboard interface is unchanged. Deferred.

## Appendix A — rectifier-free plugboard

One line relay per decoded jack (16 relays), each with one contact per bus it
must operate; cords then carry only coil current and no bus node ever
connects two cords. Fully isolated, no rectifiers, heavier and costlier.
Interface-compatible with §4.4; adopt only if the rectifier cords misbehave.

## Appendix B — the contact-feeler read head (fallback)

The first and third editions read by touch, as in a teleprinter
transmitter: a pivoted feeler lever lowered by cam action onto the cell; a
raised bit lifts the lever and closes a pair of contact springs, operating
S directly; a lowered bit leaves them open. No optics, no photocell, no
margins to measure — a bit is a lump of plastic and reading it is feeling
for the lump. Its weakness is contact reliability, met with teleprinter
cures (twin parallel contacts, wiping action). It is the documented
fallback should the electric eye's margins disappoint on the bench, and it
requires adding no vane to the cells — only the feeler gantry in place of
the light gantry.

## Appendix C — the surrogate-brick variant (second edition, retired)

The second edition kept the original LEGO build, motors and sensors, and
replaced only the brick: a relay rack behind a breakout panel presenting
NXT-compatible ports, motors run as dumb DC machines (encoders unconnected,
position from a retrofit indexing cam), touch sensors via a sensitive
relay, and the NXT light sensor replaced by a selenium-type read chain. It
was retired for simplicity, but this fourth edition's electric eye is its
read chain's direct descendant, now in the beam-interruption geometry the
fixed head makes possible.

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
