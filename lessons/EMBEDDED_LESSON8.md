# Embedded Lesson 8 — Power Delivery, Decoupling, and Target Impedance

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


**Reference:** Bogatin, *Signal and Power Integrity — Simplified*; the regulator and capacitor datasheets; the PCB fab's stackup and impedance data; the IC vendor's power-delivery application note.

**Why this lesson:** every fast load step—an FPGA bank, a motor gate driver, a radio burst, a microcontroller waking from sleep—draws current through a network of capacitors, vias, planes, and package inductance. If that network has too much impedance, the rail collapses, the IC resets, or the ADC sees a false signal. “Put a 100 nF cap on every pin” is a starting point, not a power-delivery design. This lesson builds the target impedance, the capacitor network, the anti-resonance, and the layout rules that make the network work.

---

## 1. Concept

The **power delivery network (PDN)** is the path from the voltage regulator to the die:

```
regulator -> bulk capacitors -> ceramic capacitors -> PCB planes -> package -> die
```

At low frequency, the regulator's control loop holds the output. At medium frequency, the bulk capacitors supply the charge. At high frequency, the ceramic capacitors, the package, and the on-die capacitance supply the current. The PDN is a **network**, not a bag of capacitors: every capacitor has ESR and ESL, every via has inductance, every plane has spreading inductance, and every pair of capacitors can create an anti-resonance.

The design target is a **maximum impedance** over a frequency range. If the load step is $\Delta I$ and the allowed rail deviation is $\Delta V$, the target impedance is

$Z_{target}=\frac{\Delta V}{\Delta I}.$

The PDN must stay below $Z_{target}$ from the regulator's loop bandwidth up to the highest frequency the load can generate. Below the regulator bandwidth, the regulator controls; above the highest load frequency, the current is supplied by the die and package.

A capacitor is a charge reservoir, not a short. Its impedance is

$Z_C=\text{ESR}+j\left(\omega L_{ESL}-\frac{1}{\omega C}\right).$

Below its self-resonant frequency it is capacitive; above it, inductive. The PCB loop—via, trace, plane spreading, return via—adds inductance that is often larger than the capacitor's own ESL. A 100 nF capacitor with a 5 nH loop resonates at 7.1 MHz; at 100 MHz it is an inductor. A 100 nF capacitor with a 0.5 nH loop resonates at 22.5 MHz; the same part is 10× better at high frequency because the loop is smaller.

Two capacitors in parallel do not simply add. Between the bulk capacitor's inductive region and the ceramic's capacitive region, the two reactances can cancel and create a **parallel anti-resonance**: the impedance rises, sometimes by an order of magnitude. Low ESR makes the peak higher. Damping—ESR, a series resistor, or a carefully chosen intermediate capacitor—tames the peak. This is why a seemingly good “10 µF + 100 nF” combination can fail at a few MHz.

The PCB stackup is part of the PDN. A thin dielectric between a power plane and a ground plane gives **plane capacitance**:

$C_{plane}=\varepsilon_0\varepsilon_r\frac{A}{d}.$

The capacitance is small—hundreds of picofarads for a typical board—but the plane pair has very low spreading inductance, so it helps at the highest frequencies. The power and ground planes must be adjacent; a signal layer between them destroys the plane pair. The vias from the capacitor pads to the planes are the bottleneck; a via pair, placed at the pad, is much better than a long trace to a via.

---

## 2. Hand derivation

### 2.1 Target impedance

For a load step $\Delta I$ and an allowed rail change $\Delta V$:

$Z_{target}=\frac{\Delta V}{\Delta I}.$

For a 3.3 V rail with a 1 A step and a 0.2 V allowed droop:

$Z_{target}=\frac{0.2}{1}=0.20\,\Omega.$

The target applies over the frequency range where the load current can change faster than the regulator can respond. If the regulator's loop bandwidth is 100 kHz, the PDN must meet the target from 100 kHz to the highest significant load frequency, perhaps 100 MHz. Below 100 kHz, the regulator's output impedance and the bulk capacitors share the load; the target is not a DC specification.

### 2.2 Capacitor impedance, self-resonance, and droop

For an ideal capacitor, a current step $\Delta I$ for time $\Delta t$ causes

$\Delta V=\frac{\Delta I\,\Delta t}{C}.$

