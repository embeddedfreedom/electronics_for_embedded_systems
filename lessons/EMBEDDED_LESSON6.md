# Embedded Lesson 6 — Diodes, BJTs, and MOSFETs as Switches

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


**Reference:** Horowitz & Hill, *The Art of Electronics*, Chapter 2; the datasheet's “Absolute Maximum Ratings,” “Electrical Characteristics,” “Safe Operating Area,” and “Thermal Characteristics” tables; the manufacturer's gate-drive and flyback application notes.

**Why this lesson:** every relay, solenoid, LED string, heater, motor phase, and power converter is a switch. The schematic symbol is simple; the datasheet is not. A switch is a controlled resistor with a gate or base, a thermal path, a safe operating area, and a parasitic capacitance that turns “off” into “not quite off.” This lesson turns the datasheet into a design.

---

## 1. Concept

A switch has two jobs: carry current with a small voltage drop when on, and block voltage with a small leakage when off. An ideal switch does both instantly and dissipates no power. A real switch has:

- A finite on-resistance $R_{on}$ or saturation voltage $V_{CE(sat)}$.
- A finite off-state leakage and a finite breakdown voltage.
- Input capacitance, gate charge, or base charge that must be supplied during every transition.
- A safe operating area (SOA) that limits current, voltage, and time simultaneously.
- A thermal path from the semiconductor to the PCB, the package, and the air.

A **BJT** is a current-controlled switch. The base current sets the collector current in the active region; in saturation, the collector-emitter voltage collapses to $V_{CE(sat)}$ and the base current is deliberately overdriven. A **MOSFET** is a voltage-controlled switch. The gate voltage creates a channel; the on-resistance depends strongly on $V_{GS}$, temperature, and the datasheet's test conditions. An **IGBT** behaves like a MOSFET input with a BJT output and is used at higher voltages; the same ideas apply, with different numbers.

The simplest topology is the **low-side switch**: the load connects to the positive supply, the switch connects the load to ground, and the control signal is referenced to ground. An N-channel MOSFET or an NPN BJT works well here. A **high-side switch** connects the load to the positive supply and must drive the switch's control terminal above the supply; an N-channel MOSFET needs a bootstrap, charge pump, or isolated supply, while a P-channel MOSFET is easier at low voltage but has a higher $R_{DS(on)}$ for the same die area.

An inductive load—a relay coil, solenoid, motor winding, or transformer—cannot stop its current instantly. If the switch opens, the inductor forces current through whatever path it can find, and the voltage rises until something breaks down. A **flyback diode** gives the current a safe path. A diode across the coil clamps the switch to $V_{supply}+V_f$; a Zener or TVS clamp releases the coil faster but dissipates the stored energy. The choice is a trade-off between release time and voltage stress.

The PCB is part of the switch. The gate loop has inductance; the source connection has common inductance; the drain trace has resistance and thermal resistance. A gate driver that looks perfect on paper can ring, false-turn-on, or destroy the FET because the source inductance is shared with the gate return. This lesson starts with the component; the layout follows in the power-stage lessons.

---

## 2. Hand derivation

### 2.1 BJT as a low-side switch

In the active region:

$I_C=\beta I_B.$

For a switch, we do not use the datasheet's maximum $\beta$. We force the transistor into saturation with a **forced beta** of about 10:

$I_B\approx\frac{I_C}{10}.$

The base resistor is

$R_B=\frac{V_{drive}-V_{BE}}{I_B}.$

The collector-emitter voltage in saturation is $V_{CE(sat)}$, typically 0.1–0.3 V for a small BJT at moderate current. The conduction loss is

$P_{cond}=V_{CE(sat)}I_C.$

The base loss is

$P_{base}=V_{BE}I_B.$

The total transistor dissipation is the sum. The base resistor dissipates

$P_{RB}=\frac{(V_{drive}-V_{BE})^2}{R_B}.$

A BJT stores charge in the base during saturation. When the base drive is removed, the collector current does not stop instantly; the storage time can be microseconds. Negative base drive or a Baker clamp speeds turn-off. For a relay, the slow mechanical release often dominates; for a PWM application, the storage time is a real switching loss and a dead-time problem.

