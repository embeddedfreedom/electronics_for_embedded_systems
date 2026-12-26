# Embedded Hardware & PCB Engineering — From Absolute Basics to Motor Drives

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


**Status:** Lessons 1–35 are written and validated. The current default remains **Path A** (section 11.0), with the nine reference notes for 21–26 and 29–31 written and the 1–20 sourcing audit and index updates complete. Lessons 21–35 have all been delivered as full seven-part lessons with working benches, rendered diagrams, editable schematics, and netlist copies. The full 21–35 map remains below as **Path B** and is complete. The analog slow-burn files (`LESSON1.md`, `LESSON1-17.md`, `LESSON18-25.md`, `LESSON26-33.md`) are kept as reference but are no longer the main path.

**Scope:** the electronics an embedded/firmware engineer actually touches: the pin, the component, the trace, the connector, the isolation barrier, the power stage, and the motor. The goal is not analog IC design. The goal is to make you dangerous with a schematic, a datasheet, a stackup, a multimeter, an oscilloscope, and a soldering iron.

**Target role:** an embedded hardware engineer who can design, lay out, bring up, and debug a mixed-signal MCU board with protected I/O, sensors, communications, and a motor or power stage—not an analog IC designer. Analog is kept as a supporting skill, bounded by what the embedded board actually needs.

**Practical promise:** after the core plus the PCB handbook, you can design a correct low-speed mixed-signal board and a controlled-impedance 50 Ω board from a real fab stackup. After the motor/power track, you can interface a 3-phase inverter, a gate driver, current sensors, an encoder, and a fault trip chain without treating the power stage as a black box.

**What this is not:** IC layout, semiconductor process physics, full control theory, RF antenna design, or safety certification. High voltage and motor buses can kill; the course teaches the hardware and the bench discipline, not a licence to work on live mains.

---

## 1. The design contract

Every lesson answers four questions:

1. **What is the physical job?** Source, load, return path, isolation barrier, or switch.
2. **What is the math?** A hand equation with units, assumptions, and a worst case.
3. **What does the datasheet actually guarantee?** Min/typ/max, temperature, tolerance, derating.
4. **What does the PCB do to the answer?** Parasitic R, L, C, loop area, thermal path, creepage.

A number without a datasheet condition is a guess. A schematic without a return path is incomplete. A simulation without a bench check is a hypothesis.

---

## 2. Lesson format (same seven parts as the analog batch)

1. **Concept** — one page, the physical picture.
2. **Hand derivation** — every algebra step, assumptions stated.
3. **Worked numerical example** — real component values, predicted numbers.
4. **Circuit** — schematic description, ASCII diagram, ngspice netlist.
5. **Analysis commands** — exact ngspice/Python commands.
6. **Comparison table** — hand vs simulated vs measured.
7. **Numericals** — design problems, not just algebra.

Each lesson also gets **Traps to avoid** and an **Errata** box where the model or the first draft was wrong. The errata is part of the teaching, not a hidden correction.

---

## 3. Simulation stack

- **ngspice 36** for DC, AC, transient, and simple behavioral models.
- **Python 3 + numpy + matplotlib** for plots, rise times, FFTs, and parameter sweeps.
- Models are deliberately simple lesson models: 2N3904/2N3906 BJTs, 2N7000/BSS138 MOSFETs, 1N4148/1N5819 diodes, a behavioral op-amp, a behavioral comparator, a lossless transmission line, and an RLC crystal.
- Vendor models replace lesson models only when the lesson says so. Never mix a hand calculation from one model with a simulation from another.

---

## 4. Course map

The course is modular. **Block 2** is the embedded board core: power, MCU support, analog acquisition, actuation, interfaces, and bring-up. **Block 3** adds isolation and motor drive; **Block 4** adds industrial communications and system integration. The capstones combine them.

The current default, **Path A** (section 11.0), uses Block 2 as its full core and originally started Blocks 3–4 as short reference notes. Lessons 21–35 have since been delivered as full seven-part lessons; **Path B** uses the full map below.

### Delivered — Lessons 1–10

| # | Lesson | The question it answers |
|---|---|---|
| 1 | Electricity, sources, loads, and logic levels | What is actually happening at a “digital” pin? |
| 2 | R, L, C, impedance, time and frequency | Why does a capacitor not stop a fast transient, and why does a trace ring? |
| 3 | PCB copper, current, thermal, return paths, ground bounce | How wide must the trace be, and where does the current actually return? |
| 4 | Transmission lines I: $Z_0$, reflections, termination, 50 Ω | Why does a 10 cm trace ring, and when do I need 50 Ω? |
| 5 | Crystals and oscillators | Load capacitance, ESR, drive level, startup, ppm, and clock layout. |
| 6 | Diodes, BJTs, and MOSFETs as switches | How do I use a datasheet to turn a load on and off? |
| 7 | Op-amps and comparators | How do I buffer, amplify, and make a clean decision? |
| 8 | Power delivery, decoupling, and target impedance | Why does a fast load step collapse the rail, and how do I stop it? |
| 9 | Stubs, vias, crosstalk, and differential pairs | Which discontinuities matter, and how do I keep a 50 Ω trace 50 Ω? |
| 10 | EMC, ESD, creepage, clearance, stackup, and DFM | What makes a board quiet, survivable, safe, and manufacturable? |

### Block 2 — Embedded Board Core, Lessons 11–20

This block is delivered. It follows the order a real embedded board is built and debugged: power input, rails, MCU support, analog acquisition, actuation, digital interfaces, then bring-up.

| # | Lesson | The question it answers |
|---|---|---|
| 11 | Power input, protection, and hot-plug | How does the board survive reverse polarity, inrush, surges, and a hot connector? |
| 12 | Linear regulators, references, and capacitor selection | Dropout, dissipation, PSRR, stability, MLCC derating, and the reference. |
| 13 | Switched-mode supplies: buck, boost, and magnetics | Duty cycle, ripple, saturation, hot loop, feedback, and layout. |
| 14 | MCU minimum system: power, clock, reset, boot, debug | What must be right before the first firmware line runs? |
| 15 | ADC contract and error budget | Resolution is not accuracy; build the error budget from the reference to the pin. |
| 16 | Sensor front ends, buffering, and anti-aliasing | Dividers, buffers, charge kickback, filters, and the SAR sampling network. |
| 17 | Current sensing and signal conditioning | Kelvin shunts, differential amps, common-mode range, CMRR, and isolated sensing. |
| 18 | Relays, low-side gate drive, and inductive loads | Coil current, flyback, gate charge, switching loss, and thermal. |
| 19 | Digital interfaces, level translation, and protection | I²C, SPI, UART, open-drain, bus capacitance, series damping, and ESD. |
| 20 | Bring-up, debug, and pre-compliance | Test points, current-limited startup, fault injection, scope technique, and EMC pre-scan. |

### Block 3 — Isolation, Power, and Motor Drive, Lessons 21–28

Lessons 21–28 are delivered as full seven-part lessons with benches, figures, editable schematics, and netlist copies.

