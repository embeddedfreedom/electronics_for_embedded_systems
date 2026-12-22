# Embedded Hardware & PCB Engineering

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


This folder is the new embedded/PCB course. The target is an embedded hardware engineer who can design, lay out, bring up, and debug a mixed-signal MCU board with protected I/O, sensors, communications, and a motor or power stage—not an analog IC designer. The old analog slow-burn files remain in the parent folder for reference; they are not the main path.

## Files

| File | What it is |
|---|---|
| `EMBEDDED_PLAN.md` | Full course map through Lesson 34, plus the PCB playbook, safety rules, learning guide, the Path A/Path B split, and the nine-lesson firmware/integration path. |
| `EMBEDDED_LESSON1.md` | The analog reality of a digital pin: Ohm's law, dividers, Thevenin, logic margins, LED and ADC examples. |
| `EMBEDDED_LESSON2.md` | R, L, C, impedance, RC/RL, rise time, bandwidth, decoupling, ESL. |
| `EMBEDDED_LESSON3.md` | PCB copper, current capacity, thermal, return paths, ground bounce, loop inductance. |
| `EMBEDDED_LESSON4.md` | Transmission lines, reflections, termination, 50 Ω microstrip, crosstalk, stubs. |
| `EMBEDDED_LESSON5.md` | Crystals, load capacitance, ESR, drive level, startup, ppm, clock layout. |
| `EMBEDDED_LESSON6.md` | Diodes, BJTs, and MOSFETs as switches: relay flyback, saturation, gate drive, thermal, SOA. |
| `EMBEDDED_LESSON7.md` | Op-amps and comparators: gain, GBW, slew, offset, noise, hysteresis, trip delay. |
| `EMBEDDED_LESSON8.md` | Power delivery: target impedance, decoupling, anti-resonance, bulk ESR, plane capacitance. |
| `EMBEDDED_LESSON9.md` | Stubs, via resonance, crosstalk, differential pairs, 3W spacing, length matching. |
| `EMBEDDED_LESSON10.md` | EMC, ESD, TVS loop inductance, creepage/clearance, stackup, DFM, pre-fab checklist. |
| `EMBEDDED_LESSON11.md` | Power input: reverse polarity, inrush and hot-plug, TVS/fuse/PTC coordination, connector and copper. |
| `EMBEDDED_LESSON12.md` | Linear regulators: pass element, dropout, loop stability, output-capacitor derating, PSRR, reference and thermal budget. |
| `EMBEDDED_LESSON13.md` | Switched-mode supplies: buck/boost duty and ripple, inductor saturation, ESR, RHP zero, hot loop, losses. |
| `EMBEDDED_LESSON14.md` | MCU minimum system: power domains, crystal load caps, reset/BOR, boot straps, debug port, VCAP. |
| `EMBEDDED_LESSON15.md` | ADC contract: resolution vs accuracy, INL/DNL, reference, sampling settling, kickback, aliasing, error budget. |
| `EMBEDDED_LESSON16.md` | Sensor front ends: bridge and in-amp, CMRR, bias current, anti-alias filters, ADC interface. |
| `EMBEDDED_LESSON17.md` | Current sensing: shunts, high/low side, difference amplifier, CMRR, Kelvin layout, offset and TCR. |
| `EMBEDDED_LESSON18.md` | Relays and inductive loads: flyback/Zener clamps, low-side gate drive, gate charge, switching loss, thermal. |
| `EMBEDDED_LESSON19.md` | Digital interfaces: I²C bus capacitance, SPI series damping, level translation, clamp current, ESD protection. |
| `EMBEDDED_LESSON20.md` | Bring-up and debug: current-limited startup, fault injection, probe loading, scope technique, EMC pre-compliance. |
| `PCB_COMPONENT_MATH.md` | Formula card for resistors, capacitors, inductors, diodes, transistors, op-amps, crystals, LDOs, converters, isolation, transmission lines, thermal, fuses, traces, vias. |
| `BOM.md` | Firmware-boundary parts and sourcing guide: two buying waves, modules, substitutions, counterfeit checks, budgets, a per-lesson build map, and later specialization options. |
| `EMBEDDED_REFERENCE_21-33.md` | Reference track for the nine specialization notes (21, 22, 23, 24, 25, 26, 29, 30, 31): isolation, gate drive, motor drives, trip logic, RS-485, and CAN, with a track map and bench index. |
| `EMBEDDED_AUDIT.md` | Lessons 1–20 practicality and sourcing audit: lifecycle status, Asia sources, substitutes, do-not-substitute table, counterfeit checks, and budget validation. Does not replace `BOM.md`. |
| `embedded_sim/` | Validated ngspice netlists for Lessons 1–20 and the twelve reference-track benches. Each `.cir` writes its data file and a `.log`. |

## Run the simulations

