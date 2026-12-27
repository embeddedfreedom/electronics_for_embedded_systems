# Embedded Lesson 4 — Transmission Lines, Reflections, and 50 Ω PCB Traces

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


**Reference:** Johnson & Graham, *High-Speed Digital Design*; Bogatin, *Signal and Power Integrity — Simplified*; the fab's impedance-calculator application note.

**Why this lesson:** a 10 cm trace is not electrically short when the edge is 1 ns. The trace has a characteristic impedance, the load reflects the wave, and the source either absorbs the reflection or rings. This is the lesson behind “series-terminate the clock,” “don't stub the bus,” and “why is my 50 Ω trace 13 mil on one stackup and 16 mil on another?”

---

## 1. Concept

At low frequency, a trace is a wire: the voltage is the same at both ends, and Kirchhoff's laws with lumped elements are enough. At high frequency, the trace is a **transmission line**: the voltage and current vary along its length, and energy travels as a wave at a finite speed.

The wave sees the trace's **characteristic impedance** $Z_0$, which is set by the inductance and capacitance per unit length:

$Z_0=\sqrt{\frac{L}{C}}.$

For a uniform line, $Z_0$ is not the resistance of the trace. It is the ratio of voltage to current for a wave traveling in one direction. A 50 Ω line terminated with 50 Ω absorbs the wave; an open end reflects it with the same sign; a short reflects it with the opposite sign.

The reflection coefficient at a load is

$\Gamma_L=\frac{Z_L-Z_0}{Z_L+Z_0}.$

At the source:

$\Gamma_S=\frac{Z_S-Z_0}{Z_S+Z_0}.$

The load voltage after the first arrival is $V_{incident}(1+\Gamma_L)$. If the source is not matched, the reflected wave comes back, reflects again, and the load sees a ladder of steps. That is ringing.

A trace is electrically long when the round-trip delay is comparable to the edge, or conservatively when

$t_r<6t_{pd}.$

For FR-4 microstrip, $t_{pd}\approx150\,\text{ps/inch}$ (about 6 ns/m) for a 50 Ω line. A 1 ns edge on a 10 cm trace has a 0.6 ns one-way delay; the round trip is 1.2 ns, longer than the edge. The trace is a transmission line.

---

## 2. Hand derivation

### 2.1 Telegrapher's equations and characteristic impedance

For a line with series inductance $L$ per unit length and shunt capacitance $C$ per unit length:

$\frac{\partial V}{\partial x}=-L\frac{\partial I}{\partial t},\qquad \frac{\partial I}{\partial x}=-C\frac{\partial V}{\partial t}.$

A traveling wave has

$Z_0=\sqrt{\frac{L}{C}},\qquad v=\frac{1}{\sqrt{LC}},\qquad t_{pd}=\frac{1}{v}.$

For a 50 Ω line on FR-4 with $\varepsilon_{eff}\approx3.2$:

$v=\frac{c}{\sqrt{\varepsilon_{eff}}} =\frac{3\times10^8}{\sqrt{3.2}} \approx1.67\times10^8\,\text{m/s}.$

$t_{pd}=\frac{1}{v}=5.97\,\text{ns/m}=152\,\text{ps/inch}.$

The capacitance and inductance per unit length follow:

$C=\frac{1}{vZ_0}=119.5\,\text{pF/m},\qquad L=\frac{Z_0}{v}=298.7\,\text{nH/m}.$

A 10 cm line therefore has about 12 pF and 30 nH—small, but enough to matter at fast edges.

### 2.2 Reflection and the lattice diagram

At the load:

$V_{load}=V_{inc}(1+\Gamma_L).$

At the source, the reflected wave sees $\Gamma_S$ and a new wave is launched. The load voltage after each round trip is a geometric series. For a step and a resistive load, the final value is the DC divider:

$V_\infty=V_S\frac{Z_L}{Z_S+Z_L}.$

The transient overshoot depends on $\Gamma_S\Gamma_L$. If either end is matched, the series terminates after one or two reflections.

Special cases:

- **Open load, matched source** ($Z_S=Z_0$, $Z_L=\infty$): $\Gamma_L=+1$, $\Gamma_S=0$. The load sees $2V_{inc}=V_S$ after one delay, and the source absorbs the reflection. Clean.
- **Open load, low-impedance source** ($Z_S\ll Z_0$): $\Gamma_L=+1$, $\Gamma_S\approx-1$. The load rings between approximately $2V_S$ and 0. Bad.
- **Matched load** ($Z_L=Z_0$): $\Gamma_L=0$. The load sees $V_S Z_0/(Z_S+Z_0)$; no reflection. The value may be lower than the full swing.
- **Series termination**: add $R_S$ at the source so $R_S+Z_{out}=Z_0$. The source absorbs the reflection; the load is high impedance. The load reaches the full swing after one round trip, but the source end initially sees only half.

