# Embedded Lesson 2 — Time, Frequency, and Impedance: Why a Capacitor Is Not a Short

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


**Reference:** Horowitz & Hill, *The Art of Electronics*, Chapter 1; any introductory RC/RL treatment.

**Why this lesson:** every embedded signal has an edge, every PCB trace has capacitance and inductance, and every decoupling capacitor has a parasitic loop. If you only know Ohm's law, you will believe a 100 nF capacitor “shorts” high frequencies to ground. It does—until its own ESL and the PCB loop inductance stop it.

---

## 1. Concept

A capacitor stores charge in an electric field. Its current is proportional to the rate of change of voltage:

$I=C\frac{dV}{dt}.$

An inductor stores energy in a magnetic field. Its voltage is proportional to the rate of change of current:

$V=L\frac{di}{dt}.$

Both are **reactive**: they store energy and return it later, so their opposition to current depends on frequency. The opposition is called impedance, a complex number with magnitude and phase.

A resistor dissipates energy; its impedance is real, $Z_R=R$. A capacitor's impedance is $Z_C=1/(j\omega C)$; an inductor's is $Z_L=j\omega L$. At DC, a capacitor is an open circuit and an inductor is a short. At high frequency, the roles reverse.

Every real node has an R, an L, and a C. The question is which one dominates at the frequency of the edge. A 100 nF bypass capacitor is not a magic short; it is a capacitor in series with ESR and ESL, connected to the IC through a PCB loop that also has inductance. The loop, not the capacitor label, often sets the high-frequency performance.

---

## 2. Hand derivation

### 2.1 RC step response

For a voltage source $V$ driving $R$ into $C$:

$V_{in}=V_R+V_C=RC\frac{dV_C}{dt}+V_C.$

With $V_C(0)=0$ and a step at $t=0$:

$V_C(t)=V\left(1-e^{-t/\tau}\right),\qquad \tau=RC.$

The 10–90% rise time is

$t_r=\tau\ln 9=2.197RC.$

The −3 dB corner of the transfer function

$H(s)=\frac{1}{1+sRC},\qquad H(j\omega)=\frac{1}{1+j\omega RC}$

is

$f_{-3\,\text{dB}}=\frac{1}{2\pi RC},\qquad t_r\approx\frac{0.35}{f_{-3\,\text{dB}}}.$

The 0.35 constant is exact for a single pole; for a second-order or higher filter, derive it from the actual response.

### 2.2 RL step response

For a voltage source $V$ driving $R$ into $L$:

$V=L\frac{di}{dt}+Ri.$

With $i(0)=0$:

$i(t)=\frac{V}{R}\left(1-e^{-t/\tau}\right),\qquad \tau=\frac{L}{R}.$

The voltage across the inductor starts at $V$ and decays as $V e^{-t/\tau}$. This is the basis of the ground-bounce estimate in Lesson 3: a current that must change through an inductance produces a voltage $L\,di/dt$.

### 2.3 Impedance and decibels

$Z_R=R,\qquad Z_C=\frac{1}{j\omega C},\qquad Z_L=j\omega L.$

Magnitudes:

$|Z_C|=\frac{1}{\omega C},\qquad |Z_L|=\omega L.$

For a transfer function $H(j\omega)$, the magnitude in decibels is

$|H|_{\text{dB}}=20\log_{10}|H|.$

A factor of 2 is 6.02 dB; a factor of 10 is 20 dB; $-3.01$ dB is $1/\sqrt{2}$.

### 2.4 Bypass capacitor: charge, droop, and ESL

If a load draws a current step $\Delta I$ for a time $\Delta t$, an ideal capacitor droops by

$\Delta V=\frac{\Delta I\,\Delta t}{C}.$

The ESR adds $\Delta I\cdot\text{ESR}$. The ESL adds

$V_{ESL}=L_{ESL}\frac{di}{dt}.$

