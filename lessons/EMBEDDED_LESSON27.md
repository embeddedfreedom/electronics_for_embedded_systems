# Embedded Lesson 27 — Power-Stage Layout, Thermal, and Current-Sense Routing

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


**Reference:** power MOSFET datasheets (RDS(on), Qg, Qgd, Coss, Ciss, SOA, RθJC/RθJA, package thermal test conditions); gate-driver datasheets (source/sink current, UVLO, Miller clamp, common-source inductance warnings); current-sense amplifier datasheets (INA240/INA281, input offset, gain error, CMRR, PWM rejection); IPC-2221/IPC-2152 copper and via current/thermal guidance; Lesson 3 on copper and return paths; Lesson 17 on shunts and Kelvin sensing; Lesson 22 on gate drive; Lesson 24 on the three-phase inverter.

**Why this lesson:** a motor drive is not an ideal schematic with ideal wires. The same 48 V 10 A half-bridge that loses 1 W of conduction in the model can lose 10 W in copper, ring by 30 V across the switches, trip the current comparator on switching noise, and broadcast switching edges from every cable connected to the board. The PCB decides the commutation-loop inductance, the gate-loop inductance, the shunt's Kelvin signal, the thermal path from the die to air, and the shield/return path for the control electronics. The firmware sees the consequences: noisy current samples, false trips, temperature drift, and intermittent overcurrent faults that appear only at high load. This lesson derives the layout numbers and verifies the two that dominate: hot-loop inductance and Kelvin current-sense routing.

---

## 1. Concept

### 1.1 What the PCB does to a switching stage

A half-bridge switches a phase node between the positive bus and the return. The current path changes between the high-side switch and the low-side switch (or their body diodes). The path that carries the switched current is the **commutation loop** or **hot loop**:

```text
          VBUS
           │
       C_bulk + C_ceramic        <- close to the switches
           │
       ┌───┴───┐
       │  Q_HS │
       └───┬───┘
           │  phase ─────── motor winding
       ┌───┴───┐
       │  Q_LS │
       └───┬───┘
          GND / shunt
```

The loop consists of the DC-link capacitor, the high-side device, the low-side device (or body diode), and the return connection back to the capacitor. Every millimetre of trace and every via in that loop adds inductance $L_{loop}$. When the loop current changes by $\Delta I$ in time $\Delta t$,

$$V_{spike}=L_{loop}\frac{\Delta I}{\Delta t}.$$

At 48 V and 10 A, a 50 ns edge through 20 nH produces 4 V of bus disturbance; through 2 nH it produces 0.4 V. In a real half-bridge with 20 nH and 10 A of commutation current, the same inductance can ring against the MOSFET output capacitance and double the switch-node voltage. Layout is therefore not cosmetic: it determines the voltage stress and the EMI spectrum.

### 1.2 Reference physical stack

Use the following physical reference for a 48 V, 10 A half-bridge or three-phase leg:

```text
  top view (not to scale)

  battery + ── fuse ── contactor ── precharge ──┐
                                                 │
   ┌──────────────────── DC-link bank ───────────┴─────┐
   │  bulk 1000 µF   ceramic 100 nF × N   film 1 µF    │
   │      │                │                 │           │
   │      └──── short, wide copper pour ─────┘           │
   └───────────────────────┬────────────────────────────┘
                           │  close to Q_HS drain
                      ┌────┴────┐
                      │  Q_HS   │  (Kelvin source / driver return)
                      └────┬────┘
                           │  phase pour ───── motor connector
                      ┌────┴────┐
                      │  Q_LS   │
                      └────┬────┘
                           │  shunt (1 mΩ) ── power ground
                           │    │  │
                           │    └──┴── Kelvin sense pair to INA240
                           │
                      power ground / DC-link return
```

- **DC-link bank:** a bulk capacitor supplies low-frequency energy and motor ripple; ceramic capacitors close to each leg supply the fast commutation edge. The ceramic's loop area, not just its capacitance, is the hot-loop inductance.
- **Power stage:** wide copper pours or busbars carry 10 A with low resistance and spread heat. Keep the high-side drain, low-side drain, and phase node compact; the phase node is a high-dV/dt antenna—make it small, not long.
- **Shunt:** place the low-side shunt in the source return. Take the sense pair from the shunt's inner pads (four-wire/Kelvin), not from the power copper. Route the pair as a tight differential trace to the current-sense amplifier.
- **Gate drive:** the gate driver sits next to the switches. The gate loop (driver output → gate → source → driver return) is separate from the power loop. The common-source inductance shared by gate and power current slows the gate and can cause false turn-on.
- **Isolation/control:** keep the isolation barrier and the control ground away from the switch-node copper. No control trace crosses the hot loop; no copper crosses the barrier.

### 1.3 Datasheet and board contract

