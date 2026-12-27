# Embedded Lesson 34 — Capstone: Isolated MCU Motor-Drive Interface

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


**Reference:** Lessons 3, 8, 10, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, and 33; IEC 60664-1 and IEC 62368-1 (insulation coordination, clearance/creepage, touch current); IEC 61000 series (ESD, EFT, surge, conducted/radiated emissions); CISPR 11/32; ISO 11898-1/-2 and CAN FD transceiver/isolator datasheets; TIA/EIA-485 and Modbus application notes; USB 2.0/Type-C and IEEE 802.3 Ethernet references; isolated gate-driver, digital-isolator, isolated-DC-DC, current-sense amplifier, comparator, shunt, DC-link capacitor, MOSFET, TVS, and connector datasheets; manufacturer application notes on half-bridge layout, Kelvin shunt sensing, desaturation protection, Miller clamps, DC-link capacitors, precharge/braking, and isolated motor-drive grounding.

**Why this lesson:** every previous lesson solved one piece of an embedded power board. This capstone makes the pieces share one 48 V bus, one ground architecture, one isolation barrier, one trip chain, one firmware state machine, and one bring-up plan. The hard part is the interfaces between the pieces. A 1 mF DC-link capacitor with 20 mΩ ESR and 10 nH ESL has a different ripple at 20 kHz than an oscilloscope probe suggests; a 1 mΩ shunt with a 50× amplifier and a 1 µs RC filter trips at 30 A only after 1.1 µs, not instantly; a hardware latch that holds a fault for 0.1 s is a feature, but only if firmware clears it after the fault is gone; and an isolated gate driver is only isolated if no ground pour, shield pigtail, or ESD return bridges the barrier. The capstone uses two validated benches—a 48 V DC link under a 10 A, 20 kHz PWM load and a 30 A shunt trip chain with RC filtering and a latched gate shutdown—to anchor the numbers, then builds the complete architecture, firmware contract, bring-up sequence, and fault-injection matrix around them.

---

## 1. Concept

### 1.1 Requirements and architecture

The reference design is an isolated MCU interface for a 48 V, 10 A, 20 kHz three-phase motor drive. It is an integration example, not a specific commercial product; every number is a design target or a bench checkpoint that must be re-derived for the actual motor, bus tolerance, isolation requirement, and safety standard.

```text
  DC input 36-60 V nominal (48 V)
  ┌──────────┐   ┌─────────┐   ┌───────────┐   ┌────────────────────────────┐
  │ connector│──►│ fuse /  │──►│ precharge │──►│ 48 V DC link               │
  │ TVS/EMI  │   │ contactor│   │ R + relay │   │ 1 mF bulk + 200 nF ceramic │
  └──────────┘   └─────────┘   └───────────┘   └──────────────┬─────────────┘
                                                              │
                    ┌─────────────────────────────────────────┼───────────────────────┐
                    │                                         │                       │
              ┌─────▼─────┐                            ┌──────▼──────┐         ┌──────▼──────┐
              │ brake     │                            │ 3-phase     │         │ auxiliary / │
              │ chopper   │                            │ half-bridge │         │ isolated    │
              │ + resistor│                            │ 6 MOSFETs   │         │ supplies    │
              └───────────┘                            └──────┬──────┘         └──────┬──────┘
                                                              │                       │
                                                    gate drivers + desat        isolated DC-DC
                                                    + Miller clamp              3.3 V / 5 V logic
                                                              │                       │
                                                    shunts + isolated sense      ┌──────▼──────┐
                                                              │                 │ isolated MCU │
                                                              │                 │ PWM, ADC,    │
                                                              │                 │ trip, state  │
                                                              │                 │ machine      │
                                                              │                 └──────┬──────┘
                                                              │                        │
                                                    hardware trip latch        isolated CAN FD /
                                                    (comparator + latch)       RS-485 / USB /
                                                              │                 Ethernet with ESD
                                                              └────────────────────────┘
  Motor phases + encoder: shielded cable, 360° chassis bond; encoder isolated or
  differential RS-422 with common-mode choke and TVS; shield is not signal ground.
```

The design targets:

| Item | Target | Reference / note |
|---|---:|---|
| DC bus | 48 V nominal, 36–60 V operating window | Confirm against supply and regen transients |
| Load | 10 A peak/phase, 20 kHz PWM, ~50% duty example | Bench uses 10 A, 24.9 µs pulse every 50 µs |
| Overcurrent threshold | 30 A | 1 mΩ shunt × 50 gain, 1.5 V comparator threshold |
| Hard fault | 60 A test ramp, 10–20 µs | Bench fault, 3.6 W instantaneous in shunt |
| DC link | 1 mF bulk + 200 nF ceramic | 20 mΩ/10 nH bulk, 5 mΩ/2 nH ceramic |
| Control isolation | Functional isolation with certified barrier | Safety rating depends on product/standard |
| Gate drive | Isolated driver, UVLO, desat, Miller clamp | Bootstrap/isolated supply per Lesson 21/22 |
| Communications | Isolated CAN FD or RS-485/Modbus | Lesson 30/31; USB/Ethernet diagnostics Lesson 32 |
| Enclosure / EMC | Chassis bond at entry, CM/DM filtering | Lesson 33 |

**Load profile.** The benches model a single-equivalent 48 V bus feeding a 10 A load switched at 20 kHz, 24.9 µs on every 50 µs (49.8% duty, average 4.98 A, rounded to 5 A in hand calculations). In a three-phase inverter the phase currents are sinusoidal and the DC-link current is a chopped sum of phase currents; the rectangular 10 A pulse is a conservative teaching waveform that exercises both the low-frequency bulk capacitor and the high-frequency ceramic/ESL path.

### 1.2 Power path: DC link, precharge, braking, protection

A 48 V bus is low voltage compared with mains, but it is not low energy. A 1 mF capacitor at 48 V stores

$$E=\tfrac12 CV^2=\tfrac12(1\times10^{-3})(48)^2=1.152\ \text{J}.$$

A 1.2 mF effective bank stores 1.382 J. That energy is harmless if controlled and dangerous if dumped into a connector, a MOSFET, or a technician's probe. The power path must define:

- **Input protection:** DC-rated fuse or breaker with adequate interrupt rating, reverse-polarity protection (ideal diode/MOSFET or blocking diode), TVS/varistor sized below the MOSFET and capacitor voltage ratings, and connector keying. An AC fuse's voltage/interrupt rating is not automatically valid on a 48 V DC battery bus.
- **Precharge:** the bulk capacitor is discharged before connection. Closing a contactor directly across 1 mF through 50 mΩ of cable/ESR can demand hundreds of amperes. Precharge limits the current with a resistor or active current limiter, then a second contactor/relay shorts the resistor after the bus is near the supply. The precharge resistor must absorb the capacitor energy repeatedly and survive a failed-sequence fault; the contactor must be DC-rated for the load and interruption.
- **Contactor/relay sequencing:** precharge first; verify bus voltage above threshold; close main contactor; open precharge path. On shutdown, disable PWM first, then open the main contactor, then discharge or prove the bus is below the safe threshold. A contactor that opens a live inductive motor current will arc unless it is rated for that duty and the motor current has been brought to zero.
- **Braking/regen:** a decelerating motor returns energy to the DC link. If the supply cannot absorb it, bus voltage rises. A brake chopper compares bus voltage against a hysteresis window and dumps excess energy into a brake resistor. Size the resistor for average braking power and peak energy, check its pulse/thermal rating, and verify the chopper's gate drive and freewheel path. If braking is not fitted, the drive must trip on bus overvoltage before the capacitor or MOSFETs are damaged.
- **DC-link capacitors:** the bulk capacitor supplies low-frequency PWM current and ride-through; the ceramic capacitor supplies the fast switching edge and filters high-frequency ringing. Both need voltage derating, ripple-current rating, temperature rating, and a layout that minimizes loop inductance. ESL and ESR are not parasitic afterthoughts—at 20 kHz and especially at the switching edge they dominate the measured waveform.
- **Hot loop:** the DC-link capacitor → high-side/low-side switch → shunt/return loop determines the switching overshoot, radiated field, and ground bounce (Lesson 27). Place the ceramic capacitors directly across the half-bridge legs, use a tight power loop, and keep gate-drive returns separate from power return currents. The lesson's 2 nH ceramic ESL is optimistic if the capacitor is placed 20 mm away with long traces; the real loop includes trace and via inductance.

### 1.3 DC-link ripple: charge, ESR, ESL, and parallel branches

For a capacitor carrying a current pulse, the terminal voltage has three components:

$$\Delta V(t)\approx\underbrace{\frac{1}{C}\int i_C\,dt}_{\text{charge}}+\underbrace{i_C R_{ESR}}_{\text{ESR step}}+\underbrace{L_{ESL}\frac{di_C}{dt}}_{\text{ESL spike}}.$$

In the frequency domain,

$$Z_C(j\omega)=R_{ESR}+j\omega L_{ESL}+\frac{1}{j\omega C},\qquad |Z_C|=\sqrt{R_{ESR}^2+\left(\omega L_{ESL}-\frac{1}{\omega C}\right)^2}.$$

The capacitor's self-resonant frequency is

$$f_{SRF}=\frac{1}{2\pi\sqrt{L_{ESL}C}}.$$

Below $f_{SRF}$ it is capacitive; above $f_{SRF}$ the ESL dominates and it looks inductive. Paralleling a bulk capacitor and a ceramic capacitor gives low ESR/ESL at high frequency and high capacitance at low frequency, but it can also create an anti-resonance between the two branches if their impedances and layout inductances are not controlled. Check the parallel impedance with the actual ESL and damping; do not assume two capacitors always behave as one ideal capacitor.

In the bench:

| Branch | Capacitance | ESR | ESL | Series $f_{SRF}$ |
|---|---:|---:|---:|---:|
| Bulk | 1 mF | 20 mΩ | 10 nH | 50.3 kHz |
| Ceramic | 200 nF | 5 mΩ | 2 nH | 7.96 MHz |
| Combined (ideal C sum) | 1.2 mF | — | — | — |

For the 10 A, 24.9 µs pulse, the ideal charge droop if the capacitor supplied all the current is

$$\Delta V_{charge}=\frac{I\Delta t}{C}=\frac{10(24.9\times10^{-6})}{1.2\times10^{-3}}=0.2075\ \text{V}.$$

The ESR step at 10 A is 0.20 V for the bulk branch and 0.05 V for the ceramic branch; the ESL spike for a 100 A/µs edge is $L\,di/dt=2\ \text{nH}\times100\ \text{A/µs}=0.20$ V for the ceramic and 1.0 V for the 10 nH bulk branch. In the real circuit the source, cable resistance, and capacitor sharing reduce the low-frequency capacitor droop, but the edge spikes still appear at the bus. This is why the bus waveform has narrow notches at the switching edges while the bulk node moves smoothly.

