# Cam switch — electrical design and contact protection

> **Design history · September 2026.** This note records an earlier stage of the project. Use the [V6.1 build record](../v6.1.md) for the current geometry and test sequence.


Lever microswitch on a cam disc, Geneva input shaft. Passive dry contact between
`CAM_FEED` and `CAM_RETURN` on J3, no connection to any supply.

Figures taken from `MOTOR_CTRL_corrected_design.md`: HFD3/5 coil 178 Ω, 28 mA at
5 V, must-operate 3.75 V; `+5V_PROT` 4.75 V worst case after the PTC; D3/D5
1N5819 Schottky; HFD3/5 release with flyback 1–10 ms.

---

## 1. The path through the contact

```
+5V_PROT -> K3.P2 (COM->NO) -> CAM_FEED -> [cable] -> cam contact -> [cable]
         -> CAM_RETURN -> K1.P1 COM->NO -> RUN_HOLD_SRC -> D3 -> RUN_DRV -> K1 coil -> GND
                       -> K2.P1 COM->NO -> DIR_HOLD_SRC -> D5 -> DIR_DRV -> K2 coil -> GND
```

K2's branch is live only in the LEFT state; in RIGHT, K2 is released and its P1
contact is open, so only K1's coil current flows.

## 2. Current and voltage budget

| Element | Drop |
|---|---|
| K3.P2 contact | 0.02 V |
| Cable, 2 m of 24 AWG, both legs | 0.01 V |
| Cam contact, gold-plated | 0.01 V |
| K1.P1 contact | 0.02 V |
| D3 1N5819 at 25 mA | 0.32 V |
| **Total** | **0.38 V** |

Coil sees **4.37 V** — against a 3.75 V must-operate that is **+16.5%**, and the
seal only has to *hold* an already-operated relay, which needs far less. Ample.

**Contact current: 24.6 mA in RIGHT, 49.1 mA in LEFT.**

## 3. Contact rating, and the real risk

Rating is a non-issue: any subminiature lever microswitch is good for 5 A at
250 VAC, so 49 mA at 4.4 V DC is four orders of magnitude inside its envelope.

**The real risk is the opposite — too little current.** Bare silver contacts rely
on the load to burn through the oxide and sulphide film that forms on them. Below
roughly 100 mA at 5 V they enter the region where that no longer happens
reliably, and contact resistance creeps up over months. At 24.6 mA in RIGHT the
design sits well inside that region.

Two ways out:

- **Specify gold-plated or bifurcated crossbar contacts**, rated for low-level
  switching (typically ≥1 mA at 5 VDC). Preferred: no extra parts, no extra
  dissipation.
- **Add a wetting resistor** from `CAM_RETURN` to GND, if you would rather use a
  standard silver switch:

| Resistor | Extra current | Dissipation | Contact current RIGHT / LEFT |
|---|---|---|---|
| 100 Ω | 43.7 mA | 0.19 W | 68 / 93 mA |
| 150 Ω | 29.1 mA | 0.13 W | 54 / 78 mA |

`+5V_PROT` is at 345 mA against F1's 750 mA hold, so either fits. Note the
resistor must go on the `CAM_RETURN` side, downstream of the contact, or it will
not carry current through it.

A failed contact is not dangerous — the seal never establishes, the motor stops
early and the tape under-advances — but it is a fault that appears gradually and
intermittently, which is the worst kind to chase.

## 4. Which contact to wire, and why it matters

The requirement reads "normally closed, opens at home", but that describes the
*function*, not the switch terminal.

**Wire the NO contact**, with the lever riding the disc's outer diameter and
dropping into a **notch** at home:

| Shaft | Lever | Microswitch | Seal |
|---|---|---|---|
| Running | depressed by the OD | actuated, NO closed | live |
| At home | drops into the notch | released, NO open | broken |

This arrangement is **fail-safe**. If the follower breaks, the lever comes off the
disc, or the switch loses its actuator, the lever goes to its free position, NO
opens, the seal breaks and the motor stops. The inverse arrangement — lever
normally free, lifted by a lobe at home, using NC — fails the other way: any
follower failure leaves the contact made and the motor runs continuously.

## 5. Does the contact break inductive current?

**No, and this is by construction rather than luck.**

D6 sits directly across K1's coil (cathode at `RUN_DRV`, anode at GND), D7 likewise
across K2's. That loop — coil and diode — is closed regardless of the state of
anything upstream. When the cam opens, each coil's current commutates into its own
diode within nanoseconds, and the contact interrupts a purely resistive path.

Stored energy per coil is about **0.42 mJ** (24.6 mA in an estimated 1.4 H coil),
all of it dissipated in the coil resistance and the diode, none at the contact.