| Item | Parameter to extract | Why it matters |
|---|---|---|
| Power MOSFET | $R_{DS(on)}$ at the actual $V_{GS}$ and temperature | Conduction loss and voltage drop; $R_{DS(on)}$ rises with temperature |
| Power MOSFET | $Q_g$, $Q_{gd}$, $C_{iss}$, $C_{oss}$ | Gate-drive current, switching loss, ringing, dead-time behavior |
| Power MOSFET | $V_{DS(max)}$, SOA, avalanche rating | Margin for bus overshoot and motor regen |
| Power MOSFET | $R_{\theta JC}$, $R_{\theta JA}$, package | Junction temperature and thermal-via requirement |
| Gate driver | Source/sink current, propagation delay, UVLO, dead time | Gate-edge speed, shoot-through margin, safe state |
| Gate driver | Common-source inductance warning, Kelvin source pin | Layout of the gate return |
| Current-sense amplifier | Gain, offset, gain error, CMRR, input range | Trip threshold and accuracy; PWM rejection |
| Shunt | Resistance, tolerance, TCR, power rating, four-terminal pads | Current scaling and thermal drift |
| DC-link capacitor | ESR, ESL, ripple-current rating, temperature | Bus ripple, heating, and hot-loop inductance |
| PCB | Copper weight, via drill/plating, thermal vias, creepage | Current capacity, thermal path, isolation |

A number without a condition is not a contract. The MOSFET's $R_{DS(on)}$ at 25 °C is not the hot value; the shunt's 1 mΩ nominal is not the value after solder-joint and trace resistance unless the sense is Kelvin; the capacitor's capacitance is not its ESR or ripple-current rating.

### 1.4 The hot loop: where the inductance comes from

Inductance is proportional to loop area. A 10 mm × 10 mm loop in air is on the order of 10 nH; a 50 mm return path with a connector and via can be 20–50 nH. A parallel plate capacitor placed 1 mm above a solid return plane, with a short via pair, has a much smaller loop. The current path is not the schematic line: it is the physical loop from the capacitor's positive terminal, through the high-side switch, through the phase connection and the low-side switch (or body diode), and back to the capacitor's negative terminal.

A useful estimate for a single wire or trace over a ground plane is

$$L \approx \mu_0 \frac{h}{w} \quad\text{(order-of-magnitude for }w\gg h\text{)},$$

but the reliable answer is the physical loop area and a field solver or measurement. The lesson bench uses 20 nH and 2 nH as bracketing values: a careless loop versus a tight ceramic-capacitor loop. In a real board, measure the switch-node overshoot and the bus ringing with a high-bandwidth differential probe, then calculate the effective loop inductance from $V=L\,di/dt$ during a known edge.

### 1.5 Ceramic versus bulk: the current-sharing contract

The bulk capacitor and the ceramic capacitor are not interchangeable. At the switching frequency, the ceramic's low ESR/ESL lets it supply the edge current; the bulk supplies the low-frequency motor ripple and the energy storage. If the ceramic is far away, its trace inductance puts it in series with the hot loop and the bulk capacitor's higher ESL dominates the edge.

Place several ceramic capacitors along the DC-link bus, one close to each half-bridge leg, with their ground terminals connected directly to the power return and their positive terminals directly to the high-side drain. Keep the loop from capacitor to switch to return short and wide. A 100 nF capacitor with 1 nH ESL is useful only if the board does not add 20 nH before it.

### 1.6 Gate loop, common-source inductance, and false turn-on

The gate driver must charge and discharge the gate through the gate resistor and the gate-loop inductance. The gate loop is:

```text
  driver OUT ── Rg ── gate ── source ── driver GND
       │                                  │
       └──── gate-loop return trace ──────┘
```

If the driver's return shares a long path with the power source current, the power $di/dt$ develops a voltage in the source lead (common-source inductance). That voltage subtracts from $V_{GS}$ during turn-on and adds to $V_{GS}$ during the off-state, causing slow turn-on and false turn-on. Use the MOSFET's Kelvin source pin if it has one; route the driver return directly to that pin, not to the power ground pour. Keep the gate loop small, and do not route the gate trace through the power loop.

### 1.7 Thermal path: junction to ambient is a board property

The MOSFET's junction temperature is

$$T_J=T_A+P_{loss}\theta_{JA},$$

where $P_{loss}$ includes conduction, switching, gate-drive, and diode/body-diode losses, and $\theta_{JA}$ depends on copper area, copper weight, thermal vias, airflow, and nearby heat sources. The datasheet's $\theta_{JA}$ is measured on a specific board; the real board can be better or worse.

The thermal path is:

```text
  die ── die attach ── package ── thermal pad ── solder ── copper pour
                                                    │
                                             thermal via array
                                                    │
                                              inner/bottom copper
                                                    │
                                             convection / enclosure
```

For a surface-mount power MOSFET, use the thermal pad as a heat spreader, place a dense via array under it, connect the vias to a copper pour on another layer, and keep the heat away from the shunt, gate driver, and control circuitry. A single via is a poor thermal conductor; many vias in parallel are better, and the copper planes spread the heat. Measure the case or board temperature with an IR camera or thermocouple, and estimate the junction rise from the known power and the board's thermal resistance. Do not touch a live board to measure temperature.

### 1.8 Shunt Kelvin routing and noise

