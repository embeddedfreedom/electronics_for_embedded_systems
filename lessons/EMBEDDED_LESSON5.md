# Embedded Lesson 5 — Crystals, Oscillators, and the Clock Tree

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


**Reference:** the crystal vendor's application note (Epson, NDK, TXC, Abracon, or similar), your MCU's oscillator section, and Horowitz & Hill's treatment of oscillators.

**Why this lesson:** the crystal is the one component that looks trivial on the schematic and fails for layout reasons. A few picofarads of stray capacitance, a long trace, a wrong load cap, or a crystal with too-high ESR turns a “digital” board into a board that sometimes boots. The clock also feeds the PLL, the ADC, the timers, the motor PWM, and every serial bus; its ppm and jitter are system specifications, not datasheet decoration.

---

## 1. Concept

A quartz crystal is a piezoelectric resonator: mechanical vibration and electrical charge are coupled. Electrically, near its resonance it behaves like a very high-Q RLC circuit. The equivalent circuit has a **motional branch** $L_m$-$C_m$-$R_m$ in parallel with a **static capacitance** $C_0$:

- $L_m$: motional inductance, set by the mass/vibration mode.
- $C_m$: motional capacitance, set by the electrode and quartz stiffness.
- $R_m$: motional resistance (ESR), set by losses.
- $C_0$: package and electrode capacitance.

The crystal has two resonances:

- **Series resonance** $f_s$: the motional branch is resistive; the impedance is minimum (approximately $R_m$).
- **Parallel resonance** $f_p$: the motional branch is inductive and resonates with $C_0$; the impedance is maximum.

An oscillator does not operate exactly at either. It operates at the **load resonance** set by the load capacitors $C_1$ and $C_2$ around the crystal. The crystal is manufactured so that its nominal frequency occurs at a specified load capacitance $C_L$—for example, 8.000 MHz at 10 pF. Change $C_L$, and you change the frequency by a few tens of ppm per picofarad.

A microcontroller's oscillator is usually a **Pierce oscillator**: an inverting amplifier between OSC_IN and OSC_OUT, a feedback resistor $R_f$ (often internal), a series resistor $R_s$ (sometimes internal or external), the crystal, and two load capacitors to ground. The inverter provides gain; the crystal provides the frequency-selective feedback; the load caps set the phase and the frequency.

**Crystal vs resonator vs oscillator:**

- **Crystal**: two-terminal resonator; cheapest; requires the MCU's oscillator circuit and careful layout.
- **Ceramic resonator**: lower Q, looser tolerance, faster startup, cheaper; good for non-critical clocks.
- **Canned oscillator (XO/TCXO/VCXO)**: a complete oscillator with a clock output; easier to use, better stability, higher cost and power. A TCXO is temperature-compensated; an OCXO is oven-controlled.
- **MEMS oscillator**: silicon resonator plus a circuit; robust, small, but check jitter and stability.

**Clock tree:** the crystal feeds the MCU's PLL. The PLL multiplies the reference to the CPU, peripheral, ADC, and motor-PWM clocks. The reference's ppm and jitter propagate; a clean crystal does not guarantee a clean PLL output, and a noisy clock can ruin an ADC or a serial link.

---

## 2. Hand derivation

### 2.1 Equivalent circuit and resonance

Motional branch impedance:

$Z_m=R_m+j\left(\omega L_m-\frac{1}{\omega C_m}\right).$

Series resonance:

$f_s=\frac{1}{2\pi\sqrt{L_mC_m}}.$

At $f_s$, $Z_m=R_m$; the crystal impedance is approximately $R_m\parallel(1/(j\omega C_0))$, which is close to $R_m$ because $R_m\ll1/(\omega C_0)$.

Parallel resonance (unloaded):

$f_p=f_s\sqrt{1+\frac{C_m}{C_0}}.$

The parallel resonance is slightly above $f_s$ because $C_0$ is in parallel with the motional branch. For a typical crystal, $C_m/C_0$ is on the order of $10^{-3}$ to $10^{-2}$, so $f_p-f_s$ is a few hundred to a few thousand ppm.

### 2.2 Load resonance and load capacitance

With load capacitance $C_L$ across the crystal, the operating resonance is approximately

$f_L\approx f_s\left(1+\frac{C_m}{2(C_0+C_L)}\right).$

The load capacitance is the series combination of the two load caps plus stray capacitance:

$C_L=\frac{C_1C_2}{C_1+C_2}+C_{stray}.$

For equal caps $C_1=C_2=C$:

$C=2(C_L-C_{stray}).$

