# Embedded Lesson 25 — Stepper Drives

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


**Reference:** A4988 and TMC2209 datasheets and module schematics; stepper-motor datasheets (rated phase current, holding torque, step angle, phase resistance and inductance, pull-out curve); application notes on current chopping, slow/fast/mixed decay, microstepping, and resonance; the board's motor supply, sense-resistor, and thermal design.

**Why this lesson:** a stepper driver looks like a digital step/direction block, but behind the STEP pin is a pair of current-controlled H-bridges. The driver compares the winding current against a setpoint, chops the supply, and chooses where the stored inductive energy goes during the off-time. Firmware chooses the microstep resolution, current setting, decay mode, and step timing; hardware chooses the sense resistor, bus voltage, and thermal path. A wrong $V_{ref}$ can set twice the intended current; a fast step-rate command with the wrong decay mode loses steps; a holding current left at 100% cooks the motor. The driver is a current controller with a step interface, and the firmware must understand both halves.

---

## 1. Concept

### 1.1 The two-phase stepper and its two H-bridges

A bipolar hybrid stepper has two independent windings, often called A and B. Each winding needs a full H-bridge so current can be driven in either direction:

```text
        VM                         VM
         │                          │
    ┌────┴────┐                ┌────┴────┐
    │  H-bridge│  ── A+ ────┐  │  H-bridge│ ── B+ ────┐
    │  phase A │  ── A− ────┤  │  phase B │ ── B− ────┤
    └────┬────┘            │  └────┬────┘            │
        GND          winding A     GND          winding B
                         │                            │
                         └──── common rotor flux ─────┘
```

A common 1.8° motor has 200 full steps per revolution. Energizing the phases in sequence in full-step mode moves the rotor one step angle per command. Microstepping does not make the motor mechanically finer; it drives the two phase currents as quadrature sinusoids so the rotor settles at intermediate flux angles:

$$i_A(\theta)=I_{pk}\cos\theta,\qquad i_B(\theta)=I_{pk}\sin\theta.$$

At 1/16 microstep the electrical angle is advanced in 16 small increments per full step. The current vector magnitude is ideally constant; in practice winding resistance, back-EMF, chopper ripple, and decay-mode limitations distort it. The holding torque is approximately proportional to the current-vector magnitude until the magnetic circuit saturates. Microstep resolution improves smoothness and positioning granularity, but it is not the same as accuracy: step error, detent torque, friction, load compliance, and current distortion still set the true position error.

### 1.2 What the chopper does

A stepper driver does not apply a fixed PWM duty to the winding. It closes a current loop around the winding:

1. Turn on the diagonal switches that apply $+V_M$ to the winding.
2. Current rises through $L$ and $R$; measure it with a low-side sense resistor $R_{sense}$.
3. When the sense voltage reaches the DAC/current reference, turn off the drive and choose a decay path.
4. After a fixed off-time or a PWM period, turn on again.

The sense resistor and comparator set the peak/trip current. On the **A4988**, the datasheet current-limit formula is

$$I_{trip}=\frac{V_{ref}}{8R_{sense}}.$$

With $R_{sense}=0.1\,\Omega$ and $V_{ref}=1.0$ V, $I_{trip}=1.25$ A. With $0.05\,\Omega$ sense resistors the same $V_{ref}$ gives 2.5 A, which is above the A4988's 2 A peak rating. Modules from different sources use different sense resistors; read the schematic or measure the resistor before setting $V_{ref}$. The TMC2209 uses a UART/current-scale configuration and its own sense-resistor relationship; use the TMC2209 datasheet rather than copying the A4988 formula.

The current target is a **peak** value for the chopper. A motor rated 1.8 A RMS per phase requires $1.8\sqrt{2}=2.55$ A peak for a sinusoidal microstep waveform. That exceeds the A4988's 2 A peak rating (and the DRV8825's 2.5 A peak), though it is within the TMC2209's 2.8 A peak rating; check the module's thermal limits and sense-resistor configuration. Otherwise run at reduced current/torque or choose a larger driver. Always check whether the motor datasheet and driver datasheet quote RMS or peak current.

### 1.3 Reference parts and datasheet contract

| Part | Supply | Peak current | Microstep | Interface / features |
|---|---:|---:|---:|---|
| **A4988** | 8–35 V | 2 A peak (1 A continuous without heatsink) | 1/16 | STEP/DIR, EN, MS1/MS2/MS3, $V_{ref}$, $I_{trip}=V_{ref}/(8R_{sense})$ |
| **TMC2209** | 4.75–29 V | 2 A RMS / 2.8 A peak | 1/256 | STEP/DIR or UART, StealthChop, SpreadCycle, StallGuard4, coolStep |
| **DRV8825** | 8.2–45 V | 2.5 A peak | 1/32 | STEP/DIR, adjustable current, legacy alternative |