### 2.2 MOSFET as a low-side switch

In the fully enhanced state, the MOSFET is a resistor:

$P_{cond}=I_D^2R_{DS(on)}.$

The datasheet's $R_{DS(on)}$ is specified at a particular $V_{GS}$ and die temperature, often 25 °C. The hot value is higher, often 1.5–2× the 25 °C value. Use the hot value for the thermal calculation, then iterate because the temperature depends on the loss.

The gate is a capacitor with a charge curve. The total gate charge is $Q_g$. The average gate-drive power is

$P_{gate}=Q_gV_{GS}f_{sw}.$

The average gate current is

$I_{g,avg}=Q_gf_{sw}.$

For a desired transition time $t_{sw}$, the peak gate current is approximately

$I_{g,pk}\approx\frac{Q_g}{t_{sw}}.$

The gate resistor is chosen from the driver voltage and the peak current:

$R_g\approx\frac{V_{drive}-V_{plateau}}{I_{g,pk}}.$

Too small a gate resistor gives fast edges, ringing, EMI, and Miller-induced false turn-on. Too large a gate resistor gives slow edges and high switching loss. The datasheet's gate-charge curve is the authority; the $Q_g$ number is not a constant.

A linearized switching-loss estimate for a resistive load is

$P_{sw}\approx\frac12V_{DS}I_D(t_r+t_f)f_{sw}.$

For a clamped inductive load, the voltage and current overlap differently; the datasheet's switching-loss curves or a double-pulse test are better. The estimate is still useful for a first thermal check.

The junction temperature is

$T_J=T_A+P_{total}\theta_{JA}.$

$\theta_{JA}$ depends on the copper area, airflow, board thickness, thermal vias, and nearby heat sources. The datasheet's $\theta_{JA}$ is measured on a standard board; your board is not that board. A power package with a thermal pad and a via array can be much better—or much worse if the vias are missing.

The body diode conducts during dead time in a bridge and during inductive turn-off. Its forward drop and reverse recovery matter. The MOSFET's avalanche rating may allow a small inductive spike, but repetitive avalanche is a thermal and reliability problem, not a design technique.

### 2.3 Flyback and clamp

When the switch opens, the inductor current must continue. Without a clamp, the voltage rises until the switch or the wiring breaks down:

$V=L\frac{di}{dt}.$

With a diode across the coil, the current circulates through the diode and the coil resistance. The current decays as

$i(t)=I_0e^{-t/\tau},\qquad \tau=\frac{L}{R_{coil}}.$

The switch sees approximately $V_{supply}+V_f$. The diode carries the full coil current at the instant of turn-off and must be rated for it. A 1N4148 is fine for a small relay; a motor or contactor needs a diode with a much higher surge rating.

A Zener or TVS clamp lets the voltage rise to $V_{clamp}$, so the current decays faster:

$L\frac{di}{dt}=-(V_{clamp}+V_f).$

The clamp dissipates the stored energy:

$E=\frac12LI_0^2.$

The trade-off is release time versus clamp power. A diode is slow and gentle; a Zener is fast and hot.

**Assumptions in this lesson:** the switch is either fully on or fully off; the load is a series R-L; the datasheet values are at the stated test conditions; the thermal path is a single $\theta_{JA}$; the gate charge is a single number. Later lessons relax these assumptions for high-frequency and high-power stages.

---

## 3. Worked numerical example

### 3.1 A 12 V relay driver with a 2N3904

**Given:** $V_{CC}=12\,\text{V}$, relay coil $R_{coil}=100\,\Omega$, $L_{coil}=10\,\text{mH}$, 2N3904 low-side switch, $V_{drive}=3.3\,\text{V}$, $R_B=220\,\Omega$.

At steady state, the transistor is saturated. The simulated values just before turn-off are:

- $V_{BE}=0.927\,\text{V}$
- $I_B=(3.3-0.927)/220=10.79\,\text{mA}$
- $I_C=117.77\,\text{mA}$
- $V_{CE}=0.222\,\text{V}$
- Forced beta $=I_C/I_B=10.9$