The average load is 4.98 A (call it 5 A). With 50 mΩ cable resistance, the average bus drop is $5\times0.05=0.25$ V, so the steady average is about 47.75 V from a 48 V source. The cable/DC-link time constant is roughly $R C=0.05\times1.2\ \text{mF}=60\ \mu\text{s}$, so the first few hundred microseconds show the bus average settling from 48 V toward 47.75 V. That drift is not a failing capacitor; it is the source resistance charging the average load.

Ripple current is as important as ripple voltage. For a rectangular load of amplitude $I$, duty $D$, supplied by a constant average source current, the capacitor RMS current is approximately

$$I_{C,rms}\approx I\sqrt{D(1-D)}.$$

At $I=10$ A and $D=0.498$, $I_{C,rms}\approx5$ A. The bulk ESR alone would dissipate $I^2 R_{ESR}=25\times0.02=0.5$ W if it carried all of that ripple; the ceramic branch carries the high-frequency part and has its own ESR loss. Check each capacitor's ripple-current rating at the actual switching frequency and ambient temperature. Heating raises ESR and shortens life; a capacitor that is electrically adequate but has no ripple-current margin will fail in the enclosure.

### 1.4 Gate drive, desaturation, and current sensing

The power stage is a three-phase bridge with six N-channel MOSFETs (or SiC/GaN devices with their own gate-drive rules). Each half-bridge needs:

- **Dead time** so the high-side and low-side switches never conduct simultaneously (Lesson 22).
- **Bootstrap or isolated high-side supply.** A bootstrap capacitor refreshes only when the low-side switch conducts; it cannot support 100% high-side duty indefinitely. At high duty or low speed, check the minimum low-side on-time and bootstrap refresh, or use an isolated/charge-pump supply. The supply must stay above the gate-driver UVLO threshold during the longest high-side pulse.
- **Gate resistor and Miller clamp.** The gate resistor controls $dV/dt$, switching loss, and ringing. A high-side switch's rapid $dv/dt$ injects current through $C_{gd}$ into the gate; a Miller clamp or negative gate bias prevents a parasitic turn-on. Too large a gate resistor causes slow switching and excessive loss; too small causes ringing, EMI, and gate-oxide overstress. Measure the gate waveform and switch-node overshoot.
- **Desaturation protection.** A desat comparator monitors the switch's on-state voltage (or a sense FET) and trips if the device is on but not saturated—typically a short circuit or loss of gate drive. Blanking must ignore the initial turn-on transient and the switching noise; after blanking, a fault must charge a soft-turn-off or gate-disable path. Desat is the fast protection for a hard short; the shunt comparator is the slower, calibrated overcurrent protection. Lesson 29 quantifies the difference between a direct comparator false trip and a filtered/blanked trip.
- **Isolation and propagation delay.** An isolated gate driver or digital isolator + gate driver must have adequate CMTI (common-mode transient immunity), working voltage, propagation delay matching, UVLO, and fail-safe output. The driver's output must be actively pulled low if the logic side loses power or the MCU resets. A gate driver that floats or latches on when the MCU is in reset is a shoot-through and overvoltage hazard.

The shunt chain in this capstone is:

```text
  phase current ──► 1 mΩ shunt ──► 50× amplifier ──► 1 kΩ/1 nF RC ──► comparator (1.5 V) ──► latch ──► gate disable
                    Kelvin sense     0.05 V/A          τ = 1 µs         30 A threshold        100 pF      active low
```

Numbers:

- Shunt: 1 mΩ. At 10 A rms it dissipates 0.1 W; at 30 A, 0.9 W; at a 60 A pulse, 3.6 W. A 3 W/5 W, low-TCR, four-terminal shunt with a pulse-energy rating is a reasonable starting point; check temperature rise and the amplifier's input common-mode range.
- Amplifier: 50×, so 1 mV at the shunt becomes 50 mV; 60 A produces 60 mV at the shunt and 3.0 V at the amplifier output. The 1.5 V comparator threshold therefore corresponds to 30 A. Amplifier offset matters: 1 mV of input offset becomes 1 A of current error at 1 mΩ with 50× gain. Use a low-offset current-sense amplifier or calibrate offset in firmware at zero current, and check CMRR/common-mode range.
- Filter: 1 kΩ + 1 nF gives $\tau=1\ \mu\text{s}$ and $f_{-3dB}=159$ kHz. It rejects switching spikes and high-frequency noise, but it also delays the fault trip. The comparator and latch must not rely on the filter alone for a hard short; desat handles the fast fault, and the comparator threshold/time must be chosen for the FET's safe operating area.
- Comparator: in the bench it is an ideal behavioral comparator that outputs 3.3 V above 1.5 V. In hardware use a real comparator with specified propagation delay, hysteresis, input common-mode range, and output logic level; add blanking/time qualification after gate edges if switching noise can false-trigger it. Do not let a comparator input float during power-up.
- Latch: the bench's behavioral latch charges a 100 pF capacitor at 1 mA when the comparator is high, with a 1 GΩ leak (τ = 0.1 s), and disables the gate when the latch exceeds 1 V. A real implementation is an SR latch or comparator-plus-flip-flop with a hardware set input and a firmware-controlled reset; a capacitor alone is not a production latch because leakage, temperature, and noise are uncontrolled. The bench uses the capacitor to make the hold time and charge delay visible.

### 1.5 Isolation, grounding, and safety architecture

The MCU/control domain is isolated from the power stage when the product needs one or more of:

- ground-offset tolerance between the controller and the motor/field wiring,
- noise isolation from high-$dV/dt$ switch nodes and motor common-mode current,
- communication/field-bus isolation (CAN FD, RS-485, USB/Ethernet diagnostics),
- safety isolation required by the product standard or by the customer's installation.

The isolation barrier must be designed as a system, not just a part:

```text
  Power domain (PGND)                    barrier                      Control domain (GND)
  ┌──────────────────────┐          ┌─────────────────┐          ┌──────────────────────┐
  │ 48 V bus / bridge    │          │ isolated gate   │          │ MCU / ADC / PWM     │
  │ gate drivers         │◄────────►│ driver/digital  │◄────────►│ 3.3 V logic         │
  │ shunt/desat          │          │ isolator        │          │ isolated CAN/RS-485 │
  │ brake chopper        │          └─────────────────┘          │ USB/Ethernet diag.  │
  └──────────────────────┘                                             └──────────────────┘
           │                                │                                   │
         PGND                           chassis/PE                       isolated GND
           └────────── defined bond(s) ─────┴──────────── short chassis bonds ───┘
```

- **Power ground (PGND):** the 48 V bridge, DC-link capacitors, shunts, gate-driver return, and brake chopper. It carries fast high-current pulses; keep its loop small and its traces wide/short. Do not route analog or logic return current through the power-stage copper.
- **Control ground (GND):** the isolated MCU, ADC reference, crystal, and logic. It is referenced to the MCU's isolated supply and must not be bonded to PGND through an unintended path (a shield, a debug probe ground, a USB cable shield, or a mounting boss).
- **Chassis/protective earth (PE):** the metal enclosure and cable shields. Bond the motor-cable shield and connector shells to chassis at the enclosure entry with a 360° clamp or short wide connection (Lesson 33). The shield is not the signal return and is not a substitute for PE. If the controller is in a plastic enclosure, define the CM return architecture explicitly and test it.
- **Barrier components:** isolated gate drivers/digital isolators, isolated DC-DC, isolated current-sense amplifier or isolated ADC, isolated CAN/RS-485 transceivers, and isolated encoder supply/interface. Each has a working voltage, transient rating, CMTI, barrier capacitance, creepage, clearance, and certification class. Keep copper and ground pours clear of the barrier; add a board slot only where the standard and layout require it, not as a substitute for a proper certified part.
- **Common-mode current across the barrier:** high $dv/dt$ at the switch node couples through the barrier capacitance and the motor/transformer capacitance. A 3 pF barrier at 20 kV/µs gives 60 mA of common-mode current (Lesson 21), enough to disturb a poorly grounded control board. A low-impedance chassis return and careful placement of the barrier/Y-capacitor network are essential. Y capacitors across a safety barrier must be safety-rated and within touch-current limits; do not fit an ordinary 50 V ceramic to "fix" noise.
- **Safety:** 48 V is typically SELV, but the motor can regenerate, the bus can have transients, and the energy in the capacitor bank and rotating motor is real. If the drive connects to mains-powered equipment or field wiring with hazardous voltages, the applicable standards (IEC 62368-1, IEC 60664-1, IEC 61000, etc.) determine the isolation, creepage/clearance, touch-current, and protective-earth requirements. Mark high-energy/isolated areas, use lockout/tagout for service, and never defeat PE or the isolation barrier to make a measurement easier.

### 1.6 Firmware state machine and system supervisor

Firmware is part of the safety chain, but it cannot be the only protection. The gate driver's desat, the shunt comparator, and the hardware latch must turn the gate off even if the MCU is hung or resetting. Firmware's job is sequencing, monitoring, logging, and controlled recovery:

```text
  POWER_ON
     │
     ▼
  SELF_TEST ──► PRECHARGE ──► READY ──► PWM_RUN ──► BRAKE
     │              │            │          │           │
     │ fault        │ fault      │ fault    │ fault     │ done
     ▼              ▼            ▼          ▼           ▼
  SAFE_FAULT ◄──────────────────────── TRIP_LATCHED ◄──┘
     │                                      │
     │ log, wait for safe clear command     │ bus discharged, fault gone, clear
     ▼                                      ▼
  SAFE_FAULT                           SELF_TEST / READY
```

Recommended states and guards:

- **POWER_ON/SELF_TEST:** gate driver disabled; verify logic rails, isolated supply, gate-driver fault output, desat blanking circuit, shunt offset (zero current), ADC reference, temperature sensors, clock, watchdog, comms; check bus voltage below a safe threshold before precharge.
- **PRECHARGE:** close precharge path; monitor bus voltage slope and time; verify bus reaches the threshold within the timeout; detect a shorted bus or stuck contactor. Then close main contactor, verify feedback, open precharge path. Do not enable PWM until precharge is complete and bus voltage is inside the operating window.
- **READY:** gate enabled but PWM duty zero; verify phase currents near zero and gate-driver ready; wait for a valid command and no faults.
- **PWM_RUN:** enable PWM with a defined ramp/soft-start; sample phase currents synchronously with PWM (avoid switching edges); run the current/speed loop at a deterministic rate; monitor: overcurrent latch, gate-driver fault/desat, bus UV/OV, temperature, encoder loss, command timeout, bus ripple/overvoltage, brake operation.
- **BRAKE:** on a stop/overvoltage event, command controlled braking if the bus can accept energy; if bus overvoltage persists, enable brake chopper or trip; do not command reversal or regeneration into a full bus.
- **TRIP_LATCHED/SAFE_FAULT:** hardware gate disable is already active; log the trip source (which comparator/desat/OV/UV/encoder/comms), timestamp, currents, bus voltage, temperature, and fault counters. Keep the gate disabled; do not auto-restart into a fault. Require the fault condition to clear, bus voltage to be safe, and an explicit clear command or a qualified recovery sequence. Test that clear is ignored while the fault is present.
- **Watchdog/reset:** if the MCU resets during PWM, the gate driver's pull-down/Miller clamp and hardware latch must force the gates off; after reset, firmware must not resume PWM from stale RAM/command state. It must go through SELF_TEST/PRECHARGE and require fresh command.

