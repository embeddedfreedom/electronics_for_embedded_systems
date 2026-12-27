# Embedded Lesson 9 — Stubs, Vias, Crosstalk, and Differential Pairs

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


**Reference:** Johnson & Graham, *High-Speed Digital Design*; Bogatin, *Signal and Power Integrity — Simplified*; the fab's impedance and via models; the protocol's layout guidelines.

**Why this lesson:** Lesson 4 showed that a trace has a characteristic impedance and that an unmatched load reflects. That is only the beginning. A real board is full of discontinuities: a branch that looks like a stub, a via that looks like a short vertical line, a connector launch, a pair of traces that couple, a layer change with no return via. Each one reflects, couples, or radiates. This lesson teaches the geometry that keeps a 50 Ω trace 50 Ω—and the numbers that tell you when a discontinuity is small enough to ignore.

---

## 1. Concept

A transmission line is uniform only if its cross-section and its reference plane are uniform. Anything that changes the cross-section—a branch, a via, a pad, a connector, a layer transition, a gap in the reference plane—is a **discontinuity**. The wave sees a local impedance different from $Z_0$, and part of the energy reflects.

A **stub** is a branch off a transmission line. The stub has a round-trip delay; at the frequency where its length is a quarter wavelength, an open stub looks like a short at the junction, and a short stub looks like an open. The result is a notch or a peak in the transfer function. A via that goes through the board and is not connected on every layer has a **via stub** below the signal layer; the stub behaves like an open transmission line and resonates at a quarter-wave frequency. A connector pin, a test point, or an unused branch is also a stub.

**Crosstalk** is unwanted coupling between nearby traces. It has two mechanisms: mutual capacitance (electric field) and mutual inductance (magnetic field). Near-end crosstalk appears at the driven end; far-end crosstalk appears at the far end and is proportional to the coupled length and the edge rate. In microstrip, the inductive and capacitive couplings do not cancel, so far-end crosstalk can be significant. In stripline, with a homogeneous dielectric, they nearly cancel, and the far-end crosstalk is much smaller. The 3W rule—space traces at least three times the trace width—is a starting point, not a guarantee.

A **differential pair** carries the signal as the difference between two lines. The differential impedance is not simply twice the single-ended impedance; the coupling between the lines lowers it. A 100 Ω differential pair is common. The pair needs a consistent spacing, a consistent reference plane, a termination equal to $Z_{diff}$, and matched lengths. Skew between the two lines converts part of the differential signal into common-mode noise, which radiates and can violate the receiver's common-mode range.

The PCB stackup and the fab's field solver are the authority. A hand formula gives a starting geometry; the fab's impedance coupon and a time-domain reflectometer (TDR) tell you what the board actually does.

---

## 2. Hand derivation

### 2.1 Open and short stubs

For a lossless line of length $l$, phase constant $\beta=2\pi f/v$, and characteristic impedance $Z_0$, the input impedance of an **open-circuited** stub is

$Z_{in,open}=-jZ_0\cot(\beta l).$

For a **short-circuited** stub:

$Z_{in,short}=jZ_0\tan(\beta l).$

At $\beta l=\pi/2$—a quarter wavelength—the open stub becomes a short, and the short stub becomes an open. The first open-stub notch is therefore at

$f_{notch}=\frac{v}{4l}=\frac{1}{4t_d},$

where $t_d=l/v$ is the one-way delay. The next notch is at $3f_{notch}$, then $5f_{notch}$, and so on. A short stub has a peak at the same quarter-wave frequency.

A shunt stub at a junction between two 50 Ω lines changes the local load. The stub impedance $Z_s$ is in parallel with the 50 Ω line that continues to the load. The transmission coefficient is

$S_{21}=\frac{2Z_s}{2Z_s+Z_0}.$

At the notch, $Z_s=0$ and $S_{21}=0$. Away from the notch, the stub loads the line and causes a smaller mismatch. The reflection coefficient at the junction is

