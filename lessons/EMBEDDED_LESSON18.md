# Embedded Lesson 18 — Relays, Low-Side Gate Drive, and Inductive Loads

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


**Reference:** the MOSFET datasheet (Qg, Ciss, Coss, Crss, SOA, RdsOn, thermal); the relay/contactor coil datasheet; ON Semiconductor, *MOSFET Gate Drive* and *Understanding MOSFET Data Sheets*; IEC 61810 (relays) and IEC 60947 (contactors).

**Why this lesson:** an inductive load stores energy in its magnetic field. When you interrupt the current, the inductor insists on keeping it flowing, and the voltage rises until something breaks down. A relay coil, a solenoid, a motor winding, and a contactor all do this. The low-side MOSFET is the usual switch; the gate drive, the flyback path, and the thermal design decide whether it survives. This lesson covers the coil, the gate, the clamp, and the switching loss.

---

## 1. Concept

### 1.1 The inductive load

A relay coil or solenoid is an inductor with resistance:

$V=L\frac{di}{dt}+iR.$

When the switch closes, the current rises exponentially:

$i(t)=\frac{V}{R}\left(1-e^{-tR/L}\right).$

The time constant is

$\tau=\frac{L}{R}.$

For a 24 V, 24 Ω, 10 mH coil:

$I_{final}=\frac{24}{24}=1\,\text{A},\qquad \tau=\frac{10\,\text{mH}}{24\,\Omega}=0.417\,\text{ms}.$

The current reaches 95% of final in $3\tau=1.25\,\text{ms}$ and 99% in $4.6\tau=1.92\,\text{ms}$. A relay datasheet specifies a must-operate voltage and a maximum operate time; the coil's $L/R$ and the drive circuit determine whether the relay pulls in reliably.

The stored energy is

$E=\frac{1}{2}LI^2.$

For 10 mH at 1 A:

$E=\frac{1}{2}(0.01)(1)^2=5\,\text{mJ}.$

That is small compared with a capacitor's energy, but it is delivered in a short pulse and can produce a large voltage.

### 1.2 Flyback

When the switch opens, the inductor current cannot change instantaneously. Without a clamp, the voltage rises until the switch's parasitic capacitance, the coil's capacitance, or the switch's breakdown absorbs the energy. The resulting voltage can be hundreds or thousands of volts. The switch's safe operating area (SOA) is quickly exceeded.

A flyback diode provides a path for the current:

```text
Vcc ── coil ── drain
                 │
                switch
                 │
                0
```

The diode is connected from the drain (cathode) to Vcc (anode) so that it is reverse-biased during on-time and forward-biased during turn-off. The coil current circulates through the diode and the coil:

$V_{drain}=V_{cc}+V_F.$

For a 24 V supply and a 0.7 V diode, the drain rises to about 24.7 V—safe for a 40 V or 60 V MOSFET. The current decays with

$i(t)=I_0e^{-tR/L},$

where $R$ is the coil resistance plus the diode's dynamic resistance. The decay time to 10% is

$t=\frac{L}{R}\ln(10)=2.303\tau.$

For $\tau=0.417\,\text{ms}$:

$t=0.960\,\text{ms}.$

The bench gives 0.922 ms, close to the estimate.

The diode must be rated for the coil current and the reverse voltage. A 1 A, 100 V Schottky is common for a 24 V coil. The diode's forward drop adds to the drain voltage; a Schottky's lower drop is better for the switch, but its reverse leakage and capacitance matter in some circuits.

### 1.3 Zener clamp

A Zener diode in series with the flyback diode, or a TVS from drain to ground, clamps at a higher voltage and dissipates the energy faster:

$V_{drain}=V_{cc}+V_Z.$

For $V_Z=36\,\text{V}$ and $V_{cc}=24\,\text{V}$, the drain clamps at 60 V. The current decays with

$\frac{di}{dt}=-\frac{V_Z}{L}.$

The decay time from $I_0$ to $I_1$ is

$t=\frac{L(I_0-I_1)}{V_Z}.$

For 1 A to 0.1 A with $V_Z=36\,\text{V}$ and $L=10\,\text{mH}$:

$t=\frac{(0.01)(0.9)}{36}=0.25\,\text{ms}.$

The bench gives 0.1825 ms because the Zener voltage falls as the current decreases and the coil resistance also helps. The Zener clamp is faster than a simple diode, at the cost of a higher drain voltage and a higher peak power in the clamp.

The Zener's peak power is

$P_{pk}=V_Z I_0.$

For 36 V and 1 A, that is 36 W. The pulse is short, but the Zener's surge rating and thermal impedance must be checked. A 1 W Zener is not a 36 W pulse absorber unless the datasheet says so.

### 1.4 Low-side gate drive

A low-side MOSFET is the usual switch:

```text
Vcc ── load ── drain
                 │
                MOSFET
                 │ source
                0
```

The gate is driven relative to the source, which is at ground. The gate drive must supply the gate charge:

$Q_g=\int i_g\,dt.$

The gate current is

$i_g=\frac{V_{drive}-V_{gate}}{R_g}.$

The switching time is approximately

$t_{sw}\approx\frac{Q_g}{i_g}=\frac{Q_gR_g}{V_{drive}-V_{plateau}}.$

For a 1.1 nF input capacitance and a 10 V drive, the gate charge is about

$Q_g\approx C_{iss}V=11\,\text{nC}.$

With $R_g=10\,\Omega$ and a 10 V drive:

$i_g\approx\frac{10}{10}=1\,\text{A}$ initially, and the 10–90% gate rise is about

$t\approx2.2R_gC_{iss}=2.2(10)(1.1\,\text{nF})=24.2\,\text{ns}.$

The bench's drain-voltage fall is 2.7 ns—faster than the gate RC estimate because the MOSFET's gain and the Miller plateau make the drain switch before the gate reaches its final value. The 100 Ω gate resistor gives 25.9 ns, about 10× slower, consistent with the resistor ratio.

The gate resistor has three jobs:

1. **Limit the gate current** to the driver's rating and the gate's absolute maximum.
2. **Damp the gate loop** to prevent ringing from the gate inductance and the MOSFET's capacitance.
3. **Control the switching speed** to trade off EMI, switching loss, and voltage overshoot.

A gate resistor that is too small causes ringing and EMI; too large causes slow switching and high loss. The datasheet's gate-charge curve and the driver's source/sink current are the starting point.

### 1.5 Miller plateau and dv/dt

During turn-on, the drain voltage falls while the gate voltage sits on a plateau. The gate current charges the gate-drain capacitance:

$i_g=C_{gd}\frac{dv_{ds}}{dt}.$

The drain's $dv/dt$ is

$\frac{dv_{ds}}{dt}=\frac{i_g}{C_{gd}}.$

A faster $dv/dt$ couples noise into the gate and the source through $C_{gd}$ and the common source inductance. It also creates a displacement current in the load and the parasitic capacitance. The gate resistor and the driver's current set the $dv/dt$; the layout's common-source inductance sets how much of it feeds back.

### 1.6 Switching loss

The switching loss is approximately

$P_{sw}=\frac{1}{2}V_{ds}I_d(t_r+t_f)f_{sw}$

for a resistive load, or the integral of $v_{ds}i_d$ for an inductive load. The turn-off loss can dominate because the current stays high while the voltage rises.

For 24 V, 1 A, $t_r=2.7\,\text{ns}$, $t_f=275\,\text{ns}$, and $f=250\,\text{Hz}$:

$E_{on}\approx\frac{1}{2}(24)(1)(2.7\,\text{ns})=32.4\,\text{nJ},$

$E_{off}\approx\frac{1}{2}(24)(1)(275\,\text{ns})=3.30\,\mu\text{J},$

$P_{sw}=(32.4\,\text{nJ}+3.30\,\mu\text{J})(250)=0.83\,\text{mW}.$

At 20 kHz, the same energies give 66.6 mW. The turn-off dominates because the drain voltage rises slowly while the current is still near 1 A.

The conduction loss is

$P_{cond}=I^2R_{DS(on)}D.$

For 1 A, 50 mΩ, and a 50% duty:

$P_{cond}=(1)^2(0.05)(0.5)=25\,\text{mW}.$