The only inductance actually in series with the contact is the cable loop, roughly
2 µH for 2 m of twisted pair. At contact separation that yields on the order of
**1 V** — nothing. **No RC quench is required at the cam contact.**

The place a quench *is* required is the motor break, which is why R2/C5 exist. The
cam contact is a different matter entirely and needs nothing.

## 6. Cam dwell versus relay release

The dwell must be long enough that K1 and K2 have fully released before the cam
re-closes; otherwise the seal re-establishes and the machine free-runs.

    minimum dwell = HFD3/5 release with flyback + margin
                  = 10 ms worst case + margin

Once K1 releases, its own P1 contact opens and breaks the seal independently of
the cam, so the cam only has to stay open long enough to get past that release.

At the assumed 20° of a 1.5 s revolution the dwell is **83 ms against a 10 ms
requirement — 8.3× margin.** This is not a constraint in practice, but it becomes
one if the Geneva turns out much faster than assumed: at 400 ms per revolution
the dwell falls to 22 ms and the margin to 2.2×.

    dwell_ms = (dwell° / 360) × t_rev   must exceed 10 ms

## 7. A constraint that is not yet written down: maximum HEAD pulse

The design specifies a **minimum** HEAD pulse. It also needs a **maximum**, and I
do not find one recorded.

If the HEAD pulse is still asserted when the shaft returns to home, K1 remains fed
through D1/D2 from `HEAD_*_BUF`, the cam opening does nothing, and the machine
advances a second cell.

    t_max ≈ t_operate + t_spinup + t_rev × (1 − dwell° / 720)

| t_rev | Pulse window (20° dwell) | Margin on the recommended 350 ms |
|---|---|---|
| 1500 ms (assumed) | 223 – 1528 ms | 4.4× |
| 800 ms | 184 – 848 ms | 2.4× |
| 400 ms | 162 – 459 ms | 1.3× |

At the assumed revolution time there is plenty of room. If the Geneva turns out to
run at 400 ms the window narrows sharply, and the recommended pulse would need
revising. **This is a requirement on the ROM, alongside the minimum.**

## 8. Bounce

- **At closure** (shaft leaving home): the contact bounces for 1–5 ms. Harmless —
  the HEAD pulse is still holding K1 and K2 at this point by definition, since the
  pulse budget requires it to outlast cam closure.
- **At opening** (shaft arriving home): a snap-action switch bounces here too, but
  a 1–3 ms re-closure cannot re-latch anything, because K1 has not yet released
  (1–10 ms) and the shaft carries on into the 83 ms dwell regardless.

Snap action matters here. A slow-break contact on a slowly-turning shaft would
chatter across the transition; the snap mechanism makes the break independent of
shaft speed.

## 9. Life

One operation per tape cell. At ten cells a minute for a hundred hours of running
that is 60,000 operations, against a typical 10⁷ mechanical and 10⁵–10⁶ electrical
rating — and at 49 mA the electrical life effectively equals the mechanical.
**Life is not a design constraint.**

## 10. Wiring

- Twisted pair from J3 to the switch. The loop carries 25–49 mA at 4.4 V into
  178 Ω coils, so it is low-impedance and hard to upset, but it runs alongside a
  cable switching 2 A.
- Keep it away from the `MOTOR_A`/`MOTOR_B` pair, and cross at right angles where
  they must meet.
- 24 AWG or heavier; the drop is negligible at any sane gauge.

## 11. Failure modes

| Failure | Consequence | Safe? |
|---|---|---|
| Contact resistance rises (oxide) | Seal fails to hold, motor stops early, cell under-advanced | Yes, but silent and intermittent |
| Follower breaks / lever comes off | Lever released, NO opens, motor stops | Yes — this is why the notch arrangement is chosen |
| Cam grub screw slips on the shaft | Home position drifts; cell length wrong | No — needs a keyed or flatted shaft |
| Contact welds closed | Motor runs continuously | Implausible at 49 mA, but nothing else stops it |
| Cable open circuit | Motor stops early | Yes |
| Cable shorted | Seal permanently live once K3 picks up; motor runs continuously | No — see below |

The two runaway modes both come down to the cam loop being stuck closed. Neither
is likely, but neither has a backstop in the present design. Worth deciding
whether that is acceptable for a bench machine, or whether the sequencer should
time out.

## 12. Open items this raises

- **Maximum HEAD pulse width** to be added to the ROM specification (§7).
- **Gold contacts or a wetting resistor** — a decision, not a calculation (§3).
- **Runaway backstop** — accept, or add a timeout somewhere upstream (§11).
- Geneva characterisation still gates §6 and §7; the encoder on H1 now makes both
  measurable directly.
