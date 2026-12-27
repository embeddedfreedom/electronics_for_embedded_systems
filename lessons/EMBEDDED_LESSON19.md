# Embedded Lesson 19 — Digital Interfaces, Level Translation, and Protection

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


**Reference:** NXP, *UM10204 I²C-bus specification and user manual*; TI, *SPI and I²C Bus Buffers* and *Voltage-Level Translation*; the MCU's datasheet (VIH, VIL, absolute maximum, injection current); IEC 61000-4-2 (ESD) and IEC 61000-4-4 (EFT); the connector and cable datasheets.

**Why this lesson:** a digital interface is a protocol on top of an analog circuit. The protocol says which edge means a one; the analog circuit decides whether the edge arrives, how much it rings, how long it takes to rise, and whether the receiver survives the trip. I²C is limited by bus capacitance and pull-up strength. SPI is limited by edge rate and termination. A 5 V driver into a 3.3 V pin is limited by the clamp diode and the injection current. This lesson treats the wire, the pull-up, the series resistor, and the clamp as first-class parts of the interface.

---

## 1. Concept

### 1.1 Two contracts: logic and signal integrity

Every digital link has two contracts:

1. **Logic:** the driver's $V_{OH}$ must exceed the receiver's $V_{IH}$, and the driver's $V_{OL}$ must be below the receiver's $V_{IL}$, at the actual supply, temperature, and load.
2. **Signal integrity:** the waveform must reach those levels before the receiver samples it, without overshoot beyond the absolute maximum, without ringing that crosses a threshold twice, and without crosstalk from the neighboring trace.

A link can pass the logic check on paper and fail on the board because the rise time is too slow, the trace is too long, the ground return is missing, or the receiver's clamp diode conducts on every edge.

### 1.2 Push-pull versus open-drain

A **push-pull** output actively drives high and low. It is fast and has a low output impedance, but two push-pull outputs cannot share a wire: if one drives high and the other low, the current is limited only by the two output resistances. A push-pull output must be used point-to-point, or with a direction control and a bus arbiter.

An **open-drain** output can only pull low; the high level comes from a pull-up resistor. Several open-drain outputs can share a wire and form a wired-AND: if any device pulls low, the wire is low. I²C, SMBus, and many reset/fault lines use open-drain. The price is the rise time: the pull-up resistor and the bus capacitance form an RC, and the fall time is set by the driver's on-resistance.

### 1.3 I²C is a capacitance-limited bus

I²C uses two open-drain wires, SDA and SCL, with pull-up resistors $R_p$. The bus is a wired-AND. The rise time from 30% to 70% of $V_{DD}$ is

$t_r=0.8473R_pC_b,$

where $C_b$ is the total bus capacitance: the IC pins, the traces, the connector, and the cable. The fall time is set by the driver's $R_{on}$ and $C_b$:

$t_f\approx2.2R_{on}C_b.$

The I²C specification limits $t_r$ for each speed mode. Standard mode (100 kHz) allows 1000 ns; Fast mode (400 kHz) allows 300 ns; Fast-mode Plus (1 MHz) allows 120 ns. The bus capacitance is limited to about 400 pF for Standard/Fast mode and 550 pF for Fast-mode Plus. The pull-up must satisfy two inequalities:

- **Maximum:** $R_p\le t_{r,max}/(0.8473C_b)$, so the rise time meets the mode.
- **Minimum:** $R_p\ge(V_{DD}-V_{OL})/I_{OL}$, so the driver can pull the bus low enough while sinking its rated current.

These two inequalities can conflict. At 3.3 V, $V_{OL}=0.4\,\text{V}$, $I_{OL}=3\,\text{mA}$, the minimum is 967 Ω. At 400 pF and 300 ns, the maximum is 885 Ω. There is no passive pull-up that meets both: the bus is too capacitive for Fast mode with a 3 mA sink. The fix is a lower-capacitance bus, a stronger driver, or an active pull-up. This is the most common I²C surprise.

The pull-up also sets the low-level power: when the bus is low, the resistor dissipates

$P_{low}=\frac{V_{DD}^2}{R_p}.$

For 3.3 V and 4.7 kΩ, that is 2.3 mW; for 2.2 kΩ, 4.95 mW. The average power depends on the duty cycle, but the resistor's package and the bus's thermal rise are part of the design.

### 1.4 SPI is a point-to-point transmission line

SPI uses push-pull drivers and a separate chip-select per device. The clock can be tens of MHz, and the edges can be sub-nanosecond. At those edge rates, the trace is a transmission line even if it is only a few centimeters long. The source impedance, the trace's characteristic impedance, and the load capacitance determine the overshoot and ringing.

A series resistor at the source damps the reflection:

$R_s\approx Z_0-R_{out},$

