# Embedded Lesson 22 — High-Side and 3-Phase Gate Drive

Copyright (C) 2026 Diptopal Basu <embeddedfreedom>

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.


**Reference:** IR2110 / IRS2110 datasheet and Infineon lifecycle notice; IRS21844, LM5109B, UCC27714; DRV8305, DRV8323, DRV8353, STSPIN32F0 datasheets; the power MOSFET gate-charge, $Q_{oss}$, $R_{DS(on)}$, SOA, and thermal data; the gate-driver application notes on bootstrap, negative $V_S$ transients, and dead time.

**Why this lesson:** firmware owns the PWM, but the gate driver owns the switch. The driver decides whether the high-side gate can be driven at all, how much dead time appears at the pins, what happens at startup before the bootstrap is charged, and whether a fault is reported or silently ignored. A half-bridge with no dead time is not “a little shoot-through”; it is a short circuit across the bus through two MOSFETs. A half-bridge that commands 100% duty for too long collapses its bootstrap and leaves the high-side gate undefined. The driver is where 3.3 V firmware meets a 24 V or 48 V power stage, and where layout, gate charge, and propagation mismatch become destructive.

---

## 1. Concept

### 1.1 The half-bridge and the floating high side

A half-bridge has a high-side switch from the positive bus to the phase node $V_S$, and a low-side switch from $V_S$ to ground. Exactly one switch should conduct at a time:

```text
            VBUS
              │
        ┌─────┴─────┐
        │   high    │  gate driven between VB and VS
        └─────┬─────┘
              ├──────── phase / VS ──────── load
        ┌─────┴─────┐
        │    low    │  gate driven between VCC and COM
        └─────┬─────┘
              │
             GND
```

The low-side gate is referenced to ground; a ground-referenced driver can drive it directly. The high-side source is the phase node, which swings from 0 V to the bus and can go slightly negative during commutation. Its gate voltage must be 10–15 V **above the phase node**, not above ground. That is why the high-side driver has a floating supply: the bootstrap capacitor $C_{boot}$ between $V_B$ and $V_S$, charged through a bootstrap diode from the low-voltage supply when the low side is on.

### 1.2 The classic teaching circuit — and the 2026 caveat

The **IR2110** (or lead-free IRS2110) is the classic half-bridge driver used in teaching, repair, and many old designs: 500 V offset, 2 A source/sink peak, 10–20 V gate drive, independent HIN and LIN inputs, a shutdown pin, and a bootstrap high-side supply. Treat it as a **legacy teaching part**: Infineon lists the IR2110 family as NRND/EOL, the market contains many clones, and the logic-input thresholds vary by variant. For a new design use a current half-bridge driver such as **IRS21844**, **LM5109B**, or **UCC27714**, and verify lifecycle and input thresholds before committing.

For a compact 3-phase stage the integrated alternatives are:

- **DRV8305** — 4.4–45 V, three half-bridge gate drivers, three current-sense amplifiers, charge pump, SPI, programmable dead time, fault reporting. It is a mature part; verify lifecycle. The **DRV8323** and **DRV8353** families are newer alternatives with similar firmware-visible features.
- **STSPIN32F0** — 8–45 V, Cortex-M0 MCU, three op-amps, comparator, and a 3-phase gate driver in one package. Use it when the motor-control MCU and power stage should be tightly coupled.

The driver's high-side supply scheme matters. A bootstrap can sustain normal PWM because the low side refreshes $C_{boot}$ every period. A **charge pump** can sustain 100% duty. Do not confuse the two when reading a datasheet.

### 1.3 What the driver does between the PWM pin and the gate

A gate driver is not an ideal buffer. Its important contracts are:

- **Propagation delay and mismatch:** IR2110 $t_{ON}/t_{OFF}=120/94$ ns, a 26 ns mismatch. That mismatch is not the dead time; it adds to the MOSFET turn-off time and the gate resistor's delay.
- **UVLO:** under-voltage lockout holds the outputs off below about 8.5 V on $V_{CC}$. The high-side UVLO monitors $V_{BS}=V_B-V_S$.
- **Input thresholds and polarity:** some drivers accept 3.3 V logic, some need 5 V; some are active-high, some active-low, and some have interlock/shoot-through protection. Read the truth table, not the pin name.
- **Fault reporting:** the IR2110 has no fault pin; overcurrent appears only at the phase node and supply current. The DRV8305 reports UVLO, overcurrent, overtemperature, and gate-drive faults over SPI or a fault pin. Clearing a latched fault requires a deliberate sequence after the cause is removed.
- **Bootstrap refresh:** high-side gate charge and quiescent current come from $C_{boot}$ only while the high side is on. At startup $C_{boot}$ is uncharged; start with the low side on for a few hundred microseconds or use a driver with a charge pump.

