# Embedded Lesson 3 — The PCB Is a Circuit: Copper, Return Paths, and Ground Bounce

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


**Reference:** IPC-2221/IPC-2152 current-capacity charts; Horowitz & Hill, *The Art of Electronics*, the wiring/grounding sections; any good PCB stackup application note.

**Why this lesson:** a schematic shows ground as a single symbol. The PCB does not have a single ground. Copper has resistance, every current loop has inductance, and a fast current in a shared return path creates a voltage that other circuits see as a false signal. This is the lesson that turns “ground” from a symbol into a geometry.

---

## 1. Concept

A PCB trace is a resistor, an inductor, and a capacitor distributed along its length. At DC, resistance dominates; at AC, inductance dominates; between nearby conductors, capacitance couples noise. The return current for every signal must flow back to its source. At DC it takes the path of least resistance. At AC it takes the path of least **inductance**, which usually means the path directly under the signal trace on the adjacent reference plane.

When the return path is interrupted—by a slot, a plane split, a connector, or a via—the current detours. The detour increases loop area and inductance. A changing current in that inductance produces a voltage:

$V=L\frac{di}{dt}.$

That voltage appears between two points that the schematic calls “ground.” A logic input referenced to the local ground sees a shifted threshold; an ADC sees an offset; a gate driver sees a false turn-on. This is **ground bounce** (or **ground shift**).

The same math applies to power delivery. A decoupling capacitor is only as good as its loop: capacitor → via → plane → IC pin → return via → capacitor. The loop inductance, not the capacitor's nameplate, sets the high-frequency impedance.

---

## 2. Hand derivation

### 2.1 Trace resistance

$R=\rho\frac{l}{A}=\rho\frac{l}{wt},$

where $\rho$ is the conductor resistivity, $l$ the length, $w$ the width, and $t$ the thickness. For copper at 20 °C, $\rho\approx1.72\times10^{-8}\,\Omega\cdot\text{m}$.

It is convenient to use **sheet resistance**:

$R_{sheet}=\frac{\rho}{t}.$

For 1 oz copper, $t=35\,\mu\text{m}$:

$R_{sheet}=\frac{1.72\times10^{-8}}{35\times10^{-6}} =4.91\times10^{-4}\,\Omega/\text{square} \approx0.49\,\text{m}\Omega/\text{square}.$

A trace of length $l$ and width $w$ has $l/w$ squares, so

$R=R_{sheet}\frac{l}{w}.$

This is why a wide, short trace is much better than a narrow, long one: the number of squares is what matters.

### 2.2 Current capacity

Current capacity is a thermal problem, not just a resistance problem. The IPC-2221 approximation for external traces is

$I=k\,\Delta T^{0.44}A^{0.725},$

with $I$ in A, $A$ in mil², $\Delta T$ in °C, and $k\approx0.048$ for external layers (0.024 for internal). This is a starting point. IPC-2152 and the fab's charts are better for production, especially for planes, vias, and high altitude.

The voltage drop and power are

$V_{drop}=IR,\qquad P=I^2R.$

Both matter. A trace can be thermally acceptable but still drop too much voltage for a sensor or a gate driver. A trace can be electrically acceptable but too hot inside a sealed enclosure.

### 2.3 Thermal rise

For a first estimate:

$\Delta T\approx\frac{P}{hA_{surface}},$

where $h$ is an effective heat-transfer coefficient and $A_{surface}$ is the copper area exposed to air and board. This is crude; the IPC charts already fold in the geometry. Use the chart for the trace, then check the connector, via, and solder joint, which are often the real bottlenecks.

### 2.4 Loop inductance and ground bounce

A current loop has inductance. For a rough PCB estimate, a trace over a plane contributes on the order of 0.3–1 nH per mm, depending on width, dielectric height, and return proximity. A via is roughly 0.5–1 nH. A connector can be several nH.

When the current changes:

$V=L\frac{di}{dt}.$

For a 5 nH return path and a 1 A current ramp in 10 ns:

$V=(5\times10^{-9})\frac{1}{10\times10^{-9}}=0.5\,\text{V}.$

That is a logic-level voltage. The return path is not “ground”; it is a voltage source during the edge.

### 2.5 Return current path

At DC, current distributes according to resistance. At high frequency, it distributes according to inductance, and the path of least inductance is the one with the smallest loop area—typically directly under the signal trace. If the plane under the trace is solid, the return current is spread under the trace. If there is a slot, the current must go around it, increasing the loop area and inductance.

**Design rule:** never route a fast signal across a slot, gap, or split in its reference plane. If you must cross a split, provide a stitching capacitor or a bridge, and understand the return path.

### 2.6 Decoupling loop inductance

A decoupling capacitor's high-frequency impedance is

