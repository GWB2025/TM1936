# READ_HEAD — bridging contact tape read

> **Design history · September 2026.** This note records an earlier stage of the project. Use the [V6.1 build record](../v6.1.md) for the current geometry and test sequence.


**Settled approach: each bit-flag carries a metal appendage on its tip which
shorts across a gap between two fixed contacts at the head.** The flag is the
switch. Replaces the omitted EV3 colour sensor; supersedes `EV3_mechanism_change.md`
§3.3 and the reed-switch scheme, which is retained in §8 as the fallback.

Tape geometry from `EV3_mechanism_change.md` §1: **16 cells at 16.0 mm pitch**,
flag = angle connector #6 (32014), pivoting through roughly 90°, **all sixteen on
a single axle running along the tape** — so the pivot axis is parallel to the
direction of travel and the flags swing transversely.

---

## 1. Why this is the right choice

**Cross-talk is zero by construction.** This is the whole argument. The magnetic
scheme had to discriminate the cell under the head from neighbours 16 mm away, and
that discrimination was a ratio of fields needing magnet selection, reed
orientation, polarity alternation and possibly shielding to hold up. Here only the
flag physically at the head can bridge the gap. Nothing else can, at any distance,
under any misalignment. **An entire class of problem disappears.**

**It is the genuine period answer.** Card and tape readers of the 1930s sensed
their medium with wire brushes and spring-loaded pins, not with detectors. This is
that, and it needs no component the machine does not already contain.

**Bridging is better than the common-rail version first described.** With two
fixed contacts at the head and a floating shorting bar on the flag, **no current
flows in the tape at all** — no conductive rail along its length, no return brush,
no wiring to a moving assembly. The tape stays entirely passive and floating.

**It costs nothing at the head.** No magnet to bias, no reed to select, no
sensitivity to the flipper motor's permanent field — which was a live risk for the
magnetic scheme, since the EV3 Large Motor sits close to the read position.

---

## 2. The governing constraint: reading must not write

The flag is the memory. It sits on a friction pivot in light plastic. **A read
that nudges it past centre is a silent corruption of the tape**, and a bridging
contact needs force to make a low-resistance joint. Those two requirements pull
against each other, and resolving them is the whole of this design.

### The rule

> **The contact force must act along the flag's pivot axis, or on a line passing
> through it.** Force along the axis, or radially through it, exerts no moment
> about the pivot and therefore cannot move the flag, however firm it is.

### The arrangement that satisfies it

The pivot axis runs **along the tape**, so the appendage travels parallel to it as
the tape steps. That is convenient: the fork can open along the tape while its
tines are separated **radially** with respect to the pivot axle — one nearer the
axle, one further out.

- **The two spring forces are radial**, so they exert no moment about the pivot
  and cancel each other, leaving no net bearing load. The contact can then be as
  firm as contact resistance wants, rather than as light as the flag will tolerate.
- **The appendage slides into the fork along the direction of travel**, so the tape
  step itself supplies the wipe (§3.1). The two requirements stop fighting.
- **Bifurcation gives two contact points per side**, four in all, in parallel —
  the standard answer for low-level signal contacts.
- **A lead-in chamfer on the tines** absorbs the alignment error. LEGO tolerances
  plus a friction pivot across 240 mm of tape will put the tip out by a millimetre
  or so; the fork should funnel it in.

Tines separated **tangentially** would apply maximum moment and flip the flag. The
distinction matters entirely.

---

## 3. Contact wetting — the problem the reed would have dodged

The reed was hermetically sealed and switched down to femtoamperes. **This contact
is open to air, and it has two interfaces in series** (appendage-to-tine-A and
appendage-to-tine-B), each of which can grow a film. `CAM_SWITCH_electrical.md` §3
established that bare silver below roughly 100 mA at 5 V never burns through its
own oxide and creeps upward over months — and a read contact carries less than the
cam contact's 24.6 mA, so it sits further inside that region.

### 3.1 Wipe — which this geometry gives for free

**A wiping contact cleans itself.** It is why brushes worked in card readers, and
why silver survives in sliding service but fails in static service: silver sulphide
is soft, and wiping breaks through it on every operation.

The tape's own motion provides the wipe. Do not design a contact that butts on
arrival — the wipe is the whole benefit and it is free here. A slight ramp on the
tines, so the appendage rides up into full force as it enters and drops to zero
force between cells, gives controlled force and wipe together.

### 3.2 A wetting resistor

Fit one anyway, as `CAM_SWITCH_electrical.md` §3 sets out, downstream of the
contact:

| Resistor | Extra current | Dissipation | Contact current |
|---|---|---|---|
| 100 Ω | 43.7 mA | 0.19 W | ~70 mA |
| 150 Ω | 29.1 mA | 0.13 W | ~55 mA |

`+5V_PROT` has headroom against F1's 750 mA hold for either. **100 Ω**, taking the
contact to about 70 mA, puts it at the edge of the self-cleaning region for 0.19 W.

### 3.3 Materials

| Part | Specify |
|---|---|
| Flag appendage | **Silver, or hard-gold-plated phosphor bronze.** Silver is excellent in wiping service. Avoid brass (tarnishes, harder film) and stainless (poor conductor) |
| Head fork tines | **Hard gold over nickel on phosphor bronze.** Hard, not soft — soft gold wears through in wiping service |

Make the appendage a **solid metal insert**, not plating on the plastic flag.
Plating on a wiping tip wears through and then the contact is plastic.

---

## 4. Electrical

### 4.1 The load

| | |
|---|---|
| Load | HFD3/5 coil, 178 Ω at 5 V = 28 mA, 0.14 W |
| With the 100 Ω wetting resistor | ~70 mA through the contact |
| Contact breaking duty | ~0.35 W — trivial |

