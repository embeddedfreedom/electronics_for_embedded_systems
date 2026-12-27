# Embedded Lesson 20 — Bring-Up, Debug, and Pre-Compliance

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


**Reference:** the board's schematic, stackup, and assembly drawings; the MCU and regulator datasheets; IEC 61000-4-2 (ESD), IEC 61000-4-4 (EFT), IEC 61000-4-5 (surge); CISPR 32 / EN 55032 (emissions); the probe and current-probe manuals; the debug probe's connection guide.

**Why this lesson:** a board that works on the bench and a board that works in the field are separated by the bring-up. Bring-up is not “apply power and see if it boots.” It is a controlled experiment: current-limited power, measured rails, verified clocks, released resets, a debug connection, one interface at a time, and a pre-compliance scan before the test house. This lesson is the checklist and the physics behind it.

---

## 1. Concept

### 1.1 Bring-up is a controlled experiment

The first power-up can destroy the board in milliseconds. The bring-up plan must answer:

- What is the expected current, and what is the current limit?
- Which rail comes up first, and what happens if it is late?
- What is the first measurable sign of life?
- How will each interface be tested, and with what known-good partner?
- What is the failure mode, and how is it isolated?

A good bring-up is incremental. Apply power with a low current limit, verify the rails, verify the clock, verify the reset, connect the debugger, load a minimal firmware, toggle a GPIO, then test one peripheral at a time. Each step has a measurement and a pass criterion.

### 1.2 The bring-up sequence

**Step 0 — before power:**

- Inspect the board under a microscope for solder bridges, missing parts, wrong orientation, and tombstones.
- Check the power input for a short with a DMM. A rail-to-ground resistance below a few ohms is a fault, not a “low-power design.”
- Check the connector polarity and the cable pinout.
- Confirm the BOM and the assembly variant. A board built for the wrong variant can power the wrong rail.

**Step 1 — current-limited power:**

- Set the supply to the nominal input voltage and a current limit well below the expected operating current.
- Apply power and watch the current. If it jumps to the limit, power down immediately.
- Measure each rail at the test point, not at the connector. Check the ripple with a scope.
- Check the temperature of the regulators and the inductors with a thermal camera or a finger (carefully).

**Step 2 — clock:**

- Measure the crystal or oscillator at the buffered clock output, not at the crystal pin with a 10 pF probe.
- Check the frequency, the amplitude, and the startup time.
- If the MCU has an internal RC, check the trim and the actual frequency.

**Step 3 — reset:**

- Check that NRST is high after power-up and that the button pulls it low.
- Check the brownout behavior: dip the supply and confirm the reset asserts before the flash's minimum voltage.

**Step 4 — debug:**

- Connect the debug probe with the target powered and the probe's ground connected first.
- Read the ID code. If the probe cannot connect, check the debug pins, the reset, the clock, and the power sequencing.
- Halt the core and read a known register. Run and halt again.

**Step 5 — firmware:**

- Load a minimal program that toggles a GPIO at a known rate.
- Measure the GPIO with a scope. A 1 kHz toggle is a sign of life that does not depend on the UART, the USB, or the RTOS.
- Add one peripheral at a time: UART hello, I²C scan, SPI flash ID, ADC reading.

**Step 6 — load and thermal:**

- Increase the load in steps to the maximum. Watch the rails, the ripple, and the temperature.
- Check the worst-case load step and the recovery.
- Check the current limit and the short-circuit behavior.

**Step 7 — pre-compliance:**

- Run the board with the final cables and enclosure.
- Scan the conducted emissions with a LISN and the radiated emissions with a near-field probe or a TEM cell.
- Fix the source, not just the cable.

### 1.3 Current-limited startup

A power supply in constant-current (CC) mode is not a short; it is a current source. The output voltage rises as the load and the capacitor charge:

$I=C\frac{dV}{dt}+I_{load}(V).$

For a 100 µF capacitor and a 1 A limit, the ideal charge time to 4.5 V is

$t=\frac{CV}{I}=\frac{(100\,\mu\text{F})(4.5)}{1}=0.45\,\text{ms}.$

The load draws current as the voltage rises, so the actual time is longer. The bench gives 0.596 ms with a 10 Ω load.

An unlimited source can deliver a peak current set by the source's ESR and the capacitor's ESR:

$I_{pk}=\frac{V}{R_{src}+R_{esr}},$

For 5 V, 0.1 Ω source, and 0.05 Ω ESR:

$I_{pk}=\frac{5}{0.15}=33.3\,\text{A}.$

The bench gives 33.4 A. That current flows for a few microseconds, but it can weld connector contacts, blow a fuse, trip a breaker, or collapse a weak source. A battery can deliver hundreds of amps; a USB port may current-limit at 500 mA and never start the board.

The current limit must be above the steady-state current plus the transient, but low enough to protect the board. A common procedure is to set the limit to 1.5× the expected maximum, then reduce it after the rails are verified. A board that draws 150 mA should not be started with a 5 A limit.

### 1.4 Fault injection

A bring-up without fault injection is a happy-path test. The faults to inject:

- **Short each rail to ground** through a current-limited probe or a resistor. Does the regulator current-limit, or does the trace glow?
- **Remove the clock** or stop the oscillator. Does the MCU reset, or does it hang?
- **Hold reset low** and release it. Does the firmware start cleanly?
- **Brown out the rail** and recover. Does the BOR assert, and does the firmware log the reset cause?
- **Disconnect the load** during a load step. Does the output overshoot?
- **Short the I²C bus** or hold SDA low. Does the bus recover, or does the firmware hang?
- **Apply ESD** to the connectors. Does the board reset, latch up, or survive?
- **Reverse the input polarity** (on a protected input). Does the protection survive?

The fault injection is done with the same current-limited supply and the same test points as the normal bring-up. The goal is to find the failure before the customer does.

### 1.5 Scope and probe technique

A scope probe is a circuit, not a window. A 10× probe is typically 10 MΩ in parallel with 10 pF. At DC, it loads a high-impedance node; at high frequency, the capacitance dominates. The probe's ground lead is an inductor: a 10 cm clip lead is about 100 nH, which resonates with the probe's capacitance and the circuit's capacitance.

The probe's loading of a 100 kΩ source is the bench in this lesson:

| Frequency | Probe response |
|---:|---:|
| 100 Hz | −0.91 dB |
| 1 MHz | −16.10 dB |
| 10 MHz | −35.96 dB |

At 100 Hz, the 10 MΩ probe in parallel with a 1 MΩ load is a 0.909 MΩ load, which divides the 100 kΩ source by about 0.901—already a 10% error. At 1 MHz, the 10 pF probe's impedance is 15.9 kΩ, and the divider is dominated by the capacitance. At 10 MHz, the probe sees only 1.6 kΩ, and the signal is 36 dB down. A 10× probe is not a high-impedance probe at high frequency.

The fix is a FET probe, an active differential probe, or a buffer at the test point. For a low-impedance node, a 1× probe or a direct coax connection is better. For a high-side or floating measurement, a differential probe is mandatory; do not float the scope's ground.

The ground lead's inductance also matters:

$f_{ring}\approx\frac{1}{2\pi\sqrt{L_{lead}C_{probe}}}.$

For 100 nH and 10 pF:

$f_{ring}=\frac{1}{2\pi\sqrt{(100\,\text{nH})(10\,\text{pF})}}=159\,\text{MHz}.$

A 1 cm lead (about 10 nH) pushes the ring to 503 MHz. A long ground clip on a fast switching node creates a ringing waveform that is the probe, not the circuit.

### 1.6 Logic analyzers and protocol decoders

A logic analyzer is a bank of comparators with a threshold and a sampling clock. It shows the digital state, not the analog edge. Check the physical layer with a scope first: the levels, the rise time, the overshoot, and the ringing. Then use the analyzer for the protocol.

The analyzer's input capacitance (5–20 pF) loads the bus, especially I²C. The analyzer's threshold may be 1.5 V or 0.5 V; a 1.8 V bus needs a 0.9 V threshold, not a 3.3 V TTL threshold. The sample rate should be at least 5–10× the clock; for a 10 MHz SPI, 100 MS/s or more.

The protocol decoder is only as good as the physical layer. A decoder that shows “NACK” may be seeing a rise time that never reaches $V_{IH}$, not a protocol bug.

### 1.7 Current probes and thermal cameras

A current probe measures the magnetic field around a wire. It has a bandwidth, a DC offset, and a degauss procedure. A clamp-on probe with a 10 MHz bandwidth is fine for a switching current; a 100 MHz probe is needed for a fast edge. The probe's position and the wire's loop area affect the reading.

A thermal camera measures infrared radiation. The emissivity of the surface matters: black plastic is about 0.95, shiny metal is 0.1–0.3, and a PCB's solder mask is about 0.9. A shiny heatsink will look cooler than it is; put a piece of tape on it. The camera's spot size must be smaller than the part; a wide-angle lens averages the part and the air.

A finger is a surprisingly good thermal probe for “is it hot?” but not for a number. A thermocouple or a thermal camera is better for a record.

### 1.8 EMC pre-compliance

EMC pre-compliance is a measurement of the board's emissions and immunity before the formal test. It is not a substitute for the accredited test, but it finds the obvious problems early.

**Conducted emissions:** a line-impedance stabilization network (LISN) on the power leads, a spectrum analyzer, and a quasi-peak/average detector. The range is 150 kHz to 30 MHz. The LISN presents a defined 50 Ω impedance and isolates the board from the mains. The board's input filter, the switching frequency, and the cable's resonance set the spectrum.

**Radiated emissions:** an antenna in a semi-anechoic chamber, or a near-field probe/TEM cell for a pre-scan. The range is 30 MHz to 1 GHz (or higher for some standards). The near-field probe is not calibrated; it finds the source, not the absolute level. The cables and the enclosure are part of the antenna.

**Immunity:** ESD (IEC 61000-4-2), EFT (IEC 61000-4-4), surge (IEC 61000-4-5), radiated RF (IEC 61000-4-3), and conducted RF (IEC 61000-4-6). The board must survive the transient without reset, latch-up, or data loss.

A pre-compliance scan should be done with the final cables, the final enclosure, and the final firmware. A bare board on a bench is not representative. The margin should be at least 6 dB below the limit, because the formal test's setup and the production unit will differ.

### 1.9 Debugging method

The scientific method applies:

1. **Observe:** measure the symptom, not the story. “The board resets” is not an observation; “NRST drops to 0.4 V for 2 µs when the relay closes” is.
2. **Hypothesize:** propose a mechanism that explains the observation.
3. **Predict:** what else should be true if the hypothesis is correct?
4. **Test:** change one variable and measure.
5. **Conclude:** accept or reject the hypothesis, and record it.