| # | Lesson | The question it answers |
|---|---|---|
| 21 | Galvanic isolation and isolated supplies | Optocouplers, digital isolators, isolated DC-DC, CMTI, and barrier layout. |
| 22 | High-side and 3-phase gate drive | Bootstrap, dead time, dV/dt, negative transients, and shoot-through. |
| 23 | Brushed DC motors and H-bridges | PWM, current limit, braking, stall, and freewheel. |
| 24 | BLDC/PMSM and the 3-phase inverter | Six-step, FOC hardware, Hall/encoder, and current sampling. |
| 25 | Stepper drives | H-bridge/chopper, microstepping, current control, and resonance. |
| 26 | Encoder, Hall, resolver, and position interfaces | Differential encoders, sin/cos, interpolation, and noise. |
| 27 | Power-stage layout, thermal, and current-sense routing | DC link, bus caps, loop inductance, Kelvin sense, thermal vias, and EMI. |
| 28 | Precharge, inrush, braking, regen, fuses, contactors | The rest of the power system around the inverter. |

### Block 4 — Industrial I/O and Communications, Lessons 29–33

Lessons 29–33 are delivered as full seven-part lessons with benches, figures, editable schematics, and netlist copies.

| # | Lesson | The question it answers |
|---|---|---|
| 29 | Comparator overcurrent, desaturation, and trip logic | How hardware shuts down before firmware can react. |
| 30 | UART, RS-485, Modbus | Termination, bias, ground offset, protection, and fail-safe. |
| 31 | CAN and CAN FD | Differential bus, termination, common mode, ESD, and choke. |
| 32 | USB, Ethernet, and connector design | Impedance, magnetics, ESD, shielding, and the return path through connectors. |
| 33 | System integration: grounding, shielding, filters, EMC, bring-up | Make the whole board quiet, testable, and debuggable. |

### Capstone — Lesson 34

**Design, lay out, and bring up an isolated MCU-based motor-drive interface** (or an isolated 8-channel data-acquisition board). Requirements, stackup, floorplan, schematic, power input, current sense, gate drive, isolation, trip chain, thermal, test plan, and a fault-injection matrix. Delivered as `EMBEDDED_LESSON34.md`.

### Capstone — Lesson 35

**Design, lay out, and validate a USB-C powered STM32F411CEU6 handheld controller board** with a 4-layer stackup, USB-C CC/USB FS, dual-source 3.3 V ORing with protected SWD debug power, OLED I²C, clickable quadrature encoder, three buttons, schematic, BOM, firmware contract, bring-up tests, and fault-injection matrix. Delivered as `EMBEDDED_LESSON35.md`.

## 5. Component math map

This is the “what math do I need for which part” index. The full formula sheet is in `PCB_COMPONENT_MATH.md`; the lessons derive and simulate the important ones.

| Component / block | Key math | Lesson |
|---|---|---|
| Resistor, divider, shunt | $V=IR$, $P=I^2R$, Thevenin, tolerance RSS, tempco, Johnson noise | 1, 11, 17 |
| Capacitor | $Q=CV$, $I=C\,dV/dt$, $E=\tfrac12CV^2$, ESR/ESL, resonance, droop | 2, 8, 12, 16 |
| Inductor, ferrite, transformer | $V=L\,di/dt$, $E=\tfrac12LI^2$, saturation, DCR, SRF, flyback | 2, 13, 18, 23–25 |
| Diode, LED, Zener, TVS | $V_f$, power, reverse recovery, clamp voltage, surge energy | 6, 10, 11 |
| BJT | $I_C=\beta I_B$, $V_{CE(sat)}$, base resistor, power | 6, 18 |
| MOSFET | $R_{DS(on)}$, $Q_g$, $C_{oss}$, switching loss, SOA, thermal | 6, 18, 22–25, 27 |
| Op-amp | gain, GBW, slew, offset, bias current, noise, CMRR | 7, 15–17 |
| Comparator | hysteresis, propagation delay, input common-mode range | 7, 29 |
| Crystal | $f_s$, $f_p$, $C_L$, pull ppm, ESR, drive level, negative resistance | 5, 14 |
| LDO, reference | dropout, $P=(V_{in}-V_{out})I$, $\theta_{JA}$, PSRR, initial accuracy, tempco | 12, 15 |
| Buck/boost | duty, inductor ripple, output ripple, RMS currents, hot loop | 13 |
| ADC and sensor front end | resolution, INL/DNL, noise, settling, charge kickback, anti-alias | 15–17 |
| MCU support | decoupling, reset, boot, clock, debug access | 8, 14 |
| Digital interface | levels, termination, bus capacitance, series damping, ESD | 19, 30–32 |
| Isolation | creepage, clearance, CMTI, propagation delay, barrier capacitance | 10, 21, 22 |
| Transmission line | $Z_0=\sqrt{L/C}$, $t_{pd}$, $\Gamma$, termination, microstrip | 4, 9, 19 |
| PCB trace/via | sheet resistance, IPC current, loop inductance, via inductance | 3, 8, 10, 27 |
| Thermal | $T_J=T_A+P\theta_{JA}$, thermal vias, copper area | 3, 12, 13, 27 |
| Fuse/PTC/TVS | $I^2t$, hold/trip current, clamping voltage, surge | 10, 11, 28 |
| Bring-up, test, pre-compliance | test points, current-limited startup, fault injection, EMC scan | 20, 33 |

---

## 6. The PCB design playbook (the one-page version)

This is the checklist the course builds toward. It is deliberately conservative; every rule has a lesson behind it.

### Before layout

- Write the requirements: voltages, currents, accuracy, isolation, environment, connectors, test points, thermal, EMC.
- Choose the stackup **before** routing: layer count, dielectric thickness, copper weight, controlled-impedance layers.
- Get the fab's stackup and impedance calculator. Do not use a generic “50 Ω” width without the actual $h$ and $\varepsilon_r$.
- Mark the high-current, high-voltage, high-speed, and sensitive nets.
- Decide the ground strategy: solid ground plane, split only where the return current must not cross, never split a plane under a fast signal.

### Copper and current

- 1 oz copper is 35 µm; sheet resistance is about 0.49 mΩ/square.
- A 1 mm wide, 1 oz trace is roughly 2.4 A at 10 °C rise (IPC rule of thumb). For 5 A, use ≥2.5 mm, 2 oz, or parallel copper; for 10 A, use a plane or busbar.
- Vias are not free: each via is a thermal and current bottleneck. Use via arrays for high current and thermal pads.
- Kelvin-connect shunt sense traces at the shunt pads, not at the load.

### Return path and decoupling

- Every signal needs a return. At DC it takes the least resistance; at AC it takes the least inductance, which means directly under the trace on the adjacent plane.
- Do not route a fast signal across a slot, gap, or split in its reference plane.
- Put the decoupling capacitor's via pair as close to the IC pin and ground as possible; the loop area is the parasitic inductance.
- 100 nF per supply pin is a starting point, not a law; bulk capacitance covers the slow load steps, ceramics cover the fast ones, and the package/plane covers the very fast ones.

### Transmission lines

- Treat a trace as a transmission line when the round-trip delay is comparable to the edge, or conservatively when $t_r < 6\,t_{pd}$.
- FR-4 microstrip: $t_{pd}\approx150$ ps/inch for a 50 Ω line; a 10 cm trace is about 0.6 ns one-way.
- 50 Ω single-ended, 100 Ω differential are the common defaults. Series-terminate CMOS at the source; parallel-terminate only when the DC current and power are acceptable.
- No stubs. Route point-to-point or daisy-chain; a branch is a stub.
- Keep 3W spacing between parallel traces; orthogonal layers; guard traces with vias only if you understand the return path.

