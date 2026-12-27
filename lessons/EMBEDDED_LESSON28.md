# Embedded Lesson 28 — Precharge, Inrush, Braking, Regeneration, Fuses, and Contactors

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


**Reference:** battery and DC-link capacitor datasheets; precharge resistor pulse-power and energy ratings; DC contactor and high-speed fuse datasheets (DC voltage rating, making/breaking, $I^2t$, interrupting rating); brake-chopper MOSFET and resistor SOA; gate-driver and comparator application notes; IEC 60664-1 creepage/clearance guidance; Lesson 11 on inrush and hot-plug; Lesson 23 on braking and body-diode energy return; Lesson 27 on power-stage layout.

**Why this lesson:** the inverter is only one block of a 48 V drive. Around it sit the battery, fuse, contactor, precharge resistor, DC-link capacitor, brake chopper, and the firmware that sequences them. A 1000 µF capacitor connected directly to a 48 V battery through 100 mΩ looks like a 480 A short circuit for the first tens of microseconds. A spinning motor that is commanded to stop can return energy to the bus; if the battery cannot absorb it, the bus voltage rises until a capacitor or MOSFET fails. An AC contactor that interrupts DC current may arc until it destroys itself. This lesson gives the numbers for precharge, regenerative clamping, fuse/contactor coordination, and the interlock state machine that firmware must implement before PWM is allowed.

---

## 1. Concept

### 1.1 The DC-link system

```text
  battery + ──[F1 fuse]──[K1 main contactor]──┬──[K2 precharge]──[Rpre]──┐
                                              │                           │
                                              ├──[K3 brake chopper]──[Rbrk]│
                                              │                           │
                                              └──────[C_bulk + C_ceramic]─┴── inverter
                                                           │
  battery − ───────────────────────────────────────────────┴── power ground / chassis
```

- **Fuse F1** protects the battery and wiring from a short circuit. It must be rated for DC voltage and have an interrupting rating above the available battery fault current. A fuse near the battery is the last line of defence; it does not replace the contactor or current-limited precharge.
- **Main contactor K1** connects the battery to the DC link after precharge. It must be a DC-rated contactor with the required making/breaking current and coil economy/flyback. Check whether it is allowed to break motor current in a fault; an AC contactor on 48 V DC can arc.
- **Precharge contactor K2 and resistor Rpre** limit the initial capacitor charging current. Once the bus is close to battery voltage, K1 closes; K2 then opens. The bypass timing and voltage threshold are firmware/hardware safety interlocks.
- **Brake chopper K3 and resistor Rbrk** dissipate regenerative energy when the bus exceeds a safe limit. The chopper is a switch (MOSFET/IGBT) driven by a hysteretic comparator or the MCU; the resistor must handle both average power and pulse energy.
- **DC-link capacitance** supplies the inverter's switching ripple and stores energy. Its maximum voltage must cover battery full charge, regenerative clamp, and transient overshoot. Its ripple-current rating must cover the inverter's AC current.

The physical order matters. The precharge path must bypass only the main contactor, not the fuse. The brake chopper must be on the bus side of the main contactor so it can clamp the bus before the contactor opens. The fuse must be close to the battery to protect the wiring even if the contactor welds.

### 1.2 Why direct connection is dangerous

A capacitor discharged to 0 V looks like a short at the instant of connection. With battery resistance/cable resistance $R$ and capacitance $C$:

$$i(t)=\frac{V_{bat}}{R}e^{-t/(RC)},\qquad \tau=RC.$$

With $V_{bat}=48$ V, $R=100$ mΩ, and $C=1000\,\mu$F:

$$\tau=0.1\times1000\times10^{-6}=100\,\mu\text{s},\qquad I_{peak}=\frac{48}{0.1}=480\ \text{A}.$$

The bench `lesson28_precharge_direct.cir` gives 479.52 A at 0.1 µs, settling to 48 V in about 1 ms. A 480 A pulse can weld connector contacts, blow a fuse with insufficient $I^2t$ rating, damage the battery's protection board, or collapse the battery voltage and reset the logic supply. Precharge is not “nice to have” on a 1000 µF, 48 V bus.

### 1.3 Precharge resistor sizing

With a series precharge resistor $R_{pre}$, the initial current is $V_{bat}/(R_{pre}+R_{path})$, and the RC time constant is approximately $(R_{pre}+R_{path})C$. The capacitor voltage is

$$v_C(t)=V_{bat}\left(1-e^{-t/\tau}\right)$$

for an ideal source and a light load. With 47 Ω and 1000 µF, $\tau\approx47$ ms; the initial current is about 1.02 A, not 480 A. The capacitor is 95% charged after about $3\tau=141$ ms and 99% after about $4.6\tau=216$ ms; the bench's 10 kΩ load divider makes the final precharge value about 47.7 V, and bypass at 300 ms occurs at about 47.69 V.

The resistor must survive both the **peak power** and the **total energy**:

$$P_{peak}\approx\frac{V_{bat}^2}{R_{pre}},\qquad
E_R=\frac12 CV_{bat}^2.$$