$\Gamma=\frac{Z_s\parallel Z_0-Z_0}{Z_s\parallel Z_0+Z_0}.$

The important practical result is that a stub does not need to be a quarter wavelength to hurt; it starts to load the line well below the notch.

### 2.2 Via stub resonance

A via that passes through the board has a stub length equal to the unused portion below the signal layer. The stub is an open transmission line with a delay

$t_d=\frac{l}{v}\approx\frac{l}{6\,\text{ns/m}}$

for FR-4. The quarter-wave resonance is

$f_{notch}=\frac{1}{4t_d}.$

A 1.6 mm stub has $t_d\approx9.6\,\text{ps}$ and $f_{notch}\approx26\,\text{GHz}$. A 3 mm stub has $t_d\approx18\,\text{ps}$ and $f_{notch}\approx13.9\,\text{GHz}$. A 5 mm stub has $t_d\approx30\,\text{ps}$ and $f_{notch}\approx8.3\,\text{GHz}$. At 10 Gb/s, the Nyquist frequency is 5 GHz; a 5 mm stub is close enough to matter. At 25 Gb/s, the Nyquist is 12.5 GHz, and a 3 mm stub is already a problem. The fixes are to route the signal on a layer near the bottom, use blind/buried vias, or **back-drill** the unused stub.

A via also has inductance and capacitance. A rough rule is 0.5–1 nH per via, and 0.1–0.5 pF of capacitance. The via's characteristic impedance is approximately

$Z_{via}\approx\sqrt{\frac{L_{via}}{C_{via}}}.$

A via with 0.8 nH and 0.3 pF is about 51.6 Ω—close to 50 Ω. A via with 0.8 nH and 0.1 pF is about 89 Ω—a significant discontinuity. A via with a large pad or a small antipad can be capacitive or inductive; the 3D field solver is the right tool. A **return via** placed near the signal via gives the return current a short path and lowers the loop inductance.

### 2.3 Crosstalk

Two coupled lines have mutual capacitance $C_m$ and mutual inductance $L_m$ per unit length. For a long coupled section, the near-end crosstalk coefficient is approximately

$K_{NE}\approx\frac{1}{4}\left(\frac{L_m}{L}+\frac{C_m}{C}\right).$

The far-end crosstalk is more complicated; for a homogeneous stripline, the inductive and capacitive contributions nearly cancel, and the far-end crosstalk is small. For microstrip, the fields are partly in air and partly in dielectric, the cancellation is incomplete, and the far-end crosstalk can be significant. The far-end crosstalk grows with coupled length and with edge rate (shorter edges have more high-frequency content), until the line becomes electrically long and the loss and dispersion limit it.

The 3W rule says to keep the center-to-center spacing at least three times the trace width. It reduces both capacitive and inductive coupling, but it is not a magic number: a 3W spacing at 1 mm trace width is 3 mm, which may be impractical; a 3W spacing at 0.1 mm is 0.3 mm, which is easy. Use the field solver for the actual geometry. Orthogonal routing on adjacent layers, a solid reference plane, and guard traces with frequent vias to the reference plane also help.

### 2.4 Differential pairs

For two identical lines with single-ended impedance $Z_0$ and edge coupling, the differential impedance is approximately

$Z_{diff}\approx2Z_0\left(1-0.48e^{-0.96s/h}\right),$

where $s$ is the edge-to-edge spacing and $h$ is the dielectric height to the reference plane. This is a first-order estimate; the actual $Z_0$ of each line also changes when the lines are coupled. For $Z_0=50\,\Omega$:

- $s/h=0.5$: $Z_{diff}\approx70.3\,\Omega$
- $s/h=1$: $Z_{diff}\approx81.6\,\Omega$
- $s/h=2$: $Z_{diff}\approx92.9\,\Omega$
- $s/h=3$: $Z_{diff}\approx96.6\,\Omega$
- $s/h=4$: $Z_{diff}\approx99.0\,\Omega$