The coil's own resistance dissipates

$P_{coil}=I^2R=24\,\text{W},$

which is the dominant heat source. The MOSFET's 25 mW is small in comparison, but the coil's heat must be removed from the enclosure.

### 1.7 Thermal

The MOSFET junction temperature is

$T_J=T_A+P\theta_{JA}.$

For 25 mW and a 100 °C/W package, the rise is 2.5 °C—negligible. For a 10 A load with 50 mΩ and 100% duty, the conduction loss is 5 W, and the same package rises 500 °C—impossible. The thermal design must use the actual current, duty, and $R_{DS(on)}$ at the junction temperature.

The coil's thermal design is separate. A 24 W coil in a small enclosure can raise the internal temperature by tens of degrees. The relay's must-operate voltage and the coil's insulation class depend on temperature. Check the coil's continuous thermal rating, not just its pickup voltage.

### 1.8 Relay versus MOSFET versus solid-state relay

A mechanical relay provides galvanic isolation, low on-resistance, and high overload tolerance, but it has a finite contact life, contact bounce, and a coil that draws power. A MOSFET provides fast switching, no moving parts, and easy current limiting, but it needs a gate drive, a flyback path, and thermal design. A solid-state relay (SSR) packages the MOSFET/thyristor and the isolation, but its on-state voltage and leakage current may be higher than a mechanical contact.

The choice depends on the load, the switching frequency, the isolation requirement, and the environment. A relay is often the right choice for a mains load switched a few times per minute; a MOSFET is better for PWM or high cycle count.

---

## 2. Hand derivation

### 2.1 Coil current and energy

For $V=24\,\text{V}$, $R=24\,\Omega$, $L=10\,\text{mH}$:

$I_{final}=1\,\text{A},\qquad \tau=0.417\,\text{ms}.$

After 2 ms:

$i=1\left(1-e^{-2/0.417}\right)=0.992\,\text{A}.$

The bench's current at turn-off is 0.989 A, consistent with the model's resistance and the finite on-time.

The stored energy is

$E=\frac{1}{2}(0.01)(1)^2=5\,\text{mJ}.$

### 2.2 Flyback decay

With a diode clamp at $V_{cc}+V_F$:

$i(t)=I_0e^{-tR/L}.$

The time to 0.1 A:

$t=0.417\,\text{ms}\times\ln(10)=0.960\,\text{ms}.$

The bench gives 0.922 ms. The difference is the diode's dynamic resistance and the coil's nonlinearity.

With a 36 V Zener:

$\frac{di}{dt}=-\frac{V_Z}{L}=-\frac{36}{0.01}=-3600\,\text{A/s}.$

The time to fall from 1 A to 0.1 A:

$t=\frac{0.9}{3600}=0.25\,\text{ms}.$

The bench gives 0.1825 ms because the Zener voltage is not constant and the coil resistance contributes. The Zener clamp is about 5× faster than the diode clamp.

### 2.3 Gate charge and drive current

For $C_{iss}=1.1\,\text{nF}$ and $V_{drive}=10\,\text{V}$:

$Q_g\approx C_{iss}V=11\,\text{nC}.$

The average gate-drive power at $f=250\,\text{Hz}$:

$P_{gate}=Q_gV_{drive}f=(11\,\text{nC})(10)(250)=27.5\,\mu\text{W}.$

At 20 kHz:

$P_{gate}=2.2\,\text{mW}.$

