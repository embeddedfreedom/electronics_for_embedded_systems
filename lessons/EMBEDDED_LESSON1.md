# Embedded Lesson 1 — The Analog Reality of a Digital Pin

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


**Reference:** Horowitz & Hill, *The Art of Electronics*, Chapter 1; your MCU datasheet's “Absolute Maximum Ratings” and “DC Characteristics” tables.

**Why this lesson first:** before filters, gate drivers, isolation, or 50 Ω traces, you need one habit: read every “digital” pin as an analog circuit with a source, a load, a return path, and a datasheet limit. Most embedded hardware failures are not subtle. They are a pin asked to source too much current, a divider loaded by an ADC, a logic margin eaten by ground bounce, or a part run outside its absolute maximum.

---

## 1. Concept

A voltage is a difference in electric potential between two points. A current is the flow of charge. A resistor limits current and converts electrical energy to heat. Power is the rate of energy transfer.

A microcontroller pin is not a ideal switch. An output high is a transistor connected to the supply through some finite resistance; an output low is a transistor connected to ground through some finite resistance. An input is a high-impedance node with leakage current and input capacitance. A PCB trace is a small resistor and inductor. The return current must get back to the source somehow.

“Digital” is a convention layered on top of these analog facts. A logic family promises:

- A driver output high $V_{OH}$ above some minimum at a specified current.
- A driver output low $V_{OL}$ below some maximum at a specified current.
- A receiver input high $V_{IH}$ above which it reads 1.
- A receiver input low $V_{IL}$ below which it reads 0.

The gaps $V_{OH}-V_{IH}$ and $V_{IL}-V_{OL}$ are the **noise margins**. They are the budget for ground bounce, crosstalk, ringing, and temperature drift. If you spend that budget in the layout, the firmware sees random faults.

---

## 2. Hand derivation

### 2.1 Ohm's law, Kirchhoff, power

$V=IR,\qquad P=VI=I^2R=\frac{V^2}{R}.$

Kirchhoff's voltage law: the sum of voltage drops around a closed loop is zero. Kirchhoff's current law: the sum of currents into a node is zero.

Series resistance:

$R_s=R_1+R_2+\cdots.$

Parallel resistance:

$\frac{1}{R_p}=\frac{1}{R_1}+\frac{1}{R_2}+\cdots \quad\Rightarrow\quad R_p=\frac{R_1R_2}{R_1+R_2}\ \text{(two resistors)}.$

### 2.2 Voltage divider and Thevenin equivalent

For a divider with $R_1$ from $V_{in}$ to $V_{out}$ and $R_2$ from $V_{out}$ to ground:

$V_{out}=V_{in}\frac{R_2}{R_1+R_2}.$

The divider's Thevenin resistance is

$R_{Th}=R_1\parallel R_2.$

Any load $R_L$ forms a divider with $R_{Th}$:

$V_{out,loaded}=V_{out,open}\frac{R_L}{R_L+R_{Th}}.$

A leakage current $I_{leak}$ into or out of the node shifts the voltage by approximately

$\Delta V\approx I_{leak}R_{Th}.$

This is the first place a “correct” divider goes wrong: the ADC input is not infinite impedance, and the leakage current is multiplied by the Thevenin resistance.

### 2.3 LED and resistor

For an LED in series with a resistor from $V_{CC}$ to ground:

$V_{CC}=IR+V_f \quad\Rightarrow\quad R=\frac{V_{CC}-V_f}{I}.$

First pass: treat $V_f$ as constant from the datasheet at the target current. The resistor power is

$P_R=I^2R=(V_{CC}-V_f)I.$

The LED power is $P_{LED}=V_fI$. Check both against the package ratings and the temperature derating.

### 2.4 GPIO output resistance

A real output high is a supply voltage behind a resistance $R_{out}$:

$V_{OH}=V_{CC}-I_{load}R_{out}.$

For a low output:

$V_{OL}=I_{load}R_{out}.$

The datasheet's $V_{OH}$/$V_{OL}$ at a specified current gives an effective $R_{out}$:

$R_{out}\approx\frac{V_{CC}-V_{OH}}{I_{test}}\quad\text{or}\quad R_{out}\approx\frac{V_{OL}}{I_{test}}.$

Do not assume the same $R_{out}$ for source and sink; the PMOS and NMOS are different devices and often different sizes.

### 2.5 Logic noise margins

$NM_H=V_{OH(min)}-V_{IH(min)},\qquad NM_L=V_{IL(max)}-V_{OL(max)}.$

If a ground bounce or crosstalk adds $V_{noise}$ to the low level, the effective low margin is $NM_L-V_{noise}$. A 0.4 V margin disappears under 0.5 V of ground bounce. That is why Lesson 3 matters.

### 2.6 Power and derating

