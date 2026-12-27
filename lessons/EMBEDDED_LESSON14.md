# Embedded Lesson 14 — MCU Minimum System: Power, Clock, Reset, Boot, Debug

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


**Reference:** the MCU datasheet and reference manual; the crystal and load-capacitor datasheet; the reset/POR and brownout specifications; the debug-probe vendor's connection guide; AN2586-style “minimum system” application notes.

**Why this lesson:** firmware cannot fix a board that has no clock, a reset that never releases, a boot pin floating, or a debug port that was designed as an afterthought. The minimum system is the small set of components that must be right before the first line of code runs: power pins and decoupling, the clock, reset and brownout, boot straps, and the debug/programming interface. This lesson treats those as a contract with the silicon, not as a checklist copied from a development board.

---

## 1. Concept

### 1.1 Power pins are not all the same

An MCU has several power domains:

- **VDD/VCC:** the digital core and I/O supply. Often 3.3 V, sometimes 1.8 V or 1.2 V.
- **VDDA:** the analog supply for the ADC, DAC, op-amps, and references. It needs its own filtering and a quiet return.
- **VREF+:** the ADC reference input. It may be tied to VDDA or driven by an external reference.
- **VBAT:** the backup domain for the RTC and backup registers. It can be a coin cell or a diode-OR from the main rail.
- **VCAP/VCORE:** an internal regulator's output that requires an external capacitor. The datasheet gives the value and the ESR range.
- **VDDIO:** a separate I/O supply for level compatibility.

The decoupling network is not “one 100 nF per pin” blindly. Each power pin needs a low-inductance path to the ground plane, and each domain needs a bulk capacitor nearby. The 100 nF ceramic handles high frequency; the 10 µF bulk handles the transient. The via placement and the loop area matter more than the capacitor's nominal value.

### 1.2 The clock is an analog circuit

A crystal oscillator is a feedback loop around a quartz resonator. The crystal's equivalent circuit is a series RLC branch in parallel with $C_0$:

```text
      C0
  ┌───||───┐
  │        │
  └─ Rm ─ Lm ─ Cm ─┘
```

The series resonant frequency is

$f_s=\frac{1}{2\pi\sqrt{L_mC_m}}.$

The parallel resonant frequency, with load capacitance $C_L$, is slightly higher:

$f_p\approx f_s\left(1+\frac{C_m}{2(C_0+C_L)}\right).$

The load capacitors $C_1$ and $C_2$ are not arbitrary. The crystal datasheet specifies a load capacitance $C_L$, usually 8–18 pF. The two capacitors are in series from the crystal's perspective, plus the stray capacitance:

$C_L=\frac{C_1C_2}{C_1+C_2}+C_{stray}.$

For $C_1=C_2=C$:

$C=\frac{2(C_L-C_{stray})}{1}=2(C_L-C_{stray}).$

For $C_L=10\,\text{pF}$ and $C_{stray}=3\,\text{pF}$:

$C=2(10-3)=14\,\text{pF}.$

A 14 pF capacitor is a common choice. Too much load capacitance pulls the frequency low and can reduce the startup margin; too little pulls it high and can make the oscillator unstable.

The oscillator's negative resistance is the small-signal resistance the amplifier presents to the crystal. The datasheet gives a maximum series resistance $R_m$ and a required negative resistance, often $|R_{neg}|>5R_m$ at the worst-case temperature and voltage. A 10 kΩ series resistor or a wrong load capacitor can kill the startup. The oscilloscope probe's 10 pF can also stop a marginal oscillator; measure at the oscillator output with a low-capacitance probe or a buffered clock output, not at the crystal pin.

### 1.3 Reset is a contract with the power supply

The reset pin must be held low until the supply is valid and the clock is stable. There are four common reset sources:

1. **Power-on reset (POR):** an internal comparator releases the reset when VDD crosses a threshold.
2. **Brownout reset (BOR):** a comparator that holds the MCU in reset when VDD falls below a threshold.
3. **External reset:** a button, a supervisor, or a debug probe.
4. **Watchdog reset:** a timer that resets the MCU if firmware stops servicing it.

