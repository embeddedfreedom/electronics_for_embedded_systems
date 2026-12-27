# Embedded Lesson 10 — EMC, ESD, Creepage, Clearance, Stackup, and DFM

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


**Reference:** Ott, *Electromagnetic Compatibility Engineering*; IEC 61000-4-2 (ESD), IEC 61000-4-4 (EFT), IEC 61000-4-5 (surge); IEC 60664-1 and IEC 62368-1 (insulation coordination); IPC-2221/2222 (PCB design), IPC-7351 (land patterns), and the fab's DFM/stackup data.

**Why this lesson:** a board can pass every DC calculation and still fail at the connector. The ESD gun, the motor cable, the mains barrier, and the assembly house do not care that the schematic was correct. This lesson closes the PCB foundation: how to keep transient current out of the IC, how to keep switching current from becoming radiation, how to space high voltage so it does not arc, and how to give the fab a board it can actually build.

---

## 1. Concept

A PCB has four external contracts:

1. **EMC** — it must not emit too much noise, and it must survive noise from the outside world.
2. **ESD** — it must survive a human or a cable discharging into a connector.
3. **Safety** — high voltage must not reach the user, the low-voltage side, or the chassis.
4. **Manufacturability** — the fab and the assembly house must be able to make it repeatably.

These are not separate “finishing” tasks. They are set by the floorplan, the stackup, the connector pinout, the return paths, and the component choices. A board with a perfect schematic and a bad floorplan is a bad board.

### 1.1 EMC is mostly geometry

EMC has two directions: **emissions** (the board is a noise source) and **immunity** (the board is a victim). It also has two coupling modes:

- **Differential mode (DM):** current leaves on one conductor and returns on another nearby conductor. The loop area is small, but the current can still create a magnetic field.
- **Common mode (CM):** current leaves on a cable and returns through the earth, the chassis, or another distant path. The loop is large, so even a small CM current can radiate efficiently. Cables are the usual antennas.

The first rule is therefore: **make the current return next to the trace that carried it out.** A solid reference plane, a via next to a signal via, and a connector ground pin next to a signal pin are EMC decisions, not layout polish.

### 1.2 ESD is a current source, not a voltage source

The human-body model used for component testing is roughly 100 pF and 1.5 kΩ, which gives a slow, limited current. The system-level IEC 61000-4-2 gun is much harsher: an 8 kV contact discharge has a peak current around **30 A**, a rise time around **1 ns**, and a decay around **60 ns**. The exact waveform depends on the generator, the cable, and the setup, but the lesson is the same: the edge is fast, the peak current is large, and the PCB's parasitic inductance—not the TVS datasheet's clamp voltage alone—sets what the IC sees.

A TVS diode clamps the voltage **after** the current reaches it. The current must first flow through the connector, the trace, the via, and the ground return. That path is an inductor. During the 1 ns edge,

$V=L\frac{di}{dt}.$

With 15 nH and 30 A/ns, the inductance alone drops **450 V**. The TVS never gets a chance to hold the pin at 8 V because the pin is on the wrong side of the inductor. This is why “we have a TVS” is not an ESD design.

### 1.3 Creepage and clearance are not the same distance

- **Clearance** is the shortest distance through air between two conductors. It is set by the transient voltage, altitude, and pollution degree. Air can break down; a sharp point makes it easier.
- **Creepage** is the shortest distance along the surface of the insulation between two conductors. It is set by the working voltage, pollution degree, and the material's comparative tracking index (CTI). Surface contamination and moisture can form a track.
- **Distance through insulation (DTI)** is the thickness of solid insulation, used for transformers, optocouplers, and isolated barriers.

A slot milled in the PCB increases creepage but not clearance. Conformal coating can change the pollution environment, but it is not a substitute for the required clearance, and it does not make a bad layout safe. The applicable standard—IEC 62368-1 for audio/video and IT equipment, IEC 60664-1 for insulation coordination, IEC 61010-1 for test equipment, or the medical/automotive equivalent—is the authority. The tables in this lesson are starting points for review, not a certification.

### 1.4 DFM is part of the design

The fab has minimum trace/space, minimum drill, annular-ring, aspect-ratio, soldermask, and registration capabilities. The assembly house has courtyard, paste, fiducial, panel, and reflow requirements. A design that violates them is not “almost done”; it is a re-spin. Get the fab's capability sheet before the first layout, and put the stackup and impedance requirements on the fab drawing.

---

## 2. Hand derivation

### 2.1 ESD loop inductance and let-through voltage

Model the ESD path as a current source driving a series loop:

```text
gun -> connector -> trace L_t -> TVS -> ground L_g -> earth
```

The pin voltage is the sum of the TVS clamp voltage and the inductive drop:

$V_{pin}\approx V_{clamp}+(L_t+L_g)\frac{di}{dt}.$

The local ground at the TVS moves by

$V_{gnd}\approx L_g\frac{di}{dt}.$

The IC sees the difference between the pin and its own ground. If the IC ground is on the same bouncing copper, the differential voltage can be smaller; if the IC ground is quiet and the TVS ground is noisy, the IC sees the full difference. This is why the TVS return must be short and wide, and why the protected signal and its return should run together.

