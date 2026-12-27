# Embedded Lesson 17 — Current Sensing and Signal Conditioning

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


**Reference:** Analog Devices, *Current Sensing* and *Difference Amplifier* application notes; TI, *Current Sense Amplifiers*; shunt resistor datasheets (TCR, power rating, Kelvin layout); IEC 61800-5-1 and UL 61800-5-1 for isolation.

**Why this lesson:** current is the one variable that tells you what a motor, a heater, a battery, or a power supply is actually doing. A voltage measurement can be taken almost anywhere; a current measurement requires a sense element in the current path, a differential amplifier that survives the common-mode voltage, and a layout that does not measure the wrong copper. This lesson builds the current-sense chain from the shunt to the ADC.

---

## 1. Concept

### 1.1 The shunt is a resistor with a job

A shunt resistor converts current to voltage:

$V_{shunt}=I R_{shunt}.$

The power is

$P=I^2R_{shunt}.$

For 10 A and 10 mΩ:

$V=100\,\text{mV},\qquad P=1\,\text{W}.$

A 1 W shunt in a 1206 package is already hot; a 2 W or 3 W part with a good copper pour is safer. The shunt's temperature coefficient (TCR) changes the reading:

$\frac{\Delta R}{R}=TCR\,\Delta T.$

A 50 ppm/°C shunt with a 50 °C rise changes by 0.25%. A 100 ppm/°C shunt changes by 0.5%. If the current measurement must be 1% accurate, the TCR and the self-heating are part of the budget.

The shunt's inductance matters for fast current edges. A wirewound or thick-film shunt can have tens of nanohenries; at 100 A/µs, 10 nH produces 1 V of inductive spike. Use a low-inductance shunt, a coaxial/co-planar layout, and a filter at the amplifier input.

### 1.2 High-side versus low-side

A **low-side** shunt sits between the load and ground. The amplifier sees a small common-mode voltage near ground, so a cheap op-amp can work. The disadvantage is that the load's ground is no longer the board's ground; a short to chassis or a return current through the sense resistor can corrupt the measurement and the ground reference.

A **high-side** shunt sits between the supply and the load. The amplifier sees the full supply voltage as common mode—48 V, 400 V, or more. The measurement is ground-referenced and the load's ground is intact, but the amplifier must have a high common-mode range and good CMRR. High-side sensing is the norm for motor drives, battery management, and industrial I/O.

A **isolated** current sensor (Hall, fluxgate, isolated amplifier, current transformer) breaks the galvanic path. It is used when the common-mode voltage is beyond the amplifier's rating or when safety isolation is required. The isolation barrier has its own creepage, clearance, and common-mode transient immunity.

### 1.3 The difference amplifier

The classic four-resistor difference amplifier:

```text
V+ ── R1 ──┬── R2 ── Vout
           │
          op-amp
V− ── R3 ──┬── R4 ── Vref
           │
          op-amp
```

With $R_1=R_3$ and $R_2=R_4$:

$V_{out}=\frac{R_2}{R_1}(V_+-V_-)+V_{ref}.$

The gain is $R_2/R_1$. The common-mode gain is ideally zero, but resistor mismatch makes it nonzero. The exact CMRR depends on which resistor is mismatched and on the topology; in a gain-of-50 amplifier, a 1% mismatch can give a CMRR of only about 74 dB—enough to turn a 48 V common-mode into hundreds of millivolts of output error. A 0.1% matched network is roughly 20 dB better.

A monolithic current-sense amplifier integrates the matched resistors and the high-voltage input stage. Its CMRR is 80–120 dB, and its common-mode range can be 0–80 V or more. It is usually a better choice than a discrete diff amp for high-side sensing.

### 1.4 Common-mode range

The amplifier's input common-mode range is not the same as its supply range. A 5 V op-amp may have an input range of 0–3 V; a 48 V common-mode signal will forward-bias its input protection and destroy it. A high-voltage current-sense amplifier has a dedicated high-voltage input stage, often with a resistor divider or a switched-capacitor front end.

The common-mode voltage also changes with the load current:

$V_{cm}=V_{supply}-I R_{shunt}.$

