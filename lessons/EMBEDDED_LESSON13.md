# Embedded Lesson 13 — Switched-Mode Supplies: Buck, Boost, and Magnetics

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


**Reference:** Erickson & Maksimović, *Fundamentals of Power Electronics*; Pressman, *Switching Power Supply Design*; inductor and capacitor datasheets; the controller's application note and loop-compensation guide.

**Why this lesson:** a linear regulator burns the difference between input and output. A switcher stores energy in an inductor and moves it in pulses, so it can be 90% efficient—or it can oscillate, saturate, radiate, and destroy the load. The difference is not the schematic symbol; it is the duty cycle, the inductor ripple, the saturation current, the output capacitor's ESR, the hot loop, and the feedback. This lesson builds the buck and boost from the inductor's volt-second balance.

---

## 1. Concept

### 1.1 The inductor is the energy-transfer element

A buck converter chops the input, applies the pulse to an inductor, and filters the result. In continuous conduction mode (CCM), the inductor current never reaches zero. The average inductor voltage over one switching period must be zero:

$\langle V_L\rangle=\frac{1}{T}\int_0^T V_L(t)\,dt=0.$

For a buck with high-side switch duty $D$:

- Switch on: $V_L=V_{in}-V_{out}$ for $DT$.
- Switch off: $V_L=-V_{out}$ for $(1-D)T$.

Therefore

$(V_{in}-V_{out})DT=V_{out}(1-D)T,$

so

$V_{out}=D V_{in}.$

For a boost:

- Switch on: $V_L=V_{in}$ for $DT$.
- Switch off: $V_L=V_{in}-V_{out}$ for $(1-D)T$.

Therefore

$V_{in}DT=(V_{out}-V_{in})(1-D)T,$

so

$V_{out}=\frac{V_{in}}{1-D}.$

These are ideal, CCM, lossless results. They are the starting point, not the final answer.

### 1.2 Ripple, peak current, and saturation

The inductor current ramps linearly:

$\Delta I_L=\frac{V_L}{L}\Delta t.$

For a buck:

$\Delta I_L=\frac{(V_{in}-V_{out})D}{L f_{sw}}=\frac{V_{out}(1-D)}{L f_{sw}}.$

For a boost:

$\Delta I_L=\frac{V_{in}D}{L f_{sw}}.$

The peak current is

$I_{L,pk}=I_{L,avg}+\frac{\Delta I_L}{2}.$

The inductor must not saturate at $I_{L,pk}$, including the transient and the startup current. A ferrite inductor's saturation current is where its inductance falls by 10–30%; a powdered-iron core soft-saturates more gradually. The datasheet's “rated current” is often a temperature-rise rating, not a saturation rating. Read both.

The CCM/DCM boundary is

$I_{out,boundary}=\frac{\Delta I_L}{2}$

for a buck. Below that, the converter enters discontinuous conduction mode (DCM), the duty-cycle relation changes, and the loop gain changes. A converter designed for CCM may have poor regulation at light load unless it is designed for DCM or forced CCM.

### 1.3 Output ripple and ESR

The output capacitor sees the inductor's ripple current. For a buck, the capacitive ripple is approximately

$\Delta V_{C}\approx\frac{\Delta I_L}{8 f_{sw}C_{out}}.$

The ESR ripple is

$\Delta V_{esr}\approx\Delta I_L R_{esr}.$

The total ripple is roughly the sum, but the ESR term often dominates at high switching frequency. For $\Delta I_L=0.84\,\text{A}$, $f=500\,\text{kHz}$, $C=47\,\mu\text{F}$, $R_{esr}=20\,\text{m}\Omega$:

$\Delta V_C=\frac{0.84}{8(500\,\text{k})(47\,\mu)}=4.5\,\text{mV},$

$\Delta V_{esr}=(0.84)(0.02)=16.8\,\text{mV}.$

The bench gives 16.8 mV—almost entirely ESR. Replacing the capacitor with a lower-ESR part or adding ceramic capacitance is the fix, not simply increasing the capacitance.