### 2.3 Termination choices

| Termination | Where | Pros | Cons |
|---|---|---|---|
| Series | At the source | Low DC power, simple, good for point-to-point CMOS | Load reaches full swing after a round trip; source end is half during the edge |
| Parallel | At the load to ground or VDD | Clean, matched | DC current, power, load impedance |
| Thevenin | At the load, two resistors | Bias and termination | DC current, extra parts |
| AC | At the load, R-C | Low DC power | Capacitor selection, low-frequency mismatch |
| Differential | Across the pair | Common-mode rejection, low EMI | Two traces, layout, termination value |

For a 3.3 V CMOS clock, a 50 Ω parallel termination to ground draws 66 mA and dissipates 218 mW at a 3.3 V high. That is often unacceptable. A series resistor at the source costs no DC power and is usually the right first choice for point-to-point.

### 2.4 Microstrip width

A first-order IPC-2141 estimate for microstrip:

$Z_0\approx\frac{87}{\sqrt{\varepsilon_r+1.41}} \ln\left(\frac{5.98h}{0.8w+t}\right).$

This is a starting point, not a production answer. A Hammerstad/Jensen calculation gives a different width, and the fab's field solver with the actual stackup is the authority.

For a 4-layer FR-4 board with $h=0.2\,\text{mm}$ to the reference plane, $\varepsilon_r=4.2$, $t=35\,\mu\text{m}$:

- IPC estimate: $w\approx0.34\,\text{mm}$ (13.4 mil).
- Hammerstad/Jensen estimate: $w\approx0.40\,\text{mm}$ (15.7 mil).

The 15% difference is not a mistake; it is the difference between two approximations. Solder mask, copper thickness, dielectric constant variation, and the actual prepreg thickness move the answer. Use the fab's calculator and ask for an impedance test coupon on the first article.

### 2.5 Critical length and stubs

The conservative “electrically long” rule:

$l_{crit}\approx\frac{t_r}{6t_{pd,per\,length}}.$

For $t_r=1\,\text{ns}$ and $t_{pd}=5.97\,\text{ns/m}$:

$l_{crit}\approx\frac{1}{6(5.97)}=0.028\,\text{m}=2.8\,\text{cm}.$

A 10 cm trace is well beyond this. For a 100 ps edge, the critical length is 2.8 mm; almost every trace on the board is a transmission line.

A stub is a branch off a transmission line. The stub's round-trip delay creates a notch/peak in the transfer function. Keep stubs much shorter than the edge, or eliminate them. A “daisy chain” is usually better than a star for fast signals; a star is a set of stubs.

**Assumptions:** the line is uniform, lossless, and has a single reference plane; the source and load are linear resistors; the edge is a step. Real lines have loss, dispersion, and frequency-dependent $Z_0$. The loss reduces the highest-frequency content and can help or hurt, depending on the edge and the length.

---

## 3. Worked numerical example

### 3.1 A 10 cm, 50 Ω line with a 1 ns edge

From above:

- $t_{pd}=0.597\,\text{ns}$ one-way for 10 cm.
- Round trip $=1.19\,\text{ns}$.
- A 1 ns edge is comparable to the round trip; the line matters.
- $C=12\,\text{pF}$, $L=30\,\text{nH}$ for the 10 cm line.

### 3.2 Source 10 Ω, load open

The source is a 1 V step with a 10 Ω series resistance. The line is 50 Ω; the load is open.

$\Gamma_S=\frac{10-50}{10+50}=-0.667,\qquad \Gamma_L=\frac{\infty-50}{\infty+50}=+1.$

Initial incident wave:

$V_{inc}=1\frac{50}{10+50}=0.833\,\text{V}.$

First load arrival:

$V_{load}=0.833(1+1)=1.667\,\text{V}.$

The final value is 1.0 V. The first peak is **1.667 V**, a **66.7% overshoot**. Simulation: **1.6666 V**, **65.5%** measured against the settled value (the small difference is the finite edge and the lossless-line numerics). The load then rings: 1.667 V, 0.556 V, 1.296 V, ... approaching 1.0 V.