Hand estimate: if $V_{BE}\approx0.9\,\text{V}$ and $V_{CE(sat)}\approx0.2\,\text{V}$,

$I_C=\frac{12-0.2}{100}=118\,\text{mA},$

$I_B\approx\frac{118}{10}=11.8\,\text{mA},$

$R_B=\frac{3.3-0.9}{0.0118}=203\,\Omega.$

The nearest E12 value is $220\,\Omega$, which gives 10.8 mA and a forced beta of 10.9—still saturated, with a little less overdrive. A 180 Ω resistor would give more overdrive and a lower $V_{CE}$, at the cost of more base current.

Dissipation:

$P_{Q}=V_{CE}I_C=(0.222)(0.11777)=26.1\,\text{mW},$

$P_{base}=V_{BE}I_B=(0.927)(0.01079)=10.0\,\text{mW},$

$P_{total}=36.1\,\text{mW},$

$P_{RB}=\frac{(3.3-0.927)^2}{220}=25.6\,\text{mW},$

$P_{coil}=V_{coil}I_C=(12-0.222)(0.11777)=1.387\,\text{W}.$

The 2N3904 is comfortable; the coil is the heater.

### 3.2 Flyback at turn-off

At $t=1\,\text{ms}$ the base drive is removed. The collector voltage rises until the 1N4148 across the coil conducts. The simulated peak is

$V_{C,max}=12.973\,\text{V}$

at about 10.7 µs after turn-off. The steady clamp is about $12+V_f$, with a small overshoot from the diode and the coil capacitance. The coil current decays with

$\tau=\frac{L}{R}=\frac{10\,\text{mH}}{100\,\Omega}=100\,\mu\text{s}.$

At 100 µs after turn-off, the current is $117.8e^{-1}=43.3\,\text{mA}$; the simulation gives 42.6 mA. At 500 µs, it is $117.8e^{-5}=0.79\,\text{mA}$; the simulation is in the same range. The relay releases in a few hundred microseconds, not instantly.

The stored energy is

$E=\frac12LI^2=\frac12(10\times10^{-3})(0.11777)^2=69.4\,\mu\text{J}.$

The diode's peak power is about $V_fI=(0.85)(0.1178)=0.100\,\text{W}$, but the average is much lower because the current decays. The 1N4148's surge rating is adequate for this small coil; a larger contactor is not.

Without the diode, the simulation reaches **4760 V** before the model's own capacitance and timestep limit it. That number is not a rating; it is a warning. A real 2N3904 would avalanche, breakdown, or be destroyed, and the relay would arc. The diode is not optional.

A Zener clamp at 24 V would decay the current in

$\Delta t=\frac{LI}{V_{clamp}+V_f}=\frac{(10\,\text{mH})(0.1178)}{24.8}=47.5\,\mu\text{s},$

about five times faster than the diode, but the Zener must absorb 69.4 µJ every release. For a relay that switches once a second, that is 69.4 µW average; for a PWM load, it is a different design.

### 3.3 A 24 V, 5 A MOSFET switch

**Given:** $V_{DS}=24\,\text{V}$, $I_D=5\,\text{A}$, $R_{DS(on),hot}=0.05\,\Omega$, $\theta_{JA}=50\,^\circ\text{C/W}$, $T_A=50\,^\circ\text{C}$.

$P_{cond}=I_D^2R_{DS(on)}=(5)^2(0.05)=1.25\,\text{W}.$

$T_J=T_A+P\theta_{JA}=50+(1.25)(50)=112.5\,^\circ\text{C}.$

That is acceptable for a 150 °C-rated device, with 37.5 °C margin. If the hot $R_{DS(on)}$ is $0.1\,\Omega$ instead,

$P_{cond}=2.5\,\text{W},\qquad T_J=50+(2.5)(50)=175\,^\circ\text{C},$

which is over the limit. The difference between a good thermal design and a failed one is often a factor of two in $R_{DS(on)}$.

Gate drive: $Q_g=20\,\text{nC}$, $V_{GS}=10\,\text{V}$, $f_{sw}=100\,\text{kHz}$:

$P_{gate}=Q_gV_{GS}f_{sw}=(20\times10^{-9})(10)(10^5)=20\,\text{mW},$

$I_{g,avg}=Q_gf_{sw}=2\,\text{mA}.$

For a 100 ns transition, the peak gate current is

$I_{g,pk}\approx\frac{20\,\text{nC}}{100\,\text{ns}}=0.2\,\text{A}.$

Switching loss with $t_r=t_f=50\,\text{ns}$:

$P_{sw}=\frac12(24)(5)(50+50)\times10^{-9}(10^5)=0.60\,\text{W}.$

Total $=1.85\,\text{W}$, $T_J=50+(1.85)(50)=142.5\,^\circ\text{C}$—marginal. At 20 kHz, $P_{sw}=0.12\,\text{W}$, total $1.37\,\text{W}$, $T_J=118.5\,^\circ\text{C}$. The switching frequency is a thermal decision, not just a control-loop decision.

The lesson MOSFET model is a Level-1 NMOS with $V_{to}=2.5\,\text{V}$, $K_p=20$, $R_D=0.05\,\Omega$, $R_S=0.01\,\Omega$. At $V_{GS}=10\,\text{V}$ and a 4.8 Ω load, ngspice gives $V_{DS}=0.329\,\text{V}$, $I_D=4.931\,\text{A}$, so $R_{DS(on)}=66.7\,\text{m}\Omega$ and $P=1.62\,\text{W}$. At $V_{GS}=3.3\,\text{V}$, the same model gives $V_{DS}=0.758\,\text{V}$, $I_D=4.842\,\text{A}$, $R_{DS(on)}=156.5\,\text{m}\Omega$, and $P=3.67\,\text{W}$. That is the logic-level trap: a MOSFET that is “on” at 10 V may be only partly on at 3.3 V.

### 3.4 Gate switching and Miller plateau

The switching bench adds $R_g=10\,\Omega$, $C_{gs}=1\,\text{nF}$, and $C_{gd}=100\,\text{pF}$ to the Level-1 model. The 10–90% drain-voltage fall time is **3.5 ns**; the rise time is **8.3 ns**. The gate voltage pauses near 2.4–4.8 V while the drain voltage moves—the Miller plateau. The simulated switching energies are:

- Turn-on: $0.162\,\mu\text{J}$
- Turn-off: $0.283\,\mu\text{J}$
- At 100 kHz: $44.5\,\text{mW}$
- At 1 MHz: $0.445\,\text{W}$

The hand estimate with 50 ns edges gave 0.6 W at 100 kHz, much higher because the model's capacitances and 10 Ω gate resistor produce much faster edges than the conservative datasheet estimate. Both numbers are useful: the simulation shows what this model does; the datasheet worst case sets the thermal design.

---

## 4. Circuit

### 4.1 Relay driver

```
12 V ──┬── Rcoil 100 Ω ── Lcoil 10 mH ──┬── collector
       │                                │
       │                             ┌──┴──┐
       │                             │ NPN │ 2N3904
       │                             └──┬──┘
       │                                │
       │       1N4148                  emitter
       └───────|>|──────────────────────┘
              cathode at 12 V,
              anode at collector

3.3 V ── Rb 220 Ω ── base
```

The diode is reverse-biased while the transistor is on. At turn-off, the coil current circulates through the diode and the coil resistance.

**Netlist (`../embedded_sim/lesson06_relay.cir`):**

