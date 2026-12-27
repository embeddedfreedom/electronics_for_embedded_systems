# Embedded Lesson 12 — Linear Regulators, References, and Capacitor Selection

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


**Reference:** Sedra & Smith, *Microelectronic Circuits*; TI, *LDO Basics* and *Understanding the Load Transient Response of LDOs*; Analog Devices, *Linear Regulators* application notes; capacitor datasheets (X5R/X7R, voltage coefficient, ESR); voltage-reference datasheets.

**Why this lesson:** the linear regulator is the simplest power converter and the easiest one to get wrong. It looks like a three-terminal part: input, output, ground. The actual contract includes dropout, power dissipation, thermal resistance, loop stability, output-capacitor ESR, PSRR, reference accuracy, and the fact that a 10 µF ceramic capacitor is not 10 µF at 3.3 V. This lesson treats the LDO as a closed-loop analog system, not a symbol.

---

## 1. Concept

### 1.1 The pass element is a controlled resistor

A linear regulator holds the output constant by dropping the excess input voltage across a pass transistor. For a series pass element:

$V_{in}=V_{out}+V_{pass},\qquad I_{in}\approx I_{out}+I_q.$

The efficiency is

$\eta=\frac{V_{out}I_{out}}{V_{in}I_{in}}\approx\frac{V_{out}}{V_{in}}.$

The pass element dissipates

$P_{pass}=(V_{in}-V_{out})I_{out}+V_{in}I_q.$

For 5 V → 3.3 V at 0.1 A, $P=0.17\,\text{W}$. For 12 V → 3.3 V at 0.5 A, $P=4.35\,\text{W}$. The second case is not an LDO problem; it is a thermal and efficiency problem. A switcher is usually the right answer when the drop is large or the current is high.

### 1.2 Dropout is a minimum headroom, not a datasheet slogan

The dropout voltage is the minimum $V_{in}-V_{out}$ at which the regulator can still regulate. Below dropout, the pass element is fully on and the output follows the input minus the pass element's saturation voltage. For a PNP or PMOS pass element, dropout can be 50–300 mV; for a Darlington or NMOS follower, it can be 1–2 V.

Dropout is current- and temperature-dependent. A regulator that specifies 150 mV at 100 mA may need 300 mV at 500 mA and 450 mV at 125 °C. The datasheet's “dropout” line is not a guarantee over all conditions; read the test conditions and the curves.

The available headroom must cover:

- The minimum input voltage, including ripple and brownout.
- The dropout at maximum load and temperature.
- The reference and divider tolerance.
- The transient droop during a load step.

A 3.3 V rail fed from a 5 V ±5% bus has a minimum input of 4.75 V. With 200 mV dropout and 100 mV transient headroom, the maximum regulated output is about 4.45 V. A 3.3 V rail is comfortable; a 4.0 V rail is not.

### 1.3 Stability is a loop property

An LDO is a feedback loop:

```text
Vref ──► error amp ──► pass element ──► Vout
           ▲                              │
           └──────── divider ─────────────┘
```

The loop has a dominant pole, a pass-element pole, the output-capacitor pole, and the output-capacitor ESR zero. The output capacitor is not just a reservoir; it is part of the compensation. The ESR zero can stabilize the loop, but too much ESR can create a low-frequency plateau and too little ESR can leave the phase margin insufficient.

A first-order model:

$A(s)=\frac{A_0}{(1+s/\omega_p)(1+s/\omega_{out})},$

where

$\omega_{out}\approx\frac{1}{R_{load}C_{out}}$

and the ESR zero is at

$\omega_{esr}=\frac{1}{R_{esr}C_{out}}.$

For $C_{out}=10\,\mu\text{F}$ and $R_{esr}=0.1\,\Omega$, the zero is at

$f_{esr}=\frac{1}{2\pi(0.1)(10\,\mu\text{F})}=159\,\text{kHz}.$

For a stable loop, the unity-gain frequency should be below the ESR zero and the phase margin should be at least 45°, preferably 60°. The datasheet's “stable with 1–10 µF ceramic” is a claim about a specific capacitor range, not a guarantee for every capacitor with that nominal value.