```bash
cd embedded_sim
ngspice -b lesson01_led.cir
ngspice -b lesson02_rc.cir
ngspice -b lesson03_ground_bounce.cir
ngspice -b lesson04_tline.cir
ngspice -b lesson05_crystal.cir
ngspice -b lesson06_relay.cir
ngspice -b lesson07_opamp.cir
ngspice -b lesson08_pdn.cir
ngspice -b lesson09_stub.cir
ngspice -b lesson10_esd_15n.cir
ngspice -b lesson11_inrush.cir
ngspice -b lesson12_ldo_dc.cir
ngspice -b lesson13_buck.cir
ngspice -b lesson14_reset.cir
ngspice -b lesson15_sample_10k.cir
ngspice -b lesson16_bridge.cir
ngspice -b lesson17_shunt.cir
ngspice -b lesson18_gate_edge.cir
ngspice -b lesson19_i2c_2k2.cir
ngspice -b lesson20_startup_cc.cir
```

Or run every netlist:

```bash
cd embedded_sim
for f in *.cir; do ngspice -b "$f" > "${f%.cir}.log" 2>&1; done
```

The reference-track benches use the same convention; their expected values are in `embedded_sim/README.md`.

## Reference checkpoints

| Lesson | Check | Reference |
|---|---|---|
| 1 | LED current at 3.3 V, 220 Ω | 6.190 mA |
| 1 | Divider unloaded / with 1 µA | 3.17647 V / 3.17393 V |
| 2 | RC $\tau$, 10–90% $t_r$ | 100 ns, 219.7 ns |
| 2 | RC $f_{-3\,\text{dB}}$ | 1.5915 MHz |
| 2 | Bypass droop, 5 nH / 0.5 nH | 0.557 V / 0.259 V |
| 3 | 2 A trace drop, 19.66 mΩ | 39.32 mV |
| 3 | Ground bounce, 5 nH / 0.5 nH / 20 nH | 0.500 V / 0.050 V / 2.00 V |
| 4 | 10 Ω source, open line peak | 1.667 V (66.7% overshoot) |
| 4 | 50 Ω source, open line | 1.000 V, no overshoot |
| 5 | Crystal $f_s$ / $f_p$ | 7.9978 MHz / 8.0295 MHz |
| 5 | Loaded $f_L$ at 10 pF / 10.5 pF | 8.008625 MHz / 8.0082875 MHz |
| 6 | Relay $I_C$, $V_{CE}$, forced beta | 117.77 mA, 0.222 V, 10.9 |
| 6 | Relay flyback peak / no-diode peak | 12.973 V / 4760 V (model) |
| 6 | MOSFET $R_{DS(on)}$ at 10 V / 3.3 V | 66.7 mΩ / 156.5 mΩ |
| 7 | Non-inverting gain, $f_{-3\,\text{dB}}$, rise | 9.9984, 100 kHz, 3.49 µs |
| 7 | Comparator thresholds / hysteresis | 1.8146 V / 1.4844 V / 0.3302 V |
| 8 | Single pair AC peak / transient droop | 1.055 Ω at 10.12 MHz / −0.410 V |
| 8 | 4× ceramic AC peak / transient droop | 0.602 Ω at 5.56 MHz / −0.121 V |
| 8 | Damped bulk max / transient droop | 0.1797 Ω at 100 kHz / −0.121 V (passes 0.2 Ω) |
| 9 | Stub notch / $S_{21}$ at 1 GHz | 2.497 GHz / −0.539 dB |
| 9 | Via stub 5 mm / differential $Z$ at $s/h=3$ | 8.3 GHz / 96.6 Ω |
| 10 | TVS clamp at 30 A | 8.100 V |
| 10 | ESD pin peak, 1.5 / 15 / 50 nH | 53.09 V / 458.05 V / 1507.95 V |
| 10 | TVS energy, 60 ns | 14.8 µJ |

### Lessons 11–20

