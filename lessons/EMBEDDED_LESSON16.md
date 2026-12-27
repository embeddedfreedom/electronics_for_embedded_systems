# Embedded Lesson 16 — Sensor Front Ends, Buffering, and Anti-Aliasing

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


**Reference:** Kester, *Sensor Signal Conditioning*; Analog Devices, *Linear Circuit Design Handbook*; the sensor datasheet; the ADC's sampling-network and anti-alias application notes; IEC 60751 (RTD) and thermocouple standards.

**Why this lesson:** a sensor is not a voltage source. It has a source impedance, a common-mode voltage, an offset, a drift, a cable, and a noise spectrum. The ADC has a sampling capacitor that demands charge and an anti-alias requirement that begins before the first sample. The front end is the contract between the sensor and the converter: it must preserve the signal, reject what is not signal, and deliver a charge the ADC can settle.

---

## 1. Concept

### 1.1 The sensor is a network, not a symbol

Common sensor types and their electrical behavior:

- **Resistive bridge / strain gauge:** a differential resistance change, usually millivolts, with a common-mode voltage set by the excitation. The source impedance is the bridge resistance, often 120–1000 Ω.
- **RTD:** a resistance that changes with temperature, typically 100 Ω or 1000 Ω at 0 °C, with a small temperature coefficient (about 0.385 Ω/°C for a Pt100). It needs an excitation current and a Kelvin connection.
- **Thermocouple:** a small differential voltage (tens of µV/°C) with a large common-mode voltage and a cold-junction reference. It needs a low-offset, low-noise amplifier and often a bias network.
- **4–20 mA loop:** a current signal, often with a 24 V common-mode and a 250 Ω sense resistor. It needs isolation or a high-common-mode input.
- **Piezoelectric / charge sensor:** a high-impedance charge source; it needs a charge amplifier or a very high input impedance buffer.
- **Potentiometer / Hall / magnetic:** a ratiometric or single-ended voltage, often with a significant source impedance.

The first question is not “which op-amp?” It is “what is the source impedance, the common-mode voltage, the signal bandwidth, and the required accuracy?” The op-amp choice follows.

### 1.2 The Wheatstone bridge

A bridge with four resistors, one active gauge:

```text
Vex ── R1 ──┬── R2 ── 0
            │
           V+  (left midpoint)
Vex ── R3 ──┬── R4 ── 0
            │
           V−  (right midpoint)
```

For $R_1=R_2=R_3=R$ and $R_4=R+\Delta R$:

$V_+ = V_{ex}\frac{R_2}{R_1+R_2}=\frac{V_{ex}}{2},$

$V_- = V_{ex}\frac{R_4}{R_3+R_4}=V_{ex}\frac{R+\Delta R}{2R+\Delta R}.$

The differential output is

$V_{diff}=V_+-V_-\approx\frac{V_{ex}}{4}\frac{\Delta R}{R}$

for small $\Delta R/R$. The approximation is excellent for a strain gauge: a 1000 µε strain with a gauge factor of 2 gives $\Delta R/R=0.002$, and the exact factor is $1/(4+2\Delta R/R)$, which differs by 0.1%.

For $V_{ex}=5\,\text{V}$, $R=350\,\Omega$, and $\Delta R=0.7\,\Omega$:

$V_{diff}=\frac{5}{4}\frac{0.7}{350}=2.5\,\text{mV}.$

With a gain of 200, the output is 0.5 V. The bench gives 0.4995 V, a 0.1% error from the exact bridge equation and the amplifier's loading.

The bridge's common-mode voltage is about $V_{ex}/2=2.5\,\text{V}$. The amplifier must reject it. A 100 dB CMRR at 2.5 V leaves 25 µV of common-mode error—0.01 LSB at a 2.5 V full scale, but 1% of the 2.5 mV signal. The CMRR requirement is set by the signal, not by the ADC's full scale.

### 1.3 Bridge excitation and ratiometric measurement

The bridge output is proportional to $V_{ex}$. If the ADC's reference is the same $V_{ex}$, the measurement is ratiometric:

$\frac{V_{bridge}}{V_{ref}}\propto\frac{\Delta R}{R}.$

The excitation source's absolute accuracy cancels, as long as the reference and the bridge see the same voltage. This is why many bridge systems use the ADC's reference as the bridge excitation, or a shared reference buffer. The remaining error is the reference's noise and the bridge's thermal drift.

The excitation current also heats the bridge. A 350 Ω bridge at 5 V draws

$I=\frac{5}{350+350}=7.14\,\text{mA},$

and dissipates

$P=\frac{5^2}{700}=35.7\,\text{mW}.$

That is small, but a 120 Ω bridge at 10 V draws 41.7 mA and dissipates 0.417 W. The self-heating changes the gauge resistance and creates an offset. Pulse the excitation or use a lower voltage if self-heating matters.

### 1.4 Buffering and input bias current

An op-amp input is not infinite impedance. It has:

- **Input bias current:** the DC current into the input terminals, often pA to nA for CMOS, nA to µA for bipolar.
- **Input offset voltage:** the differential voltage needed to zero the output, often µV to mV.
- **Input offset drift:** the change in offset with temperature, often µV/°C.
- **Input noise:** voltage noise (nV/√Hz) and current noise (pA/√Hz).
- **Common-mode range:** the input voltage range over which the amplifier works.
- **Output swing:** how close the output can get to the rails.

For a high-impedance sensor, the bias current flows through the source resistance and creates an offset:

$V_{offset}=I_b R_s.$

For $I_b=1\,\text{nA}$ and $R_s=1\,\text{M}\Omega$:

$V_{offset}=1\,\text{mV}.$

That is 1.2 LSB at 3.3 V/12 bit—already significant. A CMOS amplifier with 1 pA bias current reduces it to 1 µV.

The op-amp's voltage noise also matters. A 10 nV/√Hz amplifier in a 1 kHz bandwidth has

$V_{n,rms}=10\,\text{nV}/\sqrt{\text{Hz}}\times\sqrt{1000\,\text{Hz}}=0.316\,\mu\text{V}_{rms}.$

That is small compared with a 2.5 mV signal. A 100 nV/√Hz amplifier gives 3.16 µV, still 0.13% of the signal. The current noise times the source impedance can dominate for high-impedance sensors.

### 1.5 Instrumentation amplifier

An instrumentation amplifier (in-amp) has a high input impedance, a differential gain set by one resistor, and a high CMRR. The classic three-op-amp topology:

```text
V+ ── A1 ── Rg ── A2 ── V−
        │              │
        └── difference amplifier ── Vout
```

The gain is

$G=1+\frac{2R_1}{R_g}$

for the three-op-amp topology, or a different formula for a two-op-amp in-amp. The CMRR is set by the matching of the difference amplifier's resistors and the op-amps' common-mode rejection. A discrete in-amp built from 1% resistors has a CMRR of about 40–50 dB; a monolithic in-amp with laser-trimmed resistors can exceed 100 dB.

For a bridge with a 2.5 V common-mode and a 2.5 mV signal, a 60 dB CMRR leaves 2.5 mV of common-mode error—as large as the signal. A 100 dB CMRR leaves 25 µV. The in-amp's CMRR specification is usually at DC and falls with frequency; check the curve at the excitation and noise frequencies.

### 1.6 Anti-aliasing

The ADC samples at $f_s$. Any input above $f_s/2$ folds into the baseband. The anti-alias filter must attenuate the out-of-band signals before the sampler. The required attenuation is

$A_{min}=20\log_{10}\left(\frac{V_{interferer}}{V_{allowed}}\right).$

For a 1 V interferer and a 1 mV allowed error, $A_{min}=60\,\text{dB}$. A first-order RC gives 20 dB/decade; a second-order Butterworth gives 40 dB/decade; a fourth-order gives 80 dB/decade. The filter order and the cutoff frequency are set by the signal bandwidth, the sample rate, and the interferer.

A second-order Sallen-Key low-pass with a Butterworth response has

$f_0=\frac{1}{2\pi\sqrt{R_1R_2C_1C_2}},$