For a boost, the output capacitor current is discontinuous: it receives current only during the switch-off interval. The ripple is approximately

$\Delta V_{out}\approx\frac{I_{out}D}{f_{sw}C_{out}}+I_{out}R_{esr}.$

The output capacitor's rms current is much higher than in a buck, so the capacitor's ripple-current rating matters.

### 1.4 CCM, DCM, and the right-half-plane zero

A boost (and a buck-boost, and a flyback) has a right-half-plane (RHP) zero in its control-to-output transfer function:

$f_{RHP}\approx\frac{(1-D)^2R_{load}}{2\pi L}.$

The RHP zero adds phase lag without gain roll-off, so the loop cannot be made arbitrarily fast. For a 5 V → 12 V, 0.5 A boost with $L=47\,\mu\text{H}$ and $R=24\,\Omega$:

$f_{RHP}\approx\frac{(0.41)^2(24)}{2\pi(47\,\mu\text{H})}=13.7\,\text{kHz}.$

The crossover frequency should be well below this—typically one-fifth to one-third—or the loop will be sluggish or unstable. A buck has no RHP zero in CCM, which is one reason it is easier to compensate.

### 1.5 The hot loop

The high-$di/dt$ loop is the input capacitor → switch → diode/ground → input capacitor. In a buck, the switch node and the input capacitor form the hot loop. In a boost, the inductor → switch → ground loop and the output diode → output capacitor loop are both critical.

The loop's parasitic inductance creates voltage spikes:

$V_{spike}=L_{loop}\frac{di}{dt}.$

A 5 nH loop with a 2 A/10 ns edge gives 1 V; a 50 nH loop gives 10 V. The spike appears across the switch and the diode, not just in the EMI spectrum. Minimize the loop area, put the input capacitor directly across the switch and diode, and use a ground plane under the power stage.

### 1.6 Feedback and compensation

A voltage-mode buck controller compares the output to a reference and adjusts the duty cycle. The power stage has a double pole at

$f_{LC}=\frac{1}{2\pi\sqrt{LC}}$

and an ESR zero at

$f_{esr}=\frac{1}{2\pi R_{esr}C}.$

The compensator is usually a type-II or type-III network. The loop crossover should be well below the switching frequency—typically $f_{sw}/10$ to $f_{sw}/5$—and the phase margin should be at least 45°, preferably 60°.

Current-mode control senses the inductor current and uses it as an inner loop. It simplifies the compensation and improves line rejection, but it needs slope compensation above 50% duty to avoid subharmonic oscillation. A peak-current-mode converter at $D>0.5$ without slope compensation can alternate pulse widths—a stable but undesirable subharmonic limit cycle.

### 1.7 Losses

The main losses are:

- **Conduction:** $I_{rms}^2R_{DS(on)}$ in the switch, $I_{rms}V_F$ in the diode, and $I_{rms}^2R_L$ in the inductor.
- **Switching:** $\frac{1}{2}V I(t_r+t_f)f_{sw}$ in the switch, plus diode reverse recovery.
- **Gate drive:** $Q_gV_gf_{sw}$.
- **Core loss:** a function of flux density, frequency, and material.
- **Quiescent:** the controller's supply current.

A 24 V → 5 V, 2 A buck at 90% efficiency dissipates about 1.1 W. The inductor, switch, diode, and controller each take a share. The thermal design must spread that heat, not just calculate the junction temperature of one part.

---

## 2. Hand derivation

### 2.1 Buck duty and ripple

For $V_{in}=24\,\text{V}$, $V_{out}=5\,\text{V}$, ideal CCM:

$D=\frac{5}{24}=0.2083.$

The bench uses $D=0.22$ to compensate for the switch and diode drops. With $L=10\,\mu\text{H}$ and $f_{sw}=500\,\text{kHz}$:

$\Delta I_L=\frac{(24-5)(0.22)}{(10\,\mu\text{H})(500\,\text{kHz})}=0.836\,\text{A}.$

The average inductor current is the load current:

$I_{L,avg}=I_{out}=2.0\,\text{A}.$

The peak is

$I_{L,pk}=2.0+\frac{0.836}{2}=2.418\,\text{A}.$

The bench gives 2.448 A, close to the hand estimate. The output ripple is

$\Delta V_C=\frac{0.836}{8(500\,\text{k})(47\,\mu)}=4.45\,\text{mV},$

$\Delta V_{esr}=(0.836)(0.02)=16.7\,\text{mV}.$

The total is about 21 mV; the bench's 16.8 mV is dominated by ESR, and the capacitive term is partly cancelled by the phase of the current.

### 2.2 Inductor saturation proxy

If the inductor is changed to $2.2\,\mu\text{H}$:

$\Delta I_L=\frac{(19)(0.22)}{(2.2\,\mu)(500\,\text{k})}=3.8\,\text{A}.$

The peak becomes

$I_{L,pk}=2.0+\frac{3.8}{2}=3.9\,\text{A}.$

The bench gives 3.94 A. A 3 A-rated inductor would saturate; a 5 A-rated inductor would survive but with higher core loss and ripple. The output ripple rises from 16.8 mV to 75.3 mV because the larger current ripple increases the ESR term.

The saturation check is not just the steady-state peak. During a load step or startup, the inductor current can overshoot. The controller's current limit must trip before the inductor saturates, and the inductor's saturation current must be above the current limit plus margin.

### 2.3 Boost duty and ripple

For $V_{in}=5\,\text{V}$, $V_{out}=12\,\text{V}$:

$D=1-\frac{5}{12}=0.5833.$

The bench uses 0.59 to overcome losses. With $L=47\,\mu\text{H}$ and $f=500\,\text{kHz}$:

$\Delta I_L=\frac{(5)(0.59)}{(47\,\mu)(500\,\text{k})}=0.126\,\text{A}.$

The average inductor current is the input current:

$I_{L,avg}=\frac{I_{out}}{1-D}=\frac{0.5}{0.41}=1.22\,\text{A}.$

The peak is

$I_{L,pk}=1.22+\frac{0.126}{2}=1.28\,\text{A}.$

The bench gives an average of 1.209 A and a ripple of 0.129 A. The output voltage is 11.95 V, about 0.4% below the ideal 12 V, because of the diode and switch drops.

The output ripple is

$\Delta V_{out}\approx\frac{I_{out}D}{fC}+I_{out}R_{esr}=\frac{(0.5)(0.59)}{(500\,\text{k})(22\,\mu)}+(0.5)(0.02)=26.8\,\text{mV}+10\,\text{mV}=36.8\,\text{mV}.$

The bench's cycle-to-cycle ripple is about 50 mV, with some low-frequency envelope. The extra comes from the ESR and the discontinuous output current.

### 2.4 CCM boundary

For the buck, the boundary is

$I_{out,boundary}=\frac{\Delta I_L}{2}=\frac{0.836}{2}=0.418\,\text{A}.$

Below 0.42 A, the buck enters DCM. The output voltage rises for the same duty because the inductor current reaches zero before the next cycle. A controller that does not handle DCM will lose regulation at light load. The bench runs at 2 A, well into CCM.

For the boost, the boundary is

$I_{out,boundary}=\frac{\Delta I_L}{2}(1-D)=\frac{0.126}{2}(0.41)=0.026\,\text{A}.$

The boost stays in CCM down to about 26 mA output, so the 0.5 A bench is deeply in CCM.

### 2.5 RHP zero and crossover

The boost's RHP zero is at

$f_{RHP}=\frac{(1-D)^2R}{2\pi L}=\frac{(0.41)^2(24)}{2\pi(47\,\mu)}=13.7\,\text{kHz}.$

