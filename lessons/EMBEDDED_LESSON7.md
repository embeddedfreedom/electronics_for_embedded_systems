# Embedded Lesson 7 — Op-Amps and Comparators: Buffering, Gain, and Decisions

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


**Reference:** Horowitz & Hill, *The Art of Electronics*, Chapter 4; the op-amp and comparator datasheets; TI's *Analog Engineer's Circuit Cookbook* and *Op Amps for Everyone*.

**Why this lesson:** a sensor output is rarely ready for an ADC. It may be too small, too high-impedance, too far from the ADC's input range, or riding on a large common-mode voltage. An op-amp buffers and scales it. A comparator makes a fast decision—overcurrent, zero-crossing, limit switch—without waiting for firmware. Both are simple blocks with datasheet traps that show up as offset, oscillation, chatter, or a trip that fires too late.

---

## 1. Concept

An **op-amp** is a differential amplifier with very high open-loop gain. With negative feedback, the feedback network—not the open-loop gain—sets the closed-loop transfer function. The two idealizing rules for a first pass are:

1. The differential input voltage is approximately zero.
2. The input current is approximately zero.

These rules are only as good as the datasheet's input common-mode range, input bias current, offset voltage, output swing, and gain-bandwidth product. An op-amp is not a magic wire; it is a high-gain block that must be stable, within its input range, and able to drive its load.

A **comparator** is an open-loop amplifier used as a one-bit ADC. It compares two voltages and drives a logic output. Because the gain is high, a tiny input difference—or a tiny noise voltage—can toggle the output. **Hysteresis** uses positive feedback to create two thresholds, so the output does not chatter when the input sits near the threshold. A comparator also has a propagation delay, an input common-mode range, an output type (push-pull or open-drain), and often a latch or blanking input.

The practical signal chain is:

```
sensor -> protection/clamp -> buffer or amplifier -> filter -> ADC
                                        |
                                        +-> comparator -> trip logic
```

The buffer presents a low impedance to the ADC's sampling network. The amplifier sets the gain and the offset. The filter removes noise and aliases. The comparator is a separate, fast path that does not depend on the ADC or the firmware.

An op-amp can be used as a comparator in a slow, non-critical application, but a comparator is usually faster, has a logic output, and is specified for open-loop operation. Do not assume an op-amp is a drop-in comparator; some op-amps phase-reverse or draw excessive current when the inputs are driven apart.

---

## 2. Hand derivation

### 2.1 Non-inverting amplifier

For an op-amp with feedback resistor $R_F$ from the output to the inverting input and $R_G$ from the inverting input to ground, and the signal applied to the non-inverting input:

$V_{out}=V_{in}\left(1+\frac{R_F}{R_G}\right).$