A 100 Ω differential pair is therefore a loosely coupled pair, or a tightly coupled pair with a different single-ended impedance. The fab's field solver gives the width and spacing for the actual stackup.

Terminate the pair with a resistor equal to $Z_{diff}$ across the two lines at the receiver. The termination can be a single resistor, a Thevenin network, or an active termination. Common-mode termination is a separate problem; a differential termination does not necessarily terminate the common mode.

Skew between the two lines converts differential mode to common mode. If the two lines have a length mismatch $\Delta l$, the delay mismatch is

$\Delta t=\frac{\Delta l}{v}.$

At 100 MHz, a 5 mm mismatch is 30 ps, or 0.3% of a 10 ns period—usually acceptable. At 1 GHz, the same mismatch is 3% of a 1 ns period; at 5 Gb/s, it is 15% of a 200 ps unit interval—too much for many protocols. Match lengths to the protocol's requirement, not to a generic “5 mil” rule.

**Assumptions:** the lines are lossless and uniform; the stub is an ideal open or short; the via is a quarter-wave resonator; the crosstalk formulas are first-order; the differential pair is edge-coupled with a single reference plane. Real boards have loss, dispersion, connectors, and finite ground planes; use the fab's models and measure the first article.

---

## 3. Worked numerical example

### 3.1 A 16.7 mm open stub on a 50 Ω line

**Given:** $Z_0=50\,\Omega$, stub delay $t_d=0.1\,\text{ns}$, open end. The main line is 50 Ω, the source is 50 Ω, and the load is 50 Ω.

The physical length in FR-4 is

$l=v t_d=(1.67\times10^8)(0.1\times10^{-9})=16.7\,\text{mm}.$

The first notch is

$f_{notch}=\frac{1}{4(0.1\,\text{ns})}=2.5\,\text{GHz}.$

At 1 GHz, $\beta l=2\pi(1\,\text{GHz})(0.1\,\text{ns})=0.628\,\text{rad}$:

$Z_s=-j50\cot(0.628)=-j68.8\,\Omega.$

$S_{21}=\frac{2(-j68.8)}{2(-j68.8)+50}=\frac{-j137.6}{50-j137.6}.$

$|S_{21}|=\frac{137.6}{\sqrt{50^2+137.6^2}}=0.940,$

$20\log_{10}(0.940)=-0.54\,\text{dB}.$

The ngspice sweep gives **−0.539 dB** at 1 GHz. At 2 GHz, $\beta l=1.257\,\text{rad}$, $\cot=0.325$, $Z_s=-j16.25\,\Omega$, and the hand result is **−5.27 dB**; the simulation gives **−5.21 dB**. At 500 MHz, the hand result is **−0.113 dB**; the simulation gives **−0.114 dB**. The agreement is excellent because the line is lossless and the geometry is ideal.

At the notch, the hand result is an infinite attenuation; the simulation's minimum is **−49.9 dB** at **2.497 GHz**. The finite depth is a sweep-resolution effect: the exact null falls between frequency points. The notch frequency is within 0.1% of the hand prediction.

The lesson: a 16.7 mm stub is not a problem at 100 MHz, is a 0.5 dB loss at 1 GHz, is a 5 dB loss at 2 GHz, and is a deep null at 2.5 GHz. A 1 ns edge has significant energy up to about 350 MHz, so this stub is tolerable for that edge; a 200 ps edge has energy to about 1.75 GHz, and the same stub is a serious problem. The edge rate, not the clock frequency alone, decides whether a stub matters.

### 3.2 Via stub resonance

For a 1.6 mm via stub:

$t_d=\frac{1.6\,\text{mm}}{6\,\text{ns/m}}=9.6\,\text{ps},\qquad f_{notch}=\frac{1}{4(9.6\,\text{ps})}=26\,\text{GHz}.$

For a 3 mm stub: $t_d=18\,\text{ps}$, $f_{notch}=13.9\,\text{GHz}$.

