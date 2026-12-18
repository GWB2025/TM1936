# Geneva mechanism — design approach and first numbers

> **Design history · September 2026.** This note records an earlier stage of the project. Use the [V6.1 build record](../v6.1.md) for the current geometry and test sequence.


> **Revision note (2026-09-06).** The missing number has been found. The EV3 build
> fixes the tape cell pitch at **p = 16 mm** (2 studs), measured from
> `Turing_Machine_Full_Build_v4.io`. The worked example below is at an assumed
> 20 mm; `EV3_mechanism_change.md` §4.1 re-runs the table at 16 mm. The
> recommendations — n = 6, home at mid-dwell, k = 2 perforations per cell — all
> survive the substitution. **Also open: whether the sprocket-into-perforated-tape
> route below survives at all, or is displaced by the LEGO rack and pinion the
> build actually uses.** See §8.
>
> **Further revision (2026-09-07).** The rack was retained and the slot count
> reversed to **n = 4**; see `GENEVA_profiles.md` §1. The §7 printing note on
> orientation is corrected there too.

Sprocket into perforated tape, 3D printed. One crank revolution = one tape cell.
Cam disc on the crank shaft, per `CAM_SWITCH_electrical.md`.

Everything below is parametric in the cell pitch, worked through at an assumed
**20 mm**. Substitute and re-read.

---

## 1. The design chain

Work backwards from the tape:

1. Cell pitch `p` and the sprocket fix the output rotation per cell
2. Slot count `n` fixes the output angle (360/n), the engagement/dwell split, and
   the acceleration the tape sees
3. Centre distance `c` then fixes every dimension: pin radius `a = c·sin(π/n)`,
   wheel slot radius `b = c·cos(π/n)`, slot travel `s = a + b − c`
4. Sprocket pitch circle follows: **`D = n·p/π`**, independent of tooth count
5. Home goes in the middle of the mechanical dwell, and the cam disc follows
6. Motor reduction falls out of the revolution time

## 2. Choosing the slot count

Exact kinematics, θ(α) = atan( λ·sinα / (1 − λ·cosα) ) with λ = sin(π/n),
differentiated numerically over the engagement arc:

| n | Output per cell | Crank engaged | Dwell | Peak ω_out/ω_in | Peak accel / ω_in² |
|---|---|---|---|---|---|
| 3 | 120° | 60° | 300° | 6.46 | **31.4** |
| 4 | 90° | 90° | 270° | 2.41 | 5.41 |
| 5 | 72° | 108° | 252° | 1.43 | 2.30 |
| **6** | **60°** | **120°** | **240°** | **1.00** | **1.35** |
| 8 | 45° | 135° | 225° | 0.62 | 0.70 |

Three is out — 31× is a hammer blow on a paper tape. The real choice is 4 or 6.

**I would take n = 6.** Peak acceleration is four times gentler than n = 4, the
wheel never turns faster than the crank (ratio exactly 1.00), and the sprocket
pitch circle comes out 50% larger for the same cell pitch, which is what buys back
the polygon error. The cost is dwell falling from 270° to 240°, which is
irrelevant — see §5.

*(Superseded: `GENEVA_profiles.md` §1 takes n = 4, because the acceleration
argument fell away and 90° per index drives a 20-tooth pinion directly.)*

## 3. Worked example, n = 6, p = 20 mm, 1.5 s revolution

| | n = 4 | **n = 6** |
|---|---|---|
| Sprocket PCD `D = n·p/π` | 25.5 mm | **38.2 mm** |
| Index duration | 0.375 s | **0.500 s** |
| Peak tape speed | 129 mm/s | **80 mm/s** |
| Peak tape acceleration | 1208 mm/s² (0.12 g) | **452 mm/s² (0.05 g)** |

At the actual 16 mm pitch these become PCD 30.6 mm, 64 mm/s and 362 mm/s² (0.037 g)
for n = 6 — see `EV3_mechanism_change.md` §4.1.

At c = 50 mm: **pin radius 25.00 mm, wheel slot radius 43.30 mm, slot travel
18.30 mm.** Scale `c` freely — every dimension is proportional to it.

## 4. Perforation scheme — borrow from film

A sprocket that advances one *cell* per index would need only `n` teeth, and an
n-sided sprocket pulls the tape in chords: 7.6% pitch error at 8 teeth. The fix is
the one 35 mm film uses, which is fitting since the Geneva came from projectors:
**several perforations per cell**, so the tooth count multiplies while the pitch
circle stays put.

With `k` perforations per cell the sprocket has `N = k·n` teeth at pitch `p/k`,
and `D` is unchanged:

| k | Teeth (n=6) | Perf pitch (p=20) | Perf pitch (p=16) | Polygon error |
|---|---|---|---|---|
| 1 | 6 | 20.0 mm | 16.0 mm | 13.4% |
| **2** | **12** | **10.0 mm** | **8.0 mm** | **3.4%** |
| 3 | 18 | 6.67 mm | 5.33 mm | 1.5% |

**k = 2.** Below 12 teeth the chordal error starts to show up as cell-to-cell
pitch variation at the read head; above 18 the teeth get small for printed PLA and
paper — and at the 16 mm cell the k = 3 perforation pitch of 5.33 mm is over that
line, which is what settles the choice.

## 5. Home position — this is the one that protects the tape

The cam opens at home and the motor brakes. If home sat at the start of the index,
any overshoot would drive the pin into a slot and part-advance the tape.