Half-split the problem: divide the circuit into two halves, test each, and recurse. Compare a known-good board with the failing board. Inject a known signal and follow it. Check the power first, then the clock, then the reset, then the firmware, then the interface.

Do not change two things at once. Do not trust a single measurement. Do not assume the firmware is running just because the debugger is connected. Do not assume the probe is telling the truth.

---

## 2. Hand derivation

### 2.1 Inrush and current limit

For a capacitor $C$ charged from $V$ through a source resistance $R_s$ and an ESR $R_{esr}$:

$I_{pk}=\frac{V}{R_s+R_{esr}},$

and the charge time to $V_f$ with a current limit $I_{lim}$ is approximately

$t\approx\frac{CV_f}{I_{lim}-I_{load,avg}}.$

For $C=100\,\mu\text{F}$, $V=5\,\text{V}$, $R_s=0.1\,\Omega$, $R_{esr}=0.05\,\Omega$:

$I_{pk}=33.3\,\text{A}.$

With a 1 A limit and a 10 Ω load, the average load current during the ramp is about $V_f/(2R_{load})=4.5/20=0.225\,\text{A}$:

$t\approx\frac{(100\,\mu\text{F})(4.5)}{1-0.225}=0.581\,\text{ms}.$

The bench gives 0.596 ms. The difference is the load's nonlinearity and the supply's transition out of CC mode.

### 2.2 Short-circuit current

A CMOS output can be modeled as a voltage source with an output resistance:

$I_{short}=\frac{V_{DD}}{R_{out}+R_{trace}+R_{short}}.$

For 3.3 V and $R_{out}=25\,\Omega$:

$I=132\,\text{mA}.$

With a 100 Ω series resistor:

$I=\frac{3.3}{125}=26.4\,\text{mA}.$

The bench gives 131.9 mA and 26.4 mA. The 100 Ω resistor reduces the current by 5× but still exceeds a typical ±20 mA absolute maximum. A 220 Ω resistor gives 13.5 mA, which is safer but slower. For an external connector, a current-limited switch or a polyfuse is better than a resistor.

The resistor's power during the short is

$P=I^2R=(0.0264)^2(100)=69.7\,\text{mW}.$

A 0603 resistor is rated 100 mW; it survives, but it is hot. The 25 Ω output resistance dissipates 17.4 mW inside the IC, which may be concentrated in a small driver.

### 2.3 Probe loading

A 10× probe is $R_p=10\,\text{M}\Omega$ in parallel with $C_p=10\,\text{pF}$. The source is $R_s=100\,\text{k}\Omega$ with a 1 MΩ load. At DC, the probe and load are in parallel:

$R_{eq}=10\,\text{M}\parallel1\,\text{M}=0.909\,\text{M}\Omega.$

The divider is

$\frac{R_{eq}}{R_s+R_{eq}}=\frac{0.909}{0.100+0.909}=0.901,$

or −0.91 dB. At 1 MHz, the probe's capacitance is

$|Z_C|=\frac{1}{2\pi(1\,\text{MHz})(10\,\text{pF})}=15.9\,\text{k}\Omega,$

which is much smaller than 0.909 MΩ. The parallel impedance is about 15.6 kΩ, and the divider is

$\frac{15.6}{100+15.6}=0.135,$

or −17.4 dB. The bench gives −16.1 dB because the exact network includes the probe's 10 MΩ and the load's 1 MΩ in a frequency-dependent divider. At 10 MHz, the capacitance is 1.59 kΩ and the divider is about −36.2 dB; the bench gives −35.96 dB.

The probe's −3 dB frequency for this source is approximately

$f_{-3\,\text{dB}}=\frac{1}{2\pi R_sC_p}=\frac{1}{2\pi(100\,\text{k})(10\,\text{pF})}=159\,\text{kHz}.$

Above 159 kHz, the probe's capacitance dominates. A 10× probe is a high-impedance probe only below its RC corner.

### 2.4 Scope ground lead

The ground clip's inductance and the probe's capacitance form a series resonant circuit:

$f_{ring}=\frac{1}{2\pi\sqrt{L_{lead}C_{probe}}}.$

For 100 nH and 10 pF:

$f_{ring}=159\,\text{MHz}.$

The ringing is not the circuit's; it is the probe's. The fix is a short ground spring, a coaxial connection, or a differential probe. A 10 cm ground clip on a 10 MHz SPI clock will show ringing at 159 MHz that does not exist on the board.

### 2.5 Input filter

A second-order LC input filter has

$f_0=\frac{1}{2\pi\sqrt{L_fC_f}},$

$Z_0=\sqrt{\frac{L_f}{C_f}},$

and a damping factor

$\zeta=\frac{R_{esr}}{2Z_0}$

for a simple series ESR. For $L_f=2.2\,\mu\text{H}$ and $C_f=22\,\mu\text{F}$:

$f_0=\frac{1}{2\pi\sqrt{(2.2\,\mu)(22\,\mu)}}=22.9\,\text{kHz},$

$Z_0=\sqrt{\frac{2.2\,\mu}{22\,\mu}}=0.316\,\Omega.$

With $R_{esr}=0.2\,\Omega$:

$\zeta=\frac{0.2}{2(0.316)}=0.316.$