A crossover at 2 kHz gives a phase margin that includes the RHP zero's lag; a crossover at 20 kHz is beyond the zero and is likely unstable. The controller's datasheet will give a compensation procedure; use it, and verify with a load step.

### 2.6 Loss estimate

For the buck at 2 A:

- Switch conduction: $I_{rms}^2R_{DS(on)}$. With $D=0.22$ and $I_{rms}\approx I_{out}\sqrt{D}=0.94\,\text{A}$, $P=0.94^2(0.01)=8.8\,\text{mW}$.
- Diode conduction: $I_{out}(1-D)V_F=2(0.78)(0.5)=0.78\,\text{W}$ if $V_F=0.5\,\text{V}$.
- Inductor DCR: $I_{out}^2R_L=4(0.01)=40\,\text{mW}$.
- Switching: $0.5(24)(2)(t_r+t_f)(500\,\text{k})$. With 20 ns total, $P=0.24\,\text{W}$.
- Gate drive: $Q_gV_gf=10\,\text{nC}(10)(500\,\text{k})=50\,\text{mW}$.

The diode dominates. A synchronous buck replaces the diode with a low-side MOSFET and reduces the conduction loss, at the cost of dead-time and shoot-through management.

---

## 3. Worked numerical example

### 3.1 24 V → 5 V, 2 A buck

**Given:** $V_{in}=24\,\text{V}$, $V_{out}=5\,\text{V}$, $I_{out}=2\,\text{A}$, $f_{sw}=500\,\text{kHz}$, $L=10\,\mu\text{H}$, $C=47\,\mu\text{F}$, $R_{esr}=20\,\text{m}\Omega$, $D=0.22$.

| Quantity | Hand | Simulation | Notes |
|---|---:|---:|---|
| Duty cycle | 0.208 ideal | 0.22 used | Loss compensation |
| Output voltage | 5.00 V | 5.076 V | Switch/diode drops |
| Inductor ripple | 0.836 A | 0.837 A | $(V_{in}-V_{out})D/(Lf)$ |
| Peak inductor current | 2.42 A | 2.45 A | $I_{out}+\Delta I/2$ |
| Capacitive ripple | 4.45 mV | — | $\Delta I/(8fC)$ |
| ESR ripple | 16.7 mV | 16.8 mV total | ESR dominates |
| CCM boundary | 0.42 A | — | $\Delta I/2$ |
| Switch conduction | 8.8 mW | — | $I_{rms}^2R_{ds}$ |
| Diode conduction | 0.78 W | — | $V_F=0.5\,\text{V}$ |

The output is 5.076 V rather than 5.000 V because the duty was set to 0.22 and the losses are small in the model. In a real converter, the feedback loop adjusts the duty to hold 5.000 V; the open-loop bench shows the power-stage gain, not the closed-loop accuracy.

### 3.2 Saturation proxy: 2.2 µH

| Quantity | 10 µH | 2.2 µH |
|---|---:|---:|
| Ripple | 0.837 A | 3.79 A |
| Peak current | 2.45 A | 3.94 A |
| Output ripple | 16.8 mV | 75.3 mV |
| Saturation risk | Low | High if $I_{sat}<4\,\text{A}$ |

A 2.2 µH inductor with a 3 A saturation rating would saturate on every cycle. The current would spike, the output would collapse, and the switch could overheat. The bench's ideal inductor does not saturate, so it shows the ripple and peak current—not the failure. Use the peak current to choose the inductor's saturation rating, then verify the transient.

### 3.3 5 V → 12 V, 0.5 A boost

**Given:** $V_{in}=5\,\text{V}$, $V_{out}=12\,\text{V}$, $I_{out}=0.5\,\text{A}$, $f=500\,\text{kHz}$, $L=47\,\mu\text{H}$, $C=22\,\mu\text{F}$, $D=0.59$.

