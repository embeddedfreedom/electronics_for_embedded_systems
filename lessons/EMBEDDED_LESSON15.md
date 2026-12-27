# Embedded Lesson 15 — ADC Contract and Error Budget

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


**Reference:** the ADC datasheet (resolution, INL, DNL, offset, gain, reference, sampling network, timing); Kester, *Data Conversion Handbook*; Ott, *Noise Reduction Techniques*; the sensor and reference datasheets.

**Why this lesson:** a 12-bit ADC has 4096 codes, but a 12-bit *measurement* is a system property. The reference, the driver, the sampling network, the source impedance, the noise, the layout, and the firmware all contribute. “12-bit” on the front page means the converter resolves 1 part in 4096; it does not mean the answer is accurate to 1 part in 4096. This lesson builds the error budget from the reference to the pin.

---

## 1. Concept

### 1.1 Resolution, accuracy, and precision

- **Resolution** is the smallest code size: $LSB=V_{FS}/2^N$.
- **Accuracy** is how close the code is to the true value, including offset, gain, INL, and reference error.
- **Precision** is repeatability: noise, drift, and hysteresis.

A 12-bit, 3.3 V ADC has

$LSB=\frac{3.3}{4096}=0.8057\,\text{mV}.$

A 1% gain error is 33 mV, or 41 LSB. A 1 LSB offset is 0.8 mV. The gain error is 41× larger than the offset, but both matter. The error budget must include every term in the same units—volts, LSB, or ppm of full scale.

### 1.2 The transfer function is not a straight line

An ideal ADC transfer function is a staircase with 4096 equal steps. A real ADC has:

- **Offset error:** the code at zero input is not zero.
- **Gain error:** the slope is not exactly 1 LSB per LSB.
- **INL (integral nonlinearity):** the deviation of the actual transfer function from a straight line, in LSB.
- **DNL (differential nonlinearity):** the deviation of a code width from 1 LSB. A DNL of −1 LSB means a missing code; a DNL greater than +1 LSB means a wide code.
- **Monotonicity:** the output never decreases as the input increases. A DNL below −1 LSB implies non-monotonic behavior.
- **Total unadjusted error (TUE):** a combined spec that includes offset, gain, and INL, often at a particular reference and temperature.

INL and DNL are measured after offset and gain are calibrated, or they are specified as “unadjusted.” Read the test conditions. A 12-bit ADC with ±2 LSB INL has a best-case accuracy of about 2 LSB, or 1.6 mV, before reference and noise.

### 1.3 The reference is half the converter

For a unipolar ADC:

$V_{code}=V_{ref}\frac{code}{2^N}.$

A reference error maps directly to a gain error. A 0.1% reference error is 0.1% of full scale, or 4.1 LSB at 12 bits. A 10 ppm/°C reference over a 50 °C rise adds 500 ppm, or 2 LSB.

The reference also has noise. A 10 µV rms reference noise is 0.012 LSB at 3.3 V/4096; a 1 mV rms reference noise is 1.24 LSB. The reference's output capacitor and layout set its high-frequency noise. Do not assume the ADC's internal reference is as good as a standalone reference; check the datasheet.

### 1.4 Quantization noise

An ideal ADC with a uniformly distributed input and no other errors has a quantization error uniformly distributed between $-LSB/2$ and $+LSB/2$. Its rms value is

$q_{rms}=\frac{LSB}{\sqrt{12}}.$

For a full-scale sine wave of amplitude $V_{FS}/2$, the signal rms is $V_{FS}/(2\sqrt{2})$. The ideal signal-to-noise ratio is

$SNR=20\log_{10}\left(\frac{V_{FS}/(2\sqrt{2})}{LSB/\sqrt{12}}\right)=6.02N+1.76\,\text{dB}.$

For 12 bits:

$SNR=6.02(12)+1.76=74.0\,\text{dB}.$

That is the quantization limit. A real ADC's SNR includes thermal noise, clock jitter, reference noise, and distortion, so it is lower. ENOB is

$ENOB=\frac{SNR-1.76}{6.02}.$

A 12-bit ADC with 70 dB SNR has 11.3 ENOB. A 16-bit ADC with 80 dB SNR has 13.0 ENOB—the extra bits are below the noise floor.

### 1.5 Sampling is a charge-transfer problem