That is underdamped ($\zeta<0.707$). The filter's output impedance peaks at about $Z_0/(2\zeta)=0.5\,\Omega$ at resonance. The converter's negative input impedance can interact with the filter and cause oscillation; the damping network and the converter's loop must be checked together.

The filter's attenuation at the switching frequency is approximately

$\left|\frac{V_{out}}{V_{in}}\right|\approx\left(\frac{f_0}{f}\right)^2$

for $f\gg f_0$. At 500 kHz:

$\left(\frac{22.9}{500}\right)^2=0.0021,$

or −53.5 dB. The bench's measured attenuation is about 31 dB because the source and load impedances, the capacitor's ESR, and the converter's current waveform limit the ideal second-order slope. The filter is still a large improvement: the 500 kHz current component falls from 0.85 A to 23.8 mA.

### 2.6 Pre-compliance margin

The formal limits are in dBµV or dBµV/m. A design margin of 6 dB means the measured level is half the limit in voltage. For a 60 dBµV limit, the design target is 54 dBµV. The margin covers the production spread, the cable routing, the enclosure, and the test setup.

For a 500 kHz switching converter, the fundamental and its harmonics are the first concern. The input filter must attenuate the fundamental below the limit; the higher harmonics are usually lower but can be boosted by the filter's resonance or the cable's resonance. The near-field probe finds the source; the LISN measures the conducted result.

---

## 3. Worked numerical example

### 3.1 Startup: ideal source versus current limit

`lesson20_startup_ideal.cir` charges a 100 µF capacitor through 0.1 Ω and 0.05 Ω ESR from a 5 V source. `lesson20_startup_cc.cir` uses a 1 A current-limited source.

| Quantity | Ideal | 1 A limit |
|---|---:|---:|
| Peak source current | 33.4 A | 1.00 A |
| Time to 4.5 V | 0.030 ms | 0.596 ms |
| Final output | 4.95 V | 4.95 V |
| Source stress | 167 W peak | 5 W peak |

The ideal peak is 33.4 A because the capacitor is a short at $t=0$ and the only limit is the 0.15 Ω source and ESR. The current-limited supply takes 20× longer to reach 4.5 V, but the peak current is 33× lower. The board's regulator and connector see a much gentler startup.

The lesson is not “always use a 1 A limit.” A board that draws 1.5 A in normal operation will never start with a 1 A limit. Set the limit above the maximum load plus the capacitor charge current, and use a hot-swap controller or an RC/inductor if the source can deliver a destructive peak.

### 3.2 Short-circuit current

`lesson20_short.cir` and `lesson20_short_100r.cir` short a 3.3 V CMOS output with 25 Ω output resistance.

| Case | Short current | Pin voltage | Resistor power |
|---|---:|---:|---:|
| No series resistor | 131.9 mA | ≈0 V | — |
| 100 Ω series | 26.4 mA | ≈0 V | 69.7 mW |

A typical MCU pin's absolute maximum is ±20 mA; both cases exceed it, but the 100 Ω case is close and the resistor limits the fault energy. A 220 Ω resistor would give 13.5 mA. For an external connector, a current-limited load switch or a polyfuse is the robust solution.

The short is not a normal load. The pin's ESD diode may conduct if the short is to a voltage above VDD or below ground; a short to ground sinks current from the output PMOS. The IC's absolute maximum is a survival limit, not an operating point.

### 3.3 Probe loading

`lesson20_probe_loading.cir` drives a 100 kΩ source into a 10 MΩ/10 pF probe with a 1 MΩ load.

| Frequency | Response | What dominates |
|---:|---:|---|
| 100 Hz | −0.91 dB | 10 MΩ ∥ 1 MΩ |
| 1 MHz | −16.10 dB | 10 pF |
| 10 MHz | −35.96 dB | 10 pF |

At 100 Hz, the probe's 10 MΩ is in parallel with the 1 MΩ load, so the source sees 0.909 MΩ and loses 9.9% of its voltage. At 1 MHz, the 10 pF is 15.9 kΩ, and the probe is no longer high impedance. A 10× probe on a 100 kΩ sensor node is a 16 dB error at 1 MHz; on a 1 MΩ node, it is much worse.

The fix is a FET probe, an active probe, or a buffer. A 1× probe is worse: its capacitance is often 50–100 pF, and its input resistance is 1 MΩ. A 10× probe is better, but not at high frequency.

### 3.4 Input filter and conducted emissions

`lesson20_emi_nofilter.cir` and `lesson20_emi_filter.cir` run the same 24 V → 5 V, 2 A buck with and without a 2.2 µH/22 µF input filter.

| Quantity | No filter | With filter | Reduction |
|---|---:|---:|---:|
| Input current, DC | 0.449 A | 0.443 A | — |
| Input current, AC rms | 1.14 A | 18.2 mA | 36 dB |
| 500 kHz component | 0.85 A | 23.8 mA | 31 dB |

The filter reduces the 500 kHz component by about 31 dB, from 0.85 A to 23.8 mA. The ideal second-order slope predicts 53 dB, but the source impedance, the capacitor ESR, and the converter's current waveform limit the real attenuation. The filter's cutoff is 22.9 kHz, and its characteristic impedance is 0.316 Ω; the 22 µF capacitor's ESR gives a damping factor of 0.316, which is underdamped.

The filter is not a substitute for layout. The switching loop's magnetic field still radiates, and the input cable can still act as an antenna. The filter reduces the conducted current; the loop area and the shielding reduce the radiated field.