For a 30 A/ns edge:

- $1.5\,\text{nH}$: $45\,\text{V}$ across the inductance.
- $15\,\text{nH}$: $450\,\text{V}$.
- $50\,\text{nH}$: $1500\,\text{V}$.

A 10 mm trace plus a via and a return path can easily be 10–20 nH. The TVS clamp is almost irrelevant until the current reaches it.

### 2.2 TVS clamp, peak power, and energy

A TVS is a reverse-biased diode operated in breakdown. A first-order model is

$V_{clamp}=V_{BR}+I\,R_{dyn}.$

The peak power is

$P_{pk}=V_{clamp}I_{pk}.$

For a roughly rectangular pulse of duration $t_p$,

$E\approx V_{clamp}I_{pk}t_p.$

For a decaying surge waveform, use the actual $v(t)i(t)$ integral:

$E=\int v(t)i(t)\,dt.$

The average power is $E$ times the repetition rate, but the **pulse thermal impedance**—not the average power alone—sets the junction temperature rise. A 30 A, 60 ns pulse has little average energy but a very high peak current density; the die, bond wires, and package must survive it. Read the TVS datasheet's 8/20 µs surge curve and its repetition derating, not just the standoff voltage.

Choose the standoff voltage above the maximum continuous signal (including tolerance and transient overshoot), the breakdown above the standoff, and the clamp at the actual surge current below the IC's absolute maximum—or use a series resistor and the IC's own clamp to handle the residual.

The TVS also has capacitance. A 100 pF TVS at 100 MHz is

$|Z_C|=\frac{1}{2\pi fC}=\frac{1}{2\pi(100\,\text{MHz})(100\,\text{pF})}=15.9\,\Omega.$

That can be a serious load on a high-speed signal. Low-capacitance TVS arrays or a series resistor are used on fast interfaces.

### 2.3 Series resistance and the IC clamp

A series resistor between the TVS and the IC limits the current that reaches the IC's own ESD cell and slows the edge into the IC. It does not, by itself, clamp the voltage. If the TVS holds the connector side at $V_{clamp}$, the resistor current is approximately

$I_{IC}\approx\frac{V_{clamp}-V_{IC}}{R_s}.$

The IC's internal ESD diode may clamp $V_{IC}$ to a diode drop above its rail. The resistor then dissipates

$P_R\approx\frac{(V_{clamp}-V_{IC})^2}{R_s},$

and the IC clamp must sink the current. A 10 Ω resistor with an 8 V clamp and a 3.3 V rail can still push amps into the IC if the IC clamp is not strong enough. A 100 Ω resistor limits the current to tens of milliamps, but it also forms an RC low-pass filter with the IC input capacitance:

$\tau=R_sC_{in}.$

For $R_s=100\,\Omega$ and $C_{in}=100\,\text{pF}$, $\tau=10\,\text{ns}$. That is fine for a DC input and bad for a 100 MHz signal. Protection is always a trade-off with bandwidth.

### 2.4 Creepage, clearance, and electric field

There is no universal formula that replaces the standard tables, but the average field is a useful sanity check:

$E_{avg}=\frac{V}{d}.$

For 250 Vrms across 5 mm, the average field is 50 V/mm. That is not a breakdown prediction; it is a reminder that spacing is a voltage-withstanding requirement, not a cosmetic gap. Creepage is longer than clearance when the surface path snakes around a slot. The required distance depends on:

- **Working voltage** (rms or DC) and **transient/impulse voltage**.
- **Pollution degree** (1 = sealed, 2 = normal office, 3 = dirty/industrial, 4 = conductive pollution).
- **Material group** (CTI: group I ≥600 V, group II 400–599 V, group IIIa 175–399 V, group IIIb 100–174 V).
- **Altitude** (clearance must increase as air density falls).
- **Insulation type** (functional, basic, supplementary, reinforced).

A conservative review target for a 250 Vrms mains barrier is often **8 mm creepage and 5 mm clearance** for reinforced insulation in a pollution-degree-2 environment, with the actual standard's table used for the final number. Many designs use 5 mm/3 mm as the table minimum and add margin for transients, humidity, and manufacturing. Do not treat either number as universal.

### 2.5 EMC loop area and filtering

A current loop with area $A$ and current $I$ behaves as a magnetic dipole. The radiated field grows with frequency and loop area. The practical rule is to minimize the loop area of every high-$di/dt$ path:

- Switching converter: input capacitor, switch, and diode/ground loop.
- Motor drive: DC-link capacitor, half-bridge, and gate loop.
- Digital: signal trace and its return current directly underneath.
- ESD: connector, TVS, and chassis/ground return.

A ferrite bead is a frequency-dependent resistor. Its insertion loss in a $50\,\Omega$ system is approximately

$IL=20\log_{10}\left(1+\frac{Z_{bead}}{50}\right)\ \text{dB}.$

A bead with $100\,\Omega$ at 100 MHz gives 9.5 dB; at 10 MHz, if its impedance is $10\,\Omega$, it gives 1.6 dB. The bead's DC resistance drops voltage and dissipates $I^2R$; its impedance can also resonate with nearby capacitors. Check the bead's impedance curve, not just its nameplate.