Resistor power rating is specified at a ambient temperature, often 70 °C or 25 °C, and derates to zero at 155 °C or similar. Read the derating curve. A “1/4 W” resistor is not 250 mW at 125 °C.

**Assumptions in this lesson:** resistors are linear and within their power rating; the LED $V_f$ is approximately constant for a first pass; the GPIO resistance is approximately constant; trace resistance and inductance are negligible at DC. Later lessons relax these.

---

## 3. Worked numerical example

### 3.1 A 3.3 V LED indicator

**Given:** $V_{CC}=3.3\,\text{V}$, red LED $V_f\approx2.0\,\text{V}$ at $6\,\text{mA}$, target $I=6\,\text{mA}$.

$R=\frac{3.3-2.0}{0.006}=216.7\,\Omega.$

Nearest E12 value: $220\,\Omega$.

First-pass current:

$I=\frac{3.3-2.0}{220}=5.91\,\text{mA}.$

Resistor power:

$P_R=I^2R=(5.91\times10^{-3})^2(220)=7.68\,\text{mW}.$

LED power:

$P_{LED}=V_fI=(2.0)(5.91\times10^{-3})=11.8\,\text{mW}.$

A 0.1 W (100 mW) resistor derated to 50% gives 50 mW, so 7.7 mW is comfortable. A 0603 0.1 W part is fine; a 0402 0.063 W part is also fine at this current, but check the derating.

The simulated LED model is

```ngspice
.model LED D(Is=1e-20 N=1.8 Rs=5)
```

At 3.3 V through 220 Ω, ngspice gives:

- $V_f=1.938\,\text{V}$
- $I=6.190\,\text{mA}$
- $P_R=8.43\,\text{mW}$
- $P_{LED}=12.0\,\text{mW}$

The 4.7% current difference from the first-pass calculation is the LED's non-constant $V_f$. That is normal. If you need an exact current, solve the diode equation or measure the LED.

### 3.2 A 12 V sensor divider into a 3.3 V ADC

**Given:** $V_{in}=12\,\text{V}$ nominal, $R_1=10\,\text{k}\Omega$ from $V_{in}$ to the ADC node, $R_2=3.6\,\text{k}\Omega$ from the ADC node to ground.

Open-circuit output:

$V_{out}=12\frac{3.6}{10+3.6}=3.176\,\text{V}.$

Thevenin resistance:

$R_{Th}=10\,\text{k}\parallel3.6\,\text{k} =\frac{(10)(3.6)}{13.6}=2.647\,\text{k}\Omega.$

With 1 µA of ADC leakage:

$\Delta V=(1\times10^{-6})(2.647\times10^{3})=2.65\,\text{mV}.$

Simulated unloaded: **3.17647 V**. Simulated with a 3.3 MΩ load (approximately 1 µA at 3.3 V): **3.17393 V**. Difference: **2.54 mV**.

A 12-bit ADC with a 3.3 V reference has one LSB of

$\frac{3.3}{4096}=0.806\,\text{mV}.$

So the leakage error is about **3.2 LSB**. That is not catastrophic, but it is real, and it grows with temperature and with a higher-impedance divider.

**The trap:** at the maximum input of 14.4 V (a 12 V battery on charge), the same divider gives

$V_{out}=14.4\frac{3.6}{13.6}=3.812\,\text{V}.$

That is above the ADC's 3.3 V absolute maximum. The nominal design is not a worst-case design. You need a higher divider ratio, a clamp, or both. A 10 kΩ/3.0 kΩ divider gives 3.323 V at 14.4 V, still marginal; 10 kΩ/2.7 kΩ gives 3.06 V at 14.4 V but only 2.55 V at 12 V, wasting ADC range. This is the classic accuracy-vs-protection trade-off.

**Divider current and power:** at 12 V, $I=12/13.6\,\text{k}=0.882\,\text{mA}$; $P_{R1}=7.78\,\text{mW}$, $P_{R2}=2.80\,\text{mW}$. A 0.1 W resistor is fine, but a 10 kΩ/3.6 kΩ divider burns 10.6 mW continuously. For a battery product, that matters.

**Tolerance:** 1% resistors give a worst-case ratio error of about 1.9%, or 60 mV at 3.176 V—75 LSB. If you need absolute accuracy, calibrate the divider in firmware or use 0.1% resistors. The ADC's own reference error may dominate anyway.

### 3.3 Logic margin

A 3.3 V CMOS driver with $V_{OH(min)}=2.4\,\text{V}$ at 4 mA and $V_{OL(max)}=0.4\,\text{V}$ drives a receiver with $V_{IH(min)}=2.0\,\text{V}$ and $V_{IL(max)}=0.8\,\text{V}$:

$NM_H=2.4-2.0=0.4\,\text{V},\qquad NM_L=0.8-0.4=0.4\,\text{V}.$

Those are the entire budgets. A 0.5 V ground bounce on the receiver's ground consumes the low margin and then some. This is exactly the failure mode that appears when a motor or relay switches nearby.

---

## 4. Circuit

### 4.1 LED bench

```
        R1 = 220 Ω
3.3 V ──/\/\/\──┬──|>|── GND
                │   LED
                │
               GND
```

**Netlist (`../embedded_sim/lesson01_led.cir`):**

```ngspice
* Lesson 1: 3.3 V GPIO driving a red LED
V1 vcc 0 DC 3.3
R1 vcc a 220
D1 a 0 LED
.model LED D(Is=1e-20 N=1.8 Rs=5)

.control
op
print all
dc V1 0 3.3 0.01
setplot dc1
wrdata lesson01_led_dc.txt v(a) i(V1)
.endc
.end
```

![Schematic — Lesson 1: 3.3 V GPIO driving a red LED](../figures/lesson-1-3-3-v-gpio-driving-a-red-led.png)

![Waveform — Lesson 1: 3.3 V GPIO driving a red LED](../graphs/lesson01_led_dc.png)

`i(V1)` is the current supplied by the source; it is negative because the source delivers current. The LED current is $-i(V1)$.

### 4.2 Divider bench

```
12 V ── R1 10k ──┬── ADC node
                 │
                R2 3.6k
                 │
                GND

ADC leakage: a 3.3 MΩ resistor to ground approximates 1 µA at 3.3 V.
```

**Netlist (`../embedded_sim/lesson01_divider.cir`):**

```ngspice
* Lesson 1: 12 V divider with ADC leakage
V1 in 0 DC 12
R1 in out 10k
R2 out 0 3.6k
* 3.3 MΩ draws about 1 µA at 3.3 V
Rleak out 0 3.3Meg

.control
op
print all
.endc
.end
```

![Schematic — Lesson 1: 12 V divider with ADC leakage](../figures/lesson-1-12-v-divider-with-adc-leakage.png)

![Waveform — Lesson 1: 12 V divider with ADC leakage](../graphs/lesson01_divider_dc.png)

Remove `Rleak` for the unloaded case. Change `V1` to 14.4 V to see the overvoltage trap.

---

## 5. Analysis commands

Run the LED bench:

```bash
cd embedded_sim
ngspice -b lesson01_led.cir > lesson01_led.log 2>&1
```

At the operating point you should see `a ≈ 1.938 V` and `v1#branch ≈ -6.19 mA`.

Run the divider bench:

```bash
ngspice -b lesson01_divider.cir > lesson01_divider.log 2>&1
```

You should see `out ≈ 3.17393 V` with the leakage resistor and `3.17647 V` without it.

A small Python plot for the LED DC sweep:

```python
import numpy as np
import matplotlib.pyplot as plt

d = np.loadtxt("lesson01_led_dc.txt")
# wrdata with two vectors: v(a) column, then i(V1) column
# The exact columns depend on the ngspice version; inspect the header if needed.
v_led = d[:, 1]
i_led = -d[:, 3]

plt.plot(v_led, i_led * 1e3)
plt.xlabel("LED voltage (V)")
plt.ylabel("LED current (mA)")
plt.title("LED forward characteristic")
plt.grid(True, alpha=0.3)
plt.savefig("lesson01_led.png", dpi=150)
plt.show()
```

If the columns look wrong, run `ngspice` interactively and `display` the vectors, or write one vector per file. The rule from the analog batch applies: `wrdata` with multiple vectors writes a separate scale column for each vector.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---|---|---|---|
| LED $V_f$ at 6 mA | 2.000 V | 1.938 V | 3.1% | First-pass $V_f$ is not constant |
| LED current | 5.91 mA | 6.190 mA | 4.7% | Lower $V_f$ leaves more across $R$ |
| $P_R$ | 7.68 mW | 8.43 mW | 9.8% | Higher current |
| $P_{LED}$ | 11.8 mW | 12.0 mW | 1.7% | $V_fI$ product |
| Divider $V_{out}$ unloaded | 3.176 V | 3.17647 V | <0.1% | Exact divider |
| Divider $V_{out}$ with 1 µA | 3.174 V | 3.17393 V | <0.1% | Thevenin loading |
| Leakage error | 2.65 mV | 2.54 mV | 4% | Leakage is not exactly 1 µA |
| Thevenin resistance | 2.647 kΩ | — | — | Hand calculation |
| $V_{out}$ at 14.4 V | 3.812 V | — | — | Exceeds 3.3 V ADC |

> **Trap to avoid:** the “220 Ω for a 3.3 V LED” recipe is a starting point, not a design. The LED current depends on the actual $V_f$ at the actual current and temperature. If the LED is a high-brightness part with $V_f=3.0\,\text{V}$, the same 220 Ω gives only 1.4 mA.