### 3.5 A bring-up measurement table

| Step | Measurement | Pass criterion | If it fails |
|---|---|---|---|
| Unpowered | Rail-to-ground resistance | >10 Ω | Find the short |
| Power | Input current at 5 V | < expected max | Power down, check polarity |
| Rail | 3.3 V, 1.8 V | ±5% | Check regulator, load |
| Ripple | 3.3 V rail | <50 mV | Check capacitors, layout |
| Clock | 8 MHz at buffered output | ±100 ppm, >1 Vpp | Check crystal, load caps |
| Reset | NRST after power-up | >0.7 VDD | Check RC, supervisor |
| Debug | ID code | Correct | Check SWD/JTAG, power |
| Firmware | GPIO toggle | 1 kHz | Check clock, vector table |
| I²C | Bus scan | All addresses | Check pull-ups, bus cap |
| SPI | Flash ID | Correct | Check CS, clock, mode |
| Load | Rail at max load | ±5% | Check regulator, thermal |
| Thermal | Hottest part | <80 °C rise | Check loss, airflow |

The table is a template; the actual values come from the schematic and the datasheets. The important part is that every step has a measurement and a pass criterion, not a feeling.

---

## 4. Circuit

### 4.1 Startup benches

```text
Ideal:   5 V ── 0.1 Ω ──┬── 100 µF ── 0.05 Ω ── GND
                         │
                        10 Ω load

Limited: 5 V ── 1 A source ──┬── 100 µF ── 0.05 Ω ── GND
                              │
                             10 Ω load
```

**Netlist (`../embedded_sim/lesson20_startup_ideal.cir`):**

```ngspice
* Lesson 20: ideal 5 V source charging 100 uF, no current limit
V5 5v 0 DC 5
Rsrc 5v out 0.1
Cout out nc 100u ic=0
Resr nc 0 0.05
Rload out 0 10

.control
tran 1u 2m uic
setplot tran1
wrdata lesson20_startup_ideal.txt v(out) i(V5)
.endc
.end
```

![Schematic — Lesson 20: ideal 5 V source charging 100 uF, no current limit](../figures/lesson-20-ideal-5-v-source-charging-100-uf-no-current-limit.png)

![Waveform — Lesson 20: ideal 5 V source charging 100 uF, no current limit](../graphs/lesson20_startup_ideal.png)

**Netlist (`../embedded_sim/lesson20_startup_cc.cir`):**

```ngspice
* Lesson 20: 5 V / 1 A current-limited bench supply charging 100 uF
Vsen 0 n 0
B1 n out I = min(1, max(0, (5-v(out))*10))
Cout out nc 100u ic=0
Resr nc 0 0.05
Rload out 0 10

.control
tran 1u 2m uic
setplot tran1
wrdata lesson20_startup_cc.txt v(out) i(Vsen)
.endc
.end
```

![Schematic — Lesson 20: 5 V / 1 A current-limited bench supply charging 100 uF](../figures/lesson-20-5-v-1-a-current-limited-bench-supply-charging-100-.png)

![Waveform — Lesson 20: 5 V / 1 A current-limited bench supply charging 100 uF](../graphs/lesson20_startup_cc.png)

The behavioral source `B1` is a 1 A current limit with a 10 A/V transition into voltage regulation at 5 V. The 0 V sense source `Vsen` measures the current without breaking the circuit. The 10 Ω load draws 0.5 A at 5 V, so the supply leaves CC mode near the end of the ramp.

### 4.2 Short-circuit benches

```text
3.3 V ── Rout 25 Ω ──┬── pin ── 100 Ω (optional) ── short ── GND
                      │
                    1 MΩ leak
```

**Netlist (`../embedded_sim/lesson20_short.cir`):**

```ngspice
* Lesson 20: 3.3 V CMOS output shorted to ground, no series protection
Vcc vcc 0 DC 3.3
Rout vcc out 25
Sshort out n fault 0 SW
Vsns n 0 DC 0
.model SW SW(Ron=0.01 Roff=1e9 Vt=1.5 Vh=0.2)
Vfault fault 0 PULSE(0 3.3 0.5m 1n 1n 1m 2m)
Rleak out 0 1Meg

.control
tran 10n 2m
setplot tran1
wrdata lesson20_short.txt v(out) i(Vsns) v(fault)
.endc
.end
```

![Schematic — Lesson 20: 3.3 V CMOS output shorted to ground, no series protection](../figures/lesson-20-3-3-v-cmos-output-shorted-to-ground-no-series-prot.png)

![Waveform — Lesson 20: 3.3 V CMOS output shorted to ground, no series protection](../graphs/lesson20_short.png)

The switch closes at 0.5 ms for 1 ms. The 0 V sense source measures the short current. The 100 Ω variant is `lesson20_short_100r.cir`.

### 4.3 Probe-loading bench

```text
Vin ── Rsrc 100k ── tip ──┬── Cprobe 10p ── GND
                           ├── Rprobe 10M ── GND
                           └── Rload 1M ── GND
```

**Netlist (`../embedded_sim/lesson20_probe_loading.cir`):**

```ngspice
* Lesson 20: 10:1 probe loading a 100k source, 10 pF tip capacitance
Vin in 0 DC 0 AC 1
Rsrc in tip 100k
Cprobe tip 0 10p
Rprobe tip 0 10Meg
Rload tip 0 1Meg

.control
ac dec 50 10 10Meg
setplot ac1
wrdata lesson20_probe_loading.txt vdb(tip) vp(tip)
.endc
.end
```