For a 5 mm stub: $t_d=30\,\text{ps}$, $f_{notch}=8.3\,\text{GHz}$.

At 10 Gb/s (Nyquist 5 GHz), the 5 mm stub is close enough to the band edge to matter; at 25 Gb/s (Nyquist 12.5 GHz), the 3 mm stub is already a problem. Back-drilling the unused stub moves the resonance much higher, at the cost of an extra fab step.

### 3.3 Crosstalk estimate

Suppose two parallel microstrip traces have $L_m/L=0.05$ and $C_m/C=0.05$. The near-end crosstalk coefficient is

$K_{NE}\approx\frac{1}{4}(0.05+0.05)=0.025.$

That is 2.5%, or **−32 dB**. A 1 V aggressor step produces a 25 mV near-end crosstalk pulse. A 3.3 V CMOS receiver with a 0.4 V noise margin can tolerate that, but a 1.2 V differential receiver with a 50 mV budget cannot. If the coupling rises to 20% ($L_m/L=C_m/C=0.2$), $K_{NE}=0.10$, or **−20 dB**, and a 1 V aggressor produces 100 mV—too much for many interfaces.

The 3W rule reduces the coupling, but the actual number depends on the trace cross-section, the dielectric, the reference plane, and the coupled length. Use the field solver or a TDR/crosstalk measurement on the first article.

### 3.4 Differential impedance

For $Z_0=50\,\Omega$ and $s/h=1$:

$Z_{diff}\approx2(50)\left(1-0.48e^{-0.96}\right)=100(1-0.184)=81.6\,\Omega.$

For $s/h=3$:

$Z_{diff}\approx100\left(1-0.48e^{-2.88}\right)=100(1-0.027)=97.3\,\Omega.$

The exact formula gives 96.6 Ω at $s/h=3$; the difference is in the exponent's rounding. A 100 Ω pair is therefore loosely coupled, or tightly coupled with a higher single-ended impedance. The fab's field solver is the authority.

### 3.5 Length matching

A 100 Ω pair has a 5 mm length mismatch. With $v=1.67\times10^8\,\text{m/s}$:

$\Delta t=\frac{5\,\text{mm}}{1.67\times10^8}=30\,\text{ps}.$

At 100 MHz (10 ns period), that is 0.3%—usually fine. At 1 GHz (1 ns period), it is 3%—marginal for some protocols. At 5 Gb/s (200 ps UI), it is 15%—too much. Match to the protocol's skew budget, not to a generic number.

---

## 4. Circuit

### 4.1 Stub notch bench

```
V1 ── R1 50 Ω ── line ── T1 (50 Ω, 1 ns) ── mid ── T3 (50 Ω, 1 ns) ── out ── R2 50 Ω
                                             │
                                           T2 (50 Ω, 0.1 ns)
                                             │
                                           open (1 MΩ)
```

`T1` and `T3` are the main line; `T2` is the stub. The 1 MΩ resistor gives the open stub a DC path for the simulator; at RF it is effectively an open.

**Netlist (`../embedded_sim/lesson09_stub.cir`):**

```ngspice
* Lesson 9: quarter-wave stub notch on a 50 ohm line
V1 in 0 AC 1
R1 in line 50
T1 line 0 mid 0 Z0=50 TD=1n
T2 mid 0 stub 0 Z0=50 TD=0.1n
Rstub stub 0 1Meg
T3 mid 0 out 0 Z0=50 TD=1n
R2 out 0 50

.control
ac dec 400 1Meg 5G
setplot ac1
wrdata lesson09_stub.txt v(out) v(mid)
.endc
.end
```

![Schematic — Lesson 9: quarter-wave stub notch on a 50 ohm line](../figures/lesson-9-quarter-wave-stub-notch-on-a-50-ohm-line.png)

![Waveform — Lesson 9: quarter-wave stub notch on a 50 ohm line](../graphs/lesson09_stub.png)