A common-mode choke works differently: the differential signal flux cancels, while the common-mode current sees the full inductance. Its leakage inductance can distort the differential signal, and its saturation current must cover the differential load.

### 2.6 Trace width, via current, and thermal

The IPC-2221 first-order trace-width relation is

$A=\left(\frac{I}{k\,\Delta T^{0.44}}\right)^{1/0.725},$

where $A$ is the cross-section in mil², $I$ is in amps, $\Delta T$ is the allowed temperature rise in °C, and $k=0.048$ for an external trace or $k=0.024$ for an internal trace. The width is $A$ divided by the copper thickness in mils ($1\,\text{oz}\approx1.378\,\text{mil}$).

A via barrel is a copper tube. Its cross-section is approximately

$A_{via}\approx\pi d\,t,$

where $d$ is the drill diameter and $t$ is the plating thickness. A 0.3 mm drill with 25 µm plating has about $0.0236\,\text{mm}^2$ of copper. At a conservative 10 A/mm², that is only 0.24 A per via; at 30 A/mm², 0.71 A. Use several vias, and remember that the via's thermal resistance and the plane's spreading resistance matter as much as its current rating.

Junction temperature is still

$T_J=T_A+P\,\theta_{JA}.$

For a TVS, use the pulse thermal impedance for the surge, and the steady-state $\theta_{JA}$ for leakage or continuous current.

### 2.7 Stackup

A 4-layer stackup is the minimum practical mixed-signal stack:

```text
L1  signal / components      35 µm copper
    prepreg 0.20 mm
L2  ground plane             35 µm copper
    core 1.00 mm
L3  power plane              35 µm copper
    prepreg 0.20 mm
L4  signal / components      35 µm copper
```

The L2–L3 pair is a low-inductance power/ground sandwich and provides a small plane capacitance. The outer signal layers use the adjacent plane as their reference. A 6-layer board adds routing and often a second ground plane; it is not automatically better if the return paths are broken.

For 50 Ω microstrip on L1 over L2 with 0.2 mm prepreg and $\varepsilon_r\approx4.2$, the width is roughly 0.35–0.4 mm. For stripline, the width is smaller for the same impedance. These are starting numbers; the fab's field solver and impedance coupon are the authority. Put the stackup, copper weight, dielectric thickness, and target impedance on the fab drawing.

**Assumptions in this lesson:** the ESD source is an ideal 30 A/ns current step; the TVS is a single diode with constant $R_{dyn}$; the loop is a lumped inductor; the ground is a single node with a series inductance; the safety distances are examples for review, not a certification. Real ESD, surge, and insulation behavior is distributed, statistical, and standard-dependent.

---

## 3. Worked numerical example

### 3.1 ESD let-through versus loop inductance

**Given:** IEC 61000-4-2-style 8 kV contact discharge, $di/dt=30\,\text{A/ns}$, TVS clamp $V_{clamp}=8.1\,\text{V}$ at 30 A. Three layouts:

| Case | $L_t$ | $L_g$ | $L_{total}$ | $V_L$ | $V_{pin}$ | $V_{gnd}$ |
|---|---:|---:|---:|---:|---:|---:|
| Excellent | 1.0 nH | 0.5 nH | 1.5 nH | 45 V | 53.1 V | 15.0 V |
| Typical | 10 nH | 5 nH | 15 nH | 450 V | 458.1 V | 150.0 V |
| Poor | 35 nH | 15 nH | 50 nH | 1500 V | 1508.1 V | 450.0 V |

The ngspice benches give:

- 1.5 nH: **53.09 V** peak at 2.0 ns; local ground **+15.0 V** and **−15.3 V**.
- 15 nH: **458.05 V** peak; local ground **±150 V**.
- 50 nH: **1507.95 V** peak; local ground **±450 V**.

The hand estimate is within 0.02% because the loop is modeled as an ideal inductor and the edge is an ideal 1 ns ramp. The real waveform has a finite gun rise time, cable ringing, and a nonlinear TVS; the order of magnitude is what matters.

The 15 nH case is not exotic. A 10 mm trace with a 5 mm return, a via, and a connector pin can easily reach 15 nH. That is why a TVS placed 10 mm from the connector is not protection; it is decoration.

### 3.2 TVS clamp and energy

The lesson TVS model has $B_V=6.2\,\text{V}$, $I_{BV}=1\,\text{mA}$, $R_s=0.05\,\Omega$, and $C_{jo}=100\,\text{pF}$. A DC current sweep gives:

| Current | Clamp voltage |
|---:|---:|
| 50 mA | 6.354 V |
| 100 mA | 6.385 V |
| 1 A | 6.518 V |
| 5 A | 6.780 V |
| 10 A | 7.057 V |
| 20 A | 7.584 V |
| 30 A | 8.100 V |
| 40 A | 8.611 V |

The incremental resistance near 30 A is about

$R_{dyn}\approx\frac{8.611-7.584}{40-20}=0.0514\,\Omega,$

consistent with the model's 0.05 Ω series resistance. The peak power at 30 A is