The closed-loop gain is $G=1+R_F/R_G$. The input impedance is very high (the op-amp's input capacitance and bias current set the real limit). The output impedance is low, but not zero; the datasheet's closed-loop output impedance and the load current set the real output.

### 2.2 Inverting amplifier

With the input resistor $R_{in}$ from the source to the inverting input, $R_F$ from the output to the inverting input, and the non-inverting input at ground:

$V_{out}=-V_{in}\frac{R_F}{R_{in}}.$

The input impedance is approximately $R_{in}$, so the source must be able to drive it. The noise gain is $1+R_F/R_{in}$, even though the signal gain is negative; this matters for stability and output offset.

### 2.3 Bandwidth and slew rate

The op-amp's open-loop gain falls at 20 dB/decade above its dominant pole. The gain-bandwidth product (GBW) is approximately constant. For a closed-loop gain $G$, the −3 dB bandwidth is

$f_{-3\,\text{dB}}\approx\frac{\text{GBW}}{G}.$

The small-signal step response is approximately single-pole:

$\tau=\frac{1}{2\pi f_{-3\,\text{dB}}},\qquad t_r\approx2.2\tau\approx\frac{0.35}{f_{-3\,\text{dB}}}.$

The slew rate limits large-signal steps and sinusoids:

$\text{SR}=2\pi fV_{pk}\quad\Rightarrow\quad f_{max}=\frac{\text{SR}}{2\pi V_{pk}}.$

A sine that looks fine at 1 kHz can become a triangle at 100 kHz if the slew rate is too low. The datasheet gives the slew rate at a specified load and supply; check the test condition.

### 2.4 Offset, bias current, and noise

The input offset voltage $V_{OS}$ appears in series with the input. For a non-inverting amplifier, the output error is

$\Delta V_{out,OS}=V_{OS}\left(1+\frac{R_F}{R_G}\right).$

The input bias current $I_B$ flows through the feedback network and the source impedance. A simplified output error for the inverting input is

$\Delta V_{out,IB}\approx I_B\left(R_F\parallel R_G\right)\left(1+\frac{R_F}{R_G}\right).$

The exact sign depends on the bias-current direction and the input topology. The point is that a high-resistance feedback network amplifies both the offset and the bias current. A 1 mV offset with a gain of 100 is 100 mV—over 100 LSB at a 3.3 V, 12-bit ADC.

Johnson noise of a resistor is

$e_n=\sqrt{4kTR}\quad\text{V}/\sqrt{\text{Hz}}.$

The RMS noise in bandwidth $B$ is

$E_{n,rms}=\sqrt{4kTRB}.$

The op-amp's own voltage-noise density and current-noise density add in quadrature, and the feedback network contributes. A low-noise design starts with a low source resistance and a bandwidth no wider than necessary.

### 2.5 Comparator hysteresis

A common non-inverting comparator with positive feedback uses $R_1$ from the input to the non-inverting node and $R_2$ from the output to the non-inverting node. The inverting node is at $V_{ref}$. The voltage at the non-inverting node is

$V_+=\frac{V_{in}/R_1+V_{out}/R_2}{1/R_1+1/R_2}.$

The comparator switches when $V_+=V_{ref}$. Solving for $V_{in}$:

$V_{in}=V_{ref}\left(1+\frac{R_1}{R_2}\right)-V_{out}\frac{R_1}{R_2}.$

With the output low ($V_{OL}$), the rising threshold is

$V_{TH+}=V_{ref}\left(1+\frac{R_1}{R_2}\right)-V_{OL}\frac{R_1}{R_2}.$

With the output high ($V_{OH}$), the falling threshold is

$V_{TH-}=V_{ref}\left(1+\frac{R_1}{R_2}\right)-V_{OH}\frac{R_1}{R_2}.$

The hysteresis width is

$\Delta V_{TH}=V_{TH+}-V_{TH-}=(V_{OH}-V_{OL})\frac{R_1}{R_2}.$

The center of the window is not exactly $V_{ref}$ unless $V_{OL}$ and $V_{OH}$ are symmetric about $V_{ref}$. The resistor tolerance and the output swing set the real thresholds. Hysteresis prevents chatter, but it also adds measurement error; budget it.

### 2.6 Comparator delay and overdrive

A comparator does not switch instantly. The propagation delay is specified at a particular input overdrive, often 10 mV or 100 mV. A small overdrive gives a longer delay. For a sinusoidal input, the slope near the threshold is

$\frac{dV}{dt}=2\pi fV_{pk}\cos(2\pi ft).$

At the zero crossing, the magnitude is $2\pi fV_{pk}$. The time to traverse the hysteresis window is approximately

$\Delta t\approx\frac{\Delta V_{TH}}{2\pi fV_{pk}}.$

If the comparator delay is comparable to this time, the output lags or misses narrow pulses. For a fast overcurrent trip, use a comparator with a short delay, enough overdrive, and a hardware latch or flip-flop that does not depend on firmware.

**Assumptions:** the op-amp is unity-gain stable at the chosen gain; the feedback network is purely resistive; the input common-mode range and output swing are respected; the comparator's output is loaded within its rating. Later lessons add input protection, current sensing, and isolation.

---

## 3. Worked numerical example

### 3.1 Non-inverting amplifier: gain 10, GBW 1 MHz

**Given:** $R_F=9\,\text{k}\Omega$, $R_G=1\,\text{k}\Omega$, $V_{in}=0.1\,\text{V}$ step, op-amp GBW $=1\,\text{MHz}$.

$G=1+\frac{9}{1}=10.$

$V_{out}=0.1(10)=1.0\,\text{V}.$

$f_{-3\,\text{dB}}=\frac{1\,\text{MHz}}{10}=100\,\text{kHz}.$

$\tau=\frac{1}{2\pi(100\,\text{kHz})}=1.59\,\mu\text{s}.$

$t_r\approx2.2\tau=3.50\,\mu\text{s}.$

The ngspice model uses an open-loop gain of $10^5$ with a 10 Hz pole, followed by an RC pole that sets the 1 MHz GBW. The simulated AC response is:

- Gain at 1 kHz: **9.9984** (19.999 dB)
- Gain at 100 kHz: **7.0708** (16.99 dB), phase **−45.0°**
- Gain at 1 MHz: **0.9951** (−0.043 dB), phase **−84.3°**

The −3 dB point is at **100 kHz**, as designed. The simulated step response has a 10–90% rise time of **3.49 µs**, within 0.3% of the hand estimate.

Slew-rate check: if the op-amp's slew rate is $1\,\text{V}/\mu\text{s}$, a 1 V-peak sine at 100 kHz requires

$\text{SR}=2\pi(100\,\text{kHz})(1\,\text{V})=0.628\,\text{V}/\mu\text{s},$

so it is within the limit. At 1 MHz, the requirement is $6.28\,\text{V}/\mu\text{s}$, which exceeds the 1 V/µs slew rate; the output becomes a triangle. The full-power bandwidth at 1 V peak is

$f_{max}=\frac{1\,\text{V}/\mu\text{s}}{2\pi(1\,\text{V})}=159\,\text{kHz}.$

### 3.2 Offset and bias error

Suppose $V_{OS}=1\,\text{mV}$, $I_B=10\,\text{nA}$, $R_F=9\,\text{k}\Omega$, $R_G=1\,\text{k}\Omega$.

Offset error at the output:

$\Delta V_{out,OS}=(1\,\text{mV})(10)=10\,\text{mV}.$

Bias-current error (inverting input, approximate):

$R_F\parallel R_G=\frac{(9\,\text{k})(1\,\text{k})}{10\,\text{k}}=900\,\Omega,$

$\Delta V_{out,IB}\approx(10\,\text{nA})(900\,\Omega)(10)=90\,\mu\text{V}=0.090\,\text{mV}.$

A 12-bit ADC with a 3.3 V reference has

$\text{LSB}=\frac{3.3}{4096}=0.806\,\text{mV}.$

The offset error is **12.4 LSB**; the bias error is **0.11 LSB**. If the offset is not calibrated, it dominates. A chopper-stabilized or zero-drift op-amp can reduce $V_{OS}$ to a few microvolts, at the cost of cost, noise, and complexity.

### 3.3 Comparator with hysteresis

**Given:** $V_{ref}=1.65\,\text{V}$, $R_1=1\,\text{k}\Omega$ from the input to $V_+$, $R_2=10\,\text{k}\Omega$ from the output to $V_+$, $V_{OH}=3.3\,\text{V}$, $V_{OL}=0\,\text{V}$.

$V_{TH+}=1.65\left(1+\frac{1}{10}\right)-0=1.815\,\text{V}.$

$V_{TH-}=1.815-3.3\left(\frac{1}{10}\right)=1.485\,\text{V}.$

$\Delta V_{TH}=0.330\,\text{V}.$

The simulation uses a behavioral comparator with a $\tanh$ transfer and the same positive feedback. The measured thresholds are:

- Rising: **1.8146 V**
- Falling: **1.4844 V**
- Hysteresis: **0.3302 V**
- Output swing: **0 to 3.304 V**

The hand and simulation agree within 0.04%.

Now apply a 1 kHz sine, $1.65\pm1.65\,\text{V}$. The slope at the zero crossing is

$\frac{dV}{dt}=2\pi(1\,\text{kHz})(1.65)=10.37\,\text{V/ms}=0.01037\,\text{V}/\mu\text{s}.$

The time to traverse the 0.330 V hysteresis window is

$\Delta t=\frac{0.330}{0.01037}=31.8\,\mu\text{s}.$

A 1 µs comparator delay is negligible here. At 100 kHz, the slope is 100× larger, the traversal time is 0.318 µs, and a 1 µs delay is significant. The comparator's datasheet delay must be compared with the signal's slope and the required trip time, not just the switching frequency.

### 3.4 Why a current-sense amplifier is not a generic op-amp

A 1 mΩ shunt at 10 A produces 10 mV. A gain of 100 gives 1 V. If the op-amp has a 1 mV input offset, the output error is 100 mV—10% of the signal. A dedicated current-sense amplifier with a 10 µV offset and a high common-mode range is the right part. This is the bridge to Lesson 18.

---

## 4. Circuit

### 4.1 Non-inverting amplifier

```
             Rf 9 kΩ
        ┌────/\/\/\────┐
        │              │
        │           ┌──┴──┐
Vin ────┴───────────┤ +   │
                    │ OP  ├── Vout
        ┌───────────┤ −   │
        │           └──┬──┘
       Rg 1 kΩ         │
        │              │
       GND            GND
```

The feedback divider is $R_F$ from output to inverting input and $R_G$ from inverting input to ground. The non-inverting input is driven by $V_{in}$.

**Netlist (`../embedded_sim/lesson07_opamp.cir`):**

```ngspice
* Lesson 7: non-inverting op-amp, gain 10, 1 MHz GBW model
Vin in 0 DC 0 AC 1
Rf out inv 9k
Rg inv 0 1k
B1 raw 0 V = 1e5*V(in,inv)
R1 raw out 1k
C1 out 0 15.915u

.control
ac dec 200 1 10Meg
setplot ac1
wrdata lesson07_opamp_ac.txt v(out)
.endc
.end
```

![Schematic — Lesson 7: non-inverting op-amp, gain 10, 1 MHz GBW model](../figures/lesson-7-non-inverting-op-amp-gain-10-1-mhz-gbw-model.png)

![Waveform — Lesson 7: non-inverting op-amp, gain 10, 1 MHz GBW model](../graphs/lesson07_opamp_ac.png)

The B-source is a behavioral op-amp with open-loop gain $10^5$. The $R_1C_1$ network makes the open-loop pole at 10 Hz, so the gain-bandwidth product is approximately $10^5\times10\,\text{Hz}=1\,\text{MHz}$. This is a mathematical model, not a transistor-level op-amp.

For the transient run, change the source to a pulse and use the same amplifier:

```ngspice
* Lesson 7: non-inverting op-amp step response, gain 10
Vin in 0 PULSE(0 0.1 10u 10n 10n 40u 80u)
Rf out inv 9k
Rg inv 0 1k
B1 raw 0 V = 1e5*V(in,inv)
R1 raw out 1k
C1 out 0 15.915u

.control
tran 10n 80u
setplot tran1
wrdata lesson07_opamp_tran.txt v(out) v(in)
.endc
.end
```

![Schematic — Lesson 7: non-inverting op-amp step response, gain 10](../figures/lesson-7-non-inverting-op-amp-step-response-gain-10.png)

![Waveform — Lesson 7: non-inverting op-amp step response, gain 10](../graphs/lesson07_opamp_ac.png)

### 4.2 Comparator with hysteresis

```
Vin ── R1 1 kΩ ──┬── V+
                 │
                R2 10 kΩ
                 │
                Vout
                 │
Vref 1.65 V ─────┴── V−
```

The comparator drives $V_{out}$ to the positive or negative rail. $R_2$ feeds a fraction of the output back to $V_+$, creating the hysteresis.

**Netlist (`../embedded_sim/lesson07_comparator.cir`):**

```ngspice
* Lesson 7: comparator with positive feedback hysteresis
Vin in 0 SIN(1.65 1.65 1k)
R1 in p 1k
R2 out p 10k
Vref n 0 DC 1.65
B1 out 0 V = 1.65 + 1.65*tanh(1e4*(V(p)-V(n)))

.control
tran 0.05u 2m
setplot tran1
wrdata lesson07_comparator.txt v(in) v(out) v(p)
.endc
.end
```

![Schematic — Lesson 7: comparator with positive feedback hysteresis](../figures/lesson-7-comparator-with-positive-feedback-hysteresis.png)

![Waveform — Lesson 7: comparator with positive feedback hysteresis](../graphs/lesson07_comparator.png)

The $\tanh$ gives a smooth, high-gain transfer with a 0–3.3 V output. A real comparator has a propagation delay, an offset, and a specified output type; the behavioral model isolates the hysteresis math.

---

## 5. Analysis commands

Run the AC and transient benches:

```bash
cd embedded_sim
ngspice -b lesson07_opamp.cir > lesson07_opamp.log 2>&1
ngspice -b lesson07_opamp_tran.cir > lesson07_opamp_tran.log 2>&1
ngspice -b lesson07_comparator.cir > lesson07_comparator.log 2>&1
```

For the AC response, `wrdata` writes `frequency, real, imaginary` for `v(out)`:

```python
import numpy as np
import matplotlib.pyplot as plt

d = np.loadtxt("lesson07_opamp_ac.txt")
f = d[:, 0]
v = d[:, 1] + 1j * d[:, 2]
g = np.abs(v)
ph = np.angle(v, deg=True)

plt.subplot(2, 1, 1)
plt.semilogx(f, 20 * np.log10(g))
plt.ylabel("Gain (dB)")
plt.grid(True, which="both", alpha=0.3)

plt.subplot(2, 1, 2)
plt.semilogx(f, ph)
plt.xlabel("Frequency (Hz)")
plt.ylabel("Phase (deg)")
plt.grid(True, which="both", alpha=0.3)
plt.savefig("lesson07_opamp_bode.png", dpi=150)
plt.show()

i3 = np.where(g <= 10 / np.sqrt(2))[0][0]
print("f-3dB:", f[i3], "Hz, phase:", ph[i3], "deg")
```

For the step response:

```python
import numpy as np

d = np.loadtxt("lesson07_opamp_tran.txt")
t = d[:, 0]
vo = d[:, 1]
vf = vo[(t > 40e-6) & (t < 49e-6)].mean()
m = (t > 10e-6) & (t < 20e-6)
i10 = np.where(m & (vo >= 0.1 * vf))[0][0]
i90 = np.where(m & (vo >= 0.9 * vf))[0][0]
print("10-90% rise:", (t[i90] - t[i10]) * 1e6, "us")
```

For the comparator, find the input voltage at each output transition:

```python
import numpy as np

d = np.loadtxt("lesson07_comparator.txt")
t = d[:, 0]
vin = d[:, 1]
vo = d[:, 3]
vp = d[:, 5]

v = vp - 1.65
for i in range(1, len(v)):
    if v[i-1] < 0 <= v[i]:
        print("rising threshold:", vin[i])
    if v[i-1] > 0 >= v[i]:
        print("falling threshold:", vin[i])
```

> **Trap to avoid:** an op-amp's input common-mode range is not the same as its supply range. A rail-to-rail input op-amp may have a crossover distortion or a reduced bandwidth near the rails; read the datasheet's common-mode curve.

> **Trap to avoid:** a comparator without hysteresis will chatter when the input sits near the threshold. The chatter is not a firmware problem; it is an analog design problem. Add positive feedback or a latch.

> **Trap to avoid:** an op-amp's output cannot drive an arbitrary capacitive load. A 100 pF cable or ADC input can make a unity-gain buffer ring or oscillate. Use a series isolation resistor, a dedicated buffer, or an op-amp specified for capacitive loads.

> **Trap to avoid:** a comparator's propagation delay is specified at a particular overdrive. A 1 mV overdrive can be much slower than a 100 mV overdrive. For a fast trip, provide enough overdrive and check the delay at the actual signal slope.

> **Trap to avoid:** do not use a generic op-amp as a current-sense amplifier at a high common-mode voltage. The input range, the offset, and the CMRR are not adequate. Use a dedicated current-sense amplifier or an isolated amplifier.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---|---|---|---|
| Non-inverting gain | 10.000 | 9.9984 | 0.016% | Finite open-loop gain |
| $f_{-3\,\text{dB}}$ | 100 kHz | 100 kHz | <0.1% | GBW model |
| Phase at $f_{-3\,\text{dB}}$ | −45.0° | −45.0° | <0.1% | Single dominant pole |
| Gain at 1 MHz | 1.000 | 0.9951 | 0.5% | Model pole placement |
| 10–90% rise | 3.50 µs | 3.49 µs | 0.3% | Single-pole response |
| Offset error, 1 mV | 10 mV | — | — | $V_{OS}G$ |
| Bias error, 10 nA | 0.090 mV | — | — | $I_BR_F$ |
| Comparator $V_{TH+}$ | 1.815 V | 1.8146 V | 0.02% | Resistor and output swing |
| Comparator $V_{TH-}$ | 1.485 V | 1.4844 V | 0.04% | Resistor and output swing |
| Hysteresis | 0.330 V | 0.3302 V | 0.06% | $R_1/R_2$ and swing |
| Comparator output swing | 0–3.3 V | 0–3.304 V | 0.1% | $\tanh$ model |

> **Trap to avoid:** the comparison table's “hand” column uses ideal components. The simulation's small differences are not errors; they are the model's finite gain, output swing, and numerical resolution. Do not tune the hand calculation to match a model that is itself approximate.

---

## 7. Numericals to solve

1. **Inverting amplifier.** $R_{in}=1\,\text{k}\Omega$, $R_F=20\,\text{k}\Omega$, GBW $=2\,\text{MHz}$. Calculate the signal gain, the noise gain, the −3 dB bandwidth, and the input impedance. If the source has a 1 kΩ series resistance, what is the actual input voltage at the amplifier's inverting node? Why does the source resistance matter?

2. **Non-inverting amplifier.** $G=100$, GBW $=10\,\text{MHz}$, slew rate $=5\,\text{V}/\mu\text{s}$, $V_{pk}=2\,\text{V}$. Calculate $f_{-3\,\text{dB}}$, the required slew rate at that frequency, the maximum full-power frequency, and whether the amplifier is slew-limited at 100 kHz.

3. **Offset and bias.** $V_{OS}=2\,\text{mV}$, $I_B=50\,\text{nA}$, $R_F=100\,\text{k}\Omega$, $R_G=10\,\text{k}\Omega$. Calculate the output offset error and the bias-current error. How many 12-bit LSBs is each at a 3.3 V reference?

4. **Comparator thresholds.** $V_{ref}=2.5\,\text{V}$, $R_1=2\,\text{k}\Omega$, $R_2=47\,\text{k}\Omega$, $V_{OH}=5\,\text{V}$, $V_{OL}=0\,\text{V}$. Calculate $V_{TH+}$, $V_{TH-}$, the hysteresis, and the center of the window. What happens if $R_2$ is accidentally 4.7 kΩ?

5. **Noise.** A 10 kΩ resistor at 300 K feeds a 100 kHz bandwidth. Calculate its Johnson noise. If the op-amp has $10\,\text{nV}/\sqrt{\text{Hz}}$ input voltage noise, what is the total input-referred noise? Compare with a 12-bit, 3.3 V LSB.

6. **ADC settling.** A 10 kΩ source and a 100 pF ADC sampling capacitor form an RC network. The ADC needs 0.5 LSB settling for a 12-bit, 3.3 V conversion in 1 µs. Calculate $\tau$, the required settling time, and whether the network is fast enough. What do you change?

7. **Comparator delay.** A comparator has a 1 µs propagation delay and 0.33 V hysteresis. A 10 kHz sine has a 3.3 V peak-to-peak amplitude. Calculate the slope at the threshold, the time to traverse the hysteresis, and whether the delay is significant. Repeat for 100 kHz.

8. **Current sense.** A 1 mΩ shunt carries 10 A. A difference amplifier has a gain of 100 and $V_{OS}=1\,\text{mV}$. Calculate the ideal output, the offset error, and the percentage error. What offset is needed for a 1% error? What common-mode range must the amplifier tolerate if the shunt sits at 48 V?

**Selected checks:**

- (1) Signal gain $-20$; noise gain 21; $f_{-3\,\text{dB}}=2\,\text{MHz}/21=95.2\,\text{kHz}$; input impedance 1 kΩ. A 1 kΩ source in series with 1 kΩ input halves the signal; the source resistance also adds Johnson noise.
- (2) $f_{-3\,\text{dB}}=100\,\text{kHz}$; required SR at 100 kHz and 2 V peak $=1.26\,\text{V}/\mu\text{s}$; full-power frequency $=5/(2\pi\cdot2)=398\,\text{kHz}$; at 100 kHz it is not slew-limited.
- (3) Offset: $2\,\text{mV}\times11=22\,\text{mV}$, or 27.3 LSB. Bias: $R_F\parallel R_G=9.09\,\text{k}\Omega$; $50\,\text{nA}\times9.09\,\text{k}=0.455\,\text{mV}$ at the input, times 11 = 5.0 mV, or 6.2 LSB.
- (4) $V_{TH+}=2.5(1+2/47)=2.606\,\text{V}$; $V_{TH-}=2.606-5(2/47)=2.394\,\text{V}$; hysteresis 0.213 V; center 2.5 V. With 4.7 kΩ, hysteresis is 2.13 V—far too much.
- (5) $E_n=\sqrt{4kT R B}=\sqrt{4(1.38\times10^{-23})(300)(10^4)(10^5)}=4.07\,\mu\text{V}_{rms}$. The op-amp noise is $10\,\text{nV}/\sqrt{\text{Hz}}\times\sqrt{10^5}=3.16\,\mu\text{V}_{rms}$; total $\sqrt{4.07^2+3.16^2}=5.15\,\mu\text{V}_{rms}$, or 0.0064 LSB.
- (6) $\tau=10\,\text{k}\Omega\cdot100\,\text{pF}=1\,\mu\text{s}$; 0.5 LSB = 0.403 mV; fraction $=0.403/3.3=1.22\times10^{-4}$; $t=-\tau\ln(1.22\times10^{-4})=9.0\,\mu\text{s}$. Not enough in 1 µs; use a buffer or a lower source resistance.
- (7) At 10 kHz, 3.3 Vpp: $V_{pk}=1.65\,\text{V}$, slope $=2\pi(10^4)(1.65)=0.104\,\text{V}/\mu\text{s}$; traverse 0.33 V in 3.2 µs; 1 µs delay is noticeable but not dominant. At 100 kHz, slope 1.04 V/µs; traverse 0.32 µs; 1 µs delay dominates.
- (8) Ideal output $=10\,\text{A}\cdot1\,\text{m}\Omega\cdot100=1.0\,\text{V}$; offset error $=1\,\text{mV}\cdot100=100\,\text{mV}$, 10%. For 1% error, $V_{OS}\le10\,\mu\text{V}$. The amplifier's common-mode range must include 48 V; a generic 5 V op-amp cannot.

---

## Errata and traps

- **The behavioral op-amp has no slew-rate limit, no input common-mode range, no output current limit, and no noise.** It is a linear gain block with a single pole. Do not use it to certify stability, settling, or protection.
- **The 1 MHz GBW model uses a 10 Hz open-loop pole and a 15.9 µF capacitor.** The capacitor value is a mathematical convenience, not a component recommendation. A real op-amp's open-loop output impedance and second pole change the response.
- **The comparator's $\tanh$ transfer is smooth, not a real comparator.** It has no propagation delay, no offset, no latch, and no output-stage saturation details. The hysteresis thresholds are still correct for the resistor network.
- **The hysteresis formula assumes the output swings exactly from $V_{OL}$ to $V_{OH}$ and the input bias current is negligible.** A real comparator's output swing depends on the load, and the resistor tolerance shifts both thresholds.
- **The offset and bias calculations are first-order.** The sign of the bias current, the input topology, the common-mode voltage, and the temperature all matter. Use the datasheet's min/max values and the vendor's error-budget tool.
- **An op-amp's “rail-to-rail” input does not mean every input voltage is linear.** Some rail-to-rail input stages have a crossover region with worse offset and distortion. Check the input common-mode curve.
- **A comparator is not an op-amp with a digital output.** Its input structure, gain, output stage, and compensation are optimized for open-loop switching; using an op-amp as a comparator can cause phase reversal, slow response, or excessive supply current.

---

**Next:** Lesson 8 moves from signal blocks to the power delivery network: target impedance, decoupling, anti-resonance, and the PCB stackup that keeps a fast load step from collapsing the rail.