A real decoupling network is a parallel combination of bulk capacitors, ceramic capacitors, package capacitance, and the power/ground plane. Its impedance has a minimum at the parallel resonance and rises inductively above it. The high-frequency impedance is approximately

$|Z|\approx2\pi f L_{loop}$

once the loop inductance dominates. This is why a shorter loop and a via pair next to the pin can beat a larger capacitor.

The self-resonant frequency of a capacitor with ESL is

$f_0=\frac{1}{2\pi\sqrt{L_{ESL}C}}.$

Above $f_0$, the capacitor is an inductor. A 100 nF cap with 5 nH of loop inductance resonates at about 7.1 MHz; at 100 MHz, the 5 nH dominates.

### 2.5 What a bypass capacitor is for

A bypass capacitor is a **local charge reservoir**. It supplies the fast transient current that the power supply cannot deliver through its own inductance, and it provides a low-impedance return path for high-frequency current. It is not a filter that removes all noise; it shifts the impedance minimum and keeps the current loop small.

**Assumptions:** the resistor is linear; the capacitor is ideal except for the stated ESR/ESL; the source is ideal; the load current is a defined step. The PCB parasitics are lumped, not distributed. At very fast edges, the trace is a transmission line (Lesson 4), not a lumped element.

---

## 3. Worked numerical example

### 3.1 RC low-pass: 1 kΩ and 100 pF

**Given:** $R=1\,\text{k}\Omega$, $C=100\,\text{pF}$, $V=3.3\,\text{V}$ step.

$\tau=RC=(10^3)(100\times10^{-12})=100\,\text{ns}.$

$t_r=2.2\tau=220\,\text{ns}.$

$f_{-3\,\text{dB}}=\frac{1}{2\pi(10^3)(100\times10^{-12})}=1.5915\,\text{MHz}.$

Step values:

- $t=\tau$: $V_C=3.3(1-e^{-1})=2.086\,\text{V}$.
- $t=2\tau$: $3.3(1-e^{-2})=2.854\,\text{V}$.
- $t=5\tau$: $3.3(1-e^{-5})=3.278\,\text{V}$.

Simulation (pulse starts at 10 ns, so the absolute times are shifted by 10 ns):

- At 110 ns: **2.0899 V**.
- At 210 ns: **2.8548 V**.
- At 510 ns: **3.2778 V**.

The 10–90% rise time measured between the 10% and 90% crossings is **219.7 ns**, within 0.2% of $2.2RC$.

AC response:

- At $f_c=1.5915\,\text{MHz}$: $|H|=0.7071$ ($-3.01\,\text{dB}$), phase $-45.0°$.
- At $10f_c=15.915\,\text{MHz}$: $|H|=0.0995$ ($-20.04\,\text{dB}$), phase $-84.29°$.

The ngspice sweep bin closest to the corner is 1.6218 MHz, giving $-3.09\,\text{dB}$ and $-45.54°$; interpolating at 1.5915 MHz gives the exact $-3.01\,\text{dB}$, $-45.0°$. This is a sweep-resolution issue, not a circuit error.

### 3.2 Decoupling: 100 nF, 1 A step, 5 nH versus 0.5 nH

**Given:** $C=100\,\text{nF}$, ESR $=10\,\text{m}\Omega$, load step $1\,\text{A}$ in $10\,\text{ns}$, pulse width 20 ns. The supply is isolated by a 1 µH trace/lead inductance so the capacitor must supply the transient.

Ideal capacitor droop over 20 ns:

$\Delta V_C=\frac{(1)(20\times10^{-9})}{100\times10^{-9}}=0.200\,\text{V}.$

ESR drop at 1 A:

$\Delta V_{ESR}=(1)(0.010)=0.010\,\text{V}.$

ESL spike for 5 nH:

$\Delta V_{ESL}=L\frac{di}{dt}=(5\times10^{-9})\frac{1}{10\times10^{-9}}=0.500\,\text{V}.$