where $R_{out}$ is the driver's output resistance. The reflection coefficient at the source is

$\Gamma_s=\frac{R_s+R_{out}-Z_0}{R_s+R_{out}+Z_0}.$

For a 50 Ω line and a 10 Ω driver, a 33 Ω series resistor gives 43 Ω and $\Gamma_s=-0.075$; without the resistor, $\Gamma_s=-0.667$. The first overshoot at an open end is roughly

$V_{pk}\approx V_s\frac{2Z_0}{Z_0+R_s+R_{out}}.$

For 3.3 V, 50 Ω, and 43 Ω, that is 3.55 V—close to the bench's 3.59 V. Without the series resistor, the first incident is 2.75 V and the open-end reflection doubles it to 5.5 V; the bench's 6.09 V includes the ringing and the capacitive load. A receiver with a 3.6 V absolute maximum is already overstressed.

The series resistor also limits the edge current and the EMI. It should be placed at the source, not at the receiver, so it sees the driver's fast edge. A resistor at the receiver slows the edge but does not damp the source reflection.

### 1.5 UART is a timing contract

A UART has no clock wire. The receiver samples each bit at a known number of bit times after the start edge. The total timing error is the sum of the transmitter's baud error, the receiver's baud error, the start-bit detection error, and the cable's skew. A common budget is 2–3% of a bit time. A crystal oscillator is comfortably inside; an internal RC oscillator at ±2% over temperature is marginal, especially at 1 Mbaud where the bit time is 1 µs and 2% is 20 ns.

The idle level is high. A break condition is a long low; a framing error is a missing stop bit. The transceiver, if any (RS-232, RS-485), adds its own delay and fail-safe biasing.

### 1.6 Level translation is not a resistor divider

A level translator must satisfy four conditions:

1. **DC levels:** the driver's $V_{OH}$ must exceed the receiver's $V_{IH}$, and the driver's $V_{OL}$ must be below the receiver's $V_{IL}$.
2. **Absolute maximum:** the driver's high level must not exceed the receiver's supply plus the allowed clamp margin, usually $V_{DD}+0.3\,\text{V}$.
3. **Current:** the clamp current during an overvoltage must stay below the receiver's injection-current limit, often ±5 mA or ±20 mA.
4. **Speed:** the translator's propagation delay and rise time must fit the bit time and the setup/hold budget.

A resistor divider can shift a 5 V push-pull signal to 3.3 V, but it loads the driver, adds a source impedance, and is not bidirectional. A series resistor plus the receiver's clamp diode is common for slow signals, but the clamp current flows into the receiver's supply and can pump the rail. A dedicated translator (for example, a direction-controlled level shifter or a bus translator) is the right answer when the signal is fast, bidirectional, or safety-relevant.

For I²C, a bidirectional MOSFET translator uses a low-threshold N-channel FET with the gate at the lower supply and the source on the lower-voltage side. When either side pulls low, the FET's body diode starts conduction and the channel completes it. The low level is a few hundred millivolts, and the pull-ups on both sides set the rise times. The translator's capacitance and the FET's threshold limit the speed.

### 1.7 Protection is part of the interface

A connector is an entry point for ESD, EFT, and miswiring. The protection network has three jobs:

- **Steer the transient** to the chassis or the supply, not through the IC.
- **Clamp the voltage** below the IC's absolute maximum.
- **Limit the current** into the clamp and the IC.

A series resistor limits the current but also slows the edge. A TVS or an ESD array clamps the voltage but adds capacitance. A common-mode choke reduces the common-mode current on a differential pair but adds differential skew. The protection component must be placed at the connector, before the trace runs across the board.

For a 5 V driver into a 3.3 V input, a 100 Ω series resistor gives 14.26 mA of clamp current and a pin voltage of 3.574 V; a 1 kΩ resistor gives 1.5 mA and 3.500 V. The 3.574 V is just inside a 3.6 V absolute maximum, but the 14 mA injection current may latch up the IC. The 1 kΩ is safer but forms a 10 ns RC with a 10 pF pin, or 100 ns with a 100 pF cable—too slow for a fast SPI clock.

### 1.8 Ground is the other half of the signal

A single-ended signal needs a return path. At low frequency, the return current takes the path of least resistance; at high frequency, it takes the path of least inductance, which is the trace or plane directly under the signal. If the return path is broken by a slot, the current detours, the loop area grows, and the signal radiates and picks up noise.

A ribbon cable with one ground wire for eight signals has a large loop for each signal. A ground wire per signal, or a shielded cable with the shield bonded at both ends, is better. For a noisy environment, a differential pair with a common-mode choke and a shielded twisted pair is better still.

### 1.9 Hot-plug and back-powering