### 1.4 The output capacitor is not its label

A ceramic capacitor's capacitance depends on:

- **DC bias:** a 10 µF, 6.3 V X5R at 3.3 V may lose 20–40% of its capacitance; at 5 V it can lose more.
- **Temperature:** X5R is ±15% over −55 to +85 °C; X7R is ±15% over −55 to +125 °C; Y5V is much worse.
- **AC voltage:** the effective capacitance at the ripple frequency can differ from the DC value.
- **Age:** some high-K ceramics lose capacitance over time; baking can restore it.
- **Package size:** a small case has less dielectric and often loses a larger fraction under bias.

For a 3.3 V rail, a 10 µF, 6.3 V X5R in a 0603 may be 6–8 µF effective. A 10 µF, 10 V X7R in an 0805 may be 8–9 µF. A 10 µF, 16 V X7R in a 1206 may be 9–10 µF. The datasheet's voltage-coefficient curve is the authority. If the loop was compensated for 10 µF and the board has 3 µF, the transient response and the phase margin change.

### 1.5 PSRR is frequency-dependent

Power-supply rejection ratio is

$PSRR(f)=20\log_{10}\left|\frac{V_{in}(f)}{V_{out}(f)}\right|.$

At DC, the loop rejects the input variations by the loop gain. At high frequency, the loop gain falls and the output capacitor's impedance sets the rejection. A high PSRR at 100 Hz does not mean high PSRR at 1 MHz.

The PSRR also depends on the input-output voltage difference, the load current, and the capacitor. A regulator in dropout has almost no PSRR because the pass element is fully on. This is why a 3.3 V rail fed from a 3.4 V input is not a good place to expect clean analog power.

### 1.6 The reference sets the accuracy

For an LDO with an internal reference:

$V_{out}=V_{ref}\left(1+\frac{R_2}{R_3}\right).$

The output error is the sum of:

- Reference initial accuracy (e.g., ±0.1%).
- Reference temperature coefficient (e.g., 25 ppm/°C).
- Divider resistor tolerance and ratio drift.
- Error-amplifier offset and bias current.
- Load regulation and line regulation.

A 1.2 V reference with ±0.1% initial accuracy and 25 ppm/°C over a 50 °C rise contributes

$\Delta V_{ref}=1.2(0.001)+1.2(25\times10^{-6})(50)=1.2\,\text{mV}+1.5\,\text{mV}=2.7\,\text{mV}.$

That is 0.08% of 3.3 V. A pair of 1% divider resistors can contribute 2%—66 mV—which dominates everything. Use 0.1% resistors or a trimmed divider if the output accuracy matters.

### 1.7 Thermal design

The junction temperature is

$T_J=T_A+P_{pass}\theta_{JA}.$

For a SOT-23 with $\theta_{JA}=250\,^\circ\text{C/W}$ and $P=0.34\,\text{W}$:

$\Delta T=85\,^\circ\text{C}.$

At 40 °C ambient, the junction is 125 °C—at the limit. A SOT-223 with $\theta_{JA}=60\,^\circ\text{C/W}$ gives 20 °C rise. The copper area, the thermal vias, and the airflow are part of the heatsink.

Do not use the datasheet's “maximum junction temperature” as an operating target. Derate to 80–90% of the maximum and check the thermal shutdown behavior. A regulator that oscillates in and out of thermal shutdown is not protecting the board; it is stress-cycling it.

---

## 2. Hand derivation

### 2.1 Output voltage and divider

The feedback divider draws

$I_{div}=\frac{V_{ref}}{R_3}.$

For $V_{ref}=1.2\,\text{V}$ and $R_3=5.7\,\text{k}\Omega$:

$I_{div}=210.5\,\mu\text{A}.$

The output voltage is

$V_{out}=1.2\left(1+\frac{10\,\text{k}}{5.7\,\text{k}}\right)=3.305\,\text{V}.$

The simulation gives 3.316 V at no load because the error amplifier and the PNP's base current add a small offset. That is a 0.3% error—acceptable for a lesson, but a real design must budget it.