```ngspice
* Lesson 6: 12 V relay driver, 2N3904 low-side, flyback diode
Vcc vcc 0 DC 12
Vdrive in 0 PULSE(0 3.3 10u 10n 10n 1m 2m)
Rb in b 220
Q1 c b 0 2N3904
Rcoil vcc n1 100
Lcoil n1 c 10m
D1 c vcc 1N4148
.model 2N3904 NPN(Is=6.734f Xti=3 Eg=1.11 Vaf=74.03 Bf=416.4 Ne=1.259 Ise=6.734f Ikf=66.78m Xtb=1.5 Br=.7371 Nc=2 Isc=0 Ikr=0 Rc=1 Cjc=3.638p Mjc=.3085 Vjc=.75 Fc=.5 Cje=4.493p Mje=.2593 Vje=.75 Tr=239.5n Tf=301.2p Itf=.4 Vtf=4 Xtf=2 Rb=10)
.model 1N4148 D(Is=2.682n N=1.836 Rs=.566 Ikf=44.17m Xti=3 Eg=1.11 Cjo=4p M=.3333 Vj=.5 Fc=.5 Bv=100 Ibv=100u Tt=11.54n)

.control
tran 10n 2m
setplot tran1
wrdata lesson06_relay.txt v(c) v(b) i(Vcc) i(Lcoil)
.endc
.end
```

![Schematic — Lesson 6: 12 V relay driver, 2N3904 low-side, flyback diode](../figures/lesson-6-12-v-relay-driver-2n3904-low-side-flyback-diode.png)

![Waveform — Lesson 6: 12 V relay driver, 2N3904 low-side, flyback diode](../graphs/lesson06_relay.png)

For the no-diode comparison, comment out `D1` and change the output file to `lesson06_relay_nodiode.txt`. The simulation will produce a kilovolt spike that the model cannot physically survive.

### 4.2 MOSFET static switch

```
24 V ── Rload 4.8 Ω ── drain
                         │
                       ┌─┴─┐
                       │ M │ POWER NMOS
                       └─┬─┘
             gate ───────┤
                         source ── GND
```

**Netlist (`../embedded_sim/lesson06_mosfet.cir`):**

```ngspice
* Lesson 6: low-side power MOSFET, 24 V / 5 A static switch
Vdd vdd 0 DC 24
Vg g 0 DC 10
Rload vdd d 4.8
M1 d g 0 0 POWER
.model POWER NMOS(Level=1 Vto=2.5 Kp=20 RD=0.05 RS=0.01)

.control
op
print all
dc Vg 0 10 0.1
setplot dc1
wrdata lesson06_mosfet_dc.txt v(d) i(Vdd)
.endc
.end
```

![Schematic — Lesson 6: low-side power MOSFET, 24 V / 5 A static switch](../figures/lesson-6-low-side-power-mosfet-24-v-5-a-static-switch.png)

![Waveform — Lesson 6: low-side power MOSFET, 24 V / 5 A static switch](../graphs/lesson06_mosfet_dc.png)

The fourth node of `M1` is the bulk; it is tied to the source for a low-side switch.

### 4.3 MOSFET switching bench

```
Vg ── Rg 10 Ω ──┬── gate
                │
              Cgs 1 nF
                │
               GND

gate ── Cgd 100 pF ── drain
24 V ── Rload 4.8 Ω ── drain
drain ── M1 ── GND
```

**Netlist (`../embedded_sim/lesson06_mosfet_sw.cir`):**

```ngspice
* Lesson 6: MOSFET switching with gate resistance and Miller capacitance
Vdd vdd 0 DC 24
Vg in 0 PULSE(0 10 1u 10n 10n 2u 4u)
Rg in g 10
Cgs g 0 1n
Cgd g d 100p
Rload vdd d 4.8
M1 d g 0 0 POWER
.model POWER NMOS(Level=1 Vto=2.5 Kp=20 RD=0.05 RS=0.01)

.control
tran 0.1n 4u
setplot tran1
wrdata lesson06_mosfet_sw.txt v(g) v(d) i(Vdd)
.endc
.end
```

![Schematic — Lesson 6: MOSFET switching with gate resistance and Miller capacitance](../figures/lesson-6-mosfet-switching-with-gate-resistance-and-miller-ca.png)

![Waveform — Lesson 6: MOSFET switching with gate resistance and Miller capacitance](../graphs/lesson06_mosfet_sw.png)

The external capacitors approximate the gate charge; the Level-1 model has no internal $C_{iss}$ or $C_{oss}$.

---

## 5. Analysis commands

Run the relay bench:

```bash
cd embedded_sim
ngspice -b lesson06_relay.cir > lesson06_relay.log 2>&1
```