The A4988 is cheap, widely cloned, and a useful teaching part, but it is legacy and has no UART, no stall detection, and no diagnostics beyond what the board adds. The TMC2209 is the modern default when firmware can configure it over UART. Its StealthChop mode is quiet at low speed, while SpreadCycle gives more torque and better high-speed current tracking; the mode choice is firmware-visible.

Firmware-visible timing and state rules:

- **STEP pulse width:** the A4988 requires roughly 1 µs minimum; check the exact datasheet value and respect it in the timer.
- **DIR setup/hold:** direction must be stable before the STEP edge (about 200 ns on the A4988). Change DIR only when STEP is idle.
- **Microstep pins:** MS1/MS2/MS3 select resolution; changing resolution changes the position scale. Do not change it while the axis is moving.
- **Enable:** the A4988 EN is active-low; disabling the outputs removes holding torque and lets the mechanism back-drive.
- **Sleep/reset:** separate pins on the A4988; a reset does not preserve the current position.
- **Current setting:** $V_{ref}$ is an analog voltage on the A4988, not a software register; on the TMC2209 it may be set by UART or by the analog reference depending on the board.

### 1.4 Decay modes and where the current goes

After the chopper turns off the drive, the winding current cannot stop instantly. The bridge chooses a recirculation path:

**Slow decay.** Both low-side switches (or the equivalent synchronous rectifiers) are on, shorting the winding to ground through the low-side FETs and sense resistor. The winding voltage is approximately

$$v_L\approx-(R_{winding}+2R_{DS(on)}+R_{sense})i.$$

The current decays with a time constant of roughly $L/(R+2R_{DS(on)})$, and the energy is dissipated in the winding and switches. Slow decay has low ripple and low switching noise, but the current cannot fall quickly. When the microstep reference drops rapidly at high speed, the actual current lags the reference and the waveform distorts.

**Fast decay.** The bridge reverses the winding voltage, returning current to the supply through the body diodes or high-side path. The winding sees roughly $-(V_M+2V_f)$ plus its resistive drop, so the current falls quickly. Fast decay tracks rapid current reductions better and can return energy to the bus, but it produces larger ripple, more noise, and can pump the supply.

**Mixed decay.** The first part of the off-time uses fast decay, then the rest uses slow decay. This balances ripple against current-tracking ability and is common at high step rates. The TMC2209's SpreadCycle is a related current-control scheme; StealthChop is a voltage-mode quieter drive at low speed with less high-speed torque.

The bench in this lesson uses slow decay: S2 and S4 are on during the off-time, so the winding current circulates in the low-side loop and decays only through the winding and switch resistance.

### 1.5 Chopper ripple and switching frequency

During the on-time the winding sees approximately $V_M-RI$; during slow-decay off-time it sees approximately $-RI$ (plus the small switch/sense drops). For a buck-like chopper operating at duty $D$ with continuous current,

$$\Delta I_{pp}\approx\frac{V_M D(1-D)}{L f_{chop}}.$$

With $V_M=24$ V, $L=2$ mH, $f_{chop}=30$ kHz, and $D\approx0.095$:

$$\Delta I_{pp}\approx\frac{24(0.095)(0.905)}{2\times10^{-3}\times30\times10^{3}}
=0.0344\ \text{A}=34.4\ \text{mA}.$$

The rough bound often quoted in reference notes, $\Delta I\approx V_M/(L f_{chop})$, gives 0.4 A. It assumes the full bus voltage is applied for the whole period and ignores $D(1-D)$; at the low duty needed to hold 1.5 A in a 1.5 Ω winding it overestimates the ripple by about 12×. Use the actual applied voltage and duty, or measure the current waveform. At higher speed, back-EMF raises the required duty, so the ripple at the same chopper frequency increases.

### 1.6 Step rate, microstep resolution, and resonance

For a motor with 200 full steps/revolution and a microstep factor $M$:

$$N_{micro}=200M,\qquad \theta_{micro}=\frac{360^\circ}{200M}.$$

At 1/16 microstep, $N_{micro}=3200$ and $\theta_{micro}=0.1125^\circ$; at 1/32, 6400 and $0.05625^\circ$; at 1/256, 51,200 and $0.00703^\circ$.

The STEP frequency is

$$f_{step}=N_{micro}\frac{n}{60}.$$

At 300 rpm and 3200 microsteps/rev, $f_{step}=5(3200)=16$ kHz. That is a real timer load: a 16 kHz interrupt on a small MCU can consume measurable CPU and introduce jitter. Use a hardware timer with DMA or a dedicated step generator, and check the timer's minimum pulse width. At 1/256 and 300 rpm the step rate is 256 kHz, which may exceed the driver's input rate and the MCU's timer resolution.