and a gain of $K=1.586$ for the equal-component Butterworth case. The quality factor is

$Q=\frac{\sqrt{R_1R_2C_1C_2}}{C_1(R_1+R_2)}$

for the Sallen-Key topology; for equal resistors and capacitors, $Q=1/3$ and the gain is 1.586 for a Butterworth response. The exact design equations depend on the topology; use the filter vendor's tool or a textbook.

For $R=15.9\,\text{k}\Omega$ and $C=10\,\text{nF}$:

$f_0=\frac{1}{2\pi(15.9\,\text{k})(10\,\text{nF})}=1.001\,\text{kHz}.$

The bench's gain at 1 kHz is +1.01 dB because the passband gain is 1.586 (+4.0 dB) and the Butterworth response is −3 dB at $f_0$: $4.0-3.0=+1.0\,\text{dB}$. At 10 kHz, the gain is −36 dB; at 20 kHz, −48 dB; at 50 kHz, −64 dB.

The first-order RC with the same 1 kHz cutoff gives −3 dB at 1 kHz, −20 dB at 10 kHz, −26 dB at 20 kHz, and −34 dB at 50 kHz. The second-order filter is 16 dB better at 10 kHz and 30 dB better at 50 kHz. That is the difference between a 1 V interferer becoming 16 mV or 1 mV.

### 1.7 The ADC interface

The filter's output drives the ADC's sampling capacitor. The interface has three jobs:

1. **Settle the sampling charge.** The source resistance and the ADC's switch resistance must be small enough for the acquisition time.
2. **Absorb the kickback.** A local capacitor at the ADC pin supplies the charge; the filter resistor isolates the sensor.
3. **Limit noise bandwidth.** The filter's cutoff should be below the sampling frequency's alias band, not just above the signal bandwidth.

A common interface is a 1 kΩ series resistor and a 100 nF capacitor at the ADC pin. The RC cutoff is 1.59 kHz; the capacitor supplies the sampling charge. The 1 kΩ resistor also isolates the ADC's kickback from the sensor. For a higher signal bandwidth, scale the resistor and capacitor together.

---

## 2. Hand derivation

### 2.1 Bridge output

For a quarter-bridge with one active gauge:

$V_{diff}=V_{ex}\left(\frac{1}{2}-\frac{R+\Delta R}{2R+\Delta R}\right).$

Simplify:

$V_{diff}=V_{ex}\frac{\Delta R}{2(2R+\Delta R)}.$

For $\Delta R\ll R$:

$V_{diff}\approx V_{ex}\frac{\Delta R}{4R}.$

For $V_{ex}=5\,\text{V}$, $R=350\,\Omega$, $\Delta R=0.7\,\Omega$:

$V_{diff}=5\frac{0.7}{4(350)}=2.5\,\text{mV}.$

The exact value is

$V_{diff}=5\frac{0.7}{2(700.7)}=2.4975\,\text{mV}.$

The approximation is 0.1% high. The bench's 0.4995 V output with a gain of 200 corresponds to 2.4975 mV, matching the exact value.

### 2.2 Gauge factor and strain

The gauge factor is

$GF=\frac{\Delta R/R}{\epsilon}.$

For $GF=2$ and $\epsilon=1000\,\mu\epsilon=0.001$:

$\frac{\Delta R}{R}=0.002,\qquad \Delta R=0.002(350)=0.7\,\Omega.$

A 100 µε strain gives 0.07 Ω and 0.25 mV at 5 V excitation. The signal is small; the front end's offset and noise must be smaller.

### 2.3 Common-mode error

The bridge's common-mode voltage is

$V_{cm}\approx\frac{V_{ex}}{2}=2.5\,\text{V}.$

The in-amp's output error from finite CMRR is

$V_{cm,error}=\frac{V_{cm}}{10^{CMRR/20}}.$

For CMRR = 80 dB:

$V_{cm,error}=\frac{2.5}{10^4}=250\,\mu\text{V}.$

That is 10% of the 2.5 mV signal. For CMRR = 100 dB:

$V_{cm,error}=25\,\mu\text{V}=1\%$ of the signal.