For 48 V, 47 Ω, and 1000 µF: $P_{peak}=49$ W and $E_R=1.152$ J. A resistor's steady-state power rating does not tell you whether it survives a 49 W pulse for tens of milliseconds; check the pulse-power curve and the thermal mass. Use a wirewound or surge-rated resistor, mount it where it can dissipate heat, and do not put it in a sealed plastic enclosure without a thermal calculation.

A larger precharge resistor reduces peak current but lengthens precharge. A smaller resistor charges faster but demands a larger pulse-power resistor and puts more stress on the contactor and fuse. Choose the resistor from the required precharge time, the contactor's making current, the fuse's $I^2t$, and the resistor's pulse rating—all together.

### 1.4 Bypass timing and the residual inrush

When the main contactor closes, the bus voltage should already be close to the battery voltage. If it closes too early, the residual difference drives a current through the main contactor and battery path resistance:

$$I_{bypass}\approx\frac{V_{bat}-v_C}{R_{path}}.$$

If $v_C=45.6$ V (95% of 48 V) and $R_{path}=0.11\,\Omega$, the current is about 21.8 A. At the bench's 47.69 V, the current is about 2.8 A; the bench shows a 2.757 A spike at 300.05 ms. The contactor and fuse see that current; a large residual inrush can still stress them even though the precharge resistor did most of the work. Close the main contactor when the bus is within a specified percentage of battery voltage (for example, within 1–2 V) and verify the time from capacitor age/temperature.

### 1.5 Regenerative energy and the brake chopper

A motor driven by an inverter can return mechanical energy to the DC link during braking or when the load overhauls the motor. If the battery cannot accept the current (a bench supply, a diode-isolated source, a full battery, or a disconnected contactor), the DC-link voltage rises:

$$\frac12 C\left(V_{clamp}^2-V_{nom}^2\right)=\int P_{regen}\,dt.$$

With $C=1000\,\mu$F, $V_{nom}=48$ V, and $V_{clamp}=54$ V, the capacitor absorbs only

$$\Delta E=\frac12(1000\times10^{-6})(54^2-48^2)=0.306\ \text{J}.$$

At 10 A of regenerative current, the ideal capacitor voltage rises at

$$\frac{dV}{dt}=\frac{I_{regen}}{C}=\frac{10}{1000\times10^{-6}}=10{,}000\ \text{V/s}=10\ \text{V/ms}.$$

The 6 V rise takes about 0.6 ms before the brake chopper must act; the bench reaches 53.99 V at 0.70 ms because the 10 A current ramps over the first 0.1 ms. Once the bus reaches the clamp, the chopper switches the brake resistor across the bus to hold the voltage. A hysteretic controller turns on above 54 V and off below, say, 52 V; a PWM controller holds the average brake current equal to the regen current. The resistor sees a high pulse power when on and must be rated for the average braking power and the pulse energy.

The **bench's brake chopper is an averaged behavioral model**: `Bbrake` draws a smooth current that rises toward $v_{bus}/2$ (a 2 Ω load) when the bus exceeds 54 V. It does not simulate the individual PWM pulses, but it gives the correct average voltage clamp and resistor current. With a 10 A regen source, the equilibrium is 53.9867 V and 9.9946 A through the brake branch; the remaining few milliamps go into the 10 kΩ bleed. The exact voltage is slightly below 54 V because the smooth turn-on function needs a small overdrive error to conduct 10 A.

### 1.6 Fuse and contactor coordination

A fuse is a controlled weak link. Its datasheet has:

- **Rated voltage (AC/DC):** a 250 V AC fuse is not automatically a 48 V DC fuse. DC arcs do not self-extinguish at a current zero; the fuse must be DC-rated for the voltage and available fault current.
- **Rated current and derating:** at elevated ambient and in a holder, the fuse carries less than its nominal current. Derate for temperature, altitude, and continuous current.
- **Melting $I^2t$ and clearing $I^2t$:** the fuse must not melt on normal inrush or motor start, and must clear a short-circuit fault before the wiring or battery is damaged. Check the fuse's $I^2t$ against the precharge/direct inrush and against the contactor's withstand.
- **Interrupting rating:** the fuse's breaking capacity must exceed the battery's prospective short-circuit current. A small glass fuse in a high-current battery pack is not a safety device.
- **DC rating and polarity:** some fuses/breakers are polarity-sensitive; follow the datasheet.

A contactor is a switching device, not a fuse. Check its DC making/breaking rating, continuous current, coil voltage, coil suppression, auxiliary contact, and mechanical life. An AC contactor used on DC may not extinguish the arc; a DC-rated contactor has magnetic blowout or a specified DC breaking capability. If the contactor must open under a fault, the fuse and contactor must be coordinated: the fuse clears the high-current fault, and the contactor isolation is verified after the current is gone. A precharge contactor only carries the precharge current and can be smaller, but it still must be rated for the bus voltage and the precharge current.

### 1.7 Bleed/discharge and stored energy

