# Embedded Reference Track — Lessons 21–33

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


**Status:** reference notes for a firmware/integration engineer. These are compact summaries for the nine notes in 21–26 and 29–31; the full seven-part design lessons for every lesson 21–35 are in `EMBEDDED_LESSON21.md`–`EMBEDDED_LESSON35.md`. The filename and track label 21–33 are retained from the original Plan. Each note is 3–5 pages: one real reference circuit, the datasheet contract, one hand calculation, the firmware-visible behavior, a bench where it clarifies a mechanism, a bring-up checklist, traps, and numericals.

**Why this track exists.** Lessons 1–20 are the core. Lessons 21–35 are specialization: isolation, motor drive, industrial communications, and two capstones (isolated motor-drive interface and USB-C STM32F411CEU6 handheld controller). A firmware engineer needs to read, configure, and debug these blocks, not design them from scratch. The full design treatment is in `EMBEDDED_LESSON21.md`–`EMBEDDED_LESSON35.md` and `EMBEDDED_PLAN.md` for anyone who moves into hardware design.

**How to use it.** Read the note when the board in front of you has the block. Do the numericals. Run the bench if you have ngspice. Do not buy the parts until a project needs them.

**Bench convention.** `refNN_topic.cir` in `embedded_sim/`; run `ngspice -b refNN_topic.cir` from that directory; data in `refNN_topic.txt`; redirect stdout/stderr to save a log, e.g. `ngspice -b refNN_topic.cir > refNN_topic.log 2>&1` (`ngspice -b` does not create a `.log` automatically). The models are teaching models, not vendor models.

**Sourcing.** See `EMBEDDED_AUDIT.md` for the 1–20 kit’s lifecycle, counterfeit, and substitute notes. The 21–33 choices are summarized in the part-selection table at the end of this file; prices and stock change, so verify lifecycle and availability before ordering.

**Track map.** The notes are ordered by the decision that usually comes first, not by lesson number:

| Note | Block | Read it when |
|---|---|---|
| 21 | Isolation and isolated supplies | The board crosses a barrier |
| 22 | High-side and 3-phase gate drive | The board drives a MOSFET bridge |
| 24 | BLDC/PMSM inverter | The firmware does commutation or FOC |
| 29 | Overcurrent, desaturation, trip | The board must shut down in hardware |
| 30 | RS-485 and Modbus | The board has a fieldbus |
| 31 | CAN and CAN FD | The board has CAN |
| 23 | Brushed DC and H-bridge | The board drives a brushed motor |
| 25 | Stepper drives | The board drives a stepper |
| 26 | Encoder, Hall, resolver | The board closes a position loop |

---

## 21 — Galvanic isolation and isolated supplies

### 21.1 Why firmware cares

Firmware sees an isolator as a delay, a polarity, and a fail-safe state. It sees an isolated supply as a rail that may come up in the wrong order, droop under load, or inject switching noise into the receiver. The hardware sees a barrier with capacitance, creepage, clearance, and a common-mode transient that turns the barrier into a current source.

The firmware questions are concrete:

- What is the output when the input side is unpowered?
- How much delay and pulse-width distortion does the barrier add at my bus rate?
- Which rail comes up first, and what happens if it does not?
- What is the isolated ground referenced to, and where does the common-mode current return?
- What happens when the motor switch node moves 20 kV/µs?

### 21.2 Reference circuit

A practical four-channel barrier for an MCU board:

- **ISO7741** — quad digital isolator, three forward and one reverse channel, 100 Mbps, 5 kVrms. Use it for SPI, UART, or gate-drive status. The `F` variant sets the default output state; choose the state that keeps the load safe when the input side is unpowered.
- **DCP010505DBP** — 1 W isolated DC-DC, 5 V in, 5 V out at 200 mA, 1 kVDC isolation. It is a module, not a regulator; its output droops with load and carries switching ripple.
- **TPS7A4901** — 36 V, 150 mA low-noise LDO. Post-regulate the module's 5 V to 3.3 V for the isolated side's logic and sensors.
- **B0505S-1W** (Mornsun) — the low-cost, widely available Asian alternative to the DCP module. Same function, 1 W, 1 kV isolation, about $1–2 at LCSC. Check the pinout and the isolation rating before substituting.

```
 field side                              isolated side
 3.3 V logic ── ISO7741 ──────────────── 3.3 V logic
     │              │  barrier  │              │
   GND1          creepage/clearance          GND2
     │              │  slot     │              │
   5 V ── DCP010505DBP ── 5 V ── TPS7A4901 ── 3.3 V
```

The barrier is the gap under the isolator and the transformer inside the module. No copper, no ground pour, and no trace may cross that gap. The isolated ground is a separate net; it is not tied to the field ground except through the barrier capacitance and, if used, a Y-capacitor or chassis connection.

### 21.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---|---|
| ISO7741 | Channels | 4 (3 forward, 1 reverse) | Check the channel direction before layout |
| ISO7741 | Data rate | 100 Mbps | Short-haul, not a cable standard |
| ISO7741 | Isolation | 5 kVrms, 1 min | Working voltage is lower; check $V_{IORM}$ |
| ISO7741 | CMTI | ±100 kV/µs typ | The barrier survives; the receiver may still corrupt |
| ISO7741 | $t_{PLH}$ / $t_{PHL}$ | 10.7 / 11.2 ns typ, 16 ns max | PWD 0.5 ns typ |
| DCP010505DBP | Input / output | 5 V / 5 V, 200 mA | 1 W; output is not tightly regulated |
| DCP010505DBP | Isolation | 1 kVDC | Lower than the digital isolator; the weak link |
| DCP010505DBP | Ripple | 50 mVpp typ | Switching frequency about 400 kHz |
| TPS7A4901 | Input / output | 3–36 V / 1.2–33 V, 150 mA | Adjustable; set by feedback divider |
| TPS7A4901 | PSRR | About 60 dB at 1 kHz, 40 dB at 100 kHz | Frequency-dependent; check the module ripple frequency |
| TPS7A4901 | Noise | 15.4 µVrms, 10 Hz–100 kHz | Typical; layout and capacitor choice matter |
| B0505S-1W | Input / output | 5 V / 5 V, 1 W | Asian source; verify isolation and pinout |

The numbers that matter for firmware are the delay, the pulse-width distortion, the fail-safe state, and the supply sequencing. The numbers that matter for safety are the isolation rating, the creepage, the clearance, and the pollution degree. They are different contracts; do not trade one for the other.

### 21.4 Hand calculation

**Common-mode displacement current.** The barrier capacitance is $C_b$. A common-mode step with slew rate $dV/dt$ drives

$i = C_b \frac{dV}{dt}.$

At 3 pF and 20 kV/µs:

$i = 3\times10^{-12} \times 2\times10^{10} = 60$ mA.

At the isolator's 100 kV/µs rating, the same 3 pF gives 300 mA. That current must return somewhere. If the isolated ground has 20 pF to earth, the return path is through that capacitance, and the isolated ground bounces by $i/(C_{iso} s)$ during the edge. The bench shows 130 V at 3 pF and 20 kV/µs; at 10 pF it shows 333 V. The receiver's common-mode range and the board's clearance must survive that.

**Timing budget.** For a round-trip SPI loop with one isolator in each direction:

$t_{round} = t_{PLH} + t_{PHL} = 10.7 + 11.2 = 21.9$ ns.

At 25 MHz, the clock period is 40 ns. The margin at the slave is

$40 - 21.9 - 0.5 = 17.6$ ns,

where 0.5 ns is the pulse-width distortion. At 50 MHz the period is 20 ns, and the margin is negative: the return edge arrives after the next sampling edge. A 25 MHz SPI clock is the practical ceiling for this loop. A 1 Mbps UART has a 1000 ns bit, so 10.7 ns is about 1% of the bit; the margin is large.

**Isolated supply droop.** Model the module as a 5 V source with output resistance $R_o = 2\,\Omega$. At 0.185 A:

$V_{raw} = 5 - 0.185 \times 2 = 4.63$ V.

At 0.37 A:

$V_{raw} = 5 - 0.37 \times 2 = 4.26$ V.

The LDO's output is set to 3.3 V with a small feed-forward term in the bench:

$V_{out} = 3.3 + 0.01(V_{raw}-5).$

At 4.63 V, $V_{out}=3.2963$ V; at 4.26 V, $V_{out}=3.2926$ V. The LDO hides the module's DC droop, but it cannot hide a dropout violation: if the module falls below about 3.5 V, the 3.3 V rail collapses.

**Creepage and clearance.** For 250 Vrms working voltage, pollution degree 2, material group IIIa, typical IEC 60664-1 values are:

| Requirement | Creepage | Clearance |
|---|---:|---:|
| Basic insulation, 2.5 kV impulse | 2.5 mm | 1.5 mm |
| Reinforced insulation, 2.5 kV impulse | 5.0 mm | 1.5 mm |
| Reinforced insulation, 4 kV impulse | 5.0 mm | 3.0 mm |

These are teaching values, not a certification. The standard's tables, the actual pollution degree, the material group, the altitude, and the overvoltage category govern. A slot in the PCB increases creepage but not clearance; a conformal coating changes the creepage derating, not the clearance.

### 21.5 Firmware-visible behavior

- **Fail-safe state.** The isolator's output is defined when the input side is unpowered. For a gate-drive signal, choose default-low so the switch stays off. For an active-low enable, choose default-high only if the load is safe in that state. Read the orderable part number; the default is not a software setting.
- **Delay is not jitter.** The 10.7 ns delay is constant; the pulse-width distortion and the cycle-to-cycle jitter are what eat timing margin. Measure both at the target temperature and supply.
- **Isolated supply sequencing.** Bring up the field side, then the isolated side, then release the isolator's enable. If the isolator is powered before its input side, the output may be in the fail-safe state; if the input side is powered first, the output may be undefined until the isolated rail is valid.
- **Common-mode transients.** A motor switch node can inject a burst into the barrier. The isolator may survive, but the receiver can latch a wrong bit. Use a CRC, a retry, or a differential interface; do not rely on the isolator alone.
- **Ground reference.** The isolated ground is not earth. If the board has a chassis, the isolated ground may be tied to chassis through a Y-capacitor or a 1 MΩ resistor for ESD; that connection changes the common-mode path. Document it.

### 21.6 Bench

**`ref21_cmti.cir`** — 3 pF barrier, 20 kV/µs common-mode step, 10 Ω receiver termination, 20 pF isolated-board capacitance to earth. Expected:

| Quantity | Simulation |
|---|---:|
| Peak differential at receiver | 0.522 V |
| Peak barrier current | 52.2 mA |
| Peak isolated-ground bounce | 130.4 V |

The hand current is 60 mA; the bench gives 52.2 mA because the 10 Ω termination and the 20 pF board capacitance split the current. The differential voltage is the part that can corrupt a receiver; the ground bounce is the part that can damage it.

**`ref21_leakage.cir`** — 1 GΩ insulation resistance in parallel with 10 pF barrier capacitance. Expected:

| Frequency | Current at 1 V | Impedance |
|---|---:|---:|
| 50 Hz | 3.30 nA | 303 MΩ |
| 1 kHz | 62.8 nA | 15.9 MΩ |
| 1 MHz | 62.8 µA | 15.9 kΩ |

The 1 GΩ label is a DC specification. At 1 MHz the 10 pF barrier is 15.9 kΩ; the barrier is not an open circuit. `ref21_leakage_10m.cir` repeats the sweep with a failed 10 MΩ insulation: 100 nA at 50 Hz, 10 MΩ, but the same 15.9 kΩ at 1 MHz. A DC insulation test will not find a high-frequency barrier problem.

**`ref21_isolated_supply.cir`** — DCP-equivalent 5 V/0.2 A module with 2 Ω output resistance, 10 µF output capacitor, load step 0.185 A to 0.37 A at 2 ms, and a 3.3 V LDO. Expected:

| Load | Raw module | LDO output |
|---|---:|---:|
| 0.185 A | 4.630 V | 3.2966 V |
| 0.370 A | 4.260 V | 3.2926 V |

The LDO output moves by 4 mV for a 370 mV module drop. That is the LDO doing its job. The module's 2 Ω output resistance is the number that sets the minimum input voltage and the thermal budget.

**Full lesson:** `EMBEDDED_LESSON21.md` expands these benches with 1/3/10 pF CMTI and 5/10 kV/µs edge-rate variants, the 10 MΩ failed-insulation sweep, isolator timing at 1/10/100 Mbps (plus an asymmetric 25 Mbps model), and a switched-flyback output-ripple bench.

### 21.7 Bring-up checklist

1. With power off, measure resistance from field ground to isolated ground. It should be high; if it is low, find the accidental bridge before power.
2. Power the field side only. Measure the isolator's VCC1 and the input signals. Confirm the output is in the expected fail-safe state.
3. Power the isolated side. Measure VCC2 and the isolated 3.3 V rail. Check the startup order and any power-good signal.
4. Load the isolated rail from 10% to 100% and record the droop. Compare to the module's load-regulation curve.
5. Measure the isolator's supply current at the target data rate; compare to the datasheet's dynamic current.
6. Run a PRBS or a known pattern at the target rate. Measure the delay and the pulse-width distortion at the receiver.
7. Inject a common-mode step with a capacitive probe or a motor emulator. Check for bit errors and receiver latch-up.
8. Inspect the barrier: no copper, no ground pour, no trace, and no via in the gap. Check the creepage and clearance against the standard.
9. Thermal-check the module and the LDO at full load and maximum ambient.
10. Document the fail-safe state, the sequencing, and the barrier spacing in the bring-up log.