A stepper is a resonant spring-mass system. At certain full-step and half-step rates the rotor can oscillate and lose steps; microstepping, current, acceleration profile, and mechanical damping move or reduce the resonance. Always test the complete speed range with the real load. A stepper has no position feedback, so a missed step is invisible unless an encoder or the TMC2209's StallGuard is added. Home the mechanism at startup and do not assume the commanded position equals the mechanical position after a stall.

### 1.7 Firmware-visible behavior and protection

- **Current limit is a current target, not a torque guarantee.** At high speed the winding inductance and back-EMF prevent the current from reaching the target before the next microstep; torque falls and the motor can stall even though the current setting is correct.
- **Microstep resolution is not accuracy.** A 1/256 driver does not make a 1.8° motor accurate to 0.007°. Step accuracy, current distortion, and mechanical load dominate.
- **Hold current reduction:** at standstill, 30–70% of run current is often enough to hold the load. Copper loss scales with $I^2$, so half current cuts winding heating to about one quarter; verify the holding torque at the real load.
- **Stall detection:** TMC2209 StallGuard4 gives a load estimate; the threshold depends on speed, current, and motor. It is not a limit switch and must be calibrated on the mechanism.
- **Hot-plug hazard:** never disconnect a stepper phase while current is flowing. The winding inductance produces a large voltage spike that can destroy the driver's outputs.
- **Bulk capacitor:** the chopper draws pulsing current from the motor supply. Place bulk capacitance at the driver's VM/GND pins; a long supply lead lets the bus ring and can trip the driver.
- **Enable/sleep state:** disabling the driver removes holding torque. A vertical axis may fall; use a brake or keep the driver enabled/holding.
- **Thermal:** the driver's current limit protects the motor and bridge from overcurrent only up to a point; it does not guarantee thermal survival. Compute motor and driver dissipation and measure temperature at rated current.

---

## 2. Hand derivation

### 2.1 Winding current rise

A locked-rotor winding is an RL step. With $V_M=24$ V, $L=2$ mH, $R=1.5\,\Omega$:

$$\tau=\frac{L}{R}=\frac{2\times10^{-3}}{1.5}=1.333\ \text{ms},\qquad I_\infty=\frac{V_M}{R}=\frac{24}{1.5}=16\ \text{A}.$$

The current is

$$i(t)=I_\infty\left(1-e^{-t/\tau}\right)=16\left(1-e^{-t/1.333\text{ ms}}\right).$$

At $t=100\,\mu$s: $i=16(1-e^{-0.075})=1.157$ A. At $t=1$ ms: $i=16(1-e^{-0.75})=8.44$ A. The bench gives 1.157 A at 100 µs and 8.405 A at 1 ms, matching the RL model within the switch drop and numerical step.

The time to reach 1.5 A is

$$t=-\tau\ln\left(1-\frac{1.5}{16}\right)
=-1.333\times10^{-3}\ln(0.90625)
=131.25\ \mu\text{s}.$$

The sampled bench crossing is about 131–132 µs (interpolated 131.34 µs), confirming the calculation; the small delay relative to 131.25 µs is the switch/sense resistance.

### 2.2 Chopper current, duty, and ripple

To hold 1.5 A in a 1.5 Ω winding, the average winding voltage is about $1.5(1.5)=2.25$ V plus the switch and sense drops (roughly 0.06 V in the bench). The required duty is therefore

$$D\approx\frac{RI+V_{sw}}{V_M}=\frac{2.25+0.06}{24}=0.096.$$

The bench uses an on-time of 3.17 µs in a 33.333 µs period: $D=3.17/33.333=0.0951$. The average current from the time-weighted data is 1.496 A, with minimum 1.479 A and maximum 1.514 A: 35.1 mA peak-to-peak. The volt-second ripple estimate is

$$\Delta I_{pp}=\frac{24(0.0951)(0.9049)}{2\times10^{-3}\times30\times10^{3}}=34.4\ \text{mA},$$

within 2% of the bench ripple. The small difference is the switch/diode drop and the finite edge time.

During the 30 µs slow-decay off-time, the current falls at approximately

$$\frac{di}{dt}=-\frac{(R+2R_{DS(on)})i}{L}
\approx-\frac{1.54(1.5)}{2\times10^{-3}}=-1155\ \text{A/s},
$$

so 30 µs removes about 34.7 mA. The on-time restores it, and the loop settles around the 1.5 A reference. The slow-decay time constant is $L/1.54=1.30$ ms; the chopper is much faster than that, so the ripple is set by the switching period, not the full RL time constant.

### 2.3 A4988 current setting and motor RMS/peak

