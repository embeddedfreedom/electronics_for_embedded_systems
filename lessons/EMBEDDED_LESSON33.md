# Embedded Lesson 33 — System Integration, Grounding, Shielding, EMC, and Bring-Up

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


**Reference:** IEC 61000 series (EMC immunity/emission, ESD, EFT, surge); CISPR 11/CISPR 22/CISPR 32 conducted and radiated emission limits; IEC 60664-1 and IEC 62368-1 (insulation coordination, creepage, clearance, touch current); safety-agency Y/X capacitor ratings; common-mode choke and ferrite datasheets (impedance vs frequency, saturation, current); LISN and EMC pre-compliance application notes; PCB grounding/shielding/stackup references; Lesson 3 on return paths; Lesson 8 on power distribution; Lesson 10 on EMC/ESD/safety; Lesson 21 on isolation; Lesson 22 on gate drive; Lesson 27 on power-stage layout; Lesson 28 on DC link/braking; Lesson 30–32 on communications and connectors.

**Why this lesson:** a mixed-signal motor or industrial board can pass every functional test on the bench and fail EMC, fail safety, or fail intermittently in the field because the system architecture is wrong. A 1 mH common-mode choke and 2 nF of Y capacitance can attenuate common-mode noise by tens of dB, but the same network can create a resonance, exceed touch-current limits, or be bypassed by a long shield pigtail. A board with a solid ground plane can still radiate because the motor cable shield is bonded through a 50 nH wire. Firmware sees the consequences: ADC noise, encoder glitches, communication errors, false faults, and resets during ESD/EFT. System integration is the discipline of making the return path, shield, chassis, filter, and isolation barrier intentional—then proving it with measurements and a bring-up sequence. This lesson derives the common-mode/differential-mode filter behavior, the shield-pigtail inductance penalty, the Y-capacitor leakage limit, and the pre-compliance/bring-up workflow.

---

## 1. Concept

### 1.1 The four “grounds” and why names are not enough

A real system has several conductors that people casually call “ground”:

```text
  Protective earth (PE) ── chassis/enclosure ── cable shields / mounting bosses
          │                         │
          │ safety bond             │ EMC/chassis return (short, wide, low-L)
          │                         │
  Signal/reference ground (GND) ────┤ (intentional bond point / architecture)
          │                         │
  Power ground (PGND) ──────────────┘ (high-current switching return)
          │
  Isolated ground (IGND) ── separated by isolation barrier; no copper crossing
```

- **Protective earth/chassis** is a safety conductor and an EMC reference. It carries fault current and shield/ESD/transient current. It must be bonded to the enclosure, connector shields, and any exposed metal with a low-impedance connection.
- **Signal/reference ground** is the 0 V reference for ADCs, logic, and communication transceivers. It carries signal return currents and must be quiet relative to the signals it references.
- **Power ground** is the high-current return of the switching stage, DC link, gate drivers, and motor. It carries fast $di/dt$ currents; its inductance creates ground bounce and common-mode voltage.
- **Isolated ground** is a separate reference behind a galvanic barrier (isolated DC-DC, digital isolator, isolated transceiver). No copper, ground pour, or shield may bridge the barrier unless it is an explicitly rated Y-capacitor/transformer path.

The names do not create separation by themselves. A net named `AGND` tied to `PGND` at a random via is not a star ground. A split plane with a high-speed trace crossing the split is worse than a solid plane. The architecture must define where current flows at DC, at the switching frequency, at the EMC band (30 MHz–1 GHz), and during ESD/surge. Then the layout must implement that architecture.

### 1.2 Return current: path of least impedance

At DC, return current follows the path of least resistance. At high frequency, it follows the path of least inductance, which means it flows directly under or beside the forward conductor, in the nearest solid reference plane. Key consequences:

- **Do not cut the reference plane under a fast signal or a switching loop.** A slot forces the return current to detour around the slot, increasing loop area and inductance, radiating and coupling noise.
- **Keep the hot loop small.** The DC-link capacitor → high-side/low-side switch → shunt/return loop is the main differential-mode (DM) emitter. Lesson 27 quantifies the loop inductance. Layout and decoupling are the first EMC fix; filters cannot fix a huge loop efficiently.
- **Separate noisy and quiet regions by placement and copper geometry, not by random plane splits.** Keep the power stage, gate drive, current-sense amplifier, analog front end, MCU, and connectors in intentional zones. A solid reference plane with controlled component placement and return currents is usually better than an arbitrarily split plane.
- **Provide a defined bridge between PGND and GND** where the architecture requires it. The bridge may be a direct short at one point (low-frequency/safety) or a controlled impedance/ferrite/capacitor network; it must be analyzed for the frequencies of interest and for fault current.
- **Measure ground difference with a differential probe** during switching. A DC meter reading 0 V does not mean the grounds are quiet; a 10 MHz ground bounce can be volts.

### 1.3 Common-mode and differential-mode noise

EMC problems are easier to reason about by separating the two propagation modes:

- **Differential-mode (DM)** current flows out on one conductor and returns on the other (supply/return, phase/return). It is driven by the switching loop, input capacitor ripple, and DC-link current pulses. DM filters use X capacitors across the lines and series differential chokes/inductors. DM current is confined by the cable pair if the loop is small.
- **Common-mode (CM)** current flows out on all conductors in the same direction and returns through chassis/earth/parasitics. It is driven by high $dv/dt$ nodes (switch-node, motor phase, transformer) coupling through parasitic capacitance to chassis/earth, and by cable shields/connectors. CM current turns the whole cable into an antenna. CM filters use common-mode chokes (high impedance to common-mode current, low impedance to differential current) and Y capacitors from each line to chassis/earth.

A motor drive's switch node slews tens of V/ns; the motor cable has capacitance to the enclosure/earth (tens to hundreds of pF per metre). That capacitance converts $dv/dt$ into CM current:

$$i_{CM}=C_{par}\frac{dv}{dt}.$$

Even a 200 pF cable path with a 10 V/ns edge produces 2 A of peak CM current. The current is impulsive and broadband; it contains switching harmonics and edge energy well into the tens/hundreds of MHz. The CM choke must present high impedance across that band and must not saturate; the Y capacitors must provide a short return to chassis without exceeding touch-current limits.

### 1.4 Common-mode filter: choke, Y capacitors, and the real source/load

The lesson bench models a single-phase common-mode path with a voltage source, source resistance, common-mode choke, total Y capacitance to chassis, and a load resistance:

```text
  V_cm ── Rs 25 Ω ── L_cm 1 mH ──┬── C_Y 2 nF ── chassis
                                 │
                                 └── R_load 25 Ω ── chassis
```

The output is the common-mode voltage at the board side of the filter (`cm2`). In a real system the source is not an ideal 25 Ω voltage source: it is a switching converter/motor cable with a distributed CM source impedance, and the load is the board's CM impedance to chassis. The bench's 25 Ω/25 Ω is a simplified 50 Ω CM system used to compare the filter's CM attenuation with the differential-mode path.

With $Z_C=1/(j\omega C_Y)$ and $Z_p=R_{load}\parallel Z_C$:

$$H_{CM}(j\omega)=\frac{Z_p}{R_s+j\omega L_{CM}+Z_p}.$$

Multiplying by $1+j\omega R_{load}C_Y$ gives the closed form:

$$H_{CM}(j\omega)=\frac{R_{load}}{R_s+R_{load}-\omega^2 L_{CM}R_{load}C_Y+j\omega(L_{CM}+R_sR_{load}C_Y)}.$$

The DM path is the same filter's leakage inductance between the lines, with a 50 Ω source and 100 Ω load:

```text
  V_dm ── Rs 50 Ω ── L_leak 2 µH ── R_load 100 Ω ── return
```

$$H_{DM}(j\omega)=\frac{R_{load}}{R_s+R_{load}+j\omega L_{leak}}.$$

The DM baseline is already 100/(50+100)=0.667 (−3.52 dB) because the source and load form a divider. The leakage inductance is small (2 µH), so the DM signal passes up to megahertz and only rolls off at high frequency:

- 100 kHz: $X_{Lleak}=1.26\,\Omega$, $|H|=0.6666$ (−3.52 dB).
- 1 MHz: $X=12.57\,\Omega$, $|H|=0.6643$ (−3.55 dB).
- 10 MHz: $X=125.7\,\Omega$, $|H|=0.5110$ (−5.83 dB).
- 100 MHz: $X=1256.6\,\Omega$, $|H|=0.0790$ (−22.05 dB).

The CM path, by contrast, is strongly filtered by the 1 mH choke and 2 nF Y capacitance. The undamped CM choke/capacitor characteristic frequency is

$$f_{LC}=\frac{1}{2\pi\sqrt{L_{CM}C_Y}}=\frac{1}{2\pi\sqrt{1\,\text{mH}\cdot2\,\text{nF}}}=112.5\ \text{kHz},$$

and the characteristic impedance is

$$Z_0=\sqrt{\frac{L_{CM}}{C_Y}}=\sqrt{\frac{1\,\text{mH}}{2\,\text{nF}}}=707\ \Omega.$$

That $Z_0$ is much larger than the 25 Ω source and 25 Ω load. The load is in parallel with the Y capacitor, so the network is heavily damped rather than a high-Q series resonance; the transfer falls monotonically. The bench gives:

- 100 kHz: 0.03969 (−28.03 dB).
- 1 MHz: 0.003800 (−48.40 dB).
- 10 MHz: 0.0001207 (−78.37 dB).
- 100 MHz: $1.2659\times10^{-6}$ (−117.95 dB).

At midband (roughly 100 kHz–3 MHz) the series choke dominates and the response falls at about 20 dB/decade; above the frequency where the Y capacitor shunts the load ($\omega R_{load}C_Y\approx1$, about 3.2 MHz for 25 Ω × 2 nF), the capacitor and choke form a second-order path and the response falls at about 40 dB/decade. The bench confirms 10 MHz→100 MHz is 39.6 dB, almost exactly 40 dB/decade. The lesson: the CM choke blocks CM current; the Y capacitors provide the return path; the DM signal sees mostly the small leakage inductance and passes through. The real design must check the CM choke's impedance over frequency (it has self-resonance and winding capacitance), its saturation/current rating, the Y-capacitor safety rating and leakage current, and the actual source/load impedances. An unloaded or high-impedance CM source can create a resonance with the Y capacitors even if this 25 Ω bench does not peak; measure the real CM impedance.

### 1.5 Y capacitors, leakage current, and safety

Y capacitors connect a line or circuit to chassis/earth. They must be safety-rated (Y1/Y2 or the applicable class), rated for the working voltage and transients, and sized so the touch/leakage current stays within the product safety limit. For a sinusoidal line voltage $V$ at frequency $f$, the current through a total Y capacitance $C_Y$ to earth is

$$I_{leak}=2\pi f C_Y V.$$

At 230 V rms, 50 Hz:

- 2 nF: $I=2\pi(50)(2\times10^{-9})(230)=144.5\,\mu\text{A}$.
- 4.7 nF: $339.6\,\mu\text{A}$.
- 10 nF: $722.3\,\mu\text{A}$.

Touch-current limits depend on the product class, earthing, and standard (for example, Class I/Class II limits differ; medical/industrial/product standards have their own limits). The calculation is not a permission slip to use any capacitor: check the applicable standard, the capacitor's Y rating, its voltage/transient rating, creepage/clearance, and the failure mode (a Y capacitor must not fail short in a way that violates safety). On a 48 V SELV motor drive, a Y capacitor to chassis is still a path for CM current and may be limited by leakage/EMC/safety requirements; do not fit an ordinary 50 V ceramic from a field/line node to chassis. X capacitors across the lines need a discharge resistor/time constant so the plug pins are not hazardous after unplug; check the standard.

The CM choke also has a safety/thermal role: it must carry the line/load current without saturating, have the required insulation/creepage, and not overheat. A three-phase motor CM choke must be wound so the differential load currents cancel in the core; a single-phase input choke must be rated for the input rms current and any DC bias. Saturation turns a 1 mH choke into a low-inductance wire and removes the CM attenuation at the worst moment.

### 1.6 Shields and pigtails: inductance is the whole story

A cable shield is effective only if its connection to chassis has low transfer impedance at the frequencies that matter. A long pigtail—a wire from the shield braid to a chassis screw—is an inductor:

$$V_{shield}=j\omega L_{pigtail} I_{CM}.$$

The lesson bench injects 1 A AC common-mode current through a 5 nH or 50 nH shield bond inductance and measures the voltage across it:

- 5 nH: $V=2\pi f L I$ gives 3.14 mV at 100 kHz, 31.4 mV at 1 MHz, 314 mV at 10 MHz, and 3.14 V at 100 MHz.
- 50 nH: ten times those: 31.4 mV, 314 mV, 3.14 V, and 31.4 V.

In dB relative to 1 V (for a 1 A CM current), the 5 nH values are −50.06, −30.06, −10.06, and +9.94 dB; the 50 nH values are −30.06, −10.06, +9.94, and +29.94 dB. The absolute current matters: 1 A is a large CM current, but the relation is linear. At 1 mA, the 5 nH/100 MHz voltage is 3.14 mV; at 100 mA it is 314 mV. The point is the scaling: 50 nH is ten times worse than 5 nH at every frequency, and even 5 nH is already 3.14 V per amp at 100 MHz. A 100 mm wire pigtail is often 80–100 nH; a short wide braid or a 360° clamp can be below a few nH. The shield bond must be short, wide, and circumferential; a single long wire to a distant chassis screw is an antenna, not a shield termination.

**Where to bond the shield?** There is no universal one-end/both-end answer:

- **Low-frequency/audio/sensitive analog shields** may be bonded at one end to avoid 50/60 Hz ground-loop current; the other end can be left open or capacitively coupled.
- **High-frequency/EMC shields and cable shields on industrial/motor cables** usually need a 360° bond to chassis at the enclosure entry (and often at both ends) to control RF common-mode current. The chassis/enclosure provides the common-mode return; the shield is not the signal ground.
- **Never carry signal return current on the shield.** Use a dedicated reference/return conductor or isolation; the shield carries CM/ESD current to chassis.
- **Do not use a long pigtail to a board ground pad.** Bond the shield to the connector shell/chassis at the enclosure wall, with a short wide connection or an EMC cable gland/clamp. If the shield enters the PCB, use a shielded connector with a chassis bond and keep the shield current off the signal ground.

### 1.7 EMC architecture: source, path, victim