### 21.8 Traps

- **“Isolation” is not just the isolator.** The isolated ground, the barrier capacitance, and the board's capacitance to earth form the common-mode path. A perfect isolator on a bad board still corrupts data.
- **The module's isolation rating may be lower than the digital isolator's.** A 1 kVDC module with a 5 kVrms digital isolator is limited by the module. Do not advertise the higher number.
- **A 1 GΩ insulation test does not prove high-frequency barrier integrity.** The 10 pF barrier is 15.9 kΩ at 1 MHz.
- **Do not route the isolated ground under the isolator.** The barrier slot is not optional. Keep the creepage and clearance; do not fill the gap with copper for EMI.
- **The fail-safe state is a part number, not firmware.** Choose it before ordering. A default-high isolator on a gate-drive signal can turn the switch on when the input side is unpowered.
- **The LDO cannot fix a dropout.** If the module's loaded output is below the LDO's minimum input, the 3.3 V rail collapses. Check the worst-case load and temperature.
- **The module's ripple is common-mode and differential.** The LDO rejects the differential part; the common-mode part can couple into the isolated ground and the receiver.

### 21.9 Numericals

1. A 2 pF barrier sees a 50 kV/µs common-mode step. What is the displacement current? If the isolated ground has 15 pF to earth, what is the approximate ground bounce?
2. A 1 Mbps UART crosses an isolator with $t_{PLH}=12$ ns, $t_{PHL}=13$ ns, and 1 ns PWD. What fraction of the bit is the delay? What is the margin at the receiver if the UART samples at the bit center?
3. A 5 V/0.5 A isolated module has 1.5 Ω output resistance. What is the output at 0.4 A? If the LDO needs 0.3 V dropout, what is the maximum LDO output?
4. For 250 Vrms, pollution degree 2, material group IIIa, reinforced insulation, what are the typical creepage and clearance for a 4 kV impulse?
5. A 10 pF barrier at 100 kHz: what is its impedance? At 1 MHz? Why does a DC insulation test miss this?

**Answers.** (1) $i=2\times10^{-12}\times5\times10^{10}=100$ mA; the ground bounce is approximately $i/(2\pi f C)$ during the edge, but the exact value depends on the edge shape; the bench's 3 pF/20 kV/µs case gives 130 V with 20 pF, so 2 pF/50 kV/µs is in the same order, roughly 200–300 V. (2) Delay is 12–13 ns of a 1000 ns bit, about 1.2–1.3%; the margin is hundreds of nanoseconds, so the UART is comfortable. (3) $5-0.4\times1.5=4.4$ V; the LDO can output at most 4.1 V, so a 3.3 V rail is fine. (4) About 5.0 mm creepage and 3.0 mm clearance. (5) $Z=1/(2\pi f C)$: 159 kΩ at 100 kHz, 15.9 kΩ at 1 MHz; the DC test only measures the 1 GΩ resistor.

---

## 22 — High-side and 3-phase gate drive

### 22.1 Why firmware cares

Firmware owns the PWM, but the gate driver owns the switch. The driver sets the dead time, the gate current, the bootstrap limit, the UVLO behavior, and the fault reporting. If the firmware ignores those, the bridge can shoot through, the bootstrap can collapse at high duty, or a negative transient on the switch node can latch the driver.

The firmware questions are:

- How much dead time is inserted, and where?
- Can the high side stay on at 100% duty?
- What does the driver report when it faults, and how is the fault cleared?
- What happens at startup before the bootstrap is charged?
- How do the driver's propagation delays and mismatches affect the PWM?

### 22.2 Reference circuit

A half-bridge with the **IR2110** (or the lead-free IRS2110) is the classic teaching and repair circuit: 500 V offset, 2 A source/sink, 10–20 V gate drive, independent high- and low-side inputs, and a bootstrap supply for the high side. Treat it as a *legacy teaching part*: Infineon lists the IR2110 family as NRND/EOL, and the market is full of clones. For a new design, use a current half-bridge driver such as the **IRS21844**, **LM5109B**, or **UCC27714**, and check the lifecycle before you commit.

- **IR2110**: HIN, LIN, SD, VCC, COM, LO, VS, HO, VB, VDD, VSS. The high-side gate is driven between VB and VS; the bootstrap diode from VCC to VB and the bootstrap capacitor from VB to VS provide the floating supply.
- **DRV8305** (integrated 3-phase alternative): 4.4–45 V, three half-bridge drivers, three current-sense amplifiers, SPI, charge pump, and programmable dead time. Use it when the board needs a compact 3-phase stage and the firmware can configure it over SPI.
- **STSPIN32F0** (integrated MCU + driver): 8–45 V, Cortex-M0, three op-amps, comparator, and a 3-phase gate driver. Use it when the motor control MCU and the power stage should be one part.

```
            VCC ── bootstrap diode ── VB
             │                         │
 HIN ── IR2110 ── HO ── gate resistor ── high-side FET
 LIN ── IR2110 ── LO ── gate resistor ── low-side FET
             │                         │
            COM ───────────────────── VS (phase node)
```

The high-side gate is referenced to the phase node, not ground. The bootstrap capacitor is charged when the low side is on; it is the only source of high-side gate charge during the high-side on-time.

### 22.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---|---|
| IR2110 | Offset voltage | 500 V | The phase node can swing to 500 V |
| IR2110 | Gate drive | 2 A source/sink | Peak; gate resistor sets the actual current |
| IR2110 | $V_{CC}$ | 10–20 V | UVLO below about 8.5 V |
| IR2110 | $t_{ON}$ / $t_{OFF}$ | 120 / 94 ns | Propagation; mismatch 26 ns |
| IR2110 | Logic inputs | 3.3 V compatible? | Check $V_{IH}$; some versions need 5 V |
| DRV8305 | Supply | 4.4–45 V | Integrated 3-phase driver |
| DRV8305 | Gate drive | About 1 A | Charge pump; programmable dead time |
| DRV8305 | Current sense | 3 amplifiers | Shunt or inline; check common-mode range |

The driver's propagation delay is not the dead time. The dead time is the gap between one switch turning off and the other turning on. It must cover the driver mismatch, the FET turn-off time, and the gate resistor's effect. A 26 ns mismatch with a 50 ns FET turn-off needs at least 100 ns of dead time, plus margin.

### 22.4 Hand calculation

**Dead-time voltage loss.** In a half-bridge, the dead time removes a slice of the phase voltage at every commutation. The average loss is

$\Delta V = V_{bus}\frac{t_{dt}}{T}.$

At 24 V, 20 kHz ($T=50\,\mu$s), and 300 ns:

$\Delta V = 24 \times \frac{300\times10^{-9}}{50\times10^{-6}} = 0.144$ V.

The loss is independent of duty, so the relative error is worst at low duty. At 5% duty, the ideal phase voltage is 1.2 V; a 0.144 V loss is 12%. At 50% duty, it is 1.2%. This is why a motor driven at low modulation needs dead-time compensation in firmware, and why the current waveform distorts near zero crossing.

The bench confirms it: at D=0.95, the ideal phase average is 22.8 V; the measured value is 22.641 V, a 0.159 V loss including the switch and diode drops. At D=0.10, the ideal is 2.4 V; the measured value is 2.252 V, a 0.148 V loss. The estimate is 0.144 V.

**Bootstrap capacitor.** The high-side gate charge and the driver's quiescent current must be supplied between refresh cycles:

$C_{boot} = \frac{Q_g + I_q/f_{sw}}{\Delta V}.$

With $Q_g=20$ nC, $I_q=100\,\mu$A, $f_{sw}=20$ kHz, and $\Delta V=1$ V:

$C_{boot} = \frac{20\times10^{-9} + 100\times10^{-6}/20\times10^{3}}{1} = \frac{20\text{ nC} + 5\text{ nC}}{1\text{ V}} = 25$ nF.

Choose 100 nF for margin. The maximum high-side on-time before the bootstrap droops by 1 V is

$t_{max} = \frac{C_{boot}\Delta V}{I_q} = \frac{100\times10^{-9}\times1}{100\times10^{-6}} = 1$ ms.

At 20 kHz, that is 20 switching periods. If the firmware commands 100% duty for longer than 1 ms, the bootstrap collapses and the high-side gate drive becomes invalid. A charge pump, a separate isolated supply, or a pulse-skipping scheme is required for sustained 100% duty.

**Gate drive power.** The gate charge is delivered every switching cycle:

$P_g = Q_g V_{gs} f_{sw}.$

With 20 nC, 10 V, and 20 kHz, $P_g=4$ mW per FET. Six FETs consume 24 mW. The gate resistor dissipates part of this during turn-on and turn-off; the driver dissipates the rest. The number is small compared with the switching loss, but the peak current is not: $I_{peak}=V_{gs}/R_g$ during the edge.

**Propagation and mismatch.** The IR2110's 120 ns turn-on and 94 ns turn-off give a 26 ns mismatch. If the high side and low side are driven by complementary signals with no dead time, the mismatch alone can create an overlap. Add the FET's turn-off time (50–200 ns) and the gate resistor's effect, and the minimum dead time is 100–300 ns for a typical small bridge.

### 22.5 Firmware-visible behavior

- **Dead time is a register or a hardware gap.** On an integrated driver, set it in the driver's configuration and verify it at the pins. On a discrete driver, the PWM peripheral's complementary output with dead-time insertion is the right place; do not rely on software delays.
- **PWM polarity.** Some drivers are active-high, some active-low, and some have separate HIN/LIN with shoot-through protection. Read the truth table. A firmware update that flips the polarity can destroy the bridge.
- **Fault reporting.** The DRV8305 reports UVLO, overcurrent, overtemperature, and gate-drive faults over SPI or a fault pin. The IR2110 has no fault pin; the fault is visible only at the phase node and the supply current. Add a comparator or a sense resistor if the driver has no fault output.
- **Fault clearing.** A latched fault must be cleared explicitly after the cause is removed. Do not clear it in a periodic interrupt without checking the current; that turns a protection into a retry loop.
- **Startup.** The bootstrap is uncharged at power-up. The first high-side pulse may be weak or absent. Start with the low side on for a few hundred microseconds to charge the bootstrap, or use a driver with a charge pump.
- **100% duty.** The bootstrap cannot sustain it. If the application needs 100% duty, use a charge pump or a separate high-side supply; otherwise, clamp the maximum duty to 95–98% and refresh the bootstrap every period.

### 22.6 Bench

**`ref22_deadtime.cir`** — 24 V half-bridge, 1 mH/5 Ω load, 20 kHz, 20 nH bus inductance, 100 ns gate edges, no dead time. The two gates cross at the same time; both switches are on during the transition. Expected:

| Case | Full-waveform peak bus current |
|---|---:|
| No dead time, first edge | 26.48 A |
| No dead time, later LC peak | 73.72 A |
| 300 ns dead time, first edge | 0.594 A |
| 300 ns dead time, later LC peak | 1.463 A |

The 73.72 A is a model artifact of ideal 0.01 Ω switches and a 20 nH bus; a real bridge has more loop inductance and gate resistance, so the spike is lower. The mechanism is the point: a 100 ns overlap is enough to create a destructive current spike. The 300 ns dead-time case is clean. The earlier sampled values 10.77/67.59 A came from a coarser sample window; the full-waveform extrema are larger. **Full lesson:** `EMBEDDED_LESSON22.md` adds bootstrap-droop and gate-drive benches and the dead-time phase-average check.

**`ref24_shunt_95.cir` / `ref24_shunt_10.cir`** — the same half-bridge with a 1 mΩ low-side shunt and center-aligned PWM. At D=0.95, the low-side on-time is 2.20 µs; at D=0.10, it is 44.7 µs. The phase average is 22.641 V at D=0.95 and 2.252 V at D=0.10, confirming the dead-time loss. The full sampling discussion is in Lesson 24.

### 22.7 Bring-up checklist

1. Before power, check the gate-to-source resistance and the gate resistor value. A missing gate resistor or a shorted gate is a common assembly fault.
2. Power the driver with the bus off. Measure VCC, VDD, and the bootstrap voltage. Confirm UVLO is released.
3. Apply a low-duty PWM with a resistive load. Measure the high-side and low-side gate waveforms at the pins, not at the driver output.
4. Measure the dead time at the phase node. Compare it with the register setting and the driver datasheet.
5. Increase the bus voltage slowly. Check the phase-node overshoot and the negative transient at the switch node.
6. Load the bridge and check the bootstrap voltage at the end of the high-side on-time. It must stay above the UVLO threshold.
7. Test 0%, 5%, 50%, 95%, and 100% duty. At 100%, confirm the bootstrap behavior and the maximum on-time.
8. Inject a fault (shorted load, overcurrent) and verify the driver's fault output and the firmware's shutdown path.
9. Thermal-check the driver and the FETs at rated load. The gate resistor and the bootstrap diode are often the hot parts.
10. Check the layout: the gate loop, the power loop, and the common-source inductance. A good schematic with a bad loop still rings.

### 22.8 Traps