For 0.5 nH:

$\Delta V_{ESL}=(0.5\times10^{-9})\frac{1}{10\times10^{-9}}=0.050\,\text{V}.$

The simulated peak droop (minimum of the 3.3 V rail) is:

- **5 nH loop: 2.743 V**, a droop of **0.557 V**.
- **0.5 nH loop: 3.041 V**, a droop of **0.259 V**.

The 5 nH case peaks at the end of the current ramp (20 ns) because the ESL spike adds to the capacitor droop. The 0.5 nH case is dominated by the capacitor discharge and reaches its minimum near the end of the 20 ns pulse. Both are consistent with the hand estimate: the ESL sets the fast spike, the capacitance sets the slow droop.

Self-resonance for 5 nH and 100 nF:

$f_0=\frac{1}{2\pi\sqrt{(5\times10^{-9})(100\times10^{-9})}}=7.12\,\text{MHz}.$

Above 7.12 MHz, the loop is inductive. At 100 MHz:

$|Z_L|=2\pi(100\times10^6)(5\times10^{-9})=3.14\,\Omega.$

For 0.5 nH, it is 0.314 Ω. The capacitor value is the same; the layout changed the high-frequency impedance by 10×.

---

## 4. Circuit

### 4.1 RC step and AC bench

```
           R1 = 1 kΩ
V1 ───────/\/\/\───────┬──── V(out)
                        │
                       C1 = 100 pF
                        │
                       GND
```

**Netlist (`../embedded_sim/lesson02_rc.cir`):**

```ngspice
* Lesson 2: RC step and AC response
V1 in 0 PULSE(0 3.3 10n 100p 100p 1u 2u) AC 1
R1 in out 1k
C1 out 0 100p

.control
tran 1n 1u
setplot tran1
wrdata lesson02_rc_tran.txt v(out) v(in)
ac dec 100 1k 100Meg
setplot ac1
wrdata lesson02_rc_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 2: RC step and AC response](../figures/lesson-2-rc-step-and-ac-response.png)

![Waveform — Lesson 2: RC step and AC response (Transient)](../graphs/lesson02_rc_tran.png)

![Waveform — Lesson 2: RC step and AC response (AC)](../graphs/lesson02_rc_ac.png)

The pulse starts at 10 ns with a 100 ps edge, stays high for 1 µs, and repeats every 2 µs. The transient run is 1 µs, so it sees one edge and the settled high level.

### 4.2 Bypass transient bench

```
V1 3.3 V ── L_trace 1 µH ──┬── V(vdd_ic) ── Iload step 0→1 A
                            │
                           C1 100 nF
                            │
                           ESR 10 mΩ
                            │
                           ESL 5 nH
                            │
                           GND
```

**Netlist (`../embedded_sim/lesson02_bypass.cir`):**

```ngspice
* Lesson 2: decoupling loop with 5 nH ESL
V1 vdd 0 DC 3.3
Ltrace vdd vdd_ic 1u
C1 vdd_ic c1 100n
Resr c1 c2 10m
Lesl c2 0 5n
Iload vdd_ic 0 PULSE(0 1 10n 10n 10n 20n 100n)

.control
tran 0.05n 40n
setplot tran1
wrdata lesson02_bypass_5n.txt v(vdd_ic) i(Lesl)
.endc
.end
```

![Schematic — Lesson 2: decoupling loop with 5 nH ESL](../figures/lesson-2-decoupling-loop-with-5-nh-esl.png)

![Waveform — Lesson 2: decoupling loop with 5 nH ESL](../graphs/lesson02_bypass_5n.png)

For the 0.5 nH case, change `Lesl c2 0 5n` to `Lesl c2 0 0.5n` and change the output filename.

**Why the 1 µH `Ltrace`?** It isolates the ideal 3.3 V source so the capacitor must supply the fast load step. In a real board, the supply's own cable/inductance and the regulator loop play this role. The 1 µH value is a bench convenience, not a design recommendation.

---

## 5. Analysis commands

Run the RC bench:

```bash
cd embedded_sim
ngspice -b lesson02_rc.cir > lesson02_rc.log 2>&1
```

Measure the 10–90% rise time from the transient file. Remember that `wrdata` with two vectors writes a separate scale column for each vector; the file is `time, v(out), time, v(in)`, not `time, v(out), v(in)`. Use columns 0 and 1 for the output, 2 and 3 for the input.

```python
import numpy as np