The contact drives a relay coil directly. No buffer relay.

### 4.2 The 1N4148 is mandatory

**A 1N4148 must sit directly across the coil**, cathode at the driven end, so the
contact never interrupts inductive current. The reasoning is identical to
`CAM_SWITCH_electrical.md` §5: with the diode fitted, the coil current commutates
locally and the contact breaks a purely resistive path, so there is no arc, no
erosion beyond mechanical wear, and no need for an RC quench. Without it a small
wiping contact erodes or welds quickly.

### 4.3 Life

One operation per tape step, tens of thousands of cycles over the machine's
plausible life. At 70 mA with no inductive break, **electrical life is not the
limit — mechanical wear of the wiping surfaces is**, which is what §3.3 addresses.

### 4.4 A contact is not a memory

- **Latch the value into a relay.** READ_HEAD is a contact plus a latch.
- **Strobe the sample to the tape dwell.** During a step the appendage of each
  cell in turn enters and leaves the fork, so the contact will make and break its
  way along the tape. Gate the read to the dwell window the cam switch already
  defines, so the flag under the head is settled and stationary when sampled.

That contract is already the right shape; READ_HEAD needs only a strobe input.

---

## 5. Failure behaviour, and an option worth taking

**An open contact reads 0.** So a dirty interface, a bent tine, a worn appendage
or a misaligned flag all produce a **silent wrong answer** — the machine computes
the wrong thing rather than stopping. `CAM_SWITCH_electrical.md` §11 called a
gradual, intermittent fault "the worst kind to chase", and this is one.

Inverting the sense does not help; it only exchanges which failure is silent.

### The option: a complementary two-pair read

Fit **two forks — one bridged in state 1, the other in state 0** — with the flag
appendage engaging exactly one of them in each position. The logic then checks
that precisely one pair is made:

| Pair 1 | Pair 0 | Meaning |
|---|---|---|
| made | open | Cell is 1 |
| open | made | Cell is 0 |
| open | open | **Fault** — dirty contact, misalignment, flag mid-travel |
| made | made | **Fault** — short, or a bent tine |

This turns a silent wrong answer into a detectable one, for a second fork assembly
and one more relay. It also catches a flag left mid-travel by a failed write, which
nothing else in the machine currently detects.

**Worth doing.** The tape is the machine's only memory; a corrupted read is
indistinguishable from a correct one at every downstream stage, and there is no
other point at which the error can be caught.

---

## 6. What the flag geometry has to deliver

- **The "0" position must put the appendage entirely clear of the fork** — clear
  enough that neither tine can be brushed by tape wobble or flag slop.
- **The engagement must be along the tape**, so the step supplies the wipe (§3.1).
- **The fork's tines must be separated radially** with respect to the flag pivot
  axle (§2).
- **Tape acceleration cannot disturb the flags.** The inertial force from a step
  is parallel to the pivot axis, which exerts no moment about it — true at any
  magnitude, and it holds whether or not an indexer is fitted. The appendage's
  added mass is therefore not a concern.
- **What holds a flag in position** is still open. The flags pivot freely on a
  shared axle with bushes as spacers; the restraint appears to be gravity against
  a stop rather than a detent. On a part this small the holding torque is a
  fraction of a mN·m, which is why the radial-force rule in §2 is a requirement
  rather than a refinement. **Lock the flag axle to the frame** so it is a fixed
  shaft and each flag pivots independently, or flipping one may drag its
  neighbours.

## 7. Verification plan

1. **One flag, one fork, on the bench.** Measure contact resistance in the made
   state over a few hundred engagement cycles, with and without the wetting
   resistor. This is the number that decides whether the scheme is sound.
2. **Confirm the read does not write.** Cycle the fork against a flag set to each
   state and verify the flag never moves. If it does, the fork axis is not radial.
3. **Check the "0" clearance** with the tape deliberately misaligned to the limit
   of its slop.
4. **Then** the latch and strobe in ngspice against the sequencer dwell window,
   and the module deck.

Steps 1–3 are mechanical and belong on the bench. Step 4 is the electrical module.

## 8. Fallback: reed switch and flag magnets

Retained in case §7 shows the contact cannot be made reliable at low level. In
outline: a reed switch at the head — patented **1936 by W. B. Ellwood at Bell
Telephone Laboratories**, exactly of the period — reading either magnets on each
flag tip, or better, a **bias magnet at the head with plain steel tabs on the
flags**, which keeps all field at the head and largely removes the neighbour
problem. Being sealed, a reed switches down to femtoamperes and needs no wetting
provision at all.

Its costs are the ones this scheme avoids: discrimination against neighbours at a
16 mm pitch, and sensitivity to the flipper motor's permanent field.

## 9. Open items

| Item | Nature |
|---|---|
| **Contact resistance over life** | Bench measurement — the decisive number (§7.1) |
| **Complementary two-pair read — fit it or not?** | A decision. Recommended (§5) |
| **What holds a flag in its set position** | Observe on the machine; lock the axle (§6) |
| Fork spring rate and tine geometry | Follows from §7.1 |
| Appendage and tine materials | §3.3, to confirm against what can be sourced |
| Strobe timing from the sequencer | Module deck, after the mechanics |

## 10. Items this closes

- **What replaces the colour sensor** — settled.
- **Cross-talk between adjacent cells** — structurally impossible in this scheme.
- **Sensitivity to the flipper motor's magnet** — does not arise.
- **Dependence on the flag swing plane** — resolved: the pivot axis runs along the
  tape, which is what makes the radial fork and the free wipe compatible.
- **Gold contacts or a wetting resistor** — both, for a positive reason rather than
  as a hedge. (The *cam* contact decision in `CAM_SWITCH_electrical.md` §12 is
  separate and still open.)