- **No dead time is not “just a little shoot-through.”** A 100 ns overlap at 24 V can produce tens of amps. The energy is dissipated in the switches, not the load.
- **The bootstrap cannot do 100% duty.** The high-side gate charge comes from the capacitor; it is refreshed only when the low side is on. Clamp the duty or add a charge pump.
- **A negative phase-node transient can pull VS below ground.** The high-side driver's floating supply is referenced to VS; a negative spike can forward-bias the bootstrap diode or latch the driver. Add a clamp or a negative-transient-rated driver.
- **The IR2110 is a teaching part, not a 2026 production choice.** It is NRND/EOL, the clones are common, and the 3.3 V input compatibility varies by variant. Use a current driver for a new design and verify the input thresholds.
- **Miller capacitance turns the FET on during a fast drain rise.** A low gate resistor or a high dV/dt can inject charge into the gate. Use a gate-source resistor and a suitable driver.
- **Common-source inductance slows the gate.** The source lead's inductance is shared by the gate loop and the power loop. Use a Kelvin source or a separate source return.
- **Floating inputs at startup.** If the driver's inputs float before the MCU boots, the outputs may be undefined. Add pull-downs or enable the driver after the MCU is in control.
- **Dead time too large at low duty.** The loss is fixed, so the relative error grows as the duty falls. A 300 ns dead time at 20 kHz is 12% error at 5% duty.

### 22.9 Numericals

1. A 48 V bridge runs at 20 kHz with 500 ns dead time. What is the average voltage loss? What is the relative error at 5% duty?
2. A high-side FET has $Q_g=60$ nC, the driver's quiescent current is 200 µA, the switching frequency is 10 kHz, and the allowed bootstrap droop is 0.8 V. What bootstrap capacitor do you need? What is the maximum on-time?
3. Six FETs with $Q_g=40$ nC are driven at 12 V and 16 kHz. What is the total gate-drive power?
4. An IR2110 has 120 ns turn-on and 94 ns turn-off; the FET turns off in 50 ns. What is the minimum dead time with 50 ns margin?
5. A 24 V, 1 mH, 5 Ω brushed motor is driven at 20 kHz, 50% duty. What is the current ripple? At 10 kHz?

**Answers.** (1) $\Delta V=48\times500\text{ ns}/50\,\mu\text{s}=0.48$ V; at 5% duty the ideal is 2.4 V, so the error is 20%. (2) $C_{boot}=(60\text{ nC}+200\,\mu\text{A}/10\text{ kHz})/0.8=(60+20)\text{ nC}/0.8=100$ nF; $t_{max}=100\text{ nF}\times0.8/200\,\mu\text{A}=0.4$ ms. (3) $P=6\times40\text{ nC}\times12\text{ V}\times16\text{ kHz}=46$ mW. (4) $120-94=26$ ns mismatch, plus 50 ns turn-off, plus 50 ns margin = 126 ns; choose 150–200 ns. (5) $\Delta I=24\times0.5/(1\text{ mH}\times20\text{ kHz})=0.6$ A; at 10 kHz, 1.2 A.

---

## 24 — BLDC/PMSM and the 3-phase inverter

### 24.1 Why firmware cares

A 3-phase inverter is where firmware and hardware are least separable. The firmware chooses the commutation state, the PWM mode, the current-sampling instant, and the dead time. The hardware sets the bus voltage, the gate drive, the shunt, and the current-sense amplifier. A mistake in either shows up as torque ripple, current distortion, a failed current measurement, or a destroyed bridge.

The firmware questions are:

- Which switch pair is on in each commutation state?
- When is the low-side shunt current valid?
- How many PWM periods are there per electrical cycle?
- What is the ADC scaling, and how much current does one LSB represent?
- What happens at high modulation, where the low-side on-time disappears?

### 24.2 Reference circuit

A compact 3-phase stage:

- **DRV8305** — 4.4–45 V, three half-bridge gate drivers, three current-sense amplifiers, charge pump, SPI, and programmable dead time. It is the interface between the MCU's PWM and the FETs. The DRV8305 is a mature part; verify its lifecycle before a new design. The **DRV8323** and **DRV8353** families are the newer choices with similar firmware-visible features.
- **3× CSD18540Q5B** — 60 V, 1.8 mΩ N-channel FETs. Use a FET rated for the bus voltage with margin; 60 V is comfortable for a 24 V bus.
- **1 mΩ shunt** in each low-side source, or a single bus shunt. The low-side shunt gives phase current when the low side is on; the bus shunt gives the total current and needs reconstruction.
- **1 mH / 5 Ω per phase** is a small teaching motor model; a real PMSM has back-EMF, inductance, and resistance that vary with position.

```
        VBUS
         │
   ┌─────┴─────┐
   │           │
  S1          S3          S5
   │           │           │
   A───────────B───────────C
   │           │           │
  S2          S4          S6
   │           │           │
  GND         GND         GND
```

Each phase leg is a half-bridge. The high-side switch connects the phase to VBUS; the low-side switch connects it to ground. The two switches in a leg must never be on at the same time.

### 24.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---|---|
| DRV8305 | Supply | 4.4–45 V | Charge pump for the high side |
| DRV8305 | Gate drive | About 1 A | Enough for a few hundred nC of gate charge |
| DRV8305 | Current sense | 3 amplifiers | Check gain and common-mode range |
| DRV8305 | Dead time | Programmable | Verify at the pins, not just the register |
| CSD18540Q5B | $V_{DS}$ | 60 V | Derate for the bus transient |
| CSD18540Q5B | $R_{DS(on)}$ | 1.8 mΩ typ | At 10 V $V_{GS}$; rises with temperature |
| CSD18540Q5B | $Q_g$ | About 40 nC | Check the gate-drive current at the PWM frequency |

The DRV8305's current-sense amplifiers are not ideal: they have offset, gain error, common-mode range, and a limited output swing. Read the gain and the common-mode spec before choosing the shunt. A 1 mΩ shunt with a 50 A peak gives 50 mV; a 50 V/V gain gives 2.5 V, close to the ADC rail.

### 24.4 Hand calculation

**Electrical frequency.** For a motor with $p$ pole pairs:

$f_e = \frac{rpm}{60}\,p.$

At 3000 rpm and 10 pole pairs:

$f_e = \frac{3000}{60}\times10 = 500$ Hz.

At 20 kHz PWM, there are

$\frac{20\text{ kHz}}{500\text{ Hz}} = 40$

PWM periods per electrical cycle. At 6000 rpm, 20 periods. The current loop and the observer have fewer samples at high speed; that is a firmware constraint, not just a hardware one.

**Low-side shunt window.** With center-aligned PWM, the low-side switch is on around the counter valley. The on-time is

$t_{ls} = (1-D)T - t_{dt}.$

At 20 kHz ($T=50\,\mu$s), D=0.95, and $t_{dt}=300$ ns:

$t_{ls} = 0.05\times50\,\mu\text{s} - 0.3\,\mu\text{s} = 2.2\,\mu\text{s}.$

If the current-sense amplifier needs 1 µs of blanking after the switching edge, the valid window is 1.2 µs. At D=0.98:

$t_{ls} = 0.02\times50\,\mu\text{s} - 0.3\,\mu\text{s} = 0.7\,\mu\text{s},$

which is less than the 1 µs blanking: there is no valid low-side sample. This is why high modulation needs phase-current sampling, an inline shunt, or a different PWM scheme.

**Shunt and ADC scaling.** With a 1 mΩ shunt and a gain of 50:

$V_{out} = 50 \times 0.001 \times I = 0.05 I.$

At 20 A, $V_{out}=1.0$ V. A 12-bit ADC with a 3.3 V reference has

$1\text{ LSB} = \frac{3.3}{4096} = 0.806\text{ mV}.$

The current per LSB is

$\frac{0.806\text{ mV}}{50\times1\text{ m}\Omega} = 16.1\text{ mA}.$

The full-scale current at 3.3 V is 66 A. That is a reasonable range for a 20–30 A drive; a smaller shunt or a lower gain gives more range at less resolution.

**Dead-time loss.** The same calculation as Lesson 22: at 24 V, 20 kHz, 300 ns, the average loss is 0.144 V. The bench's phase average at D=0.95 is 22.641 V instead of 22.8 V; at D=0.10 it is 2.252 V instead of 2.4 V. The loss is visible in the current waveform near zero crossing.

### 24.5 Firmware-visible behavior

**Six-step commutation.** One common Hall mapping for a three-phase motor is:

| Hall state | High side | Low side | Floating |
|---|---|---|---|
| 001 | A | B | C |
| 010 | A | C | B |
| 011 | B | C | A |
| 100 | B | A | C |
| 101 | C | A | B |
| 110 | C | B | A |

The exact mapping depends on the motor's winding and Hall placement. Verify the direction and the table on the bench; a wrong table can produce a locked rotor and a large current.

**PWM mode.** Center-aligned PWM gives symmetric current ripple and a well-defined sampling instant at the counter valley. Edge-aligned PWM is simpler but the sampling window moves with duty. Use center-aligned for low-side shunt sampling.

**ADC trigger.** Trigger the ADC at the counter valley, after the blanking time. The trigger must be synchronized to the PWM, not to a firmware timer. Check the ADC's sample-and-hold time against the amplifier's settling.

**Current reconstruction.** With a single low-side shunt, the phase current is valid only when that phase's low side is on. In some sectors, one phase has no low-side on-time; the current must be reconstructed from the other two, or the PWM must be shifted. This is a firmware problem with a hardware constraint.

**Dead-time compensation.** Add a voltage offset whose sign depends on the current direction:

$\Delta V = \pm V_{bus}\frac{t_{dt}}{T}.$

At low current, the sign is noisy; use a dead zone or a current observer. Without compensation, the current waveform has a flat spot near zero and the torque ripple increases.

**Fault handling.** The DRV8305 reports overcurrent, UVLO, and overtemperature. On a fault, the firmware must disable the PWM, wait for the fault to clear, and restart only after the current has decayed. Do not restart into a shorted phase.

### 24.6 Bench

**`ref24_shunt_95.cir`** and **`ref24_shunt_10.cir`** — half-bridge with a 1 mΩ low-side shunt, 20 kHz center-aligned PWM, 300 ns dead time, 1 mH/5 Ω load. Expected:

| Duty | Low-side on-time | Phase average | Shunt at valley |
|---|---:|---:|---:|
| 0.95 | 2.200 µs | 22.641 V | 1.0 mV (1.0 A) |
| 0.10 | 44.7 µs | 2.252 V | 0.1 mV (0.1 A) |

The window is the point: at 95% duty, the low side is on for only 2.2 µs, and a 1 µs blanking leaves 1.2 µs. At 10% duty, the window is 44.7 µs. The shunt voltage at the first valley is low because the current has not reached steady state; the phase average and the window are the robust results.

The bench uses ideal switches and a 1 mΩ shunt. It does not model the current-sense amplifier's settling, offset, or common-mode range. Those are datasheet and bench measurements, not SPICE results. **Full lesson:** `EMBEDDED_LESSON24.md` covers six-step and FOC hardware, the sampling window, and shunt scaling in full.

### 24.7 Bring-up checklist

1. With the motor disconnected, check the three half-bridges with a resistive load. Verify each phase can source and sink current.
2. Measure the gate waveforms and the dead time on all three legs. Check the high-side bootstrap voltage on each.
3. Run at low bus voltage and low duty. Verify the Hall states and the commutation table; check the direction.
4. Measure the low-side shunt voltage at the ADC pin with a differential probe. Compare it with the motor current.
5. Increase the current in steps. Check the amplifier's output swing, offset, and noise.
6. Run at 10%, 50%, and 90% modulation. Verify the sampling window and the current reconstruction.
7. Check the phase-current waveform near zero crossing for dead-time distortion.
8. Inject an overcurrent fault. Verify the driver's shutdown and the firmware's restart sequence.
9. Thermal-check the FETs, the shunt, and the driver at rated load.
10. Check the bus voltage ripple and the phase-node ringing at the highest current.

### 24.8 Traps

- **The low-side shunt is invisible at high duty.** The on-time shrinks with modulation; at 98% duty and 1 µs blanking, there is no window. Plan the sampling scheme before choosing the shunt.
- **The shunt is not the phase current in every sector.** With a single shunt, the current is valid only when that low side is on. Reconstruction is a firmware requirement, not an optional feature.
- **The amplifier's common-mode range is not the bus voltage.** A low-side shunt has a small common-mode signal; an inline shunt sees the full phase voltage. Check the amplifier's rating.
- **Dead time distorts the current near zero.** The loss is fixed, so the relative error is largest at low current. Compensate or accept the ripple.
- **The Hall table is motor-specific.** A table from a different motor can run backward or lock the rotor. Verify the sequence with the motor unloaded.
- **The bootstrap and the charge pump are not the same.** A charge pump can sustain 100% duty; a bootstrap cannot. Read the driver's high-side supply scheme.
- **The bus capacitor is part of the current loop.** A small or distant bus capacitor lets the phase current modulate the bus and the shunt. Keep the loop short.

### 24.9 Numericals

1. A motor has 7 pole pairs and runs at 4000 rpm. What is the electrical frequency? At 16 kHz PWM, how many PWM periods per electrical cycle?
2. A 20 kHz inverter has 300 ns dead time and 1 µs blanking. What is the low-side shunt window at D=0.90? At D=0.97?
3. A 0.5 mΩ shunt with a gain of 100 feeds a 3.3 V, 12-bit ADC. What is the current per LSB? What is the full-scale current?
4. A 48 V bus, 20 kHz, 400 ns dead time. What is the average dead-time voltage loss? What is the relative error at 4% duty?
5. A 10-pole-pair motor runs at 6000 rpm with 20 kHz PWM. How many current samples per electrical cycle can a 10 kHz current loop take?