Trip clear sequence in firmware:

```text
  1. Hardware latch is set; gate driver disabled; PWM outputs high-impedance/low.
  2. Firmware reads the hardware fault flags and latches a fault code in RAM/EEPROM.
  3. Firmware waits for the fault source to clear (current below threshold, bus in range).
  4. If auto-recovery is allowed, wait a defined cool-down and verify bus voltage is safe.
  5. Clear the hardware latch only through the dedicated reset path; verify gate feedback is off.
  6. Re-run self-test/precharge/offset calibration; require a new valid run command.
  Never: clear the latch and immediately re-enable PWM in the same control tick.
```

Communication with the PLC/operator uses an isolated CAN FD or RS-485/Modbus link (Lesson 30/31). The command frame includes a sequence number, checksum/CRC (handled by the protocol), timeout/watchdog, and safe-state request. USB/Ethernet, if fitted for diagnostics, must have ESD protection and connector/chassis bonding per Lesson 32; do not use an unisolated debug probe that bridges the barrier while the drive is live.

### 1.7 Thermal, layout, and EMC integration

- **Thermal:** estimate MOSFET conduction and switching loss, gate-drive loss, shunt loss, DC-link capacitor ripple heating, and connector/cable loss. Measure case/heatsink temperatures at rated load in the enclosure; derate for ambient and altitude. Use thermal vias and a heatsink with a flat, controlled interface; keep the NTC/thermal sensor near the hot spot but electrically isolated from the power loop.
- **Layout:** separate power stage, gate drive, current sensing, control/ADC, isolated supplies, and connectors by placement and copper geometry. Keep the hot loop small; keep the shunt Kelvin traces short and differential; keep high-$dV/dt$ switch-node copper small; keep the isolation barrier clear; route CAN/RS-485/USB/Ethernet with their impedance/termination rules and ESD at the connector. The gate-driver return must be short and dedicated, not shared with power return current.
- **EMC:** reduce emissions at the source first—shrink the loop, add local ceramic decoupling, control gate speed, add a snubber if needed, and keep the switch node compact. Then control the path—shielded motor cable with 360° chassis bond, CM choke/Y capacitors at the enclosure entry, isolated communication transceivers with TVS and common-mode chokes, short ESD returns. Finally harden the victim—differential signaling, filters, watchdog, and recovery. Run pre-compliance tests and fix the source before adding a large filter that may resonate (Lesson 33).
- **Grounding:** do not split the ground plane under a fast trace. Use a solid reference plane per domain, keep return currents under/next to their forward conductors, and define the bond between PGND, control GND, and chassis intentionally. Measure ground bounce with a differential probe; a DC meter reading 0 V does not prove a quiet ground at 10 MHz.

### 1.8 Bring-up and validation plan

A mixed-signal power board must be brought up in stages, with current limits and documented go/no-go checks:

1. **Unpowered inspection:** component orientation, capacitor polarity, MOSFET/driver pinout, isolation barrier clearance, creepage, shield/chassis/PE continuity, connector keying, fuse/TVS ratings, and no solder bridges across the barrier.
2. **Auxiliary supplies only:** current-limited logic/isolated supply; verify 3.3 V/5 V rails, isolated rail regulation, gate-driver supply, reference, clock, reset, debug, and quiescent current. Check for back-powering through comms/debug cables.
3. **DC bus with current limit, no motor:** gradually raise bus voltage; verify precharge sequence, bus voltage sensing, DC-link capacitor voltage/ripple, brake chopper threshold (if fitted), and no abnormal heating. Keep PWM off until gate-drive checks pass.
4. **Gate drive and dead time:** with a low bus voltage and current-limited supply, verify PWM, gate-driver UVLO, dead time, bootstrap refresh, desat blanking, and Miller clamp; check gate waveforms with differential probes; confirm no shoot-through.
5. **Low-current motor run:** connect the motor with a current limit; run open-loop/current-controlled at low speed; verify phase current sensing and offset, encoder direction/position, speed loop, and current-loop stability. Stop on any overcurrent or encoder fault.
6. **Trip-chain verification:** inject controlled overcurrent/fault signals (or use a load/electronic fixture) and verify comparator/latch/gate disable; check trip time, latch hold, and safe clear. Verify desat with a safe test fixture if the driver supports it; do not short a live high-energy bus casually.
7. **Rated-load thermal:** run at rated current/speed in the enclosure until temperatures stabilize; measure MOSFETs, shunts, capacitors, magnetics, connectors, cable, and enclosure; verify derating and thermal sensor response.
8. **Fault injection:** overcurrent ramp/step, bus UV/OV, loss of phase, encoder loss, communication loss, watchdog/reset during PWM, stuck latch, precharge failure, brake overvoltage, reverse polarity, and ESD/EFT/surge on connectors/cables. Record the hardware response and firmware state.
9. **EMC pre-compliance:** LISN/conducted emissions, cable common-mode current probe, near-field probes, radiated pre-scan; compare shield/chassis bond and filter configurations; fix the source first.
10. **Final documentation:** schematic/layout revision, BOM with ratings, isolation/creepage/clearance record, thermal measurements, trip/fault-injection log, firmware version/state machine test, cable/shield configuration, and EMC pre-scan results. Re-test after any change.

---

## 2. Hand derivation

### 2.1 DC-link charge, ESR, and ESL

For the capstone bench: $C_{bulk}=1$ mF, $ESR_{bulk}=20$ mΩ, $ESL_{bulk}=10$ nH; $C_{cer}=200$ nF, $ESR_{cer}=5$ mΩ, $ESL_{cer}=2$ nH.

Total capacitance (low-frequency charge): $C=1.2$ mF.

Ideal charge droop for the 10 A, 24.9 µs pulse:

$$\Delta V_{charge}=\frac{10(24.9\times10^{-6})}{1.2\times10^{-3}}=0.2075\ \text{V}.$$

Bulk-only would be $10(24.9\times10^{-6})/1\times10^{-3}=0.249$ V. The ceramic branch adds 20% more capacitance but, more importantly, supplies the fast edge current.

ESR steps at 10 A:

$$\Delta V_{ESR,bulk}=10(0.020)=0.200\ \text{V},\qquad \Delta V_{ESR,cer}=10(0.005)=0.050\ \text{V}.$$

ESL spikes for the pulse edge: the PULSE source has 100 ns rise/fall, so $di/dt\approx10/100\ \text{ns}=100$ A/µs. For the ceramic branch,

$$\Delta V_{ESL,cer}=2\times10^{-9}\times\frac{10}{100\times10^{-9}}=0.20\ \text{V},$$

and for the bulk branch,

$$\Delta V_{ESL,bulk}=10\times10^{-9}\times100\ \text{A/µs}=1.0\ \text{V}.$$

The actual bus edge splits between the parallel branches and the 50 mΩ cable/source, so these are upper-scale estimates; they explain why the bus shows a fast notch at the switching edge while the bulk node (`b2`) moves much more slowly.

Self-resonant frequencies:

$$f_{SRF,bulk}=\frac{1}{2\pi\sqrt{10^{-8}\times10^{-3}}}=50.3\ \text{kHz},$$

$$f_{SRF,cer}=\frac{1}{2\pi\sqrt{2\times10^{-9}\times200\times10^{-9}}}=7.96\ \text{MHz}.$$

At 20 kHz the bulk branch is capacitive; at the switching edge (hundreds of kHz to MHz) the ceramic branch is the low-inductance path. Above 7.96 MHz the ceramic's ESL dominates, and the shunt capacitance/board plane becomes the high-frequency path. This is why layout inductance and capacitor placement matter more than the nominal capacitance for edge spikes.

### 2.2 Average bus voltage and source sharing

The load pulse is on for 24.9 µs of every 50 µs, so the average load is

$$I_{avg}=\frac{24.9}{50}\times10=4.98\ \text{A}\approx5\ \text{A}.$$

The supply is 48 V with 50 mΩ cable resistance. At steady average, the cable carries 5 A and drops

$$V_{drop}=5(0.05)=0.25\ \text{V},$$

so the average bus is about $48-0.25=47.75$ V. The hand estimate assumes the capacitor bank's average voltage equals the bus average (ignoring ESR/ESL and the small ripple), which is close. The approximate source/DC-link time constant is

$$\tau\approx R_{cable}C=0.05(1.2\times10^{-3})=60\ \mu\text{s}.$$

The bench starts at 48 V and the average asymptotically approaches 47.75 V over several hundred µs; the late-window average (250–300 µs) is 47.75393 V, which matches the hand estimate to about 4 mV.

During the 10 A pulse, the source/cable supplies part of the current while the capacitor supplies the rest. A rough current-divider view: at 10 A load, a 0.25 V cable drop gives 5 A from the source; the remaining 5 A discharges the 1.2 mF bank, giving a charge droop of about $5(24.9\ \mu\text{s})/1.2\ \text{mF}\approx0.104$ V—not far from the 0.09–0.12 V bulk-node ripple in the bench. This is only a sanity check; the actual waveform has ESR/ESL steps and a periodic ripple shape.

### 2.3 Capacitor energy, hold-up, and precharge

Capacitor energy at 48 V:

$$E_{1mF}=\tfrac12(10^{-3})(48^2)=1.152\ \text{J},\qquad E_{1.2mF}=\tfrac12(1.2\times10^{-3})(48^2)=1.382\ \text{J}.$$

Hold-up time from 48 V to 36 V at constant 10 A:

$$t_{hold}=\frac{C(V_1-V_2)}{I}=\frac{1.2\times10^{-3}(48-36)}{10}=1.44\ \text{ms}.$$

At constant power 480 W, using energy rather than constant current:

$$t_{hold}=\frac{\tfrac12C(V_1^2-V_2^2)}{P}
=\frac{0.5(1.2\times10^{-3})(48^2-36^2)}{480}=1.26\ \text{ms}.$$

The difference is because a constant-power load draws more current as the bus droops. Real ride-through is shorter when the motor/inverter keeps drawing power and the supply is lost; define the hold-up requirement and size the capacitor for it.

Precharge without a resistor: the initial current through 50 mΩ of cable/ESR into a discharged 1 mF capacitor is

$$I_0=\frac{48}{0.05}=960\ \text{A},$$