For a 48 V supply and a 10 mΩ shunt at 10 A, $V_{cm}$ is 47.9 V at full load and 48.0 V at no load. The amplifier's CMRR must be good over that range, not just at one point.

### 1.5 Kelvin sensing

The shunt has two current-carrying terminals and two sense terminals. The sense traces must connect to the inside of the shunt's pads, not to the power copper. The power copper has resistance and current density; the sense traces must not share it.

```text
Power in ──┬── shunt ──┬── power out
           │           │
          sense+      sense−
```

If the sense trace picks up 10 mΩ of lead resistance in a 10 mΩ shunt, the reading doubles. The bench's `lesson17_kelvin.cir` shows exactly that: 5.000 V with a true Kelvin connection, 10.000 V with the lead included.

The sense traces should be a tight differential pair, run together, and filtered at the amplifier. A small RC filter at the input reduces switching noise:

$f_c=\frac{1}{2\pi(R_1+R_3)C}.$

For $R=1\,\text{k}\Omega$ and $C=100\,\text{nF}$:

$f_c=\frac{1}{2\pi(2\,\text{k})(100\,\text{n})}=796\,\text{Hz}.$

That is fine for a DC current but too slow for a motor phase current at 20 kHz. Scale the filter to the current loop's bandwidth.

### 1.6 CMRR and accuracy

The output error from common-mode is

$V_{out,cm}=\frac{V_{cm}}{10^{CMRR/20}}G,$

or, referred to the input,

$V_{in,cm}=\frac{V_{cm}}{10^{CMRR/20}}.$

For a 48 V common-mode and 80 dB CMRR:

$V_{in,cm}=\frac{48}{10^4}=4.8\,\text{mV}.$

With a 10 mΩ shunt, that is 0.48 A of offset—5% of a 10 A reading. For 100 dB:

$V_{in,cm}=0.48\,\text{mV},$

or 48 mA—0.48% of 10 A. The CMRR requirement follows from the current accuracy, not from the amplifier's headline number.

### 1.7 Offset, gain, and drift

A current-sense amplifier's total error includes:

- **Input offset voltage:** often ±10 µV to ±1 mV. With a 10 mΩ shunt, 100 µV is 10 mA.
- **Offset drift:** µV/°C. A 1 µV/°C drift over 50 °C is 50 µV, or 5 mA.
- **Gain error:** 0.1–1%. A 1% gain error is 100 mA at 10 A.
- **CMRR:** as above.
- **Shunt tolerance and TCR:** 0.1–1% and 50–100 ppm/°C.
- **Noise:** input-referred nV/√Hz; the shunt's thermal noise is $4kTR$.

The shunt's thermal noise for 10 mΩ at 300 K in a 10 kHz bandwidth:

$V_n=\sqrt{4kTRB}=\sqrt{4(1.38\times10^{-23})(300)(0.01)(10^4)}=40.7\,\text{nV}_{rms}.$

That is 4 µA through 10 mΩ—negligible. The amplifier's noise and the switching pickup usually dominate.

### 1.8 Isolated sensing

An isolated current sensor is justified when:

- The common-mode voltage exceeds the amplifier's rating.
- The safety standard requires galvanic isolation.
- The current path is floating or at a different ground potential.
- The cable length creates a large ground loop.

The isolation barrier adds propagation delay, drift, and a common-mode transient immunity requirement. A Hall sensor has offset and gain drift; a current transformer only measures AC; a Rogowski coil measures $di/dt$ and needs an integrator. Choose the sensor for the current waveform, not just the RMS value.

---

## 2. Hand derivation

### 2.1 Shunt voltage and power

For $R=10\,\text{m}\Omega$ and $I=10\,\text{A}$:

$V=0.1\,\text{V},\qquad P=1\,\text{W}.$

A 1 W shunt with a 100 °C/W thermal resistance rises 100 °C—too hot. Use a 2 W or 3 W part, or reduce the shunt to 1 mΩ and accept a smaller signal. The trade-off is signal-to-noise versus loss.

For a 1 mΩ shunt at 10 A:

$V=10\,\text{mV},\qquad P=0.1\,\text{W}.$