**Answers.** (1) $f_e=4000/60\times7=466.7$ Hz; $16000/466.7=34.3$ periods. (2) $t_{ls}=0.1\times50\,\mu\text{s}-0.3=4.7\,\mu\text{s}$; after 1 µs blanking, 3.7 µs. At D=0.97, $t_{ls}=1.5-0.3=1.2\,\mu\text{s}$; after blanking, 0.2 µs, marginal. (3) 1 LSB = 0.806 mV; current per LSB = 0.806 mV/(100×0.5 mΩ)=16.1 mA; full scale = 3.3/(100×0.5 mΩ)=66 A. (4) $48\times400\text{ ns}/50\,\mu\text{s}=0.384$ V; at 4% duty the ideal is 1.92 V, so the error is 20%. (5) Electrical frequency 1 kHz; 10 kHz current loop gives 10 samples per electrical cycle.

---

## 29 — Comparator overcurrent, desaturation, and trip logic

### 29.1 Why firmware cares

An overcurrent trip is the one protection path that must not wait for firmware. The comparator, the blanking filter, and the latch are hardware; the firmware configures the threshold, clears the latch, and decides whether to retry. If the trip depends on an interrupt, the current has already risen for microseconds before the PWM stops.

The firmware questions are:

- What current trips the comparator, and what is the tolerance?
- How long is the blanking, and what does it hide?
- Is the fault latched, or does it retry automatically?
- How does the firmware clear the latch, and when is it safe to restart?
- What is the total response time from overcurrent to gate off?

### 29.2 Reference circuit

A low-side shunt trip chain:

- **5 mΩ shunt** in the low-side source, with Kelvin sense.
- **INA240A1** current-sense amplifier, gain 20 V/V, for the shunt signal. The INA240's PWM rejection helps in a switching bridge. (There is no gain-10 INA240; the A1/A2/A3/A4 suffixes are 20/50/100/200 V/V.)
- **TLV3201** comparator, 40 ns, push-pull output, 2.7–5.5 V. Set the threshold with a divider from a reference.
- **RC blanking** between the amplifier and the comparator: 1 kΩ and 1 nF gives 1 µs. The comparator sees the average of the current, not the switching spike.
- **74HC74** D flip-flop as a latch. The comparator clocks the latch; the firmware clears it with the reset pin. The latch drives the gate driver's enable or shutdown pin.

```
 shunt ── amp ── RC blanking ── comparator ── latch ── gate driver EN
   │                              │             │
  Kelvin                       threshold      firmware clear
```

For an IGBT or a SiC/GaN stage, the same latch can be driven by a **desaturation** detector: a diode from the collector (or drain) to a comparator, with a blanking time that ignores the turn-on transient. The logic is the same: detect, latch, disable, report.

### 29.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---|---|
| TLV3201 | Propagation delay | 40 ns | Typical; load-dependent |
| TLV3201 | Supply | 2.7–5.5 V | Push-pull output; check the logic level |
| TLV3201 | Input common-mode | Rail-to-rail | Check the input range at the threshold |
| TLV3201 | Hysteresis | About 1 mV | Add external hysteresis if the signal is noisy |
| 74HC74 | Supply | 2–6 V | Dual D flip-flop with set/reset |
| 74HC74 | Clock / setup | About 20 ns at 5 V | The latch must catch the comparator pulse |
| INA240 | Common-mode | −4 to 80 V | Bidirectional; PWM rejection |
| INA240 | Gain | 20 V/V (A1 variant) | Check the exact gain suffix |
| Gate driver | Enable / shutdown | Active high or low | Read the truth table; do not assume |

The comparator's 40 ns is only one term. The RC blanking, the amplifier's settling, the latch's setup time, the gate driver's propagation, and the FET's turn-off all add. A 1 µs blanking plus 100 ns driver plus 100 ns FET is already 1.2 µs.

### 29.4 Hand calculation

**Threshold.** With a 5 mΩ shunt and a gain of 20:

$V_{amp} = 20 \times 0.005 \times I = 0.1 I.$

At 15 A, $V_{amp}=1.5$ V. A comparator threshold of 1.0 V trips at 10 A. The shunt tolerance, the amplifier gain error, the comparator offset, and the reference tolerance all add; a 1% shunt, a 1% gain, and a 5 mV offset give about 2% total, or 0.2 A at 10 A.

**Blanking.** The RC low-pass is

$V(t) = V_0\left(1-e^{-t/\tau}\right), \quad \tau=RC.$

With 1 kΩ and 1 nF, $\tau=1\,\mu$s. A 200 ns noise spike of 1.2 V reaches

$1.2\left(1-e^{-0.2}\right) = 0.217$ V.

Added to the 0.5 V nominal signal, the peak is about 0.72 V, below the 1.0 V threshold. The real 15 A step drives the filter to 1.5 V and crosses 1.0 V after about 0.5 µs, because the filter is still recovering from the noise spike. The bench gives 0.678 V for the noise peak and a trip at 11.095 µs; the noise spike is at 10.05 µs and the real step at 10.6 µs, so the trip is about 0.5 µs after the step.

**Response time.** The total is

$t_{resp} = t_{amp} + t_{RC} + t_{cmp} + t_{driver} + t_{FET}.$

With 0.5 µs of RC delay, 40 ns comparator, 100 ns driver, and 100 ns FET, the total is about 0.74 µs. At a 100 A/µs fault, the current rises another 74 A before the gate is off. The FET's safe operating area must cover that; the comparator cannot make the current disappear.

**Latch behavior.** The latch must be set by the comparator and cleared only by firmware. If the comparator output is a 40 ns pulse, the latch's setup time and the comparator's pulse width must be compatible. A 74HC74 at 5 V needs about 20 ns; a 40 ns pulse is marginal but usually enough. Add a small RC or a second flip-flop if the pulse is shorter.

### 29.5 Firmware-visible behavior

- **Trip is a hardware path.** The comparator drives the gate driver's enable or shutdown; the firmware only reads the latch and clears it. Do not put the trip in a software interrupt.
- **Latch clear.** Clear the latch after the current has decayed and the cause is known. A blind clear-and-retry loop turns the protection into a pulse-width-limited short circuit.
- **Blanking is not a filter for real faults.** A 1 µs blanking hides a 1 µs current spike. If the fault rises faster than the blanking, the comparator sees it late. Size the blanking for the switching noise, not for the fault.
- **Fault reporting.** The latch output should drive an MCU input and, if possible, a gate-driver fault pin. The firmware should log the trip current, the bus voltage, and the PWM state.
- **Restart.** After a trip, disable the PWM, wait for the current to reach zero, clear the latch, and restart at a low duty. Check the motor's back-EMF; a spinning motor can regenerate into the bus.
- **Test.** Inject a real current pulse, not a simulated flag. Verify the trip current, the response time, and the gate waveform. A protection that has never been tested is a hypothesis.

### 29.6 Bench

**`ref29_trip.cir`** — 10 mΩ shunt, gain 10, threshold 1.0 V (10 A), 1 µs RC blanking. The bench uses 10 mΩ × 10 V/V as an equivalent 0.1 V/A, so the trip arithmetic matches the 5 mΩ × 20 V/V reference circuit. A 12 A/200 ns noise spike occurs at 10.05 µs; a real 15 A step occurs at 10.6 µs. Expected:

| Path | Behavior |
|---|---|
| Direct comparator | False trip at 10.005 µs on the noise spike; real trip at 10.545 µs |
| 1 µs RC blanking | No false trip; real trip at 11.095 µs |
| Filter peak from noise | 0.678 V, below the 1.0 V threshold |
| Amplifier peak from real fault | 1.5 V |

The bench is a behavioral comparator and a first-order RC. It shows the mechanism, not the comparator's real propagation delay or the amplifier's settling. Use it to choose the blanking and the threshold, then verify on the board.

### 29.7 Bring-up checklist

1. Measure the shunt resistance and the amplifier gain. Calculate the trip current from the actual values, not the nominal ones.
2. Set the comparator threshold with a bench supply and measure the actual trip point. Sweep the threshold up and down to check hysteresis.
3. Inject a current pulse with a known di/dt. Measure the comparator output, the latch, and the gate waveform on one screen.
4. Measure the response time from the shunt voltage crossing the threshold to the gate falling. Compare it with the current rise.
5. Test the blanking with a short noise spike and with a real overcurrent. Confirm the spike does not trip and the real fault does.
6. Check the latch's power-on state. It must be reset before the PWM is enabled.
7. Test the firmware's clear-and-restart sequence. Verify that a persistent fault does not retry indefinitely.
8. Check the comparator's input common-mode range at the threshold and at the maximum current.
9. Check the layout: the shunt Kelvin connection, the amplifier input filter, and the comparator's ground return.
10. Document the trip current, the response time, and the blanking in the bring-up log.

### 29.8 Traps

- **A software trip is too slow.** An interrupt latency of 1–10 µs at 100 A/µs is 100–1000 A of additional current. The comparator must drive the gate driver directly.
- **The blanking can hide the fault.** A 2 µs blanking on a 1 µs current rise lets the current reach twice the threshold before the comparator sees it.
- **The comparator's output type matters.** Open-collector needs a pull-up and has a different rise time; push-pull can drive the latch directly. Check the datasheet.
- **The latch can miss a short pulse.** A 40 ns comparator pulse into a slow latch may not set. Use a faster latch or a pulse stretcher.
- **The trip threshold is not the current limit.** The comparator trips at the peak; the current-limit loop regulates the average. They protect different things.
- **The shunt's Kelvin connection is part of the threshold.** A 10 mΩ shunt with 1 mΩ of lead resistance is 10% off. Use a four-wire connection.
- **Desaturation blanking is not the same as shunt blanking.** DESAT sees the collector voltage; the blanking must cover the turn-on transient and the diode's reverse recovery. Read the gate driver's DESAT spec.

### 29.9 Numericals

1. A 0.5 mΩ shunt with a gain of 50 feeds a comparator with a 1.0 V threshold. What current trips? What is the amplifier output at 50 A?
2. A 2.2 kΩ and 1 nF RC blanking filter sees a 300 mV, 200 ns spike. What is the peak at the comparator? Does it trip a 1.0 V threshold?
3. A trip chain has 0.5 µs RC, 40 ns comparator, 100 ns driver, and 100 ns FET. What is the response time? At 100 A/µs, how much current rises before the gate is off?
4. Why should the latch be cleared by firmware rather than automatically by the comparator's falling edge?
5. A 10 mΩ shunt has 1 mΩ of lead resistance in the sense path. What is the threshold error at 10 A?

**Answers.** (1) $V=50\times0.0005\times I=0.025I$; 1.0 V trips at 40 A; at 50 A, 1.25 V. (2) $\tau=2.2\,\mu$s; $0.3(1-e^{-0.2/2.2})=0.3\times0.087=26$ mV; no trip. (3) 0.74 µs; 74 A. (4) An automatic clear would retry into a persistent fault; firmware can check the cause, wait for the current to decay, and restart safely. (5) The sense voltage is 10 A × 11 mΩ instead of 10 A × 10 mΩ, a 10% error.

---

## 30 — UART, RS-485, and Modbus

### 30.1 Why firmware cares

RS-485 is a firmware interface with analog failure modes. The UART settings, the DE/RE timing, the turnaround delay, and the retry policy are firmware. The termination, the bias, the ground offset, and the cable are hardware. A bus that works on a short bench cable can fail in the field because the bias is too weak, the termination is missing, or the ground difference exceeds the transceiver's common-mode range.

The firmware questions are:

- When do I assert DE, and when do I release it?
- How long is the turnaround, and how does it affect Modbus timing?
- Is the bus biased, and does the bias survive two terminations?
- What is the common-mode range, and how do I isolate?
- What happens when the bus is idle or floating?

### 30.2 Reference circuit

A half-duplex RS-485 node:

- **SN65HVD72** (3.3 V, 250 kbps, ±15 kV IEC ESD, 1/8 unit load) for a 3.3 V Modbus node. For a faster 3.3 V bus, use the **SN65HVD75** (20 Mbps) or **THVD1450** (50 Mbps). For a 5 V legacy bus, the **SN65HVD3082E** is the current choice; the **MAX485** is the classic but is best treated as a legacy part. The obsolete SP3485/MAX3485 should not be designed in new.
- **120 Ω termination** at each end of the bus. Two terminations give 60 Ω differential.
- **680 Ω bias** from 5 V to A and from B to ground at one node. The bias keeps the bus in the idle state when no driver is active.
- **TVS diodes** and a **common-mode choke** at the connector. The TVS capacitance must be small compared with the cable's capacitance.
- **Isolation** (ADM2483 or an isolated transceiver) when the ground difference can exceed the transceiver's common-mode range.

```
 MCU TX ──┐
 MCU RX ──┤ SN65HVD72 ── A ── 120 Ω ── A
 MCU DE ──┘           B ── 120 Ω ── B
                       │
                  680 Ω bias to 5 V / GND
```

The termination is at the physical ends of the cable, not at every node. A star topology with a termination at every node loads the driver and causes reflections.

### 30.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---|---|
| SN65HVD72 | Supply | 3.3 V | 5 V-tolerant logic? Check |
| SN65HVD72 | Data rate | 250 kbps | Slew-limited; good for long Modbus cable |
| SN65HVD72 | ESD | ±15 kV IEC | Not a surge rating |
| SN65HVD72 | Common-mode | −7 to +12 V | Exceeding it corrupts or damages |
| SN65HVD72 | Input resistance | 96 kΩ | 1/8 unit load; up to 256 nodes |
| SN65HVD3082E | Supply / rate | 5 V / 200 kbps | Current 5 V choice |
| MAX485 | Supply / rate | 5 V / 2.5 Mbps | Legacy; verify lifecycle before a new design |
| Termination | Differential | 60 Ω with two 120 Ω | The driver's specified load |
| Bias | Idle differential | >200 mV | With worst-case termination and load |

The ±15 kV IEC ESD rating is a system-level ESD rating, not an industrial surge. For a field bus, add TVS, a common-mode choke, and isolation. The transceiver's common-mode range is the limit that a ground offset must respect.