After the main contactor opens, the DC-link capacitor remains charged. A 1000 µF, 48 V capacitor stores 1.152 J—enough to shock and to damage a connector or MOSFET if shorted. A bleed resistor of 10 kΩ gives a time constant of 10 s; discharging from 48 V to 5 V takes $t=RC\ln(48/5)\approx10\,\text{s}\times2.26=22.6$ s. A 1 kΩ bleed gives 1 s time constant and dissipates 2.3 W at 48 V continuously—too much for a standby drain in many systems. Use an active discharge (switched resistor) after the contactor opens, or a bleed resistor sized for the safety requirement and the standby power budget. Measure the bus voltage before touching the bus; do not rely on a “discharge” LED.

### 1.8 Firmware state machine and interlocks

A safe 48 V drive state machine has explicit states:

```text
  INIT ──► PRECHARGE ──(Vbus ≥ Vmin & timeout ok)──► READY
    │           │                                      │
    │           └──(timeout/fault)──► FAULT            ├──► ENABLE ──► RUN
    │                                                  │        │        │
    └───────────────(power-on reset)                   │        └──(fault)─┘
                                                       ▼
                                                   DISCHARGE
```

- **INIT:** verify bus voltage near 0 V before closing precharge; check contactor feedback (if available); check gate-driver fault; check brake chopper off.
- **PRECHARGE:** close precharge contactor, keep main open, monitor bus voltage and current; if voltage does not rise within a timeout, open precharge and flag a precharge fault. Do not enable PWM.
- **READY:** when bus is within tolerance of battery voltage, close main contactor, wait for contactor feedback, open precharge contactor. Verify bus voltage remains stable; only then allow PWM enable.
- **ENABLE/RUN:** enable gate driver, start PWM with current limit, monitor bus voltage, current, temperature, and trip latch. If regen overvoltage occurs, enable the brake chopper before the bus exceeds the capacitor/MOSFET rating.
- **FAULT:** disable PWM immediately, turn off gate driver enable, command brake chopper if the bus is overvoltage, open main contactor only according to its rating/sequencing, and latch the fault. Do not automatically retry into a persistent fault.
- **DISCHARGE:** open main and precharge, enable active discharge if fitted, wait for bus below a safe threshold, and log the event. Require a deliberate reset/clear after the cause is removed.

Firmware-visible interlocks include: bus voltage measurement with an isolated divider/ADC, precharge timeout, main contactor feedback, gate-driver ready/fault, current-sense trip latch, brake-chopper overcurrent/desaturation, battery temperature, and a heartbeat/watchdog. The hardware must also default to a safe state if firmware hangs: pull gate-driver enable low, keep contactors open, and have a hardware overvoltage clamp/trip independent of software.

---

## 2. Hand derivation

### 2.1 Direct inrush and $I^2t$

For an RC charging circuit from $V$ through $R$:

$$i(t)=\frac{V}{R}e^{-t/\tau},\qquad \tau=RC.$$

With 48 V, 100 mΩ, and 1000 µF:

$$I_0=480\ \text{A},\qquad \tau=100\,\mu\text{s},\qquad
I^2t=\int_0^\infty i^2dt=\frac{I_0^2\tau}{2}
=\frac{480^2(100\times10^{-6})}{2}=11.52\ \text{A}^2\text{s}.$$

The bench's direct case peaks at 479.52 A at 0.1 µs and is essentially charged within 1 ms. A fuse's melting $I^2t$ must exceed this pulse with margin at the actual ambient; a contactor or connector must withstand the peak current and the $I^2t$.

### 2.2 Precharge current, time, and resistor energy

With 47 Ω, 100 mΩ path, and 1000 µF:

$$I_0=\frac{48}{47.1}=1.019\ \text{A},\qquad
\tau\approx47.1\text{ ms}\times\frac{10\text{ k}\Omega}{10\text{ k}\Omega+47.1\,\Omega}\approx47.1\ \text{ms}.$$

The capacitor reaches $1-e^{-t/\tau}$ of its final voltage. At 150 ms ($3.18\tau$), it is about 95.8% of final; the bench with the 10 kΩ load gives 45.78 V. At 300 ms ($6.37\tau$), it is about 99.8% of final; the bench gives 47.69 V. The energy stored in 1000 µF at 48 V is

$$E_C=\frac12CV^2=\frac12(1000\times10^{-6})(48^2)=1.152\ \text{J}.$$

In an ideal RC charge the resistor dissipates the same 1.152 J; the peak resistor power is $48^2/47=49$ W, so the resistor's pulse rating matters even though the average over a long precharge may be lower.

### 2.3 Residual bypass current

At the instant the main contactor closes, the current is

$$I_{bypass}=\frac{V_{bat}-v_C}{R_{path}}.$$

If $V_{bat}=48$ V and the bus is at 47.69 V with $R_{path}=0.11\,\Omega$, $I=2.8$ A. If the bus is only at 45.6 V, $I=21.8$ A. The contactor's making rating and the fuse's $I^2t$ must cover the worst-case residual voltage at the minimum allowed precharge voltage and maximum path resistance. The firmware should verify the bus voltage fraction before closing the main contactor, not just a fixed timer alone.