which is unacceptable for the connector, fuse, cable, and capacitor ripple rating even though the event is brief. With a 47 Ω precharge resistor, the initial current is $48/47=1.02$ A, the time constant is

$$\tau=(47+0.05)(10^{-3})\approx47\ \text{ms},$$

and reaching 95% takes about $3\tau=141$ ms. The resistor must absorb roughly the capacitor energy, 1.15 J per precharge, plus margin for repeated attempts; choose a pulse-energy-rated resistor, not a 0.25 W signal resistor. After the bus is above the precharge threshold and the main contactor closes, bypass the precharge resistor. If the precharge relay welds or the bus has a short, the resistor and contactor must survive until the fuse clears or the supervisor trips; verify the failure mode.

### 2.4 Shunt, amplifier, and comparator threshold

The shunt is $R_{sh}=1$ mΩ. At a phase current $I$,

$$V_{sh}=I R_{sh},\qquad V_{amp}=G V_{sh}=50 I(10^{-3})=0.05 I\ \text{V/A}.$$

So 10 A gives 0.5 V at the amplifier, 30 A gives 1.5 V, and 60 A gives 3.0 V. The comparator threshold $V_{th}=1.5$ V corresponds to

$$I_{trip}=\frac{V_{th}}{G R_{sh}}=\frac{1.5}{50\times0.001}=30\ \text{A}.$$

Shunt power:

$$P_{sh}=I^2 R_{sh}: \quad 10\ \text{A}\to0.10\ \text{W},\quad 30\ \text{A}\to0.90\ \text{W},\quad 60\ \text{A}\to3.6\ \text{W}.$$

The 60 A value is a short pulse in the bench (20–40 µs), but a real short circuit may persist until the fuse/contactor clears; the shunt's pulse-energy and continuous ratings and the amplifier's input protection must be checked for the worst-case fault duration.

### 2.5 RC filter response to the fault ramp

The fault source in the bench is a PWL:

- 0 A from 0 to 10 µs,
- linear ramp from 0 A at 10 µs to 60 A at 20 µs, so $di/dt=6$ A/µs,
- 60 A from 20 to 40 µs,
- linear fall to 0 A from 40 to 42 µs ($di/dt=-30$ A/µs),
- 0 A after 42 µs.

The amplifier output rises at

$$\frac{dV_{amp}}{dt}=6\ \text{A/µs}\times0.05\ \text{V/A}=0.30\ \text{V/µs}.$$

It crosses 1.5 V at

$$t_{30A}=10\ \mu\text{s}+\frac{1.5}{0.30}=15.0\ \mu\text{s}.$$

In the bench, the sample before is 1.49773 V at 14.99244 µs and the sample after is 1.50073 V at 15.00244 µs, so the 1.5 V crossing is essentially 15.0 µs.

The RC filter with $\tau=1\ \mu\text{s}$ filters the ramp. For a ramp $v_{in}(t)=m(t-t_0)$ starting from zero at $t_0=10\ \mu\text{s}$,

$$v_{filt}(t)=m\left[(t-t_0)-\tau+\tau e^{-(t-t_0)/\tau}\right],\qquad t\ge t_0.$$

At $t=15\ \mu\text{s}$, $t-t_0=5\ \mu\text{s}=5\tau$, so

$$v_{filt}(15\ \mu\text{s})=0.30\left[5-1+e^{-5}\right]=0.30(4.00674)=1.202\ \text{V}.$$

The bench gives 1.20275 V at 15.00 µs, close to the hand value. Solving $v_{filt}(t)=1.5$ V for $t$:

$$1.5=0.30\left[\Delta t-1+e^{-\Delta t}\right],\qquad \Delta t=t-10\ \mu\text{s}\ \text{in µs},$$

which gives $\Delta t\approx5.9975\ \mu\text{s}$, or $t\approx15.9975\ \mu\text{s}$. The bench's filter crosses 1.5 V at 15.9975 µs and the comparator's discrete output goes high at the 16.00244 µs sample. The RC filter adds about 1.0 µs to the trip relative to the unfiltered 30 A crossing.

For a step rather than a ramp, a first-order RC reaches a fraction of its final value according to $1-e^{-t/\tau}$. A 60 A step produces a 3.0 V amplifier step; the filter reaches the 1.5 V threshold at

$$t=\tau\ln\frac{3.0}{3.0-1.5}=\tau\ln 2=0.693\ \mu\text{s}.$$

A hard short may rise faster than the bench ramp; the exact delay depends on the fault waveform, which is why desat and a fast comparator path are needed in addition to this filtered shunt channel.

### 2.6 Latch charge time and hold time

The behavioral latch is charged by 1 mA when the comparator output is high, into $C_L=100$ pF:

$$\frac{dV_L}{dt}=\frac{I_L}{C_L}=\frac{1\times10^{-3}}{100\times10^{-12}}=10\ \text{V/µs}.$$

The 1 V gate-disable threshold is reached in

$$t_{1V}=\frac{1\ \text{V}}{10\ \text{V/µs}}=0.10\ \mu\text{s}=100\ \text{ns},$$

and 3.3 V is reached in $3.3/10=0.33\ \mu\text{s}$. The gate-disable expression in the bench turns the gate off when the latch passes 1 V; the discrete waveform falls on the 16.10244 µs sample, 100 ns after the 16.00244 µs comparator sample. The total from the 30 A crossing at 15.0 µs to gate off is about

$$t_{trip}=1.10244\ \mu\text{s}.$$

The leak resistor is $R_{leak}=1$ GΩ, so the latch decay time constant is

$$\tau_L=R_{leak}C_L=10^9\times100\times10^{-12}=0.1\ \text{s}.$$

Over 50 µs the decay is negligible: $e^{-50\mu/0.1}\approx0.9995$, so the latch remains above 3.31 V at the end of the run. This is the bench's way of showing a latched fault that does not clear when the overcurrent disappears. In real hardware, use a proper SR latch/flip-flop with a specified reset input and validate the reset path; a leaky capacitor is not a reliable production latch.

### 2.7 Gate-drive and thermal sanity numbers

**Gate charge loss (example):** if a MOSFET has $Q_g=50$ nC and is driven to 10 V at 20 kHz, the gate-drive average power per switch is

$$P_{gate}=Q_g V_g f=50\times10^{-9}\times10\times20\times10^{3}=10\ \text{mW}.$$

Six switches is 60 mW of gate charge power, plus driver quiescent and isolated-supply losses. A 1–2 W isolated DC-DC for the gate-drive domain is a reasonable starting budget, but check the actual driver current and inrush.

**Switching loss (example):** with 48 V bus, 10 A, 20 ns rise and 20 ns fall, and 20 kHz, the rough per-switch switching loss is

$$P_{sw}\approx\tfrac12 V_{bus} I (t_r+t_f) f
=0.5(48)(10)(40\times10^{-9})(20\times10^{3})\approx0.192\ \text{W}.$$

This is a rough linear-approach estimate; the actual overlap depends on the gate drive, diode/body-diode behavior, and whether the switch is hard- or soft-switched. Conduction loss for $R_{DS(on)}$ and duty/current waveform must be added. At 10 A and 5 mΩ, 50% duty gives about $0.5\times10^2\times0.005=0.25$ W per switch; actual phase current is sinusoidal, so use RMS phase current and the switch duty. Check the MOSFET's thermal resistance and heatsink; do not sum rough numbers without margin.

**Isolation/CMTI sanity:** a barrier capacitance of 3 pF driven by a 20 kV/µs switch-node transient produces

$$i_{CM}=C_{bar}\frac{dv}{dt}=3\times10^{-12}\times20\times10^{9}=60\ \text{mA}.$$

That current must return through the chassis/Y-capacitor path, not through the MCU's signal ground. A digital isolator/gate driver with adequate CMTI and a low-inductance barrier/chassis layout is required; a 60 mA ground bounce through a 10 nH return is 0.6 V at a 1 A/ns edge, enough to corrupt logic thresholds. Lesson 21 and Lesson 33 quantify the barrier and shield behavior.

### 2.8 Firmware timing and control-loop budget

At 20 kHz PWM, the period is

$$T_{PWM}=\frac{1}{20{,}000}=50\ \mu\text{s}.$$

A typical current-control loop runs at the PWM rate or half-rate, with the ADC sampled at a defined point in the PWM period away from the switching edges. For a 20 kHz PWM and a current-loop bandwidth of, say, 1–2 kHz, the loop has roughly 10–20 samples per electrical time constant; the exact bandwidth depends on motor inductance/resistance and the sampling/zero-order-hold delay. Keep the control ISR deterministic: use a timer/PWM trigger for the ADC, avoid blocking communication calls in the control loop, and give the trip interrupt the highest priority. The fault trip itself must not wait for the control ISR; the hardware latch disables the gate directly.

A command timeout of a few milliseconds to tens of milliseconds is typical for a motor drive, but it must be chosen against the mechanical/process risk: a stopped communication link should stop the motor safely, not leave PWM running at the last command. The watchdog must reset the MCU and leave the gate driver disabled; after reset, re-run self-test and require a new run command.

---

## 3. Worked numerical example

**Example 34.1 — design and validate the 48 V, 10 A capstone interface.** Requirements: 48 V nominal bus (36–60 V), 10 A peak phase current, 20 kHz PWM, 30 A overcurrent trip, 60 A hard-fault test ramp, isolated MCU/communications, 1 mF bulk + 200 nF ceramic DC link, precharge before main contactor, hardware trip latch, and a bring-up/fault-injection plan.