### 1.4 Dead time and shoot-through

Dead time is the gap between one switch turning off and the other turning on. It must cover:

1. driver propagation mismatch,
2. the MOSFET's turn-off delay and fall time,
3. gate-resistor and gate-drive strength effects,
4. temperature and supply variation,
5. margin.

If both switches conduct together, the bus is shorted through the two MOSFETs, the 20 nH-class busloop inductance, and the bus capacitor. The current rises at $V_{bus}/L_{loop}$ limited by the switch resistance; the energy is dissipated in the switches, not delivered to the load. Even 100 ns of overlap at 24 V can create tens of amps. A dead time of 150–300 ns is typical for a small 20 kHz bridge; 300 ns is a safe teaching value and leaves enough room for the body diode to take the load current during commutation.

### 1.5 Dead-time voltage loss

During dead time the load current freewheels through one body diode, so the phase node is clamped near a rail rather than floating. The average phase voltage loses roughly one dead-time slice per switching period:

$$\Delta V\approx V_{bus}\frac{t_{dt}}{T}.$$

At 24 V, 20 kHz ($T=50\,\mu$s), and 300 ns:

$$\Delta V=24\frac{300\times10^{-9}}{50\times10^{-6}}=0.144\ \text{V}.$$

The absolute loss is nearly independent of duty, so the **relative** error is worst at low duty. At 5% duty the ideal phase voltage is 1.2 V; 0.144 V is 12%. At 50% duty it is 1.2%. A motor driven at low modulation needs dead-time compensation or a current observer; near zero current the sign of the error is noisy and the phase current waveform develops a flat spot.

### 1.6 Bootstrap capacitor and maximum on-time

The high-side gate charge $Q_g$ and the driver's high-side quiescent current $I_q$ must come from $C_{boot}$. For a refresh every switching period:

$$C_{boot}=\frac{Q_g+I_q/f_{sw}}{\Delta V_{boot}}.$$

With $Q_g=20$ nC, $I_q=100\,\mu$A, $f_{sw}=20$ kHz, and allowed droop $\Delta V=1$ V:

$$C_{boot}=\frac{20\text{ nC}+100\,\mu\text{A}/20\text{ kHz}}{1\text{ V}}
=\frac{20+5\text{ nC}}{1\text{ V}}=25\text{ nF}.$$

Choose 100 nF for margin and capacitor tolerance. With no low-side refresh (100% duty), the quiescent current alone droops the capacitor at

$$\frac{dV}{dt}=\frac{I_q}{C_{boot}}=\frac{100\,\mu\text{A}}{100\text{ nF}}=1\ \text{V/ms}.$$

With a 10 V initial bootstrap supply and a 1 V allowed droop, the maximum on-time is about 1 ms (20 switching periods at 20 kHz). If firmware commands 100% duty longer than that, the high-side gate drive becomes invalid. Use a charge pump, a separate isolated high-side supply, or clamp the maximum duty to 95–98% and refresh every period.

### 1.7 Gate-drive power and peak current

The gate charge is delivered every cycle:

$$P_g=Q_gV_{gs}f_{sw}.$$

With 20 nC, 10 V, and 20 kHz, $P_g=4$ mW per FET; six FETs consume 24 mW. The number is small compared with switching loss, but the peak current during the edge is not: $I_{pk}\approx V_{gs}/R_g$ if the driver is strong enough. A 10 Ω gate resistor gives about 1 A peak from a 10 V gate step; the driver's 2 A rating is a ceiling, not the normal current.

### 1.8 The 3-phase extension

Three half-bridges share the bus and drive phases A, B, and C 120° apart. Each high-side driver needs its own bootstrap capacitor and diode; each low-side gate is ground-referenced. The bus capacitor supplies the switching current loop; the gate loop and power loop share the common-source inductance unless a Kelvin source or separate source return is used.