### 30.4 Hand calculation

**Fail-safe bias.** With a 5 V supply, 680 Ω from A to 5 V, 680 Ω from B to ground, a 120 Ω termination, and a 12 kΩ receiver, the differential voltage with no driver is

$V_{AB} = 5\frac{120\parallel12\text{k}}{680 + (120\parallel12\text{k}) + 680}.$

$120\parallel12\text{k} = 118.8\,\Omega$, so

$V_{AB} = 5\frac{118.8}{680+118.8+680} = 0.402$ V.

With two terminations, the differential load is $60\parallel12\text{k}=59.7\,\Omega$:

$V_{AB} = 5\frac{59.7}{680+59.7+680} = 0.210$ V.

The receiver's threshold is ±200 mV. The one-termination case has 0.402 V, comfortable; the two-termination case has 0.210 V, only 10 mV above the threshold. A 390 Ω bias gives 0.661 V and 0.355 V, a safer margin. The bench confirms:

| Bias | One termination | Two terminations |
|---|---:|---:|
| 680 Ω | 0.4017 V | 0.2103 V |
| 390 Ω | 0.6609 V | 0.3555 V |

**Unit load and driver load.** A standard RS-485 receiver is 1 unit load, 12 kΩ. Thirty-two unit loads in parallel are 375 Ω. With two 120 Ω terminations, the differential load is $375\parallel60=51.7\,\Omega$; the driver must supply the differential voltage into that load. The 60 Ω termination dominates; the receivers are a minor load. The SN65HVD72 is a 1/8 unit load (96 kΩ), so the 12 kΩ receiver in the bench is conservative: the real bus has a lighter receiver load and a slightly higher idle bias.

**Cable length.** A useful rule of thumb is

$L \times \text{baud} \le 10^{7},$

with $L$ in metres. At 9600 baud, $L \le 1042$ m; at 115200, $L \le 87$ m; at 1 Mbps, $L \le 10$ m. The rule is about the cable's rise time and the sampling point, not a hard limit; a better cable and a slower slew rate can go farther.

**Modbus RTU timing.** A character is 11 bits (start, 8 data, parity, stop). At 9600 baud, one character is

$\frac{11}{9600} = 1.146$ ms.

The 3.5-character inter-frame gap is 4.01 ms. At 115200, it is 0.334 ms. The firmware's turnaround must fit inside the gap or the master will see a framing error.

### 30.5 Firmware-visible behavior

- **DE/RE timing.** Assert DE, wait for the driver's enable time (about 100 ns), send the last byte, wait for the shift register to empty (TXE/TC), then release DE. If DE is released too early, the last byte is truncated.
- **Turnaround.** After the last stop bit, the bus needs a bias recovery time. Add at least one character time before enabling the receiver and the next node's driver. In Modbus, respect the 3.5-character gap.
- **Idle and fail-safe.** With no driver, the bias network sets the idle state. If the bias is too weak or missing, the receiver output is undefined and the UART sees noise. Some transceivers have internal fail-safe, but do not rely on it with two terminations.
- **Collision.** RS-485 is half-duplex. Two drivers on the bus at once can destroy the transceivers. The protocol must guarantee one talker; the firmware should check the DE state and the bus idle time.
- **Errors.** A UART framing error, an overrun, or a CRC failure should trigger a retry, not a bus reset. Count the errors and back off; a retry storm makes a marginal bus worse.
- **Isolation.** If the nodes are on different power systems, the ground difference can exceed the common-mode range. Use an isolated transceiver or an isolated repeater. The isolation barrier has the same creepage and CMTI rules as Lesson 21.

### 30.6 Bench

**`ref30_rs485_bias.cir`** — DC bias network with 680 Ω and 390 Ω, one and two 120 Ω terminations, 12 kΩ receiver. Expected:

| Bias | One termination | Two terminations |
|---|---:|---:|
| 680 Ω | 0.4017 V | 0.2103 V |
| 390 Ω | 0.6609 V | 0.3555 V |

The bench is a DC operating point, not a transient bus simulation. It answers the question the datasheet cannot: does the bias survive the actual termination and receiver load? The answer is no for 680 Ω with two terminations, and yes for 390 Ω.

### 30.7 Bring-up checklist

1. Measure the differential voltage with no driver, at the far end of the bus, with the actual terminations. It must exceed 200 mV with margin.
2. Measure the termination resistance with the power off. Two 120 Ω resistors in parallel should read about 60 Ω across A-B.
3. Check the bias resistors' values and their placement. Bias at one node only; two bias networks in parallel change the threshold.
4. Run at the target baud with a long cable and a known pattern. Check the eye at the far end.
5. Measure the DE pulse and the last data bit. Confirm the driver is enabled for the entire byte.
6. Check the turnaround time against the protocol's inter-frame gap.
7. Inject a ground offset between two nodes. Increase it until the bus fails; compare with the transceiver's common-mode range.
8. Check the TVS and the common-mode choke. Measure the capacitance and the effect on the edge.
9. Test a shorted bus, a disconnected node, and a floating bus. The receiver should fail safe, not oscillate.
10. Log the error counters and the retry behavior over a long run.

### 30.8 Traps

- **One termination is not enough.** A single 120 Ω resistor at one end leaves the other end open; the reflection corrupts the far-end eye.
- **Two terminations are not optional at both physical ends.** Termination at every node in a star loads the driver and does not match the cable.
- **The bias must survive two terminations.** A 680 Ω bias that looks fine on a short bench bus is marginal with two 120 Ω terminators. Use 390 Ω or a transceiver with a stronger fail-safe.
- **The ground offset is not a UART problem.** The transceiver's common-mode range is −7 to +12 V; beyond that, the receiver misreads. Isolate or bond the grounds.
- **DE released too early truncates the last byte.** Wait for the transmit-complete flag, not just the data-register-empty flag.
- **The TVS capacitance can slow the edge.** A large TVS array on a 10 Mbps bus can round the waveform. Check the capacitance.
- **A floating bus is not idle.** Without bias, the receiver output can oscillate. The fail-safe bias is part of the interface, not a optional extra.

### 30.9 Numericals

1. A 3.3 V RS-485 node uses 560 Ω bias, one 120 Ω termination, and a 12 kΩ receiver. What is the idle $V_{AB}$? With two terminations?
2. A 120 Ω termination sees a 2 V differential driver. What is the current and the power in each termination?
3. What is the maximum cable length at 19200 baud by the $L \times$ baud rule? At 500 kbps?
4. A Modbus RTU frame uses 11 bits per character at 9600 baud. What is the 3.5-character gap?
5. Thirty-two 12 kΩ receivers are on a bus with two 120 Ω terminations. What differential load does the driver see?

**Answers.** (1) $3.3\times118.8/(560+118.8+560)=0.316$ V; with two, $3.3\times59.7/(560+59.7+560)=0.167$ V, below the 200 mV threshold, so 560 Ω is too weak. (2) $I=2/120=16.7$ mA; $P=2^2/120=33.3$ mW per termination, or 16.7 mW if the differential voltage splits as ±1 V. (3) $10^7/19200=521$ m; $10^7/500000=20$ m. (4) $11/9600=1.146$ ms per character; 3.5 characters = 4.01 ms. (5) $12\text{k}/32=375\,\Omega$; $375\parallel60=51.7\,\Omega$.

---

## 31 — CAN and CAN FD

### 31.1 Why firmware cares

CAN is a differential bus with a firmware timing contract. The bit timing, the sample point, the bus-off recovery, and the error counters are firmware. The termination, the stub length, the common-mode choke, and the transceiver's VIO are hardware. A CAN node that works at 125 kbps can fail at 1 Mbps because the stub is too long, the termination is missing, or the sample point is wrong.

The firmware questions are:

- What is the bit timing, and where is the sample point?
- Is the bus terminated at both ends, and what is the differential load?
- How long can the stubs be at my bit rate?
- What happens on bus-off, and how do I recover?
- Is the transceiver's logic level compatible with the MCU?

### 31.2 Reference circuit

A 3.3 V MCU on a 5 V CAN bus:

- **TJA1051T/3** — 5 V supply, 3.3 V VIO, 5 Mbps, ±58 V bus fault protection, ±8 kV ESD. The `/3` suffix is the 3.3 V logic interface; the plain TJA1051 has 5 V logic.
- **Two 120 Ω terminations**, one at each end of the bus. The differential load is 60 Ω.
- **Split termination** (optional): two 60 Ω resistors in series, with the midpoint tied to ground through 4.7 nF. This gives 120 Ω differential and a common-mode low-pass.
- **Common-mode choke** at the connector: 51–100 µH, current-rated for the bus. It reduces common-mode emissions but adds differential distortion; check the eye at the target rate.
- **TVS diodes** and a **series resistor** or a **common-mode choke** for ESD and surge. The transceiver's ±8 kV ESD is not a surge rating.

```
 MCU TX ──┐
 MCU RX ──┤ TJA1051T/3 ── CANH ── 120 Ω ── CANH
 MCU VIO ─┘                CANL ── 120 Ω ── CANL
                              │
                         split termination / choke
```

### 31.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---|---|
| TJA1051T/3 | Supply | 5 V | VIO 3.3 V for the logic side |
| TJA1051T/3 | Data rate | 5 Mbps | CAN FD ready; cable-limited |
| TJA1051T/3 | Bus fault | ±58 V | Short to battery or ground |
| TJA1051T/3 | ESD | ±8 kV | HBM; add TVS for field surge |
| TJA1051T/3 | Common-mode | −12 to +12 V? | Check the datasheet; ground offset matters |
| Termination | Differential | 60 Ω with two 120 Ω | The driver's specified load |
| Termination | Power | About 17 mW total at 2 V | Each 120 Ω sees 1 V |
| Choke | Common-mode | 51–100 µH | Check the differential impedance and current |

The transceiver's VIO pin is not optional. A 5 V transceiver with 3.3 V logic may not recognize the MCU's recessive level, or it may overdrive the MCU's RX pin. Use the `/3` variant or a level shifter.

### 31.4 Hand calculation

**Termination load.** Two 120 Ω resistors across the differential pair give

$R_{diff} = 120 \parallel 120 = 60\,\Omega.$

With a 2 V dominant differential, the current is

$I = \frac{2}{60} = 33.3$ mA.

Each resistor sees 1 V, so each dissipates

$P = \frac{1^2}{120} = 8.3$ mW.

The total termination power is 16.7 mW; the driver supplies 66.7 mW. With one termination, the load is 120 Ω, the current is 16.7 mA, and the single resistor dissipates 33.3 mW. The driver sees half the load, but the bus is mismatched and the reflections corrupt the eye.

**Bit timing.** For a 500 kbps bus with 16 time quanta per bit:

$t_q = \frac{1}{500\text{ kbps}\times16} = 125$ ns.

A sample point at 13 tq is 81.25% of the bit. For 1 Mbps with 8 tq, $t_q=125$ ns and a sample point at 7 tq is 87.5%. The sample point must be the same for all nodes within the tolerance; the oscillator's ppm and the cable delay set the window. A common starting point is 75–80% for long buses and 80–87.5% for short, fast buses.

**Stub length.** A stub is a short branch off the main bus. The reflection from the stub must settle before the sample point. A rule of thumb is

$l_{stub} < \frac{t_{bit}}{10\,v},$

where $v$ is the cable's propagation velocity, about $2\times10^8$ m/s. At 1 Mbps, $t_{bit}=1\,\mu$s, so $l_{stub}<0.5$ m; a practical limit is 0.3 m. At 5 Mbps, the limit is 0.1 m. Keep the stubs shorter than the rule and measure the eye.

**Bus-off recovery.** A CAN controller enters bus-off after the transmit error counter exceeds 255. Recovery requires 128 occurrences of 11 recessive bits, or

$128\times11 = 1408$ bit times.

At 500 kbps, that is 2.816 ms. The firmware can wait for the controller's automatic recovery or initiate a controlled restart. Do not restart into a bus that is still shorted.

### 31.5 Firmware-visible behavior

- **Bit timing registers.** Set the prescaler, the number of time quanta, and the sample point. The bit rate is not enough; the sample point and the synchronization jump width matter.
- **Loopback and silent mode.** Use loopback to test the controller and the transceiver without a bus; use silent mode to listen without transmitting. These are bring-up tools, not production modes.
- **Error counters.** Read the transmit and receive error counters. A rising counter is an early warning of a marginal bus; a bus-off is a late warning.
- **Bus-off.** Decide whether to recover automatically or wait for the application. A motor drive should not automatically restart a bus that is shorted; a sensor node may retry.
- **Message filtering.** The acceptance filter is firmware. A busy bus with irrelevant traffic can starve the application; filter in hardware, not in the ISR.
- **Timestamping.** CAN frames have no timestamp; the firmware's receive interrupt latency sets the jitter. For control, use a hardware timer capture or a protocol with a timestamp.

### 31.6 Bench

**`ref31_can_2term.cir`** and **`ref31_can_1term.cir`** — a 5-section, 120 Ω ladder model of a CAN pair, 2 ns per section (10 ns total), 60 Ω source, 2 V step, 120 Ω at the far end, and optionally 120 Ω at the near end. Expected:

| Case | Peak at far end | Level at 80 ns |
|---|---:|---:|
| Two terminations | 1.162 V | 1.000 V |
| One termination | 1.552 V | 1.336 V |

The one-termination case launches 34% higher and rings more. The absolute values depend on the source and the ladder model; the ratio is the result. The bench is a single-ended equivalent of the differential pair; it shows the termination mismatch, not the transceiver's differential driver.