The external reset network is an RC:

$V_{NRST}(t)=V_{DD}\left(1-e^{-t/RC}\right).$

For $R=10\,\text{k}\Omega$ and $C=100\,\text{nF}$, $\tau=1\,\text{ms}$. The reset releases when $V_{NRST}$ crosses the MCU's input-high threshold, typically 0.7 VDD = 2.31 V:

$t=-\tau\ln\left(1-\frac{2.31}{3.3}\right)=1\,\text{ms}\times\ln\left(\frac{3.3}{0.99}\right)=1.20\,\text{ms}.$

That is a long reset for a modern MCU. Many designs use 10 kΩ and 10 nF ($\tau=100\,\mu\text{s}$) or rely on the internal POR. The capacitor also filters noise; too small a capacitor lets a glitch reset the part, too large a capacitor delays release and can interfere with the debug probe.

A button in parallel with the capacitor discharges it quickly. A series resistor between the capacitor and the reset pin limits the discharge current and forms a low-pass filter with the pin capacitance. A 100 Ω series resistor and a 10 pF pin capacitance give a 1 ns time constant—negligible for reset, useful for ESD.

### 1.4 Brownout and the infamous “almost valid” rail

A 3.3 V MCU may run at 3.0 V, but its flash may not be readable at 2.7 V, and its ADC may be invalid below 3.0 V. The brownout threshold must be above the minimum operating voltage of every block that must remain coherent, not just the core.

A brownout event is not a clean reset. The supply may dip for microseconds, recover, and dip again. The BOR must have hysteresis and a filter; otherwise the MCU can execute a few instructions at a marginal voltage and corrupt flash or RAM. The firmware should also check the reset cause and log it.

### 1.5 Boot pins and straps

Many MCUs sample boot pins at reset to select the boot source: internal flash, system bootloader, external memory, or a debug interface. The pins are often shared with GPIOs or peripheral functions. The strap resistors must be present and correct at reset, and they must not be overdriven by an external device during power-up.

A floating boot pin is not “maybe high”; it is an antenna. A 10 kΩ pull-up or pull-down is cheap insurance. If the pin is also a GPIO, check the pin's state during reset and the external load's leakage.

### 1.6 Debug and programming

The debug port is a synchronous serial interface: SWD (SWDIO, SWCLK) or JTAG (TCK, TMS, TDI, TDO). It needs:

- **Power and ground:** the debug probe must sense the target voltage.
- **Reset:** optional but useful; a probe can reset the target.
- **Series resistors:** 22–100 Ω on the clock and data lines to damp reflections and limit fault current.
- **Pull-ups/pull-downs:** SWDIO often needs a pull-up; SWCLK a pull-down. Check the MCU's internal pulls and the probe's.
- **A connector keyed and labeled:** the standard 10-pin Cortex debug connector is small and easy to miswire.
- **A keep-out and a short trace:** the debug lines are not high-speed, but they are exposed to ESD and to the probe's cable.

Do not put the debug connector on the far side of a long cable without ESD protection. A probe cable can pick up transients; a 100 Ω series resistor and a TVS array are common.

### 1.7 VCAP and the internal regulator

Many MCUs have an internal core regulator that requires an external capacitor on VCAP. The datasheet specifies the capacitance, the ESR range, and the allowed voltage. Too small a capacitor causes core voltage droop during a load step; too large a capacitor can destabilize the internal regulator. The capacitor must be close to the pin, with a short return.

The core load step can be fast: the CPU wakes from sleep, the clock switches, and the digital load jumps in nanoseconds. The VCAP capacitor supplies the charge until the internal regulator responds. The droop is approximately

$\Delta V\approx\frac{I_{step}t_r}{C},$

where $t_r$ is the regulator's response time. For $I=100\,\text{mA}$, $t_r=1\,\mu\text{s}$, and $C=2.2\,\mu\text{F}$:

$\Delta V=\frac{(0.1)(1\,\mu\text{s})}{2.2\,\mu\text{F}}=45.5\,\text{mV}.$