The ESR adds $\Delta I\cdot\text{ESR}$; the ESL adds

$V_{ESL}=L_{ESL}\frac{di}{dt}.$

The self-resonant frequency is

$f_0=\frac{1}{2\pi\sqrt{L_{ESL}C}}.$

Above $f_0$, the impedance is approximately $2\pi fL_{ESL}$. The capacitor value no longer matters; the loop inductance does. This is why a smaller capacitor with a shorter loop can beat a larger capacitor with a long trace.

### 2.3 Anti-resonance and damping

Consider a bulk capacitor with inductance $L_b$ and a ceramic capacitor with capacitance $C_c$, in parallel. At the frequency where the bulk looks inductive and the ceramic looks capacitive, the reactances cancel:

$f_{ar}\approx\frac{1}{2\pi\sqrt{L_bC_c}}.$

At that frequency, the parallel impedance is limited by the total series resistance:

$Z_{peak}\approx\frac{L_b}{C_cR_{total}}$

for a simple two-branch model with low ESR. The derivation: at resonance, each branch has reactance $X=\omega L_b=1/(\omega C_c)$, and the parallel impedance of $+jX$ and $-jX$ with series resistances is approximately $X^2/R_{total}=L_b/(C_cR_{total})$. Low ESR means a high peak. A 10 µF bulk with 2 nH and a 100 nF ceramic with 15 mΩ total ESR gives

$f_{ar}=\frac{1}{2\pi\sqrt{(2\times10^{-9})(100\times10^{-9})}}=11.25\,\text{MHz},$

$Z_{peak}\approx\frac{2\times10^{-9}}{(100\times10^{-9})(0.015)}=1.33\,\Omega.$

That is far above a 0.2 Ω target. Adding more ceramic capacitance lowers the anti-resonance frequency but does not necessarily lower the peak; adding ESR or an intermediate capacitor does.

### 2.4 Plane capacitance and spreading inductance

A power/ground plane pair with area $A$, dielectric thickness $d$, and relative permittivity $\varepsilon_r$ has

$C_{plane}=\varepsilon_0\varepsilon_r\frac{A}{d}.$

For $A=10\,\text{cm}^2=1\times10^{-3}\,\text{m}^2$, $d=0.1\,\text{mm}=1\times10^{-4}\,\text{m}$, $\varepsilon_r=4.2$:

$C_{plane}=(8.854\times10^{-12})(4.2)\frac{1\times10^{-3}}{1\times10^{-4}}=372\,\text{pF}.$

At 100 MHz, that is

$|Z|=\frac{1}{2\pi(100\times10^6)(372\times10^{-12})}=4.28\,\Omega.$

The plane pair alone is not a low-impedance PDN at 100 MHz; it is a high-frequency supplement with very low spreading inductance. The ceramic capacitors do the mid-band work; the plane pair and package do the highest-frequency work.

The spreading inductance of a plane pair is roughly $L_{spread}\approx\mu_0 d/(2\pi)$ per unit length scale; the exact value depends on the via pattern and the plane shape. The practical rule is: keep the capacitor via pair close to the IC power/ground via pair, and keep the plane pair continuous under the load.

### 2.5 Stackup and capacitor selection

A useful 4-layer stackup for a mixed-signal board is:

```
L1: signal / components
L2: ground plane
L3: power plane
L4: signal / components
```

The L2–L3 dielectric is thin (0.1–0.2 mm) for plane capacitance and a tight power/ground loop. The outer signal layers use the adjacent plane as a reference. A 6-layer board can add a second ground and a second power plane for more routing and better isolation.

Capacitor selection is not just capacitance:

- **Dielectric:** C0G/NP0 is stable; X7R is a good bypass; X5R has more voltage/temperature loss; Y5V is poor for timing and filters.
- **DC bias:** a 10 µF 6.3 V X5R at 5 V may be only 3–5 µF. Use the vendor's bias curve.
- **Temperature and aging:** capacitance falls at temperature extremes and ages with time; the datasheet's tolerance is at 25 °C, not at 85 °C.
- **ESR/ESL:** a low-ESR ceramic is good for bypass but can create a high anti-resonance with a bulk capacitor; a controlled ESR or a damping network may be needed.
- **Ripple current:** the RMS current through the capacitor causes $I^2R$ heating; check the ripple rating at the actual frequency and temperature.