### 2.4 Regenerative clamp energy and capacitor rise

The capacitor energy between 48 V and 54 V is 0.306 J. At 10 A regen, the voltage slope is 10 V/ms, so the 6 V rise takes about 0.6 ms. If the inverter is braking a motor with 0.1 J/ms (100 W) of mechanical energy, the bus rises 10 V/ms at 10 A; a small change in braking torque changes the current and time. The brake chopper must respond before the bus reaches the capacitor/MOSFET rating (for example, 60 V or 63 V); set the clamp comfortably below that, and check the capacitor's surge voltage and the MOSFET's $V_{DS}$ rating.

The average brake resistor power at clamp voltage $V_{clamp}$ and average regen current $I_{regen}$ is

$$P_{brake}\approx V_{clamp}I_{regen}.$$

At 54 V and 10 A, that is 540 W. With a 2 Ω resistor, the instantaneous on-current at 54 V is 27 A and the instantaneous power is $54^2/2=1458$ W; the chopper duty is about $10/27=0.37$, so the average power is $0.37(1458)\approx540$ W. The resistor must handle the average power for the braking duration and the pulse power during the on-time. For a 2 ms event the energy is about 1.08 J; for a repeated 100 ms braking event the average power may still require a large chassis-mounted resistor.

### 2.5 Contactor and fuse sequencing

The precharge contactor must make the capacitive inrush; the main contactor must make only the small residual current. The main contactor must break the load current only if it is DC-rated for that current; otherwise, disable PWM and wait for current to decay before opening. In a fault, the fuse clears the short-circuit current; the contactor provides isolation after the fault current is interrupted. Check the contactor's making/breaking table and the fuse's time-current curve at the battery's maximum fault current.

### 2.6 Bleed discharge

For a bleed resistor $R_b$ and capacitor $C$:

$$v_C(t)=V_0e^{-t/(R_bC)},\qquad
t=\ R_bC\ln\left(\frac{V_0}{V_{safe}}\right).$$

With 1000 µF and 10 kΩ, $t=22.6$ s to 5 V. With 1 kΩ, $t=2.26$ s. Check the resistor's continuous power $V^2/R_b$ at the maximum bus voltage; a 1 kΩ bleed at 60 V dissipates 3.6 W continuously, which may be unacceptable in a battery-powered system. Use a switched active discharge or a bleed resistor only for the required storage time.

### 2.7 Fuse $I^2t$ comparison

The precharge resistor current is about 1.02 A with a 47 ms time constant; its $I^2t$ is

$$I^2t\approx\frac{I_0^2\tau}{2}=\frac{(1.019)^2(0.0471)}{2}=0.0245\ \text{A}^2\text{s}.$$

The direct connection is 11.52 A²s—about 470× larger. A fuse that survives the normal precharge pulse may still be damaged by direct connection; that is the quantitative reason to precharge. The fuse must also survive the motor's starting current and the brake chopper's fault current, which are separate checks.

---

## 3. Worked numerical example

**Example 28.1 — 48 V, 1000 µF DC link, 10 A motor drive.** The battery path resistance is 100 mΩ, the precharge resistor is 47 Ω, the brake resistor is 2 Ω, and the bus clamp is 54 V. The bus capacitor is 1000 µF with 20 mΩ ESR; the battery is a 48 V pack.

1. **Direct connection:** $I_0=480$ A, $\tau=100\,\mu$s, $I^2t=11.52$ A²s. The bench peaks at 479.52 A at 0.1 µs and is charged by 1 ms. Never connect the discharged capacitor directly; a fuse/connector/contactor can be damaged even if the average current is small.
2. **Precharge:** with 47 Ω, $I_0=1.019$ A, $\tau=47.1$ ms. At 150 ms the bench is 45.78 V; at 300 ms it is 47.69 V. The resistor peak power is 49 W and the stored energy is 1.152 J; choose a surge-rated resistor and verify its pulse curve.
3. **Bypass:** closing the main contactor at 47.69 V with 0.11 Ω path resistance gives about 2.8 A; the bench shows 2.757 A at 300.05 ms. Closing at only 45.6 V would give 21.8 A, so set the voltage threshold, not just the timer.
4. **Brake clamp:** the capacitor absorbs only 0.306 J from 48 V to 54 V. A 10 A regen current raises the bus at 10 V/ms, reaching the clamp in about 0.6 ms. The bench reaches 53.9867 V at 0.70 ms and holds it with 9.9946 A in the brake branch. At 54 V and 10 A the average brake power is about 540 W; the 2 Ω resistor sees 27 A and 1458 W when the chopper is on, so size both average power and pulse energy.
5. **Discharge:** 10 kΩ bleed discharges 1000 µF from 48 V to 5 V in about 22.6 s; 1 kΩ takes 2.26 s but dissipates 2.3 W at 48 V continuously. Use a switched discharge or a resistor sized for the safety and standby requirements.
6. **Fuse coordination:** the direct inrush is 11.52 A²s, while the 47 Ω precharge is 0.0245 A²s. Check the fuse's DC voltage rating, interrupting rating, ambient derating, and $I^2t$ against the actual battery fault current and the precharge pulse.
7. **Firmware:** precharge timeout, bus-voltage window, main-contactor feedback, and brake-chopper overvoltage clamp are all hardware/firmware interlocks. The gate driver must remain disabled until the main contactor is closed and the bus is stable. On a fault, disable PWM before opening the contactor unless the contactor is rated to break the current.

