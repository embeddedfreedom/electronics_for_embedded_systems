# Embedded Lesson 11 — Power Input, Protection, and Hot-Plug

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


**Reference:** IEC 61000-4-5 (surge), IEC 61000-4-2 (ESD), IEC 62368-1 (safety), TVS and fuse datasheets, connector ratings, and the application notes of the regulator and hot-swap controller vendors.

**Why this lesson:** every board meets the outside world at its power connector. That connector sees the wrong adapter, a reversed battery, a hot-plugged cable, a motor back-EMF, a surge, and a user who plugs in the connector while the supply is live. The schematic can be correct and the board still die at the connector because the inrush current, the cable inductance, and the clamp's dynamic resistance were never budgeted. This lesson builds the input chain from the connector inward.

---

## 1. Concept

### 1.1 The input chain is a sequence of contracts

A robust input has five jobs, in order:

1. **Prevent reverse current** — a reverse-polarity FET, a diode, or a ideal-diode controller.
2. **Limit inrush** — a resistor, NTC, active hot-swap controller, or a controlled slew rate.
3. **Survive transients** — a TVS, a metal-oxide varistor (MOV), or a coordinated clamp.
4. **Interrupt faults** — a fuse, a resettable PTC, an eFuse, or a circuit breaker.
5. **Filter** — common-mode and differential-mode filtering, plus bulk capacitance.

The order matters. A fuse before the TVS protects the TVS from a sustained overcurrent but adds resistance and inductance. A TVS before the fuse clamps the surge but can be destroyed by a sustained fault. A reverse-polarity FET after the TVS sees the clamped voltage; before the TVS it sees the full surge. Draw the chain and assign a voltage, current, and energy to every node.

### 1.2 Reverse polarity

A series Schottky diode is simple and blocks reverse current, but it drops 0.3–0.6 V. At 2 A that is 0.6–1.2 W, which is often unacceptable in a small enclosure. A P-channel MOSFET in the high-side path has a lower drop, but its body diode points the wrong way for reverse protection unless the FET is oriented with the drain at the battery and the source at the load. When the battery is correct, the body diode conducts briefly and the gate-source voltage turns the FET on; when the battery is reversed, the body diode blocks and the gate is off.

For a P-channel device:

$V_{GS}=V_G-V_S.$

With the source at the load and the gate pulled to ground, $V_{GS}=-V_{load}$, so the FET is on. A Zener from gate to source limits $V_{GS}$ to a safe value when the input is high. The body diode must be rated for the reverse voltage and the forward surge.

An N-channel FET in the low-side return is cheaper and has lower $R_{DS(on)}$, but it lifts the board's ground above the supply return. That is acceptable only if the board is truly isolated from the input return and every connector, cable, and debug probe respects the lifted ground. In a mixed-signal board it is usually a trap.

### 1.3 Inrush is an $L C$ problem, not a capacitor problem

A hot-plug event applies a voltage step to a cable and a bulk capacitor. The cable has inductance $L_c$ and resistance $R_c$; the capacitor has capacitance $C$ and ESR $R_{esr}$:

```text
supply -> cable L, R -> board -> C || load
```

The current starts at zero because of the cable inductance, rises as the capacitor charges, and can overshoot the final voltage because the cable inductance and the capacitor form a resonant tank. The peak current is not $V/R_{esr}$; it is set by the total loop impedance and the rise time of the step.

The capacitor energy is

$E=\frac{1}{2}CV^2.$

For 100 µF at 24 V, $E=28.8$ mJ. That is the energy the input stage must absorb or deliver during the plug-in. The capacitor does not care whether the energy arrives in 1 µs or 1 s; the current and the $I^2t$ do.

The rms current during a linear charge is approximately

$I_{rms}\approx I_{pk}\sqrt{\frac{t_p}{3T}},$

and the fuse's $I^2t$ rating must exceed the actual

$I^2t=\int i^2\,dt.$

A fuse is a thermal device. Its datasheet $I^2t$ is for a clean pulse; repeated hot-plugs accumulate stress.

### 1.4 Hot-plug and cable inductance

When a live cable is plugged in, the cable inductance limits $di/dt$. The voltage at the board is

$V_{board}=V_{supply}-L_c\frac{di}{dt}-iR_c.$

The cable can ring with the input capacitor. A 1 µH cable and a 100 µF capacitor have a resonant frequency