**Assumptions:** the capacitors are linear; the ESL/ESR are constant over the frequency range; the plane pair is ideal; the load current is a defined step. At very high frequency, the package and die capacitance dominate, and a 3D electromagnetic model is the right tool.

---

## 3. Worked numerical example

### 3.1 The target

**Given:** 3.3 V rail, 1 A load step, 0.2 V allowed droop, target range 100 kHz–100 MHz.

$Z_{target}=\frac{0.2}{1}=0.20\,\Omega.$

### 3.2 A single 10 µF + 100 nF pair

The first design uses a 10 µF bulk capacitor with 2 nH loop inductance, 5 mΩ ESR, and a 100 nF ceramic with 0.5 nH loop inductance, 10 mΩ ESR. The AC impedance sweep gives:

- 100 kHz: **0.1564 Ω**
- 1 MHz: **0.00601 Ω**
- 10.116 MHz: **1.055 Ω** (anti-resonance peak)
- 100 MHz: **0.2412 Ω**

The peak is 5× the target. The transient bench applies a 1 A step with a 1 ns edge and a 100 ns pulse:

- Minimum during the pulse: **−0.4098 V** at 11 ns
- Minimum during recovery: **−0.4258 V** at 211 ns
- Maximum overshoot: **+0.3819 V**

The fast edge sees the loop inductance; the 100 nF capacitor cannot hold the rail because its 0.5 nH loop and the 10 µF's 2 nH loop create a large $L\,di/dt$. The design fails both the AC and the transient target.

Hand check of the anti-resonance:

$f_{ar}=\frac{1}{2\pi\sqrt{(2\times10^{-9})(100\times10^{-9})}}=11.25\,\text{MHz}.$

$Z_{peak}\approx\frac{2\times10^{-9}}{(100\times10^{-9})(0.015)}=1.33\,\Omega.$

The simulation's 1.055 Ω at 10.116 MHz is the same physics; the difference comes from the ceramic ESL and the exact resonance.

### 3.3 Four 100 nF capacitors in parallel

The second design keeps the 10 µF bulk and replaces the single 100 nF with four 100 nF capacitors, each with 0.5 nH and 10 mΩ. The effective ceramic ESL is about 0.125 nH and the effective capacitance is 400 nF. The AC sweep gives:

- 100 kHz: **0.1520 Ω**
- 1 MHz: **0.00597 Ω**
- 5.559 MHz: **0.6022 Ω** (anti-resonance peak)
- 10 MHz: **0.0430 Ω**
- 100 MHz: **0.0704 Ω**

The transient droop improves dramatically:

- Minimum during the pulse: **−0.1210 V** at 11 ns
- Minimum during recovery: **−0.1722 V** at 211 ns
- Maximum overshoot: **+0.1246 V**

The four capacitors lower the high-frequency loop inductance, so the 1 ns edge no longer produces a half-volt spike. But the AC peak is still 0.602 Ω at 5.56 MHz, three times the target. The anti-resonance moved down because the ceramic capacitance increased:

$f_{ar}\approx\frac{1}{2\pi\sqrt{(2\times10^{-9})(400\times10^{-9})}}=5.63\,\text{MHz}.$

$Z_{peak}\approx\frac{2\times10^{-9}}{(400\times10^{-9})(0.015)}=0.333\,\Omega.$

The simulation's 0.602 Ω is higher than the simple estimate because the ceramic ESL and the exact branch impedances matter. The lesson: more ceramic capacitance helps the edge but can move the anti-resonance into a worse frequency band.

### 3.4 Damping the anti-resonance with bulk ESR

The third design keeps the four 100 nF capacitors and changes the 10 µF bulk ESR from 5 mΩ to 100 mΩ. This is a realistic polymer/electrolytic bulk value, and it damps the parallel resonance. The AC sweep gives:

- 100 kHz: **0.1797 Ω** (the maximum in the target range)
- 1 MHz: **0.0961 Ω**
- 3.548 MHz: **0.0953 Ω**
- 5.559 MHz: **0.0790 Ω**
- 10 MHz: **0.0370 Ω**
- 100 MHz: **0.0704 Ω**

The peak is now below 0.2 Ω across 100 kHz–100 MHz. The transient results are:

- Minimum during the pulse: **−0.1213 V** at 11 ns
- Minimum during recovery: **−0.1243 V** at 211 ns
- Maximum overshoot: **+0.0127 V**

The design meets the target, but just barely at 100 kHz. The bulk ESR raises the low-frequency impedance; below 100 kHz, the regulator must carry the load. If the regulator's loop bandwidth is lower than 100 kHz, the target range must start lower, and the 10 µF/100 mΩ branch may not be enough. The target is a system specification, not a capacitor specification.

### 3.5 What the numbers mean

The single 10 µF + 100 nF pair is not a bad design because the capacitors are wrong; it is a bad design because the **loop inductance** and the **anti-resonance** are wrong for the target. The four 100 nF capacitors fix the edge but expose the mid-band peak. The bulk ESR fixes the peak but costs low-frequency impedance. A real design may use:

- A bulk capacitor with a known ESR (polymer or electrolytic) for damping.
- Several ceramic capacitors in parallel, placed with via pairs.
- A thin power/ground plane pair for the highest frequencies.
- A regulator with enough loop bandwidth and output capacitance.
- A load-specific target: a 1.2 V core rail may allow 30 mV, not 200 mV; the target is tighter.

---

## 4. Circuit

### 4.1 PDN impedance bench

A 1 A AC current source injects current into the rail node; the voltage at the node is the impedance in ohms. The 1 GΩ resistor gives the node a DC path for the simulator; it is negligible above 1 Hz.

```
Iac 1 A ──→ p ──┬── Cbulk 10 µF ── ESR ── ESL ── GND
                 │
                 ├── Ccer 100 nF ── ESR ── ESL ── GND
                 │
                 └── Rdc 1 GΩ ── GND
```

**Netlist (`../embedded_sim/lesson08_pdn.cir`):**

```ngspice
* Lesson 8: PDN impedance, 10 uF bulk + 100 nF ceramic
I1 0 p AC 1
Rdc p 0 1G
Cb p nb 10u
Rb nb nb2 5m
Lb nb2 0 2n
Cc p nc 100n
Rc nc nc2 10m
Lc nc2 0 0.5n

.control
ac dec 200 1k 100Meg
setplot ac1
wrdata lesson08_pdn.txt v(p)
.endc
.end
```

![Schematic — Lesson 8: PDN impedance, 10 uF bulk + 100 nF ceramic](../figures/lesson-8-pdn-impedance-10-uf-bulk-100-nf-ceramic.png)

![Waveform — Lesson 8: PDN impedance, 10 uF bulk + 100 nF ceramic](../graphs/lesson08_pdn.png)

The four-ceramic version repeats the `Cc/Rc/Lc` branch four times and writes `lesson08_pdn_4x.txt`. The damped version changes `Rb` to `100m` and writes `lesson08_pdn_4x_esr.txt`.

### 4.2 PDN transient bench

The transient bench uses a 1 A current sink with a 1 ns edge and a 100 ns pulse. The capacitor network is the same; the voltage at `p` is the rail droop.

```
Iload 0→1 A ── p ──┬── Cbulk ── ESR ── ESL ── GND
                    ├── Ccer  ── ESR ── ESL ── GND
                    └── ...
```

**Netlist (`../embedded_sim/lesson08_pdn_tran.cir`):**

```ngspice
* Lesson 8: PDN transient, 1 A 100 ns pulse, 10 uF + 100 nF
Iload p 0 PULSE(0 1 10n 1n 1n 100n 200n)
Cb p nb 10u
Rb nb nb2 5m
Lb nb2 0 2n
Cc p nc 100n
Rc nc nc2 10m
Lc nc2 0 0.5n

.control
tran 0.05n 250n
setplot tran1
wrdata lesson08_pdn_tran.txt v(p) i(Lb) i(Lc)
.endc
.end
```

![Schematic — Lesson 8: PDN transient, 1 A 100 ns pulse, 10 uF + 100 nF](../figures/lesson-8-pdn-transient-1-a-100-ns-pulse-10-uf-100-nf.png)

![Waveform — Lesson 8: PDN transient, 1 A 100 ns pulse, 10 uF + 100 nF](../graphs/lesson08_pdn_tran.png)