For an A4988 with $R_{sense}=0.1\,\Omega$:

$$V_{ref}=8R_{sense}I_{trip}=8(0.1)(1.5)=1.2\ \text{V}$$

for 1.5 A peak. With $V_{ref}=1.0$ V the trip current is $1.0/(8\times0.1)=1.25$ A. With $0.05\,\Omega$ sense resistors and $V_{ref}=1.0$ V, the trip is 2.5 A—over the driver's 2 A peak rating. A 1.8 A RMS motor needs $1.8\sqrt{2}=2.55$ A peak, so even a correctly set 2 A-peak A4988 cannot deliver the motor's full rated sinusoidal current; run it at reduced current or use a larger driver.

### 2.4 Microstep angle and step rate

A 1.8° stepper has 200 full steps/rev.

- 1/16 microstep: $200(16)=3200$ microsteps/rev; $360/3200=0.1125^\circ$/microstep.
- 1/32: 6400 microsteps/rev; $0.05625^\circ$.
- 1/256: 51,200 microsteps/rev; $0.00703^\circ$.

At 3200 microsteps/rev:

- 10 kHz STEP rate gives $10{,}000/3200=3.125$ rev/s $=187.5$ rpm.
- 300 rpm gives $5\times3200=16$ kHz STEP rate.

At 300 rpm, a 1.8° two-phase motor has 50 electrical cycles/rev, so the phase-current electrical frequency is $5\times50=250$ Hz. The phase inductance at 250 Hz has reactance $2\pi(250)(2\text{ mH})=3.14\,\Omega$, comparable to the 1.5 Ω winding resistance; the driver must supply both the resistive and reactive voltage, and the back-EMF reduces the current headroom. This is why high-speed torque falls and why fast/mixed decay matters at speed.

### 2.5 Important widths and pulse timing

The STEP pulse must meet the driver's minimum high and low widths (A4988 about 1 µs high and 1 µs low), and DIR must be stable around the STEP edge (A4988 about 200 ns setup/hold). A 16 kHz step train has a 62.5 µs period, so these widths are comfortable, but a 256 kHz train has only 3.9 µs per step—still possible with a hardware timer, but the GPIO edge rates, level shifting, and driver input filter become relevant. At high microstep rates the firmware should also account for the driver's internal STEP input filtering and the delay from STEP to current change.

### 2.6 Motor and driver heating

For a two-phase motor driven with sinusoidal currents of RMS value $I_{rms}$ per phase and winding resistance $R$ per phase, the approximate copper loss is

$$P_{motor}\approx2I_{rms}^2R.$$

At $I_{rms}=1.5$ A and $R=1.5\,\Omega$ per phase, $P=2(1.5)^2(1.5)=6.75$ W. At 50% hold current the copper loss falls to $2(0.75)^2(1.5)=1.69$ W, one quarter. The holding torque also falls roughly with current, so find the minimum current that holds the load with margin. The driver's own conduction loss is $I^2R_{DS(on)}$ times the number of conducting FETs; the sense resistor adds $I_{rms}^2R_{sense}$ per phase. Include all of these in the thermal budget; the motor's rated current is usually specified at a particular mounting and ambient condition.

---

## 3. Worked numerical example

**Example 25.1 — 24 V, 1.8° stepper with a 2 mH / 1.5 Ω winding, target 1.5 A peak, 1/16 microstep, 30 kHz chopper.** The driver uses slow decay, a 24 V motor supply, and a 0.1 Ω sense resistor on an A4988-compatible stage.

1. **Current rise:** $\tau=2\text{ mH}/1.5=1.333$ ms, $I_\infty=24/1.5=16$ A. The current reaches 1.5 A at about 131 µs and is 8.4 A at 1 ms; it does not reach 16 A in 1 ms. The bench gives 8.405 A at 1 ms and 1.51 A at 132 µs (the 1.5 A crossing is interpolated at 131.34 µs).
2. **Chopper setpoint and ripple:** the locked-rotor average voltage is 2.25 V plus drops, so $D\approx0.096$; the bench uses 3.17 µs/33.333 µs $=0.0951$. The ripple estimate is 34.4 mA pp; the bench gives 35.1 mA pp around a 1.496 A mean. The current stays within about ±1.2% of the target.
3. **Current setting:** for 1.5 A peak with $R_{sense}=0.1\,\Omega$, $V_{ref}=8(0.1)(1.5)=1.2$ V. Setting $V_{ref}=1.0$ V would give 1.25 A; a 0.05 Ω module at 1.0 V would give 2.5 A, over the driver rating.
4. **Motion resolution and rate:** 1.8° with 1/16 microstep gives 3200 microsteps/rev and 0.1125°/microstep. At 300 rpm the STEP rate is 16 kHz; at 187.5 rpm it is 10 kHz. The electrical phase frequency at 300 rpm is 250 Hz, so the inductive voltage drop is already several volts.
5. **Current definition:** if the motor is rated 1.8 A RMS, its sinusoidal peak is 2.55 A. The A4988's 2 A peak cannot supply that; a TMC2209 rated 2.8 A peak can, subject to its thermal limits. Otherwise run at reduced current or select a higher-current driver. If 1.5 A is the peak setting, the RMS current is $1.5/\sqrt{2}=1.06$ A.
6. **Holding heat:** at 1.5 A RMS per phase in a 1.5 Ω winding, motor copper loss is 6.75 W; reducing hold current to 50% cuts it to 1.69 W. Verify the load still holds before using reduced current.
7. **Decay at speed:** slow decay can recirculate current only through the low-side path, so the current cannot fall faster than $L/(R+2R_{DS(on)})$. At high microstep rates the reference current can change faster than that; use mixed or fast decay, or reduce speed/current. The bench deliberately uses a fixed DC current target, not a moving microstep reference.

