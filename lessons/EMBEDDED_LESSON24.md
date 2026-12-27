# Embedded Lesson 24 — BLDC/PMSM and the 3-Phase Inverter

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


**Reference:** DRV8305, DRV8323, DRV8353, and STSPIN32F0 datasheets; CSD18540Q5B MOSFET datasheet; the motor's electrical/mechanical datasheet (pole pairs, $K_e$, $K_t$, $R$, $L$, rated current); application notes on six-step commutation, field-oriented control (FOC), center-aligned PWM, low-side shunt current sensing, and dead-time compensation; ADC and current-sense amplifier datasheets.

**Why this lesson:** a three-phase inverter is where firmware and hardware are least separable. Firmware chooses the commutation state, the PWM mode, the current-sampling instant, and the dead-time compensation; hardware sets the bus voltage, the gate drive, the shunts, and the current-sense amplifiers. A mistake in either appears as torque ripple, current distortion, a saturated current measurement, a missed sample, or a destroyed bridge. This lesson covers the three half-bridges, the six-step truth table, the low-side shunt window, ADC scaling, and the firmware-visible limits that decide whether a motor can be controlled well at high modulation.

---

## 1. Concept

### 1.1 Three half-bridges

A three-phase inverter has three half-bridge legs sharing the DC bus:

```text
        VBUS
         │
   ┌─────┴─────┐
   │           │
  S1          S3          S5
   │           │           │
   A───────────B───────────C   phase nodes
   │           │           │
  S2          S4          S6
   │           │           │
  GND         GND         GND
```

Each leg is the Lesson 22 half-bridge: high-side switch from VBUS to phase, low-side switch from phase to GND, body diodes, bootstrap or charge-pump high-side supply, gate resistors, and dead time. The two switches in a leg must never conduct together. A three-phase motor has three windings connected in star or delta; in a star motor the three phase currents sum to zero:

$$i_A+i_B+i_C=0.$$

### 1.2 Reference circuit

A compact 24 V three-phase stage:

- **DRV8305** — 4.4–45 V, three half-bridge gate drivers, three current-sense amplifiers, charge pump, SPI, programmable dead time, and fault reporting. It is the interface between the MCU's PWM and the FETs. The DRV8305 is mature; verify lifecycle before a new design. **DRV8323** and **DRV8353** are newer families with similar firmware-visible features.
- **3× CSD18540Q5B** — 60 V, 1.8 mΩ typical N-channel MOSFETs at 10 V $V_{GS}$, about 40 nC gate charge. 60 V gives margin for a 24 V bus with ringing.
- **1 mΩ low-side shunt** in each phase source (or one bus shunt). The low-side shunt gives phase current while that phase's low-side FET is on; a single bus shunt gives total current and needs reconstruction.
- **1 mH / 5 Ω per phase** is the small teaching motor model. A real PMSM has back-EMF, inductance that varies with rotor position (saliency), and resistance that rises with temperature.

```text
                 VBUS ── Cbus ── GND
                  │       │       │
          3 half-bridges: A, B, C
                  │
          phase A/B/C ── motor windings (star/delta)
                  │
          low-side shunts ── current-sense amps ── ADC
                  │
          DRV8305 gate drive + SPI/fault
                  │
          MCU PWM (6 ch or 3 complementary) + ADC trigger
```

### 1.3 Electrical frequency and PWM periods

For a motor with $p$ pole pairs turning at $n$ rpm:

$$f_e=\frac{n}{60}p.$$

At 3000 rpm and 10 pole pairs:

$$f_e=\frac{3000}{60}\times10=500\ \text{Hz}.$$

At 20 kHz PWM there are

$$\frac{20{,}000}{500}=40$$

PWM periods per electrical cycle. At 6000 rpm and 10 pole pairs, $f_e=1$ kHz and there are only 20 PWM periods per electrical cycle. A 10 kHz current loop then has only 10 samples per electrical cycle. More pole pairs or higher speed reduces the number of samples; this is a firmware constraint, not just a hardware one.

### 1.4 Six-step commutation

A BLDC motor has trapezoidal back-EMF; six-step (120° block) commutation energizes one phase high, one phase low, and leaves the third floating. One common Hall mapping is:

| Hall state | High side | Low side | Floating |
|---|---|---|---|
| 001 | A | B | C |
| 010 | A | C | B |
| 011 | B | C | A |
| 100 | B | A | C |
| 101 | C | A | B |
| 110 | C | B | A |

The exact mapping depends on winding direction and Hall placement. A table from a different motor can run backward or lock the rotor. Verify direction and state order with the motor unloaded and the phase currents on a current probe before applying full bus voltage. Hall states change every 60° electrical, giving six commutation intervals per electrical revolution. During each interval the torque is approximately constant; torque ripple comes from the current commutation and back-EMF shape.