### 2.2 Load regulation

Load regulation is the change in output voltage over a load-current change:

$\text{Load reg}=\frac{\Delta V_{out}}{\Delta I_{out}}.$

The bench gives 3.3172 V at 0 A and 3.3163 V at 0.1 A:

$\Delta V=0.9\,\text{mV},\qquad \frac{\Delta V}{\Delta I}=9\,\text{m}\Omega.$

That is excellent for a discrete LDO, but it is a small-signal number at DC. The transient response is set by the loop bandwidth and the output capacitor, not by the DC load regulation.

### 2.3 Dropout

The measured output is 3.3058 V at $V_{in}=3.4\,\text{V}$, 3.3121 V at 3.5 V, and 3.3163 V at 5 V. The dropout at 0.1 A is about

$V_{do}\approx3.4-3.3058=94\,\text{mV}.$

The pass element's dissipation at dropout is

$P=(0.094)(0.1)=9.4\,\text{mW},$

which is small. The worst-case dissipation is at maximum input, not at dropout.

### 2.4 Transient droop

For a load step $\Delta I$ and a loop that responds after time $t_r$, the output droop is approximately

$\Delta V\approx\frac{\Delta I\,t_r}{C_{out}}+\Delta I\,R_{esr}.$

For $\Delta I=100\,\text{mA}$, $t_r=2\,\mu\text{s}$, $C=10\,\mu\text{F}$, and $R_{esr}=0.1\,\Omega$:

$\Delta V\approx\frac{(0.1)(2\,\mu\text{s})}{10\,\mu\text{F}}+(0.1)(0.1)=20\,\text{mV}+10\,\text{mV}=30\,\text{mV}.$

The bench gives 20.8 mV with 10 µF and 40 mV with 3 µF. The loop is faster than the crude $t_r$ estimate; the capacitor and ESR still dominate the first microseconds.

### 2.5 PSRR estimate

At low frequency, the PSRR is approximately the loop gain:

$PSRR\approx20\log_{10}|A_{loop}|.$

At high frequency, the output capacitor divider sets the rejection:

$\frac{V_{out}}{V_{in}}\approx\frac{Z_{out}}{Z_{in}+Z_{out}},$

where $Z_{out}$ is the capacitor impedance and $Z_{in}$ is the pass element's output impedance. For a 10 µF capacitor at 1 MHz:

$|Z_C|=\frac{1}{2\pi(1\,\text{MHz})(10\,\mu\text{F})}=15.9\,\text{m}\Omega.$

That is much lower than the pass element's impedance, so the rejection is good—if the capacitor is actually 10 µF and the layout inductance is small.

### 2.6 Thermal

For a 5 V → 3.3 V, 0.2 A load:

$P=(5-3.3)(0.2)=0.34\,\text{W}.$

With a SOT-23's 250 °C/W:

$\Delta T=0.34(250)=85\,^\circ\text{C}.$

At 40 °C ambient, $T_J=125\,^\circ\text{C}.$ A SOT-223 or a small copper pour is required. The regulator's thermal shutdown may protect the die, but the board and the nearby electrolytic capacitor still see the heat.

---

## 3. Worked numerical example

### 3.1 5 V → 3.3 V, 100 mA discrete PNP LDO

**Given:** $V_{in}=5\,\text{V}$, $V_{out}=3.3\,\text{V}$, $I_{out}=0.1\,\text{A}$, $V_{ref}=1.2\,\text{V}$, $R_2=10\,\text{k}\Omega$, $R_3=5.7\,\text{k}\Omega$, $C_{out}=10\,\mu\text{F}$, $R_{esr}=0.1\,\Omega$.