The shunt is a small resistor, often 1 mΩ, whose voltage at 10 A is only 10 mV. The power copper carrying 10 A has resistance too. If the sense amplifier measures the shunt plus 2 mΩ of load trace, the reading is 3× too high. The Kelvin connection uses two separate sense traces from the shunt's inner pads:

```text
  power current ──►  [ shunt ]  ──► power return
                       │   │
                       │   └──── sense+ ── INA240 IN+
                       └──────── sense− ── INA240 IN−
  (sense traces carry almost no current; connect at the shunt pads)
```

Route the two sense traces tightly together to the amplifier's differential inputs, with a small differential filter capacitor at the amplifier and, if needed, series resistors. Do not connect the sense− to the noisy power ground at the amplifier; use the shunt's Kelvin pad as the reference. Keep the sense traces away from the switch node and gate-drive traces. In a three-phase inverter, each low-side shunt has its own Kelvin pair; do not share one ground trace for all three shunts.

### 1.9 EMI consequences and firmware-visible behavior

The switch node slews at tens of V/ns and carries the motor current. Its copper is an antenna and its displacement current through $C_{oss}$ and heatsink capacitance returns through the chassis/ground. Keep the switch node small, use a compact loop, add an RC snubber if ringing is excessive, and route the gate drive with a short return. Do not run sensitive analog or encoder traces under the switch node; keep the isolation barrier and control ground separate.

Firmware sees the power-stage layout as:

- **Current-sample noise:** a shunt amplifier with poor Kelvin routing or a gate loop coupled into the sense path produces spikes at every PWM edge. The firmware's blanking window and ADC sample time must avoid the switching edge; the hardware RC filter is not a substitute for layout.
- **False trips:** the comparator sees the same noise. The trip blanking and hysteresis must be designed with the actual switching waveform, not just the DC current.
- **Overheating:** a board that works at 2 A may fail at 10 A because the copper, vias, or connectors are undersized. Thermal limit is a firmware-visible fault input.
- **Gate-drive faults:** UVLO, DESAT, and overcurrent flags are hardware inputs; firmware must latch them, disable PWM, and require a controlled reset.
- **EMI and communication errors:** common-mode current from the switching stage can corrupt encoder, CAN, or RS-485 frames. Fix the layout and grounding before filtering the protocol.

---

## 2. Hand derivation

### 2.1 Hot-loop voltage spike

For a loop inductance $L$ and a current step $\Delta I$ in time $\Delta t$:

$$V_{spike}=L\frac{\Delta I}{\Delta t}.$$

For $L=20$ nH, $\Delta I=10$ A, $\Delta t=50$ ns:

$$V_{spike}=20\times10^{-9}\frac{10}{50\times10^{-9}}=4.0\ \text{V}.$$

For $L=2$ nH:

$$V_{spike}=2\times10^{-9}\frac{10}{50\times10^{-9}}=0.40\ \text{V}.$$

The bench drives a 48 V bus through the loop inductance with a 10 A pulsed load. The 20 nH case moves the bus between 44.0 V and 52.0 V; the 2 nH case moves it between 47.6 V and 48.4 V. The 4 V excursion is the same $L\,di/dt$ that appears across the switches in a real half-bridge. A 48 V rail with a 60 V MOSFET has only 12 V of margin; a 20 nH loop plus a real commutation edge can consume that margin quickly.

### 2.2 Commutation-loop impedance and ringing

The MOSFET output capacitance and the loop inductance form a resonant circuit. With $C_{oss,total}$ and $L_{loop}$:

$$Z_0=\sqrt{\frac{L_{loop}}{C_{oss,total}}},\qquad
f_0=\frac{1}{2\pi\sqrt{L_{loop}C_{oss,total}}}.$$

For $L=20$ nH and $C_{oss,total}=2$ nF:

$$Z_0=\sqrt{\frac{20\text{ nH}}{2\text{ nF}}}=\sqrt{10}=3.16\ \Omega,\qquad
f_0=\frac{1}{2\pi\sqrt{20\text{ nH}\cdot2\text{ nF}}}=25.2\ \text{MHz}.$$

A 10 A commutation current can ring by $\Delta V\approx I Z_0=31.6$ V, which is enough to exceed a 60 V device's rating when added to 48 V. With $L=2$ nH, $Z_0=\sqrt{2\text{ nH}/2\text{ nF}}=1.0\,\Omega$, the corresponding ring is about 10 V and the frequency is about 79.6 MHz. The exact $C_{oss}$ is voltage-dependent; the point is that low loop inductance reduces both the spike and the ringing impedance. An RC snubber or gate-resistor adjustment can damp the ring, but it cannot fix a large loop area.

### 2.3 Conduction loss and hot $R_{DS(on)}$

For a switch carrying RMS current $I_{rms}$ with on-resistance $R$:

$$P_{cond}=I_{rms}^2R.$$

If a 10 A phase current is carried by one device at a time and the duty is 50%, each device's RMS current is $10\sqrt{0.5}=7.07$ A. With $R_{DS(on)}=5$ mΩ at 25 °C:

$$P_{cond,leg}=(7.07)^2(0.005)\times2=0.50\ \text{W}.$$

At a hot junction the resistance rises; suppose $R_{DS(on)}=7.5$ mΩ at 100 °C:

$$P_{cond,leg}=2(7.07)^2(0.0075)=0.75\ \text{W}.$$

The temperature rise is $P\theta_{JA}$. With a board-level $\theta_{JA}=25$ °C/W:

$$\Delta T=0.75\times25=18.75^\circ\text{C}.$$

At 50 °C ambient, the junction is about 69 °C before switching loss and before other heat sources. This is why the datasheet's 25 °C $R_{DS(on)}$ and the real copper area must be treated together.

### 2.4 Switching loss and gate current

For a hard-switched transition approximated as linear voltage and current overlap:

$$P_{sw}\approx\frac{1}{2}V_{bus}I(t_r+t_f)f_{sw}$$

per switching device (count only the transitions in which that device carries the overlap). For $V=48$ V, $I=10$ A, $t_r+t_f=100$ ns, and $f_{sw}=20$ kHz:

$$P_{sw}=\frac12(48)(10)(100\times10^{-9})(20{,}000)=0.48\ \text{W}.$$

Gate drive current is set by the gate charge and desired transition time:

$$I_g\approx\frac{Q_g}{t_{sw}}.$$

A device with $Q_g=30$ nC switched in 20 ns needs about 1.5 A average during the transition; the driver's peak current and gate resistor must supply it. At 20 kHz, the gate-drive power is

$$P_{gate}=Q_g V_{drive} f_{sw}=30\text{ nC}\times12\text{ V}\times20\text{ kHz}=7.2\ \text{mW},$$

which is small compared with conduction and switching loss, but the peak current and gate-loop inductance still determine whether the switch turns on cleanly.

### 2.5 Thermal via and copper spreading

A copper trace has resistance

$$R=\rho\frac{l}{A},$$

where $\rho\approx1.72\times10^{-8}\,\Omega\cdot\text{m}$ for copper. One ounce copper is about 35 µm thick. A 1 mm wide, 50 mm long, 1 oz trace has

$$A=1\text{ mm}\times35\,\mu\text{m}=35\times10^{-9}\ \text{m}^2,$$

$$R=1.72\times10^{-8}\frac{0.050}{35\times10^{-9}}=24.6\ \text{m}\Omega.$$

At 10 A the drop is 0.246 V and the dissipation is $I^2R=2.46$ W. That is not a good 10 A conductor. A wider plane or parallel copper layers reduce the resistance; 2 oz copper halves the resistance for the same width. Use the fab's copper thickness, IPC current tables, and thermal measurement rather than a generic "1 mm per amp" rule.

For thermal vias, each via has a barrel resistance and a spreading resistance; a single via is not a magic heat pipe. Place an array under the thermal pad, connect it to a copper pour on the opposite or inner layer, and estimate the parallel thermal resistance. Measure the board temperature at rated current and at maximum ambient; if the junction estimate is close to the limit, add copper, airflow, or a larger package.

### 2.6 Kelvin shunt error

The bench uses a 1 mΩ shunt, a 20 A load, and a 2 mΩ load-trace resistance. With gain 100:

- **Kelvin across the shunt only:** $V_s=20\text{ A}\times1\text{ m}\Omega=20$ mV; amplifier output $=2.0$ V.
- **Shared path including the 2 mΩ trace:** $V_s=20\text{ A}\times(1+2)\text{ m}\Omega=60$ mV; amplifier output $=6.0$ V.

The shared-path reading is 3× too high. In a 1 mΩ + 0.1 mΩ layout the error is still 10%; at 10 A, 1 mΩ of extra copper is 1 A of error. Kelvin routing is not a precision luxury; it is required for a 1 mΩ shunt.

### 2.7 Bulk capacitor ripple and RMS current

For a pulsed load current with duty $D$, the low-frequency capacitor ripple is approximately

$$\Delta V_C\approx\frac{I D(1-D)}{C f_{sw}}.$$

With $I=10$ A, $D=0.5$, $C=1000\,\mu$F, and $f_{sw}=20$ kHz:

$$\Delta V_C\approx\frac{10(0.5)(0.5)}{1000\times10^{-6}\times20{,}000}=0.125\ \text{V}.$$

The capacitor's ESR adds $I_{ripple,ac}R_{ESR}$, and the cable/connector resistance adds the load-current step times its resistance. In the capstone bench (Lesson 34) a 50 mΩ battery cable plus 20 mΩ bulk ESR and 5 mΩ ceramic ESR produces about 0.55 V peak-to-peak at the bus, much larger than the ideal 0.125 V capacitive ripple. The capacitor's ripple-current rating must be checked separately from its capacitance.

---

## 3. Worked numerical example

**Example 27.1 — 48 V, 10 A half-bridge with a 1 mΩ shunt.** The bus has a 1000 µF bulk capacitor and ceramic capacitors near the switches. The MOSFETs have $R_{DS(on)}=5$ mΩ at 25 °C (7.5 mΩ hot), $Q_g=30$ nC, and $C_{oss,total}\approx2$ nF. The gate driver is 12 V. The current-sense amplifier has gain 100.