EMC fixes are most effective at the source, then the coupling path, then the victim. A practical order:

1. **Reduce the source:** shrink the hot loop (Lesson 27), add local decoupling, use a snubber or slow the gate edge within loss limits, use spread-spectrum/dithering if allowed, keep switch-node copper small, and place the DC-link capacitor close to the bridge.
2. **Control the path:** layout/return plane, shield/chassis bond, cable routing (separate motor/power from signal/encoder/communications), common-mode choke/Y capacitors at the enclosure entry, ferrites on cables, and isolation where ground offsets are large.
3. **Harden the victim:** differential signaling, filters at the connector, ESD/TVS, isolated transceivers, firmware error handling, watchdog, and reset recovery. Do not use firmware to mask an EMC failure; but good firmware can recover from a transient without locking up.

A metal enclosure is not automatically a shield: seams, cable openings, vents, and connector cutouts leak. Bond the PCB chassis ground to the enclosure at multiple points around the perimeter for RF; keep the enclosure seams/gaskets conductive; keep high-speed/high-dv/dt traces away from openings; use a shield partition or feedthrough for cables; and keep the isolation barrier clear. For a non-conductive enclosure, the PCB's CM return and cable shield architecture must be designed without relying on a metal chassis; this is harder and must be tested.

### 1.8 Pre-compliance and bring-up

EMC pre-compliance is a development tool, not a certification shortcut. A typical bench setup:

- **LISN (line impedance stabilization network)** on the input supply for conducted emissions (usually 150 kHz–30 MHz); measure with a spectrum analyzer, quasi-peak/average detectors, and compare with the applicable limit with margin.
- **Near-field probes** (H-field loop, E-field stub) to locate hot loops, cables, connectors, and shield leaks on the board. Use them to compare before/after fixes; they are qualitative, not compliance measurements.
- **Current probe** on cables to measure common-mode current; a long cable with high CM current is an antenna. Compare CM current with/without the shield bond, choke, and Y capacitors.
- **Radiated pre-scan** in a semi-anechoic room, TEM cell, or with a calibrated antenna at a test house; an open bench is noisy and not quantitative, but it can reveal harmonics and resonances.
- **Immunity tests** (ESD, EFT, surge) with the product's test plan; verify not only survival but recovery and no corruption/latch-up.
- **Safety tests** (hi-pot/isolation, touch current/leakage, creepage/clearance) before connecting to a customer/field supply. Do not defeat PE or Y-cap safety.

Bring-up sequence for a mixed-signal power board:

1. **Unpowered:** inspect, check for shorts, verify component orientation, measure rail-to-ground resistances, verify isolation barrier clearance, check shield/chassis continuity, and confirm the ground architecture on the schematic/layout.
2. **Current-limited logic power:** bring up the control rails without the power stage or motor. Verify 3.3 V/5 V, reference, clock, reset, debug access, and quiescent current. Check for back-powering through interfaces.
3. **Isolated supply:** if the control domain is isolated, verify the isolated rail and its load/regulation before connecting the power stage; check barrier leakage/CMTI if applicable.
4. **Power stage with a DC supply and current limit:** start with the bus current limit low, verify gate signals with differential probes, check dead time and shoot-through (Lesson 22), then increase bus voltage/current gradually. Verify DC-link ripple, hot-loop overshoot, shunt signals, and fault trip on the bench.
5. **Communication/encoder:** verify each interface at low speed then full speed; check shield/chassis and common-mode behavior; run error-counter soak tests.
6. **Firmware integration:** test state machine, safe reset, fault latch, watchdog, and recovery. Inject faults (overcurrent, bus UV/OV, encoder loss, communication loss, reset during PWM) and verify safe behavior.
7. **Thermal/continuous:** run at rated load in the enclosure; measure MOSFETs, magnetics, shunts, connectors, and board temperatures; check derating.
8. **EMC pre-scan:** conducted/near-field/radiated pre-scan; fix source/path issues and repeat. Test ESD/EFT/surge and verify recovery.
9. **Documentation:** record all measurements, cable/shield configurations, filter values, firmware version, and test conditions. A result without the configuration is not evidence.

---

## 2. Hand derivation

### 2.1 CM and DM transfer functions

For the CM network:

$$Z_p=\frac{R_L}{1+j\omega R_L C_Y},\qquad H_{CM}=\frac{Z_p}{R_s+j\omega L+Z_p}.$$

Substituting $Z_p$ and clearing the fraction:

$$H_{CM}=\frac{R_L}{(R_s+j\omega L)(1+j\omega R_LC_Y)+R_L}
=\frac{R_L}{R_s+R_L-\omega^2 L R_L C_Y+j\omega(L+R_sR_LC_Y)}.$$

At DC, $H_{CM}=R_L/(R_s+R_L)=25/50=0.5$ (−6.02 dB). At 100 kHz:

$$ \omega=2\pi\times10^5=6.283\times10^5\,\text{rad/s},$$

$$ \omega L=628.3\,\Omega,\quad \omega R_L C_Y=6.283\times10^5\times25\times2\times10^{-9}=0.03142,$$

$$Z_p\approx25-j0.785\,\Omega,\quad |Z_p|\approx24.99\,\Omega,$$

$$|R_s+j\omega L+Z_p|\approx|49.98+j627.5|=629.5\,\Omega,$$

$$|H_{CM}(100\,\text{kHz})|=\frac{24.99}{629.5}=0.03969,\quad -28.03\,\text{dB}.$$

At 1 MHz:

$$ \omega L=6283\,\Omega,\quad \omega R_L C_Y=0.3142,$$

$$Z_p=\frac{25}{1+j0.3142}=22.75-j7.15\,\Omega,\quad |Z_p|=23.85\,\Omega,$$

$$|R_s+j\omega L+Z_p|\approx|47.75+j6276|=6276\,\Omega,$$

$$|H_{CM}(1\,\text{MHz})|=\frac{23.85}{6276}=0.00380,\quad -48.40\,\text{dB}.$$

At 10 MHz, $\omega L=62.83\,\text{k}\Omega$ and $Z_p\approx25\,\Omega$ (the 2 nF capacitor has $X_C=7.96\,\Omega$, so $Z_p$ is about $7.7-j0.8\,\Omega$? Wait compute: $Z_p=R_L\parallel(-j7.96)$; $R_L=25$ is much larger, so $Z_p\approx -j7.96$ with a small real part; the exact bench value is 0.0001207). The dominant denominator term is $\omega^2 L R_LC_Y$; let us check: $\omega^2=3.948\times10^{15}$; $L R_LC_Y=10^{-3}\times25\times2\times10^{-9}=5\times10^{-11}$; product $=1.974\times10^5\,\Omega$; the $j\omega L$ term is $6.283\times10^4\,\Omega$; numerator $R_L$? Wait after multiplying, numerator is $R_L=25$; $|H|\approx25/\sqrt{(1.97e5)^2+(6.28e4)^2}=25/2.07e5=0.0001208$. Yes matches. At 100 MHz, real term is $10^4$ times larger (because $\omega^2$), numerator 25, giving $1.266\times10^{-6}$.

The DM transfer:

$$H_{DM}=\frac{R_L}{R_s+R_L+j\omega L_{leak}}.$$