$Z\approx2\pi fL_{loop},$

above its self-resonance. The loop includes:

- The capacitor's own ESL.
- The via from the capacitor pad to the power plane.
- The spreading inductance in the plane.
- The via from the ground plane to the IC ground pin.
- The package inductance.

A 5 nH loop at 100 MHz is 3.14 Ω; a 0.5 nH loop is 0.314 Ω. The capacitor value is irrelevant once the loop dominates. Place the capacitor close, use via pairs, and put the vias between the pad and the plane—not a long trace to a via.

**Assumptions:** the copper is at a uniform temperature; the current is DC or a known ramp; the return path is a single dominant loop; the plane is continuous. At very high frequency, the plane is a transmission line and the lumped loop model is only an estimate.

---

## 3. Worked numerical example

### 3.1 A 2 A trace

**Given:** 1 oz copper, 50 mil wide, 2 in long.

Convert: $w=50\,\text{mil}=1.27\,\text{mm}$, $l=2\,\text{in}=50.8\,\text{mm}$.

Number of squares:

$\frac{l}{w}=\frac{50.8}{1.27}=40.$

Resistance:

$R=(0.49\,\text{m}\Omega)(40)=19.6\,\text{m}\Omega.$

At 2 A:

$V_{drop}=(2)(0.0196)=39.3\,\text{mV},$

$P=(2)^2(0.0196)=78.6\,\text{mW}.$

That is fine electrically and thermally for a short trace.

At 10 A:

$V_{drop}=(10)(0.0196)=196.6\,\text{mV},$

$P=(10)^2(0.0196)=1.96\,\text{W}.$

Now the trace is a heater. The IPC estimate for a 50 mil, 1 oz external trace at 10 °C rise is about **2.85 A**. For 10 A, the same 10 °C rise needs about **282 mil** at 1 oz, or about **141 mil** at 2 oz, or a plane/busbar. The voltage drop is still 65 mV at 282 mil, so the thermal and electrical designs must both be checked.

### 3.2 Ground bounce

**Given:** a 5 nH return path, a 1 A current step with a 10 ns rise.

$V_{bounce}=L\frac{di}{dt}=(5\times10^{-9})\frac{1}{10\times10^{-9}}=0.500\,\text{V}.$

Simulation with the forced-current bench gives **0.500 V**.

For a 0.5 nH return path:

$V_{bounce}=(0.5\times10^{-9})\frac{1}{10\times10^{-9}}=0.050\,\text{V}.$

Simulation: **0.050 V**.

For a 20 nH return path (a long detour, a connector, or a slot):

$V_{bounce}=(20\times10^{-9})\frac{1}{10\times10^{-9}}=2.00\,\text{V}.$

Simulation: **2.00 V**.

A 0.5 V shift on a 3.3 V logic low is enough to erase the 0.4 V noise margin from Lesson 1. A 2 V shift can turn a low into a high or damage an input. The fix is not a bigger ground symbol; it is a shorter return path.

### 3.3 Decoupling loop

A 100 nF capacitor with a 5 nH loop has a self-resonance at

$f_0=\frac{1}{2\pi\sqrt{(5\times10^{-9})(100\times10^{-9})}}=7.12\,\text{MHz}.$

At 100 MHz, the loop impedance is

$|Z|=2\pi(100\times10^6)(5\times10^{-9})=3.14\,\Omega.$

With a 0.5 nH loop, it is 0.314 Ω. The capacitor did not change; the geometry did.

---

## 4. Circuit

### 4.1 Trace resistance bench

A current source forces 2 A through a 19.66 mΩ trace resistor. The voltage across the resistor is the trace drop.

```
I1 2 A ──→ out ── Rtrace 19.66 mΩ ── GND
```

**Netlist (`../embedded_sim/lesson03_trace.cir`):**

```ngspice
* Lesson 3: 50 mil, 1 oz, 2 in trace at 2 A
I1 0 out DC 2
Rtrace out 0 19.66m

.control
op
print all
.endc
.end
```

![Schematic — Lesson 3: 50 mil, 1 oz, 2 in trace at 2 A](../figures/lesson-3-50-mil-1-oz-2-in-trace-at-2-a.png)

![Waveform — Lesson 3: 50 mil, 1 oz, 2 in trace at 2 A](../graphs/lesson03_trace_dc.png)

Change `I1` to 10 A and `Rtrace` to the 10 A design value to see the difference. The resistor is a lumped model of the trace; it does not include self-heating.

### 4.2 Ground-bounce bench

A forced current step flows through a return inductance. The 50 Ω resistor is a simulation helper that gives the current source a DC path; it carries only 10 mA at 0.5 V, so it does not change the $L\,di/dt$ result. Do not interpret it as the real ground resistance.