**Example:** $C_L=10\,\text{pF}$, $C_{stray}=3\,\text{pF}$:

$C=2(10-3)=14\,\text{pF}.$

The nearest standard value is 15 pF, which gives

$C_L=\frac{15\cdot15}{15+15}+3=7.5+3=10.5\,\text{pF}.$

That 0.5 pF error is not free; it shifts the frequency by tens of ppm.

### 2.3 Pullability

Differentiate the load-resonance expression:

$\frac{\Delta f}{f}\approx-\frac{C_m}{2(C_0+C_L)^2}\Delta C_L.$

A typical crystal pulls tens of ppm per pF. A 0.5 pF layout error can consume the entire tolerance budget of a cheap crystal. Use the vendor's pullability curve or specify the load capacitance and measure the frequency.

### 2.4 ESR, Q, and drive level

$Q=\frac{1}{R_m}\sqrt{\frac{L_m}{C_m}} \approx\frac{\omega_sL_m}{R_m}.$

Crystals have Q from about 10,000 to several hundred thousand. High Q means low phase noise and stable frequency, but also slow startup and sensitivity to drive level.

Drive power:

$P_{drive}=I_{rms}^2R_m.$

The datasheet gives a maximum drive level, often 100 µW to 1 mW for a small SMD crystal, and a minimum for reliable startup. Too much drive ages or cracks the crystal; too little prevents oscillation. Measure the crystal current with a current probe or infer it from the drive voltage and the ESR; do not guess.

### 2.5 Negative resistance and startup

The oscillator's active circuit must provide a negative resistance that cancels the crystal's loss:

$|R_{neg}|\ge(3\text{ to }5)R_m.$

The negative resistance is measured by adding a series resistor $R_{test}$ between the crystal and the circuit and increasing it until oscillation stops. Then

$|R_{neg}|\approx R_{test}+R_m.$

A margin of 3–5× is common; less than 2× is risky over temperature and aging.

The startup envelope is slow because Q is high:

$\tau_{start}\approx\frac{2Q}{\omega_s}.$

A high-Q crystal can take milliseconds to start. The MCU's oscillator-startup timeout and the firmware's boot sequence must allow it. A 32.768 kHz tuning-fork crystal is especially slow and has a high ESR (tens of kΩ), so its drive and negative-resistance margin need extra care.

### 2.6 ppm and jitter

$1\,\text{ppm}=1\,\mu\text{s/s}=1\,\text{Hz/MHz}.$

At 8 MHz, 1 ppm is 8 Hz. A ±20 ppm crystal can be ±160 Hz. Add:

- Initial tolerance at 25 °C.
- Temperature drift.
- Aging.
- Load-capacitance error.
- Supply-voltage pulling (small for most crystals).
- Solder/board stress.

Jitter is the short-term phase variation; ppm is the long-term frequency error. A UART can tolerate tens of ppm because it resynchronizes per character; CAN, USB, Ethernet, and precision timers have tighter budgets. The crystal's ppm is only one term; the PLL's jitter and the clock distribution add more.

**Assumptions:** the crystal is operating in its fundamental mode; the load caps are ideal; the stray capacitance is constant; the oscillator is in its linear startup region. Overtone crystals, VCXOs, and TCXOs have additional design rules; follow the vendor.

---

## 3. Worked numerical example

### 3.1 An 8 MHz crystal model

Use a lesson model with:

- $L_m=10\,\text{mH}$
- $C_m=39.6\,\text{fF}$
- $R_m=200\,\Omega$
- $C_0=5\,\text{pF}$

Series resonance:

$f_s=\frac{1}{2\pi\sqrt{(10\times10^{-3})(39.6\times10^{-15})}} =7.9978\,\text{MHz}.$

Unloaded parallel resonance:

$f_p=7.9978\sqrt{1+\frac{39.6\times10^{-15}}{5\times10^{-12}}} =8.0295\,\text{MHz}.$

With $C_L=10\,\text{pF}$:

$f_L\approx7.9978\left(1+\frac{39.6\times10^{-15}}{2(5+10)\times10^{-12}}\right) =8.0084\,\text{MHz}.$

Simulation with a 10 pF load cap gives **8.008625 MHz**. The hand estimate is within 0.003%.

With 15 pF caps and 3 pF stray, $C_L=10.5\,\text{pF}$:

$f_L\approx7.9978\left(1+\frac{39.6\times10^{-15}}{2(5+10.5)\times10^{-12}}\right) =8.0083\,\text{MHz}.$

Simulation gives **8.0082875 MHz**. The shift from the 10 pF case is

