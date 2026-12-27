# Electronics for Embedded Systems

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

This folder is the new embedded/PCB course. The target is an embedded hardware engineer who can design, lay out, bring up, and debug a mixed-signal MCU board with protected I/O, sensors, communications, and a motor or power stage—not an analog IC designer. The old analog slow-burn files remain in the sibling `../analog_electronics_design/` folder for reference; they are not the main path.

## Prerequisites

- **Just reading / browsing (`index.html`, `lessons/`, `figures/`, `graphs/`):** No extra tools required — open in any browser or Markdown viewer.
- **Running simulations (`embedded_sim/`, `netlist/`):** `ngspice` (validated with ngspice 36 at 27 °C).
- **Regenerating oscilloscope plots (`graphs/generate_scope_graphs.py`):** Python 3, `numpy`, `matplotlib`, and `ngspice` (see `graphs/README.md` for manual single-graph steps too).
- **Editing / re-rendering `.asc` schematics (optional):** `aiSPICE` or `LTspice` (see `schematics/SCHEMATIC_CONVERSION.md`).

Example install on Debian/Ubuntu:

```bash
sudo apt install ngspice python3-numpy python3-matplotlib
```

## Files

| File                                  | What it is                                                                                                                                                                                                                                       |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `index.html`                          | Standalone interactive circuit & simulation atlas webpage (35-lesson searchable/filterable index, 88 schematic plates with lightbox, checkpoints, Path A/B overview, and local links). Keyword search spans all lessons and clears stale track/path filters; track and path filters can then narrow the results.                                       |
| `lessons/EMBEDDED_PLAN.md`            | Full course map through Lesson 35, plus the PCB playbook, safety rules, learning guide, §12 circuit-intuition training manual (with companion analog-course references), the Path A/Path B split, and the nine-lesson firmware/integration path. |
| `lessons/EMBEDDED_LESSON1.md`         | The analog reality of a digital pin: Ohm's law, dividers, Thevenin, logic margins, LED and ADC examples.                                                                                                                                         |
| `lessons/EMBEDDED_LESSON2.md`         | R, L, C, impedance, RC/RL, rise time, bandwidth, decoupling, ESL.                                                                                                                                                                                |
| `lessons/EMBEDDED_LESSON3.md`         | PCB copper, current capacity, thermal, return paths, ground bounce, loop inductance.                                                                                                                                                             |
| `lessons/EMBEDDED_LESSON4.md`         | Transmission lines, reflections, termination, 50 Ω microstrip, crosstalk, stubs.                                                                                                                                                                 |
| `lessons/EMBEDDED_LESSON5.md`         | Crystals, load capacitance, ESR, drive level, startup, ppm, clock layout.                                                                                                                                                                        |
| `lessons/EMBEDDED_LESSON6.md`         | Diodes, BJTs, and MOSFETs as switches: relay flyback, saturation, gate drive, thermal, SOA.                                                                                                                                                      |
| `lessons/EMBEDDED_LESSON7.md`         | Op-amps and comparators: gain, GBW, slew, offset, noise, hysteresis, trip delay.                                                                                                                                                                 |
| `lessons/EMBEDDED_LESSON8.md`         | Power delivery: target impedance, decoupling, anti-resonance, bulk ESR, plane capacitance.                                                                                                                                                       |
| `lessons/EMBEDDED_LESSON9.md`         | Stubs, via resonance, crosstalk, differential pairs, 3W spacing, length matching.                                                                                                                                                                |
| `lessons/EMBEDDED_LESSON10.md`        | EMC, ESD, TVS loop inductance, creepage/clearance, stackup, DFM, pre-fab checklist.                                                                                                                                                              |
| `lessons/EMBEDDED_LESSON11.md`        | Power input: reverse polarity, inrush and hot-plug, TVS/fuse/PTC coordination, connector and copper.                                                                                                                                             |
| `lessons/EMBEDDED_LESSON12.md`        | Linear regulators: pass element, dropout, loop stability, output-capacitor derating, PSRR, reference and thermal budget.                                                                                                                         |
| `lessons/EMBEDDED_LESSON13.md`        | Switched-mode supplies: buck/boost duty and ripple, inductor saturation, ESR, RHP zero, hot loop, losses.                                                                                                                                        |
| `lessons/EMBEDDED_LESSON14.md`        | MCU minimum system: power domains, crystal load caps, reset/BOR, boot straps, debug port, VCAP.                                                                                                                                                  |
| `lessons/EMBEDDED_LESSON15.md`        | ADC contract: resolution vs accuracy, INL/DNL, reference, sampling settling, kickback, aliasing, error budget.                                                                                                                                   |
| `lessons/EMBEDDED_LESSON16.md`        | Sensor front ends: bridge and in-amp, CMRR, bias current, anti-alias filters, ADC interface.                                                                                                                                                     |
| `lessons/EMBEDDED_LESSON17.md`        | Current sensing: shunts, high/low side, difference amplifier, CMRR, Kelvin layout, offset and TCR.                                                                                                                                               |
| `lessons/EMBEDDED_LESSON18.md`        | Relays and inductive loads: flyback/Zener clamps, low-side gate drive, gate charge, switching loss, thermal.                                                                                                                                     |
| `lessons/EMBEDDED_LESSON19.md`        | Digital interfaces: I²C bus capacitance, SPI series damping, level translation, clamp current, ESD protection.                                                                                                                                   |
| `lessons/EMBEDDED_LESSON20.md`        | Bring-up and debug: current-limited startup, fault injection, probe loading, scope technique, EMC pre-compliance.                                                                                                                                |
| `lessons/EMBEDDED_LESSON21.md`        | Galvanic isolation and isolated supplies: barrier capacitance, CMTI, leakage, isolated module droop, timing, flyback ripple.                                                                                                                     |
| `lessons/EMBEDDED_LESSON22.md`        | High-side and 3-phase gate drive: bootstrap, dead time, shoot-through, negative transients, UVLO, gate-drive power.                                                                                                                              |
| `lessons/EMBEDDED_LESSON23.md`        | Brushed DC motors and H-bridges: PWM ripple, stall/current limit, brake, coast, body-diode energy return, thermal.                                                                                                                               |
| `lessons/EMBEDDED_LESSON24.md`        | BLDC/PMSM and the 3-phase inverter: six-step, FOC hardware, center-aligned PWM, low-side shunt window, current scaling.                                                                                                                          |
| `lessons/EMBEDDED_LESSON25.md`        | Stepper drives: chopper current control, slow/fast/mixed decay, microstepping, step rate, resonance, current setting.                                                                                                                            |
| `lessons/EMBEDDED_LESSON26.md`        | Encoder, Hall, resolver, and position interfaces: quadrature, RS-422 termination, sin/cos and resolver angle extraction, velocity.                                                                                                               |
| `lessons/EMBEDDED_LESSON27.md`        | Power-stage layout, thermal, and current-sense routing: DC link, bus caps, loop inductance, Kelvin sense, thermal vias, EMI.                                                                                                                     |
| `lessons/EMBEDDED_LESSON28.md`        | Precharge, inrush, braking, regen, fuses, contactors: DC-link protection and contactor sequencing around the inverter.                                                                                                                           |
| `lessons/EMBEDDED_LESSON29.md`        | Comparator overcurrent, desaturation, and trip logic: hardware shutdown before firmware can react; blanking and hysteresis.                                                                                                                      |
| `lessons/EMBEDDED_LESSON30.md`        | UART, RS-485, Modbus: termination, bias, ground offset, protection, and fail-safe.                                                                                                                                                               |
| `lessons/EMBEDDED_LESSON31.md`        | CAN and CAN FD: differential bus, termination, common mode, bit timing, transceiver choice, fault confinement.                                                                                                                                   |
| `lessons/EMBEDDED_LESSON32.md`        | USB, Ethernet, and connector design: impedance, magnetics, ESD, shielding, and the return path through connectors.                                                                                                                               |
| `lessons/EMBEDDED_LESSON33.md`        | System integration: grounding, shielding, filters, EMC, bring-up: make the whole board quiet, testable, and debuggable.                                                                                                                          |
| `lessons/EMBEDDED_LESSON34.md`        | Capstone: isolated MCU-based motor-drive interface — requirements, schematic, power input, current sense, gate drive, isolation, trip chain, thermal, test plan, fault-injection matrix.                                                         |
| `lessons/EMBEDDED_LESSON35.md`        | Capstone: USB-C powered STM32F411CEU6 handheld controller board — 4-layer stackup, schematic, BOM, power ORing, USB-C/USB FS, OLED I²C, encoder/buttons, firmware contract, bring-up tests, fault-injection matrix.                              |
| `lessons/PCB_COMPONENT_MATH.md`       | Formula card for resistors, capacitors, inductors, diodes, transistors, op-amps, crystals, LDOs, converters, isolation, transmission lines, thermal, fuses, traces, vias.                                                                        |
| `netlist/BOM.md`                      | Firmware-boundary parts and sourcing guide: two buying waves, modules, substitutions, counterfeit checks, budgets, a per-lesson build map, and later specialization options.                                                                     |
| `lessons/EMBEDDED_REFERENCE_21-33.md` | Reference track for the nine specialization notes (21, 22, 23, 24, 25, 26, 29, 30, 31): isolation, gate drive, motor drives, trip logic, RS-485, and CAN, with a track map and bench index.                                                      |
| `lessons/EMBEDDED_AUDIT.md`           | Lessons 1–20 practicality and sourcing audit: lifecycle status, Asia sources, substitutes, do-not-substitute table, counterfeit checks, and budget validation. Does not replace `netlist/BOM.md`.                                                |
| `schematics/SCHEMATIC_CONVERSION.md`  | aiSPICE netlist-to-schematic-to-PNG conversion procedure and roundtrip verification notes.                                                                                                                                                       |
| `lessons/NETWORK_AND_LINES_THEORY.md` | Network and transmission-line prerequisite reference.                                                                                                                                                                                            |
| `embedded_sim/`                       | 146 validated ngspice netlists total: Lessons 1–35 plus the twelve reference-track benches. 145 emit `wrdata` `.txt` files (`lesson16_bridge_zero.cir` prints its operating point only); redirect stdout/stderr as in the loop below to save `.log` files. Expected values are in `embedded_sim/README.md`.                                                                         |
| `netlist/`                            | 80 standalone `.cir` files extracted from the lesson netlist blocks, with `netlist/README.md` and `netlist/BOM.md`.                                                                                                                              |
| `figures/`                            | 88 rendered schematic PNGs (Lessons 1–35), with `figures/README.md`.                                                                                                                                                                             |
| `graphs/`                             | 146 dark oscilloscope plots (143 waveform PNGs + 3 operating-point bar charts) from 145 of the 146 `embedded_sim/` benches that emit `wrdata` (`lesson02_rc.cir` emits two plots; `lesson16_bridge_zero.cir` has no `wrdata`), with `graphs/generate_scope_graphs.py` and `graphs/README.md`.                                                                    |
| `schematics/`                         | 88 editable aiSPICE `.asc` circuit sources corresponding to the rendered schematic PNGs, with `schematics/README.md` and `schematics/SCHEMATIC_CONVERSION.md`.                                                                                   |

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
ngspice -b lesson21_cmti_3p.cir
ngspice -b lesson22_deadtime_300n.cir
ngspice -b lesson23_hbridge_pwm.cir
ngspice -b lesson24_shunt_95.cir
ngspice -b lesson25_chopper.cir
ngspice -b lesson26_encoder_terminated.cir
ngspice -b lesson27_hot_loop.cir
ngspice -b lesson27_hot_loop_2n.cir
ngspice -b lesson27_kelvin.cir
ngspice -b lesson28_precharge.cir
ngspice -b lesson28_precharge_direct.cir
ngspice -b lesson28_brake_chopper.cir
ngspice -b lesson29_trip.cir
ngspice -b lesson29_desat.cir
ngspice -b lesson30_rs485_bias.cir
ngspice -b lesson30_rs485_de.cir
ngspice -b lesson31_can_2term.cir
ngspice -b lesson31_can_1term.cir
ngspice -b lesson32_usb_esd.cir
ngspice -b lesson32_bob_smith.cir
ngspice -b lesson33_cm_filter.cir
ngspice -b lesson33_shield_pigtail.cir
ngspice -b lesson34_dc_link.cir
ngspice -b lesson34_trip_chain.cir
ngspice -b lesson35_power_or.cir
ngspice -b lesson35_usb_c.cir
ngspice -b lesson35_ldo.cir
ngspice -b lesson35_oled_i2c.cir
ngspice -b lesson35_encoder_debounce.cir
```

Lessons 21–26 also include variant benches (`lesson21_cmti_*.cir`, `lesson21_leakage*.cir`, `lesson21_isolator_*.cir`, `lesson21_isolated_supply.cir`, `lesson21_flyback_ripple.cir`, `lesson22_bootstrap.cir`, `lesson22_deadtime.cir`, `lesson23_brake.cir`, `lesson23_coast.cir`, `lesson24_shunt_10.cir`, `lesson25_current_rise.cir`, `lesson26_encoder_open.cir`). Lessons 27–34 list all their benches above, including variants (hot loop with 2 nH vs 20 nH bus, precharge vs direct inrush, desat vs trip, 2-term vs 1-term CAN termination, 0.5 pF vs 10 pF USB ESD, choke vs plain Bob Smith, 5 nH vs 50 nH pigtail, DC link vs trip chain). Lesson 35 adds the five capstone benches above (power ORing, USB-C/D+, LDO/PTC, OLED I²C, encoder/button RC). Commands and expected values for every bench are in `embedded_sim/README.md`.

Or run every netlist:

```bash
cd embedded_sim
for f in *.cir; do ngspice -b "$f" > "${f%.cir}.log" 2>&1; done
```

The reference-track benches use the same convention; their expected values are in `embedded_sim/README.md`.

## Reference checkpoints

### Lessons 1–10

| Lesson | Check                                         | Reference                                     |
| ------ | --------------------------------------------- | --------------------------------------------- |
| 1      | LED current at 3.3 V, 220 Ω                   | 6.190 mA                                      |
| 1      | Divider unloaded / with 1 µA                  | 3.17647 V / 3.17393 V                         |
| 2      | RC $\tau$, 10–90% $t_r$                       | 100 ns, 219.7 ns                              |
| 2      | RC $f_{-3\,\text{dB}}$                        | 1.5915 MHz                                    |
| 2      | Bypass droop, 5 nH / 0.5 nH                   | 0.557 V / 0.259 V                             |
| 3      | 2 A trace drop, 19.66 mΩ                      | 39.32 mV                                      |
| 3      | Ground bounce, 5 nH / 0.5 nH / 20 nH          | 0.500 V / 0.050 V / 2.00 V                    |
| 4      | 10 Ω source, open line peak                   | 1.667 V (66.7% overshoot)                     |
| 4      | 50 Ω source, open line                        | 1.000 V, no overshoot                         |
| 5      | Crystal $f_s$ / $f_p$                         | 7.9978 MHz / 8.0295 MHz                       |
| 5      | Loaded $f_L$ at 10 pF / 10.5 pF               | 8.008625 MHz / 8.0082875 MHz                  |
| 6      | Relay $I_C$, $V_{CE}$, forced beta            | 117.77 mA, 0.222 V, 10.9                      |
| 6      | Relay flyback peak / no-diode peak            | 12.973 V / 4760 V (model)                     |
| 6      | MOSFET $R_{DS(on)}$ at 10 V / 3.3 V           | 66.7 mΩ / 156.5 mΩ                            |
| 7      | Non-inverting gain, $f_{-3\,\text{dB}}$, rise | 9.9984, 100 kHz, 3.49 µs                      |
| 7      | Comparator thresholds / hysteresis            | 1.8146 V / 1.4844 V / 0.3302 V                |
| 8      | Single pair AC peak / transient droop         | 1.055 Ω at 10.12 MHz / −0.410 V               |
| 8      | 4× ceramic AC peak / transient droop          | 0.602 Ω at 5.56 MHz / −0.121 V                |
| 8      | Damped bulk max / transient droop             | 0.1797 Ω at 100 kHz / −0.121 V (passes 0.2 Ω) |
| 9      | Stub notch / $S_{21}$ at 1 GHz                | 2.497 GHz / −0.539 dB                         |
| 9      | Via stub 5 mm / differential $Z$ at $s/h=3$   | 8.3 GHz / 96.6 Ω                              |
| 10     | TVS clamp at 30 A                             | 8.100 V                                       |
| 10     | ESD pin peak, 1.5 / 15 / 50 nH                | 53.09 V / 458.05 V / 1507.95 V                |
| 10     | TVS energy, 60 ns                             | 14.8 µJ                                       |

### Lessons 11–20

| Lesson | Check                                             | Reference                        |
| ------ | ------------------------------------------------- | -------------------------------- |
| 11     | Inrush peak / $I^2t$, 0.1 Ω cable                 | 105.76 A / 0.192 A²s             |
| 11     | Low-resistance cable peak / $I^2t$                | 161.17 A / 0.480 A²s             |
| 11     | NTC-limited peak / $I^2t$                         | 4.74 A / 0.0057 A²s              |
| 11     | Hot-plug board peak / TVS clamp                   | 34.869 V / 33.584 V at 12.44 A   |
| 11     | Reverse PMOS at −24 V / +24 V                     | blocks / 23.93 V, −2.393 A       |
| 12     | LDO output at 0 A / 0.1 A                         | 3.3172 V / 3.3163 V              |
| 12     | Load regulation / dropout at 0.1 A                | 0.9 mV per 0.1 A / 94 mV         |
| 12     | 10 µF / 3 µF load-step droop                      | 20.8 mV / 40.0 mV                |
| 12     | PSRR at 1 kHz / 100 kHz / 1 MHz                   | −49.72 / −19.05 / −28.00 dB      |
| 13     | Buck $V_{out}$ / ripple / peak                    | 5.0757 V / 16.8 mV / 2.448 A     |
| 13     | 2.2 µH ripple / peak                              | 3.79 A / 3.937 A                 |
| 13     | Boost $V_{out}$ / ripple                          | 11.9475 V / 51.5 mV              |
| 14     | Reset to 1 V / recovery from release              | 0.3611 ms / 0.3602 ms            |
| 14     | VCAP droop, 2.2 µF / 1 µF                         | 39.55 mV / 64.95 mV              |
| 15     | Sampling error, 10 kΩ / 100 kΩ                    | 0.829 mV (1.03 LSB) / 1.435 V    |
| 15     | Kickback droop into 100 nF                        | 0.396 mV                         |
| 15     | Time-domain / FFT SNR                             | 75.39 dB / 72.45 dB (11.74 ENOB) |
| 16     | Bridge output at $\Delta R=0.7\,\Omega$           | 0.4995 V                         |
| 16     | 2nd-order / 1st-order at 10 kHz                   | −35.98 dB / −20.03 dB            |
| 17     | Shunt output at 10 A / 1% mismatch                | 4.9879 V / 4.5666 V              |
| 17     | Mismatch at 0 A / Kelvin ratio                    | −0.4708 V / 2.0                  |
| 18     | Diode clamp / Zener clamp peak                    | 24.414 V / 61.496 V              |
| 18     | Gate turn-on, 10 Ω / 100 Ω                        | 2.7 ns / 25.9 ns                 |
| 18     | Gate turn-off, 10 Ω / 100 Ω                       | 274.6 ns / 181.8 ns              |
| 19     | I²C rise, 4.7 k/100 p / 2.2 k/100 p / 2.2 k/400 p | 398 / 187 / 745 ns               |
| 19     | SPI overshoot, no series / 33 Ω                   | +2.793 V / +0.291 V              |
| 19     | Clamp current, 100 Ω / 1 kΩ                       | 14.26 mA / 1.50 mA               |
| 20     | Startup peak, ideal / 1 A limit                   | 33.4 A / 1.00 A                  |
| 20     | Time to 4.5 V, ideal / 1 A limit                  | 0.030 ms / 0.596 ms              |
| 20     | Short current, no R / 100 Ω                       | 131.9 mA / 26.4 mA               |
| 20     | Probe response at 1 MHz / 10 MHz                  | −16.10 dB / −35.96 dB            |
| 20     | Input filter 500 kHz reduction                    | 0.85 A → 23.8 mA (≈31 dB)        |

### Lessons 21–26

| Lesson | Check                                | Reference                                                                        |
| ------ | ------------------------------------ | -------------------------------------------------------------------------------- |
| 21     | CMTI, 3 pF / 20 kV/µs                | 0.5222 V differential, 52.22 mA barrier current, 130.44 V isolated-ground bounce |
| 21     | Barrier impedance, 1 GΩ ∥ 10 pF      | 302.7 MΩ at 50 Hz, 15.91 MΩ at 1 kHz, 15.915 kΩ at 1 MHz                         |
| 21     | Isolated module + LDO, 0.37 A        | Raw 4.2600 V, LDO 3.2926 V; at 0.185 A: 4.6305 V / 3.2968 V                      |
| 21     | Switched flyback, last 20 µs         | Mean 4.58875 V (min 4.57124 V, max 4.75906 V), mean primary current 0.3745 A     |
| 22     | Bootstrap droop, 100 nF              | 10 V → 9.90 V at 100 µs → 8.598 V at 1.2 ms                                      |
| 22     | No dead time, 24 V half-bridge       | First-edge 26.48 A, later peaks 73.72 A                                          |
| 22     | 300 ns dead time                     | First-edge 0.594 A, later LC peak 1.463 A; phase average ≈11.92 V at 50% duty    |
| 23     | H-bridge PWM, 50% duty               | 2.3633 A mean, 2.2114–2.5142 A (0.303 A pp); average motor voltage 11.868 V      |
| 23     | Brake, both low sides on             | 2.400 A → 0.876 A at 200 µs → 0.193 A at 500 µs                                  |
| 23     | Coast, all switches off              | 2.400 A → zero at 80.48 µs; body diodes return energy to the 24 V bus            |
| 24     | Low-side shunt window, D=0.95 / 0.10 | 2.200 µs / 44.7 µs; phase average 22.641 V / 2.252 V                             |
| 24     | Shunt valley (early transient)       | ≈1.0 mV at D=0.95; ≈0.1 mV at D=0.10                                             |
| 25     | Winding current rise, 2 mH / 1.5 Ω   | 1.5 A at ≈131.3 µs; 8.405 A at 1 ms; τ=1.333 ms                                  |
| 25     | Slow-decay chopper, target 1.5 A     | 1.496 A mean, 1.479–1.514 A (35.1 mA pp)                                         |
| 26     | Terminated RS-422 line               | Far-end peak 5.721 V, settles ≈4.545 V                                           |
| 26     | Unterminated RS-422 line             | Far-end peak 10.310 V with sustained ringing                                     |

### Lessons 27–35

| Lesson | Check                                | Reference                                                                                                      |
| ------ | ------------------------------------ | -------------------------------------------------------------------------------------------------------------- |
| 27     | Hot loop bus ring, 20 nH vs 2 nH bus | 44–52 V (8 V p-p) vs 47.6–48.4 V (0.8 V p-p); Kelvin sense removes shared-path error                           |
| 28     | Precharge 47 Ω into 1000 µF          | Precharges to 47.69 V before bypass; direct (no precharge) peak −479.5 A; brake chopper clamps at ≈54 V        |
| 29     | Comparator overcurrent, desat, trip  | Direct false trip 10.005 µs, real trip 10.545 µs; RC trip 11.095 µs; desat fault trip 26.4425 µs               |
| 30     | RS-485 fail-safe bias                | 680 Ω: 0.4017 V one-term, 0.2103 V two-term; 390 Ω: 0.6609 V one-term, 0.3555 V two-term                       |
| 31     | CAN termination                      | 2-term far peak 1.162 V settles 1.000 V; 1-term far peak 1.552 V settles 1.333 V                               |
| 32     | USB ESD edge / Bob Smith resonance   | 276 ps rise (0.5 pF) vs 726 ps rise (10 pF); choke+Bob Smith peak 5.076 (+14.11 dB) at 501 kHz                 |
| 33     | CM filter / shield pigtail           | CM 0.0397 (−28 dB) at 100 kHz, 0.000121 (−78 dB) at 10 MHz; 5 nH pigtail 3.14 mV at 100 kHz, 3.14 V at 100 MHz |
| 34     | DC-link ripple / shunt trip chain    | Bus 47.48–48.13 V (0.652 V p-p); 30 A trip, gate off at 16.10 µs, latch holds at 50 µs                         |
| 35     | Power ORing, switchover, back-feed   | Min 3.2772002 V, max 3.3962 V; 200–202 µs inrush 373.018 mA; reverse current −1.6/−3.4 nA                      |
| 35     | USB-C CC and D+ attach               | CC1 0.417348609 V, 10–90% 102.614 ns; good D+ 2.99602372 V / 168.470 ns; bad 10 kΩ 1.97831195 V / 732.654 ns   |
| 35     | LDO load step and PTC                | Baseline 3.31677383 V; 21.0372 mV droop at 203.3 µs; 21.39845 mV overshoot at 704.1 µs; Vin min 4.9218215 V    |
| 35     | OLED I²C pull-up                     | 2.2 kΩ 30–70% rise 186.405 ns / 10–90% 483.387 ns; 4.7 kΩ 398.228 ns / 1032.691 ns                             |
| 35     | Encoder/button RC                    | 10 nF: 10 crossings, 2.851 V bounce; 100 nF: 2 crossings, 0.597 V bounce; 10–90% 0.219729 / 2.197291 ms        |

## Current status

Lessons 1–35 are written and their netlists are validated with ngspice 36 at 27 °C. Lessons 1–20 complete the embedded board core (Block 2). Lessons 21–35 are full seven-part lessons covering isolation, gate drive, brushed DC, BLDC/PMSM, steppers, position feedback, power-stage layout, precharge/braking, trip logic, UART/RS-485/Modbus, CAN/CAN FD, USB/Ethernet/connectors, system integration, the isolated motor-drive capstone, and the USB-C STM32F411CEU6 handheld-controller capstone, each with working benches, rendered diagrams, editable schematics, and extracted netlist snapshots (`netlist/README.md` notes the nine extracted snapshots that differ from the canonical `embedded_sim/` decks). The compact reference notes in `lessons/EMBEDDED_REFERENCE_21-33.md` remain available as summaries.

The delivered lesson batches in `lessons/EMBEDDED_PLAN.md` are:

- **Lessons 27–28** — power-stage layout/thermal/current-sense routing, and precharge/braking (full Path B lessons, delivered).
- **Lessons 29–31** — trip logic, UART/RS-485/Modbus, and CAN/CAN FD (full seven-part lessons, delivered; reference-track notes remain as summaries).
- **Lessons 32–35** — USB/Ethernet/connectors, system integration, the motor-drive capstone, and the handheld-controller capstone (full seven-part lessons, delivered).

## Path A vs Path B

`lessons/EMBEDDED_PLAN.md` §11.0 defines two routes through the same material; §11.11 is the full Path B plan. Path A is the current default.

|               | Path A — integration reference                                                                                | Path B — full design course                                                                                           |
| ------------- | ------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Audience      | Firmware/integration engineer                                                                                 | Embedded hardware designer                                                                                            |
| Lessons 1–20  | Full, seven-part                                                                                              | Full, seven-part                                                                                                      |
| Lessons 21–35 | Compact reference notes remain for 21–26 and 29–31; full seven-part Lessons 21–35 are delivered and available | Full seven-part lessons, all 21–35                                                                                    |
| Skipped       | None                                                                                                          | None                                                                                                                  |
| Artifact      | Reference track, audit, full Lessons 21–35, and the Path A integration board                                  | Fifteen full lessons (21–35), including the Lesson 34 motor-drive capstone and Lesson 35 handheld-controller capstone |

Choose A for “make the firmware work on this board”; choose B for “design the board and own layout, thermal, EMC, and safety.” Path A does not delete Path B; the full Lessons 21–35 are delivered and available when a project needs that block.

## Reference track 21–33

Path A keeps Lessons 1–20 as the full seven-part core. `lessons/EMBEDDED_REFERENCE_21-33.md` holds the nine compact reference notes for **21, 22, 23, 24, 25, 26, 29, 30, 31**; the filename and track label are retained from the original Plan. Every lesson **21–35** also has a full seven-part lesson (`lessons/EMBEDDED_LESSON21.md`–`lessons/EMBEDDED_LESSON35.md`) with worked benches, rendered diagrams, editable schematics, and extracted netlist snapshots. The closing section of `lessons/EMBEDDED_REFERENCE_21-33.md` explains when to use the full lesson instead of a note.

The reference track's twelve mechanism decks in six topic areas are in `embedded_sim/`: isolation (4), dead time (2), shunt window (2), trip blanking (1), RS-485 bias (1), and CAN termination (2). Full Lessons 21–35 add 48 validated lesson benches (25 for 21–26 and 23 for 27–35) that emit `.txt` data via `wrdata`; redirect stdout/stderr to save `.log` files. The values are checkpoints, not production guarantees.

The 1–20 practicality and sourcing audit is in `lessons/EMBEDDED_AUDIT.md`; it does not replace `netlist/BOM.md`.

The firmware/integration path in section 11 is an additional study scope; it does not remove Lessons 21–35 from the course.

The course map in `lessons/EMBEDDED_PLAN.md` is the authority; this file is the index.

## External references and further study

These free, externally hosted resources supplement the lessons and benches. Access terms can change; the in-repo lessons and benches remain the primary path.

- **Simulation:** [Ngspice tutorials](https://ngspice.sourceforge.io/tutorials.html) and [Ngspice documentation](https://ngspice.sourceforge.io/docs.html) — official beginner and control-language tutorials, manual, and links to KiCad/Eeschema simulation walkthroughs.
- **Analog, power, and protection depth:** [TI Precision Labs](https://www.ti.com/en-us/design-development/educational-resources/video/series/precision-labs) — op-amps, comparators, ADCs, current sensing, power, and ESD/protection modules.
- **Circuit and power-electronics theory:** [MIT OCW 6.002 Circuits and Electronics](https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/) and [MIT OCW 6.622 Power Electronics](https://ocw.mit.edu/courses/6-622-power-electronics-spring-2023/).
- **Layout, return paths, SI/PI, and EMC:** [Robert Feranec / FEDEVEL](https://www.youtube.com/@RobertFeranec), [Rick Hartley — How to Achieve Proper Grounding](https://resources.altium.com/p/us-how-to-achieve-proper-grounding-rick-hartley-expert-live-training), and [Eric Bogatin's signal-integrity videos](https://www.colorado.edu/faculty/bogatin/youtube-videos).
- **Mixed-signal MCU, USB, and KiCad:** [Phil's Lab](https://www.youtube.com/@PhilsLab) — free STM32/mixed-signal hardware design and PCB videos.
