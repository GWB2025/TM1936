# Mechanism change — EV3 replaces NXT 2.0

> **Design history · September 2026.** This note records an earlier stage of the project. Use the [V6.1 build record](../v6.1.md) for the current geometry and test sequence.


The LEGO realisation of the machine is now based on the **EV3** kit, not the
NXT 2.0. The build follows the machine in *"Lego Turing Machine — Busy Beaver with
4 states"* by Markus Schwagenscheidt (youtu.be/OJ4dDiIwCbc), **without the
controller brick and without the colour sensor**. Source: `Turing_Machine_Full_Build_v4.io`
(Studio 2.0, 285 parts).

This supersedes the NXT figures in `TM_build_summary.md` §4. Everything below is
either read directly from the build file (**measured**), measured on the machine
(**bench**), taken from published motor characterisation (**published**), or
derived here (**derived**) — labelled as such.

---

## 1. What the build contains

**Measured** from the Studio file. No `95646` (EV3 brick) and no `95650` (colour
sensor) appear in the parts list, which matches the description of what was built.

| Assembly | Contents | Function |
|---|---|---|
| Flipper sub-assembly | **EV3 Large Motor (95658)**, 2 × bent liftarm 1×11.5, axle 5L, `Flipper` = pin connector 3L + liftarm 1×11 | Swings a lever across the tape — this is **WRITE** |
| SubModel Group 5 | **EV3 Medium Motor (99455)**, 20-tooth double-bevel gear, axle 7L, bushes, frame beams | Pinion into the tape rack — this is **TAPE STEP** |
| Tape sub-assembly | 16 × angle connector #6 (32014) as bit flags, 10 × **gear rack 1×4 (3743)**, 4 × liftarm 1×15, 2 × axle 12L | The tape itself |

**The rack is part of the tape, and the pinion is on the frame — so the tape
travels and the head stays put.** That is the same topology the relay design
already assumes: a bidirectional tape step with LEFT/RIGHT direction memory.

### Tape geometry

**Measured** from the 16 bit-flag coordinates: they sit at a uniform spacing of
**40 LDU = 2 studs = 16.0 mm**, over a total span of 600 LDU = 240 mm. **The tape
cell pitch is 16 mm.** That was the one missing number on which the whole Geneva
design was parametric.

The ten 1×4 racks sit at exactly 80 LDU (4 studs) centres, from −360.2 to
+359.8 LDU — a **continuous run of 320 mm nominal**. This matters for §4.2.

> **Revision (v3 tape sub-assembly).** The tape was subsequently rebuilt with
> **3 × gear rack 1×14×2 (18942)** at 14-stud centres in place of the ten 1×4
> racks. 18942 has axle and pin holes, so each rack is **positively located to the
> grid** rather than butted against its neighbour — which answers the build check
> in §4.2 by design, and reduces nine joints to two. Each rack spans exactly seven
> tape cells. All sixteen flags pivot on a **single axle running along the tape**,
> with red bushes as spacers; their swing plane is therefore transverse and their
> pivot axis is parallel to the direction of travel.

---

## 2. Motor electrical data

**Published.** Philo's measurements are at 9 V; Brick Experiment Channel gives
winding resistance and back-EMF constant.

| | NXT (previous) | **EV3 Large** | **EV3 Medium** |
|---|---|---|---|
| Winding resistance | 5 Ω (Gordon, measured) | **5.0 Ω** | **~11.5–13 Ω** |
| Stall current @ 9 V | 2.0 A | **1.8 A** | **0.78 A** |
| Stall torque @ 9 V | 50 N·cm | 43 N·cm | 15 N·cm |
| No-load speed @ 9 V | 170 rpm | 175 rpm | 260 rpm |
| No-load current | 60 mA | 60 mA | 80 mA |
| Back-EMF constant | — | 0.47 V·s/rad | 0.26 V·s/rad |

Two sources disagree slightly on the Medium motor — 13 Ω stated directly against
11.5 Ω implied by Philo's 780 mA at 9 V. **Take 11.5 Ω / 0.78 A as the design
figure**, being the worse case.

### The headline result

**The EV3 Large Motor is electrically the same machine as the NXT motor: 5 Ω,
1.8 A stall at 9 V.** The 2 A worst-case figure the whole MOTOR_CTRL design was
built on therefore stands unchanged, with slightly more margin than before.

**The port pinout is also unchanged** — pin 1 and pin 2 carry the drive, pin 3 is
encoder ground, pin 4 encoder +5 V, pins 5 and 6 the encoder channels. The ten
offset-latch 6P6C sockets on the board and the "unmodified cable plugs straight
in" arrangement all survive. An EV3 cable is the same connector as an NXT one.

So the *component-level* consequences of the change are nil. The
*architectural* ones are not.

---

## 3. What this does to MOTOR_CTRL