The four-ceramic and damped variants use the same pattern: repeat the ceramic branch four times, and change `Rb` to `100m` for the damped case. The output files are `lesson08_pdn_tran_4x.txt` and `lesson08_pdn_tran_4x_esr.txt`.

**Why a current sink, not a resistor?** A load step is a current demand; a resistor would change its current as the rail droops and hide the effect. The ideal current sink is a worst-case first-order model. A real load has a finite edge, a package, and a minimum operating voltage; the transient bench is a starting point, not a full load model.

---

## 5. Analysis commands

Run all three impedance sweeps:

```bash
cd embedded_sim
ngspice -b lesson08_pdn.cir > lesson08_pdn.log 2>&1
ngspice -b lesson08_pdn_4x.cir > lesson08_pdn_4x.log 2>&1
ngspice -b lesson08_pdn_4x_esr.cir > lesson08_pdn_4x_esr.log 2>&1
```

Plot the impedance and find the maximum in the target band:

```python
import numpy as np
import matplotlib.pyplot as plt

for fn, label in [
    ("lesson08_pdn.txt", "10 uF + 100 nF"),
    ("lesson08_pdn_4x.txt", "10 uF + 4x 100 nF"),
    ("lesson08_pdn_4x_esr.txt", "10 uF 100 mOhm + 4x 100 nF"),
]:
    d = np.loadtxt(fn)
    f = d[:, 0]
    z = np.abs(d[:, 1] + 1j * d[:, 2])
    m = (f >= 1e5) & (f <= 1e8)
    i = np.where(m)[0][z[m].argmax()]
    print(fn, "max", z[i], "ohm at", f[i], "Hz")
    plt.loglog(f, z, label=label)

plt.axhline(0.2, color="k", linestyle="--", label="target 0.2 ohm")
plt.xlabel("Frequency (Hz)")
plt.ylabel("|Z| (ohm)")
plt.legend()
plt.grid(True, which="both", alpha=0.3)
plt.savefig("lesson08_pdn.png", dpi=150)
plt.show()
```

Run the transient benches:

```bash
ngspice -b lesson08_pdn_tran.cir > lesson08_pdn_tran.log 2>&1
ngspice -b lesson08_pdn_tran_4x.cir > lesson08_pdn_tran_4x.log 2>&1
ngspice -b lesson08_pdn_tran_4x_esr.cir > lesson08_pdn_tran_4x_esr.log 2>&1
```

Measure the droop during the pulse and the recovery ringing:

```python
import numpy as np

for fn in [
    "lesson08_pdn_tran.txt",
    "lesson08_pdn_tran_4x.txt",
    "lesson08_pdn_tran_4x_esr.txt",
]:
    d = np.loadtxt(fn)
    t = d[:, 0]
    v = d[:, 1]
    m = (t > 10e-9) & (t < 110e-9)
    print(fn, "min during pulse", v[m].min(), "V")
    print("  min overall", v.min(), "V, max", v.max(), "V")
```

> **Trap to avoid:** a 100 nF capacitor does not “short” high frequencies to ground. Its impedance bottoms at its self-resonance and then rises inductively. The PCB loop, not the capacitor label, sets the high-frequency impedance.

> **Trap to avoid:** adding a second capacitor value can create an anti-resonance. A 10 µF + 100 nF pair can have a higher impedance at a few MHz than either capacitor alone. Simulate or measure the network; do not assume that more values are always better.

> **Trap to avoid:** a low-ESR capacitor is not always better. Low ESR gives a high anti-resonance peak when it is parallel with another capacitor. Damping—controlled ESR, a series resistor, or a suitable bulk capacitor—may be required.

> **Trap to avoid:** a 10 µF X5R capacitor at 5 V DC bias may be only 3–5 µF. The nameplate value is measured at 0 V and 25 °C. Use the vendor's bias and temperature curves.