| Quantity | Hand | Simulation | Notes |
|---|---:|---:|---|
| Duty cycle | 0.583 ideal | 0.59 used | Loss compensation |
| Output voltage | 12.0 V | 11.95 V | Diode/switch drops |
| Inductor ripple | 0.126 A | 0.129 A | $V_{in}D/(Lf)$ |
| Average inductor current | 1.22 A | 1.21 A | $I_{out}/(1-D)$ |
| Peak inductor current | 1.28 A | 1.28 A | $I_{avg}+\Delta I/2$ |
| Output ripple | 36.8 mV | ≈50 mV | ESR and discontinuous current |
| RHP zero | 13.7 kHz | — | $(1-D)^2R/(2\pi L)$ |

The boost's output is 11.95 V, about 0.4% low. The inductor current is continuous and the ripple is small because the inductor is large relative to the load. The output ripple is larger than the buck's because the output capacitor is charged only during the off-time.

### 3.4 Load-step behavior

A closed-loop converter should hold the output during a load step. The open-loop benches do not have feedback, so a load step would change the output according to the power-stage output impedance. In a real design:

1. Measure the loop's crossover and phase margin with a network analyzer or a simulator.
2. Step the load from 10% to 90% and measure the droop and recovery.
3. Check the inductor current against the saturation rating and the current limit.
4. Check the output capacitor's ripple current and voltage rating.
5. Check the switch node's ringing and the EMI spectrum.

The bench's open-loop output impedance is approximately

$Z_{out}\approx R_{esr}+\frac{1}{sC},$

but the closed-loop output impedance is reduced by the loop gain below the crossover. Above the crossover, the capacitor and ESR dominate. That is why the output capacitor and the loop bandwidth must be designed together.

---

## 4. Circuit

### 4.1 Buck power stage

```text
Vin ── S1 ── sw ── L1 ── Vout
              │            │
              D1           Cout
              │            │
              0           0
```

**Netlist (`../embedded_sim/lesson13_buck.cir`):**

```ngspice
* Lesson 13: open-loop 24 V to 5 V buck, 500 kHz, 2 A
.param D=0.22 T=2u
Vin vin 0 DC 24
Vpwm gate 0 PULSE(0 10 0 1n 1n {D*T} {T})
S1 vin sw gate 0 SWB
.model SWB SW(Ron=0.01 Roff=1e6 Vt=5 Vh=1)
D1 0 sw DFW
.model DFW D(Is=1e-8 N=0.5 Rs=0.01 Cjo=100p)
L1 sw out 10u ic=2
Cout out nc 47u ic=5
Resr nc 0 0.02
Rload out 0 2.5

.control
tran 10n 1m
setplot tran1
wrdata lesson13_buck.txt v(out) i(L1) v(sw) i(Vin)
.endc
.end
```

![Schematic — Lesson 13: open-loop 24 V to 5 V buck, 500 kHz, 2 A](../figures/lesson-13-open-loop-24-v-to-5-v-buck-500-khz-2-a.png)

![Waveform — Lesson 13: open-loop 24 V to 5 V buck, 500 kHz, 2 A](../graphs/lesson13_buck.png)

The switch is a behavioral voltage-controlled switch, not a real MOSFET. The diode has a 0.5 ideality factor and 10 mΩ series resistance. The initial conditions `ic=2` on the inductor and `ic=5` on the capacitor start the bench near steady state, so the first cycles are not a full startup transient.

### 4.2 Low-saturation variant

`lesson13_buck_lowsat.cir` is identical except for `L1 sw out 2.2u ic=2`. The smaller inductor produces the larger ripple and peak current. The output capacitor and load are unchanged.

### 4.3 Boost power stage

```text
Vin ── L1 ── sw ── D1 ── Vout
              │            │
              S1           Cout
              │            │
              0           0
```

**Netlist (`../embedded_sim/lesson13_boost.cir`):**