Firmware-visible constraints on a 3-phase bridge:

- **Center-aligned PWM** gives a well-defined sampling instant at the counter valley for low-side shunt current sensing.
- **Dead time** is inserted by the PWM peripheral or the integrated driver; verify it at the pins, not only in the register.
- **Bootstrap refresh** requires each low-side switch to turn on for some minimum time every period. At very high modulation one or more low-side windows disappear; the bootstrap droops and the high-side gate fails.
- **Phase-node negative transients** from diode reverse recovery and layout inductance can pull $V_S$ below ground. Check the driver's negative-$V_S$ rating and add a clamp or a negative-transient-rated driver if needed.
- **Miller capacitance** turns a FET on during a fast drain rise if the gate impedance is too high; use a gate-source pull-down and a driver with low output impedance.
- **Floating inputs at startup** can produce undefined outputs before the MCU boots; add pull-downs or hold the driver in shutdown until the PWM pins are configured.

---

## 2. Hand derivation

### 2.1 Dead-time voltage loss and low-duty error

General:

$$\Delta V=V_{bus}\frac{t_{dt}}{T}=V_{bus}t_{dt}f_{sw}.$$

For $V_{bus}=48$ V, $f_{sw}=20$ kHz, $t_{dt}=500$ ns:

$$\Delta V=48(500\times10^{-9})(20\times10^3)=0.48\ \text{V}.$$

At 5% duty, ideal phase voltage is $0.05(48)=2.4$ V; the loss is $0.48/2.4=20\%$. At 50% duty, ideal is 24 V; the loss is 2%. The same absolute loss is negligible at high duty and severe at low duty.

The bench in Lesson 24 confirms the mechanism with a 1 mΩ low-side shunt: at $D=0.95$ the phase average is 22.641 V instead of 22.8 V; at $D=0.10$ it is 2.252 V instead of 2.4 V, a loss of about 0.15 V for 300 ns at 20 kHz.

### 2.2 Bootstrap design

For $Q_g=60$ nC, $I_q=200\,\mu$A, $f_{sw}=10$ kHz, $\Delta V_{boot}=0.8$ V:

$$Q_{cycle}=60\text{ nC}+\frac{200\,\mu\text{A}}{10\text{ kHz}}
=60\text{ nC}+20\text{ nC}=80\text{ nC},$$

$$C_{boot}=\frac{80\text{ nC}}{0.8\text{ V}}=100\text{ nF}.$$

With 100 nF and no refresh, $t_{max}=C_{boot}\Delta V/I_q=100\,\text{nF}\times0.8\,\text{V}/200\,\mu\text{A}=0.4$ ms. That is only four periods at 10 kHz: the high-side cannot stay on continuously for even half a millisecond without a charge pump. At 20 kHz the same 100 nF stores 100 nF × 0.8 V = 80 nC; each cycle removes 30 nC (60 nC gate + 10 nC quiescent), so the refresh must be robust and the bootstrap diode must recover quickly.

The bench uses 100 nF, 100 µA quiescent, and one 20 nC gate pulse at 100 µs. The initial voltage is 10 V. Before the pulse, 100 µs of quiescent current removes $Q=100\,\mu\text{A}\times100\,\mu\text{s}=10$ nC, so the 100 nF capacitor droops by 0.1 V to 9.90 V. The 20 nC gate pulse removes another 0.2 V, reaching 9.697 V. At 1.2 ms the total removed charge is $20\text{ nC}+100\,\mu\text{A}\times1.2\text{ ms}=140$ nC, giving 1.4 V droop and 8.598 V. The simulation gives exactly 8.598 V.

### 2.3 Gate-drive power

Six FETs with $Q_g=40$ nC, $V_{gs}=12$ V, $f_{sw}=16$ kHz:

$$P_{total}=6Q_gV_{gs}f_{sw}
=6(40\times10^{-9})(12)(16\times10^3)
=46.1\ \text{mW}.$$

The gate resistor dissipates part of this during turn-on/turn-off; the driver's internal output stage dissipates the rest. Check the driver's package thermal resistance if the switching frequency is much higher, and remember that the peak gate current sets the driver's required source/sink rating.

### 2.4 Propagation mismatch and minimum dead time