A 1 µF capacitor gives 100 mV. The bench gives 39.5 mV and 65 mV, respectively, because the source resistance and the finite current edge reduce the droop.

---

## 2. Hand derivation

### 2.1 Crystal load capacitance

For $C_L=10\,\text{pF}$ and $C_{stray}=3\,\text{pF}$:

$C_1=C_2=2(10-3)=14\,\text{pF}.$

The actual load is

$C_L=\frac{14\times14}{14+14}+3=7+3=10\,\text{pF}.$

If the layout adds 2 pF more stray, the load becomes 12 pF and the frequency pulls low by roughly

$\frac{\Delta f}{f}\approx\frac{C_m}{2}\left(\frac{1}{C_0+C_L'}-\frac{1}{C_0+C_L}\right).$

For a typical 8 MHz crystal with $C_m=20\,\text{fF}$ and $C_0=5\,\text{pF}$:

$\frac{\Delta f}{f}\approx\frac{20\,\text{fF}}{2}\left(\frac{1}{17\,\text{pF}}-\frac{1}{15\,\text{pF}}\right)\approx-7.8\times10^{-5}=-78\,\text{ppm}.$

That is a 78 ppm shift from 2 pF of stray capacitance—enough to matter for a UART at 1 Mbaud (±2–3%) but not for a typical application. For CAN or USB, the clock budget is much tighter.

### 2.2 Reset timing

For $R=10\,\text{k}\Omega$, $C=100\,\text{nF}$:

$\tau=RC=1\,\text{ms}.$

The time to reach 0.9 V is

$t=-\tau\ln\left(1-\frac{0.9}{3.3}\right)=1\,\text{ms}\times0.318=0.318\,\text{ms}.$

The time to reach 1.0 V is 0.361 ms; the bench matches both. The time to reach the MCU's 0.7 VDD threshold (2.31 V) is 1.20 ms. If the MCU's internal POR releases at 1.8 V, the external RC is not the limiting factor; if the internal POR is absent, the RC must hold the pin low until the clock is stable.

The button pulse in the bench is 100 µs wide. When the button releases, the capacitor charges through the 10 kΩ resistor:

$t=-\tau\ln\left(1-\frac{1.0}{3.3}\right)=0.361\,\text{ms}$ to 1.0 V.

The bench's recovery is 0.360 ms from the button release (2.102 ms) to 1.0 V (2.462 ms), matching the RC calculation; the capacitor is fully discharged by the 100 µs pulse. The 0.460 ms figure measured from the low crossing at 2.002 ms includes the pulse width. That is the expected behavior.

### 2.3 Brownout filter

A brownout comparator with a 10 kΩ/1 nF filter has a time constant of 10 µs. The filter delays the detection by roughly 10 µs and rejects spikes shorter than that. A 100 ns glitch is attenuated by

$\frac{1}{\sqrt{1+(2\pi fRC)^2}}=\frac{1}{\sqrt{1+(2\pi(1.59\,\text{MHz})(10\,\mu\text{s}))^2}}\approx0.01.$

The filter is a trade-off: a longer time constant rejects more noise but responds later to a real brownout. The MCU's BOR may already have a filter; check the datasheet before adding another.

### 2.4 VCAP droop

For a 100 mA load step lasting 1 µs:

$\Delta V=\frac{It}{C}.$

For $C=2.2\,\mu\text{F}$:

$\Delta V=\frac{(0.1)(1\,\mu\text{s})}{2.2\,\mu\text{F}}=45.5\,\text{mV}.$

For $C=1\,\mu\text{F}$:

$\Delta V=100\,\text{mV}.$

The capacitor's ESR adds $I R_{esr}$; a 50 mΩ ESR adds 5 mV. The internal regulator's response time and the load step's shape determine the actual droop. The bench's 39.5 mV and 65 mV are lower than the ideal estimates because the 1 Ω source resistance supplies part of the current and the current edge is finite.

### 2.5 Decoupling impedance

A 100 nF capacitor with 0.5 nH ESL has a self-resonant frequency

$f_{SRF}=\frac{1}{2\pi\sqrt{LC}}=\frac{1}{2\pi\sqrt{(0.5\,\text{nH})(100\,\text{nF})}}=22.5\,\text{MHz}.$

Below self-resonance, the capacitor is capacitive; above it, the ESL dominates. At 100 MHz:

$|Z_C|=\frac{1}{2\pi(100\,\text{MHz})(100\,\text{nF})}=15.9\,\text{m}\Omega,$

but the ESL impedance is

$|Z_L|=2\pi(100\,\text{MHz})(0.5\,\text{nH})=0.314\,\Omega.$

The via and trace inductance add to the ESL. A 100 nF capacitor with a 2 nH via path has a self-resonant frequency of 11.3 MHz and an impedance of 1.26 Ω at 100 MHz. That is why the via placement and the loop area matter more than the capacitor's value at high frequency.

### 2.6 Clock accuracy budget

A UART receiver typically tolerates 2–3% total baud error. A crystal with 20 ppm initial accuracy and 20 ppm temperature drift is far inside that budget; an internal RC oscillator with 1–2% accuracy is marginal, especially over temperature. CAN requires about 0.5% or better, and USB full-speed requires ±0.25%. The clock source is a system-level choice, not a BOM afterthought.

---

## 3. Worked numerical example

### 3.1 Reset network

**Given:** $V_{DD}=3.3\,\text{V}$, $R=10\,\text{k}\Omega$, $C=100\,\text{nF}$, button pulse 100 µs, series resistor 100 Ω, pin capacitance 10 pF.

| Quantity | Hand | Simulation | Notes |
|---|---:|---:|---|
| RC time constant | 1.00 ms | 1.00 ms | $RC$ |
| Time to 0.9 V | 0.318 ms | 0.3185 ms | $-\tau\ln(1-0.9/3.3)$ |
| Time to 1.0 V | 0.361 ms | 0.3611 ms | $-\tau\ln(1-1.0/3.3)$ |
| Button low | — | 2.0017 ms | 100 µs pulse |
| Recovery to 1.0 V | 0.361 ms ideal | 0.3602 ms from release | Full RC; pulse 100 µs |
| Min NRST | 0 V | ≈0 V | Button pulls low |
| Series RC with pin | 1 ns | — | $100\,\Omega\times10\,\text{pF}$ |

The 100 Ω series resistor and 10 pF pin capacitance form a 1 ns filter. That is too fast to filter ESD, but it limits the discharge current from the capacitor into the pin. A larger series resistor would slow the reset edge and could violate the MCU's reset input requirements.

### 3.2 Brownout and POR

`lesson14_por.cir` ramps the 3.3 V rail, dips it to 2.0 V at 2 ms, and recovers. The POR comparator has a 2.4 V threshold with 0.2 V hysteresis, and the reset output has a 10 kΩ/1 nF filter.

| Time | Rail | POR node | NRST |
|---:|---:|---:|---:|
| 1.900 ms | 3.300 V | 3.267 V | 3.267 V |
| 1.979 ms | 2.267 V | 2.245 V | 2.374 V |
| 2.000 ms | 2.000 V | 0.544 V | 1.088 V |
| 2.100 ms | 2.000 V | 0.004 V | 0.007 V |
| 2.149 ms | 2.643 V | 2.599 V | 0.759 V |
| 2.200 ms | 3.300 V | 3.266 V | 3.126 V |

The POR node falls quickly once the rail crosses the threshold; the 1 nF filter delays NRST. At 2.0 ms, the POR is already at 0.544 V while NRST is still 1.088 V. The MCU is held in reset until NRST crosses its input-high threshold, which happens around 2.18–2.20 ms. The filter adds about 10 µs of delay, but the comparator's hysteresis and the rail's fall time dominate the timing.

The lesson: a brownout is not a clean reset. The rail dips to 2.0 V, which may be below the flash's minimum read voltage. The BOR must assert before the rail reaches that point, and the firmware must not rely on the reset being instantaneous.

### 3.3 VCAP droop

`lesson14_vcap.cir` uses a 1.2 V source, a 1 Ω series resistance, a 2.2 µF capacitor with 50 mΩ ESR, and a 100 mA, 1 µs load step.

| Capacitor | Ideal droop | Simulation droop |
|---:|---:|---:|
| 2.2 µF | 45.5 mV | 39.5 mV |
| 1.0 µF | 100 mV | 65.0 mV |

The simulation's droop is smaller because the 1 Ω source resistance and the finite current edge supply part of the charge. The ratio is still the important result: halving the capacitance roughly doubles the droop. A 1 µF capacitor that “looks fine” at DC may be marginal during a fast wake-up.

### 3.4 Clock and decoupling numbers

For an 8 MHz crystal with $C_L=10\,\text{pF}$ and $C_{stray}=3\,\text{pF}$:

$C_1=C_2=14\,\text{pF}.$

For a 100 nF decoupling capacitor with 0.5 nH ESL:

$f_{SRF}=22.5\,\text{MHz},\qquad |Z|=0.314\,\Omega\ \text{at 100 MHz}.$

With 2 nH of via inductance:

$f_{SRF}=11.3\,\text{MHz},\qquad |Z|=1.26\,\Omega\ \text{at 100 MHz}.$

The difference between a 0.3 Ω and a 1.3 Ω return path at 100 MHz is the difference between a quiet rail and a radiating one.

---

## 4. Circuit

### 4.1 Reset network

```text
VDD ── Rpu 10k ──┬── NRST ── Rser 100 ── pin
                 │
                C 100n
                 │
                GND
                 │
              button ── GND
```

**Netlist (`../embedded_sim/lesson14_reset.cir`):**

```ngspice
* Lesson 14: NRST reset network, 10k pull-up, 100 nF, button and series R
Vcc vcc 0 DC 3.3
Rpu vcc nrst 10k
Cnr nrst 0 100n ic=0
Rser nrst pin 100
Cpin pin 0 10p
Sbtn nrst 0 btn 0 SWB
.model SWB SW(Ron=10 Roff=1e9 Vt=1.5 Vh=0.5)
Vbtn btn 0 PULSE(0 3.3 2m 1u 1u 100u 10m)

.control
tran 100n 5m uic
setplot tran1
wrdata lesson14_reset.txt v(nrst) v(pin) v(btn)
.endc
.end
```

![Schematic — Lesson 14: NRST reset network, 10k pull-up, 100 nF, button and series R](../figures/lesson-14-nrst-reset-network-10k-pull-up-100-nf-button-and-s.png)

![Waveform — Lesson 14: NRST reset network, 10k pull-up, 100 nF, button and series R](../graphs/lesson14_reset.png)

The switch models the button with 10 Ω on-resistance. The 100 Ω series resistor and 10 pF pin capacitance are a simplified IC input. The 5 ms run shows the initial power-on rise and the button press at 2 ms.

### 4.2 Brownout / POR bench

```ngspice
* Lesson 14: 3.3 V rail ramp with a brownout dip and POR comparator
Vcc vcc 0 PWL(0 0 100u 3.3 1.9m 3.3 2m 2.0 2.1m 2.0 2.2m 3.3 5m 3.3)
Rpd por 0 10k
S1 vcc por vcc 0 SWPOR
.model SWPOR SW(Ron=100 Roff=1e9 Vt=2.4 Vh=0.2)
Rf por nrst 10k
Cf nrst 0 1n

.control
tran 1u 5m
setplot tran1
wrdata lesson14_por.txt v(vcc) v(por) v(nrst)
.endc
.end
```

![Schematic — Lesson 14: 3.3 V rail ramp with a brownout dip and POR comparator](../figures/lesson-14-3-3-v-rail-ramp-with-a-brownout-dip-and-por-compar.png)

![Waveform — Lesson 14: 3.3 V rail ramp with a brownout dip and POR comparator](../graphs/lesson14_reset.png)

The comparator is a behavioral switch: when the rail is above 2.4 V, the switch pulls the POR node high; when the rail falls below 2.2 V, the switch opens and the 10 kΩ pull-down asserts the POR. The 10 kΩ/1 nF filter on NRST is a 10 µs low-pass.

### 4.3 VCAP bench

```ngspice
* Lesson 14: VCAP 2.2 uF with a 100 mA, 1 us load step
Vreg n 0 DC 1.2
Rreg n vcap 1
C1 vcap nc 2.2u
Resr nc 0 0.05
Iload vcap 0 PULSE(0 100m 10u 100n 100n 1u 20u)
```

The 1 Ω series resistor models the internal regulator's output impedance. The current source is the core load. The 50 mΩ ESR is in series with the capacitor. The 1 µF variant is `lesson14_vcap_1u.cir`.

### 4.4 Minimum-system schematic

```text
3.3 V ──┬── 10 µF ── GND
        ├── 100 nF ── GND   (each VDD pin)
        ├── VDDA ── 10 Ω ── 1 µF ── GND
        ├── VREF+ ── 100 nF ── GND
        ├── VBAT ── 1 µF ── GND
        ├── VCAP ── 2.2 µF ── GND
        └── MCU

8 MHz crystal ── XTAL1/XTAL2, C1/C2 = 14 pF, series R if required
NRST ── 10k pull-up, 100 nF, button, 100 Ω series
BOOT0 ── 10k pull-down (or the datasheet's strap)
SWDIO ── 10k pull-up, 22–100 Ω series
SWCLK ── 10k pull-down, 22–100 Ω series
SWD connector ── 3.3 V, GND, NRST, SWDIO, SWCLK
```

The exact values depend on the MCU. Read the datasheet's “typical application” and “power supply” sections, then check the errata sheet. A development board's schematic is a starting point, not a production design.

### 4.5 Layout notes

- Put each 100 nF capacitor next to its power pin, with a via to the ground plane and a via to the power plane.
- Put the bulk capacitor at the entry point of the MCU's power island, not at the far end of the board.
- Keep the crystal traces short, guarded by ground, and away from switching nodes and clock outputs.
- Do not route signals under the crystal or between its load capacitors.
- Put the reset capacitor and pull-up close to the NRST pin; the button can be farther away.
- Put the debug connector at the board edge, with ESD protection and a clear pin-1 label.
- Keep the VCAP capacitor close to the VCAP pin; do not share its return with a noisy digital signal.
- Provide test points for 3.3 V, VDDA, NRST, SWDIO, SWCLK, and the crystal's buffered clock output (if available).

---

## 5. Analysis commands

```bash
ngspice -b lesson14_reset.cir
ngspice -b lesson14_por.cir
ngspice -b lesson14_vcap.cir
ngspice -b lesson14_vcap_1u.cir
```

Measure the reset thresholds:

```python
import numpy as np
d = np.loadtxt("lesson14_reset.txt")
t, v, pin = d[:, 0], d[:, 1], d[:, 3]

def cross(t, v, th, rising=True, after=0):
    idx = np.where(t > after)[0]
    for k in idx[1:]:
        if rising and v[k-1] < th <= v[k]:
            return t[k]
        if not rising and v[k-1] > th >= v[k]:
            return t[k]

print("rise to 0.9 V", cross(t, v, 0.9, True, 0))
print("button low", cross(t, v, 0.9, False, 1e-3))
print("recover to 1.0 V", cross(t, v, 1.0, True, 2.1e-3))
```

Measure the VCAP droop:

```python
import numpy as np
for fn in ("lesson14_vcap.txt", "lesson14_vcap_1u.txt"):
    d = np.loadtxt(fn)
    v = d[:, 1]
    print(fn, "min", v.min(), "final", v[-1], "droop", 1.2 - v.min())
```

Measure the POR timing:

```python
import numpy as np
d = np.loadtxt("lesson14_por.txt")
t, rail, por, nrst = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
for target in (1.98e-3, 2.0e-3, 2.1e-3, 2.2e-3):
    j = np.argmin(abs(t - target))
    print(target, rail[j], por[j], nrst[j])
```

> **Trap to avoid:** the reset RC's time constant is not the reset delay. The delay is the time to reach the MCU's input-high threshold, which depends on the threshold voltage and the initial condition.

> **Trap to avoid:** a 100 nF reset capacitor can interfere with a debug probe's reset line. Some probes drive the reset pin with a weak pull-down or a pulse; a large capacitor slows the edge and can confuse the probe. Check the probe's recommendation.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Reset $\tau$ | 1.00 ms | 1.00 ms | <0.1% | $RC$ |
| Time to 0.9 V | 0.318 ms | 0.3185 ms | 0.2% | Exponential |
| Time to 1.0 V | 0.361 ms | 0.3611 ms | 0.03% | Exponential |
| Button recovery | 0.361 ms ideal | 0.3602 ms | 0.3% | Release to 1 V |
| Series RC | 1 ns | — | — | $100\,\Omega\times10\,\text{pF}$ |
| POR filter | 10 µs | ≈10 µs | — | $10\,\text{k}\times1\,\text{nF}$ |
| VCAP droop, 2.2 µF | 45.5 mV | 39.5 mV | −13% | Source R and finite edge |
| VCAP droop, 1 µF | 100 mV | 65.0 mV | −35% | Source R and finite edge |
| Crystal load caps | 14 pF | — | — | $2(C_L-C_{stray})$ |
| 100 nF SRF, 0.5 nH | 22.5 MHz | — | — | $1/(2\pi\sqrt{LC})$ |
| 100 nF SRF, 2 nH | 11.3 MHz | — | — | Via inductance |
| 100 nF $|Z|$ at 100 MHz, 2 nH | 1.26 Ω | — | — | ESL dominates |

The VCAP hand estimate is deliberately conservative: it assumes the regulator supplies no current during the step. The simulation's source resistance supplies part of the charge, so the measured droop is smaller. Use the hand estimate for the worst case and the simulation for the actual circuit.

---

## 7. Numericals to solve

1. **Crystal load.** A crystal specifies $C_L=12\,\text{pF}$. The layout stray is 4 pF. Calculate $C_1=C_2$. If the actual stray is 6 pF, what is the new load capacitance and the approximate frequency shift for $C_m=20\,\text{fF}$, $C_0=5\,\text{pF}$?

2. **Reset.** An MCU has $V_{IH}=0.7V_{DD}=2.31\,\text{V}$ at $V_{DD}=3.3\,\text{V}$. The reset network is 10 kΩ and 10 nF. Calculate $\tau$ and the time to release. Is a 10 nF capacitor enough to filter a 1 µs glitch?

3. **Reset current.** The reset capacitor is 100 nF and the button discharges it through a 100 Ω series resistor. What is the peak discharge current at 3.3 V? What is the RC time constant?

4. **Brownout.** A 3.3 V rail dips to 2.8 V for 50 µs. The MCU's BOR threshold is 2.7 V with a 10 µs filter. Does the BOR assert? What if the dip is 5 µs?

5. **VCAP.** A core load step is 150 mA for 2 µs. The VCAP capacitor is 4.7 µF with 30 mΩ ESR. Estimate the droop. Is a 2.2 µF capacitor adequate?

6. **Decoupling.** A 100 nF capacitor has 0.4 nH ESL and a 1.5 nH via path. Calculate the self-resonant frequency and the impedance at 50 MHz and 100 MHz. What dominates above self-resonance?

7. **Clock budget.** A UART runs at 115.2 kbaud with 3% total tolerance. The MCU's internal RC oscillator is ±2% over temperature. Is it adequate? What if the UART is 1 Mbaud with 2% tolerance?

8. **Boot strap.** A boot pin has a 10 kΩ pull-down and an external device that leaks 50 µA at 3.3 V. What is the pin voltage? Is it below the logic-low threshold of 0.3VDD = 0.99 V?

**Selected checks:**

- (1) $C=2(12-4)=16\,\text{pF}$. With 6 pF stray, $C_L=8+6=14\,\text{pF}$; the shift is about $-78\,\text{ppm}$ for the 2 pF change, as in the text.
- (2) $\tau=100\,\mu\text{s}$; release at $-\tau\ln(1-2.31/3.3)=120\,\mu\text{s}$. A 1 µs glitch is attenuated by about $1/\sqrt{1+(2\pi(1\,\text{MHz})(100\,\mu\text{s}))^2}\approx0.0016$, so it is well filtered.
- (3) $I=3.3/100=33\,\text{mA}$; $\tau=100\,\Omega\times100\,\text{nF}=10\,\mu\text{s}$.
- (4) 2.8 V is above 2.7 V, so the BOR does not assert at the threshold; the 50 µs dip may still be filtered. A 5 µs dip is shorter than the 10 µs filter and is likely ignored.
- (5) $\Delta V=(0.15)(2\,\mu\text{s})/4.7\,\mu\text{F}+(0.15)(0.03)=63.8\,\text{mV}+4.5\,\text{mV}=68.3\,\text{mV}$. A 2.2 µF capacitor gives 136 mV + 4.5 mV, which may be too much.
- (6) $f_{SRF}=1/(2\pi\sqrt{(1.9\,\text{nH})(100\,\text{nF})})=11.5\,\text{MHz}$; at 50 MHz, the ESL impedance is 0.60 Ω; at 100 MHz, 1.19 Ω. Above self-resonance, the ESL and via inductance dominate.
- (7) The internal RC's ±2% is inside a 3% UART budget but marginal with the receiver's error; at 1 Mbaud with 2%, it is not adequate. Use a crystal or a trimmed oscillator.
- (8) $V=50\,\mu\text{A}\times10\,\text{k}\Omega=0.5\,\text{V}$, below 0.99 V, so the pull-down holds the pin low—but check the leakage over temperature and the external device's powered-off behavior.

---

## Errata and traps

- **The crystal's load capacitors are not “22 pF because the dev board used 22 pF.”** The value depends on the crystal's $C_L$ and the layout stray. Measure or calculate, and check the startup margin.
- **A crystal's frequency is not its label.** The actual frequency depends on the load capacitance, temperature, aging, and drive level. A 20 ppm crystal can be 50 ppm off with the wrong load.
- **The reset RC is not a power-on reset.** It holds the pin low for a while, but it does not monitor the supply. Use the MCU's POR/BOR or an external supervisor.
- **A large reset capacitor can prevent the debug probe from connecting.** The probe may need to drive NRST low; a 100 nF capacitor and a 10 kΩ pull-up form a slow node. Check the probe's drive strength and timing.
- **The brownout threshold must cover flash, not just the core.** A 3.3 V MCU may run at 2.0 V but not read flash reliably below 2.7 V. Read the datasheet's minimum operating voltage for each block.
- **A floating boot pin is not a defined logic level.** Add a pull-up or pull-down, and check the external device's leakage during power-up.
- **The debug port is an external connector.** It needs ESD protection, series resistors, and a ground pin next to the signals. A probe cable is an antenna.
- **VCAP is not a generic bulk capacitor.** The datasheet specifies the value and ESR range. Too large or too small can destabilize the internal regulator.
- **The 100 nF decoupling capacitor's via inductance can dominate.** A 2 nH via path gives 1.26 Ω at 100 MHz; the capacitor's own impedance is 16 mΩ. Put the via next to the pad and use a ground plane.
- **The internal RC oscillator is not a crystal.** Its accuracy over temperature and voltage may be ±1–5%. Check the protocol's clock budget before using it for UART, CAN, or USB.
- **The simulation's switch and comparator are ideal.** A real POR has a threshold tolerance, hysteresis, delay, and supply-current dependence. Read the datasheet's timing diagram.

---

**Next:** Lesson 15 moves from the MCU's digital core to the ADC: resolution, accuracy, the error budget, sampling, and the difference between a 12-bit converter and a 12-bit measurement.