1. **DC-link capacitance and ripple.** With 1.2 mF effective capacitance and a 10 A, 24.9 µs load pulse, ideal charge droop is 0.2075 V if the capacitor supplies the whole pulse. The 50 mΩ cable shares the average 5 A load, dropping 0.25 V and reducing the low-frequency capacitor ripple; the bench's late-window bus ripple is about 0.552 V peak-to-peak including the edge notches (the bulk node alone is about 0.0896 V p-p). The edge notches are ESR/ESL and layout-driven; measure them with a short-ground-spring probe and check the ceramic placement and loop inductance.
2. **Capacitor selection and hold-up.** At 48 V, 1 mF stores 1.152 J; the 1.2 mF bank stores 1.382 J. For 1.2 mF and a 10 A constant-current hold-up from 48 V to 36 V, $t=1.44$ ms; at constant 480 W, 1.26 ms. Choose capacitor voltage rating above the maximum bus/transient with margin (for example 63 V or 100 V class, depending on the TVS clamp and regen limit), verify ripple-current rating and ESR heating, and check lifetime at the actual ambient. Do not operate a 63 V capacitor at a 60 V regen limit without margin and TVS/brake coordination.
3. **Precharge.** Without precharge, the initial current into a discharged 1 mF bank through 50 mΩ is 960 A. A 47 Ω precharge resistor limits the initial current to about 1.02 A, with $\tau\approx47$ ms and 95% in about 141 ms. The resistor must absorb about 1.15 J per precharge and survive repeated attempts; use a pulse-energy-rated part. Verify bus voltage reaches the threshold before closing the main contactor; if it does not, trip and report a precharge failure. Check that the precharge resistor is bypassed in run and that its failure mode does not leave the bus permanently current-limited or unsafe.
4. **Shunt and trip threshold.** A 1 mΩ shunt with 50× gain gives 0.05 V/A; 30 A gives 1.5 V and 60 A gives 3.0 V. At 30 A the shunt dissipates 0.9 W; at 10 A rms, 0.1 W; at 60 A pulse, 3.6 W. Select a low-TCR, four-terminal shunt with adequate pulse/continuous rating, Kelvin-route the sense traces, and check the amplifier's offset (1 mV input offset = 1 A error) and common-mode range. Put the shunt in the ground/power path where its common-mode and ground-bounce behavior is compatible with the amplifier; high-side sensing may require an isolated/current-sense amplifier with the full bus common-mode range.
5. **Filter and comparator.** The 1 kΩ/1 nF filter has $\tau=1$ µs and $f_{-3dB}=159$ kHz. With the 6 A/µs fault ramp, the amplifier crosses 1.5 V at 15.0 µs, the filter crosses at 15.9975 µs, and the comparator output goes high on the 16.00244 µs sample. A 60 A step through the same filter would reach 1.5 V after 0.693 µs, but a real short can be faster and may not saturate the amplifier cleanly; use desat for the fast hard-short path. Add comparator hysteresis/blanking as needed to avoid switching-edge false trips; test the blanking at minimum and maximum duty, temperature, and bus voltage.
6. **Latch and gate disable.** The latch charges 100 pF at 1 mA: 10 V/µs, 1 V in 100 ns, 3.3 V in 330 ns. The gate turns off at 16.10244 µs in the bench, 1.10244 µs after the 30 A crossing and 100 ns after the comparator sample. The leak resistor gives τ=0.1 s, so the latch holds above 3.31 V at 50 µs even after the fault clears; the gate stays off at 50 µs. In hardware, implement a proper SR latch/flip-flop with a hardware reset path, verify the reset only clears when the fault is gone, and ensure the gate driver's pull-down/Miller clamp keeps the switches off if the MCU resets. Test a stuck-high comparator and a stuck latch; the system must fail safe.
7. **Isolation and supplies.** Use a certified isolated gate driver/digital isolator for each half-bridge or a multi-channel isolated gate driver with desat, UVLO, Miller clamp, and adequate CMTI. Use an isolated DC-DC for the control/gate-drive domain, check its load/line regulation and droop (Lesson 21), and verify the barrier's working voltage, transient rating, creepage/clearance, and barrier capacitance. Keep PGND, control GND, chassis/PE, and isolated field-bus ground distinct except at defined bonds. Where the product requires safety isolation, follow the applicable standard and use certified components; do not rely on a 48 V nominal label to waive isolation/creepage requirements.
8. **Gate drive and dead time.** Verify bootstrap refresh at the maximum high-side duty and minimum PWM frequency; if the high-side switch must stay on longer than the bootstrap refresh allows, use an isolated/charge-pump supply. Set dead time with margin and verify at both edges (Lesson 22). Check gate overshoot/undershoot, Miller turn-on, desat blanking, and soft turn-off. Measure switch-node overshoot with a differential probe and a short ground; keep the hot loop small and add a snubber only if the loss/EMC trade-off is verified.
9. **Braking, protection, and connector.** Add a brake chopper with bus overvoltage hysteresis and a pulse-rated resistor if regeneration can raise the bus; otherwise trip on bus OV before the capacitor/MOSFET rating is exceeded. Use a DC-rated fuse/breaker, reverse-polarity protection, TVS/varistor, precharge contactor, and connector keying. Check the fuse's DC interrupt rating and the contactor's DC load/interruption rating; an AC-rated part may not safely break a 48 V DC fault. Keep the connector/terminals and cable rated for the current and temperature; use strain relief.
10. **Communications, firmware, and EMC.** Use isolated CAN FD or RS-485/Modbus for the PLC link with termination/bias and TVS/CM choke at the connector (Lesson 30/31). If USB/Ethernet diagnostics are fitted, use low-capacitance ESD, proper connector shield/chassis bond, and magnetics/choke design per Lesson 32. Firmware runs the state machine, samples currents synchronously, monitors bus/temperature/encoder/comms, logs faults, and never auto-restarts into a fault. Test reset during PWM, loss of comms, encoder loss, bus UV/OV, precharge failure, and ESD/EFT/surge; verify hardware trip and safe recovery. Run EMC pre-scan and fix the source/loop/shield before adding large filters; bond the motor-cable shield 360° at the enclosure entry and keep the barrier clear.
11. **Validation summary against the benches.** The DC-link bench gives 47.477–48.130 V overall (0.652 V p-p), with 0.552 V p-p and 47.7539 V mean in the 250–300 µs window; the bulk node's 250–300 µs p-p is 0.0896 V. The trip bench gives amplifier max 3.0 V, filter max 3.0 V, latch max 3.3125 V, gate max 10 V; comparator/latch trip and gate disable at 16.10244 µs, and the gate stays off at 50 µs after the fault clears at 42 µs. These are the reference checkpoints for this lesson; a real board must be measured with its own components, layout, and firmware.

---

## 4. Circuit

### 4.1 Capstone DC link: 48 V, 10 A PWM load, ESR and ESL

**Netlist (`../embedded_sim/lesson34_dc_link.cir`):**

```ngspice
* Lesson 34: capstone 48 V DC link, 10 A PWM load, ESR and ESL ripple
Vbat bat 0 DC 48
Rcab bat bus 50m
Lbulk bus b1 10n
Rbulk b1 b2 20m
Cbulk b2 0 1000u
Lcer bus c1 2n
Rcer c1 c2 5m
Ccer c2 0 200n
Iload bus 0 PULSE(0 10 20u 100n 100n 24.9u 50u)
.control
tran 10n 300u
setplot tran1
wrdata lesson34_dc_link.txt v(bus) i(Vbat) v(b2)
.endc
.end
```

![Schematic — Lesson 34: capstone 48 V DC link, 10 A PWM load, ESR and ESL ripple](../figures/lesson-34-capstone-48-v-dc-link-10-a-pwm-load-esr-and-esl-ri.png)

![Waveform — Lesson 34: capstone 48 V DC link, 10 A PWM load, ESR and ESL ripple](../graphs/lesson34_dc_link.png)

`Vbat` is a 48 V ideal source behind 50 mΩ cable resistance `Rcab`. The bulk branch is a 10 nH/20 mΩ/1 mF series model to ground through node `b2`; the ceramic branch is a 2 nH/5 mΩ/200 nF model to ground through node `c2`. `Iload` is a 0–10 A pulse starting at 20 µs, with 100 ns edges, 24.9 µs on-time, and 50 µs period. The output file has three vectors, so the columns are `time, v(bus), time, i(Vbat), time, v(b2)`: `v(bus)` is column 1, `i(Vbat)` is column 3, and `v(b2)` is column 5 in Python. The source current is negative when it delivers current to the bus; use the magnitude and state the sign convention.

Key results: the bus ranges from 47.477447 V (minimum at 270.135 µs) to 48.1297242 V (maximum at 45.135 µs), an overall peak-to-peak of 0.6522772 V. The maximum occurs just after the load turns off at 45 µs: the inductive/ESR transient and the capacitor recharge overshoot the 48 V source before settling. At 20.2 µs, after the rising load edge, the bus is 47.7088365 V while the bulk node is still 47.9996399 V; that difference is the fast ceramic/ESL/ESR notch. The 50–100 µs window has mean 47.818623 V and p-p 0.5316615 V; the 150–200 µs window has mean 47.766400 V and p-p 0.5481566 V; the 250–300 µs window has mean 47.753930 V and p-p 0.5520988 V, with bulk-node p-p 0.0896127 V. The average current from the source is negative (delivering power) with a minimum of −10.4510593 A and a maximum of +2.59448339 A, reflecting the pulsed load and capacitor recharge.

The bench is a lumped equivalent, not a full 3-phase inverter or a capacitor vendor model. It intentionally exposes the ESR/ESL splitting: the bulk node is smooth while the bus has edge notches and a turn-off overshoot. In a real layout, the ceramic capacitor loop includes trace/via inductance and the bridge's switching loop; measure the actual switch-node overshoot and bus ripple with a short-ground-spring probe and verify capacitor ripple current/temperature.

### 4.2 Capstone shunt trip chain: 30 A threshold, RC filtering, latched gate shutdown

**Netlist (`../embedded_sim/lesson34_trip_chain.cir`):**

```ngspice
* Lesson 34: capstone shunt trip chain, 30 A threshold, RC blanking, latched gate shutdown
Ifault 0 s PWL(0 0 10u 0 20u 60 40u 60 42u 0 50u 0)
Rsh s 0 1m
Eamp amp 0 s 0 50
Rf amp filt 1k
Cf filt 0 1n
Bcmp cmp 0 V = 3.3*u(v(filt)-1.5)
* Latch: comparator charges Clatch; Rleak holds the trip for 0.1 s
Blatch 0 latch I = 1m*u(v(cmp)-1.5)*(1-u(v(latch)-3.3))
Clatch latch 0 100p
Rleak latch 0 1G
* Gate enabled at 5 us and disabled once the latch passes 1 V
Bgate gate 0 V = 10*u(time-5u)*(1-u(v(latch)-1.0))
.control
tran 10n 50u
setplot tran1
wrdata lesson34_trip_chain.txt v(amp) v(filt) v(cmp) v(gate) v(latch)
.endc
.end
```

![Schematic — Lesson 34: capstone shunt trip chain, 30 A threshold, RC blanking, latched gate shutdown](../figures/lesson-34-capstone-shunt-trip-chain-30-a-threshold-rc-blanki.png)

![Waveform — Lesson 34: capstone shunt trip chain, 30 A threshold, RC blanking, latched gate shutdown](../graphs/lesson34_trip_chain.png)

`Ifault` drives a 1 mΩ shunt with a 0–60 A ramp (10–20 µs), a 60 A plateau (20–40 µs), and a 2 µs fall (40–42 µs). The controlled source `Eamp` models a 50× differential sense amplifier across the shunt; `Rf`/`Cf` form a 1 kΩ/1 nF filter (τ=1 µs). `Bcmp` is an ideal 3.3 V comparator with a 1.5 V threshold; `Blatch`, `Clatch`, and `Rleak` model a 1 mA charging source into 100 pF with a 1 GΩ leak; `Bgate` is an ideal 10 V gate enable that turns on at 5 µs and off once the latch exceeds 1 V. The data file has five vectors, so the columns are `time, v(amp), t, v(filt), t, v(cmp), t, v(gate), t, v(latch)`; in Python the values are columns 1, 3, 5, 7, and 9.