The IR2110's $t_{ON}=120$ ns and $t_{OFF}=94$ ns have a 26 ns mismatch. If the MOSFET turns off in 50 ns and we want 50 ns margin:

$$t_{dt,min}=|t_{ON}-t_{OFF}|+t_{off,FET}+t_{margin}
=26+50+50=126\ \text{ns}.$$

Choose 150–200 ns for a small bridge, then verify at the pins over temperature and supply. The 300 ns used in the benches is deliberately conservative for a 20 kHz bridge with 100 ns gate edges.

### 2.5 Bus-loop inductance and shoot-through

If both switches are on with a total loop resistance $R_{loop}$ and bus-loop inductance $L_{loop}$, the short-circuit current during an overlap $t_{ov}$ rises approximately as

$$i(t)\approx\frac{V_{bus}}{R_{loop}}\left(1-e^{-tR_{loop}/L_{loop}}\right).$$

For a very small overlap, $i\approx V_{bus}t_{ov}/L_{loop}$. With 24 V and 100 ns, even 20 nH gives an ideal ramp of 120 A if resistance is negligible; in the bench the 0.01 Ω switches and 20 nH loop ring to 26.5 A on the first edge and 73.7 A on later edges as the bus capacitor and parasitic resonance evolve. The exact peak is model-dependent; the lesson is that the energy is large and the switch SOA is quickly exceeded. With 300 ns dead time, the first-edge peak is 0.594 A and the later LC ringing peak is 1.46 A—no shoot-through.

---

## 3. Worked numerical example

**Example 22.1 — 24 V, 20 kHz half-bridge with a bootstrap high-side driver.** The bus is 24 V, the load is 1 mH in series with 5 Ω, the switching frequency is 20 kHz, and the gate edges are 100 ns. The high-side FET has $Q_g=20$ nC; the driver's high-side quiescent current is 100 µA.

1. **Dead-time loss:** 300 ns at 24 V and 20 kHz gives $\Delta V=24(300\text{ ns}/50\,\mu\text{s})=0.144$ V. At 5% duty, ideal phase voltage is 1.2 V; loss is 12%. At 50% duty the ideal phase average is 12 V; a 300 ns loss is 1.2%. The simulation's 300 ns dead-time deck gives a phase average of 11.92 V at 50% duty; the diode clamps one of the two dead-time intervals to a rail, so the effective loss is roughly one dead-time slice per period.
2. **Bootstrap capacitor:** for 20 kHz, $Q_{boot}=20\text{ nC}+100\,\mu\text{A}/20\text{ kHz}=25\text{ nC}$. With 1 V droop, 25 nF minimum; choose 100 nF. With 100 nF, the quiescent-only maximum on-time is 1 ms for a 1 V droop. The bench shows 10 V dropping to 8.598 V after 1.2 ms of quiescent current plus one 20 nC gate pulse: exactly 1.4 V of droop.
3. **Gate-drive power:** $20\text{ nC}\times10\text{ V}\times20\text{ kHz}=4$ mW per FET; six FETs 24 mW. Peak gate current with a 10 Ω gate resistor is about 1 A.
4. **Dead time for the real driver:** IR2110 mismatch 26 ns + FET turn-off 50 ns + margin 50 ns = 126 ns; choose 200 ns or more. The bench's 300 ns is safe; its no-dead-time case peaks at 26.48 A on the first edge and 73.72 A later, versus 0.594 A first edge and 1.463 A later with 300 ns.
5. **100% duty check:** if firmware commands 100% duty, the bootstrap droops at 1 V/ms with 100 nF and 100 µA. After 1 ms the gate drive is at the edge of the 10 V UVLO/headroom budget; clamp maximum duty to 95–98% or use a charge pump.

---

## 4. Circuit

### 4.1 Bootstrap capacitor droop bench

**Netlist (`../embedded_sim/lesson22_bootstrap.cir`):**

```ngspice
* Lesson 22: bootstrap capacitor droop, 100 nF, 100 uA quiescent + 20 nC gate charge
Cboot vb 0 100n ic=10
Iq vb 0 DC 100u
Ig vb 0 PULSE(0 0.2 100u 1n 1n 100n 2m)
.control
tran 10n 1.2m uic
setplot tran1
wrdata lesson22_bootstrap.txt v(vb)
.endc
.end
```