1. **Hot-loop inductance:** with a 20 nH loop and a 10 A, 50 ns edge, $V=L\,di/dt=4$ V. The bench shows 44–52 V on a 48 V bus. With a 2 nH loop, the excursion is 0.4 V, giving 47.6–48.4 V. The layout target is the low-nH case; 20 nH is a warning, not a design target.
2. **Ringing impedance:** $Z_0=\sqrt{20\text{ nH}/2\text{ nF}}=3.16\,\Omega$ for the bad loop and $1.0\,\Omega$ for the good loop. At 10 A commutation current, the ideal ring amplitudes are about 31.6 V and 10 V. The 60 V MOSFET has only 12 V of margin at 48 V, so the bad loop is unacceptable; the good loop plus a small snubber/damping is manageable.
3. **Conduction and thermal:** at 10 A and 50% duty, $P_{cond}=0.50$ W at 25 °C and 0.75 W hot. With $\theta_{JA}=25$ °C/W, the rise is 18.75 °C. Add switching loss: 0.48 W at 100 ns total edge, bringing the total to about 1.2 W and the rise to about 30 °C. A 50 °C ambient then gives about 80 °C junction before margin; check the actual board thermal resistance and the worst-case ambient.
4. **Gate drive:** 30 nC in 20 ns requires about 1.5 A average during the edge; 12 V drive at 20 kHz consumes only 7.2 mW average. The gate loop must be short and its return must not share the power source path.
5. **Shunt:** 1 mΩ at 20 A gives 20 mV; gain 100 gives 2.0 V at the amplifier. If the sense includes 2 mΩ of load trace, the bench reads 6.0 V, a 3× error. Use a Kelvin pair from the shunt pads and keep the amplifier's input filter close.
6. **DC link:** $C=1000\,\mu$F gives about 0.125 V ideal ripple at 10 A, 20 kHz, D=0.5. The ESR, ESL, and cable resistance add more; the capstone bench's bus ripple is about 0.55 V p-p with 50 mΩ cable and realistic ESR/ESL.
7. **EMI:** make the phase-node copper small, keep the ceramic capacitor loop tight, avoid control traces under the switch node, and keep the gate-drive return separate. Measure switch-node overshoot with a differential probe; never clip a ground-referenced probe to the switch node.

---

## 4. Circuit

### 4.1 Hot-loop inductance bench, 20 nH

**Netlist (`../embedded_sim/lesson27_hot_loop.cir`):**

```ngspice
* Lesson 27: hot-loop inductance, 48 V 10 A pulsed load, 20 nH bus loop
Vbus src 0 DC 48
Cbus src 0 1000u
Lloop src bus 20n
Iload bus 0 PULSE(0 10 20u 50n 50n 20u 50u)
.control
tran 2n 140u
setplot tran1
wrdata lesson27_hot_loop.txt v(bus) i(Vbus) v(src)
.endc
.end
```

![Schematic — Lesson 27: hot-loop inductance, 48 V 10 A pulsed load, 20 nH bus loop](../figures/lesson-27-hot-loop-inductance-48-v-10-a-pulsed-load-20-nh-bu.png)

![Waveform — Lesson 27: hot-loop inductance, 48 V 10 A pulsed load, 20 nH bus loop](../graphs/lesson27_hot_loop.png)

The bench replaces the half-bridge with a 10 A pulsed current load so the bus loop is isolated from switch timing. The 1000 µF bulk capacitor is behind the 20 nH loop; the load steps 0→10 A at 20 µs and returns at 40 µs with 50 ns edges. The bus moves between 44.0 V and 52.0 V. The data file has three vectors (`v(bus)`, `i(Vbus)`, `v(src)`), so the bus voltage is column 1 and the source current is column 3 in Python.

### 4.2 Reduced hot-loop inductance bench, 2 nH

**Netlist (`../embedded_sim/lesson27_hot_loop_2n.cir`):**

```ngspice
* Lesson 27: reduced hot-loop inductance, 48 V 10 A pulsed load, 2 nH bus loop
Vbus src 0 DC 48
Cbus src 0 1000u
Lloop src bus 2n
Iload bus 0 PULSE(0 10 20u 50n 50n 20u 50u)
.control
tran 2n 140u
setplot tran1
wrdata lesson27_hot_loop_2n.txt v(bus) i(Vbus) v(src)
.endc
.end
```

![Schematic — Lesson 27: reduced hot-loop inductance, 48 V 10 A pulsed load, 2 nH bus loop](../figures/lesson-27-reduced-hot-loop-inductance-48-v-10-a-pulsed-load-.png)

![Waveform — Lesson 27: reduced hot-loop inductance, 48 V 10 A pulsed load, 2 nH bus loop](../graphs/lesson27_hot_loop_2n.png)

Only the loop inductance changes. The bus now moves between 47.6 V and 48.4 V: a 10× reduction in inductance gives a 10× reduction in the $L\,di/dt$ excursion. The same load current and capacitor produce the same average behavior; the high-frequency transient is entirely set by the loop.