A SAR ADC samples the input by connecting a sampling capacitor $C_s$ to the input through a switch. The source sees a charge demand:

$\Delta Q=C_s(V_{in}-V_{cs,initial}).$

The source impedance and the switch resistance form an RC:

$\tau=(R_s+R_{sw})C_s.$

The settling error after acquisition time $t_{acq}$ is

$\epsilon=\exp\left(-\frac{t_{acq}}{\tau}\right).$

For 0.5 LSB accuracy at 12 bits:

$\epsilon\le\frac{0.5}{2^{12}}=1.22\times10^{-4}.$

The required number of time constants is

$n=-\ln(\epsilon)=9.01.$

For $t_{acq}=1\,\mu\text{s}$ and $C_s=12\,\text{pF}$:

$\tau\le\frac{1\,\mu\text{s}}{9.01}=111\,\text{ns},$

$R_s+R_{sw}\le\frac{111\,\text{ns}}{12\,\text{pF}}=9.25\,\text{k}\Omega.$

A 1 kΩ source is comfortable; a 10 kΩ source is marginal; a 100 kΩ source is hopeless in 1 µs. The bench confirms this.

### 1.6 Charge kickback

When the sampling switch closes, the sampling capacitor's initial voltage may differ from the source voltage. The source must supply the difference. If the source has a large series resistance and a small source capacitor, the source node is disturbed:

$\Delta V_{source}\approx\frac{C_s}{C_{source}+C_s}(V_{in}-V_{cs,initial}).$

For $C_s=12\,\text{pF}$, $C_{source}=100\,\text{nF}$, and a 3.3 V difference:

$\Delta V=\frac{12\,\text{pF}}{100\,\text{nF}+12\,\text{pF}}(3.3)=0.396\,\text{mV}.$

That is about 0.5 LSB. The kickback is small when the source capacitor is large, but a high-impedance sensor with a small capacitor sees a much larger disturbance. A buffer or a 100 nF capacitor at the ADC pin fixes it.

### 1.7 Aliasing

Sampling at $f_s$ maps an input at $f$ to

$f_{alias}=|f-Nf_s|,$

where $N$ is the nearest integer. A 9.4 kHz interferer sampled at 10 kHz appears at 600 Hz. The ADC cannot tell the difference. The anti-alias filter must attenuate the interferer before the sampler. The filter order is set by the required attenuation at the first alias frequency, not by the signal bandwidth alone.

For a 1 kHz signal and a 10 kHz sample rate, the first alias band is 9–11 kHz. A first-order RC at 1 kHz gives only −20 dB at 10 kHz; a second-order Butterworth gives −40 dB. If the interferer is 1 V and the ADC's noise budget is 1 mV, −40 dB is not enough. Lesson 16 develops the filter.

### 1.8 The error budget

Build the budget in volts, then convert to LSB:

| Term | Example | LSB at 3.3 V, 12 bit |
|---|---:|---:|
| Reference initial accuracy | 3.3 mV (0.1%) | 4.1 |
| Reference temp drift | 1.6 mV (50 ppm) | 2.0 |
| ADC INL | 1.6 mV (±2 LSB) | 2.0 |
| ADC offset | 0.8 mV (±1 LSB) | 1.0 |
| Gain error | 3.3 mV (0.1%) | 4.1 |
| Noise | 0.4 mV rms | 0.5 |
| Source settling | 0.4 mV | 0.5 |
| **RSS total** | **5.7 mV** | **7.1** |

The RSS total is

$\sigma_{total}=\sqrt{\sigma_1^2+\sigma_2^2+\cdots}.$

The worst-case sum is larger—about 14 LSB—but the RSS is the better estimate for independent random errors. Systematic errors (reference, gain) do not add in RSS unless they are calibrated; they add linearly. A real budget separates systematic and random terms.

If the requirement is ±0.1% of full scale (about ±4 LSB), the budget above fails. The fix is a better reference (0.05%), a calibrated gain, and a lower-noise driver. The ADC alone cannot meet the requirement.

---

## 2. Hand derivation

### 2.1 LSB and quantization noise

For $V_{FS}=3.3\,\text{V}$ and $N=12$:

$LSB=\frac{3.3}{4096}=0.8057\,\text{mV}.$

$q_{rms}=\frac{0.8057\,\text{mV}}{\sqrt{12}}=0.2326\,\text{mV}.$