$P_{pk}=(8.100)(30)=243\,\text{W}.$

The energy in the 60 ns pulse is approximately

$E\approx(8.100)(30)(60\times10^{-9})=14.6\,\mu\text{J}.$

The transient integration gives **14.8 µJ** for all three loop inductances, because the current waveform is the same. The peak power is not the same: the inductive overshoot makes the TVS see **0.69 kW**, **4.67 kW**, and **13.0 kW** in the 1.5, 15, and 50 nH cases. The energy is small, but the peak current density and the package's surge rating are not.

A TVS that is rated for 30 A at 8/20 µs may survive this pulse, but a tiny 0402 TVS with a long trace may not. Check the surge curve, the package, and the layout.

### 3.3 Series resistor: helps, but does not replace the clamp

The series-resistor bench adds $R_s$ and a 100 pF IC input after the TVS. With a 1.5 nH TVS loop:

- $R_s=10\,\Omega$: IC peak **32.98 V** at 2.10 ns. The 1 ns RC time constant is too fast to protect the IC during the edge.
- $R_s=100\,\Omega$: IC peak **8.09 V** at 62 ns. The 10 ns RC slows the rise, but the IC still sits at the TVS clamp voltage for the whole 60 ns pulse.

The resistor's pulse energy is small—**0.25 µJ** for 10 Ω and **0.043 µJ** for 100 Ω—but the IC's own ESD cell must still clamp the residual. A series resistor is a current limiter and a bandwidth filter, not a voltage clamp. The correct chain is:

```text
connector -> TVS (short loop) -> series R -> local clamp / IC ESD cell
```

For a 3.3 V input, the TVS standoff must be above 3.3 V with margin, and its clamp at the surge current must be low enough for the IC's absolute maximum—or the series resistor must limit the current into the IC's clamp. A 6.2 V TVS that clamps at 8.1 V is not a 3.3 V-safe clamp by itself.

### 3.4 Creepage and clearance example

**Given:** 250 Vrms mains, reinforced insulation, pollution degree 2, material group IIIa. A typical table minimum is about 5 mm creepage and 3 mm clearance; a conservative review target is 8 mm and 5 mm.

At 8 mm, the average field is

$E_{avg}=\frac{250}{8}=31.3\,\text{V/mm}.$

At 5 mm, it is 50 V/mm. The field is not uniform: a sharp copper corner, a solder ball, or a contaminated surface concentrates it. Round the pads, remove sharp points, and keep the barrier free of silkscreen, soldermask slivers, and moisture traps.

A 1 mm-wide slot through a 1.6 mm board adds roughly twice the board thickness of surface path (down one side and up the other, about 3 mm) but does not increase the air clearance. If the slot is filled with dust or moisture, the creepage benefit is reduced. Conformal coating can improve the pollution environment, but the standard may still require the uncoated distance; do not assume coating is a free pass.

### 3.5 DFM and current example

**Trace:** 1 A, 1 oz copper, 10 °C rise, external layer.

$A=\left(\frac{1}{0.048(10)^{0.44}}\right)^{1/0.725}=16.2\,\text{mil}^2.$

$w=\frac{16.2}{1.378}=11.8\,\text{mil}=0.30\,\text{mm}.$

Use 0.5 mm for margin, and check the connector and fuse, which are often the real bottlenecks. An internal layer needs a wider trace because the board is a poorer heat sink.

**Via:** 0.3 mm drill, 25 µm plating.

$A_{via}=\pi(0.3)(0.025)=0.0236\,\text{mm}^2.$

At 10 A/mm², one via carries about 0.24 A; at 30 A/mm², 0.71 A. For a 2 A power path, use at least 4–8 vias, and place them in a via array next to the capacitor pads. A single 0.3 mm via is not a 2 A connection.

### 3.6 Ferrite bead insertion loss

A bead with $Z=100\,\Omega$ at 100 MHz in a 50 Ω system:

$IL=20\log_{10}\left(1+\frac{100}{50}\right)=9.54\,\text{dB}.$

At 10 MHz, if $Z=10\,\Omega$:

$IL=20\log_{10}\left(1+\frac{10}{50}\right)=1.58\,\text{dB}.$

The bead is useful for a band, not for every frequency. Its DC resistance and current rating matter: a 1 A load through 0.05 Ω drops 50 mV and dissipates 50 mW. A bead that saturates at 1 A is not a 1 A bead for a 2 A transient.

### 3.7 Stackup and impedance

A 4-layer, 1.6 mm board with 0.2 mm prepreg and $\varepsilon_r=4.2$ gives a 50 Ω microstrip width around 0.35–0.4 mm. The exact width depends on the copper thickness, soldermask, and the fab's etch compensation. A 2 mm-wide power trace on the same layer is not 50 Ω, and that is fine; the controlled-impedance requirement applies to the signal traces, not to the power distribution.

Put an impedance coupon on the panel. The coupon is the only way to know whether the fab's etch and dielectric match the model. If the coupon fails, the fab can adjust the width before the production panel.

---

## 4. Circuit

### 4.1 ESD clamp bench