When a board is inserted into a live backplane, the connector's pins mate in an order set by their length. The ground pins should mate first, then the power pins, then the signal pins. The bulk capacitance charges through the connector and the backplane's inductance; the inrush can be tens of amps. A hot-swap controller or a precharge resistor limits the inrush.

A signal pin that is driven before the board's supply is valid can back-power the board through the IC's ESD diodes. The current flows from the external driver into the board's rail, raising it and possibly damaging the IC. Use a series resistor, a bus switch, or a hot-swap controller that holds the I/Os in a high-impedance state until the rail is valid.

---

## 2. Hand derivation

### 2.1 I²C rise time

For $R_p=4.7\,\text{k}\Omega$ and $C_b=100\,\text{pF}$:

$t_r=0.8473(4.7\,\text{k})(100\,\text{p})=398\,\text{ns}.$

For $R_p=2.2\,\text{k}\Omega$ and the same capacitance:

$t_r=0.8473(2.2\,\text{k})(100\,\text{p})=187\,\text{ns}.$

For $R_p=2.2\,\text{k}\Omega$ and $C_b=400\,\text{pF}$:

$t_r=0.8473(2.2\,\text{k})(400\,\text{p})=745\,\text{ns}.$

The bench gives 398 ns, 187 ns, and 745 ns. The 4.7 kΩ/100 pF case meets Standard mode (1000 ns) but not Fast mode (300 ns). The 2.2 kΩ/100 pF case meets Fast mode. The 2.2 kΩ/400 pF case meets Standard mode but not Fast mode.

### 2.2 Pull-up limits

For $V_{DD}=3.3\,\text{V}$, $V_{OL}=0.4\,\text{V}$, and $I_{OL}=3\,\text{mA}$:

$R_{p,min}=\frac{3.3-0.4}{0.003}=967\,\Omega.$

For 100 pF and Fast mode:

$R_{p,max}=\frac{300\,\text{ns}}{0.8473(100\,\text{pF})}=3.54\,\text{k}\Omega.$

A 2.2 kΩ pull-up is inside both limits. For 400 pF:

$R_{p,max}=\frac{300\,\text{ns}}{0.8473(400\,\text{pF})}=885\,\Omega,$

which is below the 967 Ω minimum. The passive solution does not exist. Either reduce the bus capacitance, use a driver with a higher $I_{OL}$, or use an active pull-up.

### 2.3 SPI series damping

For $Z_0=50\,\Omega$, $R_{out}=10\,\Omega$, and $R_s=33\,\Omega$:

$\Gamma_s=\frac{43-50}{43+50}=-0.075.$

The first overshoot at an open end is approximately

$V_{pk}=3.3\frac{2(50)}{50+43}=3.55\,\text{V}.$

The bench gives 3.59 V. Without the series resistor:

$\Gamma_s=\frac{10-50}{10+50}=-0.667,$

and the first incident is $3.3(50/60)=2.75\,\text{V}$, doubling to 5.5 V at the open end. The bench's 6.09 V includes the ringing and the 10 pF load. The series resistor reduces the overshoot by about 10×.

### 2.4 Clamp current

For a 5 V driver, a 3.3 V rail, and a series resistor $R_s$, the clamp current is approximately

$I_{clamp}=\frac{5-3.3-V_F}{R_s},$

where $V_F$ is the clamp diode's forward drop at that current. For $R_s=100\,\Omega$ and $V_F\approx0.27\,\text{V}$:

$I_{clamp}=\frac{5-3.574}{100}=14.26\,\text{mA}.$

For $R_s=1\,\text{k}\Omega$ and $V_F\approx0.20\,\text{V}$:

$I_{clamp}=\frac{5-3.500}{1\,\text{k}}=1.50\,\text{mA}.$

The pin voltage is the rail plus the diode drop: 3.574 V and 3.500 V. The 100 Ω case is at the edge of a 3.6 V absolute maximum and far above a typical ±5 mA injection limit. The 1 kΩ case is safer, but the RC with the pin and cable capacitance is slower.

### 2.5 Level divider

For a 5 V source and a divider to 3.3 V, choose $R_1=1.8\,\text{k}\Omega$ and $R_2=3.3\,\text{k}\Omega$:

$V_{out}=5\frac{3.3}{1.8+3.3}=3.235\,\text{V}.$

The divider current is

$I=\frac{5}{5.1\,\text{k}}=0.980\,\text{mA},$

and the Thevenin source resistance is

$R_{th}=1.8\,\text{k}\parallel3.3\,\text{k}=1.16\,\text{k}\Omega.$

With 10 pF, the rise time is about $2.2R_{th}C=25.5\,\text{ns}$; with 100 pF, 255 ns. The divider is acceptable for a slow UART or GPIO, not for a 10 MHz SPI clock.