$\Delta f=8.0082875-8.008625=-0.0003375\,\text{MHz}=-337.5\,\text{Hz},$

or

$\frac{-337.5}{8.008625\times10^6}=-42\,\text{ppm}.$

The pull is about **84 ppm/pF** for this model. A real crystal's $C_m$ sets its own pull; typical values are tens of ppm/pF. The lesson is the sensitivity: a 0.5 pF mistake is a 42 ppm error here.

### 3.2 Q and startup

$Q\approx\frac{\omega_sL_m}{R_m} =\frac{2\pi(8\times10^6)(10\times10^{-3})}{200} =2513.$

$\tau_{start}\approx\frac{2Q}{\omega_s} =\frac{2(2513)}{2\pi(8\times10^6)} =100\,\mu\text{s}.$

Five time constants: **0.5 ms**. A real crystal with $Q=50{,}000$ would have $\tau\approx2\,\text{ms}$ and a 10 ms startup. That is why a “dead” oscillator can come alive after a few milliseconds—or why a firmware that samples the clock too early sees a failure.

### 3.3 Drive level

If the crystal current is 1 mA RMS and $R_m=200\,\Omega$:

$P_{drive}=(1\times10^{-3})^2(200)=200\,\mu\text{W}.$

That is within a typical 100 µW–1 mW maximum, but check the exact crystal. If the current is 2 mA, the power is 800 µW; a small crystal may be over its rating. The drive current is set by the oscillator's supply voltage, the load caps, and the series resistor; measure it or use the vendor's reference design.

### 3.4 ppm budget

Suppose:

- Initial tolerance: ±20 ppm
- Temperature: ±30 ppm
- Aging: ±5 ppm
- Load-cap error: ±42 ppm

Worst-case sum: **±97 ppm**. RSS: $\sqrt{20^2+30^2+5^2+42^2}\approx57\,\text{ppm}$.

At 8 MHz, 97 ppm is **776 Hz**; 57 ppm is **456 Hz**. Over one second, 97 ppm is 97 µs. A UART at 115200 baud has a bit time of 8.68 µs, so 97 µs is about 11 bit times per second—but the UART resynchronizes on each start bit, so the per-character error is much smaller. CAN and USB have tighter budgets; check the protocol, not just the crystal.

---

## 4. Circuit

### 4.1 Crystal impedance bench

The crystal is driven by a 1 mA AC current source; the voltage across it is the impedance times 1 mA. The 1 mA keeps the node voltage sane near the high-impedance parallel resonance.

```
I1 1 mA AC ── a ── Lm ── Cm ── Rm ── GND
              │
             C0
              │
             GND

Optional: CL from a to GND (the effective load capacitance)
```

**Netlist (`../embedded_sim/lesson05_crystal.cir`):**

```ngspice
* Lesson 5: 8 MHz crystal model, series and parallel resonance
I1 0 a AC 1m
Lm a n1 10m
Cm n1 n2 39.6f
Rm n2 0 200
C0 a 0 5p

.control
ac lin 4001 7.99Meg 8.04Meg
setplot ac1
wrdata lesson05_crystal.txt v(a)
.endc
.end
```

![Schematic — Lesson 5: 8 MHz crystal model, series and parallel resonance](../figures/lesson-5-8-mhz-crystal-model-series-and-parallel-resonance.png)

![Waveform — Lesson 5: 8 MHz crystal model, series and parallel resonance](../graphs/lesson05_crystal.png)

For the loaded case, add:

```ngspice
CL a 0 10p
```

and change the output filename. For 15 pF caps with 3 pF stray, the effective load is 10.5 pF, so use `CL a 0 10.5p`.

### 4.2 Pierce oscillator schematic

```
              Rf (often internal)
        ┌──────/\/\/\──────┐
        │                  │
OSC_IN ─┴───┤ INV ├───┬─── OSC_OUT
        │             │
       C1             Rs
        │             │
       GND       ┌────┴────┐
                 │ Crystal │
                 └────┬────┘
                      │
                     C2
                      │
                     GND
```

The exact topology varies by MCU: some have the feedback resistor internal, some have a series resistor, some have programmable drive strength. Read the MCU's oscillator application note and use the vendor's recommended $C_1$, $C_2$, and $R_s$ as the starting point.

**Layout rules:**