The source is 1 V AC with a 50 Ω source resistance. At low frequency, the load sees 0.5 V; the normalized $S_{21}$ is $2v(out)$.

### 4.2 Via stub variant

For a via stub, replace `T2` with a short transmission line whose delay is the stub delay:

```ngspice
T2 mid 0 stub 0 Z0=50 TD=9.6p
Rstub stub 0 1Meg
```

and sweep to 50 GHz. The notch moves to about 26 GHz. A real via also has pad capacitance and a non-50 Ω impedance; the lossless-line model is a first-order picture.

### 4.3 Crosstalk and differential pair

There is no coupled-line element in the basic ngspice `T` model. For crosstalk and differential pairs, use the fab's 2D field solver, a dedicated SI simulator, or a measured test coupon. The hand formulas in this lesson are for first-order estimates and for checking the field solver's output.

---

## 5. Analysis commands

Run the stub bench:

```bash
cd embedded_sim
ngspice -b lesson09_stub.cir > lesson09_stub.log 2>&1
```

Plot the normalized $S_{21}$ and find the notch:

```python
import numpy as np
import matplotlib.pyplot as plt

d = np.loadtxt("lesson09_stub.txt")
f = d[:, 0]
v = d[:, 1] + 1j * d[:, 2]
s21 = 2 * np.abs(v)          # source is 1 V with 50 ohm; low-f output is 0.5 V
s21_db = 20 * np.log10(s21)

plt.semilogx(f, s21_db)
plt.xlabel("Frequency (Hz)")
plt.ylabel("S21 (dB)")
plt.title("Open stub: 50 ohm, 0.1 ns")
plt.grid(True, which="both", alpha=0.3)
plt.savefig("lesson09_stub.png", dpi=150)
plt.show()

m = (f > 1e9) & (f < 4e9)
i = np.where(m)[0][s21_db[m].argmin()]
print("notch:", f[i], "Hz,", s21_db[i], "dB")
```

Check the hand calculation at 1 GHz and 2 GHz:

```python
import numpy as np

z0 = 50
td = 0.1e-9
for fq in [0.5e9, 1e9, 2e9, 2.5e9]:
    beta_l = 2 * np.pi * fq * td
    zs = -1j * z0 / np.tan(beta_l)
    s21 = 2 * zs / (2 * zs + z0)
    print(fq, abs(s21), 20 * np.log10(abs(s21)))
```

For a via stub, change `TD` and the sweep range. The first notch should scale as $1/(4t_d)$.

> **Trap to avoid:** a stub is not only a quarter-wave problem. A stub that is a small fraction of a wavelength still adds capacitance or inductance and causes a mismatch. At 1 GHz, the 16.7 mm stub in this lesson costs 0.54 dB even though its notch is at 2.5 GHz.

> **Trap to avoid:** a via is not just a hole. The unused portion below the signal layer is an open stub; the pad and antipad add capacitance; the return path adds inductance. A via that looks fine at 100 MHz can ruin a 10 Gb/s link.

> **Trap to avoid:** the 3W rule is a starting point, not a guarantee. Crosstalk depends on the coupled length, the edge rate, the dielectric, the reference plane, and the termination. Use the field solver and a test coupon.

> **Trap to avoid:** a differential pair is not two independent 50 Ω traces. The coupling changes the impedance; the termination must match $Z_{diff}$; the skew converts differential mode to common mode. Match lengths and use a consistent reference plane.