### 2.6 UART timing budget

At 115.2 kbaud, the bit time is

$T_b=\frac{1}{115200}=8.68\,\mu\text{s}.$

A 2% clock error is 0.174 µs per bit. Over 10 bits (start, 8 data, stop), the accumulated error is 1.74 µs, or 20% of a bit—well beyond the receiver's sampling margin if both ends are off in the same direction. The UART budget is usually 2–3% total, not 2% per end. Use a crystal or a trimmed oscillator for reliable high-speed UART.

For 1 Mbaud, the bit time is 1 µs; 2% is 20 ns per bit, and 10 bits accumulate 200 ns—20% of a bit. The same conclusion.

### 2.7 ESD energy

The human-body model is a 100 pF capacitor charged to the test voltage, discharged through 1.5 kΩ. For 8 kV:

$E=\frac{1}{2}CV^2=\frac{1}{2}(100\,\text{pF})(8000)^2=3.2\,\text{mJ}.$

The peak current is approximately $V/R=8000/1500=5.33\,\text{A}$, with a rise time of a few nanoseconds. A series resistor and a TVS share the energy; the TVS's dynamic resistance and the trace inductance set the let-through voltage. The IC's own ESD structures are a last line of defense, not the primary path.

---

## 3. Worked numerical example

### 3.1 I²C bus at 3.3 V

**Given:** $V_{DD}=3.3\,\text{V}$, $C_b=100\,\text{pF}$, $R_p=4.7\,\text{k}\Omega$ or $2.2\,\text{k}\Omega$, $V_{OL}=0.4\,\text{V}$, $I_{OL}=3\,\text{mA}$.

| Quantity | 4.7 kΩ | 2.2 kΩ | Notes |
|---|---:|---:|---|
| Rise time, 100 pF | 398 ns | 187 ns | $0.8473R_pC_b$ |
| Fall time, 20 Ω driver | 4.4 ns | 4.4 ns | $2.2R_{on}C_b$ |
| Pull-up current, low | 0.702 mA | 1.50 mA | $V_{DD}/R_p$ |
| Pull-up power, low | 2.32 mW | 4.95 mW | $V_{DD}^2/R_p$ |
| Fast-mode limit | 300 ns | 300 ns | $t_r$ |
| Standard-mode limit | 1000 ns | 1000 ns | $t_r$ |
| Passes Fast mode? | No | Yes | 100 pF |
| Passes Standard? | Yes | Yes | 100 pF |

The 4.7 kΩ pull-up is the classic “safe” value for a small bus at 100 kHz. At 400 kHz, it is too slow even with 100 pF. The 2.2 kΩ pull-up is the usual Fast-mode choice, but it draws 1.5 mA whenever the bus is low and dissipates 4.95 mW in each pull-up.

### 3.2 Bus capacitance and the pull-up conflict

`lesson19_i2c_2k2_400p.cir` uses 2.2 kΩ and 400 pF:

- Rise time: **745 ns**.
- Standard mode (1000 ns): passes.
- Fast mode (300 ns): fails.

The pull-up minimum is 967 Ω and the Fast-mode maximum at 400 pF is 885 Ω. There is no passive resistor that satisfies both. A real design would reduce the bus capacitance (shorter cable, fewer devices), use a stronger driver, or use an active pull-up. The lesson is not “use 2.2 kΩ”; it is “solve both inequalities at the actual capacitance.”

### 3.3 SPI series damping

`lesson19_spi_noseries.cir` and `lesson19_spi_33r.cir` drive a 50 Ω line with a 10 Ω source, a 2 ns delay, and a 10 pF load. The driver edge is 0.5 ns.

| Case | Peak | Undershoot | Overshoot above 3.3 V |
|---|---:|---:|---:|
| No series resistor | 6.093 V | −2.787 V | +2.793 V |
| 33 Ω series | 3.591 V | −0.291 V | +0.291 V |

The 33 Ω resistor reduces the overshoot from 2.79 V to 0.29 V—about 10×. The total source resistance is 43 Ω, close to the 50 Ω line. The remaining 3.59 V peak is still at the edge of a 3.6 V absolute maximum; a 39 Ω or 47 Ω series resistor would be safer, at the cost of a slower edge.

The no-series undershoot of −2.787 V is equally dangerous: it forward-biases the receiver's ground clamp and can inject current into the substrate. The series resistor reduces it to −0.291 V.

### 3.4 5 V driver into a 3.3 V input

`lesson19_clamp_100r.cir` and `lesson19_clamp_1k.cir` drive a 5 V pulse through a series resistor into a 3.3 V rail with clamp diodes and a 10 pF pin capacitance.