![Schematic — Lesson 22: bootstrap capacitor droop, 100 nF, 100 uA quiescent + 20 nC gate charge](../figures/lesson-22-bootstrap-capacitor-droop-100-nf-100-ua-quiescent-.png)

![Waveform — Lesson 22: bootstrap capacitor droop, 100 nF, 100 uA quiescent + 20 nC gate charge](../graphs/lesson22_bootstrap.png)

The 100 nF capacitor starts at 10 V because of `ic=10`. The 100 µA current sink is the driver's quiescent current; the 0.2 A, 100 ns current pulse at 100 µs removes 20 nC. The bench uses a single pulse, not a 20 kHz gate-charge train, so the 1.2 ms result includes 1.2 V of quiescent droop plus 0.2 V of gate-charge droop. `wrdata` with one vector writes `time, v(vb)`.

### 4.2 Shoot-through bench with no dead time

**Netlist (`../embedded_sim/lesson22_deadtime.cir`):**

```ngspice
* Lesson 22: half-bridge, no dead time, 100 ns gate edges
* 24 V bus, 1 mH / 5 ohm load, 20 kHz, 20 nH bus inductance
Vbus src 0 DC 24
Vsense src bus 0
Lbus bus swbus 20n
Cbus swbus 0 100u
S1 swbus phase g1 0 SW
S2 phase 0 g2 0 SW
D1 0 phase DF
D2 phase swbus DF
Lload phase load 1m
Rload load 0 5
Vg1 g1 0 PULSE(0 10 0 100n 100n 24.9u 50u)
Vg2 g2 0 PULSE(0 10 25u 100n 100n 24.9u 50u)
.model SW SW(Ron=0.01 Roff=1Meg Vt=2.5 Vh=0)
.model DF D(Is=1e-9 N=0.5 Rs=0.01)
.control
tran 5n 100u
setplot tran1
wrdata lesson22_deadtime.txt v(phase) i(Vsense) v(g1) v(g2)
.endc
.end
```

![Schematic — Lesson 22: half-bridge, no dead time, 100 ns gate edges](../figures/lesson-22-half-bridge-no-dead-time-100-ns-gate-edges.png)

![Waveform — Lesson 22: half-bridge, no dead time, 100 ns gate edges](../graphs/lesson22_deadtime.png)

The two gate sources overlap during the 100 ns transitions. The 0 V source `Vsense` measures bus current; `wrdata` with four vectors writes `time, v(phase), time, i(Vsense), time, v(g1), time, v(g2)`, so current is column 3 (0-based) or column 4 (1-based). The first-edge peak in the current data is 26.48 A; later edges reach 73.72 A as the 20 nH bus inductance rings with the 100 µF bus capacitor and the 0.01 Ω switches. Earlier notes quoted 10.8 A and 67.6 A from sampled points; the mechanism and the conclusion are the same, but the full sampled waveform peaks are 26.48 A and 73.72 A.

### 4.3 Half-bridge with 300 ns dead time

**Netlist (`../embedded_sim/lesson22_deadtime_300n.cir`):**

```ngspice
* Lesson 22: half-bridge, 300 ns dead time, 100 ns gate edges
* 24 V bus, 1 mH / 5 ohm load, 20 kHz, 20 nH bus inductance
Vbus src 0 DC 24
Vsense src bus 0
Lbus bus swbus 20n
Cbus swbus 0 100u
S1 swbus phase g1 0 SW
S2 phase 0 g2 0 SW
D1 0 phase DF
D2 phase swbus DF
Lload phase load 1m
Rload load 0 5
Vg1 g1 0 PULSE(0 10 300n 100n 100n 24.7u 50u)
Vg2 g2 0 PULSE(0 10 25.3u 100n 100n 24.4u 50u)
.model SW SW(Ron=0.01 Roff=1Meg Vt=2.5 Vh=0)
.model DF D(Is=1e-9 N=0.5 Rs=0.01)
.control
tran 5n 100u
setplot tran1
wrdata lesson22_deadtime_300n.txt v(phase) i(Vsense) v(g1) v(g2)
.endc
.end
```

![Schematic — Lesson 22: half-bridge, 300 ns dead time, 100 ns gate edges](../figures/lesson-22-half-bridge-300-ns-dead-time-100-ns-gate-edges.png)