### Crystals and clocks

- Place the crystal and load caps at the MCU pins; short traces, no signals underneath, solid ground, guard ring.
- Compute $C_L=C_1C_2/(C_1+C_2)+C_{stray}$; for $C_1=C_2=C$, $C=2(C_L-C_{stray})$.
- Check ESR, drive level, and startup margin (negative resistance ≥ 3–5× ESR).
- Keep switching nodes, gate-drive traces, and motor phases away from the oscillator and ADC.

### Power and motor stages

- Minimize the high-di/dt loop: DC-link cap → high-side device → low-side device → back to cap.
- Use a solid return plane under the gate-drive loop; separate power ground and logic ground only at the defined star/barrier.
- Gate loop inductance is the enemy: short, wide, parallel gate trace and return.
- Kelvin the current shunt; filter the sense signal at the ADC; blank the comparator during switching.
- Check SOA, avalanche, body-diode recovery, and thermal at the worst-case junction temperature, not at 25 °C.

### EMC, ESD, and safety

- TVS at every external connector; series resistance or ferrite to limit surge current into the clamp.
- Keep creepage and clearance for the actual voltage, pollution degree, and altitude; isolation is a layout property, not just a component.
- Protect the ADC input against the connector, the supply, and the human.
- Use a differential probe and an isolation transformer for bench work. Never float an oscilloscope ground.

---

## 7. Safety and bench rules

- Mains, DC-link, and motor buses can kill. Assume every large capacitor is charged.
- Use one hand, insulated tools, a discharge resistor, and a verified isolation transformer.
- Do not connect a scope ground clip to a live high-side node. Use a differential probe or an isolated channel.
- A simulation cannot certify isolation, creepage, thermal, or fault safety. Build a current-limited test fixture first.
- If you are not sure, stop and ask. The cost of a mistake is not a failed assignment.

---

## 8. What “design a PCB tomorrow” actually means

You will not be an expert in one day. You can, however, be competent enough to:

- Read a datasheet and extract the numbers that matter.
- Choose a stackup and a 50 Ω trace width from the fab's calculator.
- Size copper for current and thermal.
- Place decoupling, crystals, connectors, and protection correctly.
- Keep return currents under control.
- Write a schematic and a layout checklist that a reviewer can follow.
- Build a current-limited bring-up plan and know what to measure first.

That is the target of Lessons 1–10 plus `PCB_COMPONENT_MATH.md`. The rest of the course turns that competence into component-level power design, motor drives, isolated sensing, and industrial buses.

---

## 9. How to request lessons

Say **“Embedded Lesson N”** (or a range). The format is fixed; the depth adapts. If a lesson's model or a number is wrong, record it in the errata before changing the netlist. The reference values are a checkpoint, not a substitute for your own run.

Delivered batches:

- **Lessons 1–10 — delivered.** Electricity, R/L/C, PCB copper/return, transmission lines/50 Ω, crystals, switches, op-amps/comparators, PDN, stubs/crosstalk, and EMC/ESD/safety/DFM.
- **Lessons 11–20 — delivered.** Power input/protection, LDOs/references/capacitors, switched-mode supplies/magnetics, MCU minimum system, ADC contract, sensor front ends, current sensing, relays/gate drive, digital interfaces, and bring-up/debug/pre-compliance.
- **Lessons 21–26 — delivered.** Galvanic isolation and isolated supplies, high-side/3-phase gate drive, brushed DC/H-bridges, BLDC/PMSM inverters, stepper drives, and encoder/Hall/resolver/position interfaces. Each has a full seven-part lesson, benches, figures, editable schematics, and netlist copies.
- **Lessons 27–28 — delivered.** Power-stage layout/thermal/current-sense routing, and precharge/braking/DC-link protection (full Path B depth).
- **Lessons 29–33 — delivered.** Trip logic, UART/RS-485/Modbus, CAN/CAN FD, USB/Ethernet/connectors, and system integration (full Path B depth; reference-track notes 29–31 remain as summaries).
- **Capstone — Lesson 34 — delivered.** Isolated MCU-based motor-drive interface or isolated DAQ.
- **Capstone — Lesson 35 — delivered.** USB-C powered STM32F411CEU6 handheld controller board with 4-layer stackup, power ORing, protected SWD debug power, OLED, encoder/buttons, firmware contract, and fault-injection matrix.

---

## 10. Learning guide — how to work through the material

The goal is not to finish 35 lessons. The goal is to be able to design, bring up, and debug a board, and to explain why it works. Treat each lesson as a small project, not a chapter to read.

If you come from firmware, you are not starting from zero. You already debug timing, state, and interfaces. The new skills are reading a schematic, estimating an analog number, and measuring without lying to yourself. You do not need prior circuit intuition. You need algebra, unit discipline, and the willingness to predict before you measure.

### 10.1 The per-lesson loop

For every lesson, in this order:

1. **Write the contract.** Read the Concept and the seven-part headings. Write one sentence: what physical job does this lesson solve, and what would fail without it?
2. **Derive before reading.** Attempt the Hand derivation on paper with the lesson closed. Then compare. The gap between your derivation and the lesson's is the actual lesson.
3. **Predict the bench.** Before running the netlist, estimate the key numbers — DC point, ripple, rise time, error, loss. Write them down with units.
4. **Run, then perturb.** Run the bench, compare with your prediction, then change one parameter (a capacitor, a resistor, a load, a gate resistor) and explain the direction and magnitude of the change.
5. **Do the numericals.** Do at least three, including one design problem, before reading the selected checks. Add anything reusable to a one-page formula sheet.
6. **Write the debrief.** Five lines: the physical picture, the key equation, the number that surprised you, the trap, and one thing you would measure on a real board.

If step 2 or 3 stalls, drop one level to a reference (10.4), then return. Do not skip the bench; the simulation is the feedback signal. If the hand and simulation disagree by more than the stated tolerance, stop and find out why before moving on.

### 10.2 Pacing and block cadence

One lesson per week is a good default. A dense lesson (4, 8, 9, 10, 13, 21–27) may take two weeks; a lighter lesson (1, 14, 19) may take two or three sessions. This is a default, not a deadline; the course is modular, and consistency beats intensity.

| Block | Lessons | Suggested pace | Mastery check |
|---|---|---|---|
| Foundations | 1–10 | 1 lesson/week; 2 weeks for 4, 8, 9, 10 | Draw a digital pin, a return path, and a decoupling network; read a datasheet for the numbers that matter |
| Board core | 11–20 | 1–2 weeks/lesson | Bring up a rail, clock, reset, ADC, and I²C bus; write a current-limited bring-up plan |
| Power and motor drive | 21–28 | 1–2 weeks/lesson | Draw an isolated gate drive and a 3-phase power stage; specify dead time, current sense, and fault trip |
| Industrial I/O and communications | 29–33 | 1 week/lesson | Pass a protocol test and an EMC pre-scan with margin |
| Capstone I | 34 | 4–8 weeks | A reproducible isolated motor-drive board, firmware, test plan, and fault-injection matrix |
| Capstone II | 35 | 4–8 weeks | A reproducible USB-C STM32F411CEU6 handheld controller board, 4-layer stackup, firmware contract, and validation evidence |