> **Trap to avoid:** the target impedance is not a DC requirement. Below the regulator's loop bandwidth, the regulator controls the rail. Above the highest load frequency, the die and package control it. The PDN target applies only in the band where the load can beat the regulator.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---|---|---|---|
| Target impedance | 0.20 Ω | — | — | $0.2\,\text{V}/1\,\text{A}$ |
| Single pair, 100 kHz | 0.159 Ω (10 µF) | 0.1564 Ω | 2% | Capacitor impedance |
| Single pair, anti-resonance | 11.25 MHz, 1.33 Ω | 10.116 MHz, 1.055 Ω | 10–20% | ESL, ESR, exact resonance |
| Single pair, 100 MHz | — | 0.2412 Ω | — | Bulk/ceramic ESL |
| Single pair, transient droop | — | −0.4098 V | — | 0.5 nH ceramic loop |
| 4× ceramic, anti-resonance | 5.63 MHz, 0.333 Ω | 5.559 MHz, 0.602 Ω | 80% | Ceramic ESL and branch detail |
| 4× ceramic, transient droop | — | −0.1210 V | — | Lower effective ESL |
| 4× ceramic, 100 MHz | — | 0.0704 Ω | — | Four parallel branches |
| Damped bulk, max in band | 0.045 Ω (simple estimate) | 0.1797 Ω at 100 kHz | — | Bulk ESR dominates at low frequency |
| Damped bulk, transient droop | — | −0.1213 V | — | Ceramics handle the edge |
| Damped bulk, recovery | — | −0.1243 V | — | Damping reduces ringing |
| Plane capacitance, 10 cm² | 372 pF | — | — | $\varepsilon_0\varepsilon_rA/d$ |
| Plane impedance at 100 MHz | 4.28 Ω | — | — | $1/(\omega C)$ |
| 10 µF SRF with 2 nH | 1.125 MHz | — | — | $1/(2\pi\sqrt{LC})$ |
| 100 nF SRF with 0.5 nH | 22.5 MHz | — | — | $1/(2\pi\sqrt{LC})$ |

> **Trap to avoid:** the simple anti-resonance estimate is a sanity check, not a design tool. It assumes a two-branch network with constant L, C, and R. A real PDN has many branches, frequency-dependent ESR, and plane spreading inductance. Use the simulation and the vendor's models for the final check.

---

## 7. Numericals to solve

1. **1.2 V core rail.** A 1.2 V rail has a 5 A load step and allows 3% droop. Calculate $Z_{target}$. If the load step has a 1 ns edge and a 1 µs duration, what bulk capacitance is needed for the slow droop alone? What does that tell you about the capacitor bank?

2. **3.3 V, 2 A.** A 3.3 V rail allows 0.15 V droop for a 2 A step. Calculate $Z_{target}$. A 100 µF bulk capacitor has 5 mΩ ESR and 2 nH ESL; a 100 nF ceramic has 10 mΩ and 0.5 nH. Estimate the anti-resonance frequency and the peak impedance. Is the design likely to pass?

3. **Anti-resonance.** A 4.7 µF bulk capacitor has 2 nH; a 100 nF ceramic has 0.5 nH. The total ESR is 20 mΩ. Calculate the anti-resonance frequency and the peak impedance using the two-branch estimate. What happens if the bulk ESR rises to 200 mΩ?

4. **Via inductance.** Four vias, each 0.8 nH, are placed in parallel. A 2 A current steps in 5 ns. Calculate the effective inductance and the inductive voltage. Compare with a single via. What layout change would reduce the spike further?

5. **Plane capacitance.** A power/ground plane pair has an area of 20 cm², a dielectric thickness of 0.1 mm, and $\varepsilon_r=4.2$. Calculate the plane capacitance. What is its impedance at 50 MHz? Is it enough to meet a 0.1 Ω target at 50 MHz by itself?

6. **MLCC derating.** A 22 µF 6.3 V X5R capacitor loses 60% of its capacitance at 5 V bias. What is the effective capacitance? If it supplies a 2 A load step for 1 µs, what is the droop? What do you do to meet a 0.1 V target?

7. **Target impedance.** A 1.8 V rail has a 3 A step and allows 2% droop. Calculate $Z_{target}$. If the regulator's loop bandwidth is 50 kHz, over what frequency range must the PDN meet the target? What capacitor network would you start with?

8. **Capacitor placement.** A capacitor is 10 mm from the IC, with a 1 nH/mm trace and a 0.7 nH via pair. Estimate the loop inductance. At 50 MHz, what is the impedance? If the capacitor is moved to 2 mm, what is the new impedance? What does that do to a 1 A/2 ns edge?

**Selected checks:**