| Series resistor | Pin voltage | Clamp current | Resistor power | Verdict |
|---:|---:|---:|---:|---|
| 100 Ω | 3.574 V | 14.26 mA | 20.3 mW | Too much injection current |
| 1 kΩ | 3.500 V | 1.50 mA | 2.25 mW | Safe, but slow |

The 100 Ω case is just under a 3.6 V absolute maximum but far above a ±5 mA injection limit. The 1 kΩ case is safe for the clamp but forms a 10 ns RC with 10 pF and a 100 ns RC with 100 pF. For a 1 MHz signal, 100 ns is a whole bit time. Use a dedicated translator for fast signals.

### 3.5 Level translator comparison

| Method | Direction | Speed | Cost | Best use |
|---|---|---|---|---|
| Resistor divider | Unidirectional | Slow | Low | Slow GPIO, enable |
| Series R + clamp | Unidirectional | Medium | Low | Slow input, with rail load |
| MOSFET I²C translator | Bidirectional | Medium | Low | I²C, SMBus |
| Dedicated translator | Bidirectional | Fast | Medium | SPI, UART, parallel bus |
| Open-drain + pull-up | Bidirectional | Medium | Low | I²C, reset, fault |
| Isolator | Bidirectional | Medium | High | Safety, high common mode |

A resistor divider from 5 V to 3.3 V is acceptable for a slow enable signal. It is not acceptable for a 10 MHz SPI clock. A dedicated translator with a known propagation delay and output drive is the robust choice.

---

## 4. Circuit

### 4.1 I²C rise-time bench

```text
Vcc ── Rp ── SDA ── Cb ── GND
               │
              S1 (open-drain driver)
               │
              GND
```

**Netlist (`../embedded_sim/lesson19_i2c_2k2.cir`):**

```ngspice
* Lesson 19: I2C open-drain rise time, Rp=2.2k, Cb=100p
Vcc vcc 0 DC 3.3
Rp vcc sda 2.2k
Cb sda 0 100p
S1 sda 0 drive 0 SW
.model SW SW(Ron=20 Roff=1e9 Vt=1.5 Vh=0.2)
Vdrive drive 0 PULSE(0 3.3 0 1n 1n 5u 10u)

.control
tran 1n 12u
setplot tran1
wrdata lesson19_i2c_2k2.txt v(sda) v(drive)
.endc
.end
```

![Schematic — Lesson 19: I2C open-drain rise time, Rp=2.2k, Cb=100p](../figures/lesson-19-i2c-open-drain-rise-time-rp-2-2k-cb-100p.png)

![Waveform — Lesson 19: I2C open-drain rise time, Rp=2.2k, Cb=100p](../graphs/lesson19_i2c_2k2.png)

The switch models the open-drain driver with 20 Ω on-resistance. The 100 pF capacitor is the bus capacitance. The 4.7 kΩ variant is `lesson19_i2c_4k7.cir`; the 400 pF variant is `lesson19_i2c_2k2_400p.cir`.

### 4.2 SPI series-damping bench

```text
Vdrv ── Rs 10 ── [optional 33 Ω] ── 50 Ω line, 2 ns ── 10 pF load
```

**Netlist (`../embedded_sim/lesson19_spi_33r.cir`):**

```ngspice
* Lesson 19: fast 3.3 V driver into a 50 ohm trace, 33 ohm series damping
Vdrv in 0 PULSE(0 3.3 0 0.5n 0.5n 50n 100n)
Rs in line 10
Rd line n2 33
T1 n2 0 out 0 Z0=50 TD=2n
Cload out 0 10p
Rterm out 0 1Meg

.control
tran 0.05n 500n
setplot tran1
wrdata lesson19_spi_33r.txt v(out) v(n2)
.endc
.end
```

![Schematic — Lesson 19: fast 3.3 V driver into a 50 ohm trace, 33 ohm series damping](../figures/lesson-19-fast-3-3-v-driver-into-a-50-ohm-trace-33-ohm-serie.png)

![Waveform — Lesson 19: fast 3.3 V driver into a 50 ohm trace, 33 ohm series damping](../graphs/lesson19_spi_33r.png)

The 10 Ω resistor is the driver's output resistance; the 33 Ω resistor is the series damping. The 1 MΩ resistor gives the line a DC path and stands in for the receiver's input resistance. The no-series variant is `lesson19_spi_noseries.cir`.

### 4.3 5 V-to-3.3 V clamp bench

```text
Vdrv 5 V ── Rs ── pin ── 10 pF ── GND
                    │
              Dclamp to 3.3 V
              Dgnd from GND
```

**Netlist (`../embedded_sim/lesson19_clamp_100r.cir`):**