The signal is 10 mV, so a 100 µV offset is 1% error. The lower loss demands a lower-offset amplifier.

### 2.2 Difference amplifier gain and CMRR

For $R_1=R_3=1\,\text{k}\Omega$ and $R_2=R_4=49.9\,\text{k}\Omega$:

$G=\frac{49.9}{1}=49.9.$

With a 100 mV shunt signal, the output is 4.99 V. The bench gives 4.988 V at 10 A, a 0.2% error from the finite gain and the op-amp's input current.

If $R_2$ is 1% high (50.4 kΩ), the common-mode gain is no longer zero. The output at 0 A is **−0.4708 V**, and at 10 A it is **4.5666 V**. The error is 0.421 V, or 8.4% of the ideal 4.988 V. The CMRR is

$CMRR=20\log_{10}\left(\frac{A_d}{A_{cm}}\right)=20\log_{10}\left(\frac{49.9}{0.4708/48}\right)=74.1\,\text{dB}.$

A 1% resistor mismatch gives only 74 dB. To get 1% current accuracy at 48 V common mode, the CMRR must be about

$CMRR_{min}=20\log_{10}\left(\frac{48}{0.1\,\text{A}\times0.01\,\Omega}\right)=20\log_{10}\left(\frac{48}{1\,\text{mV}}\right)=93.6\,\text{dB}.$

Use 0.1% resistors or a monolithic current-sense amplifier.

### 2.3 Kelvin lead error

The shunt is 10 mΩ. The sense connection includes a 10 mΩ lead resistance. The measured voltage is

$V_{measured}=I(R_{shunt}+R_{lead})=10(0.01+0.01)=0.2\,\text{V},$

so the reading doubles. The bench's good channel gives 5.000 V at 10 A (gain 50), the bad channel gives 10.000 V. The error is 100%.

The fix is a Kelvin connection: the sense traces connect to the shunt's sense pads, and the power current does not flow through them. The sense traces should be a differential pair, with a ground guard if the environment is noisy.

### 2.4 CMRR error

For a 48 V common-mode, 80 dB CMRR, and a gain of 50:

$V_{out,error}=\frac{48}{10^4}(50)=0.24\,\text{V}.$

Referred to the shunt:

$V_{in,error}=\frac{48}{10^4}=4.8\,\text{mV}.$

With a 10 mΩ shunt, that is 0.48 A. At 10 A, the error is 4.8%. A 100 dB CMRR reduces it to 0.48 A? No: 48/10^5=0.48 mV, 48 mA, 0.48%. The factor of 10 in CMRR is a factor of 10 in error.

### 2.5 Filter and bandwidth

The input filter's cutoff is

$f_c=\frac{1}{2\pi(R_1+R_3)C}.$

For $R=1\,\text{k}\Omega$ and $C=10\,\text{nF}$:

$f_c=\frac{1}{2\pi(2\,\text{k})(10\,\text{n})}=7.96\,\text{kHz}.$

For a motor phase current at 20 kHz, the filter attenuates the fundamental by

$|H|=\frac{1}{\sqrt{1+(20/7.96)^2}}=0.37,$

or −8.6 dB. That is too much. Use a lower resistor or a smaller capacitor, or accept the attenuation and calibrate it.

The filter also affects the amplifier's stability. A capacitive load directly on the op-amp output can oscillate; use a series resistor or a dedicated filter buffer.

### 2.6 Shunt thermal drift

For a 50 ppm/°C shunt and a 50 °C rise:

$\frac{\Delta R}{R}=50\times10^{-6}\times50=0.25\%.$

At 10 A, the reading drifts by 25 mA. If the shunt's TCR is 100 ppm/°C, the drift is 50 mA. A 0.1% current measurement needs a low-TCR shunt (25 ppm/°C or better) and a temperature compensation or calibration.

### 2.7 Isolated sensor scaling

A Hall-effect sensor may have a sensitivity of 40 mV/A and an offset of 2.5 V at zero current. For a ±50 A range:

$V_{out}=2.5\pm(40\,\text{mV/A})(50\,\text{A})=2.5\pm2.0\,\text{V}.$

