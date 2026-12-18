# Geneva indexer — generated profiles and solids

> **Design history · September 2026.** This note records an earlier stage of the project. Use the [V6.1 build record](../v6.1.md) for the current geometry and test sequence.


Geometry for the tape indexer: 2D profiles from `geneva_gen.py`, solid models from
`geneva_3d.py`, and a laser sheet from `laser_sheet.py`. Settles `GENEVA_design.md`
§9.

**Configuration: n = 4, c = 40 mm, LEGO cross-axle bores on both shafts.
Build route: 3D printed.** (The laser sheet in §7 is kept as the alternative.)

The Geneva indexes the **pinion shaft directly** — the rack-and-pinion tape drive
stays, so there is no sprocket and no perforated tape. n = 4 gives 90° of output
per index, which is exactly one 16 mm cell on a 20-tooth pinion, so the wheel and
the pinion share one axle with no gearing between them.

---

## 1. Why n = 4 rather than the n = 6 the design doc recommended

The original recommendation was made when the tape was imagined as paper, and it
was driven by peak acceleration. Two things overturned it.

- **The tape is a rigid LEGO rack**, not paper.
- **All sixteen bit-flags pivot on a single axle running along the tape**
  (measured from `Turing_Machine_New_build_Tape_Subassembly_v3.io`). The inertial
  force from a tape step is therefore parallel to the flag pivot axis, and a force
  parallel to an axis exerts no moment about it. **Tape acceleration cannot flip a
  flag, at any magnitude.**

That removes the entire case for the gentler profile. What n = 4 buys instead:

| | n = 4 | n = 6 |
|---|---|---|
| Output per index | **90° — one cell on a 20T pinion, direct** | 60°, needs an exact 1.5:1 step-up (24T→16T) |
| Gear meshes between Geneva and pinion | **none** | one, with its backlash |
| Dwell | **270°** | 240° |
| Peak tape acceleration | 966 mm/s² (0.099 g) | 362 mm/s² (0.037 g) |

The wider dwell also helps the brake and the cam-switch margin.

---

## 2. Dimensions

Standard external Geneva relations, with `a² + b² = c²`:

| | | |
|---|---|---|
| Slots | n | **4** |
| Centre distance | c | **40.000 mm** |
| Crank pin radius | a = c·sin(π/n) | **28.284 mm** |
| Wheel slot-mouth radius | b = c·cos(π/n) | **28.284 mm** |
| Radial slot travel | s = a + b − c | **16.569 mm** |
| Innermost roller radius | c − a | **11.716 mm** |
| Wheel outer diameter | 2b | **56.57 mm** |
| Slot width | roller + 0.30 | **6.30 mm** |
| Locking disc radius | r_lock | **18.000 mm** |
| Scallop bottom radius | c − r_lock | **22.000 mm** |
| Crank engaged / dwell | | **90° / 270°** |

**At 1.5 s per crank revolution:** index time 0.375 s, peak tape speed
**103.0 mm/s**, peak tape acceleration **966 mm/s² (0.099 g)**. Computed numerically
from the generated kinematics and in agreement with the analytical figures in
`EV3_mechanism_change.md` §4.1 — a useful independent check on both.

---

## 3. The plane stack — and a correction

An earlier revision said the crank arm and locking disc are kept in separate planes
"so the disc's gate never has to clear the crank pin". **That reason was wrong.**

The pin sits at r = 28.284 mm and the disc is only 18 mm in radius, so the two
could never conflict. The actual constraint is the **crank arm**: it lies along the
engaged slot at mid-index, and it is far wider than the slot's 6.30 mm. A coplanar
arm would drive into the slot walls.

The locking disc has the opposite requirement: it must be **coplanar with the
wheel** to nest in the scallops. So:

| Plane | Height | Parts |
|---|---|---|
| A, lower | 0 – 5 mm | **Crank base plate** — clears under the wheel entirely |
| B, upper | 5 – 10 mm | **Locking disc** and **wheel web**, coplanar |

The roller spans plane B on a 3 mm silver-steel dowel anchored in the base plate;
**12–14 mm** of dowel.

### The roller must fill the slot depth

A single 2.5 mm bearing engages only half a 5 mm slot and will cock in it.
**Two stacked MR63ZZ (3 × 6 × 2.5 mm) give exactly 5.0 mm.** Per
`GENEVA_design.md` §7 the crank pin must not be printed; it must not be a bare
dowel either, or the slot walls gall.

---

## 4. The locking cutouts, computed as an envelope

As §9 intended, the locking geometry is **not** taken from textbook formulas:

    disc = circle(r_lock) − ⋃  wheel(α)  ⊕ gate_clear
                            α ∈ engagement

— the circle less the swept envelope of the wheel profile transformed into the
crank's frame across the engaged arc, dilated by the running clearance. The
scallops are circles of radius `r_lock + lock_clear` centred at the crank axis as
it sits at each of the four rest positions.