| Quantity | Hand | Simulation | Notes |
|---|---:|---:|---|
| Output voltage, no load | 3.305 V | 3.3172 V | Base current and offset |
| Output voltage, 0.1 A | 3.305 V | 3.3163 V | Load regulation |
| Load regulation | — | 0.9 mV / 0.1 A | $9\,\text{m}\Omega$ |
| Dropout at 0.1 A | — | 94 mV | $V_{in}=3.4\,\text{V}$ |
| Pass dissipation at 5 V, 0.1 A | 0.17 W | — | $(5-3.3)(0.1)$ |
| Pass dissipation at 5 V, 0.2 A | 0.34 W | — | Thermal check |
| Divider current | 210.5 µA | — | $1.2/5.7\,\text{k}$ |
| Output cap ESR zero | 159 kHz | — | $1/(2\pi R_{esr}C)$ |

The DC output is 3.317 V, about 12 mV above the ideal 3.305 V. The error is 0.36%, caused by the error amplifier's finite gain and the PNP's base current. A real LDO trims this at production test; a discrete design must either trim or accept it.

### 3.2 Load-step transient

`lesson12_ldo_tran.cir` steps the load from 10 mA to 110 mA at 100 µs, with 1 µs edges. The 10 µF output capacitor gives:

- Minimum output: **3.2961 V**—a **20.8 mV** droop.
- Maximum output after the step: **3.3372 V**—a **20.3 mV** overshoot.
- Final output at 3 ms: **3.3169 V**.

With the output capacitor derated to **3 µF**, the same step gives:

- Minimum output: **3.2769 V**—a **40.0 mV** droop.
- Maximum output: **3.3564 V**—a **39.5 mV** overshoot.

The droop roughly doubles when the capacitance falls by 3.3×. That is the derating lesson in one number.

### 3.3 PSRR

`lesson12_ldo_psrr.cir` injects a 1 V AC signal on the 5 V input and measures the output. The result is:

| Frequency | PSRR |
|---:|---:|
| 10 Hz | −51.2 dB |
| 100 Hz | −51.2 dB |
| 1 kHz | −49.7 dB |
| 10 kHz | −34.9 dB |
| 100 kHz | −19.1 dB |
| 1 MHz | −28.0 dB |

The rejection is excellent at low frequency, falls through the audio band, and reaches a minimum around 100 kHz before the output capacitor's ESR zero improves it again. A 1 kHz ripple of 100 mV becomes 0.33 mV at the output; a 100 kHz ripple of 100 mV becomes 11 mV. If the downstream ADC needs 1 mV of 100 kHz noise, this LDO is not enough without additional filtering.

### 3.4 Dropout curve

`lesson12_ldo_dropout.cir` sweeps the input from 3 V to 5.5 V at 100 mA:

| $V_{in}$ | $V_{out}$ | Dropout |
|---:|---:|---:|
| 3.40 V | 3.3058 V | 94 mV |
| 3.50 V | 3.3121 V | 188 mV |
| 3.60 V | 3.3124 V | 288 mV |
| 4.00 V | 3.3135 V | 687 mV |
| 5.00 V | 3.3163 V | 1.684 V |

Below about 3.4 V, the output follows the input minus the pass element's saturation voltage. The “dropout” is not a single number; it is the point where the loop runs out of headroom. The output is still 3.3058 V at 3.4 V, so the dropout at 100 mA is just under 100 mV.

### 3.5 Thermal and capacitor derating

At 5 V in, 3.3 V out, 0.2 A:

$P=(5-3.3)(0.2)=0.34\,\text{W}.$

A SOT-23 at 250 °C/W rises 85 °C; a SOT-223 at 60 °C/W rises 20 °C. The choice of package is a thermal decision, not a footprint preference.

A 10 µF, 6.3 V X5R 0603 at 3.3 V may be 6–8 µF. A 10 µF, 10 V X7R 0805 may be 8–9 µF. The lesson's “3 µF” case is deliberately pessimistic—about 30% of the label—to show the effect. Check the vendor's voltage-coefficient curve at the actual bias and temperature.

---

## 4. Circuit

### 4.1 Discrete PNP LDO

```text
Vin ── emitter ── PNP ── collector ── Vout
                   │ base
                  Rb
                   │
                  E2 (buffer) ── ea
                                 │
                                G1 (gm) ◄── Vref
                                 │
                                R1, C1
                                 │
                                GND

Vout ── R2 ── fb ── R3 ── GND
              │
              └── G1 inverting input
```

