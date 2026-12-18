# Turing machine — build summary

> **Design history · September 2026.** This note records an earlier stage of the project. Use the [V6.1 build record](../v6.1.md) for the current geometry and test sequence.


A consolidated record of the relay Turing machine work to date, assembled
2026-09-06. Companion to `GENEVA_design.md`, `CAM_SWITCH_electrical.md` and
`EV3_mechanism_change.md`, which hold the detailed treatment of the subjects they
name.

> **§4 was revised when the LEGO realisation moved from the NXT 2.0 to the EV3
> kit.** `EV3_mechanism_change.md` is the authority on that change and on what it
> does to MOTOR_CTRL.

---

## 1. The machine and the ground rules

A Turing machine in the style of 1936, built with **relays as the primary logic
device**. No modern semiconductors: no transistors, ICs, optocouplers, solid-state
relays or vacuum tubes. The single exception is the **1N4148 diode**, permitted as
the modern stand-in for a copper-oxide rectifier — used for steering, isolation and
flyback only.

Marc Raynaud's experimental electromechanical Turing machine has served as a
reference design throughout.

**Method: bottom-up.** Elementary sub-units are simulated and verified first, then
worked up into module-level decks, which are in turn verified against the timing
contracts the neighbouring modules impose. Simulation is in ngspice and LTspice 24.

Signals crossing module boundaries carry UPPERCASE label names.

---

## 2. Memory cell and the multi-cell array

A **single memory cell** was designed in EasyEDA with four functional blocks:

| Block | Function |
|---|---|
| AND gate decoder | Cell select |
| H-bridge | Bipolar drive into the latching coil |
| MEMORY | HFD3/5-L1 latching relay |
| DISPLAY | State indication |

Two things came out of this stage.

**A wiring error in the H-bridge**, found and corrected: the 10 kΩ pull-downs sat
*in series* with the latching coil rather than shunting the drive nodes. This is
the sort of fault that simulates as a cell that will not latch, and it is worth
recording because the topology invites it.

**Correct latching relay variants selected**, with SPICE subcircuit models built
and verified for both the HFD3/5-L1 latching relay and the YX103 monostable, each
exercised on its own block-level test bench before being trusted in a larger deck.
A material amount of the effort here went into LTspice netlist problems with the
subcircuit models rather than the circuits themselves.

**Scaling to an array exposed two failure modes:**

- **Read-bus contention** — unselected cells loading or driving the shared read bus.
- **Cross-write hazard** — a write to one cell disturbing a neighbour through the
  shared drive rails.

**Steering diodes** are the identified fix for both.

---

## 3. Relay drive and characterisation

### YX103-05VDC-1CS (monostable)

| Parameter | Value |
|---|---|
| Coil voltage | 5 V |
| Coil resistance | 125 Ω |
| Coil current | ~40 mA |
| Inductance (SPICE) | parameterised 150 mH / 300 mH / 1.2 H |
| Working value | **300 mH** |

Pin 5 is the positive coil terminal, pin 2 the ground terminal.

Coil turn-off transients were compared with and without a freewheel diode. The
adopted flyback suppression is a **27 V zener in series with a 1N4148 clamp** —
this trades a controlled, bounded transient for a faster release than a plain
freewheel diode gives.

### Verified pinouts

| Relay | Coil | Pole 1 | Pole 2 |
|---|---|---|---|
| HFD3/5 | 1 (+) / 12 (−) | COM 3, NC 4, NO 5 | COM 10, NC 9, NO 8 |
| G2RL-24 DC5 | 1 / 8 | COM 2, NC 3, NO 4 | COM 7, NC 6, NO 5 |

### EasyEDA library trap

**Diode symbol pin conventions are not consistent.** 1N5819 and 1N4007 symbols use
pin 1 = cathode, pin 2 = anode; `1N4148_C18195411` uses pin 1 = anode, pin 2 =
cathode. Always read the pin names before wiring a diode — a reversed steering
diode in an array is a slow fault to find.

---

## 4. Tape drive and motors

The LEGO realisation is based on the **EV3** kit, following the machine in *"Lego
Turing Machine — Busy Beaver with 4 states"* by Markus Schwagenscheidt, built
**without the controller brick and without the colour sensor**. Full treatment in
`EV3_mechanism_change.md`; the essentials:

**Two motors, not one.**