Do not binge. Two sessions of 60–90 minutes beat one six-hour session. Start each session by re-deriving the previous lesson's key equation from memory. Alternate theory and lab: never read three lessons without running at least one bench. Every three or four lessons, close the notes and draw the block diagram from memory — source, protection, conversion, load, return path, and the firmware contract — then check it against the lessons.

### 10.3 The minimum viable path

If time is short, this sequence gives the highest return for a firmware/hardware integrator:

- **Foundations:** Lessons 1, 2, 3, 6, 7, 8.
- **Board core:** Lessons 11, 12, 14, 15, 17, 19, 20.
- **Specialize:** motor/power (13, 18, 21–28) or industrial I/O and communications (16, 29–33).
- **Capstone:** Lesson 35 (handheld controller) or Lesson 34 (isolated motor-drive interface).

Do not skip Lesson 3 (return paths), Lesson 14 (MCU minimum system), or Lesson 20 (bring-up). Those prevent the most expensive mistakes. The skipped lessons are still useful; this path is a priority order, not a permanent omission.

### 10.4 How to use the references

- **The Art of Electronics** is an index and a reference, not a novel. Look up the component or circuit when a lesson introduces it.
- **Practical Electronics for Inventors** is the gentler second explanation when a lesson does not land.
- **Troubleshooting Analog Circuits** is for the bench, especially Lessons 18–20 and every bring-up.
- **Bogatin** for PCB parasitics and return paths, **Williams** for EMC, **Maniktala** for converters, **Hughes** for motors.
- **Datasheets and application notes** are the primary source for part-specific numbers. A lesson model is a teaching model; a datasheet is a contract.
- Keep `PCB_COMPONENT_MATH.md` open while doing the numericals. Add your own entries when a lesson gives you a better form.

### 10.5 Bench and notebook discipline

- Run every `.cir` from `EMBEDDED/embedded_sim/` so the `wrdata` files land in that directory, not in the repository root.
- Keep a lab notebook, paper or Markdown: date, circuit, prediction, measurement, difference, next question. This is the artifact that turns practice into judgment.
- Record the model and the parameter values with every number. A number without its model is not a result.
- When you move to real hardware, start current-limited, verify the rails before the signals, and use a short scope ground. Section 7 applies.
- If you have no bench equipment, simulate and breadboard the low-voltage parts. Do not pretend a simulation is a measurement.

### 10.6 What “done” looks like

A lesson is done when you can, without notes:

- Explain the physical picture in one paragraph.
- Derive the key equation and state its assumptions.
- Predict the bench's key numbers within roughly 10–20%.
- Name the main trap and the measurement that catches it.
- Sketch the circuit and the return path.

A block is done when you can draw its architecture and explain its interfaces and failure modes. Each capstone is done when someone else can reproduce your board and your test plan.

### 10.7 Traps in the learning process

- **Passive reading.** Highlighting is not learning. If you did not derive, predict, and run it, you do not own it.
- **Simulation-only.** A simulation is a hypothesis. Build or measure something low-voltage before trusting the model.
- **Book collecting.** Three good references and the datasheets beat ten unopened books.
- **Skipping the math.** The algebra is the design check. If you cannot estimate the number, you cannot debug the board.
- **Changing two variables.** Change one thing per run, or you learn nothing about cause.
- **Trusting a single measurement.** Check the probe, the ground, the range, and the supply.
- **Finishing for the sake of finishing.** A lesson you cannot reproduce is not complete.

### 10.8 A weekly template

| Session | Time | Work |
|---|---:|---|
| 1 | 60–90 min | Read Concept; write the contract; attempt the Hand derivation |
| 2 | 60–90 min | Predict and run the benches; perturb one parameter; do the numericals |
| 3 | 60–90 min | Write the debrief; update the formula sheet; block review or a real-hardware measurement |

Adjust to your schedule. The loop matters more than the calendar.

---

## 11. Two paths — integration reference and full design

This section defines two routes through the same material. **Path A** is the firmware/integration reference track; **Path B** is the full hardware-design course. Both share Lessons 1–20, and Lessons 21–35 have been delivered as full seven-part lessons. Path A is the current default; Path B is the original full map and is complete. The rest of this section specifies Path A unless it says otherwise.

Section 10.3 is the generic minimum for a firmware/hardware integrator. This section is narrower: it assumes firmware is the primary skill and hardware literacy is the supporting skill.

### 11.0 Two paths — A and B

The material can be used at two depths. Both share Lessons 1–20 as full lessons. They differ after that.

| | **Path A — integration reference** | **Path B — full design course** |
|---|---|---|
| **Audience** | Firmware/integration engineer | Embedded hardware designer |
| **Lessons 1–20** | Full, seven-part | Full, seven-part |
| **Lessons 21–35** | Compact reference notes remain for 21–26 and 29–31; full seven-part Lessons 21–35 are delivered and available | Full seven-part lessons, all of 21–35 |
| **Skipped** | None | None |
| **Depth** | Reference notes plus full Lessons 21–35 with derivations, variants, benches, figures, schematics, and traps | Full derivation, design variants, multiple benches, layout, thermal, EMC, safety |
| **Artifact** | `EMBEDDED_REFERENCE_21-33.md`, `EMBEDDED_AUDIT.md`, full Lessons 21–35, and the Path A integration board (11.9) | Fifteen full lessons (21–35), including the Lesson 34 motor-drive capstone and Lesson 35 handheld-controller capstone |
| **What it proves** | Can integrate, configure, and debug the block | Can design, lay out, and own the block |
| **Work** | Reference batch; complete | Four lesson batches; complete |

**Path A is the current default.** It was chosen because the target role is firmware/integration, not power or PCB design. It does not delete Path B; the full Lessons 21–35 are delivered and available.

**Path B is the original full course.** The map in section 4 and the seven-part format in section 2 remain its specification. If the goal changes to board design, choose B. Every reference note has a full seven-part lesson.

**Selection rule.**

- Choose **A** when the job is “here is the board or module; make the firmware work, debug it, and specify the next revision.”
- Choose **B** when the job is “design the board, choose the power stage, lay it out, and own the thermal, EMC, and safety case.”
- **Hybrid:** stay on A, then use the full lesson for a block when a real project hits it.

**Status.** Lessons 1–35 are complete. Path A's nine reference notes (21–26, 29–31), twelve mechanism benches, 1–20 sourcing audit, and index updates are written. Lessons 21–35 are delivered as full seven-part lessons with working benches, figures, editable schematics, and netlist copies of their embedded lesson netlists; the reference notes remain available as summaries.

### 11.1 Why this is a scope decision, not a reduced standard

The full course is a hardware-design curriculum: PCB stackup, controlled impedance, EMC, magnetics, motor drives, isolation, certification. A firmware/integration engineer needs the interface between firmware and hardware: reading a schematic, estimating a load, protecting an input, powering an MCU, bringing up a board, and debugging a bus. Those are different jobs.

The nine lessons below are the minimum for the second job. They are not a watered-down version of the first. If the goal changes to hardware design, the required list expands; the lessons are still there.

### 11.2 Required nine