### 31.7 Bring-up checklist

1. Power off: measure 60 Ω across CANH-CANL at one end of the bus with both terminators installed. If it reads 120 Ω, one terminator is missing.
2. Check the transceiver's VIO and the MCU's logic level. Confirm the recessive level at the RX pin.
3. With the bus disconnected, use loopback to verify the controller's bit timing and the frame format.
4. Connect two nodes with a short cable. Run at 125 kbps, then 500 kbps, then 1 Mbps. Check the error counters.
5. Measure the differential waveform at the far end. Check the dominant/recessive levels, the rise time, and the ringing.
6. Add the actual stubs and connectors. Re-check the eye at the highest bit rate.
7. Inject a bus fault (short to ground, short to battery, open) and verify the transceiver's protection and the controller's bus-off behavior.
8. Check the common-mode choke's effect on the eye and the emissions.
9. Test the ground offset between nodes; compare with the transceiver's common-mode range.
10. Log the error counters over a long run and at temperature extremes.

### 31.8 Traps

- **One termination is a stub, not a bus.** A single 120 Ω resistor leaves the other end open; the reflection can corrupt the sample point at high speed.
- **Termination at every node is wrong.** A multi-drop bus has two ends, not one per node. Extra terminators load the driver and reduce the amplitude.
- **The transceiver's VIO is not a spare pin.** A 5 V transceiver with 3.3 V logic can misread the recessive level. Use the `/3` variant.
- **The common-mode choke can distort the differential signal.** Check the differential impedance and the eye at the target rate; a choke that is fine at 125 kbps can fail at 1 Mbps.
- **Bus-off is not a reset.** The controller needs 128×11 recessive bits to recover; a firmware reset that reinitializes the controller can lose frames and hide the cause.
- **The sample point is part of the bit rate.** Two nodes at the same bit rate but different sample points can fail at the ends of the bus. Use the protocol's recommended values.
- **The ESD rating is not a surge rating.** ±8 kV HBM is a handling spec; a field bus needs TVS and a common-mode choke.

### 31.9 Numericals

1. A CAN bus has two 120 Ω terminations and a 2.5 V dominant differential. What is the current and the power in each termination?
2. A 250 kbps bus uses 16 time quanta per bit. What is $t_q$? What is the sample point if it is at 14 tq?
3. What is the maximum stub length at 1 Mbps and at 5 Mbps by the $t_{bit}/10v$ rule?
4. A controller enters bus-off at 500 kbps. How long is the 128×11-bit recovery?
5. Why does a single 120 Ω termination increase the differential amplitude but make the bus less reliable?

**Answers.** (1) $I=2.5/60=41.7$ mA; each resistor sees 1.25 V, so $P=1.25^2/120=13$ mW; total 26 mW. (2) $t_q=1/(250k\times16)=250$ ns; 14 tq = 87.5%. (3) $1\,\mu$s/(10×2×10^8)=0.5 m, practical 0.3 m; at 5 Mbps, 0.1 m. (4) $1408/500k=2.816$ ms. (5) The load is 120 Ω instead of 60 Ω, so the launch amplitude rises, but the far end is not matched; the reflection returns to the sample point and the eye closes.

---

## 23 — Brushed DC motors and H-bridges

### 23.1 Why firmware cares

A brushed DC motor is the simplest actuator and the fastest way to learn the H-bridge contract. Firmware chooses the direction, the PWM duty, the coast/brake mode, and the current limit. The bridge sets the voltage drop, the flyback path, and the thermal limit. A firmware bug that turns on both sides of one leg destroys the bridge; a firmware bug that coasts when it should brake can overrun a mechanism.

The firmware questions are:

- What is the truth table for forward, reverse, coast, and brake?
- What PWM frequency keeps the current ripple and the audible noise acceptable?
- How does the current limit behave, and how is it reported?
- What is the stall current, and how long can the bridge survive it?
- How does the current decay in coast versus brake?

### 23.2 Reference circuit

- **DRV8871** — 3.6–45 V, 3.6 A peak, integrated H-bridge, current limit set by an external resistor, PWM input. Good for a single brushed motor up to about 2 A continuous with thermal margin.
- **TB6612FNG** — 15 V, 1.2 A continuous, 3.2 A peak, dual H-bridge. Good for small robots and two motors. It needs a 3.3 V logic supply and a separate motor supply.
- **Flyback diodes** — the DRV8871 and TB6612 include them; a discrete H-bridge needs external Schottky or body diodes.
- **Bulk capacitor** — at the motor supply, close to the bridge. The motor's inductance and the bridge's switching create a current loop; the bulk capacitor supplies the pulse.

```
        VM
        │
   ┌────┴────┐
   │         │
  S1        S3
   │         │
   M+───────M−
   │         │
  S2        S4
   │         │
  GND       GND
```

Forward: S1 and S4 on. Reverse: S3 and S2 on. Coast: all off (the current freewheels through the diodes). Brake: both low-side switches on (the motor is shorted through the low-side path).

### 23.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---|---|
| DRV8871 | Supply | 3.6–45 V | Motor supply; logic input 3.3/5 V |
| DRV8871 | Peak current | 3.6 A | Thermal and current-limit dependent |
| DRV8871 | $R_{DS(on)}$ | 565 mΩ total | Conduction loss at 2 A is about 2.3 W |
| DRV8871 | Current limit | Set by ILIM resistor | Check the datasheet curve; do not guess |
| TB6612FNG | Supply | 15 V max | 1.2 A continuous, 3.2 A peak |
| TB6612FNG | Logic | 3.3/5 V | Separate VCC and VM |
| TB6612FNG | Modes | CW/CCW/short brake/stop | Truth table in the datasheet |

The bridge's $R_{DS(on)}$ is the dominant loss at low speed and high current. At 2 A and 565 mΩ, the bridge dissipates 2.26 W; a SOT-23 or a small package cannot do that without copper. The current limit protects the motor and the bridge, but it does not remove the thermal problem.

### 23.4 Hand calculation

**PWM current ripple.** In a brushed motor driven by an H-bridge, the current ripple in continuous conduction is approximately

$\Delta I = \frac{V_M D(1-D)}{L f_{sw}},$

where $V_M$ is the motor supply, $D$ is the duty, $L$ is the motor inductance, and $f_{sw}$ is the PWM frequency. At 24 V, 1 mH, 20 kHz, and D=0.5:

$\Delta I = \frac{24(0.5)(0.5)}{1\times10^{-3}\times20\times10^{3}} = 0.30$ A.

The average current at 50% duty with a 5 Ω winding is $12/5=2.4$ A; the Lesson 23 bench gives 2.363 A mean and 0.303 A pp. The rough $V_MD/(Lf)$ formula ignores the off-time and is twice too high at 50% duty. At 10 kHz, the ripple doubles to 0.60 A; at 50 kHz, it falls to 0.12 A. The PWM frequency is a trade between ripple, switching loss, and audible noise. Above about 20 kHz, the motor is quiet; below 10 kHz, the ripple and the whine are obvious.

**Stall current.** At 12 V and a 2 Ω winding, the stall current is

$I_{stall} = \frac{12}{2} = 6$ A.

Set the current limit to 3 A for a 2 A continuous motor. The limit must be above the startup current but below the bridge's peak rating. The startup current is close to the stall current until the motor accelerates; a 3 A limit gives torque while protecting the bridge.

**Coast versus brake.** In a full H-bridge with all switches off, the current does not freewheel at a fixed 1.4 V diode drop. Two body diodes clamp the motor terminals to opposite bus rails, so the winding sees approximately $-(V_M+2V_f)$ plus its own $RI$ drop and returns energy to the bus. At 24 V, 1 mH, and 2.4 A:

$t_{coast} \approx \frac{L I}{V_M+2V_f} = \frac{1\times10^{-3}\times2.4}{24+1.4} = 94\ \mu\text{s}$

as a linear estimate. The full Lesson 23 bench gives a zero crossing at 80.5 µs (including winding resistance and diode behavior). A supply that cannot sink current will see the bus rise as the energy returns.

In brake, both low-side switches are on and the motor is shorted through the bridge. The decay is

$t_{brake} = \frac{L}{R+2R_{DS(on)}} = \frac{1\times10^{-3}}{5+0.04} = 198.4\ \mu\text{s},$

with the bench at 0.876 A at 200 µs and 0.193 A at 500 µs. Brake dissipates the winding energy in the winding and low-side switches. The old claim that brake stops the motor eight times faster than coast confuses current decay with mechanical stopping: at high bus voltage, all-off coast current decays faster, but once it reaches zero the motor coasts mechanically; brake keeps current/torque flowing through the shorted winding. Measure stopping time on the real mechanism with back-EMF and inertia.

**Conduction loss.** At 2 A and 565 mΩ:

$P = I^2 R = 2^2 \times 0.565 = 2.26$ W.

The package's thermal resistance and the copper area set the temperature rise. A 50°C rise at 2.26 W needs about 22°C/W; a small package on a minimal copper pad may not achieve it.

### 23.5 Firmware-visible behavior

- **Truth table.** For the DRV8871: IN1=1, IN2=0 forward; IN1=0, IN2=1 reverse; IN1=0, IN2=0 coast; IN1=1, IN2=1 brake. For the TB6612, the PWM pin and the two direction pins have a different table; read it. Do not assume the two parts are pin-compatible.
- **PWM on which pin.** Some bridges accept PWM on one input and a direction on the other; others need PWM on both or a separate PWM pin. A wrong combination can produce brake instead of coast.
- **Current limit.** The DRV8871's ILIM resistor sets the trip; the bridge regulates the current by chopping. The fault may not be reported; the firmware sees a lower current, not a flag. Measure the current and the temperature.
- **Startup.** A brushed motor draws the stall current at zero speed. Start with a low duty and ramp up, or use the current limit. A 100% duty step can trip the supply or the bridge.
- **Coasting and braking.** All-off coast lets current return to the bus through the body diodes; a supply that cannot sink current can be overvoltaged, especially with a high-inertia load. Low-side brake shorts the winding and dissipates the energy in the bridge. Add a clamp or brake resistor if the mechanism can back-drive the bus.
- **Direction changes.** Do not reverse the bridge while the motor is spinning at full speed; the current can exceed the limit and the bridge's SOA. Ramp down, brake, then reverse.

### 23.6 Bench

**`lesson23_hbridge_pwm.cir`**, **`lesson23_brake.cir`**, and **`lesson23_coast.cir`** — the full Lesson 23 benches. The PWM bench gives 2.3633 A mean and 0.303 A pp at D=0.5, matching the corrected volt-second ripple formula; the brake bench matches $\tau=198.4\,\mu$s; the all-off coast bench reaches zero at 80.5 µs and returns energy to the 24 V bus. See `EMBEDDED_LESSON23.md` for the netlists and analysis.

### 23.7 Bring-up checklist

1. With the motor disconnected, check the bridge's truth table with a resistive load and a scope. Verify forward, reverse, coast, and brake.
2. Measure the PWM frequency and the dead time at the bridge outputs. Check for overlap.
3. Connect a small motor and run at 10% duty. Measure the current and the speed.
4. Increase the duty slowly. Check the current limit and the bridge temperature.
5. Stall the motor briefly and verify the current limit. Do not hold the stall; the bridge will overheat.
6. Test coast and brake from the same speed. Measure the stopping time.
7. Reverse the direction at low speed, then at high speed. Verify the current limit and the supply voltage.
8. Check the bulk capacitor and the supply ripple at the bridge.
9. Thermal-check the bridge at rated load and at the maximum ambient.
10. Check the motor's flyback and the connector for arcing.

### 23.8 Traps

- **Shoot-through is not a firmware delay.** If both switches in a leg are on, the current is limited only by the bridge and the supply. Use a driver with shoot-through protection and a dead time.
- **Coast is not brake.** All-off coast lets current return to the bus through two body diodes; brake shorts the winding through the low sides. Current decay and mechanical stopping time are different questions; the energy path differs.
- **All-off coast can overvoltage the bus.** The winding energy returns to the DC link. A battery absorbs it; a bench supply may not. Add a clamp or brake resistor if the mechanism can back-drive the bus.
- **The current limit is not a thermal limit.** A bridge can regulate at 3 A and still overheat if the copper is inadequate. Check the thermal resistance.
- **The stall current is the startup current.** A brushed motor at zero speed has no back-EMF; the current is $V/R$. The bridge must survive it until the motor accelerates.
- **Coasting can overvoltage the supply.** All-off coast returns winding energy to the bus; a battery absorbs it, a bench supply may not. Low-side brake dissipates energy in the winding and switches instead. Add a clamp or brake resistor if the mechanism can back-drive the bus.
- **The bulk capacitor is part of the loop.** A small or distant capacitor lets the motor's switching current modulate the supply and the logic.
- **A reverse at full speed can destroy the bridge.** The current is limited by the supply and the motor, not by the PWM. Ramp down before reversing.

### 23.9 Numericals

1. A 24 V, 2 mH, 3 Ω motor is driven at 20 kHz, 60% duty. What is the current ripple? What is the average current?
2. A 12 V motor has a 1.5 Ω winding. What is the stall current? If the bridge's peak rating is 5 A, what current limit do you set?
3. A 1 mH motor carries 3 A on a 24 V bus. How long does it take to decay to 10% in all-off coast (body diodes, neglect R for the first estimate) and in brake (5 Ω winding, 20 mΩ bridge)? Which current decays faster, and where does the energy go?
4. A bridge has 565 mΩ total resistance and carries 2 A. What is the conduction loss? At 25°C/W, what is the temperature rise?
5. A 16 kHz PWM has a 0.6 A ripple at 50% duty. What is the ripple at 25 kHz?