```
3.3 V ── Iload 0→1 A ── local ── Lg 5 nH ── GND
                           │
                          Rg 50 Ω (helper)
```

**Netlist (`../embedded_sim/lesson03_ground_bounce.cir`):**

```ngspice
* Lesson 3: ground bounce, 1 A in 10 ns through 5 nH
V1 vdd 0 DC 3.3
Iload vdd local PULSE(0 1 10n 10n 10n 100n 200n)
Lg local 0 5n
Rg local 0 50

.control
tran 0.05n 60n
setplot tran1
wrdata lesson03_gb_5n.txt v(local) i(Lg)
.endc
.end
```

![Schematic — Lesson 3: ground bounce, 1 A in 10 ns through 5 nH](../figures/lesson-3-ground-bounce-1-a-in-10-ns-through-5-nh.png)

![Waveform — Lesson 3: ground bounce, 1 A in 10 ns through 5 nH](../graphs/lesson03_gb_5n.png)

For 0.5 nH, change `Lg` to `0.5n`; for 20 nH, change it to `20n`. Keep the same 10 ns rise.

---

## 5. Analysis commands

Run the trace bench:

```bash
cd embedded_sim
ngspice -b lesson03_trace.cir > lesson03_trace.log 2>&1
```

At 2 A, `v(out)` should be about **39.3 mV**. At 10 A, it should be about **196.6 mV**. The current source supplies the current, so the sign of the voltage depends on the node orientation; the magnitude is the drop.

Run the ground-bounce bench:

```bash
ngspice -b lesson03_ground_bounce.cir > lesson03_gb.log 2>&1
```

Plot `v(local)`. The peak should be about **0.500 V** for 5 nH, **0.050 V** for 0.5 nH, and **2.00 V** for 20 nH. The waveform is a trapezoid: it rises while the current ramps, stays at $L\,di/dt$ during the linear ramp, and falls when the current stops changing.

Python:

```python
import numpy as np
import matplotlib.pyplot as plt

d = np.loadtxt("lesson03_gb_5n.txt")
t = d[:, 0] * 1e9
v = d[:, 1]

plt.plot(t, v)
plt.xlabel("Time (ns)")
plt.ylabel("Local ground voltage (V)")
plt.title("Ground bounce: 1 A in 10 ns through 5 nH")
plt.grid(True, alpha=0.3)
plt.savefig("lesson03_gb.png", dpi=150)
plt.show()
```

If you want to sweep the inductance, run the same netlist with `Lg` values 0.5 nH, 2 nH, 5 nH, 10 nH, and 20 nH, and record the peak.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---|---|---|---|
| Trace resistance, 50 mil/2 in | 19.6 mΩ | 19.66 mΩ (model) | <1% | Rounded sheet resistance |
| Drop at 2 A | 39.3 mV | 39.32 mV | <0.1% | Ohm's law |
| Power at 2 A | 78.6 mW | 78.64 mW | <0.1% | $I^2R$ |
| Drop at 10 A | 196.6 mV | 196.6 mV | <0.1% | Ohm's law |
| Power at 10 A | 1.96 W | 1.966 W | <0.1% | $I^2R$ |
| IPC current, 50 mil/1 oz/10 °C | 2.85 A | — | — | Chart estimate |
| Width for 10 A/10 °C/1 oz | 282 mil | — | — | Chart estimate |
| Ground bounce, 5 nH | 0.500 V | 0.500 V | <0.1% | $L\,di/dt$ |
| Ground bounce, 0.5 nH | 0.050 V | 0.050 V | <0.1% | $L\,di/dt$ |
| Ground bounce, 20 nH | 2.00 V | 2.00 V | <0.1% | $L\,di/dt$ |

> **Trap to avoid:** a “ground plane” is not automatically a good return. If the plane is split, slotted, or crowded with via holes, the return current detours. The plane's copper is not the issue; the loop area is.

> **Trap to avoid:** the IPC current formula is a thermal estimate. It does not tell you the voltage drop, the via temperature, the connector temperature, or the temperature inside a sealed box. Check all of them.

> **Trap to avoid:** a wide trace is not a low-inductance trace if the return path is far away. Inductance depends on loop area, not just width. A narrow trace over a close plane can have lower loop inductance than a wide trace with a distant return.

> **Trap to avoid:** the 50 Ω helper resistor in the ground-bounce bench is not a real ground resistance. It is there to give the ideal current source a DC path and to keep the simulation well-conditioned. The lesson is the inductance, not the resistor.

---

## 7. Numericals to solve

1. **3 A, 100 mil, 3 in.** 1 oz copper. Calculate the number of squares, resistance, voltage drop, and power. Estimate the IPC current at 10 °C rise. Is the trace comfortable?