$f_0=\frac{1}{2\pi\sqrt{L_cC}}=\frac{1}{2\pi\sqrt{(1\,\mu\text{H})(100\,\mu\text{F})}}=15.9\,\text{kHz}.$

With low damping, the first peak can approach twice the supply voltage. That is why a 24 V hot-plug can produce 34–35 V at the board even with a perfect 24 V source. The TVS must be selected for the peak, not the nominal.

### 1.5 TVS and clamp coordination

A TVS is a reverse-biased diode that breaks down at $V_{BR}$ and clamps at

$V_{clamp}=V_{BR}+I\,R_{dyn}.$

It must be placed at the connector, before the trace inductance that feeds the protected circuit. Its return must be short and wide. A TVS on the far side of a 10 cm trace is a TVS in series with an inductor; the IC sees the inductor's $L\,di/dt$ first.

The TVS standoff voltage must be above the maximum continuous input, including tolerance and the regulator's transient overshoot. For a 24 V rail with a 10% adapter tolerance and a 10% transient, use at least 30 V standoff. A 27 V TVS may conduct at normal 24 V plus ripple; check the leakage and the standoff, not just the breakdown.

### 1.6 Fuse, PTC, and eFuse

A fast-acting fuse protects against a hard short. It has a voltage rating, an interrupting rating, an $I^2t$, and a derating curve. A resettable PTC is slow, has a large temperature-dependent resistance, and can drop volts at normal current. An eFuse or hot-swap controller actively limits current and can slew the output; it is the only option that combines inrush control, current limit, and fault reporting in one device.

Do not size a fuse at the nominal load. A 1 A load with a 1 A fuse will nuisance-trip at 1.1 A and at high temperature. Use 1.5–2× the maximum continuous current, then check the $I^2t$ against the hot-plug pulse and the interrupting rating against the source's short-circuit current.

### 1.7 Connector and copper

The connector is often the weakest link. Check:

- **Current per contact**, including derating at temperature and with multiple contacts energized.
- **Mating cycles** and contact resistance growth.
- **Touch temperature** and flammability rating.
- **Creepage and clearance** for the working voltage.
- **Keying and polarization**, so the wrong adapter cannot be forced in.
- **Sequencing**, so ground and power make before signal.

A 2.54 mm header rated 3 A per pin is not a 3 A connector if only one pin carries the current and the return is a different pin. Use multiple parallel pins for power and return, and verify the current sharing.

---

## 2. Hand derivation

### 2.1 Capacitor energy and charge

For a capacitor charged from 0 to $V$:

$E=\frac{1}{2}CV^2,\qquad Q=CV.$

For $C=100\,\mu\text{F}$ and $V=24\,\text{V}$:

$E=\frac{1}{2}(100\times10^{-6})(24)^2=28.8\,\text{mJ}.$

If the capacitor charges linearly in time $t_p$,

$I=C\frac{dV}{dt}=\frac{CV}{t_p}.$

For $t_p=200\,\mu\text{s}$:

$I=\frac{(100\,\mu\text{F})(24\,\text{V})}{200\,\mu\text{s}}=12\,\text{A}.$

A real hot-plug is faster and rings, so the peak is larger.

### 2.2 $L C$ step response

For the series $L$, $R$, $C$ circuit driven by a step $V$, the damping factor is

$\zeta=\frac{R}{2}\sqrt{\frac{C}{L}},$

and the undamped resonant frequency is

$\omega_0=\frac{1}{\sqrt{LC}}.$

For $L=1\,\mu\text{H}$, $C=100\,\mu\text{F}$, $R=0.1\,\Omega$:

$\zeta=\frac{0.1}{2}\sqrt{\frac{100\times10^{-6}}{1\times10^{-6}}}=0.05.$

That is nearly undamped. The first peak is approximately

$V_{pk}\approx V\left(1+e^{-\pi\zeta/\sqrt{1-\zeta^2}}\right).$

For $\zeta=0.05$, the overshoot is about 85%, so a 24 V step can reach 44 V. The simulation gives 34.2 V because the ESR and the cable resistance are larger and the step has a finite rise time. The formula tells you the direction and the sensitivity; the bench gives the actual number.

### 2.3 Peak current with cable inductance

The current during the first resonant quarter-cycle is approximately

$I_{pk}\approx\frac{V}{Z_0},\qquad Z_0=\sqrt{\frac{L}{C}}.$