Key results: the amplifier and filter maxima are 3.0 V (60 A); the comparator is 3.3 V; the gate is 10 V before trip and 0 V after; the latch peaks at 3.31249443 V and holds 3.31137934 V at 50 µs. The comparator rises on the 16.00244 µs sample (filter crossing 15.9975 µs), the latch passes 1 V at about 16.09744 µs, and the gate falls on the 16.10244 µs sample—1.10244 µs after the amplifier crosses 1.5 V at 15.0 µs. When the fault falls at 40–42 µs, the amplifier crosses 30 A at 41 µs, the filter falls below 1.5 V at 41.84045 µs, and the comparator output returns low at the 41.845 µs sample; the latch still holds 3.31165 V at 41.8 µs, 3.31164 V at 42 µs, and 3.31138 V at 50 µs, and the gate remains off. That is the latched-fault behavior the firmware must respect.

The bench omits real comparator propagation delay, hysteresis, input common-mode range, gate-driver turn-off delay, desat, Miller clamp, and the power stage's switching noise. It also models the latch as a charging capacitor rather than an SR flip-flop. Use it to verify timing/scale and the latched-fault concept, then replace each behavioral block with a specified part and test the real chain at temperature and bus voltage.

### 4.3 Capstone board architecture and partition

```text
  ┌─────────────────────────────────────────────────────────────────────────────────┐
  │                        metal enclosure / chassis / PE                             │
  │                                                                                 │
  │  ┌──────────────┐   ┌──────────────────────────┐   ┌─────────────────────────┐  │
  │  │ DC input     │   │ power stage PGND          │   │ control/isolated GND    │  │
  │  │ fuse, TVS,   │──►│ precharge + contactor     │   │ MCU, ADC, PWM, watchdog │  │
  │  │ reverse prot.│   │ 1 mF + 200 nF DC link     │   │ isolated DC-DC + LDO    │  │
  │  │ EMI/CM filter│   │ 3-phase bridge + shunts   │   │ isolated CAN/RS-485     │  │
  │  └──────┬───────┘   │ gate drivers + desat      │   │ USB/Ethernet diagnostics│  │
  │         │           │ brake chopper + resistor  │   └────────────┬────────────┘  │
  │         │           └──────────┬───────────────┘                │               │
  │         │                      │ isolation barrier              │               │
  │         │                      │ (no copper crossing)           │               │
  │         │                      ▼                                ▼               │
  │         │             ┌──────────────────┐            ┌────────────────────┐     │
  │         │             │ motor phases     │            │ encoder/fieldbus   │     │
  │         │             │ shielded cable   │            │ shielded cable     │     │
  │         │             └────────┬─────────┘            └────────┬───────────┘     │
  │         │                      │ 360° chassis bond             │ 360° bond       │
  │         └──────────────────────┴────────────────────────────────┘                │
  │                         protective earth / chassis bond                           │
  └─────────────────────────────────────────────────────────────────────────────────┘
```

Layout notes:

- **Power loop:** place the ceramic DC-link capacitors directly across the bridge legs; minimize the loop from bulk capacitor → bridge → shunt → return. Keep the bulk capacitor's ripple-current path away from the control/ADC reference. Use a solid or carefully stitched PGND plane with a clearly defined gate-drive return.
- **Kelvin shunt:** route two short, matched sense traces from the shunt terminals to the current-sense amplifier/filter; do not share the high-current copper. Keep the amplifier/filter close to the shunt and reference them to a quiet point, not the noisy power return.
- **Gate drive:** use short, symmetric gate loops; place the driver close to the switch; keep the bootstrap/isolated supply and desat components near the driver; route the desat sense with the switch's Kelvin/source connection. Verify creepage/clearance between the logic side, gate-drive side, and switch node.
- **Isolation barrier:** no copper (ground pour, signal, power, or shield) crosses the barrier except the certified isolator/transformer/Y-capacitor paths. Keep the barrier's creepage/clearance per the standard and the certified component's data; ensure the isolated supply's transformer and feedback network maintain the barrier. Do not let a mounting screw, debug header, or USB shield bridge the barrier.
- **Control/ADC:** keep the crystal, reference, ADC, and MCU away from the switch node and motor-phase copper. Route analog shunt/voltage/temperature signals as differential/Kelvin pairs with filters at the ADC. Keep the PWM/gate-drive signals away from the ADC inputs; use a clean ground reference for the control domain.
- **Connectors/shields:** place ESD/TVS and CM chokes at the connectors; bond cable shields/connector shells to chassis at the enclosure entry; keep shield/ESD returns short and wide. Do not route shield/chassis current through the control ground. Use strain relief and keyed connectors; check creepage/clearance at the connector pins.

### 4.4 Firmware state machine and safety contract

```text
  reset / power-on
       │
       ▼
  SELF_TEST ──fail──► SAFE_FAULT
       │ pass
       ▼
  PRECHARGE ──fail──► SAFE_FAULT
       │ bus in window, contactor feedback OK
       ▼
  READY ──run command──► PWM_RUN ──fault/trip──► TRIP_LATCHED ──clear request + safe──► SELF_TEST
       │                    │                          │
       │ stop               │ stop/brake               │ reset/watchdog
       ▼                    ▼                          ▼
  SAFE_FAULT ◄──────── BRAKE ◄──────────────────── SAFE_FAULT
```

Safety contract:

- Hardware trip path (shunt comparator → latch → gate disable, and desat → gate disable) operates independently of firmware and the MCU clock.
- MCU reset, watchdog, loss of PWM, or loss of communication must leave the gate driver disabled; the gate driver has active pull-down/UVLO/fail-safe behavior.
- The latch is cleared only through a deliberate reset path after the fault is gone and the bus is safe; test clearing a fault while the fault is still present and verify PWM cannot restart.
- ADC current sampling is synchronized to PWM, away from switching edges; offset calibration is done with zero current and rechecked before every run; phase-current sign/scale is verified with a controlled load.
- The state machine rejects stale/invalid commands, checks command timeout, limits $dv/dt$/acceleration, and ramps PWM duty/current softly; emergency stop commands a safe stop and does not rely on regenerative braking into a full bus.
- Fault codes, trip source, timestamp, bus voltage, current, temperature, and encoder status are logged before any clear, and the log is retrievable over the isolated communications link.

### 4.5 Bring-up and fault-injection matrix

| Test | Configuration | Expected hardware/firmware response | Evidence |
|---|---|---|---|
| Unpowered inspection | All connectors off, bus discharged | No shorts, correct orientation, barrier clearance, shield/PE continuity | Checklist/photo, resistance measurements |
| Auxiliary supply | Current-limited isolated supply, no bus | Rails/clock/reset/debug OK; no back-powering; normal quiescent current | Rail measurements, current limit |
| Precharge | Current-limited 48 V supply, no PWM | Bus rises within timeout; main contactor closes; no excessive resistor heating | Bus waveform, precharge time |
| Gate drive/dead time | Low bus, current-limited, differential probes | Correct dead time, bootstrap refresh, gate levels, no shoot-through | Gate/switch-node waveforms |
| Low-current run | Motor connected, low current | Phase current sense/offset correct; encoder direction/position correct; smooth current loop | Phase current, encoder, speed trace |
| Overcurrent ramp | Controlled load/bench fault; 30 A threshold | Filter/comparator/latch trip; gate off; trip logged; latch holds after fault clears | Trip timing, gate waveform, fault log |
| Hard fault/desat | Safe test fixture only | Desat trips faster than shunt path; gate off; no MOSFET damage | Desat/gate waveform, fault status |
| Bus UV/OV | Adjust supply/apply controlled regen | PWM disabled or brake chopper active; trip on OV if brake insufficient | Bus waveform, state/fault log |
| Encoder loss | Disconnect/disable encoder | Controlled stop/trip; no runaway; speed/position fault logged | Speed trace, fault log |
| Communication loss | Disconnect CAN/RS-485 or stop command frames | Timeout stops PWM safely; no stale command retained | Command timeout, gate waveform |
| MCU reset/watchdog | Reset during PWM / force watchdog | Gate off immediately; after reset no automatic PWM; self-test/precharge required | Gate waveform, boot log |
| Stuck latch/fault | Force comparator/latch high | PWM inhibited; clear ignored while fault present; system stays safe | State/fault log |
| Precharge failure | Shorted bus/relay stuck | Current limit/fuse clears or timeout trips; no main contactor closure | Bus current, state/fault log |
| ESD/EFT/surge | Product test plan on connectors/cables | No unsafe gate action; recovery or safe latched fault; no corruption/damage | Pre/post fault logs, PHY status |
| Thermal soak | Rated load, enclosure, ambient | Temperatures below ratings with margin; thermal sensor/fan behavior correct | Thermal images, thermocouple data |
| EMC pre-scan | LISN, current probe, near-field, radiated pre-scan | Emissions below target with margin; no resonance/hotspot; fixes verified | Plots, before/after log |

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson34_dc_link.cir
ngspice -b lesson34_trip_chain.cir
```

Analyze the DC link and trip chain:

```python
import numpy as np
import math

# DC link: columns time, v(bus), time, i(Vbat), time, v(b2)
d = np.loadtxt("lesson34_dc_link.txt")
t, bus, ibat, b2 = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
kmin, kmax = np.argmin(bus), np.argmax(bus)
print("bus min", bus[kmin], "at us", t[kmin] * 1e6)
print("bus max", bus[kmax], "at us", t[kmax] * 1e6)
print("bus p-p", bus[kmax] - bus[kmin])
print("i(Vbat) min/max", ibat.min(), ibat.max())
for a, b in ((50e-6, 100e-6), (150e-6, 200e-6), (250e-6, 300e-6)):
    m = (t >= a) & (t <= b)
    print(f"window {a*1e6:.0f}-{b*1e6:.0f} us:")
    print("  bus mean", bus[m].mean(), "p-p", bus[m].max() - bus[m].min())
    print("  b2 mean", b2[m].mean(), "p-p", b2[m].max() - b2[m].min())

# Trip chain: columns time, amp, time, filt, time, cmp, time, gate, time, latch
d = np.loadtxt("lesson34_trip_chain.txt")
t, amp, filt, cmp_, gate, latch = (d[:, 0], d[:, 1], d[:, 3],
                                   d[:, 5], d[:, 7], d[:, 9])
print("trip maxima", amp.max(), filt.max(), cmp_.max(), gate.max(), latch.max())

def crossing(t, v, th, rising=True, after=0.0):
    idx = np.where(t >= after)[0]
    for i in idx[:-1]:
        if rising and v[i] <= th < v[i + 1]:
            return t[i] + (th - v[i]) / (v[i + 1] - v[i]) * (t[i + 1] - t[i])
        if (not rising) and v[i] >= th > v[i + 1]:
            return t[i] + (th - v[i]) / (v[i + 1] - v[i]) * (t[i + 1] - t[i])
    return None