At the operating point you should see:

- $V_C\approx0.222\,\text{V}$ just before turn-off
- $I_C\approx117.8\,\text{mA}$
- $V_C\approx12.97\,\text{V}$ peak after turn-off
- Coil current decaying with a 100 µs time constant

Python:

```python
import numpy as np
import matplotlib.pyplot as plt

d = np.loadtxt("lesson06_relay.txt")
t = d[:, 0] * 1e6
vc = d[:, 1]
ib = (3.3 - d[:, 3]) / 220

plt.plot(t, vc)
plt.xlabel("Time (us)")
plt.ylabel("Collector voltage (V)")
plt.title("Relay driver: flyback clamp at turn-off")
plt.grid(True, alpha=0.3)
plt.savefig("lesson06_relay.png", dpi=150)
plt.show()
```

Run the MOSFET benches:

```bash
ngspice -b lesson06_mosfet.cir > lesson06_mosfet.log 2>&1
ngspice -b lesson06_mosfet_sw.cir > lesson06_mosfet_sw.log 2>&1
```

For the static switch, `v(d)` is $V_{DS}$ and `i(Vdd)` is the negative load current. At $V_{GS}=10\,\text{V}$, expect $V_{DS}\approx0.329\,\text{V}$ and $I_D\approx4.93\,\text{A}$.

For the switching bench, plot `v(g)` and `v(d)` together. The gate plateau and the drain transition should overlap. Compute the 10–90% drain transition:

```python
import numpy as np

d = np.loadtxt("lesson06_mosfet_sw.txt")
t = d[:, 0]
vg = d[:, 1]
vd = d[:, 3]

# turn-on: drain falls from 24 V to about 0.33 V
m = (t > 0.99e-6) & (t < 1.06e-6)
tt, vv = t[m], vd[m]
i10 = np.where(vv <= 0.9 * 24)[0][0]
i90 = np.where(vv <= 0.1 * 24)[0][0]
print("turn-on 10-90%:", (tt[i90] - tt[i10]) * 1e9, "ns")
```

> **Trap to avoid:** the base resistor is not chosen from the datasheet's maximum $h_{FE}$. Use a forced beta of about 10. The maximum $h_{FE}$ is a production spread, not a design center.

> **Trap to avoid:** the MOSFET's $R_{DS(on)}$ at 25 °C is not the hot value. A device that dissipates 1 W at 25 °C may dissipate 1.6–2 W at 125 °C for the same current, because the resistance rises.

> **Trap to avoid:** a flyback diode across a relay coil is not a “nice to have.” Without it, the switch sees a voltage spike limited only by breakdown, capacitance, and arc voltage. The diode is the difference between a working product and a repair ticket.

> **Trap to avoid:** a MOSFET that is “on” at 10 V may be linear at 3.3 V. Read the $R_{DS(on)}$ row at the actual $V_{GS}$, and check the transfer curve at the actual temperature.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---|---|---|---|
| Relay $I_B$ | 11.8 mA at 203 Ω | 10.79 mA at 220 Ω | — | Standard resistor |
| Relay $I_C$ | 118 mA | 117.77 mA | <0.2% | $V_{CE(sat)}$ and coil R |
| Relay $V_{CE}$ | 0.2 V (assumed) | 0.222 V | 11% | Model saturation |
| Forced beta | 10 | 10.9 | — | 220 Ω instead of 203 Ω |
| Relay $P_Q$ | 26 mW | 26.1 mW | <0.5% | $V_{CE}I_C$ |
| Relay $P_{coil}$ | 1.39 W | 1.387 W | <0.3% | $V_{coil}I_C$ |
| Flyback peak $V_C$ | $12+V_f$ | 12.973 V | — | Diode overshoot |
| No-diode peak | “kilovolts” | 4760 V (model) | — | Model limit, not a rating |
| Coil decay $\tau$ | 100 µs | 100 µs | — | $L/R$ |
| Current at 100 µs after off | 43.3 mA | 42.6 mA | 1.6% | Diode and model details |
| MOSFET $R_{DS(on)}$ at 10 V | 50 mΩ (datasheet) | 66.7 mΩ (model) | 33% | Model $R_D$ and channel |
| MOSFET $R_{DS(on)}$ at 3.3 V | — | 156.5 mΩ | — | Gate overdrive |
| MOSFET $P$ at 5 A, 10 V | 1.25 W | 1.62 W | 30% | Model resistance |
| MOSFET $P$ at 5 A, 3.3 V | — | 3.67 W | — | Partly enhanced |
| Turn-on 10–90% | 50 ns (assumed) | 3.5 ns | — | Model capacitances |
| Turn-off 10–90% | 50 ns (assumed) | 8.3 ns | — | Model capacitances |
| Switching loss at 100 kHz | 0.60 W | 44.5 mW | — | Different edge assumptions |