### 3.3 Source 50 Ω, load open (series termination)

$\Gamma_S=\frac{50-50}{50+50}=0,\qquad \Gamma_L=+1.$

Initial incident: $1(50/100)=0.5\,\text{V}$. First load arrival: $0.5(1+1)=1.0\,\text{V}$. The source absorbs the reflection. Simulation: **1.000 V**, no overshoot.

This is the series-termination idea: a 10 Ω driver plus a 40 Ω series resistor looks like 50 Ω. The load reaches the full 1 V after one round trip; the source end initially sees 0.5 V. For a CMOS input, that is fine.

### 3.4 Source 10 Ω, load 50 Ω

$\Gamma_L=\frac{50-50}{50+50}=0.$

The load sees

$V_{load}=1\frac{50}{10+50}=0.833\,\text{V},$

with no reflection. Simulation: **0.8333 V**. The waveform is clean but the amplitude is reduced. The 50 Ω load draws 16.7 mA at 0.833 V, or 13.9 mW. If the load is a 50 Ω termination, that is the price.

### 3.5 Source 50 Ω, load 50 Ω

$V_{load}=1\frac{50}{50+50}=0.5\,\text{V}.$

Simulation: **0.500 V**. Both ends are matched; there is no ringing, but half the source voltage is dropped in the source resistor. This is common in RF test equipment, not in low-power CMOS logic.

### 3.6 Microstrip width

For $h=0.2\,\text{mm}$, $\varepsilon_r=4.2$, $t=0.035\,\text{mm}$:

- IPC: **0.339 mm** (13.4 mil).
- Hammerstad: **0.399 mm** (15.7 mil).

For a 2-layer 1.6 mm board, the same 50 Ω line is about **3.0 mm** wide (119 mil), which is impractical for a dense board. That is why controlled-impedance boards use a thin dielectric to an adjacent plane, or coplanar waveguide.

A 10% $Z_0$ error (50 Ω vs 55 Ω) with a 50 Ω load gives

$\Gamma=\frac{50-55}{50+55}=-0.0476,$

about a 4.8% reflection. That is usually acceptable for a digital link, but it is not “no reflection.” A 20% error gives about 9%, which can be marginal for a fast edge.

---

## 4. Circuit

### 4.1 Lossless line bench

```
V1 ── R1 ── line ── T1 (Z0=50, TD=1 ns) ── out ── R2 ── GND
```

`R1` is the source resistance; `R2` is the load. The line is a lossless ngspice `T` element.

**Netlist (`../embedded_sim/lesson04_tline.cir`):**

```ngspice
* Lesson 4: 50 ohm line, 1 ns delay, source 10 ohm, open load
V1 in 0 PULSE(0 1 1n 100p 100p 100n 200n)
R1 in line 10
T1 line 0 out 0 Z0=50 TD=1n
R2 out 0 1Meg

.control
tran 5p 20n
setplot tran1
wrdata lesson04_tline_10_open.txt v(out) v(line)
.endc
.end
```

![Schematic — Lesson 4: 50 ohm line, 1 ns delay, source 10 ohm, open load](../figures/lesson-4-50-ohm-line-1-ns-delay-source-10-ohm-open-load.png)

![Waveform — Lesson 4: 50 ohm line, 1 ns delay, source 10 ohm, open load](../graphs/lesson04_tline_10_open.png)

Variants:

| Case | `R1` | `R2` | Expected load |
|---|---|---|---|
| 10 Ω source, open load | 10 | 1Meg | 1.667 V first peak, ringing |
| 50 Ω source, open load | 50 | 1Meg | 1.000 V, clean |
| 10 Ω source, 50 Ω load | 10 | 50 | 0.833 V, clean |
| 50 Ω source, 50 Ω load | 50 | 50 | 0.500 V, clean |
| 0 Ω source, open load | 0.001 | 1Meg | 2.0 V then 0 V, worst ringing |

The `TD=1n` is the one-way delay. The source pulse starts at 1 ns, so the load first moves at about 2 ns. The simulation runs 20 ns, long enough to see several reflections.

### 4.2 Microstrip geometry

There is no ngspice model for the physical microstrip; use the fab's 2D field solver. For hand work, use the IPC formula and the Hammerstad formula as bounds, then ask the fab for the impedance coupon.

A Python first-order calculator:

```python
import math

def ipc_z0(w, h, er, t):
    return 87 / math.sqrt(er + 1.41) * math.log(5.98 * h / (0.8 * w + t))

def ipc_width(z0, h, er, t):
    lo, hi = 1e-6, 10 * h
    for _ in range(80):
        mid = (lo + hi) / 2
        if ipc_z0(mid, h, er, t) > z0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

h = 0.2e-3      # dielectric to reference plane
er = 4.2
t = 35e-6       # 1 oz copper
w = ipc_width(50, h, er, t)
print(f"IPC width: {w*1e3:.3f} mm ({w/25.4e-6:.1f} mil)")
```

The Hammerstad/Jensen calculation is more accurate for a wider range; implement it if you need a second opinion. The final answer comes from the fab.

---

## 5. Analysis commands

Run the base case:

```bash
cd embedded_sim
ngspice -b lesson04_tline.cir > lesson04_tline.log 2>&1
```

Plot `v(out)` and `v(line)`. The load should first move at about 2 ns, then step again every 1 ns as the reflections arrive.

Python:

```python
import numpy as np
import matplotlib.pyplot as plt

d = np.loadtxt("lesson04_tline_10_open.txt")
t = d[:, 0] * 1e9
vout = d[:, 1]
vline = d[:, 3]   # wrdata writes a scale column for each vector

plt.plot(t, vline, label="line input")
plt.plot(t, vout, label="load")
plt.xlabel("Time (ns)")
plt.ylabel("Voltage (V)")
plt.title("50 ohm line, 10 ohm source, open load")
plt.legend()
plt.grid(True, alpha=0.3)
plt.savefig("lesson04_tline.png", dpi=150)
plt.show()
```

For the overshoot, use the first peak after the first arrival and the settled value:

```python
peak = vout[t > 2.2].max()
final = vout[t > 15].mean()
print("overshoot %", (peak / final - 1) * 100)
```

Run the four variants by editing `R1` and `R2` and the output filename. Do not change the line delay; the comparison is about termination, not length.

For the microstrip, run the Python calculator and compare with the fab's impedance calculator. A 10% difference is normal; a 2× difference means the stackup or the units are wrong.

---

## 6. Comparison table

| Case | Hand first peak | Simulation peak | Hand final | Simulation final | Overshoot |
|---|---|---|---|---|---|
| 10 Ω source, open | 1.667 V | 1.6666 V | 1.000 V | 1.000 V | 66.7% |
| 50 Ω source, open | 1.000 V | 1.000 V | 1.000 V | 1.000 V | 0% |
| 10 Ω source, 50 Ω load | 0.833 V | 0.8333 V | 0.833 V | 0.833 V | 0% |
| 50 Ω source, 50 Ω load | 0.500 V | 0.500 V | 0.500 V | 0.500 V | 0% |
| 0 Ω source, open | 2.000 V | 2.004 V | 0 V (oscillates) | 0 V | worst case |

| Microstrip quantity | IPC estimate | Hammerstad estimate | Note |
|---|---|---|---|
| Width for 50 Ω, $h=0.2$ mm | 0.339 mm (13.4 mil) | 0.399 mm (15.7 mil) | Use fab field solver |
| Width for 50 Ω, $h=0.1$ mm | 0.148 mm (5.8 mil) | 0.199 mm (7.9 mil) | Thin dielectric, narrow trace |
| Width for 50 Ω, $h=0.3$ mm | 0.531 mm (20.9 mil) | 0.598 mm (23.6 mil) | Wider |
| Width for 50 Ω, $h=1.6$ mm | 3.02 mm (119 mil) | 3.19 mm (126 mil) | Not practical for dense boards |
| $t_{pd}$ | 5.97 ns/m | 5.97 ns/m | About 152 ps/inch |
| $C$ per length | 119.5 pF/m | 119.5 pF/m | For 50 Ω |
| $L$ per length | 298.7 nH/m | 298.7 nH/m | For 50 Ω |

> **Trap to avoid:** “50 Ω” is not a wire gauge. It is a ratio of inductance to capacitance per unit length, set by the trace width, dielectric thickness, and dielectric constant. A 50 Ω trace on one stackup is a different width on another.

> **Trap to avoid:** a 50 Ω parallel termination at the receiver is not free. At 3.3 V it draws 66 mA and dissipates 218 mW. Series termination at the source usually costs no DC power and is the better first choice for point-to-point CMOS.

> **Trap to avoid:** a via is a stub. At a few hundred MHz, a via can be ignored; at a few GHz, it is a discontinuity. Use ground vias near signal vias, and back-drill or blind/buried vias only when the loss budget demands it.