> **Trap to avoid:** a divider's output impedance is not $R_2$. It is $R_1\parallel R_2$. The ADC sees the parallel combination, and the leakage error is proportional to that, not to $R_2$.

> **Trap to avoid:** a 12 V nominal divider is not a 14.4 V design. Battery, load-dump, and unplug transients all count. Protect the ADC pin explicitly; do not rely on the nominal math.

---

## 7. Numericals to solve

Solve by hand first, then check in ngspice.

1. **5 V LED.** $V_{CC}=5\,\text{V}$, green LED $V_f=2.1\,\text{V}$ at 10 mA. Choose the nearest E12 resistor, calculate the actual current, resistor power, and LED power. Is a 0603 0.1 W resistor acceptable at 25 °C? At 85 °C with 50% derating?

2. **24 V divider.** A 24 V nominal, 30 V maximum sensor must feed a 3.3 V ADC. Choose $R_1$ and $R_2$ so that the maximum is ≤3.3 V and the nominal is as close to 3.0 V as practical. Calculate the Thevenin resistance, the 1 µA leakage error, and the divider power. What tolerance do you need for 0.5% absolute accuracy?

3. **GPIO source resistance.** A 3.3 V GPIO has $V_{OH}=2.9\,\text{V}$ at 8 mA. Estimate $R_{out}$. It drives a 220 Ω LED branch with $V_f=2.0\,\text{V}$. Solve the loop including $R_{out}$ (one iteration is enough) and compare with the ideal 3.3 V result. What is the actual LED current?

4. **Logic margin.** A 3.3 V driver has $V_{OH}=2.4\,\text{V}$, $V_{OL}=0.4\,\text{V}$; the receiver has $V_{IH}=2.0\,\text{V}$, $V_{IL}=0.8\,\text{V}$. A ground bounce of 0.35 V appears on the receiver's ground. What are the effective high and low margins? Does the link survive?

5. **ADC LSB.** A 12-bit ADC uses a 3.3 V reference. What is one LSB in volts? A 2.5 mV divider error is how many LSBs? If the divider uses 1% resistors with a worst-case ratio error of 1.9%, how many LSBs is that at 3.0 V?

6. **Resistor power.** A 10 kΩ resistor has 12 V across it. What is the power? What is the current? If the resistor is rated 0.1 W at 70 °C and derates linearly to zero at 155 °C, what is its rating at 100 °C?

**Selected checks:**

- (1) $R=291\,\Omega$; nearest E12 is 270 Ω or 330 Ω. 270 Ω gives 10.7 mA; 330 Ω gives 8.8 mA. $P_R$ at 270 Ω is 31 mW; at 330 Ω is 25 mW.
- (2) One solution: $R_1=20\,\text{k}\Omega$, $R_2=2.4\,\text{k}\Omega$ gives 3.214 V at 30 V and 2.571 V at 24 V. $R_{Th}=2.143\,\text{k}\Omega$; 1 µA gives 2.14 mV. Power at 24 V is 25.7 mW.
- (3) $R_{out}=(3.3-2.9)/0.008=50\,\Omega$. The LED current is roughly $(3.3-2.0)/(220+50)=4.8\,\text{mA}$, not 5.9 mA.
- (4) High margin $=2.4-2.0-0.35=-0.05\,\text{V}$ if the bounce adds to the high level; low margin $=0.8-0.4-0.35=0.05\,\text{V}$. The link is marginal.
- (5) 0.806 mV/LSB; 2.5 mV is 3.1 LSB; 1.9% of 3.0 V is 57 mV, or 71 LSB.

---

## Errata and traps

- **The LED model is a lesson model, not a specific part.** `Is=1e-20`, `N=1.8`, `Rs=5` gives a plausible red LED curve, but the actual $V_f$ at 6 mA depends on the part, bin, and temperature. Use the vendor's curve for a real design.
- **The divider leakage resistor is a convenience.** A 3.3 MΩ resistor to ground draws about 1 µA at 3.3 V, but a real ADC leakage current is specified over temperature and may be ±, not just one direction. Check the sign and the max.
- **The 12 V nominal example is intentionally not worst-case-safe.** The 14.4 V calculation is the lesson: a divider that is correct at nominal can destroy the ADC at maximum. Add a clamp or change the ratio.
- **A GPIO's datasheet $V_{OH}$ is at a specified current.** It is not a constant voltage source. If you load it harder, $V_{OH}$ falls and the LED current is lower than the simple calculation.

---

**Next:** Lesson 2 adds capacitance, inductance, impedance, and the time/frequency view. That is the language you need for filters, decoupling, transmission lines, and crystals.