### 4.3 Kelvin versus shared-path shunt sensing

**Netlist (`../embedded_sim/lesson27_kelvin.cir`):**

```ngspice
* Lesson 27: Kelvin versus shared-path shunt sensing, 1 m ohm shunt, 20 A
Iload 0 p DC 20
Rsh p n 1m
Rtrace n 0 2m
* Kelvin sense directly across the shunt: 20 A x 1 m ohm x 100 = 2.0 V
Ek k 0 p n 100
* Shared sense includes the 2 m ohm load-trace drop: 20 A x 3 m ohm x 100 = 6.0 V
Es s 0 p 0 100
.control
op
setplot op1
wrdata lesson27_kelvin.txt v(p) v(n) v(k) v(s)
.endc
.end
```

![Schematic — Lesson 27: Kelvin versus shared-path shunt sensing, 1 m ohm shunt](../figures/lesson-27-kelvin-versus-shared-path-shunt-sensing-1-m-ohm-sh.png)

![Waveform — Lesson 27: Kelvin versus shared-path shunt sensing, 1 m ohm shunt](../graphs/lesson27_kelvin.png)

The load current flows from node `p` through the 1 mΩ shunt to node `n`, then through the 2 mΩ load trace to ground. The Kelvin sense `Ek` measures `v(p,n)` only: 20 mV × 100 = 2.0 V. The shared sense `Es` measures `v(p)` relative to ground, which includes the 2 mΩ trace: 60 mV × 100 = 6.0 V. The operating-point `wrdata` file has a repeated scale column before each vector; read columns 1, 3, 5, and 7 for `v(p)`, `v(n)`, `v(k)`, and `v(s)`. The measured values are 0.06 V, 0.04 V, 2.0 V, and 6.0 V.

### 4.4 Physical layout checklist

```text
  [battery +]──[fuse]──[contactor]──[precharge]──┬──[bulk cap]──┬──[ceramic]──┐
                                                 │              │             │
                                                 └──────────────┴─────────────┤
                                                                              │
                                                               short wide bus │
                                                                              │
                                                      Q_HS drain ─────────────┘
                                                      Q_HS source ── phase ── motor
                                                      Q_LS drain ─── phase
                                                      Q_LS source ── shunt ── power GND
                                                                       │
                                                               Kelvin pair ── CSA
```

- **Hot loop:** ceramic capacitor → high-side drain → high-side source/phase → low-side drain → low-side source/shunt → capacitor negative. Minimise area; use a solid return plane or wide parallel copper.
- **Gate loop:** driver output → gate resistor → gate → Kelvin source → driver return. Do not share the power source trace.
- **Phase node:** short and wide; no control traces underneath; keep the motor connector close to the bridge.
- **Shunt:** four-terminal/Kelvin pads; differential pair to the amplifier; filter at the amplifier, not at the connector.
- **Thermal:** thermal pad via array to a copper pour; keep heat sources separated; check connector and copper temperature at rated current.
- **Isolation:** keep the control ground and barrier away from the switch node and hot loop; no copper crosses the barrier.
- **Test points:** bus+, phase, shunt+, shunt−, gate, driver supply, and power ground; use differential probing for switch-node measurements.

### 4.5 Bring-up points

1. Power off: verify bus capacitor polarity, MOSFET orientation, shunt value, gate-driver supply, and isolation barrier clearance.
2. Current-limited power-up with the motor disconnected and PWM off. Check bus voltage, gate-driver UVLO, and quiescent current.
3. Enable one leg at low duty with a resistive load; measure gate waveform, dead time, and switch-node overshoot. Verify no shoot-through.
4. Measure the hot-loop ringing on the bus and phase node; compare with the predicted $L\,di/dt$ and adjust the layout/snubber if needed.
5. Inject a known current through the shunt and verify the amplifier output and Kelvin polarity; confirm no ground-trace drop error.
6. Run at increasing current; measure shunt, MOSFET, and connector temperatures. Stop if the junction estimate approaches the rating.
7. Check the gate-drive supply droop at maximum switching frequency and the bootstrap/isolated bias behavior at 0–100% duty.
8. Run a PWM edge while observing the current-sense signal and comparator output; verify blanking/filtering rejects the edge.
9. Check radiated/conducted noise with a near-field probe and a current clamp before connecting long cables.
10. Document the loop inductance estimate, thermal rise, and current-sense error in the bring-up log.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson27_hot_loop.cir
ngspice -b lesson27_hot_loop_2n.cir
ngspice -b lesson27_kelvin.cir
```

Analyze the bus excursions and Kelvin outputs:

```python
import numpy as np

for fn in ("lesson27_hot_loop.txt", "lesson27_hot_loop_2n.txt"):
    d = np.loadtxt(fn)
    t, bus, isrc = d[:, 0], d[:, 1], d[:, 3]
    print(fn, "bus min/max", bus.min(), bus.max(), "p-p", bus.max()-bus.min())
    for tc in (20e-6, 40e-6, 70e-6, 90e-6):
        k = np.argmin(abs(t - tc))
        print("  at", tc*1e6, "us bus", round(bus[k], 4))