The output swings from 0.5 V to 4.5 V. The ADC's input range must accommodate the offset and the swing; a 3.3 V ADC needs a divider or a different sensor. The offset's drift and the sensitivity's tolerance are part of the error budget.

---

## 3. Worked numerical example

### 3.1 48 V, 10 A high-side shunt

**Given:** $V_{supply}=48\,\text{V}$, $R_{shunt}=10\,\text{m}\Omega$, $I=10\,\text{A}$, $R_1=R_3=1\,\text{k}\Omega$, $R_2=R_4=49.9\,\text{k}\Omega$.

| Quantity | Hand | Simulation | Notes |
|---|---:|---:|---|
| Shunt voltage | 100 mV | 100 mV | $IR$ |
| Shunt power | 1.00 W | — | $I^2R$ |
| Gain | 49.9 | 49.9 | $R_2/R_1$ |
| Output at 10 A | 4.99 V | 4.988 V | Finite gain |
| Output at 0 A | 0 V | 0.5 mV | Op-amp offset |
| Common-mode at 10 A | 47.9 V | 47.9 V | $48-0.1$ |
| CMRR, 1% mismatch | 74.1 dB | 74.1 dB | $R_2$ high |
| Output error at 0 A | −0.471 V | −0.4708 V | Common-mode |
| Output at 10 A, mismatch | 4.52 V | 4.567 V | 8.4% error |
| Kelvin error, 10 mΩ lead | 2× | 2× | Doubles reading |

The ideal output at 10 A is 4.99 V; the simulation's 4.988 V is 0.04% low. The zero-current offset of 0.5 mV is 0.01% of full scale—excellent for a teaching model. A real diff amp's offset is larger and drifts.

### 3.2 Resistor mismatch

With $R_2=50.4\,\text{k}\Omega$ (+1%) and the other resistors at their nominal values:

- 0 A: **−0.4708 V**.
- 1 A: 0.0329 V.
- 5 A: 2.0479 V.
- 10 A: 4.5666 V.

The error is not a small offset; it is a common-mode gain that scales with the 48 V rail. At 0 A, the output should be 0 V but is −0.471 V. At 10 A, the output should be 4.99 V but is 4.57 V. The 1% resistor mismatch destroys the measurement.

A monolithic current-sense amplifier with 0.1% matched resistors and 100 dB CMRR would give about 0.48 mV of input-referred error, or 48 mA at 10 A. That is 0.48%, not 8.4%.

### 3.3 Kelvin connection

`lesson17_kelvin.cir` compares two ideal gains:

- **Good:** sense across the 10 mΩ shunt only. At 10 A, output 5.000 V.
- **Bad:** sense across the shunt plus a 10 mΩ lead. At 10 A, output 10.000 V.

The ratio is exactly 2.0. The lead resistance is as large as the shunt, so the reading doubles. In a real layout, the lead resistance may be 1–5 mΩ, giving a 10–50% error. Kelvin sensing is not optional for a low-value shunt.

### 3.4 CMRR requirement

For a 48 V common-mode and a 10 mΩ shunt, the input-referred common-mode error is

$V_{in,cm}=\frac{48}{10^{CMRR/20}}.$

| CMRR | Input error | Current error at 10 mΩ | % of 10 A |
|---:|---:|---:|---:|
| 60 dB | 48 mV | 4.8 A | 48% |
| 80 dB | 4.8 mV | 0.48 A | 4.8% |
| 100 dB | 0.48 mV | 48 mA | 0.48% |
| 120 dB | 48 µV | 4.8 mA | 0.048% |

A 1% current accuracy needs about 94 dB. The 1% resistor diff amp's 74 dB is far short.

### 3.5 Shunt thermal and filter numbers

For a 10 mΩ, 2 W shunt at 10 A:

$P=1\,\text{W}.$

With a 50 °C/W thermal resistance, the rise is 50 °C. A 50 ppm/°C TCR gives 0.25% drift. A 100 ppm/°C gives 0.5%.

For a 1 kΩ/10 nF input filter:

$f_c=7.96\,\text{kHz}.$