The error amplifier is a transconductance stage: it converts the feedback error into a current, and $R_1$, $C_1$ set the compensation. The buffer drives the PNP base. The feedback must be inverting: when $V_{fb}<V_{ref}$, the error current pulls the base down and turns the PNP on harder.

**Netlist (`../embedded_sim/lesson12_ldo_dc.cir`):**

```ngspice
* Lesson 12: discrete PNP LDO, DC load sweep
Vcc vin 0 DC 5
Vref vref 0 DC 1.2
G1 0 ea fb vref 10m
R1 ea 0 100k
C1 ea 0 1n
E2 eb 0 ea 0 1
Rb eb base 100
Q1 out base vin 2N3906
.model 2N3906 PNP(...)
R2 out fb 10k
R3 fb 0 5.7k
Cout out nc 10u
Resr nc 0 0.1
Iload out 0 DC 0.1

.control
dc Iload 0 0.2 0.001
setplot dc1
wrdata lesson12_ldo_dc.txt v(out) v(base) i(Vcc)
.endc
.end
```

![Schematic — Lesson 12: discrete PNP LDO, DC load sweep](../figures/lesson-12-discrete-pnp-ldo-dc-load-sweep.png)

![Waveform — Lesson 12: discrete PNP LDO, DC load sweep](../graphs/lesson12_ldo_dc.png)

The full model parameters are in the file. The 2N3906 is a teaching model, not a vendor model; its beta, Early voltage, and saturation behavior are representative but not guaranteed.

### 4.2 Load-step bench

```ngspice
Iload out 0 PULSE(10m 110m 100u 1u 1u 2m 4m)
```

The load starts at 10 mA, steps to 110 mA at 100 µs, and stays there. The 1 µs edges are fast enough to expose the loop and the capacitor, but not so fast that the bench becomes a transmission-line problem.

### 4.3 PSRR bench

```ngspice
Vcc vin 0 DC 5 AC 1
...
Iload out 0 DC 0.1

.control
ac dec 20 10 10meg
setplot ac1
wrdata lesson12_ldo_psrr.txt vdb(out) vp(out)
.endc
```

The AC source is in series with the DC input. The output in dB is the PSRR directly: a value of −40 dB means the output ripple is 1% of the input ripple.

### 4.4 Layout and decoupling

- Put the input capacitor at the pass transistor's emitter, not at the connector.
- Put the output capacitor at the load's entry point, with a short return to the regulator's ground.
- Keep the feedback divider's bottom node at the regulator's ground reference, not at a noisy power ground.
- Route the feedback trace away from the pass transistor's collector and the inductor fields.
- Use a Kelvin connection for the output sense if the load current is high.
- Provide a test point at the output and at the feedback node. A 10× probe adds 10 pF; the feedback node is sensitive.

---

## 5. Analysis commands

```bash
ngspice -b lesson12_ldo_dc.cir
ngspice -b lesson12_ldo_tran.cir
ngspice -b lesson12_ldo_psrr.cir
ngspice -b lesson12_ldo_dropout.cir
ngspice -b lesson12_ldo_derated.cir
```

Extract the DC load regulation:

```python
import numpy as np
d = np.loadtxt("lesson12_ldo_dc.txt")
il, vo = d[:, 0], d[:, 1]
for target in (0, 0.05, 0.1, 0.2):
    j = np.argmin(abs(il - target))
    print(target, vo[j])
```

Extract the transient droop:

```python
import numpy as np
for fn in ("lesson12_ldo_tran.txt", "lesson12_ldo_derated.txt"):
    d = np.loadtxt(fn)
    t, v = d[:, 0], d[:, 1]
    m = (t > 100e-6) & (t < 3e-3)
    print(fn, v[m].min(), v[m].max(), v[-1])
```

Extract PSRR:

```python
import numpy as np
d = np.loadtxt("lesson12_ldo_psrr.txt")
f, db = d[:, 0], d[:, 1]
for target in (10, 100, 1e3, 1e4, 1e5, 1e6):
    j = np.argmin(abs(f - target))
    print(f[j], db[j])
```