2. **2 oz versus 1 oz.** A 10 A, 10 °C rise trace is 282 mil at 1 oz. What width at 2 oz? What is the resistance and voltage drop at 2 oz? Why might 2 oz still not be enough?

3. **Via bottleneck.** A via has 0.5 mΩ resistance and 0.8 nH inductance. Four vias are placed in parallel for a 5 A load. What is the DC resistance and the approximate inductance? What is the voltage drop at 5 A? What is the inductive spike for a 1 A/10 ns edge through one via and through four vias?

4. **Ground bounce.** A 2 A current steps in 20 ns through a 10 nH return. What is the bounce? If the logic low margin is 0.4 V and the receiver ground moves by that amount, what happens?

5. **Return path.** A fast trace crosses a 5 mm slot in its ground plane. Estimate the extra loop length and the extra inductance (use 1 nH/mm as a rough upper bound). What is the bounce for a 1 A/2 ns edge? What are two layout fixes?

6. **Decoupling loop.** A capacitor is 8 mm from the IC, with 1 nH/mm and a 0.7 nH via pair. What is the loop inductance? At 50 MHz, what is the impedance? If the loop is reduced to 2 mm, what is the new impedance?

7. **Thermal.** A trace dissipates 1.96 W. The copper area is 2 in × 50 mil, exposed to still air. Use a rough $h=10\,\text{W/(m}^2\cdot\text{K)}$ and both sides of the board to estimate the temperature rise. Why is this estimate optimistic inside an enclosure?

**Selected checks:**

- (1) Squares = 3 in / 0.1 in = 30; $R=14.7\,\text{m}\Omega$; drop 44 mV; power 132 mW. The IPC estimate at 10 °C is about 5.9 A, so 3 A is comfortable.
- (2) At 2 oz, the width is about 141 mil; the resistance is half of the 1 oz value for the same width, but the geometry is different. A 141 mil, 2 oz trace has about the same copper cross-section as 282 mil, 1 oz; the voltage drop is similar. Check connector and via current.
- (3) Four 0.5 mΩ vias in parallel: 0.125 mΩ; 5 A gives 0.625 mV. Four 0.8 nH vias in parallel: about 0.2 nH; 1 A/10 ns gives 0.02 V. One via gives 0.08 V. The via array is both a current and an inductance fix.
- (4) $V=10\,\text{nH}\times2\,\text{A}/20\,\text{ns}=1.0\,\text{V}$. The 0.4 V low margin is gone; the receiver may read a false high or float.
- (5) Extra loop about 10 mm (down and back), 10 nH; $V=10\,\text{nH}\times1\,\text{A}/2\,\text{ns}=5\,\text{V}$ in the ideal ramp. The fix is a solid plane, a stitching capacitor/bridge, or rerouting so the return does not cross the slot.
- (6) $L=8(1)+0.7=8.7\,\text{nH}$; $|Z|=2\pi(50\times10^6)(8.7\times10^{-9})=2.73\,\Omega$. At 2 mm: $L=2.7\,\text{nH}$, $|Z|=0.85\,\Omega$.
- (7) Area $=0.0508\,\text{m}\times0.00127\,\text{m}=6.45\times10^{-5}\,\text{m}^2$; both sides $=1.29\times10^{-4}\,\text{m}^2$; $\Delta T\approx1.96/(10\times1.29\times10^{-4})=1520\,\text{K}$. The estimate is nonsense because the copper is much larger than the trace (the board spreads heat), but it makes the point: a 2 W trace in still air inside a box is a serious thermal problem.

---

## Errata and traps

- **The ground-bounce bench uses an ideal current source.** Real switching currents are set by devices, parasitics, and gate drive. The ideal source isolates the $L\,di/dt$ effect, which is the lesson. A real MOSFET turn-on will have a different edge shape and may ring.
- **The 50 Ω helper resistor is not physical.** It gives the current source a DC path and keeps the simulator happy. In a real board, the DC path is the ground plane, and its resistance is milliohms, not 50 Ω.
- **The IPC current estimate is not a safety rating.** It is a thermal rule of thumb. Use IPC-2152, the fab's charts, and a thermal test for production. A trace that is 10 °C rise at 25 °C ambient can be much hotter at 85 °C ambient.
- **A ground plane does not shield a signal if the return current cannot follow.** Shielding and return path are different ideas. A plane with a slot is a bad return even if it looks solid.
- **Via inductance is not zero.** A via pair is better than one via, and a via in the pad is better than a trace to a via, but the plane spreading inductance still counts.

---

**Next:** Lesson 4 makes the trace a transmission line: characteristic impedance, reflections, termination, and how to choose a 50 Ω width on a real stackup.
