TURING MACHINE CHALLENGE
Version 6.1  /  Bridging read head A  /  17 December 2026

Start with Read-Head-A-Workshop.pdf. Sheet 2 locates the mounting holes.
Sheet 3 gives the spring and bridge dimensions. Sheet 6 is the bench record.
This folder contains the full issue, including the Studio model and the PDF.

STUDIO
Open Turing-V6.1-Read-Head-A.io. The head is over cell 09, which is at 0.
Expand Read and write head, then Read 0 - blue down or Read 1 - red down.
The two discs belong to each Flag submodel under the 16 memory cells.
The gold colour identifies the conductive parts. A leaf and its button are
one custom part. Each screw, washer and nut is one simplified assembly.
The 805 model entries include 763 original parts, 32 disc stacks, 2 carriers,
4 spring assemblies and 4 fixing sets. Wire runs are left for bench fitting.
New custom parts carry geometry only. Use the saved transforms. Automatic
snapping, collision detection and spring behaviour are unavailable for those
parts. Save native changes to a new file.

Detail/RH-A-State-0.io and Detail/RH-A-State-1.io isolate the reader,
the two 40490 mounting beams and flag 09. They show the loaded and relaxed
spring positions at each stop. The rest of the tape and shaft are hidden by
omission. These two views are illustrations, not freestanding test rigs.

MECHANICAL PARTS
All dimensions are in mm. Import STLs at 100 percent. Print one Carrier-0
and one Carrier-1. The parts are handed. Keep support marks off the glue
lands, countersinks and underside of the feet. Check that the printed rail
has not warped and that both feet sit flat. The free-tip dimension governs.
Deburr and check the holes with the actual fasteners. Use the OpenSCAD
source ReadHead.scad to adjust land position if needed. The variable part
selects 0 or 1 for export and 2 for both. In the source, X is Studio X, Y
is Studio Z and height zero is the top of the fixed beam at Studio Y = 7.2.
For any point in the SCAD model, the Studio millimetre coordinates are
(x, 7.2 - height, y). Multiply by 2.5 for LDraw units.

Disc-jig.stl is an optional centring nest. Disc-jig.scad defines a 6.12
disc recess with a 7.34 bush guide. Check the fit on a loose bush. The
0.16 recess leaves a nominal 0.04 of the 0.20 stack proud. Use a fine
layer height or machine the step. A 3 mm hole accepts a soft ejector.
Dry fit first. Never force the bush into a tight bore. Avoid adhesive
squeeze-out and keep the wiping surface clean.

Cutting contains nominal outlines with no kerf allowance. The profiles
are for different stock, so cut them separately. The two DXFs each give
one closed profile. The SVG puts both shapes on one sheet for reference.
Use four leaves and two bridge discs for the first trial. Custom hemispherical
buttons are specified on sheet 3. Their bases must be electrically bonded
to the leaves. Check final projection after joining. Strips must stay
electrically separate. Make the other 30 discs only after a successful trial.

CHECKS AND LIMITS
The derivative was built from the 763-part Turing_Machine_v6_1_Geneva.io,
local Studio save of 17 December 2026 at 19:02, with SHA-256 digest
26947dcc0a04bc9026c80c07bc8b330c41b4bb3ca48308071e34cbf1e3427b41.
The original and the synced project sources are unchanged.

Both LDraw streams were compared, the archive entries and embedded parts
checked and the geometry re-read independently. All 763 old placements and
old custom parts were preserved. No native Studio round trip was performed.
The STL exports have two facets sharing each edge and positive volume.
See sheet 5 for the nominal mesh tests. They check surface intersections,
not solid containment, geometric tolerances or manufacturing quality.
The writer trajectory uses the V6.1 illustrative motion. The 0.61 mm
estimate uses a projected 48 mm half-length arm with 3.6 mm radial envelope.
Check the real hardware before running a motor.

Calculation/Closing-load.csv contains the quasi-static estimates every
0.01 degree from the fully seated position to 15 degrees above the stop.
Deflection and force are per leaf. Torque is for the pair in mN m, with
the friction coefficient shown in each column heading. This idealisation
does not include gravity, pivot friction, contact bounce or an electrical
contact model. A sharp step at the disc edge is assumed, with two matched
springs and rigid, centred faces. A radiused disc edge will change the peak.
The friction coefficients are sensitivity cases, not measured values.

To inspect the calculation, use Python 3.12 with NumPy 1.26 or newer.
Within Calculation, run python3 -m unittest and python3 sweep.py.
The C51000 modulus used for the trial is 110 GPa, from the Aurubis
C51000 (CuSn5) data sheet, page 1.
https://www.aurubis.com/dam/jcr%3A443c8087-9662-495f-8135-4c497045da72/c51000-cusn5-us.pdf

The key decision is whether gravity can finish a write and the two tiny
contact loads can still give a repeatable low resistance. A valid reading
alone does not establish mechanical seating.