At 100 kHz, $\omega L_{leak}=1.257\,\Omega$, $|H|=100/\sqrt{150^2+1.257^2}=0.6666$. At 1 MHz, $X=12.57\,\Omega$, $|H|=0.6643$. At 10 MHz, $X=125.7\,\Omega$, $|H|=0.5110$. At 100 MHz, $X=1256.6\,\Omega$, $|H|=0.0790$.

### 2.2 Characteristic frequency and damping

The undamped CM characteristic is

$$f_{LC}=\frac{1}{2\pi\sqrt{LC}}=\frac{1}{2\pi\sqrt{1\times10^{-3}\times2\times10^{-9}}}=112.5\ \text{kHz},$$

and

$$Z_0=\sqrt{\frac{L}{C}}=\sqrt{\frac{1\times10^{-3}}{2\times10^{-9}}}=707.1\,\Omega.$$

If the network were a simple series LC with 50 Ω total resistance, its Q would be high. Here the capacitor is in parallel with the 25 Ω load and the source sees the choke in series; the load is comparable to or below the source resistance and far below $Z_0$, so the transfer is heavily damped and has no gain peak. The bench's monotonic attenuation (−28 dB at 100 kHz, −48 dB at 1 MHz, −78 dB at 10 MHz, −118 dB at 100 MHz) confirms that. This is a useful contrast to Lesson 32's Bob Smith network: the same LC values can resonate strongly when the circuit topology and load are different. Never quote a choke/capacitor value without the source/load topology.

### 2.3 Y-capacitor leakage

$$I_{leak}=2\pi f C_Y V.$$

At 230 V rms/50 Hz:

$$C_Y=2\,\text{nF}:\quad I=2\pi(50)(2\times10^{-9})(230)=1.445\times10^{-4}\,\text{A}=144.5\,\mu\text{A}.$$

$$C_Y=4.7\,\text{nF}:\quad I=339.6\,\mu\text{A}.$$

$$C_Y=10\,\text{nF}:\quad I=722.3\,\mu\text{A}.$$

The Y capacitors in the bench total 2 nF; that is one of many possible values. The product standard sets the allowable touch current, and the capacitor must be safety-rated. At 400 Hz aircraft/industrial frequency, the leakage is 8×; at 230 V/60 Hz, 1.2× the 50 Hz value. Do not size Y capacitors by EMC attenuation alone.

### 2.4 Shield pigtail voltage

For a sinusoidal common-mode current $I$ through an inductance $L$:

$$V=j\omega L I,\qquad |V|=2\pi f L I.$$

For $I=1$ A and $L=5$ nH:

- 100 kHz: $2\pi(10^5)(5\times10^{-9})(1)=3.142\times10^{-3}$ V.
- 1 MHz: $3.142\times10^{-2}$ V.
- 10 MHz: 0.3142 V.
- 100 MHz: 3.142 V.

For $L=50$ nH, every value is 10× larger: 31.4 mV, 314 mV, 3.14 V, and 31.4 V. In dB relative to 1 V: 5 nH gives −50.06, −30.06, −10.06, +9.94 dB; 50 nH gives −30.06, −10.06, +9.94, +29.94 dB. The absolute result scales with current; a 10 mA CM current at 100 MHz with 50 nH gives 0.314 V, which is already significant for a 3.3 V logic/analog interface.

### 2.5 Capacitive CM current from switching edges

$$i_{CM}=C_{par}\frac{dv}{dt}.$$

A motor cable with 100 pF/m and 2 m length has about 200 pF to chassis/earth. With a 10 V/ns switch-node edge:

$$i_{CM}=200\times10^{-12}\times10\times10^9=2.0\ \text{A peak}.$$

At 1 V/ns, the peak is 0.2 A. The edge rate, cable capacitance, and shield/chassis return path all matter. This is why slowing the switching edge (within loss limits), shortening the motor cable, using a shielded motor cable with a 360° chassis bond, and placing a CM choke/Y-capacitor filter at the enclosure entry are system-level decisions, not just firmware/schematic choices.

### 2.6 Emission/attenuation in dB

For a voltage or current ratio, $A_{dB}=20\log_{10}(|V_{out}/V_{in}|)$ for voltages (or 20 log for currents). A factor of 10 is 20 dB; 100 is 40 dB; 1000 is 60 dB. The CM filter bench goes from −28 dB at 100 kHz to −118 dB at 100 MHz, a 90 dB improvement across three decades, with about 40 dB/decade at the high end. But the real CM source current can be amperes at the switching edges and milliamperes at the EMC test frequencies; a filter's attenuation at 100 MHz helps only if the CM current reaches the filter and the filter's reference to chassis is low-inductance. A high-impedance CM return or a shield pigtail bypasses the filter and re-radiates the current on the cable side.

### 2.7 Ground-loop and shield-bond examples

A shield bonded at both ends between two enclosures with a 1 V/50 Hz ground difference can carry current $I=V/Z_{shield}$. At 50 Hz, the shield/ground loop impedance may be dominated by resistance (milliohms to ohms) and the current can be large; that current couples noise into the signal pair. At RF, the same shield bond is necessary to keep the cable from radiating. The resolution is an EMC/shield architecture: often a 360° chassis bond at both ends for RF, plus isolation or a common-mode choke/transformer to break the low-frequency ground loop; or one-end bonding for low-frequency shields plus a capacitive/EMI bond at the other end. Do not guess; define the frequency range and the safety/grounding requirement. The shield must never be the only safety earth path or the signal return.

---

## 3. Worked numerical example

**Example 33.1 — a 48 V, 10 A motor drive in a metal enclosure with a 2 m shielded motor cable, a 1 mH common-mode choke and 2 nF total Y capacitance at the DC input, and a control board inside the same enclosure.** The motor switches at 20 kHz with 10 V/ns edges; the control board has a 3.3 V ADC/encoder interface and an isolated CAN/RS-485 port.