---

## 4. Circuit

### 4.1 Direct connection into the DC link (no precharge)

**Netlist (`../embedded_sim/lesson28_precharge_direct.cir`):**

```ngspice
* Lesson 28: no precharge, 48 V into 1000 uF through 100 m ohm battery path
Vbat bat 0 DC 48
Rbat bat cap 100m
Cbus cap 0 1000u IC=0
Rload cap 0 10k
.control
tran 10u 3m uic
setplot tran1
wrdata lesson28_precharge_direct.txt v(cap) i(Vbat)
.endc
.end
```

![Schematic — Lesson 28: no precharge, 48 V into 1000 uF through 100 m ohm battery path](../figures/lesson-28-no-precharge-48-v-into-1000-uf-through-100-m-ohm-b.png)

![Waveform — Lesson 28: no precharge, 48 V into 1000 uF through 100 m ohm battery path](../graphs/lesson28_precharge_direct.png)

The bench starts with `IC=0` and `uic`, so the capacitor is discharged at $t=0$. The 100 mΩ path limits the peak to 479.52 A, and the capacitor reaches 48 V within about 1 ms. The file has two vectors (`v(cap)`, `i(Vbat)`), so current is column 3 in Python; the negative sign is the source current convention.

### 4.2 Precharge with 47 Ω and bypass at 300 ms

**Netlist (`../embedded_sim/lesson28_precharge.cir`):**

```ngspice
* Lesson 28: 48 V precharge, 47 ohm into 1000 uF, bypass at 300 ms
Vbat bat 0 DC 48
Rbat bat src 100m
Spre src pre gpre 0 SW
Rpre pre cap 47
Sbyp src cap gbyp 0 SW
Cbus cap 0 1000u
Rload cap 0 10k
Vgpre gpre 0 PULSE(0 5 1m 100u 100u 400m 1)
Vgbyp gbyp 0 PULSE(0 5 300m 100u 100u 400m 1)
.model SW SW(Ron=0.01 Roff=1Meg Vt=2.5 Vh=0)
.control
tran 100u 350m uic
setplot tran1
wrdata lesson28_precharge.txt v(cap) i(Vbat) v(gbyp)
.endc
.end
```

![Schematic — Lesson 28: 48 V precharge, 47 ohm into 1000 uF, bypass at 300 ms](../figures/lesson-28-48-v-precharge-47-ohm-into-1000-uf-bypass-at-300-m.png)

![Waveform — Lesson 28: 48 V precharge, 47 ohm into 1000 uF, bypass at 300 ms](../graphs/lesson28_precharge.png)

The precharge switch closes at 1 ms, and the bypass switch closes at 300 ms. The bench has three vectors (`v(cap)`, `i(Vbat)`, `v(gbyp)`), so capacitor voltage is column 1, battery current column 3, and bypass gate column 5. At 150 ms the capacitor is 45.78 V; at 300 ms it is 47.69 V, and the bypass inrush peaks at 2.757 A at 300.05 ms. The final bus is 47.9995 V.

### 4.3 Regenerative clamp with a 2 Ω brake chopper

**Netlist (`../embedded_sim/lesson28_brake_chopper.cir`):**

```ngspice
* Lesson 28: 48 V regen clamp, 10 A into 1000 uF, 2 ohm brake chopper at 54 V
Iregen 0 bus PWL(0 0 0.1m 10 5m 10)
Cbus bus 0 1000u IC=48
Vbrk bus bk 0
* Smooth behavioral brake chopper: off below 54 V, about 2 ohm above 54 V
Bbrake bk 0 I = v(bus)/2 * 0.5*(1+tanh((v(bus)-54)/0.05))
Rbleed bus 0 10k
.control
tran 1u 2m uic
setplot tran1
wrdata lesson28_brake_chopper.txt v(bus) i(Vbrk)
.endc
.end
```

![Schematic — Lesson 28: 48 V regen clamp, 10 A into 1000 uF, 2 ohm brake chopper at 54 V](../figures/lesson-28-48-v-regen-clamp-10-a-into-1000-uf-2-ohm-brake-cho.png)

![Waveform — Lesson 28: 48 V regen clamp, 10 A into 1000 uF, 2 ohm brake chopper at 54 V](../graphs/lesson28_brake_chopper.png)