| Motor | Duty | Winding | Stall @ 9 V |
|---|---|---|---|
| **EV3 Large (95658)** | Flipper — the WRITE actuator | 5.0 Ω | **1.8 A** |
| **EV3 Medium (99455)** | Pinion into the tape rack — the TAPE STEP | ~11.5 Ω | **0.78 A** |

The EV3 Large motor is electrically the same machine as the NXT motor the design
was originally sized against, so **the 2 A worst-case figure stands** — it now
belongs to the flipper rather than the tape. The port pinout is likewise unchanged
(pins 1 and 2 drive, pin 3 encoder ground, pin 4 encoder +5 V, pins 5 and 6 the
encoder channels), so the ten offset-latch 6P6C sockets and the unmodified-cable
arrangement all survive.

**The tape carries the rack and the pinion is on the frame, so the tape travels
past a fixed head** — the topology the relay design already assumes. The tape is
16 cells at a measured **2-stud, 16.0 mm pitch**.

Two consequences that are *not* absorbed by the existing design: MOTOR_CTRL is a
single-motor module against two motors of quite different duty, and **the omitted
colour sensor leaves no READ path at all**. Both are carried in §8 and §9.

### MOTOR_CTRL — first revision, superseded

Omron G2RL-24 DC5 relays with 2N3904 coil drivers and a 2N3906 direction-retention
latch. Scrapped under the period constraint.

### MOTOR_CTRL — settled architecture

Relay-only. Transistor buffers become sensitive relays; transistor latches become
relay seal-in contacts. A single module, **four DPDT relays plus two input buffer
relays**:

| Relay | Role |
|---|---|
| **K1** | Run memory — seals in from `CAM_RETURN` |
| **K2** | Direction memory — seals in from `CAM_RETURN` |
| **K3** | Power relay — pole 1 carries `RUN_BUS` (+9 V / GND), pole 2 carries `CAM_FEED`; both poles on the same relay |
| **K4** | Direction relay — the complete H-bridge; de-energised = **Right** |

K3 releasing grounds both motor leads, giving **dynamic braking**. The Geneva's
240° dwell (§5) means that brake need only stop the crank *somewhere* in a wide
sector, not precisely.

---

## 5. Geneva mechanism — conclusions

Full treatment in `GENEVA_design.md`, re-run at the measured 16 mm cell pitch in
`EV3_mechanism_change.md` §4. The headline results:

- **Six slots (n = 6).** Peak angular acceleration is four times gentler than
  n = 4, the wheel never turns faster than the crank (peak ratio exactly 1.00), and
  the sprocket pitch circle is 50% larger for the same cell pitch. The cost —
  dwell falling from 270° to 240° — is irrelevant. n = 3 is out: 31× peak
  acceleration is a hammer blow on paper tape.
- **Home at the centre of the mechanical dwell**, giving **±120° of crank
  overshoot** before the pin can re-engage, with the wheel locked throughout.
- **Film-style perforation scheme**: multiple perforations per cell multiply the
  tooth count while leaving the pitch circle fixed. At a 16 mm cell, **k = 2** is
  the pick — 12 teeth at an 8.0 mm perforation pitch; k = 3 puts the teeth at
  5.33 mm, too fine for printed PLA and paper.
- **At p = 16 mm, n = 6:** sprocket PCD 30.6 mm, index 0.500 s of a 1.5 s
  revolution, peak tape speed 64 mm/s, peak acceleration 362 mm/s² (0.037 g).
- **Torque is a non-issue**: ~1.3 mN·m peak or less, against 15 N·cm of stall
  torque at the Medium motor.
- **Do not print the crank pin** — steel dowel with a ball-bearing roller. Print
  the wheel flat so the slot walls are layer faces. PETG over PLA in a warm room.

The cell pitch, previously the one missing number, is now fixed at **16 mm**. What
is open instead is whether the Geneva drives a **printed sprocket into perforated
tape** or a **pinion into the LEGO rack** — see §8.

> **Superseded.** `GENEVA_profiles.md` reverses the n = 6 recommendation in favour
> of **n = 4**, which gives 90° per index — exactly one cell on a 20-tooth pinion,
> with no gearing between the Geneva and the pinion. The acceleration argument for
> n = 6 fell away once the tape became a rigid LEGO rack whose flags cannot be
> disturbed by an axial step.

---

## 6. Cam switch — conclusions

Full treatment in `CAM_SWITCH_electrical.md`. The headline results:

- A **passive dry contact** between `CAM_FEED` and `CAM_RETURN`, with no
  connection to any supply, sitting in the K1/K2 seal path.
- **24.6 mA in RIGHT, 49.1 mA in LEFT**, with 4.37 V reaching the coil against a
  3.75 V must-operate — 16.5% margin on a seal that only has to hold an
  already-operated relay.
- **The risk is too little current, not too much.** At 24.6 mA the design sits
  inside the region where silver contacts no longer burn through their own oxide
  film. Specify gold-plated or bifurcated crossbar contacts, or fit a wetting
  resistor from `CAM_RETURN` to ground.
- **Wire the NO contact**, lever riding the disc OD and dropping into a notch at
  home. This is fail-safe: any follower failure opens the contact and stops the
  motor. The inverse arrangement runs the motor continuously on the same failure.
- **No RC quench at the cam contact.** The flyback diodes sit directly across the
  coils, so the coil current commutates locally and the contact interrupts a purely
  resistive path. The R2/C5 quench belongs at the motor break, not here.
- Dwell margin is 8.3× at the assumed 1.5 s revolution, falling to 2.2× at 400 ms.

The same contact-wetting analysis applies to the READ_HEAD contact (§9), and more
sharply, since a read contact carries even less current.

---

## 7. Toolchain

| | |
|---|---|
| Simulation | ngspice; LTspice 24 on Windows |
| EDA | EasyEDA Pro — project "LEGO Controller SAI", board "LEGO Controller" |
| Schematic pages | MOTOR_CTRL, PWR_ENTRY, LOGIC_DIST, MOTOR_DIST (four A4 pages) |
| PCBs | "PWR_ENT LOG_DIST MTR DIST" exists; **MOTOR_CTRL to go on its own PCB** |
| Bridge | Local `easyeda-mcp-pro` MCP server to EasyEDA Pro on `win-vd97kh25eqa` |
| Design assistant | SAI (SpeedUp, speed-up.ai) — block diagrams, schematics, netlists; exports to KiCad |
| Mechanical | Studio 2.0 for the LEGO build; OnShape for CAD |
| Diagrams | Python SVG generator for the system architecture block diagram |

Surface-mount parts are accepted only where no through-hole equivalent exists; the
MOTOR_CTRL board is otherwise entirely through-hole. Some LCSC parts still lack
footprints and 3D models — these have been requested (turnaround up to about three
days) with placeholder components used meanwhile.

---

## 8. Open items

| Item | Blocks | Nature |
|---|---|---|
| **READ_HEAD module** | The machine cannot condition on the tape without it | New module — a bridging contact on the bit flag replaces the omitted colour sensor |
| **One MOTOR_CTRL or two?** | The MOTOR_CTRL PCB layout | Architectural — two motors of different duty against a single-motor module |
| **Bore clearance for the printed Geneva** | Printing the indexer | Print the bore gauge, pick a fit, regenerate |
| **Cam disc** | The cam switch's mechanical half | Still to draw; it can share the Geneva crank's hub boss |
| **Gold contacts vs wetting resistor** | Cam switch and READ_HEAD BOM | A decision, not a calculation |
| **Maximum HEAD pulse width** | ROM specification | A requirement to be written down — a pulse still asserted at home advances a second cell |
| **Runaway backstop** | Sequencer | Accept for a bench machine, or add a timeout |
| Dynamic braking with the Medium motor | Tape stop accuracy | Re-check — back-EMF constant 0.26 against the Large motor's 0.47 |

**Closed:** tape cell pitch (16 mm, measured); rack tooth pitch 3.2 mm, one cell =
5 rack teeth = 90° of a 20T pinion (measured); motor port pinout and socket
arrangement (unchanged from NXT); the 2 A worst-case current figure (still correct,
now for the flipper motor); rack-and-pinion retained over perforated tape.

## 9. Next modules

**READ_HEAD** has become the priority, because it is a gap rather than a
refinement — without it there is no path from the tape into the logic. A metal
appendage on each bit flag bridging two fixed contacts at the head, treated the
usual way: sub-unit first, then a module deck, gated to the tape dwell so the flag
is settled when it is read.

**The direction-routing bank** — head-direction capture and T-pulse steering into
HPCIR — remains queued behind it, to be verified against the HPCIR toggle-window
and the sequencer timing contracts.

**MOTOR_CTRL has no document of its own.** Its architecture is recorded only as §4
of this summary, which is thin for a module heading to its own PCB.