| # | Lesson | What it buys |
|---|---|---|
| 1 | Electricity, sources, loads, logic levels | Read a schematic, calculate a node, check a logic margin |
| 2 | R, L, C, impedance, RC/RL, decoupling | Predict a transient, a rise time, and a bypass droop |
| 3 | Copper, return paths, ground bounce | Find the return current and the loop it encloses |
| 6 | Diodes, BJTs, MOSFETs as switches | Switch a load without killing the driver |
| 11 | Power input, reverse polarity, inrush, TVS/fuse | Survive the connector |
| 12 | Linear regulators, references, capacitors | Make a clean, stable rail |
| 14 | MCU minimum system | Reset, clock, boot, debug, decoupling |
| 19 | Digital interfaces, I²C/SPI, level shifting | Debug a bus instead of guessing |
| 20 | Bring-up, current limit, probe loading, EMC pre-scan | Bring up a board without damaging it |

These are the hardware skills a firmware integrator actually uses. If you already know Lessons 1–2, use them as a check rather than a course.

### 11.3 Optional — read when the project needs it

- **Lesson 7:** op-amps and comparators, for sensor front ends and threshold detection.
- **Lesson 13:** switched-mode supplies, for power architecture and ripple.
- **Lesson 15:** ADC contract, for resolution versus accuracy.
- **Lesson 16:** sensor front ends, for bridges and in-amps.
- **Lesson 17:** current sensing, for shunts and high-side measurement.
- **Lesson 18:** relays and inductive loads, for flyback and gate drive.

Read and simulate these when they appear in a project. Build them only when the project requires it.

### 11.4 Skip unless the goal changes

- **Lessons 4, 5, 8, 9, 10:** transmission lines, crystals, PDN, signal integrity, and EMC. These are for designing the board, not integrating it.
- **Path A — Lessons 27, 28, 32, 33, 34, 35:** outside the compact reference track. Full seven-part lessons are delivered in `EMBEDDED_LESSON27.md`–`EMBEDDED_LESSON28.md`, `EMBEDDED_LESSON32.md`–`EMBEDDED_LESSON33.md`, and `EMBEDDED_LESSON34.md`–`EMBEDDED_LESSON35.md`; read them when the project needs that block. Lessons 21–26 and 29–31 have both compact reference notes and full lessons.
- **Path B — all of 21–35:** no skips. Each is a full seven-part lesson, including 27, 28, 32, 33, 34, and 35.

### 11.5 Capstone for this path

Not Lesson 34 or 35. Build one integration board: an MCU carrier or HIL interface with a power input, protected I/O, debug access, connectors, and one real sensor or actuator. Bring it up with the Lesson 20 checklist.

Document:

- The schematic and the intent of each block.
- The power tree and current budget.
- The bring-up log: what was measured, in what order, and what failed.
- One fault injected and fixed.
- Measured versus predicted values.
- What the firmware sees at the pins and on the bus.

If the board supports the MDCS HIL interface, even better. It ties the hardware path to the system you already built. The working specification is in section 11.9.

This path also expects one hand-written firmware artifact — a driver, a state machine, or a bootloader — that you can explain and modify without AI. The board proves integration; the firmware artifact proves the primary skill.

### 11.6 Completion criteria

This path is done when you can, without notes:

- Read a schematic and identify power, ground, signal, and return path.
- Calculate the current and voltage at a pin and check them against the datasheet.
- Power a board current-limited and verify the rails before connecting the MCU.
- Bring up an MCU and a digital bus, and capture the evidence.
- Explain one failure you found and how you fixed it.

You do not need to finish 35 lessons for this. The remaining lessons are reference and specialization.

### 11.7 When to expand

- If you start designing PCBs for production, add Lessons 4, 5, 8, 9, and 10.
- If you integrate motor drives, use the full Lessons 21–28 (isolation through precharge/braking).
- If you integrate industrial networks, use the full Lessons 29–33 (trip logic through system integration).
- If you teach or consult on hardware design, choose Path B; the full map applies.

The full course remains the authority for those goals. This section only defines the smaller scope for firmware/integration.

### 11.8 What this path does and does not guarantee

Nothing in a course guarantees an outcome. Not nine lessons, not 35, not a degree. What this path can give you is a floor of competence — if you do the benches and the board, not just read the files.

**What it should give you**

- Read a schematic at block level: power, ground, signal, return path, connector, protection.
- Calculate a divider, load current, voltage drop, power dissipation, and check it against a datasheet.
- Predict an RC/decoupling transient and measure it on the scope.
- Switch a real load with a BJT, MOSFET, or relay, and protect the driver with a flyback diode or clamp.
- Choose and check an input protection chain and a linear rail: fuse, TVS, reverse protection, dropout, thermal.
- Inspect an MCU minimum system: reset, clock, boot straps, debug, decoupling.
- Debug I²C/SPI at the physical layer: pull-ups, rise time, series damping, level shifting, clamp current.
- Bring a board up current-limited, verify rails before signals, and write down what you measured.

That is the hardware boundary of firmware. It is enough to sit in a bring-up meeting, ask useful questions, and not damage the board.

**What it does not give you**

- A job, a client, or an income.
- PCB layout, stackup design, controlled impedance, or EMC certification.
- Switched-mode power supply design, motor drives, isolation, or high-voltage safety.
- Precision analog design, low-noise design, or thermal/mechanical design.
- The ability to debug any arbitrary board.
- A guarantee that your first board works.
- Consulting success, which is a business problem, not a lesson problem.

**The part that matters**

Without the board and the documented bring-up, the lessons are only exposure. The board is what turns “I studied it” into “I did it.” That is why the capstones are part of the path, not an optional extra.

The strongest guarantee is not “I can design anything.” It is:

> I can integrate and debug this board, I can show you the evidence, and I know where my competence ends.

The nine lessons do not make you a hardware engineer. They make you a firmware engineer who can own the hardware boundary and knows when to call someone else.

### 11.9 Integration board specification — the working one-pager

This is the board from section 11.5. It is a **carrier for the STM32F411E-DISCO**, not a new MCU design. The Discovery is the known-good controller; the board supplies the protected power boundary, protected I/O, one sensor, one actuator, and test points.

**Working name:** FWB-1 firmware-boundary carrier.

**Scope:** one 2-layer board, 100 × 100 mm class, 5 V logic input, 5–12 V field input, STM32F411E-DISCO controller. No isolation, no motor drive, no switched-mode supply design, no 4-layer stackup.

#### Block diagram

```text
J1 5 V logic ── F1 ── D1 TVS ── Q1 reverse FET ── C1 ── 5 V rail
                                                        ├── J2 Discovery 5 V
                                                        ├── U1 3.3 V LDO ── 3.3 V rail
                                                        └── TP_5V

3.3 V rail ── I2C pull-ups, sensor, input clamps, UART, SWD, TP_3V3

J3 field 5–12 V ── F2 ── D2 TVS ── C2 ── J4 LOAD+
J4 OUT1–OUT4 ── Q2–Q5 low-side MOSFETs ── GND
MCU GPIO ── Rser ── clamp ── J5 digital in
MCU GPIO ── Rgate ── Q2–Q5 gates
MCU I2C ── J6 sensor
MCU ADC ── RC ── clamp ── J7 analog in
MCU UART ── J8; MCU SWD ── J9
```

#### Power tree and current budget