---

## 4. Circuit

### 4.1 Winding current rise bench

**Netlist (`../embedded_sim/lesson25_current_rise.cir`):**

```ngspice
* Lesson 25: stepper winding current rise, 24 V, 2 mH, 1.5 ohm
Vbus bus 0 DC 24
S1 bus a gate 0 SW
Vsense a a1 0
Lw a1 b 2m
Rw b 0 1.5
Vgate gate 0 PULSE(0 10 0 10n 10n 2m 4m)
.model SW SW(Ron=20m Roff=1Meg Vt=2.5 Vh=0)
.control
tran 1u 1m
setplot tran1
wrdata lesson25_current_rise.txt v(a) i(Vsense)
.endc
.end
```

![Schematic — Lesson 25: stepper winding current rise, 24 V, 2 mH, 1.5 ohm](../figures/lesson-25-stepper-winding-current-rise-24-v-2-mh-1-5-ohm.png)

![Waveform — Lesson 25: stepper winding current rise, 24 V, 2 mH, 1.5 ohm](../graphs/lesson25_current_rise.png)

The switch applies 24 V to the series 2 mH + 1.5 Ω winding for the whole 1 ms run; the 20 mΩ switch resistance adds a small drop. The 0 V source `Vsense` measures winding current without affecting the loop. `wrdata` with two vectors writes `time, v(a), time, i(Vsense)`, so in numpy `d[:,1]` is `v(a)` and `d[:,3]` is the winding current. The gate pulse width of 2 ms is longer than the run, so the switch stays on; the pulse is only there to define a clean switching instant and a model that can be reused at longer times.

### 4.2 Slow-decay chopper bench

**Netlist (`../embedded_sim/lesson25_chopper.cir`):**

```ngspice
* Lesson 25: stepper phase chopper, 24 V, 2 mH / 1.5 ohm, 30 kHz, slow decay
* D = 0.095, 200 ns dead time; S1/S2 complementary, S4 always on
Vbus bus 0 DC 24
Cbus bus 0 100u
Vsense a ma 0
Lm ma m1 2m
Rm m1 b 1.5
S1 bus a g1 0 SW
S2 a 0 g2 0 SW
S3 bus b g3 0 SW
S4 b 0 g4 0 SW
D1 a bus DF
D2 0 a DF
D3 b bus DF
D4 0 b DF
Vg1 g1 0 PULSE(0 10 0 50n 50n 3.17u 33.333u)
Vg2 g2 0 PULSE(0 10 3.37u 50n 50n 29.96u 33.333u)
Vg3 g3 0 DC 0
Vg4 g4 0 DC 10
.model SW SW(Ron=20m Roff=1Meg Vt=2.5 Vh=0)
.model DF D(Is=1e-9 N=0.5 Rs=10m)
.control
tran 100n 8m 7.8m 100n
setplot tran1
wrdata lesson25_chopper.txt v(a) v(b) i(Vsense)
.endc
.end
```

![Schematic — Lesson 25: stepper phase chopper, 24 V, 2 mH / 1.5 ohm, 30 kHz, slow decay](../figures/lesson-25-stepper-phase-chopper-24-v-2-mh-1-5-ohm-30-khz-slo.png)

![Waveform — Lesson 25: stepper phase chopper, 24 V, 2 mH / 1.5 ohm, 30 kHz, slow decay](../graphs/lesson25_chopper.png)

