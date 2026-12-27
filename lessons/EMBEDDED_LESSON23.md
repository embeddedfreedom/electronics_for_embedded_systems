# Embedded Lesson 23 — Brushed DC Motors and H-Bridges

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


**Reference:** DRV8871, TB6612FNG, DRV8251, and discrete H-bridge MOSFET datasheets; motor datasheet (rated voltage, stall current, winding resistance and inductance, back-EMF constant, thermal resistance); application notes on brushed-DC PWM, current chopping, and recirculation; the board's motor-supply bulk capacitor and connector ratings.

**Why this lesson:** a brushed DC motor is the simplest actuator and the fastest way to learn the H-bridge contract. Firmware chooses direction, PWM duty, coast/brake mode, and current limit. The bridge sets the voltage drop, the flyback path, the body-diode behavior, and the thermal limit. A firmware bug that turns on both sides of one leg destroys the bridge; a firmware bug that assumes coast and brake are the same thing can overrun a mechanism or overvoltage the bus. The H-bridge is also the building block of the stepper and BLDC stages in the next two lessons.

---

## 1. Concept

### 1.1 The brushed motor as an electrical load

A brushed DC motor is a winding resistance $R$, a winding inductance $L$, and a back-EMF proportional to speed:

$$V=L\frac{di}{dt}+Ri+K_e\omega,$$

$$J\frac{d\omega}{dt}=K_t i-B\omega-\tau_{load}.$$

$K_e$ and $K_t$ are the same physical constant in SI units (V·s/rad and N·m/A). At standstill $\omega=0$, there is no back-EMF and the current is limited only by $R$:

$$I_{stall}=\frac{V_M}{R}.$$

For a 12 V motor with a 1.5 Ω winding, $I_{stall}=8$ A. The bridge must survive that current until the motor accelerates, or the driver's current limit must intervene. At speed, back-EMF subtracts from the applied voltage and the current falls to $I=(V_M-K_e\omega)/R$.

The winding time constant is $\tau=L/R$. For 1 mH and 5 Ω, $\tau=200\,\mu$s; for 2 mH and 1.5 Ω, $\tau=1.33$ ms. The mechanical time constant is usually much longer (tens of milliseconds or more), so firmware sees the motor as a current-controlled torque source over a single PWM period.

### 1.2 The H-bridge and its truth table

```text
             VM
             │
        ┌────┴────┐
        │         │
       S1        S3
        │         │
       M+────────M−
        │         │
       S2        S4
        │         │
       GND       GND
```

Each leg has a high-side switch and a low-side switch. Both switches in one leg must never be on together. The four operating modes are:

| Mode | S1 (M+ high) | S2 (M+ low) | S3 (M− high) | S4 (M− low) | Motor voltage | Current path |
|---|---:|---:|---:|---:|---|---|
| Forward | on | off | off | on | +VM | VM→S1→M+→winding→M−→S4→GND |
| Reverse | off | on | on | off | −VM | VM→S3→M−→winding→M+→S2→GND |
| Coast (all off) | off | off | off | off | clamped by diodes | body diodes return current to bus |
| Brake (low sides on) | off | on | off | on | 0 (shorted) | motor→S2/S4 loop |

The integrated bridge's truth table may encode these modes differently. For the **DRV8871**, IN1=1/IN2=0 is forward, IN1=0/IN2=1 is reverse, IN1=0/IN2=0 is coast, and IN1=1/IN2=1 is brake. The **TB6612FNG** has separate PWM and direction inputs and a different truth table; do not assume the two parts are pin- or code-compatible.

### 1.3 PWM ripple — the correct continuous-conduction formula

With a half-bridge or a synchronous H-bridge driving a motor at duty $D$ and switching frequency $f_{sw}$, the average motor voltage is $D V_M$. In steady continuous conduction the average winding voltage is $D V_M=RI_{avg}+K_e\omega$. During the on-time the inductor sees

$$v_{L,on}=V_M-(RI_{avg}+K_e\omega)=V_M(1-D),$$

and during the off-time it sees

$$v_{L,off}=-(RI_{avg}+K_e\omega)=-DV_M.$$

Volt-second balance gives the peak-to-peak current ripple:

$$\Delta I_{pp}=\frac{V_M D(1-D)}{L f_{sw}}.$$

At 24 V, $L=1$ mH, $f_{sw}=20$ kHz, and $D=0.5$:

$$\Delta I_{pp}=\frac{24(0.5)(0.5)}{1\times10^{-3}\times20\times10^{3}}=0.30\ \text{A}.$$

The bench's PWM deck gives 2.363 A mean, 2.211 A minimum, 2.514 A maximum: 0.303 A peak-to-peak, confirming the $(1-D)$ factor. The rougher formula $\Delta I=V_MD/(Lf_{sw})$ omits the off-time/back-EMF term; at $D=0.5$ it predicts 0.60 A, twice too large, and at high duty the error shrinks by $1/(1-D)$. Use the volt-second formula and state that it assumes continuous conduction and negligible winding-resistance change over a period.

At 10 kHz the ripple doubles to 0.60 A; at 50 kHz it falls to 0.12 A. PWM frequency is a trade between current ripple, switching loss, audible whine (above ~20 kHz is quiet for most people), and controller resolution. A 20 kHz PWM needs a timer that can produce the desired duty resolution; a 20 kHz edge-aligned PWM also produces narrow pulses at low duty that may be swallowed by the gate driver's minimum pulse width.

### 1.4 Stall current, current limit, and thermal limit

The stall current is $V_M/R$ at zero speed. The startup current is close to stall current until the rotor accelerates. A current limit must be:

- **above** the startup current needed to produce the required acceleration torque,
- **below** the bridge's peak current and the motor's demagnetization/thermal limits,
- **checked at temperature**, because winding resistance rises hot (copper +0.39%/°C) and the bridge's $R_{DS(on)}$ also rises with temperature.

The **DRV8871** has 565 mΩ total $R_{DS(on)}$ (both conducting FETs plus internal interconnect) and 3.6 A peak. At 2 A:

$$P=I^2R_{DS(on)}=(2)^2(0.565)=2.26\ \text{W}.$$

With $\theta_{JA}=25$ °C/W, the rise is $\Delta T=P\theta_{JA}=56.5$ °C. At 50 °C ambient the junction is above 100 °C before any switching loss; a small package on minimal copper may not carry 2 A continuously. The current limit protects the motor and bridge from overcurrent, but it does not remove the thermal problem: the bridge can regulate at 3 A and still overheat.

The **DRV8871** sets its current limit with an external resistor connected to ILIM; use the datasheet curve, do not guess. The **TB6612FNG** is rated 15 V maximum, 1.2 A continuous and 3.2 A peak per channel, with a separate logic supply and motor supply. Its internal MOSFETs have a higher $R_{DS(on)}$ than a discrete bridge; read the datasheet's thermal and continuous-current conditions.

### 1.5 Coast vs brake — the physics the simplified note gets wrong

In a full H-bridge with all four MOSFETs off, the motor current does **not** freewheel at a 1.4 V diode drop. The two conducting body diodes clamp the motor terminals to opposite rails:

- the low-side diode at one terminal conducts from GND into the winding,
- the high-side diode at the other terminal conducts from the winding to VM.

The winding therefore sees approximately $-(V_M+2V_f)$ plus its own $RI$ drop. Current falls quickly at high bus voltage, and the mechanical/inductive energy is **returned to the bus**. For the bench's 24 V bus, 1 mH, 5 Ω, and initial 2.4 A, the current reaches zero in 80.5 µs—faster than the naive $LI/(2V_f)=1.7$ ms estimate, because the bus voltage dominates.

In **brake** mode, both low-side switches are on and the motor is shorted through the two low-side switches:

$$L\frac{di}{dt}+(R+2R_{DS(on)})i=0,\qquad
i(t)=I_0e^{-t/\tau_{brake}},\qquad
\tau_{brake}=\frac{L}{R+2R_{DS(on)}}.$$

For 1 mH, 5 Ω, and 2×20 mΩ, $\tau=1\text{ mH}/5.04\,\Omega=198.4\,\mu$s. The bench starts at 2.400 A, gives 0.876 A at 200 µs, and 0.193 A at 500 µs; both match $2.4e^{-t/\tau}$ within measurement rounding.

So the common statement “brake stops about eight times faster than coast” is only true for a particular low-voltage freewheel path, not for an all-off full H-bridge on a 24 V bus. What matters is where the energy goes:

- **All-off coast at high bus:** body diodes return energy to the bus; current decays fast, but the bus capacitor/regulator must absorb the energy or the bus voltage rises.
- **Low-side brake:** energy dissipates in the winding and the low-side FETs; decay is set by $L/R$. The bus is not pumped up by the winding current (though a spinning motor's back-EMF drives current through the short).
- **A spinning motor** has back-EMF; at high speed, coast/BEMF and friction may dominate, and braking current depends on the difference between back-EMF and the short-circuit path. Measure both modes on the real mechanism; do not rely on the locked-rotor bench alone.
- **Bulk capacitance and supply absorption:** if the supply cannot sink current (a bench supply or a diode-isolated rail), all-off coast raises the bus. Add a clamp, brake resistor, or controlled braking if the mechanism has significant inertia.

### 1.6 Firmware-visible behavior

- **Truth table first.** Verify forward, reverse, coast, and brake with the motor disconnected, using a resistive load or a scope on the bridge outputs. Do not assume the integrated bridge's IN1/IN2 table matches another part.
- **PWM pin semantics.** Some bridges take PWM on one input and direction on the other; some take PWM on both; some use a separate PWM pin. A wrong combination can command brake when you wanted coast.
- **Current limit is not a fault flag on basic drivers.** The DRV8871 chops internally; firmware sees a lower current, not a flag. Measure motor current and bridge temperature.
- **Startup.** A brushed motor draws near stall current at zero speed. Start at low duty and ramp up, or enable the current limit. A 100% duty step can trip the supply or the bridge.
- **Direction changes.** Do not reverse at full speed. Ramp down or brake first; reversing a spinning motor can exceed the bridge's peak current and SOA.
- **Braking energy.** Coast all-off returns energy to the bus; a battery absorbs it, a bench supply may not. Brake dissipates in the bridge; check the FET current and thermal.
- **Bulk capacitor.** The motor supply capacitor is part of the PWM current loop. A small or distant capacitor lets the switching current modulate the supply and injects noise into the logic rail.

---

## 2. Hand derivation

### 2.1 Average current and PWM ripple

For a motor at low speed (back-EMF negligible), with average applied voltage $D V_M$:

$$I_{avg}=\frac{D V_M-R_{bridge}I_{avg}}{R_{winding}}
\quad\Rightarrow\quad
I_{avg}\approx\frac{D V_M-R_{bridge}I_{avg}}{R_{winding}}.$$

For 24 V, 5 Ω winding, $D=0.5$, and negligible bridge drop, $I_{avg}=12/5=2.4$ A. The bench gives 2.363 A; the 1.5% difference is the 20 mΩ switch drops, diode drop during freewheel, and ripple.

The peak-to-peak ripple is

$$\Delta I_{pp}=\frac{V_MD(1-D)}{Lf_{sw}}.$$

At 24 V, 1 mH, 20 kHz, D=0.5: 0.30 A. At D=0.6: $24(0.6)(0.4)/(1\text{mH}\times20\text{kHz})=0.288$ A. The earlier rough formula $V_MD/(Lf)$ would give 0.72 A at D=0.6—an overestimate by a factor of $1/(1-D)=2.5$.

### 2.2 Stall current and current limit

At 12 V and 1.5 Ω:

$$I_{stall}=\frac{12}{1.5}=8\ \text{A}.$$

If the bridge peak rating is 5 A, set the current limit below 5 A—say 4 A—if the mechanism can start within that torque. Check that the motor can accelerate from rest at 4 A; if not, the bridge is undersized for the mechanism, or a soft-start/current-ramp scheme is needed. A current limit of 3 A for a 2 A continuous motor is conservative but may stall a high-inertia load.

### 2.3 Brake decay

For $L=1$ mH, $R=5\,\Omega$, two switch resistances 20 mΩ each:

$$\tau_{brake}=\frac{1\times10^{-3}}{5+0.04}=198.4\ \mu\text{s}.$$

At $t=200\,\mu$s: $i=2.4e^{-200/198.4}=0.876$ A. At $t=500\,\mu$s: $i=2.4e^{-500/198.4}=0.193$ A. To reach 10% of 2.4 A (0.24 A): $t=\tau\ln(10)=198.4\times2.303=457\,\mu$s. The bench's 500 µs point is just past 10% decay.

### 2.4 Coast decay through the body diodes

With both terminals clamped to the bus rails, the winding voltage is approximately

$$L\frac{di}{dt}\approx-(V_M+2V_f+Ri).$$

The initial slope at $V_M=24$ V, $V_f\approx0.3$ V in the bench model, $R=5\,\Omega$, $i=2.4$ A is

$$\frac{di}{dt}\approx-\frac{24+0.6+12}{1\text{ mH}}=-36{,}600\ \text{A/s}=-36.6\ \text{A/ms}.$$

A crude linear estimate to zero is $2.4/36.6\approx66$ µs; the exact diode/switch bench gives 80.5 µs. The old $LI/(2V_f)=1\text{ mH}\times2.4/1.4=1.71$ ms estimate assumes both diodes are in series with the winding and no bus voltage—an incorrect topology for an all-off full H-bridge.

### 2.5 Conduction loss and temperature

For the DRV8871 at 2 A:

$$P=I^2R=(2)^2(0.565)=2.26\ \text{W}.$$

At 25 °C/W:

$$\Delta T=2.26\times25=56.5^\circ\text{C}.$$

At 50 °C ambient, $T_J\approx106.5^\circ\text{C}$ before switching and quiescent losses. Check the package's derating and the actual copper area; a SOT-23 or small QFN on a minimal pad may exceed its rating. The TB6612FNG and discrete bridges have their own $R_{DS(on)}$ and thermal path; compute with the actual part.

### 2.6 Reverse and dynamic braking energy

If a spinning motor with inertia $J$ and speed $\omega$ is braked, its kinetic energy is

$$E=\frac{1}{2}J\omega^2.$$

That energy must go into the winding/switch losses, the bus capacitor, or a brake resistor. If the supply cannot sink current and there is no clamp, the bus voltage rises by

$$\Delta V\approx\frac{E}{C_{bus}V_{bus}}$$

for a large capacitor. Example: $J=10^{-4}$ kg·m² at 3000 rpm ($\omega=314$ rad/s): $E=0.5\times10^{-4}\times314^2=4.9$ J. A 1000 µF, 24 V bus cannot absorb 4.9 J without a huge voltage rise; a brake chopper or resistor is required. This is why industrial drives have a DC-link brake chopper.

---

## 3. Worked numerical example

**Example 23.1 — 24 V brushed motor on an H-bridge.** The motor is 24 V nominal, $L=1$ mH, $R=5\,\Omega$; the bridge uses 20 mΩ switches and runs at 20 kHz, 50% duty. The bus is 24 V with a 100 µF capacitor.

1. **Average current and ripple:** at zero back-EMF, $I_{avg}\approx 0.5(24)/5=2.4$ A. The continuous-conduction ripple is $24(0.5)(0.5)/(1\text{ mH}\times20\text{ kHz})=0.30$ A peak-to-peak. The bench's last period gives 2.363 A mean, 2.211 A min, 2.514 A max (0.303 A pp), and average motor voltage 11.868 V. The small drop from 12 V is the switch/diode drop.
2. **Stall and current limit:** if the same motor is 12 V with 1.5 Ω winding, stall current is 8 A. A bridge rated 5 A peak needs a current limit of about 4 A with thermal margin; a 3 A limit may be safer thermally but must still start the load.
3. **Brake:** with both low sides on, $\tau=1\text{ mH}/(5+0.04)=198.4\,\mu$s; current at 200 µs is 0.876 A and at 500 µs is 0.193 A. The bench matches both points.
4. **Coast:** with all four switches off, the body diodes clamp the winding to the 24 V bus. The bench current falls from 2.4 A to zero in 80.5 µs and returns energy to the bus; the old 1.7 ms $LI/(2V_f)$ estimate is not valid for this topology.
5. **Thermal:** a DRV8871 with 565 mΩ total at 2 A dissipates 2.26 W; at 25 °C/W junction rise is 56.5 °C. At 50 °C ambient this is already over 100 °C before switching loss; reduce continuous current, add copper, or choose a lower-$R_{DS(on)}$ bridge.
6. **Braking energy:** a 10⁻⁴ kg·m² rotor at 3000 rpm has about 4.9 J; a 1000 µF/24 V capacitor absorbs only about $0.5C(V^2)$ to a small voltage rise before overvoltage. Add a clamp/brake resistor if the mechanism can back-drive the bus.

---

## 4. Circuit

### 4.1 H-bridge PWM bench

**Netlist (`../embedded_sim/lesson23_hbridge_pwm.cir`):**

```ngspice
* Lesson 23: H-bridge PWM, 24 V, 1 mH / 5 ohm motor, 20 kHz, D = 0.5
Vbus bus 0 DC 24
Cbus bus 0 100u
Vsense a ma 0
Lm ma m1 1m
Rm m1 b 5
S1 bus a g1 0 SW
S2 a 0 g2 0 SW
S3 bus b g3 0 SW
S4 b 0 g4 0 SW
D1 a bus DF
D2 0 a DF
D3 b bus DF
D4 0 b DF
Vg1 g1 0 PULSE(0 10 0 50n 50n 25u 50u)
Vg2 g2 0 DC 0
Vg3 g3 0 DC 0
Vg4 g4 0 DC 10
.model SW SW(Ron=20m Roff=1Meg Vt=2.5 Vh=0)
.model DF D(Is=1e-9 N=0.5 Rs=10m)
.control
tran 100n 4m
setplot tran1
wrdata lesson23_hbridge_pwm.txt v(a) v(b) i(Vsense) v(g1)
.endc
.end
```

![Schematic — Lesson 23: H-bridge PWM, 24 V, 1 mH / 5 ohm motor, 20 kHz, D = 0.5](../figures/lesson-23-h-bridge-pwm-24-v-1-mh-5-ohm-motor-20-khz-d-0-5.png)

![Waveform — Lesson 23: H-bridge PWM, 24 V, 1 mH / 5 ohm motor, 20 kHz, D = 0.5](../graphs/lesson23_hbridge_pwm.png)

S1 is the high-side PWM switch on the M+ side, S4 is the low-side switch on the M− side, and S2/S3 are off. During the off-time, S1 opens and the motor current freewheels through D2 and S4; the bridge does not use synchronous low-side PWM in this bench. The motor model is a 1 mH inductor (with a 0 V series sense source) plus a 5 Ω resistor. The data file has `time, v(a), time, v(b), time, i(Vsense), time, v(g1)`—four vectors, so voltages are columns 1 and 3 and current is column 5 (0-based).

### 4.2 Brake bench

**Netlist (`../embedded_sim/lesson23_brake.cir`):**

```ngspice
* Lesson 23: H-bridge brake, both low-side switches on, initial 2.4 A
Vsense a ma 0
Lm ma m1 1m ic=2.4
Rm m1 b 5
S2 a 0 g2 0 SW
S4 b 0 g4 0 SW
Vg2 g2 0 DC 10
Vg4 g4 0 DC 10
.model SW SW(Ron=20m Roff=1Meg Vt=2.5 Vh=0)
.control
tran 1u 500u uic
setplot tran1
wrdata lesson23_brake.txt v(a) v(b) i(Vsense)
.endc
.end
```

![Schematic — Lesson 23: H-bridge brake, both low-side switches on, initial 2.4 A](../figures/lesson-23-h-bridge-brake-both-low-side-switches-on-initial-2.png)

![Waveform — Lesson 23: H-bridge brake, both low-side switches on, initial 2.4 A](../graphs/lesson23_brake.png)

The two low-side switches short the motor; the initial winding current is 2.4 A. The loop resistance is 5 Ω winding + 2×20 mΩ switches, and `uic` starts the inductor at 2.4 A. The data file has three vectors; current is column 5 (0-based). The bench gives 2.400 A at 0, 1.450 A at 100 µs, 0.876 A at 200 µs, 0.529 A at 300 µs, and 0.193 A at 500 µs.

### 4.3 Coast bench

**Netlist (`../embedded_sim/lesson23_coast.cir`):**

```ngspice
* Lesson 23: H-bridge coast (all switches off), initial 2.4 A
* 24 V bus, 1 mH / 5 ohm motor, body diodes return current to the bus
Vbus bus 0 DC 24
Cbus bus 0 100u ic=24
Lm a m1 1m ic=2.4
Rm m1 b 5
D1 a bus DF
D2 0 a DF
D3 b bus DF
D4 0 b DF
.model DF D(Is=1e-9 N=0.5 Rs=10m)
.control
tran 1u 500u uic
setplot tran1
wrdata lesson23_coast.txt v(bus) v(a) v(b) i(Lm)
.endc
.end
```

![Schematic — Lesson 23: H-bridge coast (all switches off), initial 2.4 A](../figures/lesson-23-h-bridge-coast-all-switches-off-initial-2-4-a.png)

![Waveform — Lesson 23: H-bridge coast (all switches off), initial 2.4 A](../graphs/lesson23_coast.png)

All four switches are off; only the four body diodes remain. The winding current enters at a and leaves at b, so D2 clamps a near ground (about −0.30 V) and D3 clamps b near the bus (about 24.30 V). The winding sees approximately −24.6 V, plus its $RI$ drop, and the current reaches zero at 80.5 µs. The `Vbus` capacitor is 100 µF with `ic=24`; the returned energy raises the bus slightly if the source is not ideal. Data file columns are `time, v(bus), time, v(a), time, v(b), time, i(Lm)`; current is column 7 (0-based).

### 4.4 Integrated bridge and layout

```text
VM ── bulk capacitor (close to bridge) ── bridge VM pins
 │                                         │
 ├── 100 nF–1 µF ceramic                  ├── motor outputs M+, M−
 ├── 10–100 µF bulk (low ESR)              ├── current-sense/shunt if present
 │                                         └── thermal copper pad
GND ─────────────────────────────────────── bridge GND/thermal pad
logic 3.3 V ── driver logic pins; separate from motor supply return
```

- Put the bulk capacitor and a small ceramic capacitor right at the bridge's VM/GND pins; the motor current loop is the bridge's output current plus the capacitor's ripple current.
- Keep the motor connector and flyback loop short; a long motor cable is an inductor and an antenna. Add a snubber or ferrite at the connector if the ringing is excessive.
- Connect the bridge's thermal pad to copper with vias; compute the copper area from $\theta_{JA}$ and the actual continuous current.
- Keep logic ground and motor-current return separate until the bridge's ground/thermal pad; do not route motor current through the MCU's ground plane.
- For a discrete bridge, add Schottky or fast body diodes if the MOSFETs' body diodes are slow or have high forward drop; check reverse recovery and SOA.

### 4.5 Bring-up points

1. With the motor disconnected, verify forward, reverse, coast, and brake with a resistive load and a scope; check that no leg ever has both gates on.
2. Measure PWM frequency, duty, and dead time at the bridge outputs. Check minimum pulse width at 1% and 99% duty.
3. Connect a small motor at 10% duty; measure current and speed. Ramp duty slowly.
4. Stall the motor briefly and verify the current limit; do not hold the stall. Check bridge temperature.
5. Test coast and brake from the same speed; measure stopping time and bus voltage with a scope. Verify whether the supply absorbs or sources current.
6. Reverse direction at low speed, then high speed; confirm current limit and supply behavior.
7. Check the bulk capacitor ripple and the logic rail noise at the bridge.
8. Thermal-check the bridge at rated load and maximum ambient; verify the thermal pad copper.
9. Check the motor connector and cable for arcing/ringing at turn-off; add a snubber if needed.
10. Log the truth table, PWM frequency, current limit, and stopping behavior in the bring-up record.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson23_hbridge_pwm.cir
ngspice -b lesson23_brake.cir
ngspice -b lesson23_coast.cir
```

Analyze the last PWM period:

```python
import numpy as np
d = np.loadtxt("lesson23_hbridge_pwm.txt")
t, va, vb, i = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
m = (t >= 3.95e-3) & (t < 4e-3)
print("I mean/min/max", i[m].mean(), i[m].min(), i[m].max())
print("ripple pp", i[m].max() - i[m].min())
print("average Vmotor", (va[m] - vb[m]).mean())
```

Analyze brake and coast decay:

```python
import numpy as np
d = np.loadtxt("lesson23_brake.txt")
t, i = d[:, 0], d[:, 5]
for tt in (0, 100e-6, 200e-6, 300e-6, 500e-6):
    j = np.argmin(abs(t - tt))
    print(f"brake {tt*1e6:5.0f} us  i={i[j]:.4f} A")
tau = 1e-3 / 5.04
pred = 2.4 * np.exp(-t / tau)
print("max abs error vs 198.4 us tau", np.abs(pred - i).max())

d = np.loadtxt("lesson23_coast.txt")
t, il = d[:, 0], d[:, 7]
k = np.where(il <= 0)[0][0]
print("coast zero at", t[k]*1e6, "us; i(50 us)", il[np.argmin(abs(t-50e-6))])
```

Compute hand-design numbers:

```python
V, L, R, D, f = 24, 1e-3, 5, 0.5, 20e3
print("ripple pp", V*D*(1-D)/(L*f))
print("avg current (no BEMF)", D*V/R)
print("stall 12V/1.5ohm", 12/1.5, "A")
print("brake tau us", L/(R+0.04)*1e6)
```

The `wrdata` column rule matters: the PWM file has four vectors (`v(a)`, `v(b)`, `i(Vsense)`, `v(g1)`), so current is column 5; the brake file has three vectors so current is column 5; the coast file has four vectors so `i(Lm)` is column 7. The first line of each data file is not present; `np.loadtxt` reads the numeric matrix directly.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| PWM average current, 24 V, 50%, 5 Ω | 2.40 A | 2.363 A | 1.5% | Switch/diode drops and ripple |
| PWM ripple peak-to-peak | 0.300 A | 0.303 A | 1% | Correct $D(1-D)$ volt-second formula |
| Average motor voltage, 50% duty | 12.00 V | 11.868 V | 1.1% | Bridge drops |
| Brake current at 100 µs | 1.450 A | 1.450 A | <0.1% | $2.4e^{-t/198.4\mu}$ |
| Brake current at 200 µs | 0.876 A | 0.876 A | <0.1% | Same |
| Brake current at 500 µs | 0.193 A | 0.193 A | <0.1% | Same |
| Coast zero crossing | 66 µs linear estimate | 80.5 µs | 18% | Diode/switch/Ri nonlinearity |
| Old coast estimate $LI/(2V_f)$ | 1.71 ms | 80.5 µs | 21× | Wrong topology: bus clamps winding |
| DRV8871 loss at 2 A | 2.26 W | — | — | $I^2R$ with 565 mΩ |
| DRV8871 rise at 25 °C/W | 56.5 °C | — | — | $P\theta_{JA}$ |
| Stall current, 12 V / 1.5 Ω | 8 A | — | — | $V/R$ |
| Current limit for 5 A peak bridge | 4 A suggested | — | — | Must start load; verify thermally |

The bench confirms the corrected ripple formula and the brake time constant. The coast bench is the important correction to the simplified reference note: an all-off full H-bridge returns current to the bus through two body diodes, so the decay is governed by the bus voltage, not by two 0.7 V drops alone.

---

## 7. Numericals to solve

1. **PWM ripple and average.** A 24 V, 2 mH, 3 Ω motor is driven at 20 kHz, 60% duty, locked rotor. What is the peak-to-peak current ripple with the continuous-conduction volt-second formula? What is the average current? What does the rough $V_MD/(Lf)$ formula give, and why is it wrong?
2. **Stall and current limit.** A 12 V motor has a 1.5 Ω winding. What is the stall current? If the bridge's peak rating is 5 A, what current limit would you set? What assumption about the load must you check?
3. **Brake and coast.** A 1 mH motor carries 3 A. How long does it take to decay to 10% in brake (5 Ω winding, 20 mΩ per switch) and in all-off coast on a 24 V bus (body diodes, neglect R for the first estimate)? Which is faster, and where does the energy go?
4. **Bridge thermal.** A bridge has 565 mΩ total resistance and carries 2 A. What is the conduction loss? At 25 °C/W, what is the temperature rise? Will it survive 50 °C ambient at 2 A continuous?
5. **PWM frequency.** A 16 kHz PWM has 0.6 A ripple at 50% duty. What is the ripple at 25 kHz? At 10 kHz? Assume the same motor and bus.
6. **Brake resistor.** A 10⁻⁴ kg·m² rotor at 3000 rpm is braked. What is its kinetic energy? If a 1000 µF, 24 V bus must absorb 80% of it, what voltage rise is required? Is a brake chopper needed?
7. **Current-sense scaling.** A 10 mΩ shunt with a gain of 20 feeds a 3.3 V, 12-bit ADC. What is the current per LSB and full-scale current? What shunt/gain gives ±10 A with 3.3 V full scale?
8. **Direction reversal.** A motor is spinning at 3000 rpm with $K_e=0.05$ V·s/rad. The H-bridge reverses the voltage from +24 V to −24 V. What is the initial current with a 5 Ω winding? Why is a full-speed reversal dangerous?

**Selected checks:**

- (1) Correct $\Delta I=24(0.6)(0.4)/(2\text{ mH}\times20\text{ kHz})=0.144$ A; average $I=14.4/3=4.8$ A. Rough formula gives $24(0.6)/(2\text{ mH}\times20\text{ kHz})=0.36$ A, a factor $1/(1-D)=2.5$ too high because it ignores the off-time/back-EMF term.
- (2) $I_{stall}=8$ A; set 4 A if the load can accelerate at 4 A and the bridge has margin below 5 A peak; verify thermal and stall torque.
- (3) Brake $\tau=1\text{ mH}/(5.04)=0.198$ ms; 10% time $0.457$ ms. All-off coast: $L I/(V_M)\approx1\text{ mH}\times3/24=0.125$ ms linear, plus diode/resistance effects; it returns energy to the bus. Brake dissipates in winding/switches; coast returns to bus.
- (4) 2.26 W; 56.5 °C rise; at 50 °C ambient junction ~106.5 °C before switching loss—likely marginal or unacceptable depending on the part's rating and copper.
- (5) Ripple scales as $1/f$: 0.384 A at 25 kHz, 0.96 A at 10 kHz.
- (6) $E=0.5(10^{-4})(314)^2=4.9$ J; 80% is 3.9 J; for 1000 µF at 24 V, $V_{new}=\sqrt{V^2+2E/C}=\sqrt{576+7800}=91.5$ V—far above a 24 V bus, so a brake chopper/resistor or a much larger capacitor is required.
- (7) $V_{LSB}=3.3/4096=0.806$ mV; current per LSB $=0.806\text{ mV}/(0.01\times20)=4.03$ mA; full-scale $=3.3/(0.2)=16.5$ A. For ±10 A (20 A span), choose $R_{sh}G=3.3/20=0.165$ V/A, e.g. 8.2 mΩ × 20 = 0.164 V/A.
- (8) At 3000 rpm, $\omega=314$ rad/s, back-EMF $=0.05\times314=15.7$ V. Reversing to −24 V gives initial current $(-24-15.7)/5=-7.94$ A (plus transient), far above normal running current; the bridge must absorb it or current-limit immediately. Ramp down/brake before reversing.

---

## Errata and traps

- **The PWM ripple formula needs $(1-D)$.** $\Delta I=V_MD(1-D)/(Lf_{sw})$ is the continuous-conduction volt-second result; $V_MD/(Lf)$ overestimates by $1/(1-D)$ and is twice too large at 50% duty. The bench gives 0.303 A at D=0.5, matching 0.30 A.
- **All-off coast in a full H-bridge returns current to the bus.** The body diodes clamp the winding to opposite rails, so the decay is roughly $V_M$-driven, not a 1.4 V diode-drop freewheel. The bench reaches zero in 80.5 µs at 24 V, not 1.7 ms. Check bus overvoltage and supply sink capability.
- **Brake is not always faster than coast.** With the low sides on, decay is $L/(R+2R_{DS(on)})\approx0.2$ ms for the bench; all-off coast at 24 V is ~0.08 ms in the same bench. On a real spinning motor with back-EMF and a real bus, measure both; the energy path matters.
- **Shoot-through is not a firmware delay.** Use a driver with shoot-through protection and dead time; if both switches in a leg conduct, the current is limited only by the bridge and supply.
- **Current limit is not a thermal limit.** The bridge can regulate at 3 A and overheat; check $I^2R_{DS(on)}$, $\theta_{JA}$, ambient, and copper area.
- **Stall current is the startup current.** At zero speed there is no back-EMF; the bridge must survive $V/R$ until the rotor accelerates or the current limit intervenes.
- **Braking can overvoltage the bus.** A battery absorbs energy; a bench supply may not. Add a clamp, brake resistor, or brake chopper for high-inertia loads.
- **A reverse at full speed can destroy the bridge.** The initial current is set by supply plus back-EMF, not by the PWM duty. Ramp down or brake before changing direction.
- **The truth table is part-specific.** DRV8871 IN1/IN2 and TB6612FNG PWM/IN1/IN2 are not interchangeable. Verify with a resistive load before connecting a motor.
- **The motor supply capacitor is part of the current loop.** Place bulk and ceramic capacitors at the bridge; a distant capacitor lets motor current modulate the logic supply.
- **The DRV8871's ILIM resistor is not a software register.** Select it from the datasheet curve for the actual motor and thermal budget; check the tolerance and temperature behavior.
- **The bench models a locked rotor and ideal bus.** It does not include back-EMF, mechanical inertia, brush noise, or supply sinking. Use it for the electrical mechanism, then verify the mechanism on the bench with a current probe and a bus-voltage scope.

---

**Next:** Lesson 24 expands the half-bridge into a three-phase inverter: six-step commutation, center-aligned PWM, low-side shunt sampling windows, phase-current reconstruction, and the DRV8305-class driver.