> **Trap to avoid:** a negative PSRR in dB is good. The output is smaller than the input. Do not read the minus sign as an instability.

> **Trap to avoid:** the AC source is 1 V, not 1 mV. The dB ratio is independent of the amplitude only while the circuit is linear. A 1 V injection can forward-bias junctions in a real regulator; use a small signal for a real measurement.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| $V_{out}$ at no load | 3.305 V | 3.3172 V | 0.37% | Base current, finite gain |
| $V_{out}$ at 0.1 A | 3.305 V | 3.3163 V | 0.34% | Same |
| Load regulation | — | 0.9 mV / 0.1 A | — | $9\,\text{m}\Omega$ |
| Dropout at 0.1 A | — | 94 mV | — | PNP saturation |
| Pass power at 5 V, 0.1 A | 0.17 W | — | — | $(5-3.3)(0.1)$ |
| Pass power at 5 V, 0.2 A | 0.34 W | — | — | Thermal |
| SOT-23 rise at 0.34 W | 85 °C | — | — | 250 °C/W |
| SOT-223 rise at 0.34 W | 20 °C | — | — | 60 °C/W |
| Divider current | 210.5 µA | — | — | $1.2/5.7\,\text{k}$ |
| ESR zero, 10 µF, 0.1 Ω | 159 kHz | — | — | $1/(2\pi RC)$ |
| 10 µF droop | 30 mV (estimate) | 20.8 mV | — | Loop faster than estimate |
| 3 µF droop | — | 40.0 mV | — | Derating |
| PSRR at 1 kHz | — | −49.7 dB | — | Loop gain |
| PSRR at 100 kHz | — | −19.1 dB | — | Capacitor/loop |
| PSRR at 1 MHz | — | −28.0 dB | — | ESR zero |

The hand estimate for the transient droop is conservative because it assumes a 2 µs loop response. The simulation's loop is faster, so the capacitor's $I\,t/C$ term is smaller. Use the hand estimate for a first-pass capacitor size, then simulate or measure the actual loop.

---

## 7. Numericals to solve

1. **Dissipation.** A 12 V → 5 V linear regulator supplies 0.4 A. Calculate the pass-element power and the efficiency. If the package is SOT-223 with 60 °C/W and the ambient is 50 °C, what is the junction temperature?

2. **Dropout.** A 3.3 V LDO has 250 mV dropout at 500 mA and 150 mV at 100 mA. The input is 5 V ±5% with a 200 mV transient dip. What is the minimum input at the regulator, and is there enough headroom?

3. **Divider.** An LDO uses $V_{ref}=0.8\,\text{V}$, $R_2=47\,\text{k}\Omega$, and $R_3=15\,\text{k}\Omega$. Calculate the output voltage and the divider current. If the resistors are 1%, what is the worst-case output error from the divider alone?

4. **Reference error.** A 2.5 V reference has ±0.05% initial accuracy and 10 ppm/°C. Over a 60 °C rise, calculate the total reference drift in mV and in ppm of 2.5 V.

5. **Output capacitor.** A 22 µF, 6.3 V X5R capacitor loses 35% at 3.3 V. What is the effective capacitance? If the loop was compensated for 22 µF, what happens to the crossover frequency and the phase margin?

6. **Transient.** A 3.3 V rail steps from 0.1 A to 0.6 A in 1 µs. The output capacitor is 22 µF with 5 mΩ ESR, and the loop responds in 5 µs. Estimate the droop. What capacitor would keep the droop below 100 mV?

7. **PSRR.** An LDO has −60 dB PSRR at 100 Hz and −20 dB at 100 kHz. A 100 mV, 100 kHz ripple is on the input. What is the output ripple? What additional filter would you add?

8. **Thermal.** A 5 V → 3.3 V, 0.3 A LDO is in a SOT-23 with 250 °C/W. The ambient is 55 °C. Calculate the junction temperature. What package or copper area would you choose?

**Selected checks:**