```text
Iesd (0 -> 30 A, 1 ns edge, 60 ns)
   │
   ▼
  in ── Ltrace ── tvsv ──┐
                         │ cathode
                        TVS
                         │ anode
                      gnd_tvs ── Lgnd ── 0 V
   │
  Rload 1 kΩ
   │
  0 V
```

The current source injects a positive surge into `in`. `Ltrace` is the connector-to-TVS trace inductance; `Lgnd` is the TVS-to-ground return inductance. The TVS is reverse-biased, so its cathode is at `tvsv` and its anode at `gnd_tvs`.

**Netlist (`../embedded_sim/lesson10_esd_15n.cir`):**

```ngspice
* Lesson 10: ESD clamp with 15 nH TVS loop inductance
Iesd 0 in PULSE(0 30 1n 1n 1n 60n 1u)
Ltrace in tvsv 10n
D1 gnd_tvs tvsv TVS
Lgnd gnd_tvs 0 5n
Rload in 0 1k
.model TVS D(Is=1e-12 N=1.5 Bv=6.2 Ibv=1m Rs=0.05 Cjo=100p)

.control
tran 0.01n 100n
setplot tran1
wrdata lesson10_esd_15n.txt v(in) v(tvsv) v(gnd_tvs) i(Ltrace)
.endc
.end
```

![Schematic — Lesson 10: ESD clamp with 15 nH TVS loop inductance](../figures/lesson-10-esd-clamp-with-15-nh-tvs-loop-inductance.png)

![Waveform — Lesson 10: ESD clamp with 15 nH TVS loop inductance](../graphs/lesson10_esd_15n.png)

The 1.5 nH variant uses `Ltrace=1n`, `Lgnd=0.5n`; the 50 nH variant uses `Ltrace=35n`, `Lgnd=15n`. The file names are `lesson10_esd_1n5.cir` and `lesson10_esd_50n.cir`.

### 4.2 Series resistor and IC input

```text
in ── Rseries ── ic ──┬── Cic 100 pF
                       │
                      GND
```

**Netlist (`../embedded_sim/lesson10_esd_rc10.cir`):**

```ngspice
* Lesson 10: ESD clamp plus 10 ohm series resistor and 100 pF IC input
Iesd 0 in PULSE(0 30 1n 1n 1n 60n 1u)
Ltrace in tvsv 1n
D1 gnd_tvs tvsv TVS
Lgnd gnd_tvs 0 0.5n
Rseries in ic 10
Cic ic 0 100p
Ric ic 0 1Meg
.model TVS D(Is=1e-12 N=1.5 Bv=6.2 Ibv=1m Rs=0.05 Cjo=100p)

.control
tran 0.01n 100n
setplot tran1
wrdata lesson10_esd_rc10.txt v(in) v(ic)
.endc
.end
```

![Schematic — Lesson 10: ESD clamp plus 10 ohm series resistor and 100 pF IC input](../figures/lesson-10-esd-clamp-plus-10-ohm-series-resistor-and-100-pf-i.png)

![Waveform — Lesson 10: ESD clamp plus 10 ohm series resistor and 100 pF IC input](../graphs/lesson10_esd_rc10.png)

The 100 Ω variant is `lesson10_esd_rc100.cir`.

### 4.3 A practical protected input

```text
Connector J1
   │
  F1 / PTC
   │
   ├─────────── TVS ─────────── chassis/ground
   │             │
   │          short, wide
   │          return to
   │          connector ground
   │
  Rseries
   │
  Ferrite bead (optional, for EMI)
   │
   ├─────────── C (optional) ─── ground
   │
  IC pin
   │
  IC ground (quiet)
```

Place the TVS at the connector edge, before the series resistor. The TVS return goes to the connector/chassis ground with a short, wide path. The series resistor and ferrite are after the TVS, close to the IC. The optional capacitor must not create a low-impedance path that lets the ESD current bypass the TVS; it is a filter element, not a clamp.

For a differential or high-speed input, use a low-capacitance TVS array and a common-mode choke. For a 4–20 mA or 0–10 V industrial input, add a resettable fuse, a reverse-polarity diode, and a precision clamp. For a mains input, the barrier, the X/Y capacitors, the fuse, and the creepage are a separate safety design; do not prototype mains on a solderless breadboard.

### 4.4 Creepage and clearance layout

```text
High-voltage side                     Low-voltage side
   │                                       │
   │   ┌──── 8 mm creepage path ────┐      │
   ├───┘                             └──────┤
   │       5 mm air clearance               │
   │       (no copper in the gap)           │
   │                                       │
   └──────── isolation barrier ─────────────┘
```

The slot increases the surface path. Keep copper, vias, silkscreen, and test points out of the barrier. Round the high-voltage pads. Put the isolation transformer/optocoupler/DC-DC across the barrier with the required DTI, and keep the barrier straight—do not let a signal trace cross it.

### 4.5 Four-layer stackup

```text
L1  signal / components  ─────────────────────────
    prepreg 0.20 mm
L2  ground plane         ─────────────────────────
    core 1.00 mm
L3  power plane          ─────────────────────────
    prepreg 0.20 mm
L4  signal / components  ─────────────────────────
```