| Rail | Source | Loads | Budget |
|---|---|---|---|
| 5 V logic | J1, 5 V ±5%, 1 A supply | Discovery, U1, LEDs | 350 mA |
| 3.3 V | U1 LDO from 5 V | sensor, pull-ups, clamps, logic | 150 mA |
| Field | J3, 5–12 V, 1 A supply | relays, lamps, solenoids | 1 A total, 0.5 A per channel |

- Do not power field loads from the 5 V logic rail.
- The Discovery is normally powered from its ST-LINK USB during debug. J2 optionally feeds it from the carrier 5 V rail. Use one source at a time and verify the Discovery power-select jumper before connecting both.
- If the Discovery is USB-powered and the carrier has its own 5 V, power the Discovery first and the carrier second; power down in reverse. This prevents the I2C pull-ups and clamps from backfeeding the MCU pins.
- The carrier 3.3 V rail is separate from the Discovery 3.3 V pin. They are both 3.3 V nominal, but they are not tied together.

#### Connector pinout

| Connector | Pins | Function |
|---|---|---|
| J1 logic power | 1 = +5 V, 2 = GND | Protected logic input |
| J2 Discovery power | 1 = carrier +5 V, 2 = Discovery 5 V pin | Jumper; fit only when the carrier powers the Discovery |
| J3 field power | 1 = +5–12 V, 2 = GND | Protected field input |
| J4 load outputs | 1 = LOAD+, 2 = OUT1, 3 = OUT2, 4 = OUT3, 5 = OUT4, 6 = GND | Low-side switches; loads connect between LOAD+ and OUTx |
| J5 digital inputs | 1–4 = IN1–IN4, 5 = GND | 0–5 V inputs, clamped to 3.3 V |
| J6 I²C | 1 = 3.3 V, 2 = GND, 3 = SDA, 4 = SCL | Sensor header |
| J7 analog | 1 = AIN, 2 = GND, 3 = 3.3 V | 0–3.3 V input; 3.3 V pin powers a potentiometer |
| J8 UART | 1 = 3.3 V, 2 = GND, 3 = TX, 4 = RX | 3.3 V logic, cross-connected to the USB-UART |
| J9 SWD | 1 = 3.3 V, 2 = GND, 3 = SWDIO, 4 = SWCLK, 5 = NRST | ST-Link header |

Use 2.54 mm headers for logic and 5.08 mm screw terminals for power and loads. Put the voltage and polarity on the silkscreen next to every connector.

#### Protection and value table

| Reference | Part | Value / rating | Purpose |
|---|---|---|---|
| F1 | Resettable polyfuse | 0.5 A hold, 1 A trip | Limit logic fault current |
| D1 | SMBJ5.0A (or SMBJ6.0A for margin) | Standoff 5 V, clamp about 9 V | Logic input surge clamp |
| Q1 | AO3401 or IRF9540N | −30 V, ≥2 A, Rds(on) < 100 mΩ | Reverse-polarity protection |
| C1 | Electrolytic + ceramic | 100 µF/16 V + 100 nF/50 V | Input bulk and high-frequency decoupling |
| U1 | HT7333, ME6211, or AMS1117-3.3 | 3.3 V, ≥250 mA | Carrier 3.3 V rail |
| C3, C4 | Ceramic or tantalum | 10 µF input, 10 µF + 100 nF output | Regulator stability and decoupling |
| F2 | Resettable polyfuse | 1 A hold | Limit field fault current |
| D2 | SMBJ12A for 12 V field, SMBJ5.0A for 5 V field | Standoff at or above field voltage | Field surge clamp |
| C2 | Electrolytic + ceramic | 100 µF/25 V + 100 nF/50 V | Field bulk and decoupling |
| Q2–Q5 | AO3400 | 30 V, ≥2 A, logic-level | Low-side load switches |
| D3–D6 | 1N5819 | 40 V, 1 A | Flyback clamp across each load |
| Rgate | 100 Ω | 1/4 W | Gate damping |
| Rgpd | 100 kΩ | 1/4 W | Gate pull-down, keeps the load off during reset |
| Rser | 1 kΩ | 1/4 W | Limit input clamp current |
| Dclamp | BAT54S | Dual Schottky | Clamp input to 3.3 V and GND |
| I²C pull-up | 4.7 kΩ for 100 kHz, 2.2 kΩ for 400 kHz | 1/4 W | Bus pull-up to 3.3 V |
| Analog RC | 1 kΩ + 100 nF | Cutoff about 1.6 kHz | Anti-alias and source filter |
| Analog clamp | BAT54S | Dual Schottky | Protect the ADC pin |

**Value checks**

- Input clamp current at 5 V: $I = (5 - 3.3)/1000 = 1.7$ mA. Safe for a BAT54S.
- LDO dissipation at 150 mA: $P = (5 - 3.3) \times 0.15 = 0.26$ W. An SOT-223 package is fine with a small copper area.
- MOSFET dissipation at 0.5 A with 30 mΩ: $P = I^2 R = 7.5$ mW. The package is not the limit; the connector and trace are.
- Fuse margin: the 5 V logic budget is about 350 mA, so a 0.5 A hold fuse does not trip in normal operation.

**Regulator note:** the AMS1117 needs a tantalum or electrolytic output capacitor for stability; a lone low-ESR ceramic can make it oscillate. If you want ceramic-only output capacitors, use HT7333 or ME6211 and follow its datasheet. This is a real trap, not a preference.

**Flyback note:** fit D3–D6 across the load terminals, cathode to LOAD+. For a relay, that is across the coil. A flyback diode across the MOSFET instead of the load is wrong: it does not clamp the inductive current.

**Clamp note:** for the BAT54S input clamp, connect the center tap to the signal, one end to GND, and the other to 3.3 V. The same wiring works for a BAV99. Check the pinout in the datasheet; the three pins are not interchangeable.

**I²C note:** 4.7 kΩ is fine for 100 kHz. For 400 kHz, use 2.2 kΩ and check the rise time with the scope and the actual bus capacitance.

#### Board and mechanical

- 2-layer, 1.6 mm FR-4, 1 oz copper, 100 × 100 mm class.
- Four 3.2 mm mounting holes, one at each corner, with keep-out for the screw heads.
- Ground pour on the bottom layer; stitch it to the top ground around the board edge and near the connectors.
- Logic and field returns meet at one point near the power input. Do not run field current through the logic ground.
- 5 V and 3.3 V traces at least 0.5 mm; field and load traces at least 1 mm; reinforce with solder if using perfboard.
- Keep U1 input and output capacitors close to the pins. Keep the field switching nodes and the relay terminals away from the I²C and analog traces.
- Label every connector, polarity, voltage, and test point on the silkscreen.
- Add a board name, revision, date, and a “5 V logic / 5–12 V field” warning.

#### Test points

Provide a loop or pin for each of these:

- TP_5V, TP_3V3, TP_GND (at least two ground points)
- TP_NRST, TP_SWDIO, TP_SWCLK
- TP_SDA, TP_SCL
- TP_TX, TP_RX
- TP_AIN
- TP_OUT1 through TP_OUT4 (the drain nodes)
- TP_FIELD+ and TP_FIELD− (or the field ground)

#### Bring-up order