1. **CM source.** The 2 m motor cable has about 200 pF to the enclosure/earth. At 10 V/ns, the peak CM current is $C\,dv/dt=200\,\text{pF}\times10\,\text{V/ns}=2$ A. At 1 V/ns it is 0.2 A. This current is impulsive and broadband; the CM choke/Y-cap filter and the motor-cable shield bond must handle it. Do not infer that the 2 A peak means 2 A continuous; it is an edge current, but it is enough to excite resonances and radiate.
2. **Filter attenuation.** With the bench's 25 Ω/25 Ω CM system, the 1 mH/2 nF filter gives 0.0397 at 100 kHz (−28.0 dB), 0.00380 at 1 MHz (−48.4 dB), 0.0001207 at 10 MHz (−78.4 dB), and $1.27\times10^{-6}$ at 100 MHz (−118 dB). At 10 MHz–100 MHz, the slope is 40 dB/decade. The DM path sees only 2 µH of leakage: 0.667 at 100 kHz (−3.52 dB), 0.511 at 10 MHz (−5.83 dB), and 0.079 at 100 MHz (−22.0 dB); the motor/input DM current at 20 kHz is essentially unaffected by the leakage.
3. **Y-capacitor leakage.** For 2 nF total to chassis at 230 V/50 Hz, the leakage is 144.5 µA. If 4.7 nF were used, it would be 339.6 µA; 10 nF would be 722 µA. Check the product standard and touch-current limit; use safety-rated Y capacitors and keep the chassis return short. Do not increase Y capacitance to fix an EMC problem without checking leakage/safety and resonance.
4. **Choke rating and resonance.** The 1 mH choke must carry the input current without saturating and must have the required isolation/creepage. Its self-resonance and winding capacitance limit high-frequency attenuation; a 1 mH choke may look inductive at 1 MHz but capacitive above its self-resonance. The CM network's characteristic frequency is 112.5 kHz and $Z_0=707\,\Omega$; in the bench's 25 Ω/25 Ω system it is heavily damped, but a high-impedance CM source or an unloaded cable could produce a resonance. Measure the actual CM impedance/current; do not rely only on the bench's monotonic curve.
5. **Shield bond.** A 50 nH pigtail (roughly a 100 mm wire to a chassis screw) with 1 A CM current produces 31.4 mV at 100 kHz, 314 mV at 1 MHz, 3.14 V at 10 MHz, and 31.4 V at 100 MHz. A 5 nH short wide bond produces 3.14 mV, 31.4 mV, 314 mV, and 3.14 V. Even 5 nH is not zero at 100 MHz; a 360° clamp or short wide chassis bond is required. Bond the motor-cable shield to the enclosure at the entry with a short 360° clamp, not a long wire pigtail, and do not carry signal return current on the shield.
6. **DV/DT and shield.** The motor cable's shield reduces the CM current that escapes the enclosure and provides a return path; the shield bond must be at the enclosure wall, and the cable should be routed away from the encoder/control cables. If the motor cable is unshielded, the 200 pF cable-to-earth capacitance becomes a direct CM path; the CM filter and layout must be more aggressive, and the radiated emissions will be worse.
7. **Ground architecture.** The 48 V power stage, DC-link capacitors, gate drivers, and shunts sit on PGND. The control board's 3.3 V reference is on GND, isolated from PGND by the barrier (or bonded at the defined point). The chassis/enclosure bonds to PE and to the cable shields/connectors. Keep the power-stage hot loop small (Lesson 27), the isolation barrier clear (Lesson 21), and the ESD/shield return short (Lesson 10/32). Do not route PGND switching current through the control board or the shield pigtail.
8. **Bring-up/pre-scan.** First power the control board current-limited without the motor; verify rails, clock, reset, debug, and the isolated rail. Then bring up the power stage with a DC supply and current limit; verify PWM, dead time, DC-link ripple, shunt trip, and thermal. Run the motor at low speed/current, then rated load. Before EMC testing, use a current probe on the motor/input cables and near-field probes on the board to find hot loops and shield leaks; compare CM current with the shield bond short vs long, and with the CM filter installed vs bypassed. Check conducted emissions with a LISN and radiated pre-scan; fix the source (loop, snubber, gate speed, layout) before adding filter components.
9. **Fault/EMC immunity.** Test ESD/EFT/surge on the enclosure/connectors/cables, and verify the firmware does not lock up: the hardware trip latch must keep the gate off, the MCU must recover or stay safe, and communication must report the fault. A reset during PWM must not cause a shoot-through or uncontrolled restart; the gate driver/pulldown and state machine must force a safe state.
10. **Acceptance evidence.** Record: ground architecture drawing, CM/DM filter values and measured attenuation, Y-cap leakage calculation and safety ratings, shield bond inductance/construction, CM current probe measurements, LISN/radiated pre-scan curves, ESD/EFT/surge results, thermal results, and firmware recovery logs. Re-test after any change to cable, shield, filter, layout, or gate drive.

---

## 4. Circuit

### 4.1 Common-mode filter: choke and Y capacitors, CM versus DM

**Netlist (`../embedded_sim/lesson33_cm_filter.cir`):**

```ngspice
* Lesson 33: common-mode filter, choke and Y capacitors, CM versus DM
* CM: 25 ohm source, 1 mH choke, 25 ohm load, 2 x 1 nF Y capacitors to chassis
Vac_cm cm 0 AC 1
Rcm_s cm cm1 25
Lcm cm1 cm2 1m
Cy cm2 0 2n
Rcm_l cm2 0 25
* DM: 50 ohm source, 2 uH leakage inductance, 100 ohm load
Vac_dm dm 0 AC 1
Rdm_s dm dm1 50
Lleak dm1 dm2 2u
Rdm_l dm2 0 100
.control
ac dec 20 100k 100Meg
setplot ac1
wrdata lesson33_cm_filter.txt v(cm2) v(dm2)
.endc
.end
```

![Schematic — Lesson 33: common-mode filter, choke and Y capacitors, CM versus DM](../figures/lesson-33-common-mode-filter-choke-and-y-capacitors-cm-versu.png)

![Waveform — Lesson 33: common-mode filter, choke and Y capacitors, CM versus DM](../graphs/lesson33_cm_filter.png)

The CM branch is a 1 V AC source with 25 Ω source resistance driving a 1 mH common-mode choke into a 25 Ω load in parallel with 2 nF of total Y capacitance to chassis (`cm2`). The DM branch is a separate 1 V AC source with 50 Ω source resistance driving the 2 µH differential leakage inductance into a 100 Ω load (`dm2`). The two branches are independent AC subcircuits; `wrdata` writes two complex vectors, so the file has six columns: `frequency, v(cm2) real, v(cm2) imag, frequency, v(dm2) real, v(dm2) imag`. Use columns 0–2 for CM and 3–5 for DM.

The CM response is 0.03969 (−28.03 dB) at 100 kHz, 0.003800 (−48.40 dB) at 1 MHz, 0.0001207 (−78.37 dB) at 10 MHz, and $1.2659\times10^{-6}$ (−117.95 dB) at 100 MHz. The DM response is 0.6666 (−3.52 dB) at 100 kHz, 0.6643 (−3.55 dB) at 1 MHz, 0.5110 (−5.83 dB) at 10 MHz, and 0.0790 (−22.05 dB) at 100 MHz. The bench is a voltage-driven, fixed-impedance model; a real CM source is a distributed current/voltage source through parasitic capacitance, and the actual CM attenuation depends on the source/load impedances, choke self-resonance, and Y-cap placement. The model demonstrates the topology and the 20→40 dB/decade behavior, not a certification result.

### 4.2 Shield pigtail inductance: 5 nH versus 50 nH at 1 A common-mode

**Netlist (`../embedded_sim/lesson33_shield_pigtail.cir`):**

```ngspice
* Lesson 33: shield pigtail inductance, 5 nH versus 50 nH at 1 A common-mode
Iac1 0 s1 AC 1
L1 s1 0 5n
Iac2 0 s2 AC 1
L2 s2 0 50n
.control
ac dec 20 100k 100Meg
setplot ac1
wrdata lesson33_shield_pigtail.txt v(s1) v(s2)
.endc
.end
```

![Schematic — Lesson 33: shield pigtail inductance, 5 nH versus 50 nH at 1 A common-mode](../figures/lesson-33-shield-pigtail-inductance-5-nh-versus-50-nh-at-1-a.png)

![Waveform — Lesson 33: shield pigtail inductance, 5 nH versus 50 nH at 1 A common-mode](../graphs/lesson33_shield_pigtail.png)