Route high-speed signals on L1 or L4 with an uninterrupted L2/L3 reference. Keep the power plane under the load, and place the decoupling via pair next to the IC power/ground pins. Do not route a high-speed trace across a plane split; the return current has to detour, and the loop area grows.

---

## 5. Analysis commands

Run the TVS clamp sweep:

```bash
cd embedded_sim
ngspice -b lesson10_tvs.cir > lesson10_tvs.log 2>&1
```

Run the ESD loop variants:

```bash
ngspice -b lesson10_esd_1n5.cir > lesson10_esd_1n5.log 2>&1
ngspice -b lesson10_esd_15n.cir > lesson10_esd_15n.log 2>&1
ngspice -b lesson10_esd_50n.cir > lesson10_esd_50n.log 2>&1
```

Run the series-resistor variants:

```bash
ngspice -b lesson10_esd_rc10.cir > lesson10_esd_rc10.log 2>&1
ngspice -b lesson10_esd_rc100.cir > lesson10_esd_rc100.log 2>&1
```

Inspect the TVS clamp curve:

```python
import numpy as np
import matplotlib.pyplot as plt

d = np.loadtxt("lesson10_tvs.txt")
i = d[:, 0]
v = d[:, 1]

for current in [0.05, 0.1, 1, 5, 10, 20, 30, 40]:
    j = np.argmin(np.abs(i - current))
    print(f"{current:6.2f} A  {v[j]:6.3f} V")

plt.plot(i, v)
plt.xlabel("TVS current (A)")
plt.ylabel("Clamp voltage (V)")
plt.title("TVS reverse clamp")
plt.grid(True, alpha=0.3)
plt.savefig("lesson10_tvs.png", dpi=150)
plt.show()
```

Inspect the ESD waveforms:

```python
import numpy as np

for fn in ["lesson10_esd_1n5.txt", "lesson10_esd_15n.txt", "lesson10_esd_50n.txt"]:
    d = np.loadtxt(fn)
    t = d[:, 0]
    vin = d[:, 1]
    vtv = d[:, 3]
    vg = d[:, 5]
    il = d[:, 7]
    p = vtv * il
    e = np.trapz(p, t)
    print(fn)
    print("  pin peak:", vin.max(), "V at", t[vin.argmax()] * 1e9, "ns")
    print("  TVS peak:", vtv.max(), "V")
    print("  ground min/max:", vg.min(), vg.max(), "V")
    print("  TVS peak power:", p.max(), "W")
    print("  TVS energy:", e * 1e6, "uJ")
```

Check the series-resistor cases:

```python
import numpy as np

for fn, r in [("lesson10_esd_rc10.txt", 10), ("lesson10_esd_rc100.txt", 100)]:
    d = np.loadtxt(fn)
    t = d[:, 0]
    vin = d[:, 1]
    vic = d[:, 3]
    ir = (vin - vic) / r
    pr = ir * ir * r
    e = np.trapz(pr, t)
    print(fn, "IC peak", vic.max(), "V at", t[vic.argmax()] * 1e9, "ns")
    print("  resistor peak", pr.max(), "W, energy", e * 1e6, "uJ")
```

The sign convention: `i(Ltrace)` is positive into the TVS during the surge. The TVS power is `v(tvsv) * i(Ltrace)`. The ground node moves; measure the IC's actual ground reference, not the simulator's 0 V symbol.

> **Trap to avoid:** a TVS is not a wall. The current has to reach it, and the trace inductance is in series with the pin. A 15 nH loop at 30 A/ns produces 450 V before the TVS clamps.

> **Trap to avoid:** a “3.3 V” TVS is not guaranteed to clamp at 3.3 V. Its standoff voltage is below breakdown; at the surge current it may clamp at 6–10 V. Check the clamp voltage at the actual current and the IC's absolute maximum.

> **Trap to avoid:** series resistors and ferrites do not replace a clamp. They limit current and filter bandwidth; the IC's ESD cell or a local clamp still has to absorb the residual.

> **Trap to avoid:** a slot increases creepage, not clearance. Conformal coating is not a substitute for the standard's clearance, and it can hide contamination.

> **Trap to avoid:** a ferrite bead is not a resistor. Its impedance is frequency-dependent, it can resonate with capacitors, and it has a saturation current. Check the impedance curve and the DC bias.

> **Trap to avoid:** a via is not a 2 A connector. A 0.3 mm via with 25 µm plating has only about 0.024 mm² of copper. Use a via array for power and return.