```ngspice
* Lesson 19: 5 V driver into a 3.3 V input, 100 ohm series, clamp diodes
Vcc vcc 0 DC 3.3
Vdrv drv 0 PULSE(0 5 0 1n 1n 5u 10u)
Rs drv a 100
Vsense a pin 0
Cpin pin 0 10p
Dclamp pin vcc DCLAMP
Dgnd 0 pin DCLAMP
.model DCLAMP D(Is=1e-6 N=1.05 Rs=1 Cjo=2p)

.control
tran 0.5n 12u
setplot tran1
wrdata lesson19_clamp_100r.txt v(pin) v(drv) i(Vsense)
.endc
.end
```

![Schematic — Lesson 19: 5 V driver into a 3.3 V input, 100 ohm series, clamp diodes](../figures/lesson-19-5-v-driver-into-a-3-3-v-input-100-ohm-series-clamp.png)

![Waveform — Lesson 19: 5 V driver into a 3.3 V input, 100 ohm series, clamp diodes](../graphs/lesson19_clamp_100r.png)

The 0 V sense source measures the current into the pin. The clamp diodes are a teaching model; a real IC's ESD structure is more complex, with a silicon-controlled rectifier that can latch up if the injection current is too high. The 1 kΩ variant is `lesson19_clamp_1k.cir`.

### 4.4 Bidirectional I²C translator

```text
1.8 V side                 3.3 V side
  │                           │
  Rp1 2.2k                    Rp2 2.2k
  │                           │
  SDA1 ── source ── FET ── drain ── SDA2
                │
              gate to 3.3 V
```

The N-channel FET's gate is tied to the higher supply (3.3 V), the source to the lower side, and the drain to the higher side. When the lower side pulls low, the body diode conducts and the channel completes the pull-down. When the higher side pulls low, the FET's gate-source voltage turns it on. The low level is a few hundred millivolts; the pull-ups set the rise times. The FET's threshold and capacitance limit the speed; check the translator's data rate at the actual bus capacitance.

### 4.5 Protection and layout

```text
Connector ── series R ── TVS/ESD array ── trace ── IC
                 │              │
              (optional)      chassis/ground
```

- Put the TVS or ESD array at the connector, before the trace runs across the board.
- Keep the TVS's ground connection short and wide; the transient's return path is part of the clamp.
- Use a low-capacitance ESD array for high-speed buses; a high-capacitance TVS will distort the eye.
- Put the series resistor at the source for SPI damping; put it at the connector for protection. If both are needed, use two resistors or a resistor and a ferrite.
- Route the differential pair together, with a solid return plane underneath; do not split the return under the pair.
- For a ribbon cable, alternate signal and ground; for a shielded cable, bond the shield at both ends for high frequency, or at one end for low-frequency ground loops.
- Provide test points at the connector side and the IC side of the protection network, so a failure can be localized.

---

## 5. Analysis commands

```bash
ngspice -b lesson19_i2c_4k7.cir
ngspice -b lesson19_i2c_2k2.cir
ngspice -b lesson19_i2c_2k2_400p.cir
ngspice -b lesson19_spi_noseries.cir
ngspice -b lesson19_spi_33r.cir
ngspice -b lesson19_clamp_100r.cir
ngspice -b lesson19_clamp_1k.cir
```

Measure the I²C rise time:

```python
import numpy as np

def cross(t, v, th, rising=True, after=0.0):
    idx = np.where(t > after)[0]
    for k in idx[1:]:
        if rising and v[k-1] < th <= v[k]:
            return t[k]
        if not rising and v[k-1] > th >= v[k]:
            return t[k]

for fn in ("lesson19_i2c_4k7.txt", "lesson19_i2c_2k2.txt",
           "lesson19_i2c_2k2_400p.txt"):
    d = np.loadtxt(fn)
    t, v = d[:, 0], d[:, 1]
    t30 = cross(t, v, 0.3 * 3.3, True, 5.01e-6)
    t70 = cross(t, v, 0.7 * 3.3, True, 5.01e-6)
    print(fn, "rise", (t70 - t30) * 1e9, "ns")
```

Measure the SPI overshoot:

```python
import numpy as np
for fn in ("lesson19_spi_noseries.txt", "lesson19_spi_33r.txt"):
    d = np.loadtxt(fn)
    t, v = d[:, 0], d[:, 1]
    m = (t > 1.5e-9) & (t < 15e-9)
    print(fn, "max", v[m].max(), "min", v[m].min())
```

Measure the clamp current and pin voltage:

```python
import numpy as np
for fn in ("lesson19_clamp_100r.txt", "lesson19_clamp_1k.txt"):
    d = np.loadtxt(fn)
    t, v, i = d[:, 0], d[:, 1], d[:, 5]
    m = (t > 1e-6) & (t < 4e-6)
    print(fn, "pin", v[m].max(), "current", i[m].max())
```