Worth doing rather than reaching for a formula: the gate must clear a wheel lobe
that passes within 11.7 mm of the crank axis at mid-index, well inside the 18 mm
disc, and the resulting cut is neither a simple sector nor symmetric.

### The sign error

The first version had the wheel rotating the **same way** as the crank. An external
Geneva counter-rotates, so `θ(α)` carries a leading minus sign:

    θ(α) = −atan2( a·sin α , c − a·cos α )

With the sign wrong the roller wandered 28 mm across the wheel instead of tracking
one slot, and the swept envelope — hence the whole locking disc — was meaningless.
The check that caught it is permanent in the script: roller lateral deviation from
the slot centreline must be zero.

---

## 5. Verification

2D checks over a full crank revolution, on the generated geometry:

| Check | Result |
|---|---|
| Roller lateral deviation from the slot centreline | **0.000000 mm** |
| Disc/wheel interference during the index | **0.0 mm²** |
| Disc/wheel interference during the dwell | **0.0 mm²** |
| Disc-to-scallop running gap | 0.150 mm, uniform |
| Wall, slot side to nearest scallop | **6.74 mm** (§7 asks ≥3 mm) |
| Wall, slot bottom to axle bore | **6.07 mm** |
| Wheel free play at mid-dwell | **0.684° = 0.122 mm of tape** |
| Worst free play, and where | 2.58°, only within 19° of each handover |

3D checks on the **printed solids**, which is the stronger test because it catches
anything the plane stack gets wrong:

| Check | Result |
|---|---|
| Crank/wheel solid overlap, 36 crank angles over a revolution | **0.0000 mm³** |
| Roller-into-wheel overlap through the index | **0.0000 mm³** |

### On the free play

The wheel is not rigidly locked; 0.684° of slack at mid-dwell is 0.122 mm at the
tape against a 16 mm cell — under 1% of a cell, and far inside the read fork's
lead-in. **Not a constraint.**

Play rises to 2.58° in two 19° windows immediately after the roller leaves a slot
and before it enters the next, where the disc's horn has not yet reached the
scallop. Inherent to the handover, and it cannot be removed without fouling the
lobe during the index. It does not matter: those windows are traversed at speed
and nothing loads the wheel while they pass — **the machine parks at mid-dwell**,
where the lock is fully engaged, because that is where the cam switch opens and
the motor brakes.

### Clearance trade

Free play is set by the two clearances, not the disc radius:

| r_lock | lock_clear | gate_clear | Mid-dwell play | Tape error | Min wall |
|---|---|---|---|---|---|
| 18 | 0.30 | 0.40 | 1.367° | 0.243 mm | 6.59 mm |
| **18** | **0.15** | **0.20** | **0.684°** | **0.122 mm** | **6.74 mm** |
| 18 | 0.10 | 0.15 | 0.456° | 0.081 mm | 6.79 mm |
| 20 | 0.30 | 0.40 | 1.295° | 0.230 mm | 4.59 mm |
| 24 | 0.30 | 0.40 | 1.231° | 0.219 mm | **0.59 mm — too thin** |

r_lock = 24 is excluded — the scallop eats the wheel.

---

## 6. The printed parts

**Two parts, not three.** Printing supplies the Z offset for free, so the crank
base plate, the locking disc and the hub boss are **one printed part** —
permanently registered, nothing to bond or pin.

| Part | Build | Volume |
|---|---|---|
| **Wheel** | 5 mm web + Ø12 × 7 mm hub boss | 8.78 cm³ |
| **Crank** | Ø40 base plate with the arm and pin bore, 5 mm; Ø36 locking disc on top, 5 mm; Ø12 × 7 mm boss | 11.86 cm³ |

About 21 cm³, roughly 26 g in PETG.

### The hub boss is the real gain over sheet

A 5 mm sheet gives a cross-axle bore only 5 mm deep, which registers badly and
lets the wheel rock on the axle. The integral boss makes it a **12 mm bore** at no
cost and with no lamination. This is why printing suits these parts.

### It prints without supports

Both parts are stepped cylinders, each level wholly inside the one below — base
plate Ø40 ⊃ locking disc Ø36 ⊃ boss Ø12. **No overhangs, no supports, base-down
as modelled.**

### Orientation — correcting `GENEVA_design.md` §7

That section says to print the wheel "flat, slots vertical, so the slot walls are
layer faces rather than layer edges". **Print it flat, but that reasoning is
muddled** — printed flat, the slot walls are necessarily stacked layer *edges*, and
getting them as faces would mean printing on edge, which needs supports and puts
the in-plane working loads across the layer bonds.

Flat is still right, for better reasons: the wheel's loads are all in-plane, so the
layers are worked in shear and compression rather than pulled apart, and nothing
overhangs. What matters instead is **perimeter count**: every working surface — slot
walls, scallops, the bore — is formed by perimeters, so use **4 or more** and let
no infill reach a working face.

### Print settings