S1 is the high-side drive on the A side; S4 is the always-on low-side return on the B side. S2 is the low-side slow-decay switch on the A side, and S3 is off. The gate drive makes S1 and S2 complementary with 200 ns dead time, and the run captures only the last 200 µs (`tran ... 7.8m 100n`) after the current has settled to the 1.5 A region. During S1 on-time, bus current flows through winding A; during S2 on-time, the winding current circulates through S2, the winding, and S4, with the current decaying slowly through the 1.5 Ω winding and 40 mΩ switches. The data file has three vectors, so columns are `time, v(a), time, v(b), time, i(Vsense)`; current is column 5 (0-based), not column 3. Use a time-weighted average for the nonuniform transient grid.

### 4.3 Two-phase driver architecture and layout

```text
                  VM ── bulk capacitor ── GND
                   │        │              │
             ┌─────┴────────┴──────┐       │
             │  driver (A4988 /    │       │
             │  TMC2209)           │       │
             │  H-bridge A ────────┼──── A+, A−
             │  H-bridge B ────────┼──── B+, B−
             │  sense resistors    │       │
             │  charge pump / VCP  │       │
             └─────┬───────────────┘       │
                   │                       │
       STEP/DIR/EN ─┤                       │
                   │                       │
                 MCU ── 3.3/5 V logic ─────┘
```

- Put the bulk capacitor (typically 100 µF or more, low ESR, plus a ceramic) right at VM/GND. The chopper's current pulses flow in this loop.
- Keep the sense-resistor Kelvin traces short and differential; the sense resistor must be the specified value and power rating.
- Keep motor phase leads short and twisted as a pair; do not run them alongside encoder or logic signals.
- Use a ground plane for the logic and return the motor current through the driver's power ground; do not share the MCU's analog/reference ground with the chopper return.
- Provide thermal copper/vias for the driver's exposed pad. The A4988 without a heatsink is only rated around 1 A continuous even though its peak is 2 A.
- If using UART on a TMC2209, level-shift correctly and keep the single-wire UART's series resistor per the datasheet; configuration errors can leave the driver in the wrong current scale or decay mode.

### 4.4 Bring-up points

1. With the motor disconnected, set $V_{ref}$ (or UART current scale) and measure the driver's current-limit test point; calculate $I_{trip}$ from the actual sense resistor.
2. Connect the motor at a low step rate and verify direction and microstep resolution. Check that the motor is not overheating at holding current.
3. Measure phase current with a current probe at low speed; compare the peak and ripple with the setpoint. Check the sense voltage at the driver pin, not only the probe.
4. Increase the step rate in small steps; note where torque falls or steps are lost. Test the same speed range with no load and with the real load.
5. Compare slow, mixed, and fast decay at low and high speed; listen for resonance and inspect the current waveform. On a TMC2209, compare StealthChop and SpreadCycle.
6. Test the hold-current reduction and find the actual slip point for the mechanism. Check motor and driver temperature at run and hold current.
7. Exercise EN, sleep, and reset; verify the power-up state and that a reset does not leave an unpredictable current setting.
8. Verify the supply ripple at the chopper frequency and the bulk capacitor temperature; a long supply lead can ring and trip the driver.
9. If StallGuard is used, calibrate the threshold over speed and load; verify that it does not false-trip at startup or miss a real stall.
10. Check the STEP/DIR timing at the MCU pin and at the driver pin, including level-shifter delay and rise time.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson25_current_rise.cir
ngspice -b lesson25_chopper.cir
```

Extract the current-rise checkpoints and fit the RL model:

```python
import numpy as np
d = np.loadtxt("lesson25_current_rise.txt")
t, i = d[:, 0], d[:, 3]
print("final at 1 ms", i[-1])
print("current at 100 us", i[np.argmin(abs(t - 100e-6))])
k = np.where(i >= 1.5)[0]
print("first sample >= 1.5 A", t[k[0]], i[k[0]])
# linear interpolation of the 1.5 A crossing
j = k[0]
tc = t[j-1] + (t[j]-t[j-1]) * (1.5-i[j-1]) / (i[j]-i[j-1])
print("1.5 A crossing", tc)
print("RL tau", 2e-3/1.5, "I_inf", 24/1.5,
      "I(1ms)", 16*(1-np.exp(-1e-3/(2e-3/1.5))))
```

Extract the chopper current mean/min/max and ripple:

```python
import numpy as np
d = np.loadtxt("lesson25_chopper.txt")
t, va, vb, i = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
m = (t >= 7.8e-3) & (t <= 8e-3)
def tavg(y, t, m):
    return np.trapz(y[m], t[m]) / (t[m][-1] - t[m][0])