d = np.loadtxt("lesson02_rc_tran.txt")
t = d[:, 0]
vo = d[:, 1]

# final value from the settled part of the pulse
vf = vo[-1]
for frac in (0.1, 0.9):
    i = np.where(vo >= frac * vf)[0][0]
    t0, t1 = t[i-1], t[i]
    v0, v1 = vo[i-1], vo[i]
    tc = t0 + (frac * vf - v0) * (t1 - t0) / (v1 - v0)
    print(frac, tc)
```

Run the bypass bench:

```bash
ngspice -b lesson02_bypass.cir > lesson02_bypass.log 2>&1
```

The minimum of `v(vdd_ic)` is the worst-case droop. Compare 5 nH and 0.5 nH.

For the AC response, `wrdata lesson02_rc_ac.txt v(out)` writes `frequency, real, imaginary`. Compute magnitude and phase:

```python
import numpy as np
d = np.loadtxt("lesson02_rc_ac.txt")
f = d[:, 0]
v = d[:, 1] + 1j * d[:, 2]
mag_db = 20 * np.log10(np.abs(v))
phase = np.angle(v, deg=True)
```

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---|---|---|---|
| $\tau$ | 100 ns | 100.4 ns (63.2% crossing minus 10 ns delay) | 0.4% | Pulse edge and interpolation |
| 10–90% $t_r$ | 220 ns | 219.7 ns | 0.1% | Single-pole RC |
| $f_{-3\,\text{dB}}$ | 1.5915 MHz | 1.5915 MHz (interpolated) | <0.1% | Single pole |
| Phase at $f_c$ | $-45.0°$ | $-45.0°$ (interpolated) | <0.1% | Single pole |
| $V_C(\tau)$ | 2.086 V | 2.0899 V | 0.2% | Exact exponential |
| $V_C(2\tau)$ | 2.854 V | 2.8548 V | <0.1% | Exact exponential |
| $V_C(5\tau)$ | 3.278 V | 3.2778 V | <0.1% | Exact exponential |
| Ideal cap droop (20 ns) | 0.200 V | — | — | $I\Delta t/C$ |
| ESL spike, 5 nH | 0.500 V | 0.557 V total droop | 11% | ESL spike plus cap droop |
| ESL spike, 0.5 nH | 0.050 V | 0.259 V total droop | — | Cap droop dominates |
| 5 nH resonance | 7.12 MHz | — | — | $1/(2\pi\sqrt{LC})$ |

> **Trap to avoid:** “The capacitor is 100 nF, so it holds the rail.” The capacitor holds the rail only until its charge is depleted; the ESL and the loop inductance set the first nanoseconds. A 100 nF cap with a 5 nH loop can droop more than half a volt on a 1 A/10 ns step.

> **Trap to avoid:** adding a second capacitor of the same value in parallel does not necessarily lower the impedance at all frequencies. It lowers the ESR/ESL by paralleling, but it can also create a new anti-resonance with the first capacitor and the plane inductance. Measure or simulate the impedance; do not count parts.

> **Trap to avoid:** the 0.35 rise-time/bandwidth constant is for a single pole. A second-order Butterworth has a different relationship. Use the actual transfer function when the filter order matters.

---

## 7. Numericals to solve

1. **RC scaling.** $R=10\,\text{k}\Omega$, $C=1\,\text{nF}$. Calculate $\tau$, $t_r$, $f_{-3\,\text{dB}}$, and the phase at $f_c$. Simulate and compare.

2. **Bypass droop.** A 100 nF capacitor supplies a 2 A load step for 50 ns. Ignore ESL/ESR. What is the droop? If the allowed droop is 0.1 V, what capacitance is needed? What if the load step lasts 500 ns?

3. **ESL.** A via and trace loop adds 2 nH. A 1 A current rises in 5 ns. What is the ESL spike? How does it compare with a 0.5 nH loop? If the rail is 1.2 V and the IC's minimum is 1.1 V, is the 2 nH loop acceptable?

4. **RL.** A 10 µH inductor is switched through a 1 Ω resistor from 3.3 V. What is $\tau$? What is the current after 1 µs? What is the voltage across the inductor at $t=0$ and at $t=\tau$?

5. **Resonance.** A 1 µF bulk capacitor has 10 nH of loop inductance. What is its self-resonant frequency? Above that frequency, what is its impedance at 10 MHz? Why does a 100 nF ceramic in parallel help, and where can it hurt?

6. **Decoupling placement.** A capacitor is 10 mm from the IC pin, with a 1 nH/mm trace and a 0.5 nH via. Estimate the loop inductance. If the capacitor is moved to 2 mm, what is the new inductance? What does that do to the 1 A/10 ns ESL spike?

**Selected checks:**

- (1) $\tau=10\,\mu\text{s}$, $t_r=22\,\mu\text{s}$, $f_c=15.915\,\text{kHz}$, phase $-45°$ at $f_c$.
- (2) 2 A × 50 ns / 100 nF = 1.0 V. For 0.1 V, $C=1\,\mu\text{F}$. For 500 ns, $C=10\,\mu\text{F}$.
- (3) 2 nH × 1 A / 5 ns = 0.4 V; 0.5 nH gives 0.1 V. A 0.4 V droop on a 1.2 V rail is not acceptable.
- (4) $\tau=10\,\mu\text{s}$; $i(1\,\mu\text{s})=3.3(1-e^{-0.1})/1=0.313\,\text{A}$; $V_L(0)=3.3\,\text{V}$, $V_L(\tau)=1.21\,\text{V}$.
- (5) $f_0=1/(2\pi\sqrt{10\,\text{nH}\cdot1\,\mu\text{F}})=1.59\,\text{MHz}$; at 10 MHz, $|Z_L|=0.628\,\Omega$. The ceramic lowers the impedance at high frequency but can create an anti-resonance with the bulk cap; a plane and multiple values help.
- (6) 10 mm × 1 nH/mm + 0.5 nH = 10.5 nH; at 2 mm, 2.5 nH. The 1 A/10 ns spike falls from 1.05 V to 0.25 V.

---

## Errata and traps

- **The 5 nH bypass loop is not a single via.** It represents the whole capacitor-to-IC loop: trace, via, plane spreading, and return. A real 0402 capacitor with two vias can be below 1 nH if placed well, but a long trace can easily be 5–10 nH.
- **The 1 µH supply inductance is a bench artifact.** It makes the capacitor's job visible. In a real board, the regulator, bulk capacitors, and cable inductance form a more complex network.
- **The simulated 0.5 nH case is limited by the capacitor discharge, not the ESL.** Do not read the 0.259 V total droop as the ESL spike; the ESL spike is only 0.05 V. The 0.2 V capacitor droop is the dominant term.
- **The RC corner and the rise time are related but not identical.** For a single pole, $t_r\approx0.35/f_c$. For a higher-order filter, derive the step response or measure it.
- **A real capacitor's ESR is frequency-dependent.** The 10 mΩ lesson value is a low-frequency approximation. At high frequency, the ESR may rise or fall depending on the dielectric and construction.

---

**Next:** Lesson 3 turns the R/L/C math into PCB geometry: copper resistance, current capacity, return paths, loop inductance, and ground bounce.