- (1) $Z_{target}=0.036/5=7.2\,\text{m}\Omega$. For 5 A for 1 µs with 3% of 1.2 V = 36 mV, $C=I\Delta t/\Delta V=5\times10^{-6}/0.036=139\,\mu\text{F}$; the bulk bank is large, and the ceramics handle the edge.
- (2) $Z_{target}=0.15/2=75\,\text{m}\Omega$. $f_{ar}=1/(2\pi\sqrt{2\,\text{nH}\cdot100\,\text{nF}})=11.25\,\text{MHz}$; $Z_{peak}\approx2\,\text{nH}/(100\,\text{nF}\cdot0.015)=1.33\,\Omega$; likely fails without damping.
- (3) $f_{ar}=1/(2\pi\sqrt{2\,\text{nH}\cdot100\,\text{nF}})=11.25\,\text{MHz}$; $Z_{peak}\approx2\,\text{nH}/(100\,\text{nF}\cdot0.020)=1.0\,\Omega$. At 200 mΩ, the peak estimate falls to 0.1 Ω, but the low-frequency impedance rises; check the whole band.
- (4) Four 0.8 nH vias in parallel: 0.2 nH; $V=0.2\,\text{nH}\cdot2\,\text{A}/5\,\text{ns}=0.08\,\text{V}$. One via: 0.32 V. Use a via array and a copper pour.
- (5) $C=8.854\times10^{-12}\cdot4.2\cdot2\times10^{-3}/1\times10^{-4}=744\,\text{pF}$; at 50 MHz, $|Z|=1/(2\pi\cdot50\,\text{MHz}\cdot744\,\text{pF})=4.28\,\Omega$; not enough alone.
- (6) Effective $C=22\,\mu\text{F}\cdot0.4=8.8\,\mu\text{F}$; droop $=2\,\text{A}\cdot1\,\mu\text{s}/8.8\,\mu\text{F}=0.227\,\text{V}$; use more capacitance or a lower-bias dielectric.
- (7) $Z_{target}=0.036/3=12\,\text{m}\Omega$; from 50 kHz to the highest load frequency. Start with a polymer bulk, several ceramics, and a thin plane pair; simulate before layout.
- (8) $L=10(1)+0.7=10.7\,\text{nH}$; at 50 MHz, $|Z|=2\pi(50\,\text{MHz})(10.7\,\text{nH})=3.36\,\Omega$. At 2 mm: $L=2.7\,\text{nH}$, $|Z|=0.85\,\Omega$. The 1 A/2 ns edge sees $L\,di/dt=5.35\,\text{V}$ vs 1.35 V—both bad; use via-in-pad and a plane.

---

## Errata and traps

- **The AC current-source bench measures the impedance of the network, not the regulator's closed-loop output impedance.** The target applies above the regulator's loop bandwidth. Below that, the regulator's control loop and output capacitance set the rail.
- **The 10 µF bulk capacitor with 5 mΩ ESR is a ceramic-like model.** A real 10 µF ceramic has low ESR and can create a high anti-resonance with a 100 nF ceramic. A polymer or electrolytic bulk capacitor has higher ESR, which damps the peak but raises the low-frequency impedance.
- **The transient current sink is ideal.** A real load has a finite edge, a package, and a minimum operating voltage; the current may fold back as the rail droops. Use the load's model or measure it.
- **The anti-resonance formula assumes a simple two-branch network.** A real PDN has many capacitors, frequency-dependent ESR, plane spreading inductance, and package parasitics. The formula is a sanity check, not a substitute for a simulation or an impedance measurement.
- **The four ceramic capacitors are ideal parallel branches.** In a real layout, they have different via lengths and see different plane impedances; current sharing is not perfect. Place them symmetrically and use via pairs.
- **The plane capacitance is small.** A 372 pF plane pair is not a bulk capacitor; it is a high-frequency supplement. Do not use it to justify removing the ceramics.
- **The MLCC derating example is generic.** The actual loss depends on the dielectric, the case size, the voltage rating, and the vendor. Use the vendor's bias curve, not a rule of thumb.

---

**Next:** Lesson 9 turns to the discontinuities that ruin a 50 Ω trace: stubs, vias, crosstalk, and differential pairs. Lesson 10 closes the PCB foundation with EMC, ESD, creepage, clearance, stackup, and DFM.