The CMRR must be at least

$CMRR_{min}=20\log_{10}\left(\frac{V_{cm}}{V_{error,max}}\right).$

For $V_{error,max}=2.5\,\mu\text{V}$ (0.1% of the signal):

$CMRR_{min}=20\log_{10}\left(\frac{2.5}{2.5\,\mu}\right)=120\,\text{dB}.$

That is a tall order for a discrete in-amp. A monolithic in-amp with 120 dB CMRR, or a ratiometric/chopped topology, is needed for 0.1% bridge accuracy.

### 2.4 Sallen-Key filter

For the equal-component Sallen-Key low-pass:

$f_0=\frac{1}{2\pi RC}.$

For $R=15.9\,\text{k}\Omega$, $C=10\,\text{nF}$:

$f_0=1.001\,\text{kHz}.$

The transfer function is

$H(s)=\frac{K}{1+s/(Q\omega_0)+(s/\omega_0)^2},$

with $K=1.586$ and $Q=0.707$ for a Butterworth response. The magnitude at $f$ is

$|H(f)|=\frac{K}{\sqrt{(1-(f/f_0)^2)^2+(f/(Qf_0))^2}}.$

At $f=10f_0$, the denominator is approximately $(100)^2$, so $|H|\approx1.586/100=0.0159$, or −36 dB. The bench gives −36 dB. At $f=2f_0$, the denominator is about 9, so $|H|\approx0.176$, or −15 dB; the bench's −8.2 dB at 2 kHz is higher because the filter is only second-order and the gain is 1.586. The exact value at 2 kHz is about −9.5 dB; the bench's −8.24 dB is close.

### 2.5 First-order RC

For a first-order RC:

$|H(f)|=\frac{1}{\sqrt{1+(f/f_0)^2}}.$

At $f=10f_0$:

$|H|=\frac{1}{\sqrt{101}}=0.0995,$

or −20 dB. At $f=50f_0$:

$|H|=\frac{1}{\sqrt{2501}}=0.020,$

or −34 dB.

The first-order filter is cheaper and has a lower component count, but it needs a much lower cutoff to achieve the same attenuation at the alias frequency. A lower cutoff reduces the signal bandwidth and increases the settling time.

### 2.6 Filter and ADC settling

The filter's output resistance and the ADC's sampling capacitor form an RC. For a 1 kΩ filter resistor and a 12 pF sampling capacitor:

$\tau=(1\,\text{k}\Omega)(12\,\text{pF})=12\,\text{ns}.$

For a 1 µs acquisition, that is 83 time constants—fully settled. The 100 nF filter capacitor supplies the charge and isolates the sensor. The filter resistor also limits the kickback current into the sensor.

The filter's cutoff and the ADC's sample rate must be chosen together. A 1 kHz filter with a 10 kS/s sample rate has a 5 kHz Nyquist; the filter attenuates 10 kHz by 36 dB, but a 9 kHz interferer is only 8 kHz from the cutoff and may not be attenuated enough. Higher-order filters or a higher sample rate with digital filtering are the options.

---

## 3. Worked numerical example

### 3.1 350 Ω bridge, one active gauge

**Given:** $V_{ex}=5\,\text{V}$, $R_1=R_2=R_3=350\,\Omega$, $R_4=350.7\,\Omega$, gain 200.

| Quantity | Hand | Simulation | Notes |
|---|---:|---:|---|
| Left midpoint | 2.500 V | 2.500 V | $V_{ex}/2$ |
| Right midpoint | 2.5025 V | 2.5025 V | Exact bridge |
| Differential | 2.4975 mV | 2.4975 mV | $\Delta R=0.7\,\Omega$ |
| Amplifier output | 0.4995 V | 0.4995 V | Gain 200 |
| Zero-strain output | 0 V | 0 V | Matched bridge |
| Bridge current | 7.14 mA | — | $5/700$ |
| Bridge power | 35.7 mW | — | $V^2/R$ |

A zero-strain bridge with four matched 350 Ω resistors gives exactly 0 V. The bench's `lesson16_bridge_zero.cir` confirms 0 V. In a real bridge, the resistor tolerance and the gauge's zero offset produce a few millivolts of offset; the front end must handle it without saturating.