| Lesson | Check | Reference |
|---|---|---|
| 11 | Inrush peak / $I^2t$, 0.1 Ω cable | 105.76 A / 0.192 A²s |
| 11 | Low-resistance cable peak / $I^2t$ | 161.17 A / 0.480 A²s |
| 11 | NTC-limited peak / $I^2t$ | 4.74 A / 0.0057 A²s |
| 11 | Hot-plug board peak / TVS clamp | 34.869 V / 33.584 V at 12.44 A |
| 11 | Reverse PMOS at −24 V / +24 V | blocks / 23.93 V, −2.393 A |
| 12 | LDO output at 0 A / 0.1 A | 3.3172 V / 3.3163 V |
| 12 | Load regulation / dropout at 0.1 A | 0.9 mV per 0.1 A / 94 mV |
| 12 | 10 µF / 3 µF load-step droop | 20.8 mV / 40.0 mV |
| 12 | PSRR at 1 kHz / 100 kHz / 1 MHz | −49.72 / −19.05 / −28.00 dB |
| 13 | Buck $V_{out}$ / ripple / peak | 5.0757 V / 16.8 mV / 2.448 A |
| 13 | 2.2 µH ripple / peak | 3.79 A / 3.937 A |
| 13 | Boost $V_{out}$ / ripple | 11.9475 V / 51.5 mV |
| 14 | Reset to 1 V / recovery from release | 0.3611 ms / 0.3602 ms |
| 14 | VCAP droop, 2.2 µF / 1 µF | 39.55 mV / 64.95 mV |
| 15 | Sampling error, 10 kΩ / 100 kΩ | 0.829 mV (1.03 LSB) / 1.435 V |
| 15 | Kickback droop into 100 nF | 0.396 mV |
| 15 | Time-domain / FFT SNR | 75.39 dB / 72.45 dB (11.74 ENOB) |
| 16 | Bridge output at $\Delta R=0.7\,\Omega$ | 0.4995 V |
| 16 | 2nd-order / 1st-order at 10 kHz | −35.98 dB / −20.03 dB |
| 17 | Shunt output at 10 A / 1% mismatch | 4.9879 V / 4.5666 V |
| 17 | Mismatch at 0 A / Kelvin ratio | −0.4708 V / 2.0 |
| 18 | Diode clamp / Zener clamp peak | 24.414 V / 61.496 V |
| 18 | Gate turn-on, 10 Ω / 100 Ω | 2.7 ns / 25.9 ns |
| 18 | Gate turn-off, 10 Ω / 100 Ω | 274.6 ns / 181.8 ns |
| 19 | I²C rise, 4.7 k/100 p / 2.2 k/100 p / 2.2 k/400 p | 398 / 187 / 745 ns |
| 19 | SPI overshoot, no series / 33 Ω | +2.793 V / +0.291 V |
| 19 | Clamp current, 100 Ω / 1 kΩ | 14.26 mA / 1.50 mA |
| 20 | Startup peak, ideal / 1 A limit | 33.4 A / 1.00 A |
| 20 | Time to 4.5 V, ideal / 1 A limit | 0.030 ms / 0.596 ms |
| 20 | Short current, no R / 100 Ω | 131.9 mA / 26.4 mA |
| 20 | Probe response at 1 MHz / 10 MHz | −16.10 dB / −35.96 dB |
| 20 | Input filter 500 kHz reduction | 0.85 A → 23.8 mA (≈31 dB) |

## Current status

Lessons 1–20 are written and their netlists are validated with ngspice 36 at 27 °C. This completes Block 2 (the embedded board core).

The continuation in `EMBEDDED_PLAN.md` is:

- **Lessons 21–28** — isolation, high-side/3-phase gate drive, brushed DC, BLDC/PMSM, steppers, encoders, power-stage layout, and precharge/braking.
- **Lessons 29–33** — trip logic, UART/RS-485/Modbus, CAN/CAN FD, USB/Ethernet/connectors, and system integration.
- **Lesson 34** — capstone.

## Path A vs Path B

`EMBEDDED_PLAN.md` §11.0 defines two routes through the same material; §11.11 is the full Path B plan. Path A is the current default.

| | Path A — integration reference | Path B — full design course |
|---|---|---|
| Audience | Firmware/integration engineer | Embedded hardware designer |
| Lessons 1–20 | Full, seven-part | Full, seven-part |
| Lessons 21–33 | Nine reference notes: 21, 22, 23, 24, 25, 26, 29, 30, 31 | Full seven-part lessons, all 21–33 |
| Skipped | 27, 28, 32, 33; no Lesson 34 | None |
| Artifact | Reference track, audit, and the Path A integration board | Fourteen full lessons plus the Lesson 34 capstone |

Choose A for “make the firmware work on this board”; choose B for “design the board and own layout, thermal, EMC, and safety.” Path A does not delete Path B; it defers it. A single reference note can be upgraded to a full lesson when a project needs that block.

## Reference track 21–33

Path A keeps Lessons 1–20 as the full seven-part core; Lessons 21–33 are a short reference track for firmware and integration work. Nine notes are written: **21, 22, 23, 24, 25, 26, 29, 30, 31**. Notes 27, 28, 32, and 33 are deliberately skipped; the closing section of `EMBEDDED_REFERENCE_21-33.md` explains when to upgrade one to a full lesson.

Twelve mechanism decks in six topic areas are in `embedded_sim/`: isolation (4), dead time (2), shunt window (2), trip blanking (1), RS-485 bias (1), and CAN termination (2). The values are checkpoints, not production guarantees.

The 1–20 practicality and sourcing audit is in `EMBEDDED_AUDIT.md`; it does not replace `BOM.md`.

The firmware/integration path in section 11 is an additional study scope; it does not remove Lessons 21–34 from the course.

The course map in `EMBEDDED_PLAN.md` is the authority; this file is the index.