**Answers.** (1) $\Delta I=24(0.6)(0.4)/(2\text{ mH}\times20\text{ kHz})=0.144$ A; average $=14.4/3=4.8$ A. The rough $V_MD/(Lf)$ gives 0.36 A, too high because it ignores the off-time. (2) $I_{stall}=12/1.5=8$ A; set the limit at 4 A for margin. (3) Brake $\tau=1\text{ mH}/5.04=0.198$ ms; 10% time $0.457$ ms. All-off coast on 24 V: $LI/(V_M+2V_f)\approx1\text{ mH}\times3/25.4=0.118$ ms linear, returning energy to the bus; the current decays faster than in brake. Brake dissipates in the winding/switches; mechanical stop time depends on inertia and back-EMF. (4) $P=4\times0.565=2.26$ W; $\Delta T=2.26\times25=56.5$°C. (5) $0.6\times16/25=0.384$ A.

---

## 25 — Stepper drives

### 25.1 Why firmware cares

A stepper driver is a current controller with a step interface. The firmware sets the microstep resolution, the current, the decay mode, and the step timing. The driver's chopper sets the current ripple and the audible noise. If the current is set too high, the motor overheats; too low, it loses torque and misses steps. If the decay mode is wrong, the current cannot follow the microstep waveform at high speed.

The firmware questions are:

- What is the full-step angle, and how many microsteps per revolution?
- How do I set the current, and what is the actual trip current?
- What is the maximum step rate, and how does it relate to torque?
- Which decay mode should I use at low and high speed?
- How do I reduce holding current without losing position?

### 25.2 Reference circuit

- **A4988** — 8–35 V, 2 A peak, 1/16 microstep, step/dir interface, internal chopper, current set by $V_{ref}$ and the sense resistor. The cheap, widely available module, but a legacy part and heavily cloned. It has no UART and no stall detection. For a new design, start with the TMC2209 and use the A4988 only when the board already has it.
- **TMC2209** — 4.75–29 V, 2 A RMS / 2.8 A peak, 1/256 microstep, UART, StealthChop (quiet) and SpreadCycle (high torque), StallGuard4 (sensorless stall detection), and coolStep. The modern choice when the firmware can configure it over UART.
- **Sense resistors** — on the module, typically 0.05–0.1 Ω. The current formula depends on the actual value; measure it or read the schematic.
- **Bulk capacitor** — at the motor supply, close to the driver. A stepper's phase inductance and the chopper create a current loop.

```
 MCU STEP ── A4988 ── 1A, 1B, 2A, 2B ── stepper
 MCU DIR  ──       ── VM, GND
 MCU EN   ──       ── Vref, microstep pins
```

### 25.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---|---|
| A4988 | Supply | 8–35 V | Motor supply; logic 3.3/5 V |
| A4988 | Peak current | 2 A | With proper cooling; 1 A continuous without a heatsink |
| A4988 | Microstep | 1/16 | Set by MS1/MS2/MS3 |
| A4988 | Current formula | $I_{trip}=V_{ref}/(8R_{sense})$ | Check the module's sense resistor |
| TMC2209 | Supply | 4.75–29 V | 2 A RMS / 2.8 A peak |
| TMC2209 | Microstep | 1/256 | UART or pins |
| TMC2209 | Features | StealthChop, SpreadCycle, StallGuard4 | Firmware configuration |

The A4988's current formula is the one that matters. A module with 0.1 Ω sense resistors and $V_{ref}=1.0$ V trips at 1.25 A. A module with 0.05 Ω trips at 2.5 A, which is above the A4988's rating; the same $V_{ref}$ can destroy the driver. Measure the sense resistor or read the module's schematic.

### 25.4 Hand calculation

**Current setting.** For the A4988:

$I_{trip} = \frac{V_{ref}}{8R_{sense}}.$

With $R_{sense}=0.1\,\Omega$ and $V_{ref}=1.0$ V:

$I_{trip} = \frac{1.0}{8\times0.1} = 1.25$ A.

For a 1.8 A motor with 0.05 Ω sense resistors:

$V_{ref} = 8\times0.05\times1.8 = 0.72$ V.

The trip current is the peak of the sine wave, not the RMS. The motor's rated current is usually per phase RMS; the peak is $\sqrt{2}$ times the RMS for a sinusoidal microstep waveform. Check the motor datasheet's definition. A 1.8 A RMS motor needs about 2.55 A peak, which may exceed the driver; use a larger driver or accept less torque.

**Microstep resolution.** A 1.8° motor has 200 full steps per revolution. At 1/16 microstep:

$N = 200\times16 = 3200$ microsteps/rev,

and the angle per microstep is

$\frac{360}{3200} = 0.1125^\circ.$

At 1/256:

$N = 200\times256 = 51{,}200,$

and the angle is $0.00703^\circ$. The resolution is not accuracy; the motor's step accuracy, the current waveform, and the load still limit the position.

**Step rate.** At 3200 microsteps/rev, a 10 kHz step rate gives

$\frac{10{,}000}{3200} = 3.125$ rev/s = 187.5 rpm.

At 300 rpm, the step rate is

$5\text{ rev/s}\times3200 = 16$ kHz.

The firmware's step timer must produce that rate without jitter; a timer interrupt at 16 kHz is a significant CPU load. Use a hardware timer with a DMA or a dedicated step generator.

**Chopper ripple.** The driver's chopper frequency and the motor inductance set the current ripple. For a buck-like chopper with continuous current and duty $D$:

$\Delta I_{pp} \approx \frac{V_M D(1-D)}{L f_{chop}}.$

The rough $V_M/(L f_{chop})$ estimate assumes the full bus is applied for the whole period and ignores duty. At 24 V, 2 mH, 30 kHz, and a locked-rotor 1.5 A target in a 1.5 Ω winding, the duty is about 0.095:

$\Delta I_{pp} = \frac{24(0.095)(0.905)}{2\times10^{-3}\times30\times10^{3}} = 34.4\ \text{mA},$

not 0.4 A. The full Lesson 25 bench gives 35.1 mA pp around 1.496 A. At speed, back-EMF raises the duty and the ripple grows; the chopper frequency and decay mode determine the audible noise and torque ripple.

**Decay modes.** Slow decay turns on both low-side switches during the off-time; the current circulates with a small resistive drop, so it decays slowly. Fast decay turns off both low-side switches and lets the current return through the body diodes; the current decays quickly. Mixed decay uses fast decay for the first part of the off-time and slow decay for the rest. Slow decay has lower ripple but poor high-speed current tracking; fast decay tracks better but has more ripple and noise.

### 25.5 Firmware-visible behavior

- **Step and direction timing.** The step pulse has a minimum width (about 1 µs for the A4988); the direction must be stable before the step edge (about 200 ns). Check the driver's timing diagram.
- **Microstep pins.** The A4988 latches MS1/MS2/MS3 at power-up or on change; the TMC2209 can set them by UART. Changing microstep resolution on the fly changes the position scale; do not do it while moving.
- **Enable and sleep.** The A4988's enable is active-low; sleep and reset are separate. The TMC2209 has an enable and a UART-controlled standby. Powering down the driver while the motor is moving loses position.
- **Hold current.** Reduce the current to 30–70% when the motor is stationary. The torque holding the load is proportional to the current; too low and the load slips.
- **Stall detection.** The TMC2209's StallGuard4 gives a load estimate without an encoder. It is not a limit switch; the threshold depends on speed, current, and motor. Calibrate it on the real mechanism.
- **Resonance.** A stepper can lose steps at certain speeds because of mechanical resonance. Microstepping, current, and acceleration profiles change the resonance. Test the full speed range.

### 25.6 Bench

**`lesson25_current_rise.cir`** and **`lesson25_chopper.cir`** — the full Lesson 25 benches. The current-rise bench crosses 1.5 A at 131.34 µs and reaches 8.405 A at 1 ms ($\tau=1.333$ ms); the slow-decay chopper gives a time-weighted 1.496 A mean and 35.1 mA pp at a 30 kHz chopper. See `EMBEDDED_LESSON25.md` for netlists and analysis.

### 25.7 Bring-up checklist

1. With the motor disconnected, set $V_{ref}$ and measure the driver's current-limit test point. Calculate the trip current from the actual sense resistor.
2. Connect the motor and run at a low step rate. Verify the direction and the microstep resolution.
3. Measure the phase current with a current probe. Check the peak and the ripple.
4. Increase the speed until the motor loses torque or stalls. Note the maximum step rate for the supply and the current.
5. Test the decay mode at low and high speed. Listen for the difference; measure the current waveform.
6. Test the hold current and the holding torque. Reduce the current and find the slip point.
7. Check the driver and motor temperature at rated current and at hold.
8. Test the enable, sleep, and reset pins. Verify the power-up state.
9. If using StallGuard, calibrate the threshold on the real mechanism.
10. Check the bulk capacitor and the supply ripple at the chopper frequency.

### 25.8 Traps

- **The current formula depends on the module's sense resistor.** A 0.05 Ω module and a 0.1 Ω module with the same $V_{ref}$ have a 2:1 current difference. Measure before connecting the motor.
- **The trip current is the peak, not the RMS.** A motor rated at 1.8 A RMS needs about 2.55 A peak; the driver may not be able to supply it.
- **Microstep resolution is not accuracy.** The motor's step accuracy, the current waveform, and the load set the real position error.
- **Slow decay does not track high-speed microsteps.** The current cannot fall fast enough; the waveform distorts and the torque drops. Use mixed or fast decay at high speed.
- **A stepper is not a servo.** There is no feedback; a missed step is invisible unless you add an encoder or StallGuard. Home the mechanism at startup.
- **Do not hot-plug the motor.** Disconnecting a phase while the current is flowing creates an inductive spike that can destroy the driver.
- **The holding current heats the motor.** A stationary stepper at full current is a heater. Reduce the hold current or disable the driver when the axis is idle.

### 25.9 Numericals

1. An A4988 module has 0.05 Ω sense resistors. What $V_{ref}$ gives a 1.8 A trip? What is the trip if $V_{ref}=1.0$ V?
2. A 1.8° motor is driven at 1/32 microstep. How many microsteps per revolution? What is the angle per microstep?
3. A 3200-microstep/rev drive runs at 300 rpm. What is the step rate?
4. A 24 V, 1 mH, 1 Ω motor is chopped at 30 kHz while holding 1.5 A locked rotor. Estimate the duty and the peak-to-peak ripple with the volt-second formula.
5. A motor is rated 1.8 A RMS per phase. What is the peak current for a sinusoidal microstep waveform?

**Answers.** (1) $V_{ref}=8\times0.05\times1.8=0.72$ V; at 1.0 V, $I=1.0/(8\times0.05)=2.5$ A, above the A4988's rating. (2) $200\times32=6400$; $360/6400=0.05625^\circ$. (3) $300/60\times3200=16$ kHz. (4) $D\approx RI/V_M=1.5/24=0.0625$; $\Delta I=24(0.0625)(0.9375)/(1\text{ mH}\times30\text{ kHz})=46.9$ mA. The rough $V_M/(Lf)=0.8$ A ignores duty. (5) $1.8\times\sqrt{2}=2.55$ A peak.

---

## 26 — Encoder, Hall, resolver, and position interfaces

### 26.1 Why firmware cares

Position is the feedback that turns a motor into a servo. The firmware decodes the encoder, counts the index, estimates the velocity, and aligns the Hall sensors. The hardware sets the differential levels, the termination, the cable, and the sensor's resolution. A noisy index or a missing termination shows up as a position glitch, a velocity spike, or a runaway.

The firmware questions are:

- How many counts per revolution, and what is the angle per count?
- What is the maximum count rate at the target speed?
- How do I find the index, and how do I align it to the mechanical zero?
- What is the termination, and what happens without it?
- How do I estimate velocity without excessive noise?

### 26.2 Reference circuit

Three common interfaces:

- **Incremental differential encoder (RS-422)** — A, A/, B, B/, Z, Z/. Use **AM26LV32IDR** (quad differential line receiver, 3.3 V, 32 MHz) or an equivalent. Order the active `IDR` grade; some DIP/SOIC grades are obsolete. Terminate the cable at the receiver with 100–120 Ω; bias the inputs if the encoder can be disconnected.
- **Magnetic absolute encoder (SPI)** — **AS5048A**, 14-bit, 0.0219° resolution, SPI. It gives an absolute angle at power-up; no homing is needed within one revolution. It is not a multi-turn absolute encoder.
- **Resolver** — an analog sin/cos sensor with an excitation winding. Use **AD2S1210** (resolver-to-digital, 10–16 bit) or a firmware-based demodulator. The resolver is rugged and works in harsh environments; the interface is more complex.

```
 encoder A/A/ ── AM26LV32 ── MCU timer
 encoder B/B/ ──           ── direction
 encoder Z/Z/ ──           ── index capture
```

For a single-ended encoder, use a differential receiver or a comparator at the MCU; do not run a single-ended 5 V signal over a long cable into a 3.3 V pin.

### 26.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---|---|
| AM26LV32 | Supply | 3.3 V | Quad differential line receiver |
| AM26LV32 | Input range | RS-422 | Check the common-mode range |
| AM26LV32 | Speed | 32 MHz | Cable and termination dependent |
| AS5048A | Resolution | 14 bit | 0.0219° per count |
| AS5048A | Interface | SPI | Absolute within one revolution |
| AS5048A | Accuracy | About 0.1°? | Check the datasheet; resolution is not accuracy |
| AD2S1210 | Resolution | 10–16 bit | Programmable |
| AD2S1210 | Excitation | 10–20 kHz | Check the resolver's transformation ratio |