A **PMSM** has sinusoidal back-EMF. It can be driven six-step (with more torque ripple) or with sinusoidal/FOC control. FOC measures phase currents, transforms them to the rotor frame, and controls $i_d$ and $i_q$:

$$i_\alpha=i_A,\qquad i_\beta=\frac{i_A+2i_B}{\sqrt{3}},$$

$$i_d=i_\alpha\cos\theta+i_\beta\sin\theta,\qquad
i_q=-i_\alpha\sin\theta+i_\beta\cos\theta.$$

For a surface-mounted PMSM ($L_d\approx L_q$), torque is approximately

$$T_e=\frac{3}{2}p\lambda_m i_q,$$

so the $q$-axis current controls torque and the $d$-axis current is usually commanded to zero (or negative for field weakening at high speed). FOC needs an accurate rotor angle $\theta$, either from an encoder/resolver or from a sensorless observer at sufficient speed, and accurate phase currents at a known sampling instant. The current loop bandwidth is typically 1–2 kHz, limited by PWM frequency, sampling, and motor inductance.

### 1.5 Center-aligned PWM and the low-side shunt window

Center-aligned PWM puts the high-side on-time symmetrically around the counter peak (or the low-side on-time around the counter valley). The current ripple is symmetric, and the counter valley gives a fixed, quiet sampling point for low-side shunt current.

With dead time $t_{dt}$ and duty $D$, the low-side on-time is approximately

$$t_{ls}=(1-D)T-t_{dt}.$$

At $f_{sw}=20$ kHz ($T=50\,\mu$s), $D=0.95$, and $t_{dt}=300$ ns:

$$t_{ls}=0.05(50\,\mu\text{s})-0.3\,\mu\text{s}=2.2\,\mu\text{s}.$$

If the current-sense amplifier or ADC needs 1 µs of blanking/settling after the switching edge, the valid sampling window is 1.2 µs. At $D=0.98$:

$$t_{ls}=0.02(50\,\mu\text{s})-0.3\,\mu\text{s}=0.7\,\mu\text{s},$$

which is less than the 1 µs blanking. There is no valid low-side sample at 98% duty. At high modulation the firmware must use phase-current sampling with a phase-shifted PWM, inline shunts, or a current observer—or cap the modulation and accept lower bus utilization.

The bench confirms the window: at $D=0.95$, the low-side gate is on for 2.200 µs around the counter valley; at $D=0.10$, it is on for 44.7 µs around the valley (the high-side pulse is short around the peak). The low-side shunt voltage at the valley in the bench is about 1.0 mV at D=0.95 and 0.1 mV at D=0.10; those are the early transient values, not the steady-state phase current. The robust checkpoints are the gate window and the phase-voltage average.

### 1.6 Shunt and ADC scaling

With a 1 mΩ shunt and a current-sense gain of 50:

$$V_{out}=G\,R_{shunt}I=50\times0.001\times I=0.05I.$$

At 20 A, $V_{out}=1.0$ V. A 12-bit ADC with a 3.3 V reference has

$$1\ \text{LSB}=\frac{3.3}{4096}=0.806\ \text{mV}.$$

Current per LSB:

$$\frac{0.806\ \text{mV}}{50\times1\ \text{m}\Omega}=16.1\ \text{mA/LSB}.$$

Full-scale current at 3.3 V output is

$$I_{FS}=\frac{3.3}{0.05}=66\ \text{A}.$$

That is a reasonable range for a 20–30 A drive. A 0.5 mΩ shunt with gain 100 has the same 0.05 V/A and the same 16.1 mA/LSB; the shunt dissipates one-quarter the power for the same current, but the amplifier's input offset becomes a larger fraction of the signal. Check:

- amplifier input common-mode range (low-side shunt is near ground; inline shunt sees the full phase voltage),
- amplifier output swing (must reach the ADC's full-scale or stay within its linear range),
- offset and offset drift (at 1 mΩ, 1 mV offset = 1 A error),
- shunt tolerance, TCR, and power rating ($P=I_{rms}^2R$; 20 A through 1 mΩ is 0.4 W; use a 1 W or better part with Kelvin connections),
- ADC sample-and-hold settling and multiplexer charge kickback.

### 1.7 Dead time, distortion, and phase-current reconstruction

The dead-time voltage loss is the Lesson 22 result:

$$\Delta V\approx V_{bus}\frac{t_{dt}}{T}.$$

At 24 V, 20 kHz, 300 ns: 0.144 V. At D=0.95 the ideal phase average is $0.95(24)=22.8$ V; the bench gives 22.641 V, a 0.159 V drop including switch/diode drops. At D=0.10 the ideal is 2.4 V; the bench gives 2.252 V, a 0.148 V drop. The loss is fixed in volts, so the relative error is worst at low duty and near zero current. Dead-time compensation adds a voltage offset whose sign depends on the phase-current direction:

$$\Delta V_{comp}=\pm V_{bus}\frac{t_{dt}}{T}.$$

Near zero current the sign is noisy; use a dead zone, a current observer, or accept the distortion. Without compensation the phase current has a flat spot near zero and torque ripple increases.

With a single low-side shunt per phase, the phase current is valid only when that phase's low-side switch is on. In some six-step sectors or high-modulation regions one phase has no low-side window; the current must be reconstructed from the other two using $i_A+i_B+i_C=0$, or the PWM must shift the sampling point (phase-shift sampling). With a single DC-bus shunt, the bus current equals a combination of phase currents in each active vector and must be reconstructed from two measurements; this is common in low-cost FOC drives but requires careful sector/PWM timing. An inline shunt with an isolated or high-common-mode amplifier avoids the window problem but is more expensive and needs a high-voltage amplifier.

### 1.8 Losses and thermal

For a three-phase bridge with two phases conducting in six-step (120° conduction), the conduction loss is approximately

$$P_{cond}\approx 2I^2R_{DS(on)}.$$

With CSD18540Q5B $R_{DS(on)}\approx1.8$ mΩ at 25 °C and 20 A: $2(20^2)(0.0018)=1.44$ W at 25 °C, rising with junction temperature (the datasheet curve gives roughly 2–3 mΩ hot, so 1.6–2.4 W). Switching loss per device is approximately

$$P_{sw}\approx\frac12 V_{bus}I(t_r+t_f)f_{sw}.$$

With 24 V, 20 A, $t_r+t_f=50$ ns, and 20 kHz: $0.5(24)(20)(50\times10^{-9})(20\times10^3)=0.24$ W per switching event; two devices switch per commutation, so budget roughly 0.5 W per phase pair. Gate-drive loss is small (Lesson 22), but the driver's own quiescent and charge-pump losses are not. Shunt loss at 20 A through 1 mΩ is 0.4 W per shunt; use a wide, low-thermal-resistance shunt or a lower-resistance shunt with higher gain. Thermal vias, copper area, and airflow are part of the bridge design; calculate $T_J=T_A+P\theta_{JA}$ with the actual board.

### 1.9 Faults, bootstrap, and bus dynamics

- **DRV8305 faults:** overcurrent, UVLO, overtemperature, and gate-drive faults are reported over SPI or a fault pin. Firmware must disable PWM, wait for the current to decay, identify the cause, and restart only after a deliberate clear sequence. Do not restart into a shorted phase.
- **Bootstrap vs charge pump:** DRV8305 has a charge pump for high-side drive, so it can sustain 100% duty; a bootstrap-only driver cannot. Check which scheme your driver uses before commanding 100% modulation.
- **Bus capacitor:** the inverter's switching current flows in the bus capacitor and the DC-link loop. A small or distant capacitor lets the bus voltage modulate and corrupts the shunt/current measurements. Keep the loop compact and use low-ESL capacitors.
- **Phase-node ringing:** parasitic loop inductance and MOSFET $C_{oss}$ ring at switching. Keep the power loop short, use a Kelvin source, and check $V_{DS}$ overshoot against the 60 V rating with margin.
- **Shoot-through:** the dead time must be correct at the pins; the driver's shoot-through protection is a second line of defense, not a substitute for firmware/register dead time.

---

## 2. Hand derivation

### 2.1 Electrical frequency and samples per cycle

For $p=7$, $n=4000$ rpm:

$$f_e=\frac{4000}{60}\times7=466.7\ \text{Hz}.$$

At $f_{sw}=16$ kHz, the number of PWM periods per electrical cycle is

$$\frac{16{,}000}{466.7}=34.3.$$

At $p=10$, $n=6000$ rpm:

$$f_e=\frac{6000}{60}\times10=1000\ \text{Hz}.$$

A 10 kHz current loop samples 10 times per electrical cycle; a 20 kHz PWM gives 20 PWM periods per cycle. At 20 kHz PWM with a 10 kHz loop, the loop updates every second PWM period—still 10 samples per electrical cycle. The control bandwidth must be well below half the loop sample rate; a 2 kHz current loop at 10 kHz sampling is already at 0.2 of the sample rate and needs careful phase margin.

### 2.2 Low-side shunt window

General:

$$t_{ls}=(1-D)T-t_{dt}.$$

For $T=50\,\mu$s, $t_{dt}=300$ ns:

- D=0.90: $t_{ls}=0.10(50)-0.3=4.7\,\mu$s; after 1 µs blanking, 3.7 µs.
- D=0.95: $t_{ls}=0.05(50)-0.3=2.2\,\mu$s; after 1 µs blanking, 1.2 µs.
- D=0.97: $t_{ls}=0.03(50)-0.3=1.2\,\mu$s; after 1 µs blanking, 0.2 µs—marginal.
- D=0.98: $t_{ls}=0.02(50)-0.3=0.7\,\mu$s; less than 1 µs—no valid sample.

At D=0.10 the high-side on-time is only 5 µs; the low-side is on for $0.90(50)-0.3=44.7\,\mu$s. The window is ample, but the current at the valley may be near zero or negative in a real motor; keep the amplifier in its linear common-mode range and check bidirectional current capability.

### 2.3 Shunt and ADC scaling

For a 0.5 mΩ shunt with gain 100:

$$V_{out}=100\times0.0005\times I=0.05I.$$

Same 16.1 mA/LSB and 66 A full scale as 1 mΩ × 50. Shunt power at 20 A:

$$P=I^2R=400\times0.0005=0.20\ \text{W}.$$

For 1 mΩ: 0.40 W. A 1 mΩ, 1 W shunt with a 50 V/V amplifier has a 50 mV/A output (0.05 V/A); at 20 A the output is 1.0 V, well within a 3.3 V ADC. The amplifier's input offset of, say, 0.5 mV becomes 0.5 A error, which is 2.5% of 20 A—verify the offset spec and calibrate if necessary.

### 2.4 Dead-time loss and bench phase averages

At 24 V, 20 kHz, 300 ns:

$$\Delta V=24\frac{300\text{ ns}}{50\,\mu\text{s}}=0.144\ \text{V}.$$

- D=0.95: ideal 22.8 V; bench 22.641 V; difference 0.159 V (includes switch and diode drops).
- D=0.10: ideal 2.4 V; bench 2.252 V; difference 0.148 V.

The 0.148–0.159 V loss is consistent with the 0.144 V estimate plus the finite switch/diode drops in the model. At 5% duty the ideal phase is 1.2 V; the loss is 12%, which is why dead-time compensation matters near zero duty/current.

### 2.5 Bus capacitor ripple

The inverter's input current is a chopped current; the bus capacitor supplies the AC part. A rough capacitor ripple estimate for a PWM leg is

$$\Delta V_{bus}\approx\frac{I_{phase}D(1-D)}{C_{bus}f_{sw}}.$$

With $I=20$ A, D=0.5, $C_{bus}=100\,\mu$F, $f_{sw}=20$ kHz:

$$\Delta V_{bus}\approx\frac{20(0.5)(0.5)}{100\times10^{-6}\times20\times10^{3}}=2.5\ \text{V}.$$

That is large; a real 20 A drive uses several hundred µF to a few mF of low-ESR bulk plus ceramic capacitors close to the bridge. The ESR contribution $I_{ripple}R_{ESR}$ adds directly. The bus capacitor's ripple current rating matters as much as its capacitance.

### 2.6 Phase-current sum and reconstruction

For a star-connected motor:

$$i_C=-(i_A+i_B).$$

If only phases A and B have valid low-side windows, measure $i_A$ and $i_B$ and compute $i_C$. If one phase has no window, measure the other two and reconstruct. If the currents are sampled at different times within the PWM period (multiplexed ADC), the motor's $di/dt$ causes a reconstruction error; use simultaneous sampling or compensate for the sample-time skew. With a single bus shunt, the current in each active switching state is a linear combination of phase currents; two different active vectors are needed to reconstruct the three phase currents, and low modulation produces small vectors with poor SNR—another high-modulation/low-modulation trade.

---

## 3. Worked numerical example

**Example 24.1 — 24 V, 20 kHz three-phase inverter with 1 mΩ shunts.** The motor has 10 pole pairs and runs at 3000 rpm; the PWM is center-aligned with 300 ns dead time; the current-sense amplifiers have gain 50; the ADC is 12-bit with a 3.3 V reference.

1. **Electrical frequency and PWM periods:** $f_e=(3000/60)(10)=500$ Hz; $20{,}000/500=40$ PWM periods per electrical cycle. At 6000 rpm the count halves to 20.
2. **Low-side window:** at D=0.95, $t_{ls}=0.05(50\,\mu\text{s})-0.3\,\mu\text{s}=2.2\,\mu\text{s}$. With 1 µs blanking, 1.2 µs remains. At D=0.98, $t_{ls}=0.7\,\mu\text{s}$; no valid sample after 1 µs blanking. The bench gives 2.200 µs at D=0.95 and 44.7 µs at D=0.10, matching the formula.
3. **Shunt scaling:** $V_{out}=0.05I$. 1 LSB = 0.806 mV, so current per LSB = 16.1 mA; full scale = 66 A. At 20 A the shunt dissipates $20^2(0.001)=0.4$ W and the amplifier output is 1.0 V.
4. **Dead-time loss:** 0.144 V predicted; bench phase averages give 22.641 V at D=0.95 (0.159 V loss) and 2.252 V at D=0.10 (0.148 V loss). At D=0.95 the relative loss is 0.7%; at 5% duty it is 12%.
5. **Control bandwidth:** a 10 kHz current loop at 6000 rpm gives 10 samples per 1 kHz electrical cycle; a 1–2 kHz current loop has 5–10 samples per electrical cycle and must be tuned with the PWM/sampling delay in mind. At 20 kHz PWM, 40 periods per cycle at 3000 rpm sounds generous, but the ADC conversion, blanking, and PWM update latency eat sampling phases.
6. **Bench check:** the D=0.95 bench's shunt valley is about 1.0 mV (1 A) and the D=0.10 bench's valley is about 0.1 mV (0.1 A); these are early transient values in a 100 µs run, not the steady motor current. Use the gate window and phase average as the bench checkpoints, and verify scaling on the bench with a known current source.

---

## 4. Circuit

### 4.1 Low-side shunt window at D = 0.95

**Netlist (`../embedded_sim/lesson24_shunt_95.cir`):**

```ngspice
* Lesson 24: low-side shunt window, center-aligned PWM, D = 0.95
* 20 kHz, 300 ns dead time, 1 m ohm shunt, 1 mH / 5 ohm load
Vbus bus 0 DC 24
Cbus bus 0 100u
Vtri tri 0 PWL(0 0 25u 1 50u 0 75u 1 100u 0)
Vd d 0 DC 0.95
Bhs g1 0 V = 10*u(v(tri)-(1-v(d))-0.006)
Bls g2 0 V = 10*u((1-v(d))-0.006-v(tri))
S1 bus phase g1 0 SW
S2 phase ls g2 0 SW
Rsh ls 0 1m
Lload phase load 1m
Rload load 0 5
D1 0 phase DF
D2 phase bus DF
.model SW SW(Ron=0.01 Roff=1Meg Vt=2.5 Vh=0)
.model DF D(Is=1e-9 N=0.5 Rs=0.01)
.control
tran 10n 100u
setplot tran1
wrdata lesson24_shunt_95.txt v(phase) v(ls) v(g2) v(tri)
.endc
.end
```

![Schematic — Lesson 24: low-side shunt window, center-aligned PWM, D = 0.95](../figures/lesson-24-low-side-shunt-window-center-aligned-pwm-d-0-95.png)

![Waveform — Lesson 24: low-side shunt window, center-aligned PWM, D = 0.95](../graphs/lesson24_shunt_95.png)

The PWL carrier is a triangle: 0 V at 0, 1 V at 25 µs, 0 V at 50 µs, 1 V at 75 µs, 0 V at 100 µs. The behavioral gate sources compare the triangle with thresholds around $1-D=0.05$; the 0.006 offset in each comparator creates the dead time around the valley. The low-side gate `g2` is high from about 48.9 µs to 51.1 µs—2.20 µs—and the phase average over 50–100 µs is 22.641 V. The 1 mΩ shunt voltage `v(ls)` is near −1.0 mV at the first valley; the data file has four vectors (`v(phase)`, `v(ls)`, `v(g2)`, `v(tri)`), so `v(g2)` is column 5 and `v(ls)` is column 3.

### 4.2 Low-side shunt window at D = 0.10

**Netlist (`../embedded_sim/lesson24_shunt_10.cir`):**

```ngspice
* Lesson 24: low-side shunt window, center-aligned PWM, D = 0.10
* 20 kHz, 300 ns dead time, 1 m ohm shunt, 1 mH / 5 ohm load
Vbus bus 0 DC 24
Cbus bus 0 100u
Vtri tri 0 PWL(0 0 25u 1 50u 0 75u 1 100u 0)
Vd d 0 DC 0.10
Bhs g1 0 V = 10*u(v(tri)-(1-v(d))-0.006)
Bls g2 0 V = 10*u((1-v(d))-0.006-v(tri))
S1 bus phase g1 0 SW
S2 phase ls g2 0 SW
Rsh ls 0 1m
Lload phase load 1m
Rload load 0 5
D1 0 phase DF
D2 phase bus DF
.model SW SW(Ron=0.01 Roff=1Meg Vt=2.5 Vh=0)
.model DF D(Is=1e-9 N=0.5 Rs=0.01)
.control
tran 10n 100u
setplot tran1
wrdata lesson24_shunt_10.txt v(phase) v(ls) v(g2) v(tri)
.endc
.end
```

![Schematic — Lesson 24: low-side shunt window, center-aligned PWM, D = 0.10](../figures/lesson-24-low-side-shunt-window-center-aligned-pwm-d-0-10.png)

![Waveform — Lesson 24: low-side shunt window, center-aligned PWM, D = 0.10](../graphs/lesson24_shunt_10.png)

At D=0.10 the high-side pulse is narrow around the triangle peaks; the low-side is on around the valley for about 44.7 µs per 50 µs period. The phase average is 2.252 V instead of the ideal 2.4 V; the 0.148 V loss is the same dead-time/switch-drop mechanism as the D=0.95 case. The shunt voltage at the valley is about 0.1 mV, reflecting the low current in this short transient run, not the final steady current.

> **Carrier trap:** the PWL carrier must be a triangle with the stated breakpoints. A `PULSE(0 1 0 25u 25u 25u 50u)` is a sawtooth; using it instead of the PWL changes the low-side window and the phase average. Re-run both decks if you change the carrier.

### 4.3 Three-phase bridge architecture

```text
              VBUS
        ┌──────┼──────┬──────┐
       Cbus    │      │      │
        │    S1/A   S3/B   S5/C     high-side: bootstrap/charge pump
        │      │      │      │
        │    phase A ─ phase B ─ phase C
        │      │      │      │      star/delta motor
        │    S2/A   S4/B   S6/C     low-side: ground-referenced
        │      │      │      │
        └──────┴──────┴──────┘
                 │
       shunts (1 mΩ each) ── CSAs ── ADC
                 │
        DRV8305 (3 HB drivers, 3 CSAs, SPI, charge pump)
                 │
        MCU: 6-channel complementary PWM, ADC trigger, fault input
```

- Use short, symmetric phase connections from the bridge to the motor connector; keep the three shunt Kelvin traces separate from the power source return.
- Place the current-sense amplifiers close to the shunts; route differential Kelvin pairs, not single-ended traces.
- Use a bus capacitor bank with low-ESL ceramic capacitors near each leg; the bus loop area is the main source of ringing and EMI.
- The low-side source/Kelvin connection is the reference for both the gate drive and the shunt; a shared power-source inductance corrupts the current measurement and slows the gate.
- Check the high-side bootstrap/charge-pump voltage on all three phases under PWM; a phase whose low-side never conducts cannot refresh a bootstrap-only driver.

### 4.4 Bring-up points

1. With the motor disconnected, check each of the six switches with a resistive load; verify source and sink on all three phases.
2. Measure gate waveforms and dead time on all three legs; check high-side bootstrap/charge-pump voltage.
3. Run at low bus voltage and low duty; verify the Hall states and commutation table; check direction.
4. Measure the low-side shunt voltage at the ADC pin with a differential probe; compare with the motor current.
5. Increase current in steps; check CSA output swing, offset, and noise; verify no saturation at peak current.
6. Run at 10%, 50%, and 90% modulation; verify the sampling window and current reconstruction. At high modulation, confirm whether a low-side window still exists.
7. Check phase current near zero crossing for dead-time distortion and compensation.
8. Inject an overcurrent fault; verify driver shutdown and firmware restart sequence.
9. Thermal-check FETs, shunts, and driver at rated load and maximum ambient; image the board with a thermal camera.
10. Check bus ripple and phase-node ringing at highest current; check $V_{DS}$ overshoot against the FET rating.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson24_shunt_95.cir
ngspice -b lesson24_shunt_10.cir
```

Analyze the low-side window and phase average:

```python
import numpy as np
for fn in ("lesson24_shunt_95.txt", "lesson24_shunt_10.txt"):
    d = np.loadtxt(fn)
    t, phase, vls, g2 = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
    m = (t >= 50e-6) & (t < 100e-6)
    tm, gm = t[m], g2[m]
    # interpolate 50% crossings of g2 in the window
    hi = gm > 5
    edges = np.where(np.diff(hi.astype(int)) != 0)[0]
    crosses = []
    for k in edges:
        tc = tm[k] + (tm[k+1]-tm[k])*(5-gm[k])/(gm[k+1]-gm[k])
        crosses.append((round(tc*1e6, 3), bool(hi[k+1])))
    print(fn, "g2 crossings (us,state)", crosses)
    print("  phase average", np.trapz(phase[m], tm)/(tm[-1]-tm[0]))
    m2 = (t >= 50e-6) & (t < 52e-6) & (g2 > 5)
    print("  shunt in first valley window", vls[m2].min(), vls[m2].max())
```

Design calculations:

```python
import numpy as np
T = 50e-6; tdt = 300e-9; Vbus = 24
for D in (0.90, 0.95, 0.97, 0.98, 0.10):
    print(D, "t_ls us", ((1-D)*T - tdt)*1e6, "valid after 1us",
          ((1-D)*T - tdt - 1e-6)*1e6)
print("1 LSB V", 3.3/4096, "current/LSB", (3.3/4096)/(50*1e-3))
print("FS current", 3.3/(50*1e-3))
print("f_e 3000rpm 10pp", 3000/60*10, "PWM periods at 20k",
      20e3/(3000/60*10))
```

The `wrdata` column layout in both shunt decks is `time, v(phase), time, v(ls), time, v(g2), time, v(tri)`; `v(ls)` is column 3 (0-based), `v(g2)` column 5. Use a time-weighted mean (`np.trapz` or a uniform grid); the piecewise-linear carrier and switching edges make a simple sample mean biased.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Electrical frequency, 3000 rpm, 10 pp | 500 Hz | — | — | $n p/60$ |
| PWM periods per electrical cycle at 20 kHz | 40 | — | — | $20\text{ kHz}/500\text{ Hz}$ |
| Low-side on-time, D=0.95 | 2.20 µs | 2.200 µs | <0.1% | $(1-D)T-t_{dt}$ |
| Low-side on-time, D=0.10 | 44.7 µs | 44.7 µs | <0.1% | Same formula |
| Phase average, D=0.95 | 22.8 V ideal; 0.144 V loss | 22.641 V | 0.159 V total | Dead time + switch/diode drops |
| Phase average, D=0.10 | 2.4 V ideal; 0.144 V loss | 2.252 V | 0.148 V total | Same |
| Shunt valley, D=0.95 (early transient) | ~1.0 A | 1.0 mV / 1 mΩ | — | First cycle not steady; window is the checkpoint |
| Shunt valley, D=0.10 (early transient) | ~0.1 A | 0.1 mV / 1 mΩ | — | Same |
| Current per LSB, 1 mΩ × 50 | 16.1 mA | — | — | 0.806 mV/(0.05 V/A) |
| Full-scale current, 12-bit 3.3 V | 66 A | — | — | $3.3/(0.05)$ |
| D=0.98 valid window after 1 µs blanking | 0 µs | — | — | No valid low-side sample |
| 48 V, 20 kHz, 400 ns dead-time loss | 0.384 V | — | — | $V_{bus}t_{dt}/T$ |
| FET conduction loss, 2×20 A, 1.8 mΩ | 1.44 W at 25 °C | — | — | $2I^2R_{DS(on)}$ |
| Shunt power, 20 A, 1 mΩ | 0.40 W | — | — | $I^2R$ |

The phase averages are the strong validation: the 0.144 V hand loss matches the observed 0.148–0.159 V within the switch/diode drops. The low-side shunt valley is intentionally not a steady-state current in this early-time run; use it to understand the window, then measure phase current with a known load or a longer run.

---

## 7. Numericals to solve

1. **Electrical frequency.** A motor has 7 pole pairs and runs at 4000 rpm. What is the electrical frequency? At 16 kHz PWM, how many PWM periods per electrical cycle?
2. **Shunt window.** A 20 kHz inverter has 300 ns dead time and 1 µs blanking. What is the low-side shunt window at D=0.90? At D=0.97? At D=0.98? Which duty is marginal or invalid?
3. **ADC scaling.** A 0.5 mΩ shunt with a gain of 100 feeds a 3.3 V, 12-bit ADC. What is the current per LSB? What is the full-scale current? What is the shunt power at 25 A?
4. **Dead-time loss.** A 48 V bus, 20 kHz, 400 ns dead time. What is the average dead-time voltage loss? What is the relative error at 4% duty?
5. **Sampling rate.** A 10-pole-pair motor runs at 6000 rpm with 20 kHz PWM. How many PWM periods per electrical cycle? How many samples per electrical cycle can a 10 kHz current loop take?
6. **Bus capacitor.** A 24 V, 20 kHz inverter drives 20 A per phase at D=0.5 into a 100 µF bus capacitor. Estimate the capacitor ripple $\Delta V\approx I D(1-D)/(C f)$. Is 100 µF enough? What capacitor value gives 0.5 V ripple?
7. **Current reconstruction.** A 1 mΩ shunt ×50 CSA has a 0.5 mV input-referred offset. What current error does that cause? If instead the 0.5 mV offset is output-referred, what current error does it represent? If the ADC samples two phases 1 µs apart and the phase current changes at 2 A/µs, what reconstruction error does the time skew introduce?
8. **Power loss.** Six FETs have $R_{DS(on)}=1.8$ mΩ at 25 °C and roughly 3 mΩ hot; two phases conduct 20 A in six-step. Estimate conduction loss cold and hot. At 25 °C/W per FET-equivalent thermal path, what temperature rise does the hot loss cause?

**Selected checks:**

- (1) $f_e=4000/60\times7=466.7$ Hz; $16{,}000/466.7=34.3$ periods.
- (2) $t_{ls}=0.10(50\,\mu\text{s})-0.3=4.7\,\mu\text{s}$ (3.7 µs after blanking); at D=0.97, $1.5-0.3=1.2\,\mu\text{s}$ (0.2 µs after blanking—marginal); at D=0.98, $1.0-0.3=0.7\,\mu\text{s}$ (invalid after 1 µs blanking).
- (3) 1 LSB = 0.806 mV; current per LSB = 0.806 mV/(100×0.5 mΩ)=16.1 mA; full scale = 3.3/(0.05)=66 A; shunt power at 25 A = $625(0.0005)=0.3125$ W.
- (4) $48\times400\text{ ns}/50\,\mu\text{s}=0.384$ V; at 4% duty ideal phase is 1.92 V, so error is 20%.
- (5) $f_e=6000/60\times10=1000$ Hz; 20 kHz/1 kHz = 20 periods; 10 kHz loop gives 10 samples/electrical cycle.
- (6) $\Delta V=20(0.25)/(100\times10^{-6}\times20\times10^3)=2.5$ V; too large for a 24 V bus if low ripple is needed; for 0.5 V need five times the capacitance or 500 µF (ignoring ESR and loop inductance), plus ceramic capacitors and ESR check.
- (7) Input-referred: 0.5 mV/1 mΩ = 0.5 A error. Output-referred: 0.5 mV/(0.05 V/A)=10 mA. The 1 µs sample skew at 2 A/µs causes a 2 A reconstruction error—far larger than either offset figure. Sample simultaneously or compensate for sample-time skew.
- (8) Cold $2(400)(0.0018)=1.44$ W; hot $2(400)(0.003)=2.40$ W; with 25 °C/W, $\Delta T=60$ °C. At 50 °C ambient the junction is 110 °C—verify the package/copper thermal path and the FET's SOA.

---

## Errata and traps

- **The low-side shunt is invisible at high duty.** The on-time shrinks as $(1-D)T-t_{dt}$; at D=0.98 and 1 µs blanking there is no valid window. Choose the shunt/sampling scheme before committing to a modulation range.
- **One shunt is not the phase current in every sector.** A single bus shunt measures different combinations of phase currents in different switching states and needs reconstruction; a low-side shunt per phase is valid only while that low-side switch is on. Plan reconstruction and sampling timing in firmware.
- **The current-sense amplifier's common-mode range is not the bus voltage.** A low-side shunt sits near ground; an inline shunt sees the full phase voltage and needs a high-common-mode amplifier. Check input/output swing and offset.
- **Dead time distorts current near zero.** The loss is fixed in volts, so relative error is largest at low duty/current. Compensate or accept the flat spot; a sign(hall) or sign(current) compensation must handle zero current.
- **The Hall/commutation table is motor-specific.** A table from another motor can run backward or lock the rotor; verify with the motor unloaded and check the back-EMF/Hall alignment.
- **Bootstrap and charge pump are not the same.** A charge pump can sustain 100% duty; a bootstrap cannot. DRV8305 uses a charge pump; a bootstrap-only driver needs periodic low-side refresh.
- **The bus capacitor is part of the current loop.** A small or distant capacitor lets the phase current modulate the bus and corrupts the shunt reading; keep the loop short and use low-ESL ceramics.
- **The carrier must be a true triangle.** A `PULSE` sawtooth moves the low-side window and phase average; use the PWL carrier or a proper triangle and re-run both benches if changed.
- **The shunt valley in the 100 µs bench is not steady current.** It is an early transient value; use the gate window and phase average as the robust checkpoints, and verify current scaling on the bench with a known current.
- **The electrical frequency limits control bandwidth.** At 6000 rpm and 10 pole pairs, 20 kHz PWM gives only 20 samples per electrical cycle before ADC/sampling latency; a 10 kHz loop gives 10. Do not promise a high-bandwidth FOC loop without checking sample counts and phase delay.
- **Resolution of the current measurement is not accuracy.** Offset, gain error, shunt tolerance/TCR, PWM ripple, sample-time skew, and amplifier nonlinearity dominate at low current. Calibrate offset/gain if precision torque control matters.
- **The model is a half-bridge teaching bench, not a three-phase bridge.** It validates the shunt window, carrier, dead time, and phase-average calculation; it does not model all six switches, three-phase back-EMF, or the DRV8305's SPI/fault behavior.

---

**Next:** Lesson 25 takes the H-bridge and current-control idea into the stepper drive: chopper current regulation, microstepping, decay modes, and the step/direction interface.