The peak gate current with $R_g=10\,\Omega$ is about 1 A; with 100 Ω, 100 mA. The driver must supply the peak current without drooping, and the gate resistor must dissipate the pulse energy. The average power in the gate resistor is the same as the gate-drive power (the energy is dissipated in the resistor and the gate's internal resistance).

### 2.4 Switching times

The gate RC time constant is

$\tau_g=R_gC_{iss}.$

For 10 Ω and 1.1 nF:

$\tau_g=11\,\text{ns}.$

The 10–90% gate rise is about $2.2\tau_g=24.2\,\text{ns}.$ The drain fall is faster because the MOSFET's transconductance and the Miller effect make the drain move while the gate is on the plateau. The bench's 2.7 ns is plausible for a small MOSFET with a 10 Ω gate resistor; the exact number depends on the model's $C_{gd}$ and transconductance.

With 100 Ω:

$\tau_g=110\,\text{ns},$

and the drain fall is 25.9 ns. The 10× resistor gives a 9.6× slower fall—close to the expected scaling.

### 2.5 Switching loss

For the inductive load, the turn-off voltage rises while the current is still near 1 A. The energy is

$E_{off}=\int v_{ds}i_d\,dt.$

A triangular approximation with 24 V, 1 A, and 275 ns:

$E_{off}\approx\frac{1}{2}(24)(1)(275\,\text{ns})=3.3\,\mu\text{J}.$

At 250 Hz:

$P_{off}=0.825\,\text{mW}.$

At 20 kHz:

$P_{off}=66\,\text{mW}.$

The turn-on energy is much smaller because the drain fall is 2.7 ns. If the gate resistor is increased to 100 Ω, the turn-on fall becomes 25.9 ns, and the turn-on energy rises by about 10×—still small compared with the turn-off.

### 2.6 Thermal

For a 1 A load, 50 mΩ, 50% duty:

$P_{cond}=25\,\text{mW}.$

A SOT-23 with 250 °C/W rises 6.25 °C. A 10 A load with the same MOSFET and 100% duty:

$P_{cond}=100(0.05)=5\,\text{W},$

which would destroy the SOT-23. Use a larger package, a lower $R_{DS(on)}$, or a heatsink. The MOSFET's $R_{DS(on)}$ rises with temperature—check the normalized curve at 125 °C.

### 2.7 Coil thermal

The coil's 24 W is dissipated in its own resistance. A 24 V, 24 Ω coil is a 24 W heater. The relay's coil insulation class (e.g., Class B, 130 °C) and the enclosure's thermal resistance set the allowable ambient. A 24 W coil in a 20 °C/W enclosure raises the internal temperature by 480 °C—impossible without ventilation or a lower-power coil. Most relay coils are hundreds of ohms, not 24 Ω; the 24 Ω example is a contactor or solenoid, not a small signal relay.

---

## 3. Worked numerical example

### 3.1 24 V, 1 A, 10 mH coil

**Given:** $V_{cc}=24\,\text{V}$, $R_{coil}=24\,\Omega$, $L=10\,\text{mH}$, on-time 2 ms, period 4 ms, MOSFET $R_{DS(on)}=50\,\text{m}\Omega$, $C_{iss}=1.1\,\text{nF}$, $C_{gd}=100\,\text{pF}$.

| Quantity | Hand | Simulation | Notes |
|---|---:|---:|---|
| Final coil current | 1.00 A | 0.989 A | $V/R$ |
| Time constant | 0.417 ms | — | $L/R$ |
| Stored energy | 5.0 mJ | — | $\frac{1}{2}LI^2$ |
| Diode clamp peak | 24.7 V | 24.41 V | $V_{cc}+V_F$ |
| Diode decay to 0.1 A | 0.960 ms | 0.922 ms | $2.303L/R$ |
| Zener clamp peak | 60 V | 61.50 V | $V_{cc}+V_Z$ |
| Zener decay to 0.1 A | 0.25 ms | 0.1825 ms | $L\Delta I/V_Z$ |
| Gate charge | 11 nC | — | $C_{iss}V$ |
| Gate drive power, 250 Hz | 27.5 µW | — | $Q_gVf$ |
| Turn-on, 10 Ω | 24 ns (gate RC) | 2.7 ns (drain) | Miller |
| Turn-on, 100 Ω | 242 ns (gate RC) | 25.9 ns (drain) | 10× resistor |
| Turn-off, 10 Ω | — | 274.6 ns | Load-dominated |
| Turn-off, 100 Ω | — | 181.8 ns | Load-dominated |
| Conduction loss, 50% duty | 25 mW | — | $I^2R_{ds}D$ |
| Turn-off loss, 250 Hz | 0.83 mW | — | $E_{off}f$ |
| Coil power | 24 W | — | $I^2R$ |

The diode clamp's peak is 24.41 V, not 24.7 V, because the diode model's forward drop at 1 A is about 0.41 V. The Zener clamp's peak is 61.5 V, about 1.5 V above the ideal 60 V because the Zener's dynamic resistance and the coil's voltage add.

### 3.2 Gate resistor comparison

`lesson18_gate_edge.cir` and `lesson18_gate_edge_slow.cir` use a short pulse to isolate the gate edge. The drain-voltage fall times are:

| Gate resistor | Turn-on 10–90% | Turn-off 10–90% |
|---:|---:|---:|
| 10 Ω | 2.7 ns | 274.6 ns |
| 100 Ω | 25.9 ns | 181.8 ns |

The turn-on is 9.6× slower with the 100 Ω resistor, close to the 10× resistance ratio. The turn-off is not slower; it is slightly faster because the gate's discharge path and the load current interact differently. The turn-off is dominated by the inductive load and the diode, not by the gate RC.

The lesson: the gate resistor controls the turn-on $dv/dt$ and the turn-on loss, but the turn-off of an inductive load is dominated by the clamp and the load current. Do not assume that a larger gate resistor slows every edge equally.

### 3.3 Flyback diode versus Zener

| Clamp | Peak drain | Decay to 0.1 A | Energy path |
|---|---:|---:|---|
| Diode to Vcc | 24.41 V | 0.922 ms | Coil resistance and diode |
| 36 V Zener | 61.50 V | 0.1825 ms | Zener and coil resistance |

The diode clamp is slow but keeps the drain voltage low. The Zener clamp is fast but stresses the MOSFET's drain and the Zener's package. A 60 V MOSFET with a 36 V Zener has only 60 V across it; a 40 V MOSFET would be overstressed. Choose the clamp and the MOSFET together.

### 3.4 Thermal

The coil's 24 W dominates the thermal budget. The MOSFET's 25 mW conduction loss and 0.83 mW switching loss are negligible at 250 Hz. At 20 kHz, the switching loss rises to 66 mW, still small compared with the coil. The real thermal problem is the coil and the enclosure, not the MOSFET—unless the load current is much higher or the MOSFET is in a tiny package.

For a 10 A, 50 mΩ MOSFET at 100% duty:

$P=100(0.05)=5\,\text{W}.$

A SOT-23 at 250 °C/W rises 1250 °C; a DPAK at 50 °C/W rises 250 °C; a D2PAK on a copper pour at 20 °C/W rises 100 °C. The package and the copper are the design.

---

## 4. Circuit

### 4.1 Low-side MOSFET with flyback diode

```text
Vdd ── Lcoil ── Rcoil ── drain
                          │
                         M1
                          │ source
                          0

Dfw: anode Vdd, cathode drain
```

**Netlist (`../embedded_sim/lesson18_gate.cir`):**

```ngspice
* Lesson 18: low-side MOSFET, 24 V / 1 A / 10 mH inductive load, 10 ohm gate
Vdd vdd 0 DC 24
Vg in 0 PULSE(0 10 1u 10n 10n 2m 4m)
Rg in g 10
Cgs g 0 1n
Cgd g d 100p
Lcoil vdd n1 10m
Rcoil n1 d 24
Dfw d vdd DFW
.model DFW D(Is=1e-8 N=0.5 Rs=0.02 Cjo=100p)
M1 d g 0 0 POWER
.model POWER NMOS(Level=1 Vto=2.5 Kp=20 RD=0.05 RS=0.01)

.control
tran 20n 2.5m
setplot tran1
wrdata lesson18_gate.txt v(g) v(d) i(Lcoil)
.endc
.end
```

![Schematic — Lesson 18: low-side MOSFET, 24 V / 1 A / 10 mH inductive load, 10 ohm gate](../figures/lesson-18-low-side-mosfet-24-v-1-a-10-mh-inductive-load-10-o.png)

![Waveform — Lesson 18: low-side MOSFET, 24 V / 1 A / 10 mH inductive load, 10 ohm gate](../graphs/lesson18_gate.png)

The MOSFET model is a Level-1 NMOS with a 50 mΩ drain resistance and a 2.5 V threshold. The gate capacitors are explicit to model the Miller effect. The diode is a Schottky-like model with a 0.5 ideality factor and 20 mΩ series resistance.

### 4.2 Gate-edge detail

`lesson18_gate_edge.cir` uses a 0.5 µs pulse and a 0.1 ns time step to resolve the gate and drain edges. The 100 Ω variant is `lesson18_gate_edge_slow.cir`. The full 4 ms benches use a 50 ns step and focus on the coil current and thermal behavior.

### 4.3 Zener clamp

```ngspice
* Lesson 18: same coil with a 60 V Zener clamp
Vcc vcc 0 DC 24
Vg gate 0 PULSE(0 10 1u 10n 10n 2m 10m)
S1 d 0 gate 0 SW
.model SW SW(Ron=0.05 Roff=1e6 Vt=5 Vh=1)
Lcoil vcc n1 10m
Rcoil n1 d 24
Dz 0 d DZ
.model DZ D(Is=1e-12 N=1.5 Bv=60 Ibv=1m Rs=0.5)
```

The Zener's cathode is at the drain, its anode at ground. During on-time, the Zener is reverse-biased at 24 V, below its 60 V breakdown, so it does not conduct. During turn-off, the drain rises until the Zener breaks down and clamps the coil current. The Zener's power is the integral of $v_Z i$.

### 4.4 Practical gate-drive circuit

```text
Controller ── Rg_on ──┬── gate
                       │
                      Rg_off (optional diode)
                       │
                      source
```

A single resistor is common. A split on/off network uses a diode in parallel with a resistor so that turn-on is slow (for EMI) and turn-off is fast (for loss). The gate-source resistor (10–100 kΩ) keeps the MOSFET off when the controller is unpowered. A small gate-source capacitor can be added for noise immunity, but it slows the switching and increases the driver's peak current.

The gate loop area must be small: controller → resistor → gate → source → controller. The common-source inductance slows the switching and couples the drain current back into the gate. A Kelvin source connection or a separate source return helps.

### 4.5 Layout notes

- Put the flyback diode next to the coil and the MOSFET drain; the loop area is the high-$di/dt$ path.
- Put the gate resistor next to the MOSFET gate, not at the controller.
- Keep the gate loop and the power loop separate; they share the source node but not the current path.
- Use a ground plane under the MOSFET and the diode; the thermal pad is also the electrical drain/source.
- Provide a test point at the gate, the drain, and the coil current. A current probe on the coil is better than a shunt in the power path.
- Keep the coil's flyback current away from the logic ground; the diode's return should go to the power ground.

---

## 5. Analysis commands

```bash
ngspice -b lesson18_gate.cir
ngspice -b lesson18_gate_slow.cir
ngspice -b lesson18_gate_edge.cir
ngspice -b lesson18_gate_edge_slow.cir
ngspice -b lesson18_flyback_diode.cir
ngspice -b lesson18_flyback_zener.cir
```

Measure the coil current and clamp:

```python
import numpy as np
for fn in ("lesson18_flyback_diode.txt", "lesson18_flyback_zener.txt"):
    d = np.loadtxt(fn)
    t, vd, il = d[:, 0], d[:, 1], d[:, 3]
    print(fn, "peak drain", vd.max(), "iL at 2 ms",
          il[np.argmin(abs(t - 2e-3))])
```

Measure the gate-edge times:

```python
import numpy as np
for fn in ("lesson18_gate_edge.txt", "lesson18_gate_edge_slow.txt"):
    d = np.loadtxt(fn)
    t, vd = d[:, 0], d[:, 3]
    for t0, label in ((0.5e-6, "on"), (2.5e-6, "off")):
        m = (t > t0 - 10e-9) & (t < t0 + 400e-9)
        tm, vm = t[m], vd[m]
        lo, hi = vm.min(), vm.max()
        if label == "on":
            a = tm[np.where(vm < hi - 0.1*(hi-lo))[0][0]]
            b = tm[np.where(vm < hi - 0.9*(hi-lo))[0][0]]
        else:
            a = tm[np.where(vm > lo + 0.1*(hi-lo))[0][0]]
            b = tm[np.where(vm > lo + 0.9*(hi-lo))[0][0]]
        print(fn, label, (b - a) * 1e9, "ns")
```

> **Trap to avoid:** the flyback diode's current is not the coil current at the instant of turn-off. The diode takes over as the MOSFET turns off; the current commutes from the MOSFET to the diode. The diode's peak current is the coil current at turn-off, and its average current depends on the decay time and the switching period.

> **Trap to avoid:** a Zener clamp's power rating is not its steady-state rating. The pulse is short, but the peak power can be tens of watts. Check the surge curve and the thermal impedance.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Coil final current | 1.00 A | 0.989 A | −1.1% | Model resistance |
| Coil time constant | 0.417 ms | — | — | $L/R$ |
| Stored energy | 5.0 mJ | — | — | $\frac{1}{2}LI^2$ |
| Diode clamp peak | 24.7 V | 24.41 V | −1.2% | $V_F$ at 1 A |
| Diode decay to 0.1 A | 0.960 ms | 0.922 ms | −4.0% | Diode R, nonlinearity |
| Zener clamp peak | 60 V | 61.50 V | +2.5% | Dynamic resistance |
| Zener decay to 0.1 A | 0.25 ms | 0.1825 ms | −27% | Zener voltage falls |
| Gate charge | 11 nC | — | — | $C_{iss}V$ |
| Gate power, 250 Hz | 27.5 µW | — | — | $Q_gVf$ |
| Turn-on, 10 Ω | 24 ns (gate) | 2.7 ns (drain) | — | Miller |
| Turn-on, 100 Ω | 242 ns (gate) | 25.9 ns (drain) | — | 10× resistor |
| Turn-off, 10 Ω | — | 274.6 ns | — | Load-dominated |
| Turn-off, 100 Ω | — | 181.8 ns | — | Load-dominated |
| Conduction loss, 50% | 25 mW | — | — | $I^2R_{ds}D$ |
| Turn-off loss, 250 Hz | 0.83 mW | — | — | $E_{off}f$ |
| Coil power | 24 W | — | — | $I^2R$ |

The hand and simulation agree within a few percent for the coil current and the diode clamp. The Zener decay time is less accurate because the Zener model's voltage is current-dependent and the coil's resistance contributes. The gate-edge times are model-dependent; the ratio between the 10 Ω and 100 Ω cases is the robust result.

---

## 7. Numericals to solve

1. **Coil current.** A 12 V relay coil has 400 Ω and 20 mH. Calculate the final current, the time constant, and the current after 5 ms. Is the relay likely to pull in?

2. **Energy.** A 24 V, 1.5 A solenoid has a 50 mH inductance. Calculate the stored energy and the energy per cycle at 5 Hz. What is the average power?

3. **Flyback diode.** The solenoid in (2) uses a diode with a 0.8 V forward drop and a coil resistance of 16 Ω. Calculate the drain voltage at turn-off and the time for the current to fall to 10%.

4. **Zener clamp.** The same solenoid uses a 30 V Zener. Calculate the peak drain voltage and the decay time from 1.5 A to 0.15 A. What is the Zener's peak power?

5. **Gate charge.** A MOSFET has $Q_g=25\,\text{nC}$ at $V_{gs}=10\,\text{V}$. The driver switches at 20 kHz. Calculate the gate-drive power. If the gate resistor is 22 Ω, what is the approximate peak gate current?

6. **Switching loss.** A MOSFET switches 48 V, 5 A at 100 kHz. The turn-on time is 20 ns and the turn-off time is 50 ns. Estimate the switching loss with the triangular approximation. Is a 1 W gate driver enough?

7. **Thermal.** A MOSFET has $R_{DS(on)}=10\,\text{m}\Omega$ at 25 °C and 15 mΩ at 125 °C. It carries 8 A at 80% duty. Calculate the conduction loss at both temperatures. What package thermal resistance keeps the junction below 125 °C at 40 °C ambient?

8. **Relay versus MOSFET.** A 24 V, 2 A load is switched 10 times per minute. Compare a mechanical relay with a 50 mΩ contact and a MOSFET with 20 mΩ $R_{DS(on)}$. Which has lower conduction loss? What other factors matter?

**Selected checks:**

- (1) $I=12/400=30\,\text{mA}$; $\tau=20\,\text{mH}/400=50\,\mu\text{s}$; after 5 ms, the current is essentially 30 mA. The relay's must-operate current is usually below 30 mA; check the datasheet.
- (2) $E=0.5(0.05)(1.5)^2=56.3\,\text{mJ}$; at 5 Hz, $P=0.281\,\text{W}$.
- (3) $V_{drain}=24+0.8=24.8\,\text{V}$; $\tau=50\,\text{mH}/16=3.125\,\text{ms}$; $t=2.303(3.125)=7.20\,\text{ms}$.
- (4) $V_{drain}=24+30=54\,\text{V}$; $t=0.05(1.35)/30=2.25\,\text{ms}$; $P_{pk}=30(1.5)=45\,\text{W}$.
- (5) $P=25\,\text{nC}(10)(20\,\text{kHz})=5\,\text{mW}$; $I_{pk}\approx10/22=0.455\,\text{A}$.
- (6) $E_{on}=0.5(48)(5)(20\,\text{ns})=2.4\,\mu\text{J}$; $E_{off}=0.5(48)(5)(50\,\text{ns})=6.0\,\mu\text{J}$; $P=(8.4\,\mu\text{J})(100\,\text{kHz})=0.84\,\text{W}$. A 1 W driver is marginal; include the gate-drive and quiescent losses.
- (7) At 25 °C: $P=64(0.01)(0.8)=0.512\,\text{W}$; at 125 °C: $0.768\,\text{W}$. For 125 °C junction at 40 °C ambient and 0.768 W: $\theta_{JA}\le(125-40)/0.768=111\,^\circ\text{C/W}$.
- (8) Relay: $P=4(0.05)=0.2\,\text{W}$; MOSFET: $P=4(0.02)=0.08\,\text{W}$. The MOSFET has lower conduction loss, but the relay provides galvanic isolation and survives overloads; the MOSFET needs a gate drive, flyback, and thermal design.

---

## Errata and traps

- **An inductive load without a flyback path can destroy the switch.** The voltage rises until something breaks down. The SOA, not just the voltage rating, is the limit.
- **A flyback diode is not a “free” clamp.** It slows the current decay and can hold the relay armature in longer. A Zener or a TVS clamps faster at a higher voltage.
- **The diode's reverse voltage rating must exceed the supply plus transients.** A 40 V diode on a 24 V rail with a 10 V surge is marginal.
- **The Zener's power rating is not its pulse rating.** A 36 W peak for 0.2 ms is a pulse; check the surge curve. A 1 W Zener may not survive.
- **The gate resistor controls turn-on, not necessarily turn-off.** A single resistor slows both, but the turn-off of an inductive load is dominated by the clamp and the load current. A split on/off network gives independent control.
- **The gate charge is not the input capacitance times the drive voltage at high frequency.** The Miller charge and the plateau voltage matter. Use the datasheet's $Q_g$ curve at the actual $V_{ds}$ and $V_{gs}$.
- **The MOSFET's $R_{DS(on)}$ rises with temperature.** A 10 mΩ FET at 25 °C can be 15–20 mΩ at 125 °C. The thermal calculation must use the hot value.
- **The coil's power is the dominant heat source in a relay circuit.** A 24 V, 24 Ω coil is a 24 W heater. Check the coil's continuous rating and the enclosure's thermal resistance.
- **A relay's contact rating is not its coil rating.** The contact's voltage, current, load type (resistive, inductive, lamp), and life are separate specifications. An inductive contact load needs a snubber or a derated contact.
- **The simulation's MOSFET is a Level-1 model.** It does not capture the full SOA, the gate charge nonlinearity, or the thermal runaway. Use it for the timing and the clamp behavior, not for a reliability sign-off.
- **The simulation's diode has no reverse recovery.** A real diode's recovery adds loss and EMI. A Schottky has no minority-carrier recovery but still has capacitance.
- **The breadboard is not a gate-drive bench.** The gate loop's inductance on a breadboard can cause ringing and false turn-on. Use a ground plane and a short gate return.

---

**Next:** Lesson 19 moves from power switching to digital interfaces: push-pull versus open-drain, I²C bus capacitance, SPI damping, level translation, and protection.