The ideal SNR is

$SNR=20\log_{10}\left(\frac{3.3/(2\sqrt{2})}{0.2326\,\text{mV}}\right)=74.0\,\text{dB}.$

The quantization noise is not “noise” in the usual sense; it is the error of representing a continuous value by a finite code. It is approximately white if the input is busy and the quantization error is uncorrelated with the signal. A DC input can produce a pattern of codes that is not white; dither or averaging helps.

### 2.2 Settling

For a first-order RC:

$V(t)=V_{final}\left(1-e^{-t/\tau}\right).$

The fractional error is $e^{-t/\tau}$. For 0.5 LSB at 12 bits:

$\epsilon=0.5/4096=1.22\times10^{-4}.$

$t/\tau=-\ln(\epsilon)=9.01.$

For $t=1\,\mu\text{s}$:

$\tau=111\,\text{ns}.$

With $C_s=12\,\text{pF}$:

$R_{max}=\frac{111\,\text{ns}}{12\,\text{pF}}=9.25\,\text{k}\Omega.$

The switch resistance is part of $R_{max}$. If the switch is 50 Ω, the source can be 9.2 kΩ. The bench's 10 kΩ source gives 1.03 LSB error—just over the 0.5 LSB target. That is why the datasheet's “maximum source impedance” is often 1–10 kΩ, depending on the sampling time.

### 2.3 Kickback

The charge-sharing estimate is

$\Delta V=\frac{C_s}{C_{source}+C_s}\Delta V_{initial}.$

For $C_s=12\,\text{pF}$, $C_{source}=100\,\text{nF}$, $\Delta V=3.3\,\text{V}$:

$\Delta V=0.396\,\text{mV}=0.49\,\text{LSB}.$

The source's recovery time is set by its own $R C$:

$\tau=R_{source}C_{source}.$

For $R=10\,\text{k}\Omega$ and $C=100\,\text{nF}$:

$\tau=1\,\text{ms}.$

The 1 µs acquisition time is far too short for the source to recover from a 0.4 mV kickback if the source is a 10 kΩ/100 nF node. But the kickback happens at the sampling instant, and the sampling capacitor is already connected; the source only needs to supply the charge during the acquisition. The 100 nF capacitor supplies most of it. The bench shows the source node moving by 0.396 mV and recovering with the 10 kΩ source.

### 2.4 Averaging

Averaging $M$ independent samples reduces random noise by

$\sigma_{avg}=\frac{\sigma}{\sqrt{M}}.$

For 16× averaging and 0.2326 mV quantization noise:

$\sigma_{avg}=\frac{0.2326}{\sqrt{16}}=0.0581\,\text{mV}.$

Averaging does not reduce INL, offset, gain error, or reference drift. It only helps random noise. If the noise is correlated (e.g., 50/60 Hz pickup), averaging synchronous with the noise can make it worse; use a notch or a synchronous filter.

### 2.5 ENOB

For a measured SNR of 72.45 dB:

$ENOB=\frac{72.45-1.76}{6.02}=11.74\,\text{bits}.$

For 75.39 dB:

$ENOB=12.23\,\text{bits}.$

The time-domain estimate can exceed 12 bits because the quantization error in a finite record is not exactly $LSB/\sqrt{12}$; the FFT estimate includes the window and the noise bandwidth. Report both and state the method. A real ADC's ENOB is measured with a full-scale sine, a known window, and a defined noise bandwidth.

---

## 3. Worked numerical example

### 3.1 12-bit, 3.3 V ADC

**Given:** $V_{FS}=3.3\,\text{V}$, $N=12$, $C_s=12\,\text{pF}$, $t_{acq}=1\,\mu\text{s}$, $R_{sw}=50\,\Omega$.

| Quantity | Hand | Simulation | Notes |
|---|---:|---:|---|
| LSB | 0.8057 mV | — | $3.3/4096$ |
| Quantization noise | 0.2326 mV rms | 0.1983 mV rms | Finite record |
| Ideal SNR | 74.0 dB | 75.39 dB time domain | Record-dependent |
| FFT SNR | — | 72.45 dB | Rectangular window |
| ENOB from FFT | — | 11.74 bits | $(SNR-1.76)/6.02$ |
| 16× averaged noise | 0.0581 mV rms | — | Ideal random |
| $R_s=1\,\text{k}\Omega$ error | 0 | 0.000 mV | 0 LSB |
| $R_s=10\,\text{k}\Omega$ error | 0.4 mV | 0.829 mV | 1.03 LSB |
| $R_s=100\,\text{k}\Omega$ error | — | 1.435 V | 1781 LSB |
| Max $R_s$ for 0.5 LSB | 9.25 kΩ | — | 9.01 time constants |