- Place the crystal and load caps within a few millimetres of the MCU pins.
- Keep the OSC_IN/OSC_OUT traces short and matched; do not route other signals underneath.
- Put a solid ground plane under the crystal and a guard ring tied to that ground.
- Return the load caps to the same ground as the MCU, not to a distant plane.
- Keep switching nodes, gate-drive traces, motor phases, and high-current loops away.
- For 32.768 kHz RTC crystals, use the MCU's low-drive mode, guard the traces, and clean flux residue; the stray capacitance and leakage can stop startup.
- For a canned oscillator, decouple VDD with a 100 nF cap close to the pin, and treat the clock output as a fast signal if it is long.

---

## 5. Analysis commands

Run the crystal bench:

```bash
cd embedded_sim
ngspice -b lesson05_crystal.cir > lesson05_crystal.log 2>&1
```

The impedance is $|V(a)|/1\,\text{mA}$. The minimum is the series resonance; the maximum is the parallel resonance.

Python:

```python
import numpy as np

d = np.loadtxt("lesson05_crystal.txt")
f = d[:, 0]
z = (d[:, 1] + 1j * d[:, 2]) * 1e3   # 1 mA -> multiply by 1000

mag = np.abs(z)
print("series resonance:", f[mag.argmin()] / 1e6, "MHz", mag.min(), "ohm")
print("parallel resonance:", f[mag.argmax()] / 1e6, "MHz", mag.max(), "ohm")
```

Run the same bench with `CL a 0 10p`, `CL a 0 10.5p`, and `CL a 0 15p`. Record the parallel-resonance frequency and compare with the load-capacitance formula. The parallel peak is broad in the lesson model because $Q$ is only about 2500; a real crystal's peak is much narrower, and the sweep must be fine enough to find it.

For a real board, measure the clock with a low-capacitance probe or a buffered clock output. Do not probe the OSC_IN node with a standard 10× probe; the probe capacitance shifts the frequency and can stop the oscillator. Use the MCU's clock-output pin (if available) or a dedicated buffer.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---|---|---|---|
| $f_s$ | 7.9978 MHz | 7.99775 MHz | <0.001% | Model values |
| $f_p$ unloaded | 8.0295 MHz | 8.0295 MHz | <0.01% | $C_m/C_0$ |
| $f_L$ with $C_L=10$ pF | 8.0084 MHz | 8.008625 MHz | 0.003% | Approximate load formula |
| $f_L$ with $C_L=10.5$ pF | 8.0083 MHz | 8.0082875 MHz | <0.001% | Approximate load formula |
| Shift from 10 to 10.5 pF | −42 ppm | −42 ppm | — | Pullability |
| Pull per pF | 84 ppm/pF | 84 ppm/pF | — | Model-specific |
| $Q$ | 2513 | — | — | $R_m$, $L_m$, $C_m$ |
| Startup $\tau$ | 100 µs | — | — | $2Q/\omega_s$ |
| 5τ startup | 0.5 ms | — | — | Rule of thumb |
| Drive at 1 mA | 200 µW | — | — | $I^2R_m$ |

> **Trap to avoid:** the load capacitors are not “20 pF because the crystal says 20 pF.” The crystal's specification is the **load capacitance** $C_L$, not the value of each cap. For equal caps, each cap is $2(C_L-C_{stray})$, and the stray capacitance includes the MCU pin, the PCB trace, and the crystal package.

> **Trap to avoid:** a 10× scope probe on OSC_IN adds several pF and can shift or stop the oscillator. Measure the clock at a buffered output, or use a FET probe with sub-pF capacitance and a short ground.

> **Trap to avoid:** a crystal's ESR is not its DC resistance. It is the motional loss at resonance; it rises at temperature extremes and varies part-to-part. The oscillator's negative-resistance margin must cover the worst-case ESR, not the typical value.

> **Trap to avoid:** “it oscillates on the bench” is not a startup guarantee. Test cold, hot, low supply, high supply, and with the worst-case crystal. A marginal oscillator can boot on one board and fail on the next.

---

## 7. Numericals to solve

1. **32.768 kHz RTC crystal.** $C_L=12.5\,\text{pF}$, $C_{stray}=2\,\text{pF}$. Calculate $C_1=C_2$. The nearest standard value is 22 pF; what is the actual $C_L$? If the crystal's pull is 0.3 ppm/fF, estimate the frequency error. Why is the RTC layout more critical than the 8 MHz layout?

2. **16 MHz crystal.** $C_L=12\,\text{pF}$, $C_{stray}=3\,\text{pF}$. Calculate the ideal $C_1=C_2$ and the nearest standard value. If the actual stray is 5 pF instead of 3 pF, what is the new $C_L$ and the approximate frequency error? Use a pull of 30 ppm/pF.