> **Trap to avoid:** a comparison table is not a scorecard. The hand calculation and the simulation use different models; the point is to understand why they differ, not to force them to match.

---

## 7. Numericals to solve

1. **24 V relay.** A relay has $R_{coil}=480\,\Omega$, $L=20\,\text{mH}$, and a 2N3904 low-side driver. The GPIO is 3.3 V. Choose $R_B$ for a forced beta of 10. Calculate $I_B$, $I_C$, $V_{CE}$ (assume 0.2 V), transistor power, base power, and coil power. Choose a flyback diode and estimate the release time.

2. **MOSFET thermal.** A 48 V, 10 A load is switched by a MOSFET with $R_{DS(on),hot}=20\,\text{m}\Omega$, $\theta_{JA}=40\,^\circ\text{C/W}$, $T_A=60\,^\circ\text{C}$. Calculate the conduction loss and junction temperature. What $\theta_{JA}$ is needed for $T_J\le125\,^\circ\text{C}$? What does that imply about copper area or a heatsink?

3. **Gate drive.** A MOSFET has $Q_g=60\,\text{nC}$ at $V_{GS}=12\,\text{V}$. It switches at 200 kHz. Calculate the gate-drive power and average gate current. For a 50 ns transition, what peak gate current is needed? If the driver is 12 V and the plateau is 5 V, what gate resistor gives approximately that current?

4. **Switching loss.** A 48 V, 10 A MOSFET has $t_r=30\,\text{ns}$, $t_f=20\,\text{ns}$, and $f_{sw}=100\,\text{kHz}$. Estimate the switching loss. Add the conduction loss for $R_{DS(on),hot}=20\,\text{m}\Omega$. What is the total? If $\theta_{JA}=2\,^\circ\text{C/W}$ with a heatsink, what is $T_J$ at $T_A=50\,^\circ\text{C}$?

5. **Flyback energy.** A 1 mH solenoid carries 2 A. Calculate the stored energy. If a TVS clamps at 60 V, what is the peak power and the approximate decay time? If the solenoid switches 10 times per second, what is the average clamp power?

6. **SOA.** A 24 V, 5 A switch turns off a 100 µs inductive pulse. What is the energy? If the datasheet's SOA allows 5 A at 24 V for 100 µs, is the design acceptable? What if the pulse repeats every 1 ms?

7. **Logic-level MOSFET.** A MOSFET has $V_{GS(th)}=1.5\,\text{V}$, $R_{DS(on)}=0.15\,\Omega$ at $V_{GS}=3.3\,\text{V}$, and $0.05\,\Omega$ at $V_{GS}=10\,\text{V}$. It carries 5 A. Calculate the conduction loss in both cases. If $\theta_{JA}=50\,^\circ\text{C/W}$ and $T_A=50\,^\circ\text{C}$, what are the junction temperatures? Is the 3.3 V drive acceptable?

8. **Relay release.** A 10 mH, 100 Ω coil carries 118 mA. With a diode, calculate $\tau$ and the time to 10% current. With a 24 V Zener plus a 0.7 V diode, calculate the decay time. Compare the energy dissipated in the clamp.

**Selected checks:**