```ngspice
* Lesson 13: open-loop 5 V to 12 V boost, 500 kHz, 0.5 A
.param D=0.59 T=2u
Vin vin 0 DC 5
Vpwm gate 0 PULSE(0 10 0 1n 1n {D*T} {T})
L1 vin sw 47u ic=1.2
S1 sw 0 gate 0 SWB
.model SWB SW(Ron=0.01 Roff=1e6 Vt=5 Vh=1)
D1 sw out DFW
.model DFW D(Is=1e-8 N=0.5 Rs=0.01 Cjo=100p)
Cout out nc 22u ic=12
Resr nc 0 0.02
Rload out 0 24

.control
tran 5n 2m uic
setplot tran1
wrdata lesson13_boost.txt v(out) i(L1) v(sw) v(gate)
.endc
.end
```

![Schematic — Lesson 13: open-loop 5 V to 12 V boost, 500 kHz, 0.5 A](../figures/lesson-13-open-loop-5-v-to-12-v-boost-500-khz-0-5-a.png)

![Waveform — Lesson 13: open-loop 5 V to 12 V boost, 500 kHz, 0.5 A](../graphs/lesson13_boost.png)

The boost's output capacitor starts at 12 V, but the input inductor starts at 1.2 A. The `uic` and initial conditions avoid a long startup transient and let the bench focus on the steady-state ripple. A real boost's startup is a separate problem: the output capacitor charges through the inductor and diode, and the controller must limit the inrush.

### 4.4 Layout notes

- Put the input capacitor directly across the high-side switch and the diode/ground. The loop area is the hot loop.
- Put the inductor close to the switch node; the switch-node copper is a noise source, so keep it small.
- Route the feedback trace from the output capacitor's sense point, not from the switch node or the inductor.
- Keep the gate-drive loop small: controller → gate resistor → gate → source → controller.
- Use a solid ground plane under the power stage and a separate quiet analog ground for the feedback divider, joined at one point.
- Provide test points for the switch node, the inductor current (a current probe or a shunt), and the output ripple. A switch-node probe needs a short ground lead.

---

## 5. Analysis commands

```bash
ngspice -b lesson13_buck.cir
ngspice -b lesson13_buck_lowsat.cir
ngspice -b lesson13_boost.cir
```

Measure the steady-state ripple and peak current:

```python
import numpy as np
for fn in ("lesson13_buck.txt", "lesson13_buck_lowsat.txt"):
    d = np.loadtxt(fn)
    t, v, i = d[:, 0], d[:, 1], d[:, 3]
    m = t > t[-1] - 10e-6
    print(fn, "Vout", v[m].mean(), "ripple", v[m].max() - v[m].min(),
          "IL avg", i[m].mean(), "ripple", i[m].max() - i[m].min(),
          "peak", i[m].max())
```

Measure the boost:

```python
import numpy as np
d = np.loadtxt("lesson13_boost.txt")
t, v, i = d[:, 0], d[:, 1], d[:, 3]
m = t > t[-1] - 20e-6
print("Vout", v[m].mean(), "ripple", v[m].max() - v[m].min(),
      "IL avg", i[m].mean(), "ripple", i[m].max() - i[m].min())
```

Compute the Fourier spectrum of the switch-node voltage or the input current:

```python
import numpy as np
d = np.loadtxt("lesson13_buck.txt")
t, sw = d[:, 0], d[:, 5]
# Resample to a uniform grid before the FFT.
tu = np.linspace(0.5e-3, 1.0e-3, 100000)
xu = np.interp(tu, t, sw)
xu -= xu.mean()
w = np.hanning(len(xu))
X = np.abs(np.fft.rfft(xu * w)) / (np.sum(w) / 2)
f = np.fft.rfftfreq(len(xu), tu[1] - tu[0])
print("500 kHz amplitude", X[np.argmin(abs(f - 500e3))])
```

> **Trap to avoid:** the buck's input current has large switching spikes from the diode capacitance and the ideal source. Do not compute efficiency by averaging `i(Vin)` over the raw waveform without accounting for the spike charge. Use a filtered input current or a calorimetric measurement.