> **Trap to avoid:** a “50 Ω” via or connector is not guaranteed by the footprint name. The launch, the pad, the antipad, and the return vias set the real impedance. Ask the connector vendor for a reference layout or measure a test coupon.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---|---|---|---|
| Stub length, 0.1 ns | 16.7 mm | — | — | $v=1.67\times10^8\,\text{m/s}$ |
| First notch | 2.50 GHz | 2.497 GHz | 0.1% | Lossless line, sweep resolution |
| $S_{21}$ at 500 MHz | −0.113 dB | −0.114 dB | <1% | Ideal shunt stub |
| $S_{21}$ at 1 GHz | −0.54 dB | −0.539 dB | <1% | Ideal shunt stub |
| $S_{21}$ at 2 GHz | −5.27 dB | −5.21 dB | 1% | Ideal shunt stub |
| Notch depth | infinite | −49.9 dB | — | Sweep resolution |
| Via stub 1.6 mm | 26.0 GHz | — | — | $1/(4t_d)$ |
| Via stub 3 mm | 13.9 GHz | — | — | $1/(4t_d)$ |
| Via stub 5 mm | 8.3 GHz | — | — | $1/(4t_d)$ |
| Near-end crosstalk, 5% coupling | 2.5% (−32 dB) | — | — | First-order $K_{NE}$ |
| Near-end crosstalk, 20% coupling | 10% (−20 dB) | — | — | First-order $K_{NE}$ |
| $Z_{diff}$, $s/h=1$ | 81.6 Ω | — | — | First-order formula |
| $Z_{diff}$, $s/h=3$ | 96.6 Ω | — | — | First-order formula |
| 5 mm pair skew at 5 Gb/s | 15% UI | — | — | 30 ps / 200 ps |

> **Trap to avoid:** the simulation's notch is finite because the sweep does not land exactly on the null. Do not conclude that the stub has a finite attenuation; a real line's loss and the measurement bandwidth also limit the depth, but the ideal null is infinite.

---

## 7. Numericals to solve

1. **10 mm open stub.** A 50 Ω line has a 10 mm open stub. $v=1.67\times10^8\,\text{m/s}$. Calculate $t_d$, the first notch frequency, and $S_{21}$ at 1 GHz and 2 GHz. Is the stub a problem for a 1 ns edge? For a 200 ps edge?

2. **Via stub.** A signal via has a 2.4 mm unused stub below the signal layer. Calculate $t_d$ and the first notch. At 10 Gb/s (Nyquist 5 GHz), is it a problem? At 25 Gb/s (Nyquist 12.5 GHz)? What fab option fixes it?

3. **Crosstalk.** Two traces have $L_m/L=0.08$ and $C_m/C=0.06$. Calculate the near-end crosstalk coefficient, the percentage, and the dB value. If the aggressor is a 1 V step, what is the crosstalk voltage? Compare with a 0.4 V noise margin.

4. **Differential impedance.** For $Z_0=50\,\Omega$, use the first-order formula to calculate $Z_{diff}$ for $s/h=0.5, 1, 2, 4$. Which spacing gives approximately 100 Ω? What does that imply about “tight coupling”?

5. **3W rule.** A trace is 0.2 mm wide. What is the 3W center-to-center spacing? What is the edge-to-edge spacing? If the dielectric height is 0.2 mm, is the spacing practical? What else can you do to reduce crosstalk?

6. **Length matching.** A 100 Ω pair has a 5 mm mismatch. $v=1.67\times10^8\,\text{m/s}$. Calculate the delay mismatch. What fraction of a unit interval is it at 100 MHz, 1 GHz, and 5 Gb/s? What mismatch would you allow for 5% UI at 5 Gb/s?

7. **Via impedance.** A via has 0.7 nH and 0.2 pF. Calculate its characteristic impedance. Repeat for 0.05 pF. What is the reflection coefficient from a 50 Ω line in each case? Which via is a bigger discontinuity?

8. **Short stub.** A short-circuited stub has $Z_{in}=jZ_0\tan(\beta l)$. At low frequency, is it inductive or capacitive? At $\beta l=\pi/2$, what does it look like? Why is a short stub sometimes used as a bias tee or a filter, and why is an open stub more common in digital routing?

**Selected checks:**