> **Trap to avoid:** the stackup is not a suggestion. If the fab etches 0.35 mm traces to 0.30 mm, a 50 Ω line becomes 55–60 Ω. Put the impedance coupon on the panel and measure it.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---|---|---|---|
| TVS clamp at 50 mA | 6.35 V | 6.354 V | <0.1% | Model breakdown |
| TVS clamp at 1 A | 6.52 V | 6.518 V | <0.1% | $B_V+I R_s$ |
| TVS clamp at 30 A | 8.10 V | 8.100 V | <0.1% | Model $R_s$ |
| TVS clamp at 40 A | 8.61 V | 8.611 V | <0.1% | Model $R_s$ |
| 1.5 nH loop peak | 53.1 V | 53.09 V | 0.02% | Ideal $L\,di/dt$ |
| 15 nH loop peak | 458.1 V | 458.05 V | 0.01% | Ideal $L\,di/dt$ |
| 50 nH loop peak | 1508.1 V | 1507.95 V | 0.01% | Ideal $L\,di/dt$ |
| 1.5 nH ground bounce | 15.0 V | 15.0 V | <0.1% | $L_g\,di/dt$ |
| 15 nH ground bounce | 150.0 V | 150.0 V | <0.1% | $L_g\,di/dt$ |
| 50 nH ground bounce | 450.0 V | 450.0 V | <0.1% | $L_g\,di/dt$ |
| TVS energy, 60 ns | 14.6 µJ | 14.8 µJ | 1.4% | Rectangular approximation |
| TVS peak power, 1.5 nH | 243 W at clamp | 692 W | — | Inductive overshoot |
| TVS peak power, 15 nH | 243 W at clamp | 4.67 kW | — | Inductive overshoot |
| TVS peak power, 50 nH | 243 W at clamp | 13.0 kW | — | Inductive overshoot |
| 10 Ω IC peak | ≤53 V | 32.98 V | — | TVS and RC |
| 100 Ω IC peak | 8.1 V steady | 8.09 V | 0.1% | TVS clamp |
| TVS capacitance at 100 MHz | 15.9 Ω | — | — | $1/(2\pi fC)$ |
| Ferrite IL, 100 Ω at 100 MHz | 9.54 dB | — | — | 50 Ω system |
| Trace width, 1 A, 10 °C | 0.30 mm | — | — | IPC-2221 estimate |
| Via current, 0.3 mm, 25 µm | 0.24–0.71 A | — | — | $J=10$–30 A/mm² |

> **Trap to avoid:** the comparison table's “hand” column uses ideal $L\,di/dt$. The simulation's peak TVS power is much higher than the steady clamp power because the TVS momentarily supports the inductive overshoot. Do not size the TVS from the 8 V clamp alone; check the peak current, the pulse duration, and the package's surge curve.

---

## 7. Numericals to solve

1. **ESD loop.** An 8 kV contact discharge has a 30 A peak and a 1 ns rise. The connector-to-TVS path is 8 nH and the TVS ground return is 2 nH. Calculate the inductive drop, the local ground bounce, and the pin voltage if the TVS clamps at 9 V. What loop inductance would keep the pin below 60 V?

2. **TVS energy.** A TVS clamps at 10 V while carrying a 30 A, 60 ns pulse. Calculate the peak power and the energy. If the pulse repeats 10 times per second, what is the average power? Why is the average power not enough to choose the TVS?

3. **Series resistor.** A 30 A surge reaches a 10 Ω series resistor behind a TVS clamped at 8 V. What is the resistor current, the resistor peak power, and the energy in a 60 ns pulse? Repeat for 100 Ω. What else must absorb the current?

4. **Creepage.** A 250 Vrms reinforced barrier uses 8 mm creepage and 5 mm clearance. Calculate the average electric field in each case. Why are the two numbers different? What does a 1 mm slot do to each?

5. **Trace width.** A 2 A external trace is allowed a 10 °C rise on 1 oz copper. Use the IPC-2221 relation to estimate the cross-section and width. What width would you choose for production, and why?

6. **Via array.** A 0.3 mm drill has 25 µm plating. Estimate the copper cross-section and the current per via at 10 A/mm² and 30 A/mm². How many vias would you use for a 3 A power path?

7. **Ferrite bead.** A bead has 100 Ω at 100 MHz, 10 Ω at 10 MHz, and 0.05 Ω DC resistance. It carries 1 A. Calculate the insertion loss at 100 MHz and 10 MHz in a 50 Ω system, the DC drop, and the DC power. What happens if the bead saturates at 1.5 A?

8. **EMC loop.** A switching loop has 10 nH and a 1 A current with a 10 ns edge. Calculate the inductive voltage. Repeat for 100 nH. What layout change reduces the answer, and why is the return path part of the loop?

**Selected checks:**