- (1) $I_C\approx(24-0.2)/480=49.6\,\text{mA}$; $I_B\approx4.96\,\text{mA}$; $R_B\approx(3.3-0.9)/0.00496=484\,\Omega$ (use 470 Ω). $P_Q\approx9.9\,\text{mW}$; $P_{base}\approx4.5\,\text{mW}$; $P_{coil}\approx1.18\,\text{W}$; $\tau=20\,\text{mH}/480=41.7\,\mu\text{s}$; 10% in 96 µs.
- (2) $P=10^2(0.02)=2\,\text{W}$; $T_J=60+80=140\,^\circ\text{C}$. For 125 °C, $\theta_{JA}\le(125-60)/2=32.5\,^\circ\text{C/W}$.
- (3) $P_{gate}=60\,\text{nC}\cdot12\,\text{V}\cdot200\,\text{kHz}=144\,\text{mW}$; $I_{g,avg}=12\,\text{mA}$; $I_{g,pk}=60\,\text{nC}/50\,\text{ns}=1.2\,\text{A}$; $R_g\approx(12-5)/1.2=5.8\,\Omega$.
- (4) $P_{sw}=0.5\cdot48\cdot10\cdot50\,\text{ns}\cdot100\,\text{kHz}=1.2\,\text{W}$; $P_{cond}=10^2(0.02)=2\,\text{W}$; total 3.2 W; $T_J=50+3.2(2)=56.4\,^\circ\text{C}$.
- (5) $E=0.5(1\,\text{mH})(2)^2=2\,\text{mJ}$; peak power $60\cdot2=120\,\text{W}$; $dt=LI/V=1\,\text{mH}\cdot2/60=33.3\,\mu\text{s}$; average $2\,\text{mJ}\cdot10=20\,\text{mW}$.
- (6) $E=24\cdot5\cdot100\,\mu\text{s}=12\,\text{mJ}$; the single pulse may be within SOA, but 1 kHz repetition is 12 W average, which is not.
- (7) $P_{3.3}=25(0.15)=3.75\,\text{W}$; $T_J=50+187.5=237.5\,^\circ\text{C}$—unacceptable. $P_{10}=25(0.05)=1.25\,\text{W}$; $T_J=112.5\,^\circ\text{C}$—acceptable.
- (8) $\tau=100\,\mu\text{s}$; 10% in $230\,\mu\text{s}$; Zener decay $10\,\text{mH}\cdot0.118/24.7=47.8\,\mu\text{s}$; the Zener absorbs about 69 µJ per release.

---

## Errata and traps

- **The 2N3904 model is a lesson model, not a specific vendor's guaranteed saturation curve.** Its $V_{CE(sat)}$ at 118 mA is 0.222 V; a real part may be 0.1–0.3 V depending on the batch and temperature. The forced-beta design is robust because it does not rely on a precise $V_{CE(sat)}$.
- **The Level-1 MOSFET model has no real gate charge, $C_{oss}$, body diode, or SOA.** The external capacitors in the switching bench are a teaching approximation. For a real design, use the vendor's model and a double-pulse test.
- **The 4760 V no-diode spike is a simulation artifact.** The model's capacitance and timestep limit the voltage; a real device would avalanche, break down, or be destroyed. Do not use the number as a rating.
- **The relay coil is modeled as a series R-L.** A real relay has a nonlinear magnetic circuit, a release time that depends on the armature, and a coil resistance that rises with temperature. The R-L model is the right first-order picture.
- **The gate resistor is not the only gate-loop impedance.** The driver's output resistance, the PCB trace inductance, and the source inductance all matter. A 10 Ω resistor on a 5 nH loop can still ring at tens of MHz.
- **The thermal calculation uses a single $\theta_{JA}$.** Real thermal paths are distributed; a copper pad, thermal vias, airflow, and nearby components change the answer. Measure the case or junction temperature on the first article.
- **The switching-loss estimate assumes a resistive load.** A clamped inductive load has a different $V$–$I$ overlap; use the datasheet's curves or a double-pulse test for the real loss.

---

**Next:** Lesson 7 adds op-amps and comparators—the blocks that buffer a divider, amplify a shunt, and make a clean trip decision before the ADC or the firmware sees the signal.