The encoder's resolution is not its accuracy. A 14-bit magnetic encoder has 16,384 counts per revolution, but its accuracy may be ±0.1° or worse because of the magnet, the mounting, and the interpolation. The datasheet's accuracy number is the one that matters for position.

### 26.4 Hand calculation

**Quadrature resolution.** A 1000 pulse-per-revolution (PPR) encoder produces four counts per pulse with quadrature decoding:

$N = 1000\times4 = 4000$ counts/rev.

The angle per count is

$\frac{360}{4000} = 0.09^\circ.$

At 3000 rpm, the count rate is

$\frac{3000}{60}\times4000 = 200{,}000$ counts/s,

so the firmware has 5 µs per count. A timer capture or a dedicated quadrature decoder is required; polling at 1 kHz will miss counts.

**Sin/cos interpolation.** A 1 Vpp sin/cos signal with a 12-bit ADC and a 3.3 V reference has

$1\text{ LSB} = \frac{3.3}{4096} = 0.806\text{ mV}.$

The 2 Vpp (plus and minus) span is 2481 codes, so the angle resolution is

$\frac{360}{2481} = 0.145^\circ.$

The interpolation error, the offset, the gain mismatch, and the noise are larger than the quantization. Calibrate the sin/cos offset and gain if the position accuracy matters.

**Differential termination.** For a 100 Ω cable, terminate the receiver with 100 Ω across the differential pair. The driver sees 100 Ω; the signal is matched. With a 5 V differential driver, the current is 50 mA and the termination power is

$P = \frac{V^2}{R} = \frac{5^2}{100} = 0.25$ W.

Use a 0.25 W or larger resistor; a 0603 0.1 W part will drift or fail.

**Velocity estimate.** The velocity is the count difference over a fixed time:

$\omega = \frac{\Delta N}{N_{rev}\Delta t}.$

At 4000 counts/rev and a 1 ms window, one count is

$\frac{1}{4000\times0.001} = 0.25$ rev/s = 15 rpm.

The quantization is coarse at low speed; use a longer window at low speed and a shorter window at high speed, or a position-time measurement.

### 26.5 Firmware-visible behavior

- **Quadrature decoding.** Use the timer's quadrature mode if available; it handles the direction and the count in hardware. If you decode in software, handle the full 4× sequence and the illegal states.
- **Index.** The index pulse is once per revolution. Capture it with an input capture; use it to set the mechanical zero. The index can be noisy; filter it and require a valid A/B state.
- **Direction.** A/B swap reverses the count direction. Check the sign against the motor's positive direction before closing the loop.
- **Homing.** An absolute encoder gives the angle within one revolution; a multi-turn absolute encoder gives the shaft turns. An incremental encoder needs a homing routine at startup.
- **Hall alignment.** In a BLDC motor, the Hall states must be aligned with the back-EMF. A misaligned Hall table causes torque ripple and lost torque. Verify with a scope or a back-EMF measurement.
- **Cable and shield.** The encoder cable carries fast edges and low-level analog signals. Ground the shield at one end, keep the pair together, and separate it from the motor phases.

### 26.6 Bench

**`lesson26_encoder_terminated.cir`** and **`lesson26_encoder_open.cir`** — the full Lesson 26 transmission-line benches. With a 100 Ω termination the far end peaks at 5.721 V and settles to 4.545 V; unterminated it peaks at 10.310 V and rings with roughly 0.3–8.9 V swings. The residual terminated peak comes from the 10 pF receiver capacitance and the mismatched 10 Ω source. See `EMBEDDED_LESSON26.md` for netlists and analysis.

### 26.7 Bring-up checklist

1. Power off: check the encoder supply and the signal levels. Confirm the receiver's input range.
2. With the motor disconnected, turn the shaft by hand and count the A/B edges. Verify 4× decoding and the direction.
3. Capture the index pulse and compare it with the mechanical zero. Repeat over several revolutions.
4. Measure the A/B rise time and the overshoot at the receiver. Check the termination.
5. Run the motor at low speed and verify the count rate against the expected value.
6. Run at high speed and check for missed counts or illegal states.
7. Check the Hall states against the motor's back-EMF or the commutation table.
8. Inject noise on the motor phases and check the encoder signals for crosstalk.
9. Check the cable shield and the ground connection.
10. Log the position error over a long move; compare the encoder with an independent measurement.

### 26.8 Traps

- **Resolution is not accuracy.** A 14-bit encoder can have 0.1° accuracy; the extra bits are interpolation, not truth.
- **A single-ended encoder on a long cable is a noise antenna.** Use differential RS-422 and terminate at the receiver.
- **No termination means reflections.** A 100 Ω cable with a high-impedance receiver rings; the edges can double and the count can glitch.
- **The index is not a home switch.** It is once per revolution, not once per machine. The homing routine must find the index after the home switch.
- **A/B swap reverses the loop.** A positive command can become positive feedback. Check the sign before enabling the loop.
- **Hall placement is motor-specific.** A Hall table from another motor can run backward or lose torque. Align it on the bench.
- **The encoder cable is part of the motor cable bundle.** The PWM edges couple into the encoder; separate the cables and use shielded twisted pairs.

### 26.9 Numericals

1. A 2500 PPR encoder is decoded 4×. How many counts per revolution? What is the angle per count? At 2000 rpm, what is the count rate?
2. A 14-bit absolute encoder has how many counts per revolution? What is the angle per count?
3. A 100 Ω differential termination sees a 5 V differential signal. What is the current and the power?
4. A 1 Vpp sin/cos signal is sampled by a 12-bit, 3.3 V ADC. What is the approximate angle resolution?
5. A 4000-count/rev encoder is measured over a 1 ms window. What is the velocity quantization in rpm?

**Answers.** (1) $2500\times4=10{,}000$ counts/rev; $360/10{,}000=0.036^\circ$; $2000/60\times10{,}000=333{,}333$ counts/s. (2) $2^{14}=16{,}384$; $360/16{,}384=0.02197^\circ$. (3) $I=5/100=50$ mA; $P=5^2/100=0.25$ W. (4) 2 Vpp/0.806 mV = 2481 codes; $360/2481=0.145^\circ$. (5) One count in 1 ms is $1/(4000\times0.001)=0.25$ rev/s = 15 rpm.

---

## Closing — what this track does and does not cover

### What is deliberately not here

There are no compact reference notes for these lessons; each is covered by a full seven-part lesson:

- **27 — Power-stage layout, thermal, and current-sense routing.** Full lesson in `EMBEDDED_LESSON27.md` covers layout, thermal, and Kelvin current-sense routing.
- **28 — Precharge, inrush, braking, regen, fuses, contactors.** Full lesson in `EMBEDDED_LESSON28.md` covers system power design and contactor sequencing.
- **32 — USB, Ethernet, and connectors.** Full lesson in `EMBEDDED_LESSON32.md` covers USB PHY, magnetics, ESD protection, and connector design.
- **33 — System integration, grounding, shielding, EMC.** Full lesson in `EMBEDDED_LESSON33.md` covers system-level EMC, shield termination, and pre-compliance.
- **34 — Capstone.** Full lesson in `EMBEDDED_LESSON34.md` includes the integration-board capstone board, firmware, test plan, and fault-injection matrix.

### When to use the full lesson instead of a note

Use the full lesson when one of these is true:

1. You are designing the board, not integrating an existing one. Then the layout, thermal, and protection details matter, and the full lesson is the right depth.
2. The product is safety-critical or certified. Then the creepage, clearance, isolation lifetime, and fault response need the full treatment and a reviewer.
3. The off-the-shelf module does not exist or does not meet the requirement. Then you are doing power design, and the note is not enough.

If none of those is true, the note plus the datasheet plus the bench is the right depth. Full seven-part lessons are available for every lesson 21–35 (`EMBEDDED_LESSON21.md`–`EMBEDDED_LESSON35.md`); the nine notes in this file remain compact summaries.

### Part selection summary

| Function | First choice | Asia-source alternative | Do not substitute |
|---|---|---|---|
| Digital isolator | ISO7741 | Si8641, ADuM1411 | Do not use a plain optocoupler for a 10 Mbps SPI; its speed and PWD are different |
| Isolated DC-DC | DCP010505DBP | B0505S-1W, R1SE-0505 | Do not use a non-isolated buck and call it isolated |
| Post-regulator | TPS7A4901 | HT7333 (lower current), TPS7A4700 | Do not use an LDO whose minimum input is above the module's loaded output |
| Half-bridge driver | IRS21844 | LM5109B, UCC27714 | Do not use the NRND/EOL IR2110/IRS2110 or a clone in a new design; do not omit the bootstrap or charge pump |
| 3-phase driver | DRV8323 | DRV8353, STSPIN32F0 (DRV8305 is mature; lifecycle-check) | Do not use a driver whose current-sense common-mode range is below the bus |
| Brushed DC driver | DRV8871 | TB6612FNG (lower current) | Do not use a driver without current limit for a stalled motor |
| Stepper driver | TMC2209 | DRV8825, A4988 (legacy/clone) | Do not set $V_{ref}$ without checking the module's sense resistor |
| Current-sense amplifier | INA240 | INA181, INA282 | Do not use a low-side-only amplifier for an inline shunt |
| Comparator | TLV3201 | TLV3501 (faster), LM393 (slower) | Do not use an open-collector comparator without a pull-up |
| RS-485 transceiver | SN65HVD72 (3.3 V) | SN65HVD75, THVD1450, SN65HVD3082E (5 V) | Do not use a 5 V transceiver with 3.3 V logic without a level check; do not design in the obsolete SP3485 |
| CAN transceiver | TJA1051T/3 | SN65HVD230, MCP2551 | Do not use the 5 V logic variant on a 3.3 V MCU |
| Encoder receiver | AM26LV32 | DS26LV32, 26C32 | Do not use a single-ended input for a long cable |
| Magnetic encoder | AS5048A | AS5600 (12-bit, I²C) | Do not assume 14-bit resolution means 14-bit accuracy |

### Bench index

| Bench | What it shows | Key result |
|---|---|---|
| `ref21_cmti.cir` | Barrier capacitance and common-mode current | 0.522 V, 52.2 mA, 130.4 V bounce |
| `ref21_leakage.cir` | Insulation resistance versus barrier capacitance | 303 MΩ at 50 Hz, 15.9 kΩ at 1 MHz |
| `ref21_leakage_10m.cir` | Failed 10 MΩ insulation, 10 pF barrier | 9.995 MΩ at 50 Hz, 8.467 MΩ at 1 kHz, 15.915 kΩ at 1 MHz |
| `ref21_isolated_supply.cir` | Module droop and LDO regulation | 4.630/4.260 V raw, 3.2966/3.2926 V LDO |
| `ref22_deadtime.cir` | Shoot-through with no dead time | 26.48 A first-edge peak; 73.72 A later LC peak |
| `ref22_deadtime_300n.cir` | Dead time removes the shoot-through | 0.594 A first edge; 1.463 A later LC peak |
| `ref24_shunt_95.cir` | Low-side shunt window at high duty | 2.200 µs on-time, 22.641 V phase average |
| `ref24_shunt_10.cir` | Low-side shunt window at low duty | 44.7 µs on-time, 2.252 V phase average |
| `ref29_trip.cir` | Blanking rejects a noise spike | False trip without RC; trip at 11.095 µs with RC |
| `ref30_rs485_bias.cir` | Bias versus termination | 0.4017/0.2103 V for 680 Ω; 0.6609/0.3555 V for 390 Ω |
| `ref31_can_2term.cir` | Matched CAN termination | 1.162 V peak, 1.000 V at 80 ns |
| `ref31_can_1term.cir` | One termination | 1.552 V peak, 1.336 V at 80 ns |

The numbers are checkpoints, not guarantees. Run the bench, inspect the operating-point printout (or a redirected `.log`), and compare the shape before comparing the last digit. Full Lessons 21–35 add validated benches with figures, editable schematics, and extracted netlist snapshots; see `EMBEDDED_LESSON21.md` through `EMBEDDED_LESSON35.md` and `embedded_sim/README.md`.

### A last word on scope

The goal of this track is not to make you a power-electronics designer. It is to make you the firmware engineer who can read the schematic, set the registers, recognize the failure mode, and ask the hardware engineer the right question. That is a real skill, and it is enough for the integration role. When the job changes to designing the board, the full lessons are there.

### Further reading

Free external resources that support this reference track:

- [TI Precision Labs](https://www.ti.com/en-us/design-development/educational-resources/video/series/precision-labs) — comparator/op-amp, ADC, current-sense, power, and ESD modules for Lessons 21–29.
- [MIT OCW 6.622 Power Electronics](https://ocw.mit.edu/courses/6-622-power-electronics-spring-2023/) — converter and power-stage theory for Lessons 21–28.
- [Rick Hartley — How to Achieve Proper Grounding](https://resources.altium.com/p/us-how-to-achieve-proper-grounding-rick-hartley-expert-live-training) — return paths, plane splits, and EMI for Lessons 24, 27, and 33.
- [Eric Bogatin's signal-integrity videos](https://www.colorado.edu/faculty/bogatin/youtube-videos) — transmission lines, crosstalk, and return paths for Lessons 26 and 30–31.
- [Robert Feranec / FEDEVEL](https://www.youtube.com/@RobertFeranec) — practical board design, layout, and bring-up.
- [Phil's Lab](https://www.youtube.com/@PhilsLab) — mixed-signal MCU, USB, power, and KiCad design videos for the integration and capstone work.









