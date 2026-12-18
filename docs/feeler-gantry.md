# The feeler gantry — build specification

> **Earlier design.** The [V6.1 build record](v6.1.md) supersedes the tape, drive and feeler arrangements below. The [bridging contact prototype](../cad/Read-Head-A/README.txt) is the current read-head proposal.

*Companion to `design.md` §4.2 (sixth edition). This is the document to
sign off before modelling the read station in Studio 2.0.*

## 1. Purpose and principle

The feeler gantry is the machine's read head. During the READ beat it
lowers a pivoted lever — the **feeler** — onto the cell under the head. A
**standing bit (1)** arrests the feeler high, and in that high position
the feeler's rear arm presses a microswitch, operating the symbol latch
group **S**. A **flat bit (0)** lets the feeler drop past to a mechanical
stop, the switch stays free, and S stays released — *released S is the
symbol 0*. For the rest of the camshaft revolution the feeler is held
lifted, well clear of the tape, so the carriage can move.

Teleprinter practice throughout: reading by touch, sensing by contact,
timing by cam.

## 2. Measured geometry (from `cad/Turing Machine.ldr`)

All LDU converted at 0.4 mm/LDU. Verify each figure in Studio before
building — they are read from the export, not from the physical model.

| Quantity | Value | Note |
|---|---|---|
| Cell pitch | 80 LDU = 32 mm (4 studs) | |
| Standing bit vs flat bit, height difference | ~35 LDU ≈ 14 mm | the discrimination the feeler exploits |
| Bit lever | 2-stud element (~16 mm) on a friction-pin pivot | must not be toppled by the probe |
| Writer (twiddle stick) working height | ~48 mm above rail datum | feeler shares this bridge |

## 3. The mechanism

**A bell-crank feeler on the writer's bridge.** One pivot, two arms:

- **Probe arm** — reaches horizontally over the tape, tip directly above
  the cell centre that the twiddle stick strikes (the same-cell rule of
  design.md §4.2). The tip is a **cup** — an axle connector or half-bush
  facing down — so that when it lands on a standing bit it centres itself
  on the bit's top and presses straight down the bit's axis, giving no
  toppling torque.
- **Rear arm** — inside the gantry frame, doing two jobs: pressing the
  **microswitch** when (and only when) the probe is arrested high on a
  standing bit; and riding on the **lifting bail** that the cam raises.

**Rest positions.** Three, defined by hard features, not by spring
tension:

1. **Lifted** (beats 2–5): bail up; probe tip ≥ 6 mm above a standing
   bit's top, and wholly outside the twiddle stick's swept volume.
2. **On a standing bit** (READ, bit = 1): bail down; tip lands on the bit
   top ~3 mm before the lever's free fall would end — that 3 mm of
   arrested travel is what presses the switch. Switch operates.
3. **Over a flat bit** (READ, bit = 0): bail down; tip passes the
   standing-bit level and lands on the gantry's own **floor stop** ~4 mm
   above the flat bit — it never touches the flat bit or the tape deck.
   Switch free.

**Return.** Gravity, helped by the lightest rubber band that gives a
crisp fall — the probe force on a standing bit must stay well under the
bit's friction-pin holding torque. Budget ≤ 0.6 N at the tip; a
subminiature switch's ~0.5 N operating force via a 1:1 bell-crank sets
the scale. If a probed bit ever moves, lighten the band, not the
geometry.

**Lift drive.** A cam lobe under the bail, on a stub shaft at the
gantry, driven from the sequencer camshaft by a LEGO axle run (universal
joints as needed) — so the READ dwell, like everything else, comes from
the one camshaft, and hand-cranking single-steps the read along with the
rest of the machine. *Until the sequencer exists* (Phase 6 bench work), a
simple hand lever on the same bail does the job.

## 4. Electrical

- **Switch**: one subminiature lever microswitch (KW12/SS-5GL class),
  SPDT, wired: common ← 5 V bus via the READ-beat cam contact; NO → the
  S-group coils. The 1932-vintage snap action is period-legal; the
  modern part is a declared equivalent (design.md §5).
- **Load**: the S group is ~11 parallel YX103 coils ≈ **0.45 A** —
  comfortably within a microswitch's rating, but wire that path in
  decent-gauge wire and keep it short.
- **Upgrade path** (only if Phase 6 shows misreads): twin switches in
  parallel — the teleprinter cure for contact uncertainty.
- **Mounting note**: KW12-class switches have 9.5 mm hole spacing, LEGO
  Technic 8 mm. Mount on a small plate (drilled ABS/ply, or a printed
  bracket) that itself bolts through Technic holes; do not rely on
  adhesive — the switch position *is* the calibration.

## 5. Structure (Studio modelling guide)

A portal frame sharing the writer's bridge or hard against it:

- Two liftarm towers (1×9 or 1×11) either side of the tape, braced to the
  bridge so feeler and twiddle stick cannot move relative to one another.
- Crossbeam carrying: the feeler pivot (axle through bushes — free, no
  friction pins), the floor stop (an axle pin the rear arm lands on), the
  switch plate, and the bail pivot.
- Feeler lever: thin liftarms (1×6 probe arm + 1×3 rear arm at right
  angles on a common axle), cup tip from an axle connector.
- Keep every gantry member outside the tape's swept envelope — the tape
  travels ~70 studs beneath it, all 16 cells passing through.

## 6. Sign-off checklist (tick these in Studio before building)

1. Probe tip x-position = twiddle stick's strike cell centre (same-cell
   rule) — within ±1 mm.
2. Tip lands ≥ 3 mm *before* free-fall bottom when on a standing bit
   (decisive switch press).
3. Floor stop holds tip ≥ 4 mm clear above a flat bit; tip never touches
   tape deck.
4. Lifted tip ≥ 6 mm above standing-bit tops, everywhere along the
   tape's travel.
5. Lifted feeler entirely clear of the twiddle stick's swept volume
   through a full write cycle.
6. Probe width < 8 mm so it can never straddle or brush the
   neighbouring cell's bit at any tape position.
7. Switch operating travel (~1 mm) achieved between rest positions 2
   and 3 with margin either side.
8. An axle route exists from the future camshaft position to the bail
   (straight runs + UJs, no interference with tape or writer).

## 7. Acceptance (folds into Phase 6, design.md §7)

- 100 consecutive hand-cranked read cycles over an alternating 1/0
  pattern: zero misreads on a lamp board.
- 100 probes of one standing bit: the bit has not moved (friction hold
  intact, probe force acceptable).
- Full-travel test: with the feeler lifted, crank the tape end to end;
  no contact anywhere.

Sign off the checklist, model it, export a fresh `.ldr` into `cad/`, and
the geometry gets re-verified against this specification from the
export.