Two independent AC current sources each inject 1 A through a 5 nH (`s1`) or 50 nH (`s2`) inductor to ground. The voltage across the inductor is the common-mode voltage developed by the shield bond inductance: $V=j\omega LI$. The AC file has two complex vectors and six columns: `frequency, v(s1) real, v(s1) imag, frequency, v(s2) real, v(s2) imag`. The 5 nH branch gives 3.142 mV at 100 kHz, 31.42 mV at 1 MHz, 0.3142 V at 10 MHz, and 3.142 V at 100 MHz; the 50 nH branch is exactly 10× larger. In dB relative to 1 V, the 5 nH branch is −50.06 dB at 100 kHz and +9.94 dB at 100 MHz; the 50 nH branch is −30.06 dB to +29.94 dB. Because the current is 1 A, the dB values are dBV for this excitation; scale linearly for other currents. The model is two ideal inductors, not a real pigtail/cable shield; it shows why the shield bond inductance must be minimized and why a long wire pigtail defeats high-frequency shielding.

### 4.3 System grounding and shielding sketch

```text
  Metal enclosure / chassis ─────────────────────────────────── PE
      │ 360° cable gland/clamp                 │ 360° bond          │
      │                                         │                   │
  Motor cable shield ── enclosure entry ── CM choke ── Y caps ── DC link / inverter
      │                                         │                   │
      │                                    PGND plane ── power stage / gate drivers
      │                                         │
      │                                  isolation barrier (no copper crossing)
      │                                         │
      └── control/encoder cable shield ── chassis entry ── GND plane / MCU / ADC
                                                 │
                                          isolated fieldbus (CAN/RS-485) with TVS/choke
                                                 │
                                          chassis/PE bond at connector
```

- **Power stage:** solid PGND return, small hot loop, DC-link capacitors close to the bridge, gate-drive return Kelvin/dedicated, shunts Kelvin. Do not route PGND switching current through the control ground or shield.
- **Control/analog:** GND plane/reference under MCU/ADC/clock; keep away from switch node/phase copper; keep the isolation barrier clear. Use a single defined PGND–GND bridge if not isolated; do not create random splits/stars.
- **Shields/chassis:** 360° or short wide bond at enclosure entry; no long pigtail; shield carries CM/ESD current to chassis, not signal return. Safety PE bond is separate and must not be defeated.
- **Filter:** CM choke + Y capacitors at enclosure entry, with short chassis return; DM X capacitor/inductor as required; safety-rated capacitors; X-cap discharge resistor; choke current/insulation rating; filter output physically separated from input to avoid coupling around the filter.
- **Communications/fieldbus:** differential pair, ESD/TVS at connector, CM choke/common-mode filter, shield/chassis bond, isolation if field ground differs; keep field wiring away from motor cables.
- **Test points:** chassis/PE, PGND, GND, isolated GND, switch node (differential probe only), CM filter input/output, shield bond, and ESD return. Mark the isolation barrier and high-voltage nodes on the silkscreen/assembly drawing.

### 4.4 Bring-up and pre-compliance checklist

1. **Unpowered:** visual inspection; shorts; component orientation; isolation barrier creepage/clearance; Y/X capacitor ratings; shield/chassis/PE continuity; verify PGND/GND architecture matches the schematic.
2. **Control-only power:** current-limited; verify 3.3 V/5 V/reference/clock/reset/debug; isolated supply if fitted; no back-powering; check quiescent current and temperatures.
3. **Power stage with DC supply/current limit:** verify gate signals differentially, dead time, no shoot-through; increase bus voltage/current slowly; check hot-loop overshoot, DC-link ripple, shunt waveforms, fault trip/latch, and thermal.
4. **Interfaces:** UART/RS-485/CAN/USB/Ethernet/encoder at low then high speed; verify termination, bias, shield/chassis, common-mode choke/TVS; run error-counter soak tests; test ground offset/isolation.
5. **Firmware/fault injection:** overcurrent, bus UV/OV, encoder loss, communication loss, reset during PWM, watchdog, ESD/EFT/surge on connectors/cables; verify hardware trip latch keeps gate off and firmware recovers safely or stays in a safe fault state.
6. **Thermal:** rated load in the enclosure; measure MOSFETs, magnetics, shunts, connectors, board, and enclosure; verify derating and no hotspot; run long enough for steady state.
7. **EMC pre-scan:** LISN/conducted emissions, current probe on cables, near-field probes on board/cables, radiated pre-scan; identify peaks/hot spots; reduce at source first (loop, snubber, gate speed, layout, shield bond), then optimize filter. Compare before/after; keep a log.
8. **Immunity/safety:** ESD/EFT/surge per product plan; touch current/leakage; hi-pot/isolation if applicable; verify no safety component is bypassed or overstressed. Do not perform high-voltage safety tests without the proper procedure and equipment.
9. **Documentation:** configuration, cable/shield arrangement, filter values, firmware version, measurement setup, and results. Re-test after any change.
10. **Final sign-off:** the board meets functional, thermal, EMC pre-scan, and safety requirements with margin; the bring-up log and fault-injection records are complete; the next engineer can reproduce the setup.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson33_cm_filter.cir
ngspice -b lesson33_shield_pigtail.cir
```

Analyze the CM/DM filter and shield inductance:

```python
import numpy as np
import math

d = np.loadtxt("lesson33_cm_filter.txt")
f = d[:, 0]
for base, name in ((0, "CM v(cm2)"), (3, "DM v(dm2)")):
    z = d[:, base+1] + 1j * d[:, base+2]
    mag = np.abs(z)
    print(name)
    for fq in (100e3, 1e6, 10e6, 100e6):
        j = np.argmin(abs(f - fq))
        print(f"  {fq/1e6:g} MHz: {mag[j]:.6g}, {20*math.log10(mag[j]):.3f} dB")

d = np.loadtxt("lesson33_shield_pigtail.txt")
f = d[:, 0]
for base, name in ((0, "5 nH"), (3, "50 nH")):
    z = d[:, base+1] + 1j * d[:, base+2]
    mag = np.abs(z)
    print(name)
    for fq in (100e3, 1e6, 10e6, 100e6):
        j = np.argmin(abs(f - fq))
        print(f"  {fq/1e6:g} MHz: {mag[j]:.6g} V, {20*math.log10(mag[j]):.3f} dBV")
```

Compute the design numbers:

```python
import math

for f in (100e3, 1e6, 10e6, 100e6):
    w = 2 * math.pi * f
    Rs, Rl, L, C = 25.0, 25.0, 1e-3, 2e-9
    zc = 1 / (1j * w * C)
    zp = 1 / (1/Rl + 1/zc)
    h = zp / (Rs + 1j*w*L + zp)
    hdm = 100 / (150 + 1j*w*2e-6)
    print(f, "CM dB", 20*math.log10(abs(h)), "DM dB", 20*math.log10(abs(hdm)))
print("CM f_LC", 1/(2*math.pi*math.sqrt(1e-3*2e-9)), "Z0", math.sqrt(1e-3/2e-9))
print("Y leakage 2nF 230V 50Hz uA", 2*math.pi*50*2e-9*230*1e6)
for L in (5e-9, 50e-9):
    print("L", L, [2*math.pi*f*L for f in (100e3, 1e6, 10e6, 100e6)])