1. **Unpowered checks.** Visual inspection. Continuity from J1 +5 V to U1 input, and from U1 output to the 3.3 V rail. Check for shorts between 5 V, 3.3 V, field, and GND.
2. **Power the 5 V rail only.** Current limit 100 mA. No Discovery, no field supply, no loads. Verify 5 V and 3.3 V with the DMM. Record the input current.
3. **Check the protection parts.** Confirm D1, Q1, U1, and the electrolytic polarity before inserting anything expensive.
4. **Connect the Discovery.** Set J2 according to the chosen power source. Verify ST-Link detects the MCU. Flash a blink and a UART hello.
5. **Re-measure the rails under load.** 5 V and 3.3 V should stay within ±5%. Check U1 temperature.
6. **Digital inputs.** Jumper each input to 3.3 V and to GND. Read the pin in firmware. Measure the clamp node with the DMM and scope.
7. **Digital outputs.** Start with an LED and resistor. Then a relay with a flyback diode. Capture the drain waveform and check the overshoot at turn-off.
8. **I²C.** Connect the sensor. Scan the bus. Scope SDA and SCL; measure rise time and verify the pull-ups.
9. **Analog input.** Connect a potentiometer. Compare the ADC counts with the DMM at three points. Short the input to GND and measure the noise.
10. **Field supply.** Connect a 12 V load through J3/J4, current-limited. Verify the flyback clamp and the FET temperature.
11. **Fault injection.** Reverse J1 with the current limit set. Short one output. Disconnect I²C during operation. Record what protected the board and what did not.
12. **Thermal check.** Run at full load for 10 minutes. Record U1, Q2–Q5, the connectors, and the board ambient.
13. **Write the bring-up log.** Predicted versus measured, failures, fixes, and scope captures.

#### Acceptance criteria

- 5 V and 3.3 V stay within ±5% from no load to full load.
- Logic input clamp current stays below 2 mA at 5 V.
- A digital output switches 0.5 A with less than 0.6 V across the MOSFET.
- I²C rise time meets the bus specification at the chosen speed.
- The ADC reads within ±2% of the DMM at midscale.
- Reverse polarity on J1 causes no damage.
- No component exceeds 70 °C at 25 °C ambient after 10 minutes at full load.
- Every I/O has a test point and a firmware test.
- The bring-up log is complete and includes at least one injected fault.

#### What this board proves

| Board block | Lesson it exercises |
|---|---|
| J1, F1, D1, Q1, C1 | 11 — power input, reverse polarity, inrush, TVS/fuse |
| U1 and its capacitors | 12 — linear regulator, stability, thermal |
| Discovery carrier, J2, J9, reset | 14 — MCU minimum system, boot, debug |
| J6, J8, pull-ups, series resistors | 19 — I²C/UART, level shifting, bus debug |
| J5, Q2–Q5, D3–D6 | 6 — switching a load, flyback, input protection |
| J7 | 2 and 15 — RC filter; ADC contract if the analog input is fitted |
| Bring-up log and fault injection | 20 — current limit, probe loading, bring-up discipline |
| Calculations and decoupling | 1, 2, 3 — loads, RC, return paths |

#### Deliberately omitted

- Isolation, 24 V industrial inputs, 4–20 mA loops, RS-485, CAN, Ethernet.
- Motor drive, high-power gate drive, BLDC, encoders.
- Switched-mode supply design; a 12 V to 5 V buck module can be added later (Lesson 13).
- 4-layer stackup, controlled impedance, EMC certification.
- Precision analog, low-noise design, battery management.

#### Minimum version

If the full board is too much, build this first:

- Discovery headers and J2 power select.
- J1 with F1, D1, Q1, C1.
- U1 3.3 V LDO with C3 and C4.
- Two digital inputs and two digital outputs with flyback diodes.
- One I²C header.
- SWD and UART headers, reset/boot access.
- Test points on 5 V, 3.3 V, GND, SDA, SCL, and one output.

That is enough for the capstone evidence. Add the analog input, the other channels, and the field supply later.

### 11.10 Ready hardware — being handed a board to write firmware on

The firmware/integration path is not only about building your own board. A large part of integration work is: someone hands you a board, and you write the firmware that runs on it.

The nine lessons cover this scenario. You do not need the board-design half of the course.

**What you need from the nine**

- **Lesson 1:** Read the board schematic; calculate node voltages; check logic margins on GPIO.
- **Lesson 2:** Predict how fast a pin rises; understand why a scope probe changes the signal.
- **Lesson 3:** Find where return current actually flows on someone else's PCB.
- **Lesson 6:** Understand what happens when your firmware toggles a relay, MOSFET, or LED driver on that board.
- **Lesson 11:** Verify the board survived plug-in; check rails before connecting firmware.
- **Lesson 12:** Check that 3.3 V / 5 V rails are stable before the MCU boots.
- **Lesson 14:** Reset, clock, boot straps, debug — can you even talk to the chip?
- **Lesson 19:** Debug a bus on an existing board instead of guessing.
- **Lesson 20:** Power up current-limited, measure rails before signals, write down what you measured.

**Read only when the board actually has it**

| Board feature | Lesson to read then |
|---|---|
| Op-amp or comparator front end | 7 |
| ADC input from the board | 15 |
| Sensor module (temp, accel, pressure) | 16 |
| Shunt or current-sense amplifier | 17 |
| Relay, solenoid, or motor drive | 18 |
| Optocouplers or digital isolators | 21 |
| Brushed DC, BLDC, or stepper drive | 22–25 |
| Encoder, Hall, or resolver | 26 |
| High-power DC link or contactors | 28 |
| Hardware fault or trip pins | 29 |
| RS-485, CAN, USB, Ethernet port | 30–32 |
| Bring-up noise, grounding, shielding | 33 |

You do not need to master these up front. Read the relevant section when the board in front of you forces you to.

**Not needed when the board is ready**

These are for the person who lays out the PCB. If the board is already in your hands, skip them:

- **4** Transmission lines / 50 Ω
- **5** Crystals and clock design
- **8** PDN (power distribution network) design
- **9** Signal integrity
- **10** EMC / ESD / safety / DFM design
- **13** Switched-mode supply design
- **27** Power-stage layout, thermal, current-sense routing
- **34–35** Capstones (designing a board from scratch)

**Bring-up on ready hardware**

1. Get the schematic and the board. Identify power rails, MCU part number, debug header, and every connector.
2. Power up current-limited. Verify 5 V and 3.3 V before touching firmware.
3. Connect ST-Link / SWD. Can you read the device ID? Is reset behaving?
4. If there are sensors or EEPROMs on I²C, scan the bus. Scope SDA/SCL rise time.
5. Toggle a GPIO that drives a MOSFET or relay. Check for flyback, overshoot, or unexpected load.
6. Document bring-up: what rail came up first, what failed, what you fixed.

MDCS is proof you can do exactly this: it was firmware, interfaces, timing, and validation integrated across an existing hardware boundary. Being handed a board and writing firmware on it is the same muscle.

### 11.11 Path B — full design course — complete

**Status:** complete — All 35 lessons delivered as full seven-part lessons with working benches, rendered diagrams, editable schematics, and netlist copies.

#### Audience
Embedded hardware designer — the person who designs the board, chooses the power stage, lays it out, and owns the thermal, EMC, and safety case. Path B is the original full course; Path A defers it, not cancels it.