**Put home at the centre of the mechanical dwell.** With n = 6 that leaves
**±120° of crank overshoot** before the pin can engage, and the wheel is locked by
the locking disc throughout. The 20° cam dwell we assumed for the electrical
design sits comfortably inside that window — the two dwells are independent, and
the mechanical one is six times the larger.

This is also what makes the braking requirement soft. The dynamic brake does not
have to stop the crank precisely; it only has to stop it somewhere within a 240°
sector. That margin is what absorbs the weaker brake of the EV3 Medium motor.

**And it is the reason an indexer is needed at all.** See §8.

## 6. Motor and torque

Crank at 40 rpm for a 1.5 s revolution. Against the EV3 Medium motor's 260 rpm
no-load that is **about 6.5:1**; against the EV3 Large motor's 175 rpm it would be
**about 4.4:1**. (The original figure of 4.2:1 was computed against the NXT
motor's 170 rpm.)

Torque is a non-issue. A printed PLA wheel of 96 mm diameter and 5 mm thickness is
about 45 g, J ≈ 5.3 × 10⁻⁵ kg·m², and at the peak angular acceleration that is
**1.3 mN·m** — against an EV3 Medium stall torque of 15 N·cm, or a Large motor's
43 N·cm. Three orders of margin either way. The mechanism is inertia-light and the
motor is enormously oversized for it, which is the comfortable direction to be
wrong in.

That also means the **2 A stall assumption in the electrical design is a
worst-case that this mechanism will never approach** in normal running, and
confirms the running current will sit near the motor's own no-load figure.

## 7. What 3D printing changes

- **Do not print the crank pin.** Use a steel dowel with a ball bearing as the
  roller. A printed pin wears into an oval within a few hundred cycles and the
  index goes sloppy. This is the single highest-value metal part.
- **Slot width = roller diameter + 0.3 mm** for printed tolerance. Tighter binds,
  looser lets the wheel rattle at entry.
- **Print the wheel flat**, slots vertical, so the slot walls are layer faces
  rather than layer edges — much better wear and a smoother entry.
  *(Corrected in `GENEVA_profiles.md` §6: flat is right, but printed flat the slot
  walls are necessarily stacked layer edges. The reason to print flat is that the
  loads are in-plane and nothing overhangs; what matters is perimeter count.)*
- **Locking disc and wheel as one print each.** The locking arcs must be concentric
  with the slots or the lock fights the index.
- Wall thickness at the slot roots is the weak point; keep ≥3 mm of material
  between the slot end and the wheel periphery.
- PETG over PLA if the machine will sit in a warm room — PLA creeps under a
  sustained locking load.

## 8. Open questions

- ~~**Cell pitch**~~ — **settled at 16 mm** (2 studs), measured from the EV3 build.

- ~~**Pinion rotation per cell**~~ — **settled by measurement.** See the correction
  below.

- **Why an indexer is needed at all — the case, restated.** A relay machine cannot
  count encoder degrees or stop a motor at a chosen angle. A Geneva or a ratchet
  removes the need to: the mechanism defines the step exactly, the cam switch
  defines home, and the motor merely runs until it is told to stop, anywhere inside
  a wide dwell. **Without an indexer the tape step becomes a positioning problem
  this machine has no means of solving.** That, rather than tape protection, is the
  first-order argument for the mechanism described here.

- ~~**Does *this* indexer get built, or a ratchet, or the sprocket at all?**~~ —
  **settled: the Geneva indexes the LEGO pinion.** The printed sprocket and
  perforated tape described in this document are not built. See
  `GENEVA_profiles.md`.

- **Tape width and material**, which sets the perforation size and the sprocket
  tooth profile — only if the perforated-tape route is taken. It is not.

- **Centre distance `c`** — settled at 40 mm, which is exactly 5 LEGO studs.

### Correction — the pinion figure

An earlier revision of this document claimed that if the Geneva indexed a LEGO
pinion rather than a sprocket, a 20-tooth pinion would want **91.7°** per cell
rather than 90°, accumulating about 4.4 mm over the 16-cell tape. **That was
wrong**, and the drift does not exist.

The error was assuming the rack shares the gears' module-1 circular pitch of
π ≈ 3.1416 mm. **Calipers across eight 1×4 racks — 80 teeth — measure 254.7 mm**,
against 256.0 mm predicted for a 3.2 mm stud-grid pitch and 251.3 mm for π mm. The
π hypothesis is excluded by 3.4 mm; the 3.2 mm hypothesis is 1.3 mm high, which is
254.7/8 = **31.84 mm per rack** against a nominal 32 mm — the standard LEGO
moulding undersize that lets parts clear on the grid.

So the rack pitch is **3.2 mm nominal**, a 20-tooth pinion travels 64.0 mm per
revolution, and one 16 mm cell is **exactly 90°, and exactly five rack teeth**.

The integer relationship is robust against the moulding tolerance: the bit-flags
and the rack teeth sit on the *same* grid and shrink together, so five teeth per
cell holds whatever the grid unit is realised at. See `EV3_mechanism_change.md`
§4.2, and the build check there — each rack must be located by the grid rather than
by butting against its neighbour, or the undersize accumulates to about half a
tooth over the 320 mm run.

## 9. Next step

Done — see `GENEVA_profiles.md`. The profiles were generated numerically (wheel
slots, and the locking cutouts as the swept envelope of the locking disc) and
exported as DXF, SVG and STEP at true scale. Computing the envelope directly
avoided the textbook locking-disc formulas, which are easy to get subtly wrong.

No sprocket teeth were cut: the rack-and-pinion tape drive was retained, so the
Geneva indexes the pinion shaft directly.