for name, v, th, rising, after in (
    ("amp 1.5 V", amp, 1.5, True, 0),
    ("filt 1.5 V", filt, 1.5, True, 0),
    ("latch 1 V", latch, 1.0, True, 0),
    ("cmp falls", cmp_, 1.5, False, 30e-6),
    ("gate falls", gate, 5.0, False, 6e-6),
):
    print(name, crossing(t, v, th, rising, after))

for th, v in (("first amp >1.5", amp), ("first cmp high", cmp_),
              ("first gate off", gate), ("gate at 50 us", gate),
              ("latch at 50 us", latch)):
    if "first" in th:
        idx = np.where(v > (1.5 if "amp" in th or "cmp" in th else 5))[0][0]
        print(th, "at us", t[idx] * 1e6, "value", v[idx])
    else:
        print(th, v[np.argmin(abs(t - 50e-6))])
```

Compute the design numbers:

```python
import math

C = 1.2e-3
print("charge droop", 10 * 24.9e-6 / C)
print("bulk droop", 10 * 24.9e-6 / 1e-3)
print("ESR steps", 10 * 0.020, 10 * 0.005)
print("ESL spikes", 2e-9 * 10 / 100e-9, 10e-9 * 10 / 100e-9)
print("bulk SRF", 1 / (2 * math.pi * math.sqrt(10e-9 * 1e-3)))
print("ceramic SRF", 1 / (2 * math.pi * math.sqrt(2e-9 * 200e-9)))
print("average load", 10 * 24.9 / 50.0, "cable drop", 10 * 24.9 / 50.0 * 0.05)
print("energy 1mF/1.2mF", 0.5 * 1e-3 * 48**2, 0.5 * 1.2e-3 * 48**2)
print("hold-up 10A", 1.2e-3 * (48 - 36) / 10 * 1e3, "ms")
print("hold-up 480W", 0.5 * 1.2e-3 * (48**2 - 36**2) / 480 * 1e3, "ms")
print("precharge I0/tau", 48 / 47, 47 * 1e-3, "3tau ms", 3 * 47)
print("shunt amp V/A", 1e-3 * 50, "30A/60A", 30 * 0.05, 60 * 0.05)
print("shunt power 10/30/60 A", 10**2 * 1e-3, 30**2 * 1e-3, 60**2 * 1e-3)
print("RC tau", 1e3 * 1e-9, "f3dB", 1 / (2 * math.pi * 1e3 * 1e-9))
print("latch dV/dt V/us", 1e-3 / 100e-12 / 1e6)
print("latch 1V/3.3V ns", 100e-12 * 1 / 1e-3 * 1e9, 100e-12 * 3.3 / 1e-3 * 1e9)
print("leak tau s", 1e9 * 100e-12)
```

The DC-link file has three vectors, so the values are columns 1, 3, and 5; the trip-chain file has five vectors, so the values are columns 1, 3, 5, 7, and 9. The trip-chain `Bcmp`/`Bgate` are behavioral switches, so the 10 ns sample grid quantizes the output edges; the continuous filter/latch crossings and the first-sample transitions are both useful checkpoints.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Combined DC-link capacitance | 1.2 mF | 1.2 mF | 0% | 1 mF + 200 nF |
| Ideal charge droop, 10 A/24.9 µs | 0.2075 V | — | — | $I\Delta t/C$ |
| Bulk-only charge droop | 0.249 V | — | — | 1 mF |
| Bulk ESR step at 10 A | 0.200 V | — | — | 20 mΩ |
| Ceramic ESR step at 10 A | 0.050 V | — | — | 5 mΩ |
| Ceramic ESL spike, 100 A/µs | 0.20 V | — | — | 2 nH |
| Bulk ESL spike, 100 A/µs | 1.0 V | — | — | 10 nH |
| Bulk branch SRF | 50.3 kHz | — | — | 10 nH, 1 mF |
| Ceramic branch SRF | 7.96 MHz | — | — | 2 nH, 200 nF |
| Average load | 4.98 A | — | — | 24.9/50 × 10 A |
| Cable DC drop at 5 A | 0.25 V | — | — | 50 mΩ |
| Steady average bus | 47.75 V | 47.75393 V (250–300 µs) | 0.004 V | Source/cap average |
| Bus overall min | — | 47.477447 V at 270.135 µs | — | Pulse droop |
| Bus overall max | — | 48.1297242 V at 45.135 µs | — | Turn-off overshoot |
| Bus overall p-p | — | 0.6522772 V | — | Whole 300 µs |
| Bus p-p, 250–300 µs | — | 0.5520988 V | — | Late periodic window |
| Bulk b2 p-p, 250–300 µs | — | 0.0896127 V | — | Smooth bulk node |
| Bus at 20.2 µs after edge | — | 47.7088365 V | — | Fast notch |
| Bulk b2 at 20.2 µs | — | 47.9996399 V | — | Bulk lags edge |
| Energy at 48 V, 1 mF / 1.2 mF | 1.152 / 1.382 J | — | — | $\frac12CV^2$ |
| Hold-up 48→36 V, 10 A | 1.44 ms | — | — | Constant current |
| Hold-up 48→36 V, 480 W | 1.26 ms | — | — | Constant power |
| Inrush, 50 mΩ, no precharge | 960 A | — | — | $48/0.05$ |
| Precharge 47 Ω initial current | 1.02 A | — | — | $48/47$ |
| Precharge 47 Ω time constant | 47 ms | — | — | $RC$ |
| Precharge 95% time | 141 ms | — | — | $3\tau$ |
| Capacitor ripple RMS, 10 A, D=0.5 | 5 A | — | — | $I\sqrt{D(1-D)}$ |
| Bulk ESR loss at 5 A RMS | 0.5 W | — | — | $I^2R$ |
| Ceramic ESR loss at 5 A RMS | 0.125 W | — | — | $I^2R$ |
| Shunt gain | 0.05 V/A | 0.05 V/A | 0% | 1 mΩ × 50 |
| Shunt output at 60 A | 3.0 V | 3.0 V (amp max) | 0% | $60\times0.05$ |
| Threshold current at 1.5 V | 30 A | — | — | $1.5/0.05$ |
| Amp 1.5 V crossing | 15.0 µs | 15.0 µs | — | 0.3 V/µs ramp |
| Filter 1.5 V crossing | 15.9975 µs | 15.9975 µs | — | RC ramp response |
| Comparator high sample | — | 16.00244 µs | — | 10 ns grid |
| Latch 1 V crossing | 16.09744 µs | 16.09744 µs | — | 10 V/µs charge |
| Gate off sample | 16.10244 µs | 16.10244 µs | — | Threshold + grid |
| Trip delay from 30 A crossing | 1.10244 µs | 1.10244 µs | — | Filter + latch + grid |
| Latch full-scale time | 330 ns | ~0.23–0.33 µs | — | 3.3 V at 10 V/µs |
| Latch leak τ | 0.1 s | — | — | 1 GΩ × 100 pF |
| Latch at 50 µs | ~3.31 V | 3.31137934 V | — | Holds trip |
| Filter comparator fall | — | 41.84045 µs | — | Fault decays 40–42 µs |
| Gate stays off after clear | yes | gate = 0 V at 50 µs | — | Latched fault |
| Amplifier/filter max | 3.0 V | 3.0 V | 0% | 60 A fault |
| Latch max | 3.3 V (ideal) | 3.31249443 V | ~0.4% | 10 ns grid overshoot |
| Gate high | 10 V | 10.0 V | 0% | Bench ideal gate |

The DC-link bench confirms the capacitor-sharing picture: the bulk node moves smoothly and tracks the average source/load balance, while the bus node has fast ESR/ESL notches at the switching edges and an overshoot at load turn-off. The trip bench confirms the calibration and timing: 1 mΩ + 50× gives 0.05 V/A, 1.5 V is 30 A, a 1 µs RC filter adds about 1 µs to the ramp trip, a 100 pF/1 mA latch adds 100 ns to the gate-disable threshold, and the latch holds the gate off after the fault clears.

---

## 7. Numericals to solve

1. **DC-link droop.** A 1.2 mF bank supplies a 10 A pulse for 25 µs. What is the ideal charge droop? What if only the 1 mF bulk capacitor supplies it? Why is the actual bulk-node ripple smaller when the source/cable is connected?
2. **ESR and ESL.** A 10 A pulse has a 100 ns edge. The bulk branch has 20 mΩ and 10 nH; the ceramic branch has 5 mΩ and 2 nH. What are the ESR steps and ESL spikes? Which branch dominates the fast edge?
3. **Self-resonance.** Find the self-resonant frequency of a 1 mF capacitor with 10 nH ESL, and of a 200 nF capacitor with 2 nH ESL. What does each capacitor look like above its SRF?
4. **Hold-up.** A 1.2 mF bank starts at 48 V and must hold up a 10 A constant-current load to 36 V. How long? Repeat for a constant 480 W load. Why do the answers differ?
5. **Precharge.** A 1 mF capacitor is charged to 48 V through 50 mΩ of cable with no precharge. What is the initial current? With a 47 Ω precharge resistor, what are the initial current, time constant, and approximate 95% time? How much energy must the resistor absorb?
6. **Shunt and amplifier.** A 1 mΩ shunt feeds a 50× amplifier. What is the output at 10 A, 30 A, and 60 A? What threshold voltage trips at 30 A? What is the shunt power at each current?
7. **RC filter.** A 0.30 V/µs ramp drives a 1 kΩ/1 nF RC filter. What is the filter output at 5 µs after the ramp starts, and when does it reach 1.5 V? What is the delay for a 60 A step instead of a ramp?
8. **Latch.** A 1 mA source charges 100 pF. What is the slew rate? How long to reach 1 V and 3.3 V? With a 1 GΩ leak, what is the decay time constant and how much does the latch decay in 50 µs?
9. **Losses.** A 1 mΩ shunt carries 10 A rms, 30 A, and 60 A. What is its dissipation in each case? If the bulk ESR is 20 mΩ and carries 5 A rms, what is its loss? Compare with the ceramic ESR loss at 5 A rms with 5 mΩ.
10. **System design.** A 48 V, 10 A drive has 50 mΩ of input cable and a 1 mF bulk capacitor. Estimate the average bus drop, the power lost in the cable at full average load, and the precharge requirement. List five fault-injection tests that must pass before the drive is released, and explain why the hardware trip latch must work even if the MCU resets.

**Selected checks:**

- (1) Combined: $10(25\ \mu\text{s})/1.2\ \text{mF}=0.2083$ V (using 24.9 µs gives 0.2075 V); bulk-only: 0.25 V. With the source connected, the 50 mΩ cable supplies part of the pulse current and the average voltage droops toward 47.75 V, so the capacitor's charge ripple is reduced; the measured bulk-node p-p is about 0.0896 V in the late window.
- (2) Bulk ESR 0.2 V, ceramic ESR 0.05 V; bulk ESL $10\ \text{nH}\times100\ \text{A/µs}=1.0$ V, ceramic ESL $2\ \text{nH}\times100\ \text{A/µs}=0.20$ V. The ceramic branch dominates the fast edge because its ESL is five times lower; the actual parallel split also depends on the layout and source impedance.
- (3) 1 mF/10 nH: $1/(2\pi\sqrt{10^{-8}\times10^{-3}})=50.3$ kHz. 200 nF/2 nH: $1/(2\pi\sqrt{2\times10^{-9}\times200\times10^{-9}})=7.96$ MHz. Above SRF, each branch is inductive; the capacitor's impedance rises with frequency and the board/plane capacitance or a smaller ceramic takes over.
- (4) Constant current: $t=C\Delta V/I=1.2\times10^{-3}(12)/10=1.44$ ms. Constant power: $t=0.5C(V_1^2-V_2^2)/P=0.5(1.2\times10^{-3})(2304-1296)/480=1.26$ ms. A constant-power load draws more current as the bus falls, so it discharges faster.
- (5) Inrush $48/0.05=960$ A. With 47 Ω: $I_0=48/47=1.02$ A; $\tau\approx47\ \text{ms}$; 95% in about $3\tau=141$ ms. Resistor energy is about the capacitor energy, $\tfrac12(1\ \text{mF})(48^2)=1.15$ J, plus margin for repeated attempts and cable/ESR losses; use a pulse-energy-rated resistor and bypass it after precharge.
- (6) Output: 0.5 V, 1.5 V, 3.0 V; threshold 1.5 V = 30 A. Shunt power: 0.1 W at 10 A, 0.9 W at 30 A, 3.6 W at 60 A. The 60 A case is a pulse in the bench; check the shunt's pulse-energy and continuous ratings for the real fault duration.
- (7) For the ramp: at 5 µs after ramp start, $v=0.30[5-1+e^{-5}]=1.202$ V. Solving for 1.5 V gives 5.9975 µs after ramp start, i.e. 15.9975 µs in the bench timeline. For a 3.0 V step, $t=\tau\ln(3/(3-1.5))=1\ \mu\text{s}\ln2=0.693\ \mu\text{s}$.
- (8) $dV/dt=1\ \text{mA}/100\ \text{pF}=10$ V/µs. 1 V takes 0.1 µs (100 ns); 3.3 V takes 0.33 µs. Leak $\tau=1\ \text{GΩ}\times100\ \text{pF}=0.1$ s; over 50 µs the decay is $1-e^{-50\mu/0.1}\approx0.0005$, about 0.05%, or about 1.7 mV from 3.3 V.
- (9) Shunt: $I^2R$: 10 A → 0.1 W; 30 A → 0.9 W; 60 A → 3.6 W. Bulk ESR: $5^2(0.02)=0.5$ W. Ceramic ESR: $5^2(0.005)=0.125$ W. The actual ripple current division between branches depends on frequency and layout; these are upper/equal-current estimates, not a guarantee that each branch carries 5 A rms.
- (10) Average load 4.98 A; cable drop $4.98(0.05)\approx0.249$ V; cable loss $I^2R\approx4.98^2(0.05)\approx1.24$ W at 5 A average (higher during pulses); the capacitor must be precharged (e.g., 47 Ω, 1.02 A initial, ~141 ms to 95%, ~1.15 J in the resistor) before the main contactor closes. Five tests: overcurrent ramp/hard fault, bus UV/OV/regen, encoder/phase loss, MCU reset/watchdog during PWM, communication loss, plus precharge/contactor failure and ESD/EFT/surge. The hardware latch must disable the gate independently of the MCU because a hung/reset MCU cannot be trusted to respond in time; the gate driver pull-down/Miller clamp and hardware latch are the last line of defense against shoot-through, overcurrent, and uncontrolled restart.

---

## Errata and traps

- **The DC-link bench is not a three-phase inverter.** It models an equivalent 10 A rectangular PWM load with linear RLC parasitics, not phase currents, MOSFET switching, diode reverse recovery, or capacitor DC-bias/aging effects. Use it for the ripple/ESR/ESL and average-bus physics, then measure the real board.
- **The bus peak is at load turn-off, not at load application.** The 48.1297 V maximum near 45.135 µs is an inductive/ESR overshoot when the 10 A load drops to zero; the minimum near 270.135 µs is the pulse droop. Do not quote only the late-window p-p (0.552 V) as the overall worst case; the overall p-p is 0.652 V.
- **Bulk ripple and bus ripple are different nodes.** `v(b2)` is the bulk capacitor node after its 10 nH/20 mΩ branch; `v(bus)` includes the ceramic/ESL path and switching-edge notches. The bulk p-p (0.0896 V in the late window) is not the bus p-p (0.552 V); use the right node for capacitor ripple vs connector/bus transient.
- **The 47 Ω precharge resistor is an example, not a universal value.** Check the resistor's pulse-energy rating, voltage, temperature, and failure mode; the precharge time must match the contactor/firmware sequence, and the precharge path must be bypassed in run. A 0.25 W resistor will fail even though the average run power is zero.
- **Do not use an AC-rated fuse or contactor without checking DC ratings.** A 48 V DC battery/regenerative bus can sustain an arc; the fuse's DC voltage/interrupt rating and the contactor's DC load/interruption rating matter. Check reverse polarity, TVS clamp, and connector current/temperature ratings too.
- **The 1 mΩ shunt is not lossless or ideal.** It has TCR, tolerance, thermal EMF, inductance, and pulse-energy limits. Kelvin-route the sense traces, use a four-terminal part or proper Kelvin footprint, and check amplifier offset/common-mode range. A 1 mV offset becomes a 1 A error at 0.05 V/A.
- **The amplifier/comparator/filter delay is real.** The RC filter adds about 1 µs to the bench ramp; a hard short can be faster and may not behave like the PWL ramp. Desat handles the fast hard-short path; do not rely on the filtered shunt comparator as the only short-circuit protection. Conversely, do not remove the filter and let switching noise false-trip the comparator—coordinate blanking/filtering and desat.
- **The comparator and latch in the bench are behavioral.** `Bcmp` is an ideal 3.3 V switch, `Blatch` is a charging current source into a capacitor, and `Bgate` is an ideal gate. Real comparator propagation delay/hysteresis, SR latch metastability/reset, gate-driver turn-off delay, soft turn-off, and desat blanking must be specified and tested. The bench's latch holds because a 100 pF capacitor leaks through 1 GΩ; production hardware needs a proper latch with a defined reset path.
- **The latch max is 3.3125 V, slightly above 3.3 V.** That is the 10 ns sample grid overshooting the behavioral cutoff at 3.3 V; it is not a 3.3125 V regulator. Use the timing/latch-hold values, not the overshoot, as the design checkpoint.
- **The gate stays off after the fault clears.** The comparator falls at the 41.845 µs sample, but the latch holds 3.3114 V at 50 µs and the gate remains 0 V. Do not clear the latch automatically in firmware the moment current drops; verify the fault source is gone, the bus is safe, and require a deliberate clear/restart. Test a stuck latch and a stuck-high comparator.
- **Do not rely on a single protection layer.** The shunt comparator, desat, gate-driver UVLO, hardware latch, gate pull-down/Miller clamp, fuse/contactor, and firmware supervisor overlap on purpose. Firmware cannot replace the hardware trip path; the hardware trip must work with the MCU hung or resetting.
- **48 V is not automatically "safe" or "isolated."** The capacitor bank stores joules, the motor stores kinetic energy and regenerates, and the product/field wiring may impose safety isolation, creepage/clearance, touch-current, and EMC requirements. Use certified isolators/drivers, maintain the barrier, follow the applicable standard, and do not defeat PE or the isolation barrier for probing.
- **Do not probe the power stage with a ground-referenced scope on a floating/isolated node.** Use differential probes or an isolated scope with the proper voltage rating; a scope ground clip can bridge the isolation barrier or short a switch node and destroy the board.
- **The gate-drive/thermal numbers are examples.** Gate charge, switching loss, dead time, bootstrap refresh, and thermal resistance must come from the selected MOSFET, driver, and heatsink. A 50 nC/10 V/20 kHz gate power of 10 mW per switch ignores driver quiescent, isolated-supply loss, and gate-resistor loss; the switching-loss estimate is a rough linear approximation, not a datasheet curve.
- **The DC-link capacitor needs voltage/ripple/thermal margin.** A 63 V capacitor at a 60 V regen limit has little margin; check TVS/brake coordination, DC-bias derating, ESR heating, and lifetime. Do not size the capacitor by capacitance alone, and do not assume two parallel capacitors are an ideal single capacitor without checking the anti-resonance/layout.
- **The motor-cable shield is not the signal ground.** Bond the shield 360° to chassis at the enclosure entry (and at the far end where required), keep shield current off the control ground, and use a short wide bond rather than a long pigtail (Lesson 33). A 50 nH pigtail at 100 MHz and 1 A CM current drops 31.4 V.
- **Common-mode current across the isolation barrier is a layout/EMC issue.** Barrier capacitance, motor-cable capacitance, and high $dv/dt$ drive common-mode current; a 3 pF barrier at 20 kV/µs gives 60 mA. Use adequate CMTI parts, a short chassis return, safety-rated Y capacitors only where permitted, and keep the barrier free of copper. Do not fix a ground problem by adding an unrated capacitor.
- **A precharge/bypass failure can be more dangerous than no precharge.** If the precharge resistor/relay fails open, the bus may not reach the threshold; if the main contactor closes prematurely, the inrush can weld contacts or blow the fuse. Monitor bus voltage and contactor feedback, set timeouts, and verify the failure sequence.
- **Braking energy has to go somewhere.** A brake chopper/resistor must be rated for average power and pulse energy; a resistor that survives one stop can overheat after repeated stops. If braking is omitted or fails, the bus overvoltage trip must protect the capacitor/MOSFETs before they are damaged. Never test by disabling the overvoltage protection.
- **The fault-injection matrix is not optional.** A drive that runs a motor but has never been tested with MCU reset during PWM, comms loss, encoder loss, stuck latch, bus overvoltage, or overcurrent has not been validated. Record the hardware response and firmware state, not just "it still works."

---

**Next:** This concludes Lessons 27–34 and the Path B course map. Go back to Lesson 20's integration checklist and the bring-up/fault-injection matrix in this capstone, build or review one real board against the full lesson set, and replace every behavioral bench block with a specified component before release. The reference notes in `EMBEDDED_REFERENCE_21-33.md` remain useful quick summaries; the full lessons are the design record.