> **Trap to avoid:** the I²C rise time is measured between 30% and 70%, not 10% and 90%. The 10–90% time is 2.197τ, about 2.6× longer than the 30–70% time. Comparing a 10–90% measurement with a 30–70% specification makes a passing bus look failing, or vice versa.

> **Trap to avoid:** the SPI overshoot is measured at the receiver, not at the driver. The driver's waveform can look clean while the far end rings. Probe at the receiver's pin with a short ground lead, or use a differential probe.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| I²C rise, 4.7 k/100 p | 398 ns | 398 ns | <0.1% | $0.8473RC$ |
| I²C rise, 2.2 k/100 p | 187 ns | 187 ns | <0.1% | $0.8473RC$ |
| I²C rise, 2.2 k/400 p | 745 ns | 745 ns | <0.1% | $0.8473RC$ |
| Pull-up min, 3.3 V/3 mA | 967 Ω | — | — | $(V_{DD}-V_{OL})/I_{OL}$ |
| Pull-up max, 400 p/Fast | 885 Ω | — | — | Conflict |
| SPI peak, no series | 5.5 V (first) | 6.093 V | — | Ringing and 10 pF |
| SPI peak, 33 Ω | 3.55 V | 3.591 V | 1.2% | Source match |
| SPI undershoot, no series | — | −2.787 V | — | Reflection |
| SPI undershoot, 33 Ω | — | −0.291 V | — | Damping |
| Clamp pin, 100 Ω | 3.57 V (est.) | 3.574 V | <0.1% | Diode drop |
| Clamp current, 100 Ω | 14.3 mA | 14.26 mA | 0.3% | $(5-3.574)/100$ |
| Clamp pin, 1 kΩ | 3.50 V (est.) | 3.500 V | <0.1% | Diode drop |
| Clamp current, 1 kΩ | 1.50 mA | 1.50 mA | <0.1% | $(5-3.500)/1k$ |
| Divider 1.8 k/3.3 k | 3.235 V | — | — | $5R_2/(R_1+R_2)$ |
| Divider source R | 1.16 kΩ | — | — | Parallel |
| UART error, 2% × 10 bits | 1.74 µs | — | — | 20% of a bit |
| HBM energy at 8 kV | 3.2 mJ | — | — | $\frac{1}{2}CV^2$ |

The I²C hand and simulation agree exactly because the model is a first-order RC. The SPI hand estimate is within 1% for the series case; the no-series case is dominated by ringing and the capacitive load, which the simple first-incident formula does not capture. The clamp currents agree because the diode model's forward drop is consistent with the hand estimate.

---

## 7. Numericals to solve

1. **I²C rise.** A 3.3 V bus has $R_p=2.2\,\text{k}\Omega$ and $C_b=200\,\text{pF}$. Calculate the 30–70% rise time. Does it meet Standard mode? Fast mode? What $R_p$ would meet Fast mode?

2. **I²C pull-up.** A 5 V bus uses $R_p=4.7\,\text{k}\Omega$. The driver's $V_{OL}=0.4\,\text{V}$ at 3 mA. Calculate the pull-up current when low and the power in the resistor. Is the pull-up within the minimum?

3. **Bus capacitance.** Four I²C devices have 60 pF each, the traces add 80 pF, and the connector adds 40 pF. What is $C_b$? With 2.2 kΩ, what is the rise time? Can the bus run at 400 kHz?

4. **SPI series.** A 3.3 V driver has $R_{out}=15\,\Omega$ and drives a 50 Ω line. Choose a series resistor for a source reflection coefficient below 0.1. What is the first overshoot at an open end?

5. **Level divider.** A 5 V signal must drive a 3.3 V input. Choose a divider with 1% resistors that gives 3.0–3.4 V and draws less than 1 mA. What is the Thevenin resistance, and what rise time does it give with 20 pF?

6. **Clamp current.** A 5 V driver feeds a 3.3 V pin through 220 Ω. The clamp diode drops 0.3 V. Calculate the clamp current and the resistor power. Is it safe for a ±5 mA injection limit?

7. **UART.** A 1 Mbaud link uses an internal RC oscillator with ±1.5% accuracy at both ends. The receiver samples at the middle of each bit. What is the accumulated error after 10 bits? Is the link reliable?

8. **ESD.** An 8 kV HBM pulse is applied to a connector with a 100 Ω series resistor and a TVS that clamps at 5 V. Estimate the peak current before the TVS and the energy in the resistor. Why is the TVS's ground connection important?

**Selected checks:**