### 3.2 Anti-alias filter comparison

**Given:** 1 kHz Butterworth, $R=15.9\,\text{k}\Omega$, $C=10\,\text{nF}$, gain 1.586.

| Frequency | 2nd-order | 1st-order RC | Difference |
|---:|---:|---:|---:|
| 100 Hz | +4.01 dB | −0.04 dB | Passband gain |
| 1 kHz | +1.01 dB | −3.01 dB | Cutoff |
| 2 kHz | −8.24 dB | −6.97 dB | Near cutoff |
| 10 kHz | −35.98 dB | −20.03 dB | 16 dB |
| 20 kHz | −47.98 dB | −26.00 dB | 22 dB |
| 50 kHz | −63.98 dB | −33.99 dB | 30 dB |

At 10 kHz, the second-order filter reduces a 1 V interferer to 15.9 mV; the first-order filter leaves 99.5 mV. At 50 kHz, the second-order leaves 0.63 mV; the first-order leaves 20 mV. The second-order filter is the minimum for a 12-bit system with a 1 V out-of-band interferer and a 1 mV budget at 50 kHz—and it is still marginal at 10 kHz.

### 3.3 Aliasing at 9.4 kHz

A 9.4 kHz interferer sampled at 10 kHz aliases to 600 Hz. The second-order filter's gain at 9.4 kHz is about −35.4 dB, so a 1 V interferer becomes 17 mV, or 21 LSB. The first-order filter's gain is −19.5 dB, so it becomes 106 mV, or 132 LSB. If the interferer is 1 V and the budget is 1 LSB, neither filter is enough; a fourth-order filter or a higher sample rate is required.

The lesson is not “use a second-order filter.” It is “calculate the attenuation at the actual alias frequency and compare it with the actual interferer.” A filter that is adequate for a 1 kHz signal may be inadequate for a 9.4 kHz interferer.

### 3.4 Common-mode and CMRR

For a 2.5 V bridge common-mode and a 2.5 mV signal:

| CMRR | Common-mode error | Fraction of signal |
|---:|---:|---:|
| 60 dB | 2.5 mV | 100% |
| 80 dB | 250 µV | 10% |
| 100 dB | 25 µV | 1% |
| 120 dB | 2.5 µV | 0.1% |

A 60 dB in-amp is useless for this bridge; the common-mode error is as large as the signal. A 100 dB in-amp gives 1% accuracy before calibration. A 120 dB in-amp or a ratiometric/chopped topology is needed for 0.1%.

### 3.5 Input bias current

For a 1 MΩ source and a 1 nA bias current:

$V_{offset}=(1\,\text{nA})(1\,\text{M}\Omega)=1\,\text{mV}.$

At 3.3 V/12 bit, that is 1.24 LSB. A CMOS amplifier with 1 pA bias current gives 1 µV, or 0.001 LSB. The bias current is a first-order choice for high-impedance sensors.

---

## 4. Circuit

### 4.1 Bridge and in-amp

```text
Vex ── R1 ──┬── R2 ── 0
            │
           V+
Vex ── R3 ──┬── R4 ── 0
            │
           V−

V+ ── in-amp + ── Vout
V− ── in-amp −
```

**Netlist (`../embedded_sim/lesson16_bridge.cir`):**

```ngspice
* Lesson 16: 350 ohm Wheatstone bridge, one active gauge, gain 200
Vex vex 0 DC 5
R1 vex l 350
R2 l 0 350
R3 vex r 350
R4 r 0 350.7
Eamp out 0 r l 200
Rload out 0 10k

.control
op
print v(l) v(r) v(out)
dc Vex 0 5 0.1
setplot dc1
wrdata lesson16_bridge.txt v(out) v(r) v(l)
.endc
.end
```

![Schematic — Lesson 16: 350 ohm Wheatstone bridge, one active gauge, gain 200](../figures/lesson-16-350-ohm-wheatstone-bridge-one-active-gauge-gain-20.png)