#### Scope
All 35 lessons, full seven-part format. Path B uses the complete course map in section 4 and the seven-part lesson format in section 2. Nothing is skipped. Path B is Path A plus Blocks 3–4 at full lesson depth, plus the Lesson 34 and Lesson 35 capstones.

#### Lessons 1–20
Full, seven-part lessons — identical to Path A. These are delivered and validated (sections 4 and 9).

#### Lessons 21–35
Full seven-part lessons for all of 21–35, none skipped:

| Lesson | Block | Topic | What it buys |
|---|---|---|---|
| 21 | Power and motor drive | Isolation, optocouplers, digital isolators, CMTI | Design an isolation barrier; choose an isolator; verify creepage and clearance |
| 22 | Power and motor drive | Gate drive, dead time, high-side / 3-phase | Draw an isolated gate drive; specify dead time and shoot-through protection |
| 23 | Power and motor drive | Brushed DC drives | H-bridge, current sense, PWM control, recirculation |
| 24 | Power and motor drive | BLDC / PMSM inverters | 3-phase inverter, commutation, FOC interface, shunt window |
| 25 | Power and motor drive | Steppers | Microstepping, current regulation, resonance avoidance |
| 26 | Power and motor drive | Encoders, Hall, resolvers | Position feedback, index pulse, noise immunity, wiring |
| 27 | Power and motor drive | Power-stage layout, thermal, current-sense routing | Kelvin sensing, gate-loop inductance, thermal vias, copper pours |
| 28 | Power and motor drive | Precharge / braking, high-power DC link, contactors | Inrush limiting, brake chopper, DC-link capacitance, contactor sequencing |
| 29 | Industrial I/O and communications | Trip logic, comparator overcurrent, desaturation | Hardware trip that does not depend on firmware; blanking, hysteresis |
| 30 | Industrial I/O and communications | UART / RS-485 / Modbus | Differential drivers, termination, bias, fail-safe, network topology |
| 31 | Industrial I/O and communications | CAN / CAN FD | Termination, bit rate vs cable length, fault confinement, transceiver choice |
| 32 | Industrial I/O and communications | USB / Ethernet / connectors | USB PHY, magnetics, ESD protection, connector strain relief |
| 33 | Industrial I/O and communications | System integration, EMC pre-scan, shielding, grounding | System-level EMC, shield termination, common-mode choke, pre-compliance |

#### Lesson 34 — capstone
Full capstone: isolated MCU-based motor-drive interface or isolated DAQ. A reproducible board, firmware, test plan, and fault-injection matrix.

**Capstone scope:**
- Full schematic and 4-layer (or appropriate) stackup design.
- Power stage, gate drive, isolation, and protection designed from Lesson 21–28 material.
- Industrial communications per Lesson 29–33 as fitted to the chosen interface.
- Firmware that runs the board (driver, state machine, or bootloader) written without AI reliance.
- Test plan and fault-injection matrix documented.
- Another engineer must be able to reproduce the board and the test plan.

#### Lesson 35 — capstone
Full capstone: USB-C powered STM32F411CEU6 handheld controller board. A reproducible 4-layer board with USB-C 5 V sink/data, dual-source 3.3 V power ORing with protected SWD debug power, OLED I²C, clickable quadrature encoder, three user buttons, firmware contract, bring-up plan, and fault-injection matrix.

**Capstone scope:**
- STM32F411CEU6 UFQFPN48 minimum system, 8 MHz HSE → 96 MHz SYSCLK / 48 MHz USB, exposed-pad ground/thermal vias, VCAP_1 decoupling.
- USB-C 16-pin receptacle with independent CC1/CC2 5.1 kΩ Rd, USBLC6-2SC6 ESD, 500 mA PPTC + TVS, AP2112K-3.3, and TPS2116 automatic power mux with protected 3.3 V-only SWD header.
- 0.96 in 128 × 64 SSD1306 I²C OLED header, 2.2 kΩ pull-ups, clickable EC11-style encoder below the OLED, two buttons left, one right, test points, and M3 mounting holes on an 80 × 55 mm 4-layer stackup.
- Five validated capstone benches: power OR/switchover/back-feed, USB-C CC and D+ attach, LDO load step/PTC drop, OLED I²C rise time, and encoder/button RC filtering.
- Firmware contract (USB device, OLED, encoder/buttons, VBUS sense, reset/boot, watchdog), bring-up tests T0–T11, fault-injection matrix, BOM, and layout handoff checklist.

#### Depth
Full derivation, design variants, multiple benches, layout, thermal, EMC, safety. Path B does not defer to reference notes; each lesson is a complete design treatment with hand calculations, simulation, and bench verification.

#### Artifact
Fifteen full lessons (21–35), including the Lesson 34 isolated motor-drive capstone and the Lesson 35 USB-C STM32F411CEU6 handheld-controller capstone board, firmware, test plan, and fault-injection matrix.

#### What it proves
Can design, lay out, and own the block — power stage, gate drive, motor drive, isolation, industrial communications, thermal, EMC, and safety case.

#### Selection rule
Choose B when the job is "design the board, choose the power stage, lay it out, and own the thermal, EMC, and safety case."

#### Work
All four lesson batches beyond Path A are complete:
1. Lessons 21–28 (power and motor drive block) — all delivered.
2. Lessons 29–33 (industrial I/O and communications block) — all delivered; reference-track notes 29–31 remain as summaries alongside full-lesson upgrades.
3. Lesson 34 capstone — delivered.
4. Lesson 35 capstone — delivered.

#### Delivery status
All 15 lessons (21–35) are delivered as full seven-part lessons with working benches, figures, editable schematics, and netlist copies. Reference-track notes 29–31 remain available as summaries alongside their full-lesson upgrades.

#### Completion criteria (Path B)
A Path B lesson is done when you can, without notes:
- Explain the physical picture in one paragraph.
- Derive the key equation and state its assumptions.
- Predict the bench's key numbers within roughly 10–20%.
- Name the main trap and the measurement that catches it.
- Sketch the circuit and the return path.
- Produce a layout sketch or checklist for the block, including creepage, clearance, thermal path, and return path where applicable.

A block is done when you can draw its architecture and explain its interfaces and failure modes. Each capstone is done when someone else can reproduce your board and your test plan.

#### What Path B gives and does not give

**What it should give you**
- Design a correct low-speed mixed-signal board and a controlled-impedance 50 Ω board from a real fab stackup.
- Interface a 3-phase inverter, a gate driver, current sensors, an encoder, and a fault trip chain without treating the power stage as a black box.
- Own the thermal, EMC, and safety case for a board you designed.
- Read a datasheet and extract the numbers that matter for power components, isolators, and transceivers.
- Produce a schematic, layout checklist, bring-up plan, and test evidence a reviewer can follow.

**What it does not give you**
- IC layout, semiconductor process physics, full control theory, RF antenna design, or safety certification sign-off.
- A licence to work on live mains; high voltage and motor buses can kill.
- A job, a client, or an income.
- The ability to debug any arbitrary board without measurements.

#### When to expand
- Path B is already the full expansion. There is no further track beyond B in this curriculum; if a niche emerges inside B (for example, motor drives become the primary focus), deepen that block with extra benches and variants rather than creating a new path.