![Schematic — Lesson 20: 10:1 probe loading a 100k source, 10 pF tip capacitance](../figures/lesson-20-10-1-probe-loading-a-100k-source-10-pf-tip-capacit.png)

![Waveform — Lesson 20: 10:1 probe loading a 100k source, 10 pF tip capacitance](../graphs/lesson20_probe_loading.png)

The 1 MΩ load is a stand-in for the circuit's own load. Without it, the DC divider would be 10 MΩ/(10 MΩ+100 kΩ)=0.990, or −0.086 dB. The 1 MΩ load makes the DC error 0.91 dB—still small, but the capacitance dominates at high frequency.

### 4.4 Input-filter benches

```text
No filter: 24 V ── buck ── 5 V / 2 A
Filter:    24 V ── Lf 2.2 µH ──┬── Cf 22 µF + 0.2 Ω ── GND
                                └── buck ── 5 V / 2 A
```

**Netlist (`../embedded_sim/lesson20_emi_filter.cir`):**

```ngspice
* Lesson 20: same buck with a 2.2 uH / 22 uF input pi filter
.param D=0.22 T=2u
Vin vsrc 0 DC 24
Lf vsrc vin 2.2u
Cf vin nc1 22u
Resr1 nc1 0 0.2
Vpwm gate 0 PULSE(0 10 0 1n 1n {D*T} {T})
S1 vin sw gate 0 SWB
.model SWB SW(Ron=0.01 Roff=1e6 Vt=5 Vh=1)
D1 0 sw DFW
.model DFW D(Is=1e-8 N=0.5 Rs=0.01 Cjo=100p)
L1 sw out 10u ic=2
Cout out nc2 47u ic=5
Resr2 nc2 0 0.02
Rload out 0 2.5

.control
tran 10n 2m
setplot tran1
wrdata lesson20_emi_filter.txt i(Lf) v(out) v(vin)
.endc
.end
```

![Schematic — Lesson 20: same buck with a 2.2 uH / 22 uF input pi filter](../figures/lesson-20-same-buck-with-a-2-2-uh-22-uf-input-pi-filter.png)

![Waveform — Lesson 20: same buck with a 2.2 uH / 22 uF input pi filter](../graphs/lesson20_emi_filter.png)

The no-filter variant is `lesson20_emi_nofilter.cir`. The filter's inductor carries the DC input current plus the ripple; it must not saturate. The 22 µF capacitor's ESR is deliberately 0.2 Ω to show damping; a low-ESR ceramic would be more underdamped and may need an RC damper.

### 4.5 Bring-up test points

```text
Input ── fuse ── TVS ──┬── 5 V ── LDO/buck ── 3.3 V ── MCU
                       │                        │
                     bulk cap                 test points
                       │                        │
                      GND ── chassis ── earth   GND

Test points: VIN, 5 V, 3.3 V, VDDA, VREF, NRST, SWDIO, SWCLK,
             BOOT0, clock output, UART TX/RX, I²C SDA/SCL
```

- Put a test point on every rail and every critical signal. A test point is a component with a footprint; do not rely on a via or a component lead.
- Put a ground pin next to each test point, so the probe's ground lead can be short.
- Label the test points on the silkscreen and in the schematic. A test point without a label is a mystery via.
- Provide a current-measurement jumper or a 0 Ω resistor in each rail, so the current can be measured without cutting a trace.
- Provide a way to isolate the MCU's power from the I/O power, so a fault on one domain does not destroy the other.

---

## 5. Analysis commands

```bash
ngspice -b lesson20_startup_ideal.cir
ngspice -b lesson20_startup_cc.cir
ngspice -b lesson20_short.cir
ngspice -b lesson20_short_100r.cir
ngspice -b lesson20_probe_loading.cir
ngspice -b lesson20_emi_nofilter.cir
ngspice -b lesson20_emi_filter.cir
```

Measure the startup:

```python
import numpy as np
for fn in ("lesson20_startup_ideal.txt", "lesson20_startup_cc.txt"):
    d = np.loadtxt(fn)
    t, v, i = d[:, 0], d[:, 1], d[:, 3]
    print(fn, "peak current", abs(i).max(),
          "time to 4.5 V", t[np.argmin(abs(v - 4.5))])
```

Measure the short current:

```python
import numpy as np
for fn in ("lesson20_short.txt", "lesson20_short_100r.txt"):
    d = np.loadtxt(fn)
    t, v, i = d[:, 0], d[:, 1], d[:, 3]
    m = (t > 0.6e-3) & (t < 1.4e-3)
    print(fn, "short current", i[m].mean(), "pin", v[m].mean())
```

Measure the probe response:

```python
import numpy as np
d = np.loadtxt("lesson20_probe_loading.txt")
f, db = d[:, 0], d[:, 1]
for target in (100, 1e3, 1e4, 1e6, 1e7):
    j = np.argmin(abs(f - target))
    print(target, db[j])
```

Measure the input filter:

```python
import numpy as np
for fn in ("lesson20_emi_nofilter.txt", "lesson20_emi_filter.txt"):
    d = np.loadtxt(fn)
    t, i = d[:, 0], d[:, 1]
    m = (t >= 1.990e-3) & (t <= 1.992e-3)
    tt, ii = t[m], i[m]
    mean = np.trapz(ii, tt) / (tt[-1] - tt[0])
    tu = np.linspace(tt[0], tt[-1], 2001)
    iu = np.interp(tu, tt, ii) - mean
    rms = np.sqrt(np.mean(iu**2))
    A = np.column_stack([np.ones_like(tu),
                         np.sin(2*np.pi*500e3*tu),
                         np.cos(2*np.pi*500e3*tu)])
    coef, *_ = np.linalg.lstsq(A, iu, rcond=None)
    amp = np.hypot(coef[1], coef[2])
    print(fn, "DC", mean, "AC rms", rms, "500 kHz", amp)
```

> **Trap to avoid:** the mean of a non-uniformly sampled ngspice waveform is not the time average. Use `np.trapz` or resample to a uniform grid. The switching spikes have many sample points and bias a simple `mean()`.

> **Trap to avoid:** a current-limited supply in CC mode is not a short. The rail may rise slowly, the MCU may brown out and reset, and the current reading may look like a fault. Check the supply's voltage and current displays together.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Ideal peak inrush | 33.3 A | 33.4 A | 0.3% | $V/(R_s+R_{esr})$ |
| Ideal time to 4.5 V | 0.030 ms | 0.030 ms | <1% | RC/charge |
| CC time to 4.5 V | 0.581 ms | 0.596 ms | 2.6% | Load nonlinearity |
| Short current, no R | 132 mA | 131.9 mA | 0.1% | $3.3/25$ |
| Short current, 100 Ω | 26.4 mA | 26.4 mA | <0.1% | $3.3/125$ |
| 100 Ω short power | 69.7 mW | — | — | $I^2R$ |
| Probe at 100 Hz | −0.91 dB | −0.91 dB | <0.1% | $0.909\,\text{M}/(0.100+0.909)$ |
| Probe at 1 MHz | −17.4 dB | −16.10 dB | — | Exact network |
| Probe at 10 MHz | −36.2 dB | −35.96 dB | 0.2 dB | Capacitance |
| Probe −3 dB corner | 159 kHz | — | — | $1/(2\pi R_sC_p)$ |
| Scope ring, 100 nH/10 pF | 159 MHz | — | — | $1/(2\pi\sqrt{LC})$ |
| Filter $f_0$ | 22.9 kHz | — | — | $1/(2\pi\sqrt{LC})$ |
| Filter $Z_0$ | 0.316 Ω | — | — | $\sqrt{L/C}$ |
| Filter damping $\zeta$ | 0.316 | — | — | $R_{esr}/(2Z_0)$ |
| 500 kHz reduction | 53.5 dB ideal | 31 dB | — | Parasitics, source/load |
| AC rms reduction | — | 36 dB | — | 1.14 A → 18.2 mA |

The startup hand estimate is within 3% of the simulation. The probe's 1 MHz estimate is 1.3 dB off because the exact divider includes the 10 MΩ and 1 MΩ resistors in parallel with the capacitor; the simple estimate assumes the capacitor dominates. The filter's ideal attenuation is much higher than the measured 31 dB because the ideal second-order filter assumes a zero source impedance and a purely resistive load; the real converter and the capacitor ESR limit the slope.

---

## 7. Numericals to solve

1. **Inrush.** A 5 V source with 0.2 Ω source resistance charges a 470 µF capacitor with 0.05 Ω ESR. Calculate the peak current and the time to 4.5 V with no current limit. What current limit would stretch the charge time to 10 ms?

2. **Current limit.** A board draws 250 mA at 5 V and has a 220 µF bulk capacitor. The supply is set to a 500 mA limit. Estimate the startup time to 4.5 V. Will the board start if the regulator needs 4.5 V minimum and the load draws 250 mA at 4.5 V?

3. **Short circuit.** A 3.3 V output with 40 Ω output resistance is shorted to ground. Calculate the current. What series resistor limits it to 15 mA? What power does the resistor dissipate?

4. **Probe loading.** A 10× probe (10 MΩ, 12 pF) is used on a 47 kΩ source with a 1 MΩ load. Calculate the DC error in dB and the −3 dB frequency. What is the error at 1 MHz?

5. **Scope ground.** A probe's ground clip is 8 cm long, about 80 nH, and the probe capacitance is 12 pF. Calculate the ringing frequency. What ground lead length would move it above 500 MHz?

6. **Input filter.** A buck runs at 400 kHz and draws 1.5 A from 24 V. Design a two-stage LC filter with a cutoff below 40 kHz and a characteristic impedance below 1 Ω. What are the inductor and capacitor values? What is the ideal attenuation at 400 kHz?

7. **Filter damping.** The filter in (6) uses a capacitor with 50 mΩ ESR. Calculate the damping factor. Is it underdamped? What series RC damper would give $\zeta=0.7$?

8. **Pre-compliance.** A board's 500 kHz conducted emission is 72 dBµV before filtering. The Class B limit is 60 dBµV quasi-peak. How much attenuation is needed for a 6 dB margin? What filter attenuation does the lesson's bench provide?

**Selected checks:**

