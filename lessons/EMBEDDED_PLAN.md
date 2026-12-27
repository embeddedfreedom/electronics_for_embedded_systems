# Electronics for Embedded Systems — From Absolute Basics to Motor Drives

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


**Status:** Lessons 1–35 are written and validated. The current default remains **Path A** (section 11.0), with the nine reference notes for 21–26 and 29–31 written and the 1–20 sourcing audit and index updates complete. Lessons 21–35 have all been delivered as full seven-part lessons with working benches, rendered diagrams, editable schematics, and extracted netlist snapshots. The full 21–35 map remains below as **Path B** and is complete. The companion analog-course files (`../../analog_electronics_design/`: `LESSON1-17.md`, `LESSON18-25.md`, `LESSON26-42.md`, and `STUDY_PLAN.md`) are kept as reference but are no longer the main path.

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
- **References:** official [Ngspice tutorials](https://ngspice.sourceforge.io/tutorials.html) and [documentation](https://ngspice.sourceforge.io/docs.html) for control language, batch mode, and KiCad/Eeschema walkthroughs.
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

Lessons 21–28 are delivered as full seven-part lessons with benches, figures, editable schematics, and extracted netlist snapshots.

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

Lessons 29–33 are delivered as full seven-part lessons with benches, figures, editable schematics, and extracted netlist snapshots.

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
- **Lessons 21–26 — delivered.** Galvanic isolation and isolated supplies, high-side/3-phase gate drive, brushed DC/H-bridges, BLDC/PMSM inverters, stepper drives, and encoder/Hall/resolver/position interfaces. Each has a full seven-part lesson, benches, figures, editable schematics, and extracted netlist snapshots.
- **Lessons 27–28 — delivered.** Power-stage layout/thermal/current-sense routing, and precharge/braking/DC-link protection (full Path B depth).
- **Lessons 29–33 — delivered.** Trip logic, UART/RS-485/Modbus, CAN/CAN FD, USB/Ethernet/connectors, and system integration (full Path B depth; reference-track notes 29–31 remain as summaries).
- **Capstone — Lesson 34 — delivered.** Isolated MCU-based motor-drive interface or isolated DAQ.
- **Capstone — Lesson 35 — delivered.** USB-C powered STM32F411CEU6 handheld controller board with 4-layer stackup, power ORing, protected SWD debug power, OLED, encoder/buttons, firmware contract, and fault-injection matrix.

---

## 10. Learning guide — how to work through the material

The goal is not to finish 35 lessons. The goal is to be able to design, bring up, and debug a board, and to explain why it works. Treat each lesson as a small project, not a chapter to read.

If you come from firmware, you are not starting from zero. You already debug timing, state, and interfaces. The new skills are reading a schematic, estimating an analog number, and measuring without lying to yourself. You do not need prior circuit intuition. You need algebra, unit discipline, and the willingness to predict before you measure. Section 12 is a standalone, deliberate-practice manual for building that intuition; it maps every drill to these lessons and to the companion analog course in `../../analog_electronics_design/`.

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
- **Ngspice tutorials and documentation** ([tutorials](https://ngspice.sourceforge.io/tutorials.html), [docs](https://ngspice.sourceforge.io/docs.html)) for control blocks, batch-mode behavior, and KiCad/Eeschema simulation walkthroughs.
- **TI Precision Labs** ([video series](https://www.ti.com/en-us/design-development/educational-resources/video/series/precision-labs)) for op-amps/comparators (Lesson 7), ADC and sensor front ends (15–17), power (12–13), protection/ESD (10, 19), and gate-drive/motor interfaces (21–29).
- **MIT OCW [6.002 Circuits and Electronics](https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/)** and **[6.622 Power Electronics](https://ocw.mit.edu/courses/6-622-power-electronics-spring-2023/)** for the theory behind Lessons 1–9 and the power stages in 12–13 and 21–28.
- **Robert Feranec / FEDEVEL**, **Rick Hartley**, and **Eric Bogatin** ([YouTube channel](https://www.youtube.com/@RobertFeranec), [proper grounding talk](https://resources.altium.com/p/us-how-to-achieve-proper-grounding-rick-hartley-expert-live-training), [Bogatin's SI videos](https://www.colorado.edu/faculty/bogatin/youtube-videos)) for layout, return paths, stackups, SI/PI, and EMC in Lessons 3–4, 8–10, 27, and 33.
- **Phil's Lab** ([YouTube channel](https://www.youtube.com/@PhilsLab)) for mixed-signal MCU, USB, and KiCad board-design videos relevant to Lessons 14, 19, 32, and the Lesson 35 capstone.
- Keep `PCB_COMPONENT_MATH.md` open while doing the numericals. Add your own entries when a lesson gives you a better form.

### 10.5 Bench and notebook discipline

- Run every `.cir` from `embedded_sim/` so the `wrdata` files land in that directory, not in the repository root.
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

**Status.** Lessons 1–35 are complete. Path A's nine reference notes (21–26, 29–31), twelve mechanism benches, 1–20 sourcing audit, and index updates are written. Lessons 21–35 are delivered as full seven-part lessons with working benches, figures, editable schematics, and extracted netlist snapshots; the reference notes remain available as summaries.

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

**Status:** complete — All 35 lessons delivered as full seven-part lessons with working benches, rendered diagrams, editable schematics, and extracted netlist snapshots.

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
- STM32F411CEU6 UFQFPN48 minimum system, 8 MHz HSE → 84 MHz SYSCLK / 48 MHz USB, exposed-pad ground/thermal vias, VCAP_1 decoupling.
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
All 15 lessons (21–35) are delivered as full seven-part lessons with working benches, figures, editable schematics, and extracted netlist snapshots. Reference-track notes 29–31 remain available as summaries alongside their full-lesson upgrades.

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

---

## 12. Growing circuit intuition — a deliberate-practice manual

This section is the instruction manual for developing circuit intuition. It is written for a BE/ECE graduate who already has the equations but wants the physical judgment of an experienced hardware engineer. It is generic enough to use on any schematic; every drill is also mapped to this course and to the companion analog course in [`../../analog_electronics_design/`](../../analog_electronics_design/README.md).

One rule drives everything here:

> **You do not read your way into intuition. You predict, test, find the mismatch, explain it, and repair your mental model.**

### 12.1 What circuit intuition actually is

Circuit intuition is **calibrated prediction**. It is the ability to look at a schematic and quickly form a defensible mental simulation before doing algebra or opening a simulator: where current flows, where the return current goes, what limits the behavior, what happens first when power is applied, and how the circuit fails.

It has five layers. Most people who say “I have no intuition” are missing one specific layer, not all five.

| Layer | The question it answers | What it sounds like when trained | What failure looks like |
|---|---|---|---|
| **Topology** | Where does every current come from, go, and return? | “That gate loop is 3 cm wide; its return must come back under the trace.” | Treating ground as a single ideal node; missing a hidden supply path. |
| **Magnitude** | What is the dominant number, and is it sane? | “100 µA through 10 kΩ is 1 V, so the ADC input is loaded.” | Calculating a 0.001 error with a 10% model; not noticing 10 W in a 0603. |
| **Dynamics and energy** | What stores energy, what time constant sets the response, where does the energy go? | “That 1 µF and 10 Ω give 10 µs; the 1 ms bounce is 100× slower.” | Confusing steady state with startup; ignoring inrush or inductive energy. |
| **Device and non-ideality** | Which region is the device in, and which datasheet limit matters? | “At 1 A this BJT is not saturated; VCE is 1 V, not 0.2 V.” | Using an ideal diode until it burns; ignoring ESR, Coss, Qg, ESR, bias current, temperature. |
| **Fault and measurement** | What could cause this symptom, and how would I distinguish the causes? | “The rail dips only on motor start: check PTC drop, cap ESR, and the shared ground first.” | Asking “what is broken?” instead of “which test separates hypothesis A from B?” |

**For a BE/ECE graduate specifically:** you start with an advantage in analysis, transfer functions, and math. The usual gap is the bridge from a symbolic answer to a physical picture: estimating before calculating, knowing typical part values, tracking parasitic and return paths, and debugging with a measurement. The drills below deliberately train that bridge. Do not try to replace the degree with hand-waving; use the math to sharpen the estimate.

### 12.2 The core loop — use it for every lesson and every board

Every study session should run this loop. Keep each pass short; the number of passes matters more than long reading.

| Step | Time | What you do | Output |
|---|---:|---|---|
| 1. Contract | 5 min | State the physical job of this circuit and the one thing that would make it fail. | One sentence: inputs, outputs, limits, failure. |
| 2. Predict | 10 min | Before reading the derivation or opening the netlist, estimate the key numbers: DC point, time constant, peak, steady state, loss, tolerance. Include sign and units. Mark confidence (low/medium/high) and assumption. | Prediction table with numbers. |
| 3. Derive | 15–30 min | Do the hand derivation with the lesson closed. Where a formula has a “small” approximation, state when it breaks. | Equations with assumptions named. |
| 4. Test | 15 min | Run the ngspice bench or build the low-voltage circuit. Record what you actually measured. | Raw result with model/part and test conditions. |
| 5. Compare and explain | 10 min | Compute the error. Explain the direction and size of the difference. If you got the right number for the wrong reason, record that too. | “I predicted X because A; measured Y because B; we differ because C.” |
| 6. Perturb | 10 min | Change exactly one parameter (R, C, L, load, temperature, length, bias, pull-up). Predict the direction before running. | One-row before/after result with explanation. |
| 7. Teach and store | 5 min | Close the notes. Draw the circuit and state the physical picture in two minutes. Write one reusable rule and one question to test later. | “Rule: …” and a spaced-recall cue. |

**Lab-notebook entry template** (paper or Markdown):

```text
Date:
Circuit / lesson:
Question:
My prediction:        quantity, value, unit, sign, confidence
Assumptions:
Hand derivation:
Simulation / build:    model or part, conditions
Measured:
Gap:
Most likely cause:
One-parameter perturbation (predicted → measured):
Reusable rule:
Next question:
```

Five rules make the loop work:

1. **Predict before you look.** A prediction does not need to be right. It needs to be explicit, so the comparison can teach you something.
2. **Use units and sanity checks.** Estimate with three independent anchors: power, current, and time constant (or geometry).
3. **Change one thing at a time.** If you change R and C together, you learn nothing about cause.
4. **Explain the direction before the magnitude.** “Increasing the pull-up slows the rise” is intuition; the number builds precision.
5. **Treat simulation as a hypothesis.** It is an algebraic experiment on your model. Real parts have tolerances, temperature, DC bias, and parasitic elements the model does not include.

### 12.3 Ten repeatable drills

Use one or two drills per lesson. They are generic; the examples show where they fit in this curriculum.

#### Drill 1 — Current-path redraw from memory

Close the lesson. On blank paper, redraw only the circuit topology: power source, every load, every switch/device, and the return path. Draw arrows for current in at least two states (off/on, charging/discharging, fault). Then mark the high-$di/dt$ loop and the highest-impedance node.

Check against the lesson; repeat until you can do it in under two minutes. This builds the first layer of intuition and catches the most common beginner error — believing ground is a perfect universal sink.

Where: EFE Lessons 1–3, 6, 8, 11, 14, 18, 21–22, 27; analog course Lessons 8, 11, 27, 31; `NETWORK_AND_LINES_THEORY.md` §1.7, §9.5–9.6.

#### Drill 2 — The 60-second estimate

Before reading the worked example, make a table with four rows: current, voltage, time/frequency, power/temperature. For each row, estimate by one dominant equation and state the neglected term. Example: “LED current ≈ (3.3 − 2.0 V) / 330 Ω ≈ 4 mA; ignore 2 Ω trace — it changes the answer by <1%.”

Then compare with the lesson's worked example and simulation. Record the ratio, not just whether you were “close.” A 3× error in a first estimate is useful if you can name the missing factor.

Where: every lesson; EFE 1–2, 6–8, 11–13, 15–17, 35; analog course 1–34.

#### Drill 3 — Limits and extremes

Ask what the circuit does when each element goes to its extreme. This is the fastest way to find hidden assumptions and failure modes:

- $R \to 0$ or $\infty$; $C \to 0$ or $\infty$; $L \to 0$ or $\infty$.
- $f \to 0$ or $\infty$; $t \to 0^+$ or $t \to \infty$.
- Load current $I_L = 0$, rated, shorted; ambient hot/cold; supply at minimum/maximum.
- Pull-up too weak/too strong; gate resistor too small/too large; divider output loaded/open.

For each extreme, write the expected result in one line. Example: as $f \to \infty$, a capacitor approaches a short, an inductor approaches an open, and the PCB trace's inductance and capacitance dominate. In a real regulator, as the load capacitor's ESR goes to zero, some LDO loops become less stable, not more.

Where: EFE 2, 4, 5, 8, 11–14, 21–22, 28, 35; analog course 1–4, 18–19, 28, 33–34, 37; network §3, §8.5, §9.6.

#### Drill 4 — One-parameter sweep on paper, then in SPICE

Choose one parameter with a clear causal path. Predict both the direction and approximate new value; then run the bench and explain the gap. Good parameters are not always “obvious” ones: include ESR, load capacitance, trace length, bias current, β, temperature, or pull-up value.

Examples:

- EFE 2/35: change an RC filter from 10 nF to 100 nF with 10 kΩ. $\tau$ rises 10×; a 200 µs bounce that was passed is now smoothed. Check the rise time and whether the slow edge still meets the input's $V_{IH}$ timing.
- EFE 4: change a line length or termination. Predict whether the reflection arrives before or after the first edge; use $t_{pd}$ in ns/mm.
- EFE 12: change output-cap ESR or load-step size. Predict the immediate ESR step, then the slower capacitor discharge, then loop recovery.
- EFE 19/35: change I²C pull-up from 2.2 kΩ to 4.7 kΩ at 100 pF. Predict rise time from $\tau=RC$ and the 30–70% factor $\ln(7/3)\approx0.85$.
- EFE 35: change encoder filter from 10 nF to 47 nF or 100 nF. Predict bounce crossing count, peak bounce voltage, and 10–90% rise; check whether the added delay violates the mechanical/firmware timing budget.

Where: nearly every embedded bench; especially EFE 2, 4, 8, 11–14, 19, 20, 22, 28, 35; analog course 1–4, 20, 28, 37.

#### Drill 5 — Three hypotheses for every discrepancy

When simulation or hardware disagrees with your prediction, write three candidate explanations before changing anything. Then choose the measurement that separates them. This trains diagnosis, not just analysis.

Template:

1. **Model/assumption:** ideal diode, fixed β, room temperature, no trace inductance, no load capacitance.
2. **Circuit/schematic:** wrong node, missing bias path, floating pin, back-feed through ESD diode, missing pull-up, swapped differential pair.
3. **Measurement:** probe loading, ground-lead inductance, wrong attenuation, RMS vs peak, aliasing, current-sense burden voltage, wrong trigger/reference.

Do not “fix” the circuit until you have a measurement that discriminates between at least two of these. Where: EFE 14, 20, 33; analog course 29, 34; network §10.4. This is also the core skill behind Lesson 20 and 35's fault-injection matrices.

#### Drill 6 — Break it on purpose

Take a working bench or board and introduce one fault: remove the flyback diode, remove the input decoupling, float BOOT0, add 100 pF to an op-amp input, open the I²C pull-up, short a TVS, reverse the supply through a body diode, or connect probe ground to a non-ground node (simulation first; on bench only in low-voltage, current-limited conditions). Predict the symptom before applying the fault, then measure it.

Fault injection is how you acquire “symptom → suspect” links. It is also how the capstone fault matrices in EFE Lessons 20, 34, and 35 were built.

Where: EFE 6 (relay without flyback), 8 (PDN without decoupling), 10–11 (TVS/fuse/PTC), 14 (boot/reset faults), 19 (bus pull-up/series damping), 20 (probe loading), 22 (shoot-through), 35 (power OR/back-feed, 10 kΩ D+), and analog course 27–29, 34.

#### Drill 7 — Teach back without notes

Once per lesson, explain the circuit to an imaginary junior engineer in 90 seconds, no notes: what it does, the physical picture, the key equation, the dominant limit, the main trap, and the one measurement that proves it works. Then write down every pause or hand-wave. Those are your real weak points.

For a harder version, draw the block diagram from memory and label the interface signals: source, protection, conversion, load, return, and firmware contract.

Where: every EFE lesson; especially EFE 14, 20, 32–33, and either capstone 34 or 35. Analog course Lessons 18–19, 25, 28–30, 37.

#### Drill 8 — Datasheet treasure hunt

Read the first page and the relevant table of a real part, not the whole datasheet. Before the lesson's model, answer seven questions:

1. Absolute maximum and recommended operating conditions.
2. The one parameter that sets my error or loss (ESR, $R_{DS(on)}$, $Q_g$, $V_{BE}$, offset, $C_{iss}$, hold current, dropout).
3. How that parameter changes with voltage, current, temperature, and frequency.
4. What the test conditions were; what my conditions actually are.
5. What the pinout and package look like (thermal and routing implications).
6. What the datasheet does *not* guarantee; what I must measure or derate.
7. What the typical application circuit adds that my simplified lesson model omitted.

Compare the datasheet number with the lesson model and write down the direction of the real-world difference. Where: EFE 5 (crystal/ESR/$C_L$), 6 (MOSFET/BJT), 7 (op-amp), 8 (capacitor ESR/ESL), 12 (LDO), 14 (MCU), 21–22 (isolator/gate driver), 29 (comparator), 35 (TPS2116/AP2112K/USBLC6/OLED).

#### Drill 9 — Design the measurement before the circuit

For each important node ask: how would I measure it without changing it? Specify instrument, bandwidth, probe loading, reference point, and expected artifact. This turns “the simulator says so” into “I can prove it on the bench.”

Examples: a 10× scope probe adds roughly 10 MΩ in parallel with several pF; a 6-inch ground lead adds enough inductance to ring a fast edge; a DMM across a 3.3 MΩ node loads it; a current probe or shunt adds burden voltage; averaging can hide a once-per-second brownout.

Where: EFE 2, 3, 8, 15–17, 20, 27, 33; analog course 29, 34, 40; network §8, §9.5.

#### Drill 10 — Spaced recall and mixed sets

Schedule recall of each lesson's one-page card after 1 day, 3 days, 1 week, 2 weeks, and 1 month. The recall question is not “what is the formula?” but: “Draw the circuit from memory and predict the number that changes when X doubles.” Once a block is complete, do mixed questions from two earlier blocks. Interleaving feels harder because it is harder; that difficulty is what makes the model accessible outside the lesson's context.

Where: use each lesson's `## 7. Numericals to solve` section and the selected checks as a question bank; analog course `STUDY_PLAN.md` and `NETWORK_AND_LINES_THEORY.md` §§10.4, 11.2 supply extra mixed problems.

### 12.4 Lesson-by-lesson intuition map

Use this table to decide what *physical picture* to carry away from each block. The analog lesson numbers refer to the companion course in `../../analog_electronics_design/`; the network reference is the local `NETWORK_AND_LINES_THEORY.md` (also mirrored in the analog folder).

| Theme | Embedded lessons | Analog course / network reference | Mental picture to keep | Prediction / experiment to run |
|---|---|---|---|---|
| DC circuits, pins, loading | 1, 15–17 | AED 1, 9–10, 31; net §1–2 | Every voltage is a divider; a pin/ADC/load has source impedance; current needs a return. | Predict loaded/unloaded divider; compare with `lesson01_divider.cir`; load with a DMM/breadboard resistor. |
| RLC, time/frequency, decoupling | 2, 8, 28 | AED 1–4; net §3–4 | A capacitor is a frequency-dependent impedance and an energy store; trace/via inductance is real. | $RC$ rise/fall; change C ×10; predict droop, ringing, and bypass effect (`lesson02_*`, `lesson08_*`). |
| Copper, return paths, loop inductance | 3, 27 | net §9.5–9.6; AED 27 | Current returns to its source; minimize the *loop area* of high-$di/dt$ paths. | Draw the return path under a trace; compare shared-path ground bounce in `lesson03_ground_bounce.cir`. |
| Transmission lines and SI | 4, 9, 32 | net §8–9; AED 20, 28 | When the edge is comparable to the line delay, it is a transmission line, not a wire. | Predict reflection polarity with termination open/short/50 Ω; compare length vs $t_{pd}$. |
| Crystals and clocks | 5, 14 | AED 38; net §6.3 | A crystal is a resonant motional network; load caps, ESR, and loop layout set startup and ppm. | Estimate $C_L$, series/parallel resonance, and effect of doubling load cap. |
| Diodes, BJTs, MOSFETs, loads | 6, 18, 22 | AED 5–17, 19, 21 | A switch is a device in a region with voltage/current limits; inductive loads store energy that must go somewhere. | Flyback vs no diode; base/gate resistor; $V_{CE(sat)}$ or $R_{DS(on)}$ vs current; $Q_g$ and switching loss. |
| Op-amps, comparators, buffers | 7, 16–17, 29 | AED 18–25, 31–34 | Feedback trades gain for accuracy and impedance; every op-amp has GBW, slew, offset, and output limits. | Buffer a high-impedance source; add comparator hysteresis; predict saturation/clipping and recovery delay. |
| Power input, LDOs, converters | 8, 11–13, 28, 35 | AED 27–30, 37; net §9.6 | Power is a chain: protection → conversion → decoupling → load; loss is $VI$ and heat. | PTC drop + inrush; LDO load step ($\Delta V_{ESR}$ + droop); buck ripple vs L; reverse-feed path. |
| MCU minimum system and bring-up | 14, 20 | AED 29, 34, 38; net §6.3, §9.5 | Power, clock, reset, boot, and debug are prerequisites; measure before suspecting firmware. | Predict reset timing and probe loading; inject a boot/reset/rail fault; follow T0–T11 of L35. |
| ADC, sensors, current sense | 15–17 | AED 24, 29, 31, 34, 40; net §4.4, §7.7 | A measurement is an error budget from reference to pin: source impedance, settling, noise, offset, CMRR. | Predict LSB, kickback settling, divider error, shunt drop/power; compare with `lesson15_*`–`lesson17_*`. |
| Digital interfaces and ESD | 19, 30–32 | net §8–9; AED 34, 40 | Rise time is set by drive/termination/capacitance; ESD protection steers current away from the pin. | I²C pull-up vs bus capacitance; series damping vs ringing; TVS/series resistor clamping. |
| EMC, isolation, grounding | 10, 21, 33 | net §6.6, §9.5–9.7; AED 28, 40 | Noise couples through loops, common impedance, and capacitance; shields/chokes divert current. | CM vs DM signal; shield pigtail inductance; barrier capacitance and CMTI; near-field probe scan. |
| Motor/power stages | 21–29 | AED 11, 27, 37; net §3, §6.7 | Gate loops, bootstrap charge, dead time, shunt windows, and thermal paths are the circuit. | Dead time vs shoot-through; bootstrap droop; PWM ripple; shunt blanking; DC-link precharge. |
| Capstone integration and debug | 34, 35 | AED 31, 34, 37, 42; net §8–10 | A board is a set of contracts: power tree, clock, boot, buses, mechanical, thermal, and test access. | Use the capstone test plan, fault matrix, and design-review checklist; reproduce one failure and one fix. |

### 12.5 Numbers worth memorizing

Intuition needs an anchor library. Memorize a small set of orders of magnitude, including units and the *reason* for the number. Do not memorize isolated values without a physical check.

| Anchor | Rough value | Why it matters / source |
|---|---|---|
| $RC$ time constant | $1\,\text{k}\Omega \times 1\,\mu\text{F} = 1\,\text{ms}$; $10\,\text{k}\Omega \times 100\,\text{nF} = 1\,\text{ms}$; $10\,\text{k}\Omega \times 10\,\text{nF} = 100\,\mu\text{s}$ | First estimate for filters, debounce, reset, and sampling; EFE 2, 14, 35; AED 1–4. |
| RC step milestones | 10–90% $\approx 2.2\tau$; 30–70% $\approx 0.85\tau$; settling to 1% $\approx 5\tau$ | Turn a scope or transient result into an effective R and C; EFE 2, 19, 35. |
| Cutoff frequency | $f_c = 1/(2\pi RC)$: 1 kΩ + 100 nF ≈ 1.6 kHz; 1 kΩ + 1 µF ≈ 159 Hz; 100 Ω + 100 pF ≈ 15.9 MHz | Sanity-check filters and probe/scope bandwidth. |
| Capacitive reactance | $X_C = 1/(2\pi fC)$: 100 nF at 1 MHz ≈ 1.6 Ω; 100 nF at 10 MHz ≈ 0.16 Ω; 100 pF at 100 MHz ≈ 16 Ω | Why a bypass cap is not a short at every frequency; EFE 2, 8. |
| Inductive reactance | $X_L = 2\pi fL$: 1 µH at 1 MHz ≈ 6.3 Ω; 10 nH at 100 MHz ≈ 6.3 Ω | Via/lead/ESL matters long before DC resistance does; EFE 3, 8, 18. |
| Copper trace resistance | 1 oz copper, 1 mm wide, 10 cm long ≈ 50 mΩ | Check drop and heat before trusting a schematic net; EFE 3, 27. |
| PCB inductance | A via is roughly 0.5–1 nH; a few nH per cm of trace/lead; $V=L\,di/dt$: 1 nH at 1 A/ns = 1 V | Explains ground bounce, ringing, and why probe ground leads lie; EFE 3, 18, 20, 27; net §9.5. |
| FR4 propagation | $\approx 6.5$–7 ps/mm (about 15 cm/ns); 10 cm ≈ 0.65–0.7 ns one way | Decide when a trace is a transmission line; EFE 4, 9, 32. |
| Stored energy | $E_C=\tfrac12CV^2$, $E_L=\tfrac12LI^2$: 100 µF at 5 V = 1.25 mJ; 1000 µF at 48 V ≈ 1.15 J; 1 mH at 1 A = 0.5 mJ | Size clamps, TVS, precharge, and recognize hazard; EFE 10, 11, 18, 21, 28. |
| Common capacitor behavior | 100 nF MLCC: low ESR at low frequency but an SRF in the tens of MHz; 10 µF MLCC can lose a large fraction of capacitance at rated DC bias | Explains why “more capacitance” and “more decoupling” are not free; EFE 8, 12. |
| Diode drops | Si small-signal ≈ 0.6–0.75 V; Schottky ≈ 0.2–0.45 V; LED ≈ 1.8–3.3 V depending on color/current | Estimate drops, headroom, and dissipation; EFE 6, 11; AED 5–8. |
| BJT/MOSFET switching | $V_{BE}\approx 0.65$ V; β roughly 100–300 for small-signal parts; hard-sat $V_{CE}\approx 0.1$–0.3 V; gate charge sets drive current/time ($t\approx Q_g/I_g$) | Region check and driver sizing; EFE 6, 18, 22; AED 8–17. |
| Op-amp general-purpose numbers | GBW ≈ 1 MHz, slew ≈ 1 V/µs, offset ≈ mV, bias current ≈ nA (CMOS much lower) — verify the actual part | Decide whether an op-amp is even close to adequate; EFE 7, 16–17; AED 29, 31–34. |
| ADC LSB | 12-bit, 3.3 V: $3.3/4096 \approx 0.806$ mV | Distinguish resolution from accuracy; start an error budget; EFE 15–17. |
| Crystal load | $C_L=(C_1C_2)/(C_1+C_2)+C_{stray}$; with $C_1=C_2$ and 3 pF stray, $C_L=12$ pF needs 18 pF each and $C_L=20$ pF needs 34 pF each | Check load-cap values and startup; EFE 5, 14; AED 38; net §6.3. |
| I²C rise with 100 pF | 2.2 kΩ: $\tau=220$ ns, 30–70% ≈ 186 ns, 10–90% ≈ 483 ns; 4.7 kΩ: 398 ns / 1033 ns | Compare with Standard/Fast-mode rise limits; EFE 19, 35. |
| USB Full-Speed | 12 Mbit/s; 1.5 kΩ D+ pull-up to 3.3 V; 5.1 kΩ Rd on each CC; 22 Ω series; 90 Ω differential pair | Recognizes enumeration, attach, and signal-integrity failures immediately; EFE 32, 35. |
| LDO and thermal | $(5-3.3)$ V × 100 mA = 0.17 W; SOT-23 θJA roughly 150–250 °C/W; $T_J=T_A+P\theta_{JA}$ | Predict temperature rise and dropout before selecting a package; EFE 3, 12, 35; AED 27. |
| Current shunt | 0.1 Ω at 1 A = 100 mV and 0.1 W; 10 mΩ at 1 A = 10 mV and 10 mW | Trade signal level against burden voltage and self-heating; EFE 17, 34. |
| Fuse/PTC | Hold current is not trip current; trip current falls with temperature; a 500 mA-hold PTC does not trip at 100 mA | Avoid treating protection as a precise comparator; EFE 11, 28, 35. |
| Noise/decibels | $20\log_{10}(\text{voltage ratio})$; a 10× voltage ratio is 20 dB, 2× is 6 dB; noise adds in RSS for independent sources | Check filter attenuation and SNR claims quickly; EFE 20, 33; net §4.4. |

### 12.6 A 12-week starter program (alongside the lessons)

This program assumes three sessions of 60–90 minutes per week: one reading/derivation session, one simulation session, and one bench or teach-back session. It is a starter cadence, not a race. If a week's prediction misses by more than 2× and you cannot explain why, repeat the week before moving on.

| Week | Intuition focus | Embedded lessons | Companion analog / network | Deliverable |
|---:|---|---|---|---|
| 0 | Setup and safety | Section 7; EFE 20 orientation | `../../analog_electronics_design/STUDY_PLAN.md`; net §10 | Notebook, current-limited supply or battery pack, DMM, breadboard, ngspice run verified. |
| 1 | DC, loading, return path | EFE 1, 3 | AED 1, 31; net §1–2, §9.5 | Measure a loaded divider and a 10 kΩ node with a DMM; redraw `lesson01_divider.cir` from memory. |
| 2 | RC, impedance, time/frequency | EFE 2 | AED 1–4; net §3–4 | Breadboard RC step; predict and measure 10–90% rise; change C ×10 and explain. |
| 3 | Diodes, clamps, switching | EFE 6, 18 | AED 5–8, 11 | Diode I–V / LED current; relay or MOSFET switch with and without flyback (simulate first). |
| 4 | Op-amps and comparators | EFE 7, 19 | AED 31–34; net §7 | Buffer and comparator threshold/hysteresis; I²C pull-up rise on a scope or bench sim. |
| 5 | Power input and protection | EFE 10–11 | AED 5–7, 27; net §4.4 | PTC/TVS/fuse coordination; reverse-feed path; predict hot-plug inrush and clamp energy. |
| 6 | Regulators and MCU support | EFE 8, 12, 14 | AED 27–30, 37–38; net §6.3, §9.6 | LDO load-step droop and ESR effect; reset/clock/VCAP checklist; crystal load-cap calculation. |
| 7 | Converter and transient energy | EFE 13, 28 | AED 27, 37; net §3 | Buck ripple vs L; precharge/inrush and inductive energy; explain where the energy goes. |
| 8 | ADC and sensor front end | EFE 15–17 | AED 24, 29, 31, 34, 40; net §4.4, §7.7 | Build an error budget; predict source-impedance settling and CMRR error; measure a divider/ADC node. |
| 9 | SI, EMC, and measurement | EFE 4, 9, 20, 32–33 | net §8–9; AED 20, 28, 40 | Probe-ground demo; reflection simulation; near-field or EMI pre-scan of a small board; fix one coupling path. |
| 10 | Digital buses and interface protection | EFE 19, 30–31 | net §8–9; AED 34, 40 | RS-485/CAN termination and I²C/SPI waveform checks; identify the return path through a connector. |
| 11 | Isolation, motor, and power-stage intuition (optional) | EFE 21–29 | AED 27, 37; net §9.7 | Draw an isolated gate-drive power/return tree; dead-time/bootstrap/shunt-window predictions. |
| 12 | Capstone integration and debugging | EFE 34 or 35 | AED 31, 34, 37; net §8–10 | Reproduce one capstone fault, design the measurement that catches it, and write the fault-matrix row. |

At the end of Week 12, repeat one Week 1 measurement from memory in under 10 minutes; then repeat one Week 8 estimate. The comparison with your earlier notebook shows whether your model changed, not just whether you remembered a formula.

### 12.7 Bench experiments that build intuition cheaply

You do not need an expensive lab. Low-voltage experiments with a breadboard, a DMM, a function generator/square-wave source, and an oscilloscope (or a second MCU/ADC as a slow scope) cover most of the core. **Never work on mains or high-voltage DC; use a current-limited supply or battery and the safety rules in §7.**

| Experiment | What to do | Predict before measuring | Embedded / analog link |
|---|---|---|---|
| Loaded divider | 10 kΩ/10 kΩ from 3.3 V; measure with DMM on 10 MΩ range; add a 100 kΩ or 10 kΩ load. | Output voltage unloaded and loaded; error from meter/load. | EFE 1, 15; AED 1, 31. |
| RC step | 10 kΩ + 100 nF (and 10 nF) driven by a low-frequency square wave. | $\tau$, 10–90% rise, delay at 50% threshold. | EFE 2; AED 1. |
| Diode/LED current | 3.3 V through resistors into LED, Si diode, Schottky. | Forward drop, current, resistor power. | EFE 6; AED 5–7. |
| MOSFET/BJT switch | Low-voltage lamp/LED or relay coil; compare gate/base resistor values; add/remove flyback diode. | Switch drop, base/gate current, turn-off transient. | EFE 6, 18; AED 8, 11. |
| Linear regulator load step | 5 V input, 3.3 V LDO (or module), switch a known load resistor; measure output with AC coupling. | ESR step, droop, recovery time. | EFE 12, 35; AED 27–30, 37. |
| Button/encoder bounce | Wire a button/encoder with 10 kΩ pull-up and compare 10 nF vs 100 nF at the pin. | Number of crossings, bounce peak, rise time, firmware debounce needed. | EFE 19, 35; AED 34. |
| I²C rise time | 100 pF (or real OLED module) with 2.2 kΩ vs 4.7 kΩ pull-ups; scope SCL/SDA. | $\tau$, 30–70% and 10–90% rise; Fast-mode margin. | EFE 19, 35. |
| Probe ground lead | Measure a fast square wave with 10× probe and long ground clip vs short spring ground. | Ringing/overshoot change; what the circuit is really doing. | EFE 20; net §9.5. |
| Op-amp buffer/comparator | Buffer a high-impedance divider; add hysteresis to a noisy comparator. | Loading error; threshold trip and chatter. | EFE 7, 16–17; AED 31, 34. |
| Crystal oscillator | Simulated startup and load-cap change; on bench, only with a proper crystal circuit and current-limited supply. | Startup time and frequency pull with $C_L$. | EFE 5, 14; AED 38; net §6.3. |

Write every result in the notebook as **prediction → measurement → explanation**. A lab report that has no wrong prediction is usually a report of copying, not learning.

### 12.8 Use debugging as the highest-value intuition practice

Debugging is where intuition becomes measurable. Use a fixed triage order so you do not randomly probe:

1. **Power:** are all rails present, within tolerance, current-limited, and free of back-feed? Check at the load, not only at the connector.
2. **Clock, reset, boot, debug:** is the MCU out of reset, clocked, booted from the intended memory, and accessible on SWD?
3. **Firmware contract:** is the pin mux, direction, pull-up, peripheral clock, and state machine what the schematic expects?
4. **Interface and signal:** are levels, rise times, termination, polarity, and return paths correct? Scope the pin itself, not only the connector.
5. **Analog and thermal:** is the error budget or thermal path violated? Is the measurement instrument loading or lying?
6. **EMI and environment:** does the fault depend on a cable, motor, relay, hand, or nearby switching supply? Change one coupling variable.

Common symptom shortcuts:

| Symptom | First suspects to separate | Where trained |
|---|---|---|
| Rail droops or part gets hot | Load current, dropout, ESR, PTC/fuse drop, reversed back-feed, thermal path. | EFE 8, 11–12, 27, 35; AED 27. |
| Intermittent reset or no startup | Brownout, reset capacitor, boot straps, clock startup, VCAP, SWD held in reset. | EFE 14, 20, 35. |
| I²C/SPI/UART fails or is marginal | Pull-up/bus capacitance, grounding, address, shared bus, series damping, ground offset. | EFE 19, 30–32, 35; net §8–9. |
| Button or encoder double-triggers | Mechanical bounce, RC too small, slow edge through threshold, missing debounce, floating input. | EFE 19, 35; AED 34. |
| ADC noisy, offset, or nonlinear | Source impedance and settling, reference/ground, divider tolerance, input leakage, aliasing, probe noise. | EFE 15–17; AED 29, 31. |
| USB does not enumerate | CC/Rd, D+ pull-up/value, D−/D+ swap/series/ESD load, VBUS sense, ground/return. | EFE 32, 35. |
| Gate drive rings or shoots through | Gate-loop inductance, missing gate resistor, dead time, bootstrap droop, Common-source inductance. | EFE 22, 27; AED 21, 27. |
| Circuit works on bench but fails in system | Return path/common impedance, cable shield/pigtail, ESD/TVS clamping, common-mode conversion, missing bulk energy. | EFE 10, 20, 21, 33; net §9. |

For every fault, answer five questions in writing: (1) What did I expect? (2) What did I measure? (3) What are three candidate causes? (4) Which measurement separated them? (5) What rule or check would have caught it earlier? Then add the rule to your formula sheet or checklist.

### 12.9 How to use the companion analog course

The analog course in `../../analog_electronics_design/` is the depth track behind the embedded course's analog blocks. Use it when an embedded lesson's approximation is not enough or when you want to understand *why* a transistor, op-amp, or feedback loop behaves the way it does. It is not a prerequisite to finish before Lesson 1, and you do not need all 42 analog lessons to be a good embedded hardware engineer.

Files and tracks:

- [`../../analog_electronics_design/LESSON1-17.md`](../../analog_electronics_design/LESSON1-17.md) — AED 1–17: RC/RL/RLC, second-order systems, diodes/rectifiers/clippers, BJT and MOSFET biasing, common-source and related stages, current mirrors, active loads.
- [`../../analog_electronics_design/LESSON18-25.md`](../../analog_electronics_design/LESSON18-25.md) — AED 18–25: emitter follower, cascode, frequency response/Miller effect, differential pair, mismatch/CMRR, two-stage op-amp.
- [`../../analog_electronics_design/LESSON26-42.md`](../../analog_electronics_design/LESSON26-42.md) — AED 26–42: folded-cascode OTA, output stages, stability, op-amp characterization/macromodel, amplifier applications, integrators/differentiators, active filters, comparators, PLL, feedback, oscillators, mixers, LNA, AM, superheterodyne.
- [`../../analog_electronics_design/STUDY_PLAN.md`](../../analog_electronics_design/STUDY_PLAN.md) — lesson map, tracks, time estimates, and study order.
- [`../../analog_electronics_design/NETWORK_AND_LINES_THEORY.md`](../../analog_electronics_design/NETWORK_AND_LINES_THEORY.md) — network/transmission-line reference and cross-course map; locally mirrored as `NETWORK_AND_LINES_THEORY.md`.

Use this mapping when a specific embedded topic needs more depth:

| Embedded topic | Read in the analog course / network reference | What you are trying to extract |
|---|---|---|
| RC/RL/RLC, ringing, filters (EFE 2, 4, 8, 28) | AED 1–4; net §3–4, §6 | Pole/zero intuition, damping, time constants, energy transfer. |
| Diodes, clamps, TVS, rectification (EFE 6, 10–11) | AED 5–7 | Piecewise-linear models, load lines, where the current actually goes. |
| BJT/MOSFET switch, bias, gate drive (EFE 6, 18, 22, 27) | AED 8–17, 19, 21 | Operating regions, $g_m$, $r_o$, saturation, charge, Miller effect. |
| Op-amps, buffers, comparators, filters (EFE 7, 16–17, 19, 29) | AED 18–25, 31–34, 40; net §7 | Feedback, impedance transformation, offsets, CMRR, noise, stability. |
| Regulators, converters, feedback loops (EFE 12–14, 35) | AED 27–30, 37; net §7.5, §9.6 | Loop gain, phase margin, PSRR, output impedance, load-step response. |
| Crystals, clocks, oscillators (EFE 5, 14) | AED 38; net §6.3 | Resonance, negative resistance, startup, load pulling. |
| Transmission lines, PCB SI, EMC (EFE 3–4, 9, 10, 32–33) | net §8–9; AED 20, 28, 40 | Reflections, termination, crosstalk, return-path inductance, shield behavior. |
| Noise, low-level sensors, RF/system (EFE 17, 33, advanced work) | AED 39–42; net §4.4, §7.7 | Noise figure, dynamic range, mixing, system noise budget. |

**How to study the analog lessons without derailing the embedded course:** treat each analog lesson as a depth supplement to the matching embedded lesson, not as a second full-time course. Use the same loop and drills: predict → derive → run → compare → perturb → teach. The analog lessons have their own 7-part structure, netlists, figures, and `STUDY_PLAN.md`; use its focused tracks (linear basics, diodes, transistors, op-amp core, applications, systems) and pick the one that answers a question you actually have. If you have limited time, first do AED 1–4, 5–8, 11, 18, 22–24, 27–34, and 37 along with the embedded sequence above; add AED 9–10, 12–17, 19–21, 25–26, 28–30, and 38–42 when a project or curiosity pulls you there.

### 12.10 Know whether your intuition is actually growing

Use four levels to assess yourself honestly. The goal is Level 3 on the blocks you use, and Level 4 on at least one complete board.

| Level | What you can do without notes | Evidence |
|---|---|---|
| 0 — Recognize | Match terms and symbols to a diagram. | Can follow a lecture; cannot predict. |
| 1 — Reproduce | Repeat a derivation or run a netlist and explain the steps. | Correct homework; still surprised by parameter changes. |
| 2 — Predict with notes | Estimate key numbers within roughly 2× using a formula sheet; explain the dominant term. | Notebook predictions and simulations agree in direction; some magnitude misses explained. |
| 3 — Predict and design | Estimate within roughly 10–20%, choose component values from requirements, identify the trap and the measurement that catches it. | Can size an RC, pull-up, divider, regulator, or gate resistor and defend the choice; can debug a block. |
| 4 — Diagnose and teach | Debug an unfamiliar board from symptoms, design a test that separates causes, teach the physical picture cleanly, and review someone else's schematic. | Fault-injection and bring-up evidence; a reproducible board and test plan; others can follow your notes. |

**Signs of progress:** your estimates get closer without looking things up; you catch your own missing return path or missing bias before simulating; you predict the *direction* of a parameter change before running it; you can explain a simulation mismatch rather than just rerunning; debugging takes fewer random probes; your notebook has fewer “unknown” entries and more “because” entries.

**Signs of fake progress:** you can read the answer and nod; you have many highlighted pages but few predictions; you only run netlists and never explain the output; you change several things at once; you never measure; you collect books and courses but do not build; you memorize formulas without assumptions. If you see these, return to §12.2 and do one small loop.

### 12.11 Intuition traps to watch for

- **Using analysis to replace judgment.** A 1% numerical answer from a model with a 50% missing parameter is false precision. Estimate first; calculate only what the decision needs.
- **Treating simulation as reality.** The simulator knows only the model you gave it. Lesson 35's behavioral LDO/ideal-diode models teach scale; the real AP2112K/TPS2116 has ESR, dropout, transient, and thermal limits. Check the datasheet and measure prototypes.
- **Forgetting the return path.** A schematic's ground symbol hides loop area. If you cannot draw the return current path, you do not have the circuit yet.
- **Confusing typical with guaranteed.** “Typical 40 mΩ” does not mean the maximum at your temperature; “typical 500 mA hold” does not mean you can use it as a 500 mA trip point.
- **Using the wrong measurement setup.** A long scope ground clip, a 10 MΩ DMM loading a high-impedance node, or a current shunt's burden voltage can create the fault you are chasing. Calibrate the instrument first.
- **Skipping the cheap experiment.** A breadboard RC step or button bounce teaches more in 20 minutes than reading three chapters about it. Do not hide behind simulation when a low-voltage measurement is safe.
- **Changing two variables.** You may get a result; you will not get causality.
- **Studying linearly through everything.** Use the course map and need-driven depth. The goal is a working board and a debugged mental model, not a completion certificate.
- **Chasing edge cases before the dominant term.** Ask “what sets the answer at first order?” before worrying about a 1% tolerance or a second-order effect.
- **Never teaching it back.** If you cannot explain it to a junior engineer in 90 seconds, you have not finished learning it.

### 12.12 One-page field card

Copy this into your notebook and use it at every bench or simulation session.

```text
BEFORE
1. What is the physical job and what would fail?
2. Where does current come from, and where does it return?
3. What is the dominant time constant / energy storage / device limit?
4. Predict: value ± confidence, units, sign, assumptions.

DO
5. One change at a time; scope/probe ground short and bandwidth known.
6. Current-limit first; rail check before signal check; never mains/high voltage.
7. Compare prediction to result; if correct for wrong reason, say so.

AFTER
8. Explain the direction before the magnitude.
9. Write one reusable rule and one follow-up question.
10. Schedule a closed-book recall: 1 day, 3 days, 1 week, 1 month.
```

Use this manual with §10.1's per-lesson loop, the lesson-specific benches in `embedded_sim/README.md`, and the companion analog course's `STUDY_PLAN.md`. The objective is not to feel confident; it is to become **predictably right on the circuits you actually design and debug**, and to know exactly which measurement will correct you when you are wrong.