![Waveform — Lesson 22: half-bridge, 300 ns dead time, 100 ns gate edges](../graphs/lesson22_deadtime_300n.png)

The high-side gate turns off at 25.0 µs; the low-side gate starts at 25.3 µs. The next low-side turn-off is at about 49.7 µs and the high-side starts at 50.3 µs, so both commutations have at least 300 ns of gap. The first-edge bus peak is 0.594 A; later LC ringing reaches 1.463 A, an order of magnitude below the no-dead-time case. The phase average is 11.92 V versus the ideal 12.00 V for 50% duty; the body diodes clamp the phase during dead time, so the average loss is less than the simple two-slice estimate.

### 4.4 3-phase gate-drive block

```text
                 VBUS ── Cbus ── GND
                  │       │       │
          ┌───────┴───────┴───────┴───────┐
          │  3 half-bridges (A, B, C)      │
          │  each: HS FET, LS FET,         │
          │  bootstrap diode + Cboot,      │
          │  gate resistors, VS clamp      │
          └───────┬───────────────┬────────┘
                  │               │
            phase A/B/C      low-side shunt(s)
                  │               │
              motor phases   current-sense
                  │               │
              DRV8305 / DRV8323 / 3× half-bridge driver
                  │
            MCU PWM + SPI/fault
```

- Each phase needs its own bootstrap capacitor and diode; do not share a bootstrap capacitor between phases.
- Place the bootstrap diode and capacitor close to the driver's $V_B/V_S$ pins; the bootstrap loop is a high-$di/dt$ gate loop.
- Tie the driver's COM to the low-side source/Kelvin connection; the power-stage source current must not share the gate return path.
- Verify the high-side gate-to-source voltage at the FET pins, not at the driver output, and check it near the end of the high-side on-time.
- For 100% duty, choose a charge-pump driver or add an isolated high-side supply; do not rely on the bootstrap.

### 4.5 Bring-up points

1. With the bus off, check gate-to-source resistance and gate resistor values; a missing gate resistor or shorted gate is a common assembly fault.
2. Power the driver with the bus off; measure VCC, VDD, and $V_{BS}$; confirm UVLO releases.
3. Apply low-duty PWM into a resistive load; measure high-side and low-side gates at the FET pins.
4. Measure dead time at the phase node and compare with the register/datasheet.
5. Increase bus voltage slowly; check phase-node overshoot and negative transient at $V_S$.
6. Load the bridge; check the bootstrap voltage at the end of the high-side on-time and at maximum duty.
7. Test 0%, 5%, 50%, 95%, and 100% duty; at 100% confirm the bootstrap/charge-pump behavior.
8. Inject an overcurrent or shorted load; verify the driver fault output and firmware shutdown path.
9. Thermal-check the driver, gate resistors, bootstrap diode, and FETs at rated load and maximum ambient.
10. Inspect layout: gate loop, power loop, common-source inductance, and Kelvin returns.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson22_bootstrap.cir
ngspice -b lesson22_deadtime.cir
ngspice -b lesson22_deadtime_300n.cir
```

Extract bootstrap droop:

```python
import numpy as np
d = np.loadtxt("lesson22_bootstrap.txt")
t, v = d[:, 0], d[:, 1]
for tt in (0, 100e-6, 1e-3, 1.2e-3):
    j = np.argmin(abs(t - tt))
    print(f"{tt*1e6:7.1f} us  vb={v[j]:.4f} V")
print("minimum after pulse", v[(t > 99e-6) & (t < 101e-6)].min())
```

Extract shoot-through peaks and check the dead-time gap:

```python
import numpy as np
for fn in ("lesson22_deadtime.txt", "lesson22_deadtime_300n.txt"):
    d = np.loadtxt(fn)
    t, phase, ib, g1, g2 = d[:, 0], d[:, 1], d[:, 3], d[:, 5], d[:, 7]
    print(fn, "all-signed min/max", ib.min(), ib.max())
    for a, b in ((0, 26e-6), (26e-6, 51e-6), (51e-6, 100e-6)):
        m = (t >= a) & (t <= b)
        print(f"  {a*1e6:4.0f}-{b*1e6:4.0f} us min/max {ib[m].min():.3f} / {ib[m].max():.3f} A")
    print("  phase average 50-100 us",
          np.trapz(phase[(t >= 50e-6) & (t < 100e-6)],
                   t[(t >= 50e-6) & (t < 100e-6)]) /
          (t[(t >= 50e-6) & (t < 100e-6)][-1] - t[(t >= 50e-6) & (t < 100e-6)][0]))