For $L=1\,\mu\text{H}$ and $C=100\,\mu\text{F}$:

$Z_0=\sqrt{\frac{1\times10^{-6}}{100\times10^{-6}}}=0.1\,\Omega.$

With 24 V, $I_{pk}\approx240\,\text{A}$ in the ideal lossless case. The cable resistance, ESR, and source impedance reduce it. The bench's 105.8 A is the same order; the difference is the 0.1 Ω cable resistance and the 0.05 Ω ESR.

This is why a hot-plug connector can weld. The peak current is not the load current; it is the capacitor's charging current.

### 2.4 NTC and resistor inrush limiting

A series resistor $R_s$ limits the initial current to approximately

$I_{pk}\approx\frac{V}{R_s+R_c+R_{esr}}.$

For $R_s=5\,\Omega$ and $V=24\,\text{V}$:

$I_{pk}\approx\frac{24}{5+0.1+0.05}=4.70\,\text{A},$

close to the bench's 4.74 A. The resistor dissipates

$P=I^2R_s.$

At 1 A continuous, a 5 Ω NTC drops 5 V and dissipates 5 W. That is not a steady-state solution; an NTC is intended to be hot and low-resistance at operating current. Its hot resistance may be 0.5–1 Ω, still a 0.5–1 V drop at 1 A.

An NTC also has a thermal time constant. If the board is unplugged and replugged quickly, the NTC is still hot and provides little inrush limiting. A hot-swap controller or a fixed resistor with a bypass relay/FET is more repeatable.

### 2.5 TVS energy and power

For a clamp voltage $V_c$ and current $I(t)$:

$P(t)=V_c I(t),\qquad E=\int V_c I\,dt.$

For a rectangular pulse of duration $t_p$:

$E\approx V_c I_{pk}t_p.$

For the 27 V TVS in the bench, the peak current is 12.44 A and the clamp is 33.58 V:

$P_{pk}=(33.58)(12.44)=417.7\,\text{W}.$

The pulse is short, but the package's surge rating and the trace's current density matter. A 0402 TVS with a long trace is not a 400 W clamp.

### 2.6 Reverse-polarity P-channel FET

With the FET's drain at the battery, source at the load, and gate pulled to ground through $R_g$:

$V_{GS}=-V_{load}.$

The FET is on when $|V_{GS}|>|V_{th}|$. The body diode conducts from drain to source during startup, so the load initially sees $V_{bat}-V_F$. Once the gate charges, the channel bypasses the diode and the drop falls to $I R_{DS(on)}$.

The gate Zener clamps $V_{GS}$ to a safe value:

$V_{GS,max}=V_Z.$

Choose $V_Z$ below the FET's absolute maximum and above the threshold with margin over temperature. A 15 V Zener is common for a 24 V input; the gate sits at $V_{load}-15\,\text{V}$, so the FET sees 15 V gate-source.

The reverse case is the interesting one. With the battery reversed, the body diode is reverse-biased, the gate is pulled to the reverse battery voltage through $R_g$, and the FET is off. The load sees only leakage. The FET's drain-source voltage must withstand the full reverse battery plus surge.

---

## 3. Worked numerical example

### 3.1 24 V hot-plug into 100 µF

**Given:** $V=24\,\text{V}$, $C=100\,\mu\text{F}$, cable $L=1\,\mu\text{H}$, cable $R=0.1\,\Omega$, ESR $=0.05\,\Omega$, load $10\,\text{k}\Omega$.

| Quantity | Hand | Simulation | Notes |
|---|---:|---:|---|
| Stored energy | 28.8 mJ | — | $\frac{1}{2}CV^2$ |
| Ideal peak current, $V/Z_0$ | 240 A | 105.8 A | Damping and finite edge |
| Peak board voltage | 44 V ideal | 24.84 V | $\zeta=0.05$ estimate is conservative |
| $I^2t$ | — | 0.192 A²s | Integrated from the bench |

The hand peak-current estimate is deliberately the lossless limit. The simulation's 105.8 A is still enormous for a 2 A connector. The board voltage overshoots to 24.84 V, about 3.5%—less than the ideal formula because the 0.1 Ω cable resistance raises the damping to roughly 0.35.

With the cable resistance reduced to 0.01 Ω in `lesson11_inrush_lowr.cir`, the peak rises to **161.2 A**, the board voltage to **34.23 V**, and the $I^2t$ to **0.480 A²s**. The lower resistance is not automatically better; it removes the damping that limited the first peak.