- (1) $P=(12-5)(0.4)=2.8\,\text{W}$; $\eta=5/12=41.7\%$; $\Delta T=168\,^\circ\text{C}$, so $T_J=218\,^\circ\text{C}$—far too hot. Use a switcher or a much larger package and heatsink.
- (2) Minimum input $=5(0.95)-0.2=4.55\,\text{V}$; headroom $=4.55-3.3=1.25\,\text{V}$. At 500 mA, dropout is 250 mV, so there is ample DC headroom; the transient and tolerance still need checking.
- (3) $V_{out}=0.8(1+47/15)=3.307\,\text{V}$; $I=0.8/15\,\text{k}=53.3\,\mu\text{A}$; 1% resistors give about 2% worst-case ratio error, or 66 mV.
- (4) Initial $=1.25\,\text{mV}$; temp $=2.5(10\times10^{-6})(60)=1.5\,\text{mV}$; total $2.75\,\text{mV}$. As a fraction of 2.5 V, that is $0.11\%=1100\,\text{ppm}$: 500 ppm initial plus 600 ppm temperature.
- (5) Effective $=22(0.65)=14.3\,\mu\text{F}$. The output pole moves up by 1.54×, the crossover frequency rises, and the phase margin falls unless the compensation is adjusted.
- (6) $\Delta V\approx(0.5)(5\,\mu\text{s})/22\,\mu\text{F}+(0.5)(0.005)=114\,\text{mV}+2.5\,\text{mV}=116\,\text{mV}$. Use 33 µF or a faster loop for <100 mV.
- (7) 100 mV × 10^(−20/20) = 10 mV. Add an RC or LC filter after the LDO; check the filter's own resonance and the load transient.
- (8) $P=(1.7)(0.3)=0.51\,\text{W}$; $\Delta T=128\,^\circ\text{C}$; $T_J=183\,^\circ\text{C}$—too hot. Use a SOT-223, a DPAK, or a switcher.

---

## Errata and traps

- **The output capacitor's label is not its value.** A 10 µF X5R at 3.3 V can be 6–8 µF; at 5 V it can be less. Check the voltage-coefficient curve at the actual bias and temperature.
- **The ESR zero can stabilize or destabilize.** A 0.1 Ω ESR with 10 µF puts a zero at 159 kHz. A 0.001 Ω polymer capacitor pushes the zero much higher and may leave the loop with insufficient phase margin. “Low ESR is better” is not universally true for LDOs.
- **A 1 µF ceramic is not automatically stable.** Some LDOs require a minimum ESR or a minimum capacitance; some are stable only with a specific range. Read the stability curve, not the front-page bullet.
- **The dropout number is not constant.** It rises with current and temperature. A 150 mV dropout at 100 mA can be 300 mV at 500 mA.
- **PSRR is not a single number.** It changes with frequency, load, input-output differential, and capacitor. A −60 dB at 100 Hz can be −20 dB at 100 kHz.
- **The reference's initial accuracy is not its total error.** Temperature drift, long-term drift, hysteresis, and board stress all add. A 0.05% reference can be 0.2% over temperature and life.
- **The divider's ratio error is not the same as its absolute tolerance.** Two 1% resistors can give a 2% ratio error in the worst case, but a matched pair or a 0.1% pair gives much less. The divider's absolute value also loads the reference.
- **The discrete LDO's output is not exactly the divider equation.** Base current, finite error-amplifier gain, and the pass element's Early voltage add offset. Trim or specify the error.
- **Thermal shutdown is not a design margin.** A regulator that cycles in and out of shutdown is stress-cycling the die and the board. Design the copper and the package for the worst-case ambient.
- **The 1 V AC PSRR bench is a small-signal model.** A real regulator's input cannot swing 1 V without nonlinearity. Use 10–100 mV for a real measurement.
- **The simulation's 0 V ground is ideal.** The feedback divider's bottom node and the output capacitor's return share the same ideal node in the bench. On a board, the ground impedance between them becomes part of the loop.

---

**Next:** Lesson 13 leaves the linear regulator for the switched-mode supply: duty cycle, inductor ripple, saturation, hot loops, and the feedback that keeps a buck or boost honest.