print("time-weighted i mean", tavg(i, t, m))
print("i min/max", i[m].min(), i[m].max(), "pp mA", (i[m].max()-i[m].min())*1e3)
print("v(a)-v(b) mean", tavg(va - vb, t, m))
print("R*I mean", 1.5 * tavg(i, t, m))
```

Compute design numbers:

```python
import numpy as np
V, L, R, f = 24, 2e-3, 1.5, 30e3
I = 1.5
D = (R*I + 0.06)/V
print("tau ms", L/R*1e3, "I_inf", V/R)
print("D", D, "ripple mA", V*D*(1-D)/(L*f)*1e3)
print("1/16 microsteps", 200*16, "angle", 360/(200*16))
print("step rate at 300 rpm", 3200*300/60)
print("A4988 Vref for 1.5 A, 0.1 ohm", 8*0.1*1.5)
```

The chopper file's first column is time starting at 7.8 ms; its nonuniform step grid makes a simple arithmetic mean biased by dense edge samples, so use the time-weighted average. The current-rise file has two vectors, so `i(Vsense)` is column 3 in numpy; the chopper has three vectors, so `i(Vsense)` is column 5.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| RL time constant, 2 mH / 1.5 Ω | 1.333 ms | — | — | $L/R$ |
| Current at 100 µs | 1.157 A | 1.157 A | <0.1% | RL step |
| Time to 1.5 A | 131.25 µs | 131.34 µs interpolated | <0.1% | Switch/sense drop and sampling |
| Current at 1 ms | 8.44 A | 8.405 A | 0.4% | Switch drop and numerical sampling |
| Chopper target | 1.5 A | 1.496 A mean | 0.3% | Duty set by fixed 3.17 µs on-time, drops |
| Chopper duty | 0.096 | 0.0951 | 0.9% | Switch/sense drops |
| Chopper ripple | 34.4 mA pp | 35.1 mA pp | 2% | Finite edges and diode/switch behavior |
| A4988 $V_{ref}$ for 1.5 A, 0.1 Ω | 1.2 V | — | — | $V_{ref}=8R_{sense}I$ |
| A4988 trip at 1.0 V, 0.1 Ω | 1.25 A | — | — | Formula |
| A4988 trip at 1.0 V, 0.05 Ω | 2.5 A | — | — | Twice the current; exceeds 2 A rating |
| 1/16 microstep resolution | 3200 microsteps/rev, 0.1125° | — | — | $200\times16$ |
| 1/256 microstep resolution | 51,200 microsteps/rev, 0.00703° | — | — | $200\times256$ |
| STEP rate at 300 rpm, 1/16 | 16 kHz | — | — | $3200\times5$ |
| Motor rated 1.8 A RMS, peak | 2.55 A | — | — | $\sqrt{2}$ factor; exceeds A4988 2 A peak, within TMC2209 2.8 A peak |
| Motor copper loss, 1.5 A RMS, 2×1.5 Ω | 6.75 W | — | — | $2I^2R$ |
| Rough ripple $V_M/(Lf)$ at 30 kHz | 0.4 A | 35.1 mA actual at D=0.095 | 11× | Rough formula ignores duty/applied voltage |
| Slow-decay time constant | 1.30 ms | — | — | $L/(R+2R_{DS(on)})$ |

The bench validates the RL rise and the chopper current loop. The important correction to the rough reference formula is the duty factor: the winding does not see 24 V for the whole chopper period at a 1.5 A locked-rotor operating point.

---

## 7. Numericals to solve

1. **A4988 current setting.** A module has 0.05 Ω sense resistors. What $V_{ref}$ gives a 1.8 A trip? What is the trip current if $V_{ref}=1.0$ V? Is that within the A4988's 2 A peak rating?
2. **Microstep resolution.** A 1.8° motor is driven at 1/32 microstep. How many microsteps per revolution? What is the angle per microstep?
3. **Step rate.** A 3200-microstep/rev drive runs at 300 rpm. What is the STEP frequency? How long is one STEP period? If the timer can only generate 10 kHz, what speed does that limit?
4. **Chopper ripple.** A 24 V, 1 mH winding with 1 Ω resistance is chopped at 30 kHz while holding 1.5 A locked rotor. Estimate the duty and the peak-to-peak ripple with the volt-second formula. How does the result differ from the rough $V_M/(Lf)$ estimate?
5. **RMS vs peak.** A motor is rated 1.8 A RMS per phase. What peak current is needed for sinusoidal microstepping? Can a 2 A peak driver supply it? What current would you set if the mechanism needs only 60% torque?
6. **Current rise.** A 24 V, 1 mH, 1.5 Ω winding is switched on from rest. What are the time constant, final current, and time to reach 1.5 A?
7. **Sense resistor and power.** A 0.1 Ω sense resistor carries 1.5 A RMS. What is its dissipation? What package/rating would you choose if it sits next to the driver?
8. **Hold current and heat.** A motor dissipates 7 W at full hold current. If the hold current is reduced to 50%, what is the approximate copper loss? What else must be checked before doing this?

**Selected checks:**

- (1) $V_{ref}=8(0.05)(1.8)=0.72$ V; at 1.0 V, $I=1/(8\times0.05)=2.5$ A, above the 2 A peak rating. Use a suitable driver or lower current.
- (2) $200\times32=6400$ microsteps/rev; $360/6400=0.05625^\circ$.
- (3) $300/60\times3200=16$ kHz; period 62.5 µs; at 10 kHz the speed is $10{,}000/3200=3.125$ rev/s $=187.5$ rpm.
- (4) $D\approx(1.5\times1)/24=0.0625$; $\Delta I=24(0.0625)(0.9375)/(1\text{ mH}\times30\text{ kHz})=46.9$ mA. The rough $24/(1\text{ mH}\times30\text{ kHz})=0.8$ A ignores the low duty and is 17× too pessimistic.
- (5) $1.8\sqrt{2}=2.55$ A peak; no 2 A-peak driver (A4988) can supply full rated current, though a 2.8 A-peak TMC2209 can if thermally supported. 60% torque needs roughly 60% current if not saturated: about $0.6(2.55)=1.53$ A peak, RMS $1.08$ A; verify torque and thermal on the real motor.
- (6) $\tau=1\text{ mH}/1.5=0.667$ ms; $I_\infty=16$ A; $t=-\tau\ln(1-1.5/16)=65.6$ µs.
- (7) $P=I^2R=(1.5)^2(0.1)=0.225$ W; choose at least a 0.5 W or 1 W part with appropriate TCR and thermal derating; the peak current and chopper ripple also flow through it.
- (8) $P\propto I^2$, so half current gives about $7/4=1.75$ W. Check that the reduced current still holds the load with margin, and check the driver's hold-current mode/decay and the motor's detent/back-drive behavior.

---

## Errata and traps

- **The A4988 current formula depends on the module's sense resistor.** Modules often ship with 0.1 Ω, but 0.05 Ω variants and clones exist. Same $V_{ref}$ gives twice the current on 0.05 Ω; measure or read the resistor.
- **The trip current is peak, not RMS.** A 1.8 A RMS motor needs 2.55 A peak for a sine wave; an A4988's 2 A peak cannot deliver it (a TMC2209's 2.8 A peak can, thermally permitting). Check the motor datasheet's current definition before setting $V_{ref}$.
- **The rough chopper ripple formula overestimates here.** $V_M/(Lf)$ ignores duty; at the 0.095 duty needed to hold 1.5 A, the actual ripple is 35 mA, not 0.4 A. Use $V_MD(1-D)/(Lf)$ with the actual applied voltage, and remember ripple grows with duty/back-EMF at speed.
- **Slow decay does not track high-speed microsteps.** It recirculates through the low-side loop and cannot reduce current faster than $L/(R+2R_{DS(on)})$. The reference current can change faster than that at speed; use mixed or fast decay or reduce speed.
- **Microstep resolution is not accuracy.** 1/256 gives 0.007° steps, not 0.007° accuracy. Step error, current waveform, and load set the real position.
- **A stepper is not a servo.** Without an encoder or StallGuard there is no feedback; a missed step is invisible. Home the mechanism at startup and verify motion.
- **Do not hot-plug the motor.** Disconnecting a phase with current flowing creates an inductive spike that can destroy the driver.
- **Holding current is a heater.** Full current at standstill can overheat the motor; reduce hold current to the minimum that holds the load, with margin.
- **STEP/DIR timing matters at high microstep.** Respect minimum STEP pulse width and DIR setup/hold; change microstep pins only while stopped. A 256 kHz step train is not a software GPIO toggle.
- **The bench is a fixed locked-rotor current target, not a moving microstep sine.** It validates the RL rise, chopper ripple, and slow-decay path. It does not model back-EMF, rotor dynamics, resonance, or the TMC2209's internal modes.
- **The data file starts at 7.8 ms.** The transient was run to skip startup; the table values are from the last 200 µs. Use time-weighted averaging on the nonuniform grid and remember that the chopper current is column 5, not column 3.
- **Slow-decay switches are not a brake.** The off-state path is for current recirculation; do not treat a stepper driver's disable/sleep as a mechanical brake. A vertical load may fall when EN is deasserted.
- **The TMC2209 is not just a faster A4988.** It has different current scaling, UART configuration, StealthChop/SpreadCycle behavior, and StallGuard thresholds. Read its datasheet and configure it deliberately.

---

**Next:** Lesson 26 turns the motor shaft into position feedback: quadrature encoders, Hall sensors, sin/cos and resolver interfaces, differential termination, count-rate and velocity limits, and the firmware-visible alignment and homing rules.