The 1 kΩ source settles completely in 1 µs. The 10 kΩ source is just over the 0.5 LSB target. The 100 kΩ source is not settling at all; the sampling capacitor sees about 1.865 V instead of 3.3 V, an error of 1781 LSB.

### 3.2 Sampling transient

`lesson15_sample_1k.cir` drives a 12 pF sampling capacitor through a 1 kΩ source and a 50 Ω switch. The acquisition pulse is 1 µs wide, repeating every 2 µs. At the end of the first acquisition:

- 1 kΩ: 3.300000 V, 0 LSB error.
- 10 kΩ: 3.299171 V, 0.829 mV, 1.03 LSB.
- 100 kΩ: 1.865096 V, 1.4349 V, 1781 LSB.

The 10 kΩ case is the interesting one: the error is just above 1 LSB, so a 12-bit measurement is already corrupted by the source impedance. A 1 kΩ buffer or a longer acquisition time fixes it.

### 3.3 Charge kickback

`lesson15_kickback.cir` connects a 12 pF sampling capacitor to a 100 nF source capacitor through a 10 kΩ resistor and a 50 Ω switch. The source starts at 3.3 V; the sampling capacitor starts at 0 V.

- Minimum source node: **3.299604 V**.
- Droop: **0.396 mV**.
- Final sampling capacitor: **3.299606 V**.

The 0.396 mV droop is 0.49 LSB—right at the edge of the 12-bit budget. A 1 µF source capacitor would reduce it by 10×; a buffer would eliminate it.

### 3.4 Error budget

A 3.3 V, 12-bit system with a 0.1% reference, ±2 LSB INL, ±1 LSB offset, 0.1% gain error, 0.4 mV noise, and 0.4 mV settling error:

| Term | Value | LSB |
|---|---:|---:|
| Reference initial | 3.3 mV | 4.1 |
| Reference temp | 1.6 mV | 2.0 |
| INL | 1.6 mV | 2.0 |
| Offset | 0.8 mV | 1.0 |
| Gain | 3.3 mV | 4.1 |
| Noise | 0.4 mV | 0.5 |
| Settling | 0.4 mV | 0.5 |
| RSS | 5.7 mV | 7.1 |

The RSS total is about 7 LSB, or 0.17% of full scale. If the requirement is 0.1%, the budget fails by 1.7×. The largest terms are the reference and gain; a 0.05% reference and a calibrated gain reduce the total to about 3.5 LSB.

### 3.5 Aliasing

A 9.4 kHz interferer sampled at 10 kHz appears at

$f_{alias}=|9.4\,\text{kHz}-10\,\text{kHz}|=600\,\text{Hz}.$

A 1 V interferer at 9.4 kHz is indistinguishable from a 1 V signal at 600 Hz. A first-order 1 kHz RC filter attenuates 9.4 kHz by

$|H|=\frac{1}{\sqrt{1+(9.4)^2}}=0.106,$

or −19.5 dB. The 1 V interferer becomes 106 mV—132 LSB. A second-order Butterworth at 1 kHz attenuates it by about −39.5 dB, or 10.6 mV—13 LSB. Still too large for a 1 mV budget. The filter must be sharper or the interferer must be removed at the source.

---

## 4. Circuit

### 4.1 SAR sampling bench

```text
Vin ── Rs ── s ── S1 ── cs ── Ccs 12 pF ── 0
                         │
                        acq pulse
```

**Netlist (`../embedded_sim/lesson15_sample_10k.cir`):**

```ngspice
* Lesson 15: SAR sampling, Rs=10k, Cs=12p, 1 us acquisition
Vin in 0 DC 3.3
Rs in s 10k
S1 s cs acq 0 SW
.model SW SW(Ron=50 Roff=1e9 Vt=1.5 Vh=0.2)
Ccs cs 0 12p ic=0
Vacq acq 0 PULSE(0 3.3 0 1n 1n 1u 2u)

.control
tran 1n 1.1u uic
setplot tran1
wrdata lesson15_sample_10k.txt v(cs) v(s) v(acq)
.endc
.end
```