| | |
|---|---|
| Material | **PETG** over PLA — `GENEVA_design.md` §7 is right that PLA creeps under a sustained locking load |
| Layer height | 0.2 mm |
| Perimeters | **≥ 4** — they form every working surface |
| Infill | 40% or more |
| Supports | none |
| Elephant-foot compensation | **enable it.** The wheel's first layer *is* the web, so its squash-out lands directly on the scallop, which is a working surface |

### The printing analogue of kerf

Laser cutting needed kerf compensation; printing needs the opposite correction, and
it is not uniform. **FDM prints holes undersize** — typically 0.1 to 0.3 mm on
diameter — while outside edges come out slightly oversize at the first layer.

**The 0.10 mm cross-axle clearance in these parts is very likely too tight to
print.** Rather than guess, there is a gauge:

> **`bore_gauge` — print this first.** 90 × 16 × 8 mm, a few minutes. Five
> cross-axle bores at 0.10 / 0.15 / 0.20 / 0.25 / 0.30 mm clearance, identified by
> tick marks counting their position in the list, plus a 6.30 mm slot to check the
> 6 mm bearing. Pick the bore that takes a LEGO axle firmly without forcing, then
> set `axle_clear` in `geneva_gen.py` to match and regenerate.

---

## 7. The laser sheet (alternative route)

Retained in case the printed parts do not satisfy. Built to Laser Lab's house
style, confirmed from their design-setup page: RED `rgb(255,0,0)` cut lines at
0.10 mm stroke, BLUE for line engrave, a bounding box at exactly the ordered sheet
size, 3 mm minimum spacing (8 mm used), Inkscape SVG in mm.

Sheet: **300 × 200 mm, 5 mm acrylic**, 12 parts using 244 × 83 mm — 2 × wheel,
2 × locking disc, 2 × crank arm, 4 × hub washer, 2 × test coupon. On this route the
crank is **two parts**, since sheet cannot supply the Z offset.

**Kerf is compensated.** Laser Lab ask for the part drawn oversize by kerf/2 all
round and quote 0.30 mm kerf as their example. One `buffer(+kerf/2)` on the solid
does it everywhere at once — the outline grows and every hole shrinks, because the
beam is pushed into the waste on both:

| | Nominal | Drawn | After cutting |
|---|---|---|---|
| Wheel outer radius | 28.284 | 28.434 (+0.150) | **28.284** |
| Axle bore span | 5.000 | 4.700 (−0.300) | **5.000** |

Confirm the kerf for 5 mm acrylic before ordering; change `KERF` and regenerate.

---

## 8. Files

**3D print (current route)**

| File | Purpose |
|---|---|
| `geneva_wheel.step` / `.stl` | Wheel with integral hub boss |
| `geneva_crank.step` / `.stl` | Base plate + locking disc + boss, one part |
| `geneva_assembly.step` / `.stl` | Both parts at rest, crank 180°, wheel locked |
| `bore_gauge.step` / `.stl` | **Print first** — bore clearance gauge (§6) |
| `geneva_3d.py` | Solid-model generator |
| `check3d.py` | 3D interference sweep |

**2D and laser**

| File | Purpose |
|---|---|
| `geneva_gen.py` | Parametric profile generator, and the 2D checks |
| `geneva_wheel/lock_disc/crank_arm.dxf` `.svg` | Nominal profiles for CAD |
| `geneva_all_parts.dxf`, `geneva_assembly.svg`, `geneva_params.json` | Nested sheet, assembled view, parameters and checks |
| `geneva_laser_300x200_5mm.svg` | Kerf-compensated laser sheet |
| `geneva_laser_300x200_5mm_labelled.svg` | As above plus a blue engrave layer |
| `laser_sheet.py` | Laser sheet generator |

The solids are built from the **same shapely profiles** that passed the 2D checks,
extruded at a 0.010 mm chord tolerance — an order below layer height — so the STEP
inherits the verification rather than being redrawn by hand. The laser SVGs are
kerf-compensated; everything else is nominal.

A consequence worth knowing: because the solids are extruded polygons, the STEP is
essentially a **faceted** solid rather than an analytic one — 323 of the wheel's
324 faces are planes, and only the hub boss is a true cylinder. Irrelevant for
printing; it does mean that in CAD you cannot select the bore as a single
cylindrical face or fillet a true circular edge.

## 9. Open items

| Item | Nature |
|---|---|
| **Bore clearance** | Print `bore_gauge`, pick a fit, regenerate (§6) |
| **Cam disc** | Still to draw — crank shaft, home at mid-dwell, 20° dwell per `CAM_SWITCH_electrical.md` §6. It can share the crank's hub boss |
| **Where the reduction goes** | 6.5:1 from the EV3 Medium motor to a 40 rpm crank (`GENEVA_design.md` §6) |
| Frame mounting | c = 40.000 mm is exact, and **exactly 5 LEGO studs** — both axles sit on the Technic grid with no adapter |