- (1) $V_L=(8+2)\,\text{nH}\times30\,\text{A/ns}=300\,\text{V}$; ground bounce $2\times30=60\,\text{V}$; pin $309\,\text{V}$. For $V_{pin}\le60\,\text{V}$, $(L_t+L_g)\le(60-9)/30=1.7\,\text{nH}$—a connector-edge TVS with a via-in-pad return, not a 10 mm trace.
- (2) $P=10\times30=300\,\text{W}$; $E=300\times60\,\text{ns}=18\,\mu\text{J}$; average at 10 Hz is $180\,\mu\text{W}$. The pulse thermal impedance and the 30 A current density set the die temperature, not the average.
- (3) 10 Ω: $I\approx(8-3.3)/10=0.47\,\text{A}$ if the IC clamps at 3.3 V; $P_R\approx2.2\,\text{W}$; $E\approx0.13\,\mu\text{J}$. 100 Ω: 47 mA, 0.22 W, 13 nJ. The IC clamp still sinks the current; the resistor only limits it.
- (4) 250/8 = 31.3 V/mm; 250/5 = 50 V/mm. Clearance is through air and set by transients; creepage is along the surface and set by working voltage, pollution, and CTI. A 1 mm slot adds roughly twice the board thickness of surface path but does not change the air clearance.
- (5) $A=(2/(0.048\times2.754))^{1/0.725}=42.4\,\text{mil}^2$; $w=42.4/1.378=30.8\,\text{mil}=0.78\,\text{mm}$. Use 1.0 mm for margin and check the connector/fuse.
- (6) $A=\pi(0.3)(0.025)=0.0236\,\text{mm}^2$; at 10 A/mm², 0.236 A/via; at 30 A/mm², 0.707 A/via. For 3 A, use at least 6 vias at the conservative rating, and place them in a array.
- (7) 100 MHz: $20\log(1+100/50)=9.54\,\text{dB}$; 10 MHz: $1.58\,\text{dB}$; DC drop $50\,\text{mV}$; DC power $50\,\text{mW}$. If the bead saturates at 1.5 A, its impedance collapses during a 2 A transient and the filter stops working.
- (8) $V=10\,\text{nH}\times1\,\text{A}/10\,\text{ns}=1\,\text{V}$; $100\,\text{nH}$ gives 10 V. Shrink the loop and put the return current directly under the outgoing trace; the return path is part of the loop, so a broken plane makes the inductance much larger.

---

## Errata and traps

- **The ESD source is an ideal 30 A/ns current ramp.** IEC 61000-4-2 has a finite rise time, a decay, and a gun/cable resonance. The simulation shows the scaling law; it does not certify immunity.
- **The TVS model has a constant $R_s$ and no package inductance.** A real TVS has bond-wire inductance, a nonlinear breakdown, temperature dependence, and a surge-history effect. The 8.1 V clamp at 30 A is a lesson number, not a guaranteed datasheet value.
- **The “ground” in the ESD bench is a 0 V ideal node with a series inductor.** A real board has a ground plane, a chassis, and a cable. The local ground bounce can be larger or smaller depending on the return path. Measure it with a differential probe, not a scope ground clip.
- **The series-resistor bench has no IC ESD cell.** It shows the voltage at the IC pin, not the current through the IC's clamp. A real IC may clamp at 3.3 V plus a diode drop, or it may not clamp at all. Read the IC's absolute maximum and its ESD diode rating.
- **The 100 pF IC input is a lumped model.** A real input has package inductance, bond wires, and a nonlinear ESD cell. The 10 ns RC is a first-order picture, not a full transient model.
- **The creepage/clearance numbers are examples.** The applicable standard, pollution degree, material group, altitude, and insulation type govern. A 5 mm/3 mm table minimum is not a licence to ignore transients, humidity, or manufacturing tolerances.
- **A slot is not a universal fix.** It increases creepage, but it can trap contamination, reduce mechanical strength, and create an air gap that changes clearance. Use it deliberately, and keep copper and solder out of the slot.
- **Conformal coating is not a substitute for clearance.** It can improve pollution resistance, but the standard may still require the uncoated distance, and coating defects are common at sharp corners and connector pins.
- **The ferrite bead is a lossy reactance, not a resistor.** Its impedance varies with frequency, DC bias, and temperature. It can resonate with a capacitor and create a peak instead of a loss.
- **The DFM numbers are generic.** Every fab has different minimums. Get the capability sheet and run the fab's DRC, not a generic online calculator.
- **EMC compliance is system-level.** The board, the enclosure, the cables, the grounding, and the firmware all matter. A board that passes a near-field scan can still fail a radiated-emissions test in the chamber.

---

## Pre-fab checklist

1. **Stackup and impedance:** fab drawing, dielectric thickness, copper weight, target $Z_0$, impedance coupon.
2. **DRC:** fab's rules loaded, not just the CAD default. Check annular ring, drill aspect, soldermask, silkscreen, and courtyard.
3. **Creepage/clearance:** barrier review against the applicable standard; no copper, vias, or test points in the gap.
4. **ESD:** connector-edge TVS, short return, series resistor, local clamp, protected pins.
5. **Return paths:** no plane splits under high-speed traces; return via next to every signal via that changes reference.
6. **Decoupling:** via pair at each capacitor pad; bulk and ceramic placement; anti-resonance checked.
7. **EMC:** switching loops small, cables and connectors filtered, chassis ground bonded, clock traces short.
8. **Thermal:** copper area, thermal vias, airflow, and hot components separated from sensitive ones.
9. **Test:** test points, fiducials, bed-of-nails access, JTAG, current-sense points.
10. **Documentation:** fab notes, assembly notes, polarity, pin 1, and a first-article test plan.

**Stop point:** this is the end of the ten-lesson PCB foundation. The next batch starts with component maths and power: resistors and shunts, capacitors, magnetics, linear regulators, and switched-mode supplies.

**Safety note:** mains, motor buses, and high-voltage capacitors can kill. Use an isolated supply, a differential probe with the correct CAT rating, a bleeder resistor, and a one-hand rule. Do not work on live mains alone.