> **Trap to avoid:** `wrdata` writes the scale column before each vector. The buck file is `time, v(out), time, i(L1), time, v(sw), time, i(Vin)`; the boost file is `time, v(out), time, i(L1), time, v(sw), time, v(gate)`.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Buck duty, ideal | 0.208 | 0.22 used | — | Loss compensation |
| Buck $V_{out}$ | 5.00 V | 5.076 V | 1.5% | Open-loop duty and drops |
| Buck ripple current | 0.836 A | 0.837 A | 0.1% | Volt-second balance |
| Buck peak current | 2.42 A | 2.45 A | 1.2% | Ripple and load |
| Buck output ripple | 21 mV | 16.8 mV | — | ESR-dominated |
| Buck CCM boundary | 0.42 A | — | — | $\Delta I/2$ |
| Low-sat ripple | 3.80 A | 3.79 A | 0.3% | 2.2 µH |
| Low-sat peak | 3.90 A | 3.94 A | 1.0% | 2 A + ripple/2 |
| Boost duty, ideal | 0.583 | 0.59 used | — | Loss compensation |
| Boost $V_{out}$ | 12.0 V | 11.95 V | 0.4% | Diode/switch drops |
| Boost ripple current | 0.126 A | 0.129 A | 2.4% | $V_{in}D/(Lf)$ |
| Boost peak current | 1.28 A | 1.28 A | <1% | CCM |
| Boost output ripple | 36.8 mV | ≈50 mV | — | ESR and discontinuous current |
| Boost RHP zero | 13.7 kHz | — | — | $(1-D)^2R/(2\pi L)$ |

The hand and simulation agree closely for the inductor current because the volt-second balance is the dominant physics. The output voltage differs because the open-loop duty is fixed and the losses are not compensated. The output ripple differs because the ESR and the capacitor's current waveform are not captured by the simple formula.

---

## 7. Numericals to solve

1. **Buck duty.** A 48 V → 12 V buck runs at 300 kHz. Calculate the ideal duty cycle and the on-time. If the switch and diode drops total 1.2 V, what duty is needed for 12 V?

2. **Buck ripple.** A 24 V → 5 V, 3 A buck uses a 6.8 µH inductor at 400 kHz. Calculate the ripple current, the peak current, and the CCM boundary. Is a 5 A saturation rating enough?

3. **Output ripple.** The buck in (2) uses a 100 µF capacitor with 10 mΩ ESR. Calculate the capacitive and ESR ripple. Which dominates? What capacitor would reduce the ripple to 20 mV?

4. **Boost duty.** A 12 V → 48 V boost runs at 200 kHz. Calculate the ideal duty cycle and the off-time. If the inductor is 100 µH, what is the ripple current at 1 A output?

5. **Boost peak.** For (4), calculate the average inductor current, the peak current, and the CCM boundary. What saturation rating would you choose?

6. **RHP zero.** A 5 V → 24 V boost has a 22 µH inductor and a 100 Ω load. Calculate the RHP zero. What is the maximum recommended crossover frequency?

7. **Saturation.** A 10 µH inductor has a rated current of 3 A and a saturation current of 4.5 A. The buck's steady-state peak is 3.2 A, but the startup current reaches 5 A. What happens? How would you fix it?

8. **Loss.** A buck delivers 5 V at 2 A from 24 V. The switch's $R_{DS(on)}=20\,\text{m}\Omega$, the diode drops 0.45 V, the inductor DCR is 15 mΩ, and the switching loss is 0.3 W. Estimate the total loss and the efficiency. Which loss dominates?

**Selected checks:**