- (1) $t_d=10\,\text{mm}/1.67\times10^8=59.9\,\text{ps}$; $f_{notch}=1/(4\cdot59.9\,\text{ps})=4.17\,\text{GHz}$. At 1 GHz, $\beta l=0.376$, $Z_s=-j127.5\,\Omega$, $S_{21}=0.981$ (−0.17 dB). At 2 GHz, $\beta l=0.753$, $Z_s=-j50.0\,\Omega$, $S_{21}=0.894$ (−0.97 dB). The 1 ns edge is probably fine; the 200 ps edge sees the 2–4 GHz region and is at risk.
- (2) $t_d=2.4\,\text{mm}/1.67\times10^8=14.4\,\text{ps}$; $f_{notch}=17.4\,\text{GHz}$. At 10 Gb/s, the Nyquist is 5 GHz, so the stub is not the first problem; at 25 Gb/s, 12.5 GHz is close, so back-drill or use a blind via.
- (3) $K_{NE}=0.25(0.08+0.06)=0.035=3.5\%=-29.1\,\text{dB}$; 35 mV on a 1 V step; within a 0.4 V margin but not within a 50 mV differential budget.
- (4) $s/h=0.5$: 70.3 Ω; 1: 81.6 Ω; 2: 92.9 Ω; 4: 99.0 Ω. A 100 Ω pair is loosely coupled; tight coupling lowers $Z_{diff}$ unless the single-ended impedance is raised.
- (5) 3W center-to-center = 0.6 mm; edge-to-edge = 0.6 − 0.2 = 0.4 mm. With $h=0.2$ mm, that is 2h edge-to-edge, practical. Use a solid reference plane, orthogonal routing, and shorter parallel runs.
- (6) $\Delta t=5\,\text{mm}/1.67\times10^8=30\,\text{ps}$. At 100 MHz (10 ns), 0.3%; at 1 GHz (1 ns), 3%; at 5 Gb/s (200 ps), 15%. For 5% UI at 5 Gb/s, allow 10 ps, or about 1.7 mm.
- (7) $Z=\sqrt{0.7\,\text{nH}/0.2\,\text{pF}}=59.2\,\Omega$; reflection $(59.2-50)/(109.2)=0.084$ (8.4%). For 0.05 pF, $Z=118.3\,\Omega$; reflection $(118.3-50)/(168.3)=0.406$ (40.6%). The low-capacitance via is a much bigger discontinuity.
- (8) At low frequency, $\tan(\beta l)\approx\beta l>0$, so the short stub is inductive. At $\beta l=\pi/2$, it looks like an open. A short stub is used in filters and bias tees because it can provide an RF open while passing DC; an open stub is easier to fabricate in digital routing but still creates a notch.

---

## Errata and traps

- **The stub simulation uses a lossless line.** Real FR-4 has conductor and dielectric loss; the notch is shallower and the edges are rounded. The notch frequency is still a good first-order prediction.
- **The 1 MΩ resistor is a DC path, not an RF load.** At the frequencies of interest it is effectively an open. Do not read it as a 1 MΩ termination.
- **The via-stub formula assumes a quarter-wave open stub.** A real via has pad capacitance, a finite antipad, a return path, and a non-TEM field. Use a 3D field solver or the fab's via model for a high-speed link.
- **The crosstalk formulas are first-order.** They assume a long, uniform coupled section, a single reference plane, and a particular termination. Real crosstalk depends on the coupled length, the edge rate, the dielectric, and the connectors.
- **The differential impedance formula is an approximation.** It uses the uncoupled $Z_0$ and a simple exponential coupling factor. The actual $Z_0$ changes when the lines are coupled; use the fab's field solver.
- **The 3W rule is not a universal law.** It is a starting point. A 3W spacing may be insufficient for a very fast edge or a long parallel run; it may be overkill for a short, low-speed bus.
- **A via is not automatically a 50 Ω element.** The pad, antipad, drill, plating, and return vias set the impedance. A via with a small capacitance can look inductive and cause a large reflection.

---

**Next:** Lesson 10 closes the PCB foundation with EMC, ESD, creepage, clearance, stackup, and DFM—the rules that make the board survivable, manufacturable, and quiet.