d = np.loadtxt("lesson27_kelvin.txt")
print("Kelvin file", d)
print("v(p), v(n), v(k), v(s) =", d[1], d[3], d[5], d[7])
```

Compute the design numbers:

```python
L = 20e-9
dI = 10.0
dt = 50e-9
print("20 nH spike", L*dI/dt)
print("2 nH spike", 2e-9*dI/dt)
print("ideal C ripple", 10*0.5*0.5/(1000e-6*20e3))
print("conduction 25C/100C", 2*(10*(0.5**0.5))**2*0.005, 2*(10*(0.5**0.5))**2*0.0075)
print("1 oz 1 mm x 50 mm R", 1.72e-8*0.050/(1e-3*35e-6))
print("Z0 20nH/2nF", (20e-9/2e-9)**0.5)
print("f0 20nH/2nF MHz", 1/(2*3.141592653589793*(20e-9*2e-9)**0.5)/1e6)
```

The hot-loop file has three vectors, so columns are `time, v(bus), time, i(Vbus), time, v(src)`. The Kelvin operating-point file has interleaved scale and data values; inspect the raw line rather than assuming a single column per node.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| 20 nH loop, 10 A / 50 ns | 4.0 V spike | 44.0–52.0 V (±4 V) | <0.1% | $L\,di/dt$ |
| 2 nH loop, 10 A / 50 ns | 0.4 V spike | 47.6–48.4 V (±0.4 V) | <0.1% | 10× lower loop L |
| 20 nH ringing impedance, 2 nF | 3.16 Ω | — | — | $\sqrt{L/C}$ |
| 2 nH ringing impedance, 2 nF | 1.00 Ω | — | — | $\sqrt{L/C}$ |
| Ring frequency, 20 nH / 2 nF | 25.2 MHz | — | — | $1/(2\pi\sqrt{LC})$ |
| Conduction loss, 10 A, 50% duty, 5 mΩ | 0.50 W | — | — | $I^2R$ two devices |
| Conduction loss hot, 7.5 mΩ | 0.75 W | — | — | Temperature coefficient |
| Switching loss, 48 V, 10 A, 100 ns, 20 kHz | 0.48 W | — | — | Linear overlap estimate |
| Gate charge current, 30 nC / 20 ns | 1.50 A | — | — | $Q_g/t$ |
| Gate-drive average power, 12 V, 20 kHz | 7.2 mW | — | — | $Q_gVf$ |
| 1 oz, 1 mm × 50 mm trace resistance | 24.6 mΩ | — | — | Copper geometry |
| Trace drop / loss at 10 A | 0.246 V / 2.46 W | — | — | $IR$, $I^2R$ |
| Kelvin sense at 20 A, 1 mΩ, gain 100 | 2.0 V | 2.0 V | 0% | Sense only across shunt |
| Shared sense with 2 mΩ trace, gain 100 | 6.0 V | 6.0 V | 0% | 3× error from trace drop |
| Bulk capacitor ripple, 10 A, 20 kHz, 1 mF | 0.125 V | — | — | Ideal, before ESR/ESL |

The benches confirm the two layout laws that dominate: loop inductance scales the switching spike directly, and sense-trace resistance adds directly to a milliohm shunt. The ringing impedance calculation is a hand estimate for a real half-bridge; the bench's pulsed current source does not include MOSFET $C_{oss}$ or diode reverse recovery.

---

## 7. Numericals to solve

1. **Loop spike.** A 15 nH commutation loop switches 20 A in 40 ns. What bus voltage spike does it produce? If the bus is 48 V and the MOSFET is rated 60 V, how much margin remains?
2. **Loop inductance target.** To keep the spike below 2 V for a 15 A, 30 ns edge, what maximum loop inductance is allowed?
3. **Ringing.** A loop has 10 nH and 1.5 nF total output capacitance. What are $Z_0$ and $f_0$? If 12 A commutation current excites the ring, what is the approximate peak excursion?
4. **Conduction loss.** A leg carries 8 A RMS total through two devices at 50% duty each. $R_{DS(on)}=4$ mΩ at 25 °C and 6 mΩ hot. What is the total conduction loss at each temperature?
5. **Thermal.** The total loss is 1.4 W and the board's effective $\theta_{JA}$ is 30 °C/W. What is the junction rise? If ambient is 55 °C, what is the junction temperature?
6. **Trace.** A 1 oz, 2 mm wide, 80 mm long trace carries 12 A. What are its resistance, drop, and dissipation? What would 2 oz copper do?
7. **Kelvin error.** A 0.5 mΩ shunt has 0.25 mΩ of shared ground trace. What percentage error does the current reading have? What if the shunt is 2 mΩ?
8. **Gate drive.** A MOSFET has $Q_g=45$ nC and is switched in 15 ns. What average gate current is needed during the edge? What is the average gate-drive power at 12 V and 25 kHz?
9. **Capacitor.** A 470 µF bulk capacitor supplies a 15 A, 20 kHz, 40% duty load. What is the ideal capacitive ripple? What additional information do you need before choosing the capacitor?
10. **Shunt power.** A 1 mΩ shunt carries 10 A RMS. What is its dissipation? If its TCR causes a 20% resistance rise at temperature, how much does the sense voltage change at 10 A?

**Selected checks:**

- (1) $V=15\times10^{-9}(20/40\times10^{-9})=7.5$ V; 48+7.5=55.5 V, only 4.5 V margin to 60 V; ringing can exceed that, so reduce loop L or use a higher-voltage device/snubber.
- (2) $L_{max}=V\Delta t/\Delta I=2(30\times10^{-9})/15=4$ nH.
- (3) $Z_0=\sqrt{10\text{ nH}/1.5\text{ nF}}=2.58\,\Omega$; $f_0=1/(2\pi\sqrt{10\text{ nH}\cdot1.5\text{ nF}})=41.1$ MHz; $\Delta V\approx12(2.58)=31$ V.
- (4) $P=2(8/\sqrt2)^2R=64R$: 0.256 W at 4 mΩ and 0.384 W at 6 mΩ.
- (5) $\Delta T=1.4\times30=42^\circ$C; $T_J=97^\circ$C.
- (6) $R=1.72e-8(0.080)/(2e-3\times35e-6)=19.7$ mΩ; drop 0.236 V; $P=2.83$ W; 2 oz halves both.
- (7) Shared 0.25 mΩ on 0.5 mΩ is 50% high; on 2 mΩ it is 12.5% high.
- (8) $I_g=45\text{ nC}/15\text{ ns}=3$ A; $P=45\text{ nC}\times12\times25{,}000=13.5$ mW.
- (9) $\Delta V=15(0.4)(0.6)/(470e-6\times20{,}000)=0.383$ V; need ESR, ESL, ripple-current rating, temperature, and cable/connector resistance.
- (10) $P=10^2(1\text{ m}\Omega)=0.1$ W; 20% resistance rise raises the sense voltage 20% at the same current (and shifts the trip threshold).

---

## Errata and traps

- **The schematic wire is not the current path.** At switching edges the current flows through the capacitor, switch, shunt, and return in a physical loop. Draw the loop on the layout, estimate its area, and measure the switch-node overshoot; do not assume a short schematic connection is a low-inductance layout.
- **A small loop is not optional at 48 V.** A 20 nH loop and a 10 A/50 ns edge produces 4 V, and the resulting ring can exceed a 60 V MOSFET's rating. Use short, wide copper, ceramic capacitors right at the switches, and a solid return path.
- **The bulk capacitor does not cover the switching edge.** Its ESR/ESL and remote placement make it ineffective at tens of nanoseconds. Place low-ESL ceramic capacitors at each leg.
- **The shunt's Kelvin connection is part of the current scaling.** A 1 mΩ shunt plus 2 mΩ of shared trace reads 3× high. Route the sense pair from the shunt pads and keep the amplifier's reference at the shunt's Kelvin pad.
- **Do not tie the shunt sense ground to the power ground at the amplifier.** That reintroduces the load-current drop into the measurement. Use a differential Kelvin pair and a local filter.
- **Gate-loop and power-loop return paths are different.** Sharing the source return adds common-source inductance, slows turn-on, and can cause false turn-on. Use a Kelvin source pin or a dedicated driver return.
- **Datasheet $R_{DS(on)}$ is at 25 °C and a specified $V_{GS}$.** It rises with temperature and may be much higher at a low gate-drive voltage. Use the hot value and check the gate-drive UVLO.
- **Thermal vias are not a substitute for copper area and airflow.** A few vias under a thermal pad help spread heat, but the board's copper planes and the enclosure determine the real $\theta_{JA}$. Measure at rated load and maximum ambient.
- **A 1 oz, 1 mm trace cannot carry 10 A over a long path.** Calculate resistance and dissipation; use wide planes, multiple layers, 2 oz copper, or busbars.
- **The bench's 20 nH and 2 nH are bracketing values.** It models the bus loop with a pulsed current source, not a MOSFET half-bridge. Use it to understand $L\,di/dt$, then measure the real switch node with a differential probe.
- **Ground-referenced scope probes short the switch node.** Use a differential probe or an isolated channel; never clip a grounded scope probe to the phase node or a floating power stage.
- **The current-sense amplifier is not a short-circuit protection by itself.** Its bandwidth, saturation recovery, and common-mode range determine whether it can see the fault; the comparator and latch in Lesson 29 are the hardware trip path.
- **Do not confuse the simulation's ideal capacitor with a real MLCC.** A real capacitor loses capacitance with DC bias, has ESR/ESL, and has a ripple-current temperature rise; check the datasheet and measure the bus ripple.

---

**Next:** Lesson 28 completes the power system around the inverter: precharge, inrush, DC-link sizing, braking, regenerative energy, fuses, contactors, and the sequencing interlock that keeps a 48 V battery from welding a contactor or exploding a capacitor.