![Waveform — Lesson 16: 350 ohm Wheatstone bridge, one active gauge, gain 200](../graphs/lesson16_bridge.png)

The behavioral gain block `Eamp` has infinite input impedance, so it does not load the bridge. A real in-amp has a input impedance of GΩ to TΩ, but its bias current and capacitance still matter. The 10 kΩ load is a stand-in for the next stage.

### 4.2 Sallen-Key anti-alias filter

```text
Vin ── R1 ── a ── R2 ── b ──┬── op-amp + ── Vout
              │             │
             C1             C2
              │             │
             Vout          0
```

**Netlist (`../embedded_sim/lesson16_antialias.cir`):**

```ngspice
* Lesson 16: 1 kHz, 2nd-order Butterworth Sallen-Key anti-alias filter
Vin in 0 DC 0 AC 1
R1 in a 15.9k
R2 a b 15.9k
C1 a out 10n
C2 b 0 10n
Eop out 0 b 0 1.586

.control
ac dec 50 10 100k
setplot ac1
wrdata lesson16_antialias.txt vdb(out) vp(out)
.endc
.end
```

![Schematic — Lesson 16: 1 kHz, 2nd-order Butterworth Sallen-Key anti-alias filter](../figures/lesson-16-1-khz-2nd-order-butterworth-sallen-key-anti-alias-.png)

![Waveform — Lesson 16: 1 kHz, 2nd-order Butterworth Sallen-Key anti-alias filter](../graphs/lesson16_antialias.png)

The op-amp is an ideal behavioral gain block. A real op-amp's finite bandwidth, slew rate, and output impedance add phase shift and limit the high-frequency attenuation. For a 1 kHz filter, a 1 MHz op-amp is adequate; for a 100 kHz filter, check the gain-bandwidth and the slew rate.

### 4.3 First-order RC

```ngspice
* Lesson 16: first-order RC anti-alias filter, 1 kHz
Vin in 0 DC 0 AC 1
R1 in out 15.9k
C1 out 0 10n
```

The RC is simpler and cheaper, but its attenuation is only 20 dB/decade. It is adequate when the alias frequency is far above the cutoff and the interferer is small.

### 4.4 ADC interface

```text
Sensor ── Rf 1k ──┬── ADC pin
                  │
                 Cf 100 nF
                  │
                 GND
```

The 100 nF capacitor supplies the sampling charge; the 1 kΩ resistor isolates the sensor and forms a 1.59 kHz low-pass. The ADC's sampling capacitor sees the 100 nF in parallel with the source, so the kickback is small. The resistor's thermal noise is

$V_n=\sqrt{4kTRB}=\sqrt{4(1.38\times10^{-23})(300)(1000)(1000)}=4.07\,\mu\text{V}_{rms}$

for a 1 kHz bandwidth. That is 0.005 LSB at 3.3 V/12 bit—negligible compared with the sensor's own noise.

### 4.5 Layout notes

- Keep the bridge and the in-amp close; the bridge's differential traces should be short and matched.
- Use a star ground for the bridge excitation return and the in-amp's reference; do not let the excitation current flow through the signal return.
- Put the anti-alias filter close to the ADC, not at the sensor. The filter's capacitor should have a short return to the ADC's analog ground.
- Keep the filter's input trace away from digital lines and the switching regulator's inductor.
- Guard the high-impedance input with a ground trace if the board is humid or dirty.
- Provide test points at the bridge midpoints, the in-amp output, and the filter output.

---

## 5. Analysis commands

```bash
ngspice -b lesson16_bridge.cir
ngspice -b lesson16_bridge_zero.cir
ngspice -b lesson16_antialias.cir
ngspice -b lesson16_antialias_rc.cir
```

Extract the bridge output:

```python
import numpy as np
d = np.loadtxt("lesson16_bridge.txt")
vex, vout, vr, vl = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
j = np.argmin(abs(vex - 5))
print("Vout", vout[j], "diff", vr[j] - vl[j])
```

Extract the filter response:

```python
import numpy as np
for fn in ("lesson16_antialias.txt", "lesson16_antialias_rc.txt"):
    d = np.loadtxt(fn)
    f, db = d[:, 0], d[:, 1]
    print(fn)
    for target in (100, 1000, 2000, 10000, 20000, 50000):
        j = np.argmin(abs(f - target))
        print(target, db[j])
```

> **Trap to avoid:** the Sallen-Key filter's passband gain is not 1. The Butterworth gain of 1.586 is +4 dB; at the cutoff, the response is +1 dB, not −3 dB. If you need unity passband gain, use a different topology or add a divider.

> **Trap to avoid:** the filter's cutoff is not the alias frequency. A 1 kHz filter does not remove a 9.4 kHz interferer; it attenuates it by 35 dB. Calculate the attenuation at the actual alias frequency.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Bridge differential | 2.4975 mV | 2.4975 mV | <0.1% | Exact bridge |
| Amplifier output | 0.4995 V | 0.4995 V | <0.1% | Gain 200 |
| Zero-strain output | 0 V | 0 V | — | Matched bridge |
| Bridge current | 7.14 mA | — | — | $5/700$ |
| Bridge power | 35.7 mW | — | — | $V^2/R$ |
| CMRR 60 dB error | 2.5 mV | — | — | $V_{cm}/1000$ |
| CMRR 80 dB error | 250 µV | — | — | $V_{cm}/10^4$ |
| CMRR 100 dB error | 25 µV | — | — | $V_{cm}/10^5$ |
| 2nd-order at 10 kHz | −36 dB | −35.98 dB | 0.02 dB | Butterworth |
| 1st-order at 10 kHz | −20 dB | −20.03 dB | 0.03 dB | RC |
| 2nd-order at 50 kHz | −64 dB | −63.98 dB | 0.02 dB | Butterworth |
| 1st-order at 50 kHz | −34 dB | −33.99 dB | 0.01 dB | RC |
| 2nd-order at 1 kHz | +1 dB | +1.01 dB | 0.01 dB | Gain 1.586 |
| 1st-order at 1 kHz | −3 dB | −3.01 dB | 0.01 dB | RC |
| Filter resistor noise | 4.07 µV rms | — | — | 1 kΩ, 1 kHz |

The hand and simulation agree closely because the filters are ideal and the bridge is a simple resistor network. The real uncertainties are the sensor's tolerance, the in-amp's CMRR, the capacitor's tolerance, and the layout.

---

## 7. Numericals to solve

1. **Bridge output.** A 350 Ω bridge is excited at 5 V. One gauge has a gauge factor of 2 and a strain of 500 µε. Calculate $\Delta R$, the differential output, and the output after a gain of 100. What is the bridge current?

2. **Bridge power.** Repeat (1) with a 120 Ω bridge at 10 V excitation. Calculate the current, the power, and the differential output. Why might self-heating matter?

3. **CMRR.** A bridge has a 2.5 V common-mode and a 5 mV signal. The in-amp has 90 dB CMRR. What is the common-mode error? What CMRR is needed for 0.1% error?

4. **Bias current.** A sensor has a 10 MΩ source resistance. The op-amp's bias current is 2 nA. What is the offset? What bias current would keep the offset below 10 µV?

5. **Sallen-Key.** Design a 2 kHz Butterworth Sallen-Key filter with equal 10 nF capacitors. What resistors are needed? What is the passband gain? What is the attenuation at 20 kHz?

6. **First-order.** A 1 kHz RC filter is used before a 10 kS/s ADC. What is the attenuation at 9 kHz? Is it enough for a 1 V interferer and a 1 mV budget?

7. **Aliasing.** A 1 kHz signal is sampled at 8 kHz. A 7.5 kHz interferer is present. What alias frequency does it produce? What filter attenuation is needed to keep it below 0.5 LSB if the interferer is 2 V?

8. **ADC interface.** A 1 kΩ resistor and 100 nF capacitor drive a 12-bit ADC with a 12 pF sampling capacitor and a 1 µs acquisition. What is the settling time constant? Is the interface adequate?

**Selected checks:**