The current source ramps from 0 to 10 A over 0.1 ms and holds 10 A. The behavioral brake branch draws an averaged current that approaches $v_{bus}/2$ above 54 V; this is a smooth model of a hysteretic/PWM chopper with a 2 Ω brake resistor. The bus reaches 53.9867 V at 0.70 ms and stays there; the brake current is 9.9946 A at 2 ms. The `Vbrk` source is a 0 V current-sense source for the brake branch, so the file has two vectors (`v(bus)`, `i(Vbrk)`), with current in column 3.

### 4.4 Power-system architecture and sequencing

```text
  Battery + ──[F1 DC fuse]──[K1 main]──┬──[K2 precharge]──[Rpre 47Ω]──┐
                                        │                              │
                                        ├──[Qbrake + Rbrk 2Ω]──────────┤
                                        │                              │
                                        └──────[Cbulk 1000µF]──────────┴── 3-phase bridge
                                                       │
  Battery − ────────────────────────────────────────────┴── power ground / chassis
                                                       │
                                              [bleed / active discharge]
```

- **F1** near the battery; DC-rated, interrupting rating above prospective fault current, $I^2t$ coordinated with precharge and wire.
- **K1** DC-rated main contactor; making only residual current after precharge; breaking only if rated for the current, otherwise PWM off and wait.
- **K2** precharge contactor; closes first, opens after K1 feedback confirms closed.
- **Rpre** wirewound/surge-rated; mount for heat; check peak power and energy.
- **Qbrake/Rbrk** on the bus side of K1; clamp below capacitor/MOSFET maximum; check resistor pulse and average power.
- **Bleed/active discharge** to bring the bus below the touch-safe threshold after K1 opens.
- **Bus-voltage sense** isolated or high-impedance divider with protection; used by firmware and hardware comparator.
- **Contactor feedback** auxiliary contacts or voltage/current sensing; detect welded K1 and failed K2.

### 4.5 Bring-up points

1. With the battery disconnected, measure bus capacitance, precharge resistor, brake resistor, and contactor coil resistance; verify polarity and creepage/clearance.
2. Use a current-limited bench supply or a battery with a fuse and a safe test load. Verify the precharge sequence manually before enabling firmware.
3. Scope battery current, bus voltage, and contactor coil during precharge. Confirm peak current, precharge time, and bypass residual current.
4. Verify precharge timeout and abort behavior with a deliberately open precharge path or a low battery.
5. Test the brake chopper with a separate current source or a low-energy regen source; verify clamp voltage, chopper gate, and resistor temperature. Do not start with a full-energy motor spin.
6. Verify contactor open/close sequencing and feedback; check that PWM cannot enable before READY.
7. Inject a bus overvoltage, a precharge timeout, a welded-contactor indication, and a brake-chopper overcurrent; verify safe shutdown and latching.
8. Measure bleed discharge time from the maximum bus voltage; verify the touch-safe threshold before handling.
9. Check fuse and contactor coordination with the battery datasheet and a qualified reviewer; do not test high-current faults without a proper fixture.
10. Record the precharge current, bypass transient, clamp voltage, and discharge time in the bring-up log.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson28_precharge_direct.cir
ngspice -b lesson28_precharge.cir
ngspice -b lesson28_brake_chopper.cir
```

Analyze the precharge and clamp:

```python
import numpy as np

d = np.loadtxt("lesson28_precharge_direct.txt")
t, v, i = d[:, 0], d[:, 1], d[:, 3]
print("direct peak", abs(i).max(), "at", t[np.argmax(abs(i))]*1e6, "us")

d = np.loadtxt("lesson28_precharge.txt")
t, v, i = d[:, 0], d[:, 1], d[:, 3]
print("precharge peak before bypass", abs(i[t < 300e-3]).max())
for tc in (150e-3, 299e-3, 300.1e-3, 350e-3):
    k = np.argmin(abs(t - tc))
    print(tc*1e3, "ms", "v", v[k], "i", i[k])
print("overall peak", abs(i).max(), "at", t[np.argmax(abs(i))]*1e3, "ms")