- (1) $D=12/48=0.25$; on-time $=0.25/300\,\text{kHz}=833\,\text{ns}$. With 1.2 V of drops, the effective input is 46.8 V, so $D\approx12/46.8=0.256$.
- (2) $\Delta I=(24-5)(0.208)/(6.8\,\mu)(400\,\text{k})=1.45\,\text{A}$; peak $=3+0.725=3.73\,\text{A}$; boundary $=0.725\,\text{A}$. A 5 A saturation rating is adequate for steady state but marginal for a transient; check the current limit.
- (3) $\Delta V_C=1.45/(8(400\,\text{k})(100\,\mu))=4.5\,\text{mV}$; ESR $=1.45(0.01)=14.5\,\text{mV}$. ESR dominates. A 5 mΩ capacitor gives 7.3 mV; the capacitive term is still small.
- (4) $D=1-12/48=0.75$; off-time $=0.25/200\,\text{kHz}=1.25\,\mu\text{s}$; $\Delta I=12(0.75)/(100\,\mu)(200\,\text{k})=0.45\,\text{A}$ at the input, and the output current is lower by $1-D$.
- (5) $I_{L,avg}=I_{out}/(1-D)=1/0.25=4\,\text{A}$; peak $=4.225\,\text{A}$; boundary $=0.225(0.25)=0.056\,\text{A}$. Choose at least a 6 A saturation rating with margin for the transient.
- (6) $D=1-5/24=0.792$, so $1-D=0.208$. Then $f_{RHP}=(0.208)^2(100)/(2\pi(22\,\mu))=31.3\,\text{kHz}$. Use a crossover below about 10 kHz.
- (7) The inductor saturates at 4.5 A; the 5 A startup peak exceeds it. The inductance collapses, the current rises faster, and the switch/current limit may trip or fail. Fix with a larger saturation rating, a soft-start, or a current limit below 4.5 A.
- (8) Switch conduction $=(2\sqrt{0.22})^2(0.02)=17.6\,\text{mW}$; diode $=2(0.78)(0.45)=0.70\,\text{W}$; inductor $=4(0.015)=60\,\text{mW}$; switching 0.3 W; total ≈1.08 W. Input power $=10/0.9=11.1\,\text{W}$ if the efficiency is 90%; the diode and switching losses dominate.

---

## Errata and traps

- **The duty-cycle formula is ideal CCM.** At DCM, the output voltage rises for the same duty; at high load, the drops lower it. Use the formula for the first pass, then simulate or measure.
- **The inductor's rated current is not its saturation current.** A 3 A “rated” inductor may saturate at 3.5 A or 5 A. Check both, and check the saturation at the hot temperature.
- **The output capacitor's ESR often dominates the ripple.** Increasing the capacitance alone may not reduce the ripple. Use a low-ESR capacitor, parallel ceramics, or a higher switching frequency.
- **The boost's RHP zero limits the loop bandwidth.** A boost cannot be compensated like a buck. Keep the crossover well below $f_{RHP}$ and verify with a load step.
- **Peak-current-mode control needs slope compensation above 50% duty.** Without it, the converter can exhibit subharmonic oscillation even though the average output is correct.
- **The switch-node waveform is not a clean square wave.** Parasitic inductance and capacitance ring at the switching edges. The ringing is real, it radiates, and it can exceed the switch's voltage rating. Snubbers and layout reduce it.
- **The input current's average is not the output current divided by the duty.** It is the output power divided by the input voltage, with the losses added. The raw `i(Vin)` waveform includes capacitor and diode spikes; filter it before averaging.
- **The open-loop bench does not regulate.** A fixed duty cycle gives a fixed output only for a fixed input and load. The closed-loop converter adjusts the duty; the bench shows the power-stage behavior, not the loop.
- **The diode's reverse recovery is not modeled.** A real diode's recovery current adds loss, EMI, and switch stress. A Schottky diode has no minority-carrier recovery but still has capacitance.
- **The inductor's core loss is not modeled.** At high frequency and high flux, the core can be the dominant loss and the temperature rise. Check the core material and the flux density.
- **The output capacitor's ripple-current rating is not optional.** In a boost, the output capacitor sees a discontinuous current with a high rms value. A capacitor that is merely “22 µF” may overheat.

---

**Next:** Lesson 14 turns to the MCU minimum system: the power pins, clock, reset, boot straps, and debug port that must be correct before the first firmware line runs.