print("CM current 200pF 10V/ns A", 200e-12 * 10e9)
```

The CM/DM filter file has six columns because it writes two complex vectors: columns 0–2 are `frequency, v(cm2) real, v(cm2) imag`; columns 3–5 are `frequency, v(dm2) real, v(dm2) imag`. The shield file also has two complex vectors: columns 0–2 are the 5 nH branch and 3–5 are the 50 nH branch.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| CM $f_{LC}$ | 112.5 kHz | — | — | $1/(2\pi\sqrt{LC})$ |
| CM $Z_0$ | 707.1 Ω | — | — | $\sqrt{L/C}$ |
| CM at 100 kHz | 0.0397 (−28.03 dB) | 0.03969 (−28.03 dB) | <0.1% | $H_{CM}$ |
| CM at 1 MHz | 0.00380 (−48.40 dB) | 0.003800 (−48.40 dB) | <0.1% | $H_{CM}$ |
| CM at 10 MHz | 0.0001207 (−78.37 dB) | 0.0001207 (−78.37 dB) | <0.1% | $H_{CM}$ |
| CM at 100 MHz | $1.266\times10^{-6}$ (−117.95 dB) | $1.266\times10^{-6}$ (−117.95 dB) | <0.1% | $H_{CM}$ |
| DM at 100 kHz | 0.6666 (−3.52 dB) | 0.66664 (−3.52 dB) | <0.01% | Baseline divider |
| DM at 1 MHz | 0.6643 (−3.55 dB) | 0.66434 (−3.55 dB) | <0.01% | Small leakage L |
| DM at 10 MHz | 0.5110 (−5.83 dB) | 0.51103 (−5.83 dB) | <0.01% | Leakage L |
| DM at 100 MHz | 0.0790 (−22.05 dB) | 0.07902 (−22.05 dB) | <0.01% | Leakage L |
| CM attenuation improvement 10→100 MHz | 40 dB | 39.59 dB | 1% | Second-order slope |
| CM vs DM at 1 MHz | CM 0.0038, DM 0.664 | ratio 175× (44.9 dB) | — | CM choke vs leakage |
| CM vs DM at 100 kHz | CM 0.0397, DM 0.667 | ratio 16.8× (24.5 dB) | — | CM filter |
| Y leakage, 2 nF, 230 V, 50 Hz | 144.5 µA | — | — | $2\pi fCV$ |
| Y leakage, 4.7 nF, 230 V, 50 Hz | 339.6 µA | — | — | $2\pi fCV$ |
| Y leakage, 10 nF, 230 V, 50 Hz | 722.3 µA | — | — | $2\pi fCV$ |
| 5 nH shield at 100 kHz, 1 A | 3.142 mV (−50.06 dBV) | 3.142 mV (−50.06 dBV) | 0% | $2\pi fLI$ |
| 5 nH shield at 1 MHz, 1 A | 31.42 mV (−30.06 dBV) | 31.42 mV (−30.06 dBV) | 0% | $2\pi fLI$ |
| 5 nH shield at 10 MHz, 1 A | 0.3142 V (−10.06 dBV) | 0.3142 V (−10.06 dBV) | 0% | $2\pi fLI$ |
| 5 nH shield at 100 MHz, 1 A | 3.142 V (+9.94 dBV) | 3.142 V (+9.94 dBV) | 0% | $2\pi fLI$ |
| 50 nH shield at 100 MHz, 1 A | 31.42 V (+29.94 dBV) | 31.42 V (+29.94 dBV) | 0% | 10× 5 nH |
| CM current, 200 pF, 10 V/ns | 2.0 A peak | — | — | $C\,dv/dt$ |
| Filter 10–100 MHz slope | 40 dB/dec | 39.6 dB | 1% | Two poles |

The filter bench confirms the intended behavior: the CM choke/Y-cap path strongly attenuates common-mode voltage while the small leakage inductance leaves the DM signal mostly intact; the CM path is heavily damped by the 25 Ω load/source and has no gain peak in this topology. The shield bench confirms the linear $V=\omega LI$ penalty of pigtail inductance. Neither bench is a full EMC certification model; the real system also has distributed cable capacitance, choke self-resonance, enclosure resonances, and safety leakage limits.

---

## 7. Numericals to solve

1. **CM filter characteristic.** A 1 mH CM choke and 2 nF total Y capacitance form a CM filter. What are $f_{LC}$ and $Z_0$? If the source and load are 25 Ω each, why is there no high-Q peak?
2. **CM vs DM.** Using the bench values, what is the ratio of DM to CM gain at 100 kHz and at 1 MHz (in linear and dB)? Why is the DM signal not attenuated at low frequency?
3. **Y-cap leakage.** What is the 50 Hz leakage current for 2 nF, 4.7 nF, and 10 nF from 230 V rms to earth? What about 400 Hz for the 2 nF case? What safety standard checks are needed?
4. **DM leakage.** A CM choke has 2 µH differential leakage. At 10 MHz and 100 MHz, what is its reactance? What is the DM attenuation with a 50 Ω source and 100 Ω load?
5. **Shield pigtail.** A 50 nH pigtail carries 10 mA common-mode at 10 MHz. What is the voltage across the pigtail? What if the current is 100 mA and the frequency is 100 MHz?
6. **CM current from dv/dt.** A 3 m motor cable has 120 pF/m to chassis. At a 20 V/ns switching edge, what peak CM current flows? At 5 V/ns?
7. **Filter slope.** The CM filter is about 20 dB/decade at midband and 40 dB/decade at high frequency. From 10 MHz to 100 MHz, how many dB should it improve? Compare with the bench value.
8. **Choke impedance.** A 1 mH CM choke carries a 1 A common-mode current at 100 kHz. Approximate $|V|$ across it ignoring self-capacitance. What happens above self-resonance?
9. **X-cap discharge.** A 1 µF X capacitor is across a 230 V input. What is the stored energy at peak line voltage? What resistance discharges it to a safe voltage within a reasonable time? Why is a discharge resistor required?
10. **Ground architecture.** A board has a split ground plane with a 20 mm slot under a 100 MHz clock/return trace. Why is this worse than a solid plane? What are two layout fixes and one measurement to verify them?

**Selected checks:**

- (1) $f_{LC}=112.5$ kHz, $Z_0=707\,\Omega$. The 25 Ω load is in parallel with the Y capacitor and the 25 Ω source is in series with the choke; the network is heavily damped (source/load resistances are much smaller than $Z_0$), so the response falls monotonically instead of forming a high-Q series resonance.
- (2) At 100 kHz: DM/CM =0.6666/0.03969=16.8 (24.5 dB). At 1 MHz: 0.6643/0.0038=174.8 (44.9 dB). The DM path sees only the 2 µH leakage; the main CM choke inductance cancels for differential current, so the DM signal passes with only the baseline 50/150 divider loss.
- (3) 2 nF: 144.5 µA; 4.7 nF: 339.6 µA; 10 nF: 722.3 µA at 230 V/50 Hz. At 400 Hz, 2 nF gives 1.156 mA (8×). Check the applicable touch-current limit, Y1/Y2 rating, voltage/transient rating, creepage/clearance, and fault behavior; do not use a non-safety capacitor.
- (4) $X_L=2\pi(10^7)(2\times10^{-6})=125.7\,\Omega$ at 10 MHz; 1256.6 Ω at 100 MHz. With 50 Ω + 100 Ω: at 10 MHz $|H|=100/\sqrt{150^2+125.7^2}=0.511$ (−5.83 dB); at 100 MHz $100/\sqrt{150^2+1256.6^2}=0.0790$ (−22.05 dB).
- (5) At 10 MHz/10 mA: $V=2\pi(10^7)(50\times10^{-9})(0.010)=31.4$ mV. At 100 MHz/100 mA: $V=2\pi(10^8)(50\times10^{-9})(0.1)=3.14$ V. The voltage scales with both frequency and current; a 50 nH pigtail is dangerous at high frequency.
- (6) $i=C\,dv/dt=(3\times120\,\text{pF})(20\,\text{V/ns})=360\,\text{pF}\times20\times10^9=7.2$ A peak at 20 V/ns; at 5 V/ns, 1.8 A peak. These are edge currents; the average is much lower, but the peak drives CM chokes/shields and radiates.
- (7) 40 dB/decade ×1 decade =40 dB; bench 100 MHz minus 10 MHz = −117.95 − (−78.37) = −39.59 dB, so about 40 dB. Good agreement.
- (8) $|V|=2\pi(10^5)(1\times10^{-3})(1)=628$ V (ideal inductor; this is why a 1 mH choke cannot be treated as ideal at high current/frequency). Above self-resonance, winding capacitance makes the impedance capacitive and then decreases; the actual attenuation falls and the choke may amplify at resonance with Y capacitors. The 1 A CM current is also a reminder to check core saturation and current rating.
- (9) Peak voltage $230\sqrt2=325$ V; $E=\frac12CV^2=0.5(1\times10^{-6})(325^2)=0.0528$ J. A discharge resistor must bleed the capacitor to a safe voltage within the standard's time (often a few seconds after unplug); for example, a 1 MΩ resistor has $\tau=RC=1$ s, reaching ~37% after 1 s and ~5% after 3 s (check the exact safety requirement). The resistor dissipates $P=V^2/R$ continuously (about 0.106 W at 325 V for 1 MΩ, use a suitably rated part), and X-cap discharge resistors must survive line transients/faults.
- (10) The slot forces the return current to detour around it, increasing loop area/inductance and creating a slot antenna/crosstalk; at 100 MHz the return current wants to flow directly under the trace. Fixes: move the trace so it does not cross the slot, or remove/relocate the slot and route both sides with a continuous reference plane (keep the analog/power separation by placement, not by cutting the return path). Verify with a near-field probe/current probe and an S-parameter/eye measurement; check that the return path is continuous.

---

## Errata and traps

- **Ground is not one node.** PE/chassis, signal ground, power ground, and isolated ground have different jobs and different currents. Define the architecture on the schematic and layout; do not connect them randomly or assume a net name creates isolation.
- **A split plane can be worse than a solid plane.** If a fast trace crosses a split, the return current detours and the loop radiates. Use component placement and intentional zones on a solid reference plane; keep the hot loop small; only split/slot where the isolation/safety barrier requires it.
- **The CM filter bench is not a universal CM model.** It uses ideal 25 Ω source/load and a lossless 1 mH choke; real CM sources are distributed through cable/motor capacitance and the choke has self-resonance, winding capacitance, and saturation. Measure the actual CM impedance/current; do not rely only on the bench's monotonic −28/−48/−78/−118 dB values.
- **Y capacitors are safety components.** Use safety-rated Y1/Y2 (or the applicable class) parts, check voltage/transient ratings, creepage/clearance, and touch-current/leakage limits. 2 nF at 230 V/50 Hz is 144.5 µA; 10 nF is 722 µA. Do not increase Y capacitance to fix EMC without checking safety/leakage and resonance.
- **X capacitors need discharge and safety ratings.** A 1 µF X capacitor stores 52.8 mJ at 325 V peak; use an X-rated capacitor and a suitable discharge resistor so the plug is safe after unplug. Check the standard's time/voltage requirement; do not rely on the load to discharge it.
- **The CM choke must be rated for current and saturation.** A three-phase motor CM choke must carry the phase current without saturating; a single-phase input choke must handle the input rms/DC bias. Above self-resonance it becomes capacitive; a 1 mH choke at 100 kHz has 628 Ω ideal impedance, but winding capacitance can short it at high frequency.
- **A long shield pigtail is an inductor.** The bench shows 50 nH is 10× worse than 5 nH: 31.4 V vs 3.14 V at 100 MHz for 1 A CM current. Use a short wide bond or a 360° clamp at the enclosure entry; do not bond the shield through a long wire to a board ground pad.
- **The shield is not the signal ground and is not a substitute for PE.** Carry signal return on a dedicated conductor or isolation; keep the shield/chassis CM/ESD current off the signal ground; never defeat the protective earth/safety bond to "fix" noise.
- **One-end vs both-end shield bonding is frequency- and safety-dependent.** Low-frequency sensitive shields may bond one end to avoid ground-loop current; RF/industrial shields often need 360° chassis bonds at both ends. Analyze the ground loop, isolation, safety, and EMC requirements; do not apply a slogan.
- **The filter must be at the enclosure entry and its return must be short.** A CM choke/Y-cap filter placed away from the connector, with a long chassis return, is bypassed by the CM current; the cable side can couple around the filter. Keep filter input/output separated, chassis return short/wide, and the shield/chassis bond at the entry.
- **Do not filter first when the source is the problem.** A huge hot loop, a bad gate-drive return, or a missing snubber radiates; a filter may hide some emissions while increasing losses/resonance. Fix the hot loop, decoupling, gate speed, and shield path first, then size the filter.
- **ESD/EFT/surge/EMC pre-scan is not certification.** A LISN/near-field/current-probe pre-scan helps find problems, but the final product must be tested to the applicable standard in an accredited lab with the production enclosure/cables/firmware. Safety/hi-pot testing requires proper equipment and procedure; high voltage can kill.
- **Firmware cannot fix a hardware safety failure.** The overcurrent/desat latch and gate-driver shutdown must be hardware; firmware must log, monitor, and require a safe clear sequence. Test reset during PWM and communication loss; ensure the gate driver/pulldown forces the power stage off and the state machine does not auto-restart into a fault.
- **The 1 A CM current in the shield bench is a scaling example.** Real CM currents may be milliamperes or amperes depending on dv/dt, cable capacitance, and topology; scale linearly. The important result is the inductance penalty and the high-frequency bond requirement, not the absolute 31.4 V number.
- **The filter's DM baseline loss is real.** The bench's 50 Ω source/100 Ω load already gives −3.52 dB; do not interpret all DM attenuation as choke loss. Separate the source/load divider from the leakage-inductance roll-off.
- **A metal enclosure is not automatically a shield.** Seams, cable openings, vents, display cutouts, and non-conductive connectors leak; bond the enclosure, use conductive gaskets/partitions, keep high-dv/dt nodes away from openings, and test with the real harness. For a plastic enclosure, design the CM return/shield architecture without assuming a chassis.
- **Measure with differential/isolated probes.** Ground-referenced probes on switch nodes, motor phases, or floating isolated circuits can short the node, damage the board, or create a ground loop. Use differential probes/isolated scopes and appropriate CAT ratings; follow safety rules.

---

**Next:** Lesson 34 is the capstone: an isolated MCU-based 48 V motor-drive interface. It combines the isolation, gate drive, power stage, DC link, shunt trip, communication, connector, grounding, thermal, and EMC material into a reproducible architecture, two validated capstone benches, a firmware state machine, a bring-up sequence, and a fault-injection matrix.