### 3.2 NTC limiting

`lesson11_inrush_ntc.cir` adds a 5 Ω NTC. The peak current falls to **4.74 A** and the $I^2t$ to **0.0057 A²s**. The cost is the steady-state drop:

$V_{NTC}=I R_{NTC}.$

At 1 A and 5 Ω, that is 5 V and 5 W. At the NTC's hot resistance, perhaps 0.6 Ω, it is 0.6 V and 0.6 W. The NTC must be sized for the thermal transient and the hot resistance at the actual operating current.

### 3.3 Hot-plug with a live cable

`lesson11_hotplug.cir` models a live 24 V source switched into the cable at $t=1\,\mu\text{s}$ with a 100 ns edge. The peak board voltage is **34.87 V**, the peak current **121.1 A**, and the $I^2t$ **0.411 A²s**. The cable ringing is the source of the extra voltage.

Adding a 27 V TVS with 0.5 Ω dynamic resistance (`lesson11_hotplug_tvs.cir`) reduces the peak to **33.58 V** and the TVS current to **12.44 A**, but the current through the cable is still **121.1 A**. The TVS clamps the voltage, not the current. The $I^2t$ falls only from 0.411 to 0.381 A²s.

This is the central hot-plug lesson: **a TVS does not limit inrush**. It protects the voltage-sensitive nodes. The connector, fuse, and capacitor still see the current.

### 3.4 TVS sizing

The 27 V TVS clamps at 33.58 V at 12.44 A. The dynamic resistance is

$R_{dyn}=\frac{33.58-27}{12.44}=0.529\,\Omega,$

consistent with the model's 0.5 Ω. The peak power is

$P_{pk}=(33.58)(12.44)=417.7\,\text{W}.$

If the surge lasts 1 ms, the energy is about 0.42 J. That is a lot for a small TVS. Check the datasheet's 10/1000 µs surge curve and the package's thermal impedance; a 400 W, 1 ms pulse is not the same as a 400 W, 10 µs pulse.

### 3.5 Reverse-polarity FET

`lesson11_reverse.cir` sweeps the battery from −30 V to +30 V. At −24 V:

- $V_{load}\approx0\,\text{V}$.
- $I_{bat}\approx0\,\text{A}$.
- $V_{gate}\approx0\,\text{V}$.

At +24 V:

- $V_{load}=23.93\,\text{V}$.
- $I_{bat}=-2.393\,\text{A}$ (the sign is the source's convention; the load current is 2.393 A).
- $V_{gate}=9.02\,\text{V}$.

The FET's channel drop is $24-23.93=0.07\,\text{V}$ at 2.39 A, or about **29 mΩ**, including the model's drain and source resistances. The gate is at 9.02 V, so $V_{GS}=-14.9\,\text{V}$, clamped by the 15 V Zener. The body diode blocks the reverse case.

The load resistor is 10 Ω, so the forward current is about 2.4 A; the FET's model is sized for roughly 20 mΩ at $V_{GS}=-15\,\text{V}$. In a real design, check the FET's safe operating area during the reverse-battery event and the gate Zener's power during a surge.

### 3.6 Fuse $I^2t$ check

Suppose the hot-plug $I^2t$ is 0.41 A²s and the fuse is a 2 A fast-acting type with a 4 A²s rating at 10 ms. The pulse is within the fuse's rating, but the fuse's derating at 60 °C and the connector's current limit still need checking. A 2 A fuse does not guarantee a 2 A connector; the fuse protects the wiring, not the contact resistance.

---

## 4. Circuit

### 4.1 Inrush bench

```text
Vbat ── Lcable ── Rcable ──┬── C1 ── Resr ── 0
                           │
                          Rload
                           │
                           0
```

**Netlist (`../embedded_sim/lesson11_inrush.cir`):**

```ngspice
* Lesson 11: 24 V input step into 100 uF through cable L and R
Vbat bat 0 PULSE(0 24 1u 100n 100n 50m 100m)
Lcable bat n1 1u
Rcable n1 n2 0.1
C1 n2 n3 100u ic=0
Resr n3 0 0.05
Rload n2 0 10k

.control
tran 100n 2m
setplot tran1
wrdata lesson11_inrush.txt v(n2) i(Lcable)
.endc
.end
```

![Schematic — Lesson 11: 24 V input step into 100 uF through cable L and R](../figures/lesson-11-24-v-input-step-into-100-uf-through-cable-l-and-r.png)

![Waveform — Lesson 11: 24 V input step into 100 uF through cable L and R](../graphs/lesson11_inrush.png)

The 1 µH cable and 100 µF capacitor set the resonant frequency at 15.9 kHz. The 0.1 Ω cable resistance and 0.05 Ω ESR set the damping. Change `Rcable` to 0.01 Ω for the low-resistance case, or add a 5 Ω series resistor for the NTC case.

### 4.2 Reverse-polarity bench

```text
battery ── drain ── PMOS ── source ── load
                    │ gate
                   Rg ── 0
                    │
                   Zener ── source
```

The body diode is drawn from drain (anode) to source (cathode), so it blocks a reversed battery. The gate pull-down turns the FET on when the battery is correct.

**Netlist (`../embedded_sim/lesson11_reverse.cir`):**

```ngspice
* Lesson 11: P-channel MOSFET reverse-polarity protection, DC sweep
Vbat bat 0 DC 24
Rload load 0 10
M1 bat gate load load PMOS W=4u L=1u
.model PMOS PMOS(Vto=-2 Kp=1 RD=0.005 RS=0.005)
Dbody bat load DBODY
.model DBODY D(Is=1e-9 N=1.2 Rs=0.005)
Rg gate 0 100k
Dz gate load DZ
.model DZ D(Is=1e-12 N=1.5 Bv=15 Ibv=1m Rs=1)
Cload load 0 1u

.control
dc Vbat -30 30 0.1
setplot dc1
wrdata lesson11_reverse.txt v(load) i(Vbat) v(gate) @m1[id]
.endc
.end
```

![Schematic — Lesson 11: P-channel MOSFET reverse-polarity protection, DC sweep](../figures/lesson-11-p-channel-mosfet-reverse-polarity-protection-dc-sw.png)

![Waveform — Lesson 11: P-channel MOSFET reverse-polarity protection, DC sweep](../graphs/lesson11_reverse.png)

The PMOS model is a teaching model. A real FET's $V_{th}$, $R_{DS(on)}$, body-diode drop, and safe operating area are datasheet values. The Zener must be sized for the gate current and the reverse-battery voltage.

### 4.3 Practical input chain

```text
Connector J1
  │
  F1 fuse / PTC
  │
  ├── TVS ── short return to connector ground
  │
  Reverse-polarity FET
  │
  Inrush limit / hot-swap controller
  │
  π filter: Lf, Cf, damping
  │
  Bulk capacitor + ceramic bypass
  │
  Regulator
```

Place the TVS at the connector edge, before the fuse if the fuse is slow, or after the fuse if the fuse's $I^2t$ is coordinated with the TVS. The return from the TVS to the connector ground must be short and wide. The reverse FET's gate network must not be referenced to a remote ground.

For a 24 V industrial input, a common chain is: 3 A fuse, 33 V TVS, reverse-polarity P-FET, 10 Ω NTC or active hot-swap, common-mode choke, 100 µF bulk, 10 µF ceramic, and a 24 V→5 V buck. The exact order depends on the surge and safety requirements; draw the current path for each event and check every part's rating.

### 4.4 Layout notes

- Put the TVS and the input capacitor on the same copper pour, with the TVS return directly to the connector's ground pin.
- Keep the high-current input loop small: connector → fuse → FET → capacitor → ground → connector.
- Do not route the reverse-FET gate trace through the high-current return.
- Use a Kelvin connection for the current-sense resistor if the hot-swap controller has one.
- Keep the TVS and the fuse away from temperature-sensitive sensors; a fuse's rating changes with ambient temperature.
- Provide a test point on both sides of the reverse FET and on the TVS clamp node. A bring-up current probe needs a place to clamp.

---

## 5. Analysis commands

Run the benches from `../embedded_sim/`:

```bash
ngspice -b lesson11_inrush.cir
ngspice -b lesson11_inrush_lowr.cir
ngspice -b lesson11_inrush_ntc.cir
ngspice -b lesson11_hotplug.cir
ngspice -b lesson11_hotplug_tvs.cir
ngspice -b lesson11_reverse.cir
```

Extract the peak voltage, peak current, and $I^2t$:

```python
import numpy as np

for fn in ["lesson11_inrush.txt", "lesson11_inrush_lowr.txt",
           "lesson11_inrush_ntc.txt", "lesson11_hotplug.txt",
           "lesson11_hotplug_tvs.txt"]:
    d = np.loadtxt(fn)
    t, v, i = d[:, 0], d[:, 1], d[:, 3]
    print(fn, "Vpk", v.max(), "Ipk", i.max(), "I2t", np.trapz(i*i, t))
```

For the reverse sweep:

```python
import numpy as np
d = np.loadtxt("lesson11_reverse.txt")
vbat, vload, ibat, vgate = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
for target in (-24, 0, 24):
    j = np.argmin(abs(vbat - target))
    print(target, vload[j], ibat[j], vgate[j])
```

`wrdata` writes a scale column before each vector. The transient files are `time, v(n2), time, i(Lcable)`; use columns 0, 1, and 3. The hot-plug TVS file adds `time, i(Vtvs)` at columns 4 and 5.

> **Trap to avoid:** `i(Lcable)` is the current through the cable, not the current through the TVS. A TVS can clamp the voltage while the cable still carries the full inrush.

> **Trap to avoid:** the 24.84 V peak in the first bench is not the worst case. Lower cable resistance raises the peak to 34.23 V and doubles the $I^2t$. Do not “improve” the cable without rechecking the clamp.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Capacitor energy, 100 µF, 24 V | 28.8 mJ | — | — | $\frac{1}{2}CV^2$ |
| Ideal peak current, $V/Z_0$ | 240 A | 105.8 A | −56% | Damping, ESR, finite edge |
| Board peak, 0.1 Ω cable | 44 V (undamped estimate) | 24.84 V | — | $\zeta\approx0.35$ |
| Board peak, 0.01 Ω cable | — | 34.23 V | — | Less damping |
| Peak current, 0.01 Ω cable | — | 161.2 A | — | Lower loop resistance |
| $I^2t$, 0.1 Ω cable | — | 0.192 A²s | — | Integrated |
| $I^2t$, 0.01 Ω cable | — | 0.480 A²s | — | Integrated |
| NTC peak current, 5 Ω | 4.70 A | 4.74 A | 0.9% | Series resistance |
| NTC $I^2t$ | — | 0.0057 A²s | — | Integrated |
| Hot-plug peak voltage | — | 34.87 V | — | Cable ringing |
| TVS clamp, 27 V, 12.44 A | 33.22 V | 33.58 V | 1.1% | $V_{BR}+IR_{dyn}$ |
| TVS peak power | 417.7 W | 417.7 W | <0.1% | $V_c I_{pk}$ |
| Reverse FET drop at 2.39 A | — | 70 mV | — | $\approx29$ mΩ |
| Reverse leakage at −24 V | — | $\approx0$ A | — | Body diode blocks |

The table's message is that the hand formulas are for sizing and direction, not for signing off a connector. The spread between the ideal 240 A and the simulated 105.8 A is a factor of 2.3; the spread between the 24.84 V and 34.23 V cases is the difference between a “safe” cable and a low-resistance cable.

---

## 7. Numericals to solve

1. **Capacitor energy.** A 470 µF capacitor is charged to 48 V. Calculate the stored energy and the charge. If it is charged in 1 ms, what is the average current?

2. **Inrush peak.** A 24 V source feeds a 220 µF capacitor through a 0.05 Ω cable and a 0.02 Ω ESR. Ignore inductance. What is the initial current? Why is the real peak lower?

3. **Cable resonance.** A 2 µH cable feeds a 47 µF capacitor with 0.2 Ω total resistance. Calculate $Z_0$, $\zeta$, $f_0$, and the undamped overshoot. Is the 24 V rail at risk of exceeding 35 V?

4. **NTC.** A 5 Ω NTC limits inrush to 4.7 A at 24 V. At 2 A continuous, the hot resistance is 0.8 Ω. Calculate the drop and the power. Is the NTC a good choice for a 2 A load?

5. **TVS.** A 33 V TVS has a 0.6 Ω dynamic resistance. It carries 20 A. Calculate the clamp voltage and the peak power. If the pulse is 100 µs, what is the energy?

6. **Fuse.** A hot-plug pulse has a peak of 120 A and decays linearly to zero in 300 µs. Estimate the $I^2t$. If the fuse is rated 1 A with a 2 A²s clearing integral, is it safe?

7. **Reverse FET.** A P-FET has $R_{DS(on)}=20\,\text{m}\Omega$ at $V_{GS}=-10\,\text{V}$ and carries 3 A. Calculate the conduction loss and the drop. If the body diode drops 0.7 V during startup, how much energy is dissipated in 1 ms at 3 A?

8. **Connector.** A connector has 3 A per contact and a 30 °C temperature rise at 3 A. The board draws 8 A. How many power contacts and return contacts would you use? What else must be checked?

**Selected checks:**

- (1) $E=0.5(470\,\mu\text{F})(48)^2=0.541\,\text{J}$; $Q=22.6\,\text{mC}$; average current $22.6\,\text{A}$ for 1 ms.
- (2) $I=24/(0.05+0.02)=343\,\text{A}$ if the loop were purely resistive. The cable inductance and the source's rise time limit $di/dt$, so the actual peak is lower and the waveform rings.
- (3) $Z_0=\sqrt{2\,\mu\text{H}/47\,\mu\text{F}}=0.206\,\Omega$; $\zeta=0.2/2\sqrt{47/2}=0.485$; $f_0=16.4\,\text{kHz}$; overshoot $\approx e^{-\pi(0.485)/\sqrt{1-0.485^2}}=0.18$, so about 28.4 V. With a faster edge and less damping, 35 V is possible.
- (4) Drop $=1.6\,\text{V}$, power $=3.2\,\text{W}$. The NTC is a poor steady-state choice for 2 A; use an active hot-swap or a bypass FET.
- (5) $V_c=33+20(0.6)=45\,\text{V}$; $P=900\,\text{W}$; $E=90\,\text{mJ}$ for 100 µs.
- (6) For a triangular pulse, $I^2t=I_{pk}^2 t_p/3=(120)^2(300\,\mu\text{s})/3=1.44\,\text{A}^2\text{s}$. It is below 2 A²s, but the fuse's derating and the connector's rating still need checking.
- (7) $P=(3)^2(0.02)=0.18\,\text{W}$; drop $=60\,\text{mV}$; body-diode energy $=0.7(3)(1\,\text{ms})=2.1\,\text{mJ}$.
- (8) Use at least 3 power contacts and 3 return contacts for margin, preferably 4/4. Check the connector's derating, mating cycles, contact resistance, and the current sharing between parallel pins.

---

## Errata and traps

- **The TVS does not limit inrush.** It clamps voltage. The cable, fuse, and capacitor still carry the full current. A 12.44 A TVS current in the bench coexists with 121 A in the cable.
- **A lower cable resistance can make the peak worse.** The 0.01 Ω case has a higher voltage and a higher $I^2t$ than the 0.1 Ω case. Damping is part of the design.
- **The ideal $V/Z_0$ estimate is not a fuse rating.** It ignores the source's rise time, the cable's distributed resistance, and the capacitor's ESR. Use it to choose the order of magnitude, then measure.
- **An NTC is not a resistor.** Its resistance depends on temperature and history. A quick replug can find it hot and useless. Check the hot resistance at the actual load current.
- **A fuse's nominal current is not its trip current.** A 1 A fuse may carry 1.1 A for hours and trip at 2 A in seconds. Check the time-current curve, the $I^2t$, and the temperature derating.
- **A P-FET's body diode is not a reverse-polarity clamp by itself.** It conducts in the forward direction and blocks in reverse, but the gate network and the FET's orientation determine whether the channel turns on. A FET installed backwards can conduct through the body diode and offer no protection.
- **The gate Zener must be sized for the surge, not just the DC.** During a hot-plug, the gate current through the Zener can be amps for microseconds.
- **The 27 V TVS may conduct at a 24 V nominal rail.** Check the standoff voltage, leakage, and tolerance. A 24 V rail with a 10% high line is 26.4 V; a 27 V standoff leaves little margin.
- **The simulation's 0 V source is an ideal ground.** A real connector ground has inductance and resistance. The TVS return and the input capacitor return must share a short, wide path.
- **The connector is a component, not a symbol.** Its current rating, contact resistance, mating cycles, and touch temperature are part of the input design.

---

**Next:** Lesson 12 moves from the input connector to the linear regulator: dropout, dissipation, PSRR, stability, output-capacitor derating, and the voltage reference that sets the accuracy of everything downstream.