At 20 kHz, the attenuation is −8.6 dB. For a 20 kHz current loop, use 1 kΩ/1 nF (79.6 kHz) or 100 Ω/10 nF (79.6 kHz), and check the amplifier's stability with the capacitive load.

---

## 4. Circuit

### 4.1 High-side shunt and diff amp

```text
48 V ── Rshunt 10 mΩ ── load
         │       │
        sense+  sense−
         │       │
        R1       R3
         │       │
        V+       V−
         │       │
        op-amp diff amp ── Vout
```

**Netlist (`../embedded_sim/lesson17_shunt.cir`):**

```ngspice
* Lesson 17: high-side 10 mOhm shunt, 48 V common mode, gain 49.9
Vcm cm 0 DC 48
Rshunt cm load 0.01
Iload load 0 DC 10
R1 load n1 1k
R2 n1 out 49.9k
R3 cm p 1k
R4 p 0 49.9k
Eop out 0 p n1 1e5
Rload out 0 10k

.control
dc Iload 0 10 0.1
setplot dc1
wrdata lesson17_shunt.txt v(out) v(load) v(cm)
.endc
.end
```

![Schematic — Lesson 17: high-side 10 mOhm shunt, 48 V common mode, gain 49.9](../figures/lesson-17-high-side-10-mohm-shunt-48-v-common-mode-gain-49-9.png)

![Waveform — Lesson 17: high-side 10 mOhm shunt, 48 V common mode, gain 49.9](../graphs/lesson17_shunt.png)

The op-amp is a behavioral high-gain block. The input nodes `p` and `n1` are the difference amplifier's summing nodes; the resistors set the gain and the common-mode rejection. The 48 V common mode is applied to the `cm` node, and the load current flows through the shunt.

### 4.2 Mismatch variant

`lesson17_shunt_mismatch.cir` changes `R2` to 50.4 kΩ, a 1% increase. The gain becomes 50.4, and the bridge is no longer balanced at common mode. The output at 0 A is −0.4708 V.

### 4.3 Kelvin bench

```ngspice
* Lesson 17: Kelvin sense versus sense after a 10 mOhm lead
Vcm cm 0 DC 48
Rshunt cm n1 0.01
Rlead n1 load 0.01
Iload load 0 DC 10
Egood good 0 cm n1 50
Ebad bad 0 cm load 50
Rg good 0 10k
Rb bad 0 10k
```

The good channel senses across `cm`–`n1`, the shunt only. The bad channel senses across `cm`–`load`, which includes the 10 mΩ lead. At 10 A, the good output is 5.000 V and the bad output is 10.000 V.

### 4.4 Practical current-sense chain

```text
Shunt ── Kelvin pair ── RC filter ── current-sense amp ── RC filter ── ADC
   │                         │
  power copper             guard / ground
```

The first RC filter is at the amplifier input; the second is at the ADC. The amplifier's output should not drive a large capacitive load directly; use a series resistor or a buffer. The ADC's input filter capacitor supplies the sampling charge.

For a high-voltage motor phase, use an isolated amplifier or a Hall sensor. The isolation barrier's creepage and clearance are safety requirements, not layout preferences. The current sensor's common-mode transient immunity must survive the inverter's switching edges.

### 4.5 Layout notes

- Use a four-terminal (Kelvin) shunt footprint; the sense pads are inside the power pads.
- Run the sense pair as a tight differential pair from the shunt to the amplifier.
- Do not route the sense pair under the shunt or the power copper.
- Keep the amplifier's input filter close to its pins; the filter's return should be the amplifier's reference, not the power ground.
- Separate the power ground and the signal ground at one point; the shunt's power current must not flow through the signal ground.
- For a high-side shunt, check the amplifier's common-mode range at the maximum supply and the minimum load current.
- Provide a test point at the amplifier output and a way to inject a known current for calibration.

---

## 5. Analysis commands

```bash
ngspice -b lesson17_shunt.cir
ngspice -b lesson17_shunt_mismatch.cir
ngspice -b lesson17_kelvin.cir
```

Extract the transfer function:

```python
import numpy as np
for fn in ("lesson17_shunt.txt", "lesson17_shunt_mismatch.txt"):
    d = np.loadtxt(fn)
    i, vout = d[:, 0], d[:, 1]
    print(fn)
    for target in (0, 1, 5, 10):
        j = np.argmin(abs(i - target))
        print(target, vout[j])
```

Extract the Kelvin ratio:

```python
import numpy as np
d = np.loadtxt("lesson17_kelvin.txt")
i, good, bad = d[:, 0], d[:, 1], d[:, 3]
for target in (5, 10):
    j = np.argmin(abs(i - target))
    print(target, good[j], bad[j], bad[j] / good[j])
```

> **Trap to avoid:** a difference amplifier's gain is not its CMRR. A high gain amplifies the common-mode error as well as the signal. The CMRR must be specified at the actual common-mode voltage and frequency.

> **Trap to avoid:** the op-amp's input common-mode range is not its supply range. A 5 V op-amp cannot measure a 48 V high-side shunt. Use a high-voltage current-sense amplifier or an isolated sensor.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Shunt voltage, 10 A | 100 mV | 100 mV | <0.1% | $IR$ |
| Shunt power, 10 A | 1.00 W | — | — | $I^2R$ |
| Gain | 49.9 | 49.9 | <0.1% | $R_2/R_1$ |
| Output at 10 A | 4.99 V | 4.988 V | 0.04% | Finite gain |
| Output at 0 A | 0 V | 0.5 mV | — | Op-amp offset |
| CMRR, 1% mismatch | 74.1 dB | 74.1 dB | — | $R_2$ high |
| Output at 0 A, mismatch | — | −0.4708 V | — | Common-mode gain |
| Output at 10 A, mismatch | — | 4.5666 V | 8.4% | Common-mode error |
| Kelvin ratio | 2.0 | 2.0 | <0.1% | Lead equals shunt |
| CMRR for 1% at 48 V | 93.6 dB | — | — | Input-referred |
| CMRR for 0.1% at 48 V | 113.6 dB | — | — | Input-referred |
| Filter cutoff, 1 k/10 n | 7.96 kHz | — | — | $1/(2\pi RC)$ |
| Shunt drift, 50 ppm/°C, 50 °C | 0.25% | — | — | TCR |
| Shunt thermal noise | 40.7 nV rms | — | — | 10 mΩ, 10 kHz |

The simulation's 0.5 mV offset at 0 A is an artifact of the behavioral op-amp's finite gain; a real amplifier's offset may be larger. The CMRR and Kelvin numbers are the important results: they are set by resistor matching and layout, not by the op-amp's gain.

---

## 7. Numericals to solve

1. **Shunt.** A 1 mΩ shunt carries 20 A. Calculate the voltage, power, and the error from a 100 µV amplifier offset. What shunt would give 100 mV at 20 A, and what power would it dissipate?

2. **High-side CMRR.** A 400 V high-side shunt has a 1 mΩ resistance and a 50 A full scale. The amplifier's CMRR is 80 dB. What is the input-referred common-mode error and the current error? What CMRR is needed for 1%?

3. **Difference amplifier.** A diff amp has $R_1=R_3=2\,\text{k}\Omega$, $R_2=R_4=100\,\text{k}\Omega$. Calculate the gain. If $R_2$ is 0.5% high, estimate the output at 0 V and 48 V common mode.

4. **Kelvin.** A 5 mΩ shunt is connected with 2 mΩ of lead resistance in the sense path. What is the reading error? What does a Kelvin connection change?

5. **Filter.** A current-sense amplifier has a 1 kΩ/100 nF input filter. Calculate the cutoff. If the current loop runs at 20 kHz, what is the attenuation at the fundamental? What filter would you use instead?

6. **Shunt drift.** A 10 mΩ shunt has a 100 ppm/°C TCR and a 40 °C rise at 15 A. Calculate the resistance change and the reading error. What if the shunt is 25 ppm/°C?

7. **Isolated sensor.** A Hall sensor has a 40 mV/A sensitivity, a 2.5 V offset, and a ±1% sensitivity tolerance. For a ±100 A range, what is the output swing? What ADC range is needed?