- (1) $\Delta R/R=2(500\times10^{-6})=0.001$; $\Delta R=0.35\,\Omega$; $V_{diff}=5(0.35)/(4(350))=1.25\,\text{mV}$; gain 100 gives 0.125 V; bridge current $=5/700=7.14\,\text{mA}$.
- (2) $R=120\,\Omega$: current $=10/240=41.7\,\text{mA}$; power $=10^2/240=0.417\,\text{W}$; $\Delta R=0.12\,\Omega$; $V_{diff}=10(0.12)/(4(120))=2.5\,\text{mV}$. Self-heating changes the gauge resistance and creates an offset; pulse the excitation or reduce the voltage.
- (3) $V_{error}=2.5/10^{4.5}=79\,\mu\text{V}$; for 5 µV (0.1% of 5 mV), CMRR $=20\log(2.5/5\,\mu)=114\,\text{dB}$.
- (4) $V=I_bR=2\,\text{nA}\times10\,\text{M}\Omega=20\,\text{mV}$; for 10 µV, $I_b\le10\,\mu\text{V}/10\,\text{M}\Omega=1\,\text{pA}$.
- (5) $R=1/(2\pi f_0C)=7.96\,\text{k}\Omega$; gain 1.586; at 20 kHz, $f/f_0=10$, attenuation about −40 dB plus the 4 dB gain, or −36 dB.
- (6) At 9 kHz, $f/f_0=9$, attenuation $=1/\sqrt{82}=0.110$, or −19.2 dB. A 1 V interferer becomes 110 mV—not enough for a 1 mV budget.
- (7) $|7.5-8|=0.5\,\text{kHz}$ alias. 2 V to 0.403 mV is a factor of 4960, or −73.9 dB. A second-order filter is not enough; use a fourth-order or a higher sample rate.
- (8) $\tau=1\,\text{k}\Omega\times12\,\text{pF}=12\,\text{ns}$; 1 µs is 83 time constants, so the interface is adequate. The 100 nF capacitor also supplies the kickback.

---

## Errata and traps

- **A bridge is not a differential voltage source with zero source impedance.** Its source impedance is comparable to the bridge resistance, and the common-mode voltage is half the excitation. The in-amp's bias current and CMRR matter.
- **A 100 dB CMRR at DC may be 60 dB at 10 kHz.** Read the CMRR-versus-frequency curve, not just the headline number.
- **A high input impedance is not infinite.** Bias current times source resistance is an offset. A 1 nA bias current into 1 MΩ is 1 mV.
- **A rail-to-rail op-amp is not rail-to-rail at both inputs and the output under all loads.** Check the input common-mode range and the output swing at the actual load.
- **The Sallen-Key filter's gain is part of the transfer function.** A gain of 1.586 is +4 dB; the filter is not unity-gain. If the ADC's full scale is set by the filter's passband, the gain matters.
- **The filter's component tolerances shift the cutoff and the Q.** A 5% capacitor and a 1% resistor can move the cutoff by several percent and change the peaking. Use 1% resistors and 5% C0G/NP0 capacitors for a stable filter.
- **A first-order RC is not enough for a 12-bit ADC with a fast sample rate.** The alias band is too close to the signal band. Use a higher-order filter or a higher sample rate.
- **The ADC's sampling capacitor is not the only capacitance.** The pin capacitance, the package, and the filter capacitor all interact. The filter resistor must isolate the sampling kickback from the sensor.
- **The filter's resistor contributes thermal noise.** A 1 kΩ resistor has 4 nV/√Hz; a 100 kΩ resistor has 40 nV/√Hz. For a low-noise front end, keep the resistors low and the capacitors high.
- **The bridge's self-heating is a systematic error.** A 0.417 W bridge can warm the gauge by several degrees, shifting the resistance. Pulse the excitation or use a lower voltage.
- **The simulation's in-amp is ideal.** A real in-amp has finite gain, bandwidth, slew rate, and output impedance. The bridge bench shows the resistor network, not the amplifier's dynamics.

---

**Next:** Lesson 17 takes the same front-end discipline to current sensing: Kelvin shunts, differential amplifiers, common-mode range, CMRR, and the difference between a current reading and a current measurement.