d = np.loadtxt("lesson28_brake_chopper.txt")
t, v, ib = d[:, 0], d[:, 1], d[:, 3]
print("brake max", v.max(), "at", t[np.argmax(v)]*1e3, "ms; ib final", ib[-1])
```

Compute the design numbers:

```python
V, R, C = 48.0, 0.1, 1000e-6
print("direct I0", V/R, "tau us", R*C*1e6, "I2t", (V/R)**2*(R*C)/2)
Rpre = 47.0
print("precharge I0", V/(Rpre+R), "tau ms", (Rpre+R)*C*1e3)
print("energy", 0.5*C*V**2, "peak R power", V**2/Rpre)
print("regen energy 48-54", 0.5*C*(54**2-48**2))
print("regen dV/dt V/ms at 10A", (10/C)/1e3)
print("bleed 10k to 5V s", 1000e-6*10e3*__import__("math").log(48/5))
print("precharge I2t", (V/(Rpre+R))**2*((Rpre+R)*C)/2)
```

The precharge file has three vectors; use columns 0, 1, 3, 5. The brake file has two; use columns 0, 1, 3. The `Vbrk` source is a 0 V sense source; if you omit it, ngspice cannot report `i(Bbrake)` in `wrdata`.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Direct inrush peak, 100 mΩ, 1 mF | 480 A | 479.52 A | <0.1% | $V/R$ initial |
| Direct $I^2t$ | 11.52 A²s | — | — | $(V/R)^2RC/2$ |
| Direct charge time constant | 100 µs | ~100 µs | — | $RC$ |
| Precharge peak, 47 Ω | 1.019 A | 1.0189 A | <0.1% | $V/(R_{pre}+R_{bat})$ |
| Precharge time constant | 47.1 ms | ~47 ms | — | $(R_{pre}+R_{bat})C$ |
| Bus at 150 ms | ~45.8 V (with 10 kΩ load) | 45.78 V | <0.1% | RC + divider |
| Bus at 300 ms | ~47.69 V | 47.69 V | <0.1% | Nearly charged |
| Bypass residual current at 300 ms | 2.8 A | 2.757 A | 1.5% | $(48-47.69)/0.11$ |
| Stored energy, 1 mF at 48 V | 1.152 J | — | — | $\frac12CV^2$ |
| Precharge resistor peak power | 49 W | — | — | $V^2/R$ |
| Regen energy 48→54 V | 0.306 J | — | — | $\frac12C(V_2^2-V_1^2)$ |
| Regen $dV/dt$ at 10 A | 10 V/ms | ~10 V/ms | — | $I/C$ |
| Brake clamp voltage, 10 A, 2 Ω | ~54 V | 53.9867 V | <0.1% | Averaged chopper equilibrium |
| Brake current at clamp | 10 A | 9.9946 A | <0.1% | Regen minus bleed |
| Brake average power at 54 V, 10 A | 540 W | — | — | $V I$ |
| Bleed 10 kΩ, 48→5 V | 22.6 s | — | — | $RC\ln(V_0/V)$ |

The direct and precharge cases show the same 1 mF capacitor; only the series resistance changes. The bypass bench shows that even a 47.69 V capacitor still draws 2.76 A when the main path closes—precharge reduces the stress, it does not eliminate the need to check the bypass threshold. The brake bench is an average model, not a switching simulation; use it for the voltage-clamp energy balance, then simulate or measure the actual hysteretic chopper and resistor pulse.

---

## 7. Numericals to solve

1. **Direct inrush.** A 60 V battery connects to a 2200 µF capacitor through 150 mΩ. What are the peak current, time constant, and $I^2t$?
2. **Precharge sizing.** You need the bus to reach at least 95% of 60 V within 200 ms into 2200 µF. What maximum RC time constant and minimum precharge resistance are allowed? What is the peak current and peak resistor power?
3. **Precharge energy.** For a 60 V, 2200 µF bus with the resistor from problem 2, what energy is stored and what energy does the resistor dissipate in an ideal RC charge?
4. **Bypass current.** The main contactor closes when the bus is at 90% of 60 V and the path resistance is 80 mΩ. What is the residual current? What if the threshold is 98%?
5. **Regen clamp.** A 60 V bus has 2200 µF and a 66 V brake clamp. How much energy does the capacitor absorb between 60 and 66 V? At 15 A regen, how fast does the bus rise?
6. **Brake resistor.** The clamp is 66 V, the regen current is 15 A, and the brake resistor is 3 Ω. What is the instantaneous on-current and power? What duty cycle holds the clamp, and what average power does the resistor dissipate?
7. **Fuse $I^2t$.** A precharge resistor limits current to 2 A with a 30 ms time constant. What is the $I^2t$? Compare with a 50 A²s fuse melting $I^2t$ and state the margin.
8. **Bleed.** A 2200 µF bus at 60 V must discharge to below 30 V in 5 s. What bleed resistance is needed? What continuous power does it dissipate at 60 V?
9. **Contactor sequencing.** Name three conditions firmware must check before closing the main contactor and two conditions before enabling PWM.
10. **Brake chopper failure.** If the brake chopper MOSFET fails open during a 15 A regen event, what happens to the bus voltage, and what hardware protection should stop the motor before the capacitor is damaged?

**Selected checks:**

- (1) $I_0=60/0.15=400$ A; $\tau=0.15(2200\,\mu\text{F})=330\,\mu\text{s}$; $I^2t=(400)^2(330\,\mu\text{s})/2=26.4$ A²s.
- (2) 95% in 200 ms requires $e^{-t/\tau}\le0.05$, so $t/\tau\ge2.996$, $\tau\le66.8$ ms; $R_{total}\ge66.8\text{ ms}/2200\,\mu\text{F}=30.4\,\Omega$. Neglecting the battery path, use at least about 30 Ω; $I_0\approx60/30.4=1.97$ A; peak resistor power $\approx60^2/30.4=118$ W. Check pulse rating and use a larger resistor if needed.
- (3) $E_C=\frac12(2200\,\mu\text{F})(60^2)=3.96$ J; an ideal RC charge dissipates the same 3.96 J in the resistor.
- (4) At 90% of 60 V, $V_C=54$ V, residual 6 V/80 mΩ =75 A; at 98%, 1.2 V/80 mΩ=15 A.
- (5) $\Delta E=\frac12(2200\,\mu\text{F})(66^2-60^2)=\frac12(2200\mu)(756)=0.832$ J; $dV/dt=15/2200\mu=6818$ V/s=6.82 V/ms; 6 V takes about 0.88 ms.
- (6) On-current 66/3=22 A; instantaneous power $66^2/3=1452$ W; duty to hold 15 A is $15/22=0.682$; average power $0.682(1452)\approx990$ W, equal to $66\times15=990$ W.
- (7) $I^2t=(2)^2(0.030)/2=0.060$ A²s; a 50 A²s fuse has ample margin (roughly 800×), though the actual peak current and ambient must also be checked.
- (8) $30=60e^{-5/(R_bC)}$, so $R_bC=5/\ln2=7.21$ s; $R_b=7.21/(2200\mu)=3.28$ kΩ; continuous power at 60 V $=60^2/3280=1.10$ W.
- (9) Precharge complete (bus voltage within threshold), main contactor feedback confirms closed, precharge contactor feedback confirms open, no gate-driver/overcurrent fault, bus voltage stable. Before PWM: main closed, precharge open, gate driver ready, bus voltage in range, no latched trip, current zero/rotor state known.
- (10) Bus voltage rises at 15 A/2200 µF =6.82 V/ms; from 60 V to 66 V in 0.88 ms. A hardware overvoltage comparator should disable PWM and/or enable an independent clamp before the capacitor/MOSFET rating is exceeded; the fuse/contactor does not protect against overvoltage.

---

## Errata and traps

- **A 48 V battery into a 1000 µF capacitor is a 480 A event, not a “small inrush.”** The bench shows 479.52 A through just 100 mΩ. Precharge every discharged DC link before closing the main contactor.
- **The precharge resistor's power rating is not its pulse rating.** A 47 Ω resistor sees 49 W at the instant of connection and absorbs 1.15 J. Check the pulse curve, mounting, and temperature; a small 1 W resistor will fail even though the average precharge power over minutes is tiny.
- **A fixed precharge timer is not enough.** The capacitor's capacitance tolerance, temperature, aging, and the battery voltage determine the bus voltage at the end. Measure the bus voltage and require both a minimum voltage and a timeout abort before closing the main contactor.
- **Closing the main contactor early still draws a large residual current.** At 95% of 48 V the residual current is about 22 A with 0.11 Ω; at 99.4% it is 2.8 A. Set a voltage window, not just “wait 300 ms.”
- **A 54 V clamp is not a 54 V guarantee.** The bus capacitor, MOSFET, gate driver, and connector must all be rated above the maximum battery voltage plus regen clamp plus transient overshoot. Check the capacitor's surge rating and the MOSFET's $V_{DS}$ margin.
- **The brake chopper is not a continuous current sink unless the resistor is rated for it.** At 54 V and 10 A the average power is 540 W; a small resistor will burn. Check average power, pulse power, and resistor temperature; mount it on a heatsink/chassis if needed.
- **The averaged brake model is not a switching simulation.** It gives the clamp equilibrium and energy balance, not the switching ripple, MOSFET switching loss, or resistor pulse current. Build and test the real chopper with a current-limited source first.
- **An AC contactor is not automatically a DC contactor.** DC arcs do not pass through zero every half-cycle. Check the DC voltage/current breaking rating and the contactor's magnetic blowout; a contactor that welds closed is a safety hazard.
- **A fuse must be DC-rated with adequate interrupting capacity.** A 250 V AC glass fuse in a 48 V battery pack may not clear a high-current fault safely. Check voltage, current derating, $I^2t$, and interrupting rating against the battery's prospective fault current.
- **The fuse is not a precharge resistor.** It protects wiring from a short; it is not designed to absorb the normal capacitor-charging energy. The precharge resistor limits the current, and the fuse must survive that pulse.
- **Stored energy remains after the contactor opens.** A 1000 µF, 48 V capacitor holds 1.15 J; a 10 kΩ bleed takes 22.6 s to reach 5 V. Use an active discharge or a properly rated bleed and measure the bus before touching it.
- **Firmware must not automatically retry a fault.** A precharge timeout, welded contactor, overcurrent latch, or brake-chopper fault must be latched and reported; blind auto-retry can turn a protection circuit into a pulse-width-limited short circuit.
- **Opening the main contactor under load can arc or weld.** If the contactor is not rated to break the motor/fault current, disable PWM, let the current decay, then open the contactor; the fuse handles high-current faults.
- **The bench uses a 10 kΩ load.** Its final precharge voltage is about 47.7 V, not exactly 48 V. In a real drive, the inverter's leakage/bleed and the bus-voltage divider change the final value; measure the actual bus.

---

**Next:** Lesson 29 turns to the hardware fault path: shunt comparator overcurrent, RC blanking, desaturation detection, latch behavior, and the trip chain that must shut down the gate driver before firmware can react.