> **Trap to avoid:** a lossless-line simulation shows crisp ringing. A real FR-4 line attenuates the high frequencies and rounds the edges. The first overshoot is usually lower than the lossless prediction; the settling can still be bad.

---

## 7. Numericals to solve

1. **100 Ω line, 25 Ω source, open load.** $Z_0=100\,\Omega$, $Z_S=25\,\Omega$, $Z_L=\infty$, $V_S=1\,\text{V}$. Calculate $\Gamma_S$, $\Gamma_L$, the first incident wave, the first load peak, and the final value. Simulate with `T1 Z0=100`.

2. **Series termination.** A driver has $Z_{out}=15\,\Omega$. The line is 50 Ω. What series resistor gives a matched source? What is the load voltage after one round trip for a 1 V source? What is the source-end voltage during the first round trip?

3. **Parallel termination power.** A 3.3 V CMOS output drives a 50 Ω line terminated with 50 Ω to ground. What is the DC current and power at a steady high? What is the load voltage if the source is also 50 Ω? Why is this often unacceptable?

4. **Critical length.** A 200 ps edge drives a 50 Ω microstrip with $t_{pd}=6\,\text{ns/m}$. What is the critical length using $t_r<6t_{pd}$? How long is a 10 cm trace in edge times?

5. **Microstrip width.** Use the IPC formula to estimate the 50 Ω width for $h=0.15\,\text{mm}$, $\varepsilon_r=4.2$, $t=35\,\mu\text{m}$. Compare with the Hammerstad result and explain the difference.

6. **Impedance tolerance.** A line is designed for 50 Ω but the fab delivers 55 Ω. The load is 50 Ω. What is $\Gamma_L$? What percentage of the incident wave reflects? Is this acceptable for a 1 V digital signal with a 0.4 V noise margin?

7. **Stub.** A 2 cm stub branches off a 50 Ω line. The edge is 500 ps, $t_{pd}=6\,\text{ns/m}$. What is the stub's round-trip delay? Is it a significant stub? What layout change would remove it?

**Selected checks:**

- (1) $\Gamma_S=(25-100)/(125)=-0.6$; $\Gamma_L=+1$; $V_{inc}=1(100/125)=0.8\,\text{V}$; first load peak $1.6\,\text{V}$; final $1.0\,\text{V}$.
- (2) $R_S=50-15=35\,\Omega$; load reaches 1 V after one round trip; source end is 0.5 V during the first round trip.
- (3) 3.3 V/50 Ω = 66 mA; 218 mW. With a 50 Ω source, the load is 1.65 V, not 3.3 V. The termination wastes power and halves the swing.
- (4) $l_{crit}=0.2\,\text{ns}/(6\times6\,\text{ns/m})=5.6\,\text{mm}$; a 10 cm trace is about 18 edge lengths.
- (5) IPC about 0.244 mm (9.6 mil); Hammerstad about 0.299 mm (11.8 mil). The formulas use different effective-permittivity and fringe-field approximations.
- (6) $\Gamma=(50-55)/(105)=-0.0476$; 4.8% reflection. For a 1 V signal, 48 mV, well inside a 0.4 V margin; still check the actual protocol.
- (7) Round trip $=2(0.02)(6)=0.24\,\text{ns}$; the 500 ps edge sees it; it is a significant stub. Remove the branch or make it much shorter.

---

## Errata and traps

- **The line is lossless in the simulation.** Real FR-4 has conductor and dielectric loss; the edge is bandwidth-limited, and the ringing is damped. The lossless model is the right first-order picture of the reflection, not the final eye diagram.
- **The source pulse has a 100 ps edge.** That is fast enough to see the line, but a real CMOS edge may be 0.5–2 ns. Re-run with your actual edge; the overshoot changes.
- **The 50 Ω width is a starting point.** The IPC and Hammerstad formulas differ by about 15% for the same stackup. Use the fab's field solver and an impedance coupon.
- **A “50 Ω” trace with a 50 Ω load and a 50 Ω source gives 0.5 V, not 1 V.** Matching eliminates reflections but does not preserve the open-circuit voltage. If you need the full swing, use a high-impedance load and series termination at the source.
- **A via is not just a hole.** It is a vertical transmission line with inductance and capacitance. At high speed, the via stub and the return-via placement matter.

---

**Next:** Lesson 5 moves from traces to the clock itself: crystals, load capacitance, ESR, drive level, startup, ppm, and the layout that keeps an oscillator alive.