![Schematic — Lesson 15: SAR sampling, Rs=10k, Cs=12p, 1 us acquisition](../figures/lesson-15-sar-sampling-rs-10k-cs-12p-1-us-acquisition.png)

![Waveform — Lesson 15: SAR sampling, Rs=10k, Cs=12p, 1 us acquisition](../graphs/lesson15_sample_10k.png)

The 1 kΩ and 100 kΩ variants are `lesson15_sample_1k.cir` and `lesson15_sample_100k.cir`. The switch's on-resistance is 50 Ω; the source resistance is the parameter under test.

### 4.2 Kickback bench

```text
Vsrc ── Rsrc 10k ── n ── Csource 100 nF ── 0
                     │
                    S1 ── cs ── Ccs 12 pF ── 0
```

**Netlist (`../embedded_sim/lesson15_kickback.cir`):**

```ngspice
* Lesson 15: charge kickback into a 100 nF source capacitor, 10k source
Vsrc src 0 DC 3.3
Rsrc src n 10k
Cs n 0 100n ic=3.3
S1 n cs kick 0 SW
.model SW SW(Ron=50 Roff=1e9 Vt=1.5 Vh=0.2)
Ccs cs 0 12p ic=0
Vkick kick 0 PULSE(0 3.3 0 1n 1n 1u 2u)

.control
tran 0.1n 5u uic
setplot tran1
wrdata lesson15_kickback.txt v(cs) v(n) v(src)
.endc
.end
```

![Schematic — Lesson 15: charge kickback into a 100 nF source capacitor, 10k source](../figures/lesson-15-charge-kickback-into-a-100-nf-source-capacitor-10k.png)

![Waveform — Lesson 15: charge kickback into a 100 nF source capacitor, 10k source](../graphs/lesson15_kickback.png)

The 100 nF source capacitor is a stand-in for a sensor's cable capacitance or a local bypass. A real sensor may have much less capacitance and a much higher source impedance.

### 4.3 Quantization and FFT script

`lesson15_adc_quant.py` generates a bin-centered 12-bit sine, quantizes it, computes the time-domain error, and plots the spectrum. The key lines:

```python
lsb = vref / 2**bits
code = np.clip(np.round(x / lsb), 0, 2**bits - 1)
xq = code * lsb
err = xq - x
snr = 20 * np.log10((amplitude / np.sqrt(2)) / err.std())
enob = (snr - 1.76) / 6.02
```

The script writes `lesson15_adc_fft.png`. The FFT uses a rectangular window because the tone is exactly on a bin; a Hann window would reduce leakage but also change the noise bandwidth.

### 4.4 A practical ADC input

```text
Sensor ── Rf ──┬── C 100 nF ── 0
               │
              Rin 1k
               │
              ADC pin ── Cpin 10 pF
```

The 100 nF capacitor supplies the sampling charge; the 1 kΩ resistor isolates the ADC's kickback from the sensor and forms a low-pass filter with the 100 nF. The filter's cutoff is

$f_c=\frac{1}{2\pi(1\,\text{k}\Omega)(100\,\text{nF})}=1.59\,\text{kHz}.$

That is fine for a DC sensor and too slow for a 10 kHz signal. Choose the filter for the signal bandwidth and the sampling rate.

### 4.5 Layout notes

- Put the ADC's reference capacitor and the VDDA decoupling next to the pins.
- Keep the analog input trace short and away from digital clocks and switching nodes.
- Use a ground plane under the analog section; do not route the analog return through the digital ground.
- Put the anti-alias capacitor's return at the ADC's analog ground.
- Guard the input trace with ground if the source impedance is high.
- Do not use a 10× scope probe on a high-impedance ADC input without checking its loading; 10 pF can change the settling.

---

## 5. Analysis commands

```bash
ngspice -b lesson15_sample_1k.cir
ngspice -b lesson15_sample_10k.cir
ngspice -b lesson15_sample_100k.cir
ngspice -b lesson15_kickback.cir
python3 lesson15_adc_quant.py
```

Measure the sampling error:

```python
import numpy as np
for fn in ("lesson15_sample_1k.txt", "lesson15_sample_10k.txt",
           "lesson15_sample_100k.txt"):
    d = np.loadtxt(fn)
    t, v = d[:, 0], d[:, 1]
    j = np.argmin(abs(t - 1e-6))
    print(fn, "v(1us)", v[j], "error", 3.3 - v[j],
          "LSB", (3.3 - v[j]) / (3.3 / 4096))
```

Measure the kickback:

```python
import numpy as np
d = np.loadtxt("lesson15_kickback.txt")
t, cs, n = d[:, 0], d[:, 1], d[:, 3]
print("min source", n.min(), "droop", 3.3 - n.min(),
      "final cs", cs[-1])
```

Run the quantization script:

```bash
python3 lesson15_adc_quant.py
```

> **Trap to avoid:** the time-domain SNR and the FFT SNR can disagree by 2–3 dB. The time-domain estimate uses the actual error record; the FFT estimate depends on the window, the bin selection, and the noise bandwidth. Report the method, not just the number.

> **Trap to avoid:** averaging 16 samples does not improve INL, offset, gain, or reference drift. It only reduces random noise. If the error is systematic, averaging makes it more precise, not more accurate.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| LSB, 3.3 V, 12 bit | 0.8057 mV | — | — | $V_{FS}/4096$ |
| Quantization noise | 0.2326 mV rms | 0.1983 mV rms | −15% | Finite record |
| Ideal SNR | 74.0 dB | 75.39 dB | +1.4 dB | Record-dependent |
| FFT SNR | — | 72.45 dB | — | Window and bins |
| ENOB from FFT | — | 11.74 bits | — | $(SNR-1.76)/6.02$ |
| 16× averaged noise | 0.0581 mV rms | — | — | $\sigma/\sqrt{16}$ |
| $R_s=1\,\text{k}\Omega$ error | 0 | 0.000 mV | — | Fully settled |
| $R_s=10\,\text{k}\Omega$ error | 0.4 mV | 0.829 mV | 2× | 8.3 time constants, not 9 |
| $R_s=100\,\text{k}\Omega$ error | — | 1.435 V | — | Not settled |
| Max $R_s$ for 0.5 LSB | 9.25 kΩ | — | — | 9.01 time constants |
| Kickback droop | 0.396 mV | 0.396 mV | <0.1% | Charge sharing |
| Error budget RSS | 5.7 mV | — | — | 7.1 LSB |

The 10 kΩ hand estimate assumes 9.01 time constants for 0.5 LSB; the bench's 1.03 LSB corresponds to about 8.3 time constants. The difference is the switch resistance and the finite pulse edge. The order of magnitude is what matters.

---

## 7. Numericals to solve

1. **LSB and codes.** A 16-bit ADC has a 5 V full-scale range. Calculate the LSB, the number of codes, and the code for 1.234 V. What is the quantization noise in mV rms?

2. **SNR.** A 14-bit ADC has a measured SNR of 78 dB. Calculate the ideal SNR and the ENOB. How many bits are “lost” to noise and distortion?

3. **Settling.** A 12-bit ADC has $C_s=8\,\text{pF}$, $R_{sw}=100\,\Omega$, and $t_{acq}=500\,\text{ns}$. What is the maximum source resistance for 0.5 LSB settling? What is the error with a 5 kΩ source?

4. **Kickback.** A 12 pF sampling capacitor switches onto a 10 nF source capacitor at 3.3 V. Calculate the droop. Repeat for 1 nF and 100 pF. Which source needs a buffer?

5. **Reference.** A 3.3 V, 12-bit ADC uses a 2.5 V reference. The reference has ±0.05% initial accuracy and 10 ppm/°C. Calculate the initial and 50 °C drift errors in LSB. What is the total reference error as a fraction of full scale?

6. **Error budget.** A system has a 0.1% reference (4.1 LSB), ±1 LSB INL, ±0.5 LSB offset, 0.05% gain error (2.0 LSB), 0.3 LSB noise, and 0.3 LSB settling. Calculate the RSS total and the worst-case sum. Which term dominates?

7. **Aliasing.** A 2 kHz signal is sampled at 8 kHz. A 6 kHz interferer is present. What alias frequency does the interferer produce? What filter attenuation is needed to keep it below 1 LSB if the interferer is 0.5 V?