8. **Noise.** A 1 mΩ shunt at 300 K has a 10 kHz measurement bandwidth. Calculate the thermal noise voltage and the equivalent current noise. Compare it with a 100 µV amplifier offset.

**Selected checks:**

- (1) $V=20\,\text{mV}$; $P=0.4\,\text{W}$; a 100 µV offset is 0.5% of 20 mV. A 5 mΩ shunt gives 100 mV at 20 A and dissipates 2 W.
- (2) $V_{in,cm}=400/10^4=40\,\text{mV}$; with 1 mΩ, that is 40 A—80% of 50 A. For 1% (0.5 A, 0.5 mV), CMRR $=20\log(400/0.5\,\text{mV})=118\,\text{dB}$.
- (3) $G=50$. A 0.5% mismatch gives a common-mode gain of about 0.005; at 48 V, the output error is about 0.24 V, and the CMRR is about 80 dB.
- (4) The measured resistance is 7 mΩ instead of 5 mΩ, a 40% error. Kelvin sensing removes the lead resistance from the measurement.
- (5) $f_c=1/(2\pi(1\,\text{k})(100\,\text{n}))=1.59\,\text{kHz}$; at 20 kHz, attenuation $=1/\sqrt{1+(12.6)^2}=0.079$, or −22 dB—too much. Use 10 nF (15.9 kHz) or 1 nF (159 kHz).
- (6) $\Delta R/R=100\times10^{-6}\times40=0.4\%$; at 15 A, the reading error is 60 mA. A 25 ppm/°C shunt gives 0.1%, or 15 mA.
- (7) $V=2.5\pm4.0\,\text{V}$, so 0.5–4.5 V. The ADC needs a 0–5 V range or a divider/level shift; a 3.3 V ADC cannot accept the full swing.
- (8) $V_n=40.7\,\text{nV}$ for 10 mΩ; for 1 mΩ, $V_n=12.9\,\text{nV}$, equivalent to 12.9 µA. The 100 µV offset is much larger than the thermal noise.

---

## Errata and traps

- **A shunt is not an ideal resistor.** It has TCR, power derating, inductance, and thermal EMF. The thermal EMF from a temperature gradient can be tens of µV—comparable to the signal at low currents.
- **The sense traces are part of the shunt.** If they share the power copper, the lead resistance adds to the measurement. Use a Kelvin footprint and route the sense pair away from the power current.
- **The difference amplifier's CMRR is set by resistor matching, not by the op-amp.** A 1% mismatch can give only 74 dB. Use 0.1% resistors or a monolithic current-sense amplifier.
- **The op-amp's common-mode range is not its supply range.** A 5 V op-amp cannot measure a 48 V high-side shunt. Check the absolute maximum and the common-mode input range.
- **The gain amplifies the offset and the common-mode error.** A gain of 50 turns a 1 mV input offset into 50 mV at the output. Budget the input-referred errors, not the output errors.
- **The filter's cutoff must match the current loop's bandwidth.** A 1.6 kHz filter on a 20 kHz motor current attenuates the fundamental and phase-shifts the loop. Use a faster filter or a dedicated current-sense amplifier with a higher bandwidth.
- **The shunt's self-heating changes the reading.** A 1 W shunt in a small package can rise 100 °C; a 100 ppm/°C TCR gives a 1% error. Use a larger package, a lower shunt, or temperature compensation.
- **A Hall sensor's offset and sensitivity drift with temperature.** The offset at zero current is not zero, and the sensitivity tolerance is several percent. Calibrate at production or use a closed-loop sensor.
- **An isolated sensor is not automatically safe.** The isolation barrier has a working voltage, a transient rating, creepage, clearance, and a common-mode transient immunity. Check the safety standard.
- **The simulation's diff amp is ideal except for the finite gain.** A real amplifier has input bias current, offset, noise, and a finite common-mode range. The bench shows the resistor mismatch and Kelvin effects, not the full amplifier error.

---

**Next:** Lesson 18 moves from current sensing to switching inductive loads: relays, low-side gate drive, flyback, gate charge, switching loss, and the thermal path.