MOTOR_CTRL is a **single-motor** module: K1 run memory, K2 direction memory, K3
power, K4 H-bridge. The build has **two motors with quite different duties**.

### 3.1 The tape motor is now the Medium motor

Its stall current is **0.78 A against the 2 A the design was sized for — a 2.6×
reduction**. Consequences, all in the comfortable direction:

- K3 and K4 contact duty falls to well under half. Contact erosion and the R2/C5
  quench sizing at the motor break are now conservative by a wide margin.
- The dynamic brake through K3's release is correspondingly weaker — braking
  torque scales with the back-EMF constant, and the Medium motor's is 0.26 against
  the Large motor's 0.47. **Worth a re-check**, though §5 of `GENEVA_design.md`
  showed the brake only has to stop the crank somewhere inside a wide sector, so
  this is very unlikely to bite.
- The Medium motor is *faster* (260 rpm no-load against 175) and *weaker*
  (15 N·cm against 43). The reduction ratio to the tape needs recomputing — §4.1.

### 3.2 The flipper motor is a new and different problem

The Large motor driving the flipper is a **write actuator, not a step drive**. It
does not belong on the MOTOR_CTRL topology as it stands:

- It fires on a WRITE command from the sequencer, not on a tape step.
- Its stroke is out-and-return, so it needs either a reversing drive with two end
  limits, or a single-direction drive with a cam back to rest — the same
  seal-in-plus-cam-switch pattern MOTOR_CTRL already uses, but on its own cam and
  its own home position.
- At 1.8 A stall it is the **heavier** of the two loads, so the existing 2 A
  contact sizing belongs on *this* motor rather than on the tape motor.

**Recommendation: a second instance of the MOTOR_CTRL module rather than a new
design.** The topology — run memory sealing in from a cam contact, a power relay
that grounds both leads at release, a direction relay as the H-bridge — is exactly
what a flipper stroke needs. What differs is the cam profile and whether the
direction relay is used at all. Sizing the existing module for 2 A already covers
the Large motor; the tape instance is then over-specified, which costs nothing.

This wants deciding before MOTOR_CTRL goes onto its own PCB, because two
instances on one board is a different layout from one.

### 3.3 The missing colour sensor — READ_HEAD

The colour sensor read the bit flag. **Without it there is no READ path at all**,
and the relay machine cannot condition its next state on the tape.

**Settled approach: each bit-flag carries a metal appendage on its tip that shorts
across a gap between two fixed contacts at the head** — the flag is the switch.
`READ_HEAD_design.md` carries the full treatment. Cross-talk is zero by
construction, the tape carries no current, and the governing constraint is that the
contact force must act through the flag's pivot axis so that reading cannot write.

---

## 4. Tape step geometry

### 4.1 Geneva design re-run at p = 16 mm

Substituting the measured pitch into `GENEVA_design.md`. **Derived.**

| | n = 4 | **n = 6** |
|---|---|---|
| Sprocket PCD `D = n·p/π` | 20.4 mm | **30.6 mm** |
| Index duration (1.5 s rev) | 0.375 s | **0.500 s** |
| Peak tape speed | 103 mm/s | **64 mm/s** |
| Peak tape acceleration | 966 mm/s² (0.099 g) | **362 mm/s² (0.037 g)** |

*(`GENEVA_profiles.md` §1 subsequently takes **n = 4**, so the left-hand column is
the built configuration.)*

**Perforation scheme:** at k = 2 the perforation pitch is **8.0 mm on 12 teeth**;
at k = 3 it falls to 5.33 mm on 18 teeth. The original note warned that above 18
teeth the teeth get small for printed PLA and paper — at a 16 mm cell that
constraint now bites at k = 3. **Take k = 2.** (Moot: the perforated-tape route
was not built.)

**Reduction:** 40 rpm at the crank for a 1.5 s revolution. Against the Medium
motor's 260 rpm that is **6.5:1**, not the 4.2:1 computed against the NXT. Against
the Large motor's 175 rpm it would be 4.4:1.

Torque remains a non-issue — the wheel is smaller than the worked example, so the
1.3 mN·m peak falls further, against 15 N·cm of stall torque at the Medium motor.

### 4.2 Rack pitch — measured, and a correction

> **An earlier revision of this document gave 91.7° of pinion rotation per cell,
> and warned of 4.4 mm of accumulated error over the tape. That was wrong. The
> figure is 90°, and there is no accumulating error.**

The error was in assuming the **rack** shares the **gears'** pitch. LEGO gears are
module 1 — pitch diameter in millimetres equals the tooth count — so their circular
pitch is π ≈ 3.1416 mm. Applying that to the rack gives 62.83 mm per pinion
revolution and hence 91.7° for a 16 mm cell.

**Bench measurement settles it.** Calipers across eight 1×4 racks (80 teeth) give
**254.7 mm**:

| Hypothesis | Predicted | Error vs measured |
|---|---|---|
| **3.2 mm — stud grid, 10 teeth per 1×4 rack** | 80 × 3.2 = 256.0 mm | −1.3 mm, **0.5%** |
| π mm — module 1, as the gears | 80 × π = 251.3 mm | +3.4 mm, 1.35% |

π is excluded. And the 0.5% shortfall is not slop but corroboration:
**254.7 / 8 = 31.84 mm per rack** against a nominal 4 studs = 32 mm. LEGO moulds
parts roughly 0.2 mm under nominal so they clear on the grid — a 1×4 plate measures
31.8 mm. The racks are ordinary 4-stud parts sitting on the grid.

| | |
|---|---|
| Rack tooth pitch | **3.2 mm nominal** (0.4 studs) |
| Travel per revolution, 20T pinion | 20 × 3.2 = **64.0 mm** |
| One cell (16 mm) | **exactly 90°, and exactly 5 rack teeth** |

**The integer relationship is robust against the moulding tolerance**, which is
the important part: the bit-flags and the rack teeth are laid out on the *same*
grid, so five teeth per cell holds whether the grid unit is realised at 8.00 mm or
7.96 mm. The two shrink together. Absolute pitch would only matter if the flags and
the rack were dimensioned independently, and they are not.

LEGO racks and gears therefore carry a ~1.9% pitch mismatch, absorbed by backlash
and the tooth profiles over the one or two teeth in engagement. A known quirk, not
a problem at this scale.

**Build check:** each rack must be located by the grid, not by butting against its
neighbour. Grid-located, the teeth stay on 3.2 mm pitch indefinitely; located by
butting, the 0.16 mm undersize per part would accumulate to about 1.6 mm — half a
tooth — over the 320 mm run. *(The v3 tape answers this: part 18942 has axle and
pin holes and is positively located.)*

### 4.3 What the *motor* turns is a different question

The 90° above is the **pinion**, not the motor. What the motor turns is that
multiplied by whatever reduction sits between them — and if an indexer is fitted,
the question changes shape entirely:

| Drive | What the tape motor must do per cell |
|---|---|
| Pinion direct on the motor shaft | Exactly 90°, stopped accurately |
| Pinion through a reduction `r` | 90° × `r`, stopped accurately |
| **Through a Geneva (n = 4)** | **One full crank revolution**, stopped anywhere in a 270° dwell |
| **Through a ratchet, 5 teeth per stroke** | One full stroke, stopped anywhere past the pawl drop |

**This is the whole argument for an indexer, and it is not a mechanical nicety —
it is what makes relay control possible.** A relay machine cannot count encoder
degrees or stop a motor at a precise angle. With a Geneva or a ratchet it does not
have to: the mechanism defines the step, the cam switch defines home, and the motor
merely runs until told to stop. Without one, the tape step becomes a positioning
problem this machine has no means of solving.

### 4.4 Sprocket or rack?

**Settled: the rack.** `GENEVA_design.md` described a 3D-printed sprocket into
perforated tape; the EV3 build uses a LEGO rack and pinion, and that is what is
being built. The pitch is exact on the grid, the parts exist, and the tape is
already made. The Geneva therefore indexes the pinion shaft — see
`GENEVA_profiles.md`.

---

## 5. Open items this raises

| Item | Nature |
|---|---|
| **One MOTOR_CTRL or two?** | Decide before the MOTOR_CTRL PCB is laid out (§3.2) |
| **READ_HEAD bench work** | Contact resistance over life (`READ_HEAD_design.md` §7) |
| Dynamic braking with the Medium motor | Re-check — back-EMF constant is 0.26 against 0.47 (§3.1) |
| Which motor gets the 2 A sizing | The flipper, not the tape (§3.2) |

## 6. Items now closed

- **Tape cell pitch = 16 mm.** Measured from the build file.
- **Rack tooth pitch = 3.2 mm; one cell = 5 rack teeth = 90° of a 20T pinion.**
  Measured on the machine (§4.2). This corrects an earlier claim in this document.
- **Accumulating pitch error over the tape.** Does not exist — and the v3 tape's
  pin-located racks remove the build risk entirely.
- **Motor port pinout and socket arrangement.** Unchanged from NXT.
- **The 2 A worst-case current figure.** Still correct, now for the flipper motor.
- **What replaces the colour sensor.** A bridging contact on the flag tip.
- **Rack-and-pinion or perforated tape.** The rack (§4.4).
- **Flag swing plane.** Transverse; pivot axis parallel to tape travel (§1).

---

**Sources for the published figures:** Philo, *LEGO 9V Technic Motors compared
characteristics* (philohome.com/motors/motorcomp.htm); Brick Experiment Channel,
*Characteristics of various Lego Technic and Lego-compatible parts*; biasedlogic.com
for the EV3 output port pinout; BrickNerd for LEGO gear module; BrickLink for part
identification.