3. **ESR and drive.** An 8 MHz crystal has $R_m=50\,\Omega$ and a maximum drive of 100 µW. What is the maximum RMS crystal current? If the oscillator drives 1.5 mA RMS, what is the drive power? Is it safe?

4. **Negative resistance.** A crystal has $R_m=60\,\Omega$. The oscillator must have a negative resistance of at least 4× the ESR. What is the required $|R_{neg}|$? If the measured negative resistance is 180 Ω, what is the margin ratio? Is it acceptable?

5. **Startup.** $Q=50{,}000$ at 8 MHz. Calculate $\tau_{start}=2Q/\omega_s$ and the 5τ startup time. If the MCU's oscillator-startup timeout is 2 ms, is it enough?

6. **ppm budget.** A crystal has ±20 ppm initial, ±30 ppm over temperature, ±5 ppm aging, and a ±15 ppm load-cap error. Calculate the worst-case and RSS totals. At 8 MHz, how many Hz is each? Over one second, how many microseconds?

7. **Clock layout.** The crystal is 12 mm from the MCU, with a 1 pF stray from the trace and a 2 pF stray from the package. The target $C_L=10\,\text{pF}$. What are the ideal load caps? If you use 12 pF caps, what is the actual $C_L$ and the approximate error? What layout change would you make first?

8. **PLL and jitter.** A 25 MHz reference has 20 ppm frequency error and 1 ps RMS jitter. The PLL multiplies by 4. What is the output frequency error in ppm and Hz? Does the jitter multiply by 4? Explain why ppm and jitter are different specifications.

**Selected checks:**

- (1) Ideal $C=2(12.5-2)=21\,\text{pF}$; 22 pF gives $C_L=11+2=13\,\text{pF}$, a 0.5 pF error. At 0.3 ppm/fF, 0.5 pF = 500 fF = 150 ppm. That is why RTC crystals are trimmed with a frequency counter and why stray capacitance matters.
- (2) Ideal 18 pF; 18 pF is standard. With 5 pF stray, $C_L=9+5=14\,\text{pF}$ instead of 12 pF; 2 pF × 30 ppm/pF = 60 ppm.
- (3) $I_{max}=\sqrt{P/R}=\sqrt{100\,\mu\text{W}/50\,\Omega}=1.414\,\text{mA}$; at 1.5 mA, $P=(1.5\,\text{mA})^2(50)=112.5\,\mu\text{W}$, over the limit.
- (4) $4R_m=240\,\Omega$; 180 Ω is only 3×, marginal.
- (5) $\tau=2(50{,}000)/(2\pi\cdot8\times10^6)=1.99\,\text{ms}$; 5τ≈9.95 ms; a 2 ms timeout is not enough.
- (6) Worst-case 70 ppm; RSS $\sqrt{400+900+25+225}=\sqrt{1550}\approx39.4\,\text{ppm}$. At 8 MHz: 560 Hz worst-case, 315 Hz RSS. Over 1 s: 70 µs worst-case, 39 µs RSS.
- (7) $C_{stray}=3\,\text{pF}$; ideal $C=2(10-3)=14\,\text{pF}$; 12 pF gives $C_L=6+3=9\,\text{pF}$, a 1 pF error. Use 15 pF, shorten the trace, and measure.
- (8) 20 ppm at 100 MHz = 2 kHz; the jitter does not simply multiply by 4 in ppm terms—ppm is a frequency offset, jitter is phase noise integrated over a bandwidth. The PLL can filter or amplify different jitter components.

---

## Errata and traps

- **The lesson crystal model has $Q\approx2500$, not a real crystal's $Q$.** The lower Q makes the AC sweep and the impedance peak easy to see. A real crystal's peak is much narrower and its startup is much slower; the formulas still apply, but the numerical values change.
- **The load-resonance formula is an approximation.** It assumes $C_m\ll C_0+C_L$ and a linear operating region. For a real crystal, use the vendor's frequency-vs-load curve or measure it.
- **The 1 mA AC current source is a measurement convenience.** It does not represent the oscillator's drive current. Do not infer the drive power from the AC sweep.
- **The Pierce oscillator is not simulated here.** A full startup simulation needs the MCU's inverter model, the crystal's nonlinear drive behavior, and the package parasitics. Use the vendor's reference design and measure the negative resistance on the bench.
- **ppm is not the same as jitter.** A crystal can have excellent ppm and poor jitter, or vice versa. Check the specification that matters for your protocol.

---

**Next:** Lesson 6 moves from the clock to the switch: diodes, BJTs, and MOSFETs as low-side and high-side loads, with flyback, gate drive, thermal, and safe-operating-area checks.