8. **Averaging.** A 12-bit measurement has 1.5 LSB rms random noise and 2 LSB INL. How many averages reduce the random noise to 0.5 LSB? Does the INL improve?

**Selected checks:**

- (1) $LSB=5/65536=76.3\,\mu\text{V}$; 65,536 codes; code $=\text{round}(1.234/76.3\,\mu\text{V})=16,178$; $q_{rms}=22.0\,\mu\text{V}$.
- (2) Ideal $=6.02(14)+1.76=86.0\,\text{dB}$; ENOB $=(78-1.76)/6.02=12.66\,\text{bits}$; about 1.3 bits lost.
- (3) $\tau=500\,\text{ns}/9.01=55.5\,\text{ns}$; $R_{max}=55.5\,\text{ns}/8\,\text{pF}=6.94\,\text{k}\Omega$; with 5 kΩ plus 100 Ω, $\tau=40.8\,\text{ns}$, $t/\tau=12.3$, error $e^{-12.3}=4.5\times10^{-6}$, or 0.018 LSB.
- (4) 10 nF: $0.396\,\text{mV}$; 1 nF: $3.92\,\text{mV}$; 100 pF: $35.3\,\text{mV}$. The 100 pF source needs a buffer; the 1 nF source is marginal for 12 bits.
- (5) Initial $=1.25\,\text{mV}=1.55\,\text{LSB}$; 50 °C drift $=1.25\,\text{mV}=1.55\,\text{LSB}$; total $2.5\,\text{mV}=0.076\%$ of 3.3 V.
- (6) RSS $=\sqrt{4.1^2+1^2+0.5^2+2^2+0.3^2+0.3^2}=4.75\,\text{LSB}$; worst case $=8.2\,\text{LSB}$. Reference dominates.
- (7) $|6-8|=2\,\text{kHz}$ alias. 0.5 V at 6 kHz must be attenuated to 0.806 mV, a factor of 620, or −55.8 dB. A second-order filter is not enough; use a fourth-order or a higher sample rate.
- (8) $M=(1.5/0.5)^2=9$ averages. The INL remains 2 LSB; averaging does not fix it.

---

## Errata and traps

- **Resolution is not accuracy.** A 16-bit ADC with 12 ENOB has the accuracy of a good 12-bit converter. The extra codes are below the noise floor.
- **The reference is part of the ADC.** A 0.1% reference error is 4 LSB at 12 bits. Do not budget the ADC alone and forget the reference.
- **INL and DNL are not the same.** INL is the deviation from a straight line; DNL is the code-width error. A part can have good INL and a missing code (DNL = −1 LSB).
- **The sampling network is a charge pump.** A high source impedance does not just slow the settling; it also lets the previous sample's charge kick back into the source. Buffer high-impedance sensors.
- **The acquisition time is not the conversion time.** The ADC may start converting before the sampling capacitor has settled if the driver is too slow. Read the timing diagram, not just the sample rate.
- **Averaging does not fix systematic errors.** It reduces random noise by $\sqrt{M}$, but offset, gain, INL, and reference drift remain. Calibrate or trim them separately.
- **The FFT's SNR depends on the window and the bin selection.** A rectangular window on a non-bin-centered tone leaks; a Hann window spreads the signal and changes the noise bandwidth. Use a coherent sampling setup or a window with a known correction.
- **The anti-alias filter must be before the sampler.** A digital filter after the ADC cannot remove an alias that has already folded into the signal band.
- **The 0.5 LSB settling target is a choice.** Some systems need 0.1 LSB; others can tolerate 1 LSB. The required number of time constants changes: 0.1 LSB needs 10.7, 0.5 LSB needs 9.0, 1 LSB needs 7.6.
- **The ADC's input capacitance is not constant.** It changes with the sampled voltage and the package; the datasheet's $C_{in}$ is a design value, not a precision capacitor.
- **The simulation's switch is ideal except for $R_{on}$.** A real sampling switch has charge injection, clock feedthrough, and nonlinear capacitance. The bench shows the settling and kickback scaling, not the full SAR behavior.

---

**Next:** Lesson 16 takes the ADC contract into the sensor front end: bridge circuits, buffering, charge kickback, anti-alias filters, and the difference between a signal that is quiet and a signal that is merely connected.