- (1) $t_r=0.8473(2.2\,\text{k})(200\,\text{p})=373\,\text{ns}$; Standard passes, Fast fails. For 300 ns, $R_p\le300\,\text{ns}/(0.8473(200\,\text{p}))=1.77\,\text{k}\Omega$; 1.5 kΩ is a common choice, but check the driver's $I_{OL}$.
- (2) $I=5/4.7\,\text{k}=1.06\,\text{mA}$; $P=5^2/4.7\,\text{k}=5.32\,\text{mW}$; $R_{min}=(5-0.4)/3\,\text{mA}=1.53\,\text{k}\Omega$, so 4.7 kΩ is allowed.
- (3) $C_b=4(60)+80+40=360\,\text{pF}$; $t_r=0.8473(2.2\,\text{k})(360\,\text{p})=671\,\text{ns}$; Fast mode fails, Standard passes.
- (4) Let $R=R_s+15$. For $\Gamma_s=-0.1$: $(R-50)/(R+50)=-0.1$, so $R-50=-0.1R-5$, $1.1R=45$, $R=40.9\,\Omega$, and $R_s=25.9\,\Omega$. Use 27 Ω. The first overshoot at an open end is $3.3(2(50)/(50+40.9))=3.63\,\text{V}$.
- (5) Choose 1.8 k/3.3 k: $V=3.235\,\text{V}$, $I=0.98\,\text{mA}$, $R_{th}=1.16\,\text{k}\Omega$; with 20 pF, $t_r\approx2.2(1.16\,\text{k})(20\,\text{p})=51\,\text{ns}$.
- (6) $I=(5-3.3-0.3)/220=6.36\,\text{mA}$; $P=(5-3.6)^2/220=8.9\,\text{mW}$; still above a ±5 mA limit, so use 330 Ω or a translator.
- (7) 1.5% at each end is 3% total; over 10 bits, 30% of a bit—unreliable. Use a crystal or a single-ended clock recovery.
- (8) $I_{pk}\approx8000/1500=5.33\,\text{A}$ before the TVS; the 100 Ω resistor sees most of the voltage only after the TVS clamps; the energy is shared. The TVS's ground lead inductance raises the let-through voltage, so the ground connection must be short and wide.

---

## Errata and traps

- **The I²C pull-up is not “4.7 kΩ because the dev board used 4.7 kΩ.”** The value is set by the bus capacitance and the speed mode. At 400 pF and 400 kHz, no passive pull-up meets both the rise-time and the sink-current limits.
- **The rise time is 30–70%, not 10–90%.** The I²C specification uses 30–70%; a 10–90% measurement is 2.6× longer and will look like a failure.
- **The bus capacitance includes the cable, the connector, and the IC pins.** A 400 pF budget can be exhausted by a 2 m cable before the first IC is counted.
- **The pull-up's power is not negligible.** A 2.2 kΩ pull-up at 3.3 V draws 1.5 mA and dissipates 4.95 mW whenever the bus is low. Eight pull-ups on a small board add heat and load.
- **SPI is not “just a slow digital signal.”** A 0.5 ns edge on a 10 cm trace is a transmission-line problem. The series resistor belongs at the source.
- **The series resistor does not fix a bad return path.** It damps the reflection but not the ground bounce or the crosstalk. The return plane is part of the signal.
- **A 5 V driver into a 3.3 V pin is not safe just because the pin survives.** The clamp current can latch up the IC, pump the 3.3 V rail, and degrade the ESD structure over time. Check the injection-current limit, not just the absolute maximum.
- **The clamp diode's forward drop is current-dependent.** A 100 Ω series resistor gives 14 mA and 3.574 V; a 1 kΩ gives 1.5 mA and 3.500 V. The “3.6 V absolute maximum” is not a operating point.
- **A resistor divider is not a level translator.** It loads the driver, adds a source impedance, and is not bidirectional. It is acceptable for a slow enable signal, not for a high-speed bus.
- **A MOSFET I²C translator is not transparent.** It adds capacitance, a threshold drop, and a propagation delay. Check the data rate at the actual bus capacitance.
- **The ESD test is not the same as the bench.** IEC 61000-4-2 uses a 330 Ω/150 pF gun, not the 1.5 kΩ/100 pF HBM. The gun's rise time and peak current are much higher. Test with the actual standard and the actual enclosure.
- **The TVS's ground connection is part of the clamp.** A long ground lead adds inductance and raises the let-through voltage. Put the TVS at the connector and bond its ground to the chassis with a short, wide connection.
- **The simulation's switch and diodes are ideal.** A real driver has a nonlinear output resistance, a finite slew rate, and a package inductance. The bench shows the scaling, not the sign-off.

---

**Next:** Lesson 20 closes the block with bring-up, debug, and pre-compliance: current-limited startup, probe loading, fault injection, scope technique, and the EMC pre-scan that finds the problem before the test house does.