```

The `wrdata` key for the dead-time decks is the same as in the text: `v(g1)` is column 5 and `v(g2)` is column 7 (0-based). The current sign is negative when the bus source is being charged by the inductive load during freewheel; use `min()`/`max()` or absolute peak depending on the question.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Dead-time loss, 24 V, 20 kHz, 300 ns | 0.144 V | 0.08 V in 50% duty half-bridge; 0.15 V in L24 shunt benches | — | Diode clamps one dead-time interval; load current direction matters |
| Bootstrap capacitor, 20 nC, 100 µA, 20 kHz, 1 V | 25 nF min; choose 100 nF | 100 nF used | — | 4× margin covers tolerance and gate charge |
| Bootstrap at 100 µs (quiescent only) | 9.90 V | 9.90 V | <0.1% | $I_q t/C$ |
| Bootstrap after 20 nC pulse | 9.70 V | 9.697 V | <0.1% | $Q/C$ |
| Bootstrap at 1.2 ms | 8.60 V | 8.598 V | <0.1% | 1.4 V total droop |
| Maximum no-refresh on-time, 100 nF, 1 V | 1.0 ms | — | — | $C\Delta V/I_q$ |
| Gate-drive power, 6 FETs, 40 nC, 12 V, 16 kHz | 46.1 mW | — | — | $6Q_gV_{gs}f$ |
| No dead time, first-edge peak | — | 26.48 A | — | Shoot-through through 20 nH loop |
| No dead time, later peak | — | 73.72 A | — | Improbable ideal switches; mechanism only |
| 300 ns dead time, first-edge peak | — | 0.594 A | — | Load current, no shoot-through |
| 300 ns dead time, later LC peak | — | 1.463 A | — | Bus/load resonance, not short circuit |
| Phase average, 300 ns, 50% duty | 12.00 V ideal | 11.92 V | 0.7% | Dead time plus diode drops |
| Minimum dead time from IR2110 mismatch | 126 ns | 300 ns used | — | 200 ns after margin; 300 ns conservative |

The dead-time bench is intentionally ideal: 0.01 Ω switches and 20 nH bus inductance produce a spectacular but model-dependent spike. A real bridge has more loop inductance, gate resistance, and diode behavior; the peak will differ, but the conclusion—no overlap allowed—does not.

---

## 7. Numericals to solve

1. **Dead-time loss.** A 48 V bridge runs at 20 kHz with 500 ns dead time. What is the average voltage loss? What is the relative error at 5% duty?
2. **Bootstrap sizing.** A high-side FET has $Q_g=60$ nC, the driver's quiescent current is 200 µA, the switching frequency is 10 kHz, and the allowed bootstrap droop is 0.8 V. What bootstrap capacitor is needed? What is the maximum on-time without refresh?
3. **Gate-drive power.** Six FETs with $Q_g=40$ nC are driven at 12 V and 16 kHz. What is the total gate-drive power?
4. **Dead time from mismatch.** An IR2110 has 120 ns turn-on and 94 ns turn-off; the FET turns off in 50 ns. What is the minimum dead time with 50 ns margin?
5. **PWM ripple.** A 24 V, 1 mH, 5 Ω brushed motor is driven at 20 kHz, 50% duty. Estimate the current ripple at 20 kHz and at 10 kHz. State which motor voltage approximation you use.
6. **Bootstrap droop.** A 220 nF bootstrap capacitor supplies 30 nC gate charge plus 150 µA quiescent current at 25 kHz. What is the droop per period? How many periods before 10 V falls to 8.5 V if the low side never refreshes?
7. **Shoot-through.** A 48 V bus has a 15 nH loop and a 0.02 Ω total switch resistance. What is the initial $di/dt$? What current flows after 100 ns if resistance is neglected? Why is the real peak lower?
8. **Layout.** A gate loop has 30 nH common-source inductance and a 2 A/100 ns gate current edge. What is the induced source voltage? What does it do to the gate-to-source drive?

**Selected checks:**

- (1) $\Delta V=48(500\text{ ns}/50\,\mu\text{s})=0.48$ V; at 5% duty the ideal is 2.4 V, so the error is 20%.
- (2) $C_{boot}=(60\text{ nC}+200\,\mu\text{A}/10\text{ kHz})/0.8=(60+20)\text{ nC}/0.8=100$ nF; $t_{max}=100\text{ nF}\times0.8/200\,\mu\text{A}=0.4$ ms.
- (3) $P=6(40\text{ nC})(12)(16\text{ kHz})=46.1$ mW.
- (4) 26 ns mismatch + 50 ns FET turn-off + 50 ns margin = 126 ns; choose 150–200 ns.
- (5) With the correct continuous-conduction approximation $\Delta I\approx V_M D(1-D)/(Lf)$, at 20 kHz and D=0.5: $24(0.5)(0.5)/(1\text{ mH}\times20\text{ kHz})=0.30$ A. At 10 kHz it doubles to 0.60 A. The often-quoted $V_MD/(Lf)=0.60$ A at 20 kHz ignores the off-time/back-EMF term and overestimates by $1/(1-D)=2$ at D=0.5.
- (6) $Q_{cycle}=30\text{ nC}+150\,\mu\text{A}/25\text{ kHz}=30+6=36$ nC; $\Delta V=36\text{ nC}/220\text{ nF}=0.164$ V per period; 1.5 V/0.164 V ≈ 9.2 periods (about 0.37 ms) before 8.5 V.
- (7) $di/dt=48/15\text{ nH}=3.2$ A/ns, 320 A after 100 ns ideally; resistance $R/L=0.02/15\text{ nH}=1.33\times10^6$ s$^{-1}$, so the real rise is limited and the switch leaves saturation/limited by loop resistance; the bench peak is model-dependent and much lower.
- (8) $V=L\,di/dt=30\text{ nH}\times(2\text{ A}/100\text{ ns})=0.6$ V; this induced source voltage subtracts from the gate-to-source drive, slows turn-on, and can cause ringing/oscillation if the gate return is shared with the power source.

---

## Errata and traps

- **No dead time is not “just a little shoot-through.”** The 24 V bench peaks at 26.48 A on the first edge and 73.72 A later with ideal 0.01 Ω switches and 20 nH; the energy goes into the switches. A real bridge's peak differs but the failure mode is the same.
- **The bootstrap cannot do 100% duty.** High-side gate charge and quiescent current discharge $C_{boot}$; it is refreshed only when the low side conducts. Clamp duty or use a charge pump/isolated supply.
- **A negative phase-node transient can pull $V_S$ below ground.** This can forward-bias the bootstrap diode, inject current into the driver, or latch it. Check the driver's negative-$V_S$ rating and add a clamp if needed.
- **The IR2110 is a teaching part, not a 2026 production choice.** It is NRND/EOL, clones are common, and 3.3 V input compatibility varies. Use a current driver for a new design.
- **The driver's propagation mismatch is not the dead time.** Add FET turn-off, gate-resistor delay, temperature/supply variation, and margin. A 26 ns mismatch with a 50 ns FET needs at least 126 ns by the worked example.
- **Dead time too large at low duty.** The voltage loss is fixed, so relative error grows as duty drops: 300 ns at 20 kHz is 12% at 5% duty. Compensate or accept the distortion near zero current.
- **Miller capacitance and common-source inductance turn FETs on/slow them down.** Use a gate-source pull-down, a low-impedance gate return, and a Kelvin source where available.
- **Floating inputs at startup.** If the driver inputs float before the MCU boots, the outputs may be undefined. Add pull-downs or hold the driver in shutdown until PWM is configured.
- **The 3-phase bootstrap is per phase.** Each high-side driver needs its own capacitor and diode; sharing one bootstrap capacitor between phases couples the phases and can collapse the supply.
- **The dead-time bench is ideal.** Its 20 nH bus and 0.01 Ω switches exaggerate the current; use it to understand the mechanism, not to predict the peak in a real layout.
- **Earlier reference values sampled differently.** The 10.8 A/67.6 A quoted in the reference note came from sampled points; the full current data here gives 26.48 A and 73.72 A. Check the sampling window before comparing spike numbers.

---

**Next:** Lesson 23 moves from the half-bridge to the full H-bridge: brushed DC motor drive, PWM ripple, stall current, current limit, and the difference between coast and brake.