- (1) $I_{pk}=5/0.25=20\,\text{A}$; the RC charge time to 4.5 V is not simply $RC$ because the load is absent; with no load, $t=-RC\ln(1-4.5/5)=0.25(470\,\mu)\ln(10)=0.271\,\text{ms}$. For a 10 ms charge to 4.5 V, $I\approx CV/t=(470\,\mu)(4.5)/0.010=0.212\,\text{A}$.
- (2) The average load current during the ramp is about 0.125 A; the net charging current is 0.375 A; $t\approx(220\,\mu)(4.5)/0.375=2.64\,\text{ms}$. The board starts if the regulator's minimum is below 4.5 V and the load does not pull the supply out of regulation; check the load's current at 4.5 V.
- (3) $I=3.3/40=82.5\,\text{mA}$; for 15 mA, $R=3.3/0.015-40=180\,\Omega$; $P=(0.015)^2(180)=40.5\,\text{mW}$.
- (4) $R_{eq}=10\,\text{M}\parallel1\,\text{M}=0.909\,\text{M}$; divider $=0.909/(0.047+0.909)=0.951$, or −0.44 dB. The −3 dB corner is $1/(2\pi(47\,\text{k})(12\,\text{p}))=282\,\text{kHz}$. At 1 MHz, the 12 pF is 13.3 kΩ, and the error is about −13 dB.
- (5) $f=1/(2\pi\sqrt{(80\,\text{nH})(12\,\text{pF})})=162\,\text{MHz}$. For 500 MHz, $L=1/((2\pi f)^2C)=1/((2\pi(500\,\text{M}))^2(12\,\text{p}))=8.4\,\text{nH}$, about 8 mm.
- (6) Choose $f_0=30\,\text{kHz}$ and $Z_0=0.5\,\Omega$: $L=Z_0/(2\pi f_0)=2.65\,\mu\text{H}$, $C=1/(2\pi f_0Z_0)=10.6\,\mu\text{F}$. The ideal attenuation at 400 kHz is $(30/400)^2=0.0056$, or −45 dB.
- (7) $\zeta=0.05/(2(0.5))=0.05$, very underdamped. For $\zeta=0.7$, the damper resistance is $R_d=2\zeta Z_0=0.7\,\Omega$; use a 10 µF capacitor in series with 0.7 Ω across the filter capacitor, and check the damper's power.
- (8) The raw level is 72 dBµV; the target is 54 dBµV; the required attenuation is 18 dB. The lesson's filter provides about 31 dB at 500 kHz, so it meets the target with 13 dB margin—if the filter is correctly damped and the layout is clean.

---

## Errata and traps

- **The first power-up is not a test of the firmware.** It is a test of the power, the clock, the reset, and the debug path. Verify those before loading code.
- **A current-limited supply in CC mode is not a short.** The rail may rise slowly, the MCU may brown out, and the current reading may look like a fault. Watch the voltage and current together.
- **The ideal inrush peak is not the bench supply's peak.** A battery or a large bulk capacitor can deliver hundreds of amps; a USB port may current-limit at 500 mA. The source and the ESR set the peak.
- **A DMM's DC reading hides the ripple.** A 3.3 V rail that reads 3.30 V can have 200 mV of ripple and reset the MCU. Use a scope with a short ground lead.
- **The scope probe's ground lead is an inductor.** A 10 cm clip lead rings at about 159 MHz with 10 pF. The ringing is the probe, not the circuit. Use a spring tip or a differential probe.
- **A 10× probe is not high impedance at high frequency.** At 1 MHz, 10 pF is 15.9 kΩ; at 10 MHz, 1.59 kΩ. A 100 kΩ source is loaded by 16 dB at 1 MHz.
- **A logic analyzer's threshold is not the same as the MCU's.** A 1.8 V bus needs a 0.9 V threshold; a 3.3 V analyzer may read every bit as high. Check the analyzer's input capacitance and threshold.
- **A near-field probe is not calibrated.** It finds the source, not the compliance level. Use a LISN or a TEM cell for a quantitative pre-scan.
- **The input filter can resonate with the converter's negative input impedance.** A filter that is stable at full load can oscillate at light load. Check the damping at the worst-case load and input voltage.
- **The filter's ideal attenuation is not the measured attenuation.** The source impedance, the capacitor ESR, the inductor's self-capacitance, and the layout parasitics limit the slope. Measure at the switching frequency and the harmonics.
- **The formal EMC test is not the pre-scan.** The pre-scan uses the final cables and enclosure, but the formal test has a different setup, a different detector, and a different limit. Keep 6 dB of margin.
- **ESD, EFT, and surge are not the same test.** ESD is a short, high-current pulse; EFT is a burst of fast transients; surge is a slower, high-energy pulse. Each needs a different protection strategy.
- **The thermal camera's emissivity matters.** Shiny metal looks cool; black plastic and solder mask look hot. Put tape on the part and measure again.
- **A hot part is not always a failing part.** A linear regulator at 80 °C may be within its rating; an inductor at 100 °C may be saturating. Check the datasheet's temperature limits and the actual loss.
- **The board's ground is not the bench's ground.** A scope's ground clip can create a ground loop, inject current into the board, and change the behavior. Use a differential probe or an isolation transformer, and connect the ground at one point.
- **The debugger can hide the bug.** Connecting the debugger may halt the core, change the power state, or disable the low-power mode. Test with and without the probe.
- **A firmware “fix” that works on one board may be masking an analog problem.** Check the timing, the levels, and the temperature before changing the code.

---

**Next:** Lesson 21 begins Block 3 with isolation: why ground loops and common-mode voltages require a barrier, how digital isolators and isolated amplifiers work, and how creepage, clearance, and common-mode transient immunity are specified.
