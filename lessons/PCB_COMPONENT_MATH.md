# PCB & Component Math — Quick Reference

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


**How to use this sheet:** this is the formula card you keep next to the schematic. The lessons derive the important ones and check them in ngspice. The numbers here are first-order design estimates; the datasheet, the fab stackup, and the bench measurement win.

**Units:** $1\,\text{oz copper}=35\,\mu\text{m}$, $1\,\text{mil}=0.0254\,\text{mm}$, $1\,\text{in}=25.4\,\text{mm}$. At 27 °C, $kT/q\approx25.85\,\text{mV}$.

---

## 1. Resistors

### 1.1 Ohm, power, divider

$V=IR,\qquad P=VI=I^2R=\frac{V^2}{R}.$

Series: $R_s=R_1+R_2+\cdots$. Parallel: $1/R_p=1/R_1+1/R_2+\cdots$.

Unloaded divider:

$V_{out}=V_{in}\frac{R_2}{R_1+R_2},\qquad R_{Th}=R_1\parallel R_2.$

Loaded divider with load $R_L$:

$V_{out}=V_{in}\frac{R_2\parallel R_L}{R_1+(R_2\parallel R_L)}.$

Input leakage $I_{leak}$ adds an error:

$\Delta V_{out}\approx I_{leak}(R_1\parallel R_2).$

**Design rule:** the divider current should be at least $10\times$ the ADC leakage, and the Thevenin resistance should be low enough for the ADC sampling network. A 10 kΩ/3.6 kΩ divider has $R_{Th}=2.65\,\text{k}\Omega$; 1 µA of leakage gives 2.65 mV, which is several 12-bit LSBs.

### 1.2 Tolerance and temperature

Worst-case divider ratio error:

$\frac{\Delta V}{V}\approx\left|\frac{\Delta R_1}{R_1}\right|+\left|\frac{\Delta R_2}{R_2}\right|.$

If the errors are independent and random, use RSS:

$\frac{\Delta V}{V}\approx\sqrt{\left(\frac{\Delta R_1}{R_1}\right)^2+\left(\frac{\Delta R_2}{R_2}\right)^2}.$

Temperature: $\Delta R/R=\text{TCR}\cdot\Delta T$. A 100 ppm/°C resistor changes 0.1% over 10 °C; a 1% resistor's initial tolerance may dominate, but the tempco matters for a precision divider.

### 1.3 Noise

Johnson noise spectral density:

$e_n=\sqrt{4kTR}\quad\text{V}/\sqrt{\text{Hz}}.$

RMS noise in bandwidth $B$:

$E_{n,rms}=\sqrt{4kTRB}.$

Example: $R=10\,\text{k}\Omega$, $T=300\,\text{K}$, $B=10\,\text{kHz}$:

$E_{n,rms}=\sqrt{4(1.38\times10^{-23})(300)(10^4)(10^4)} \approx1.29\times10^{-7}\,\text{V}=0.129\,\mu\text{V}.$

That is small compared with a 12-bit ADC LSB at 3.3 V (0.806 mV), but a high-impedance divider plus a wide bandwidth can still matter.

### 1.4 Pulse power and shunts

Pulse energy $E=P\,t$; check the resistor's pulse/energy rating, not just its steady power. A 0.1 W chip resistor can survive a short pulse far above 0.1 W, but the datasheet's surge curve is the authority.

Shunt: $V_{shunt}=I R_{shunt}$, $P=I^2R_{shunt}$. Use a four-terminal (Kelvin) connection: the sense traces connect at the shunt pads, not at the power terminals. A 1 mΩ shunt at 10 A drops 10 mV and dissipates 100 mW; the same shunt at 100 A drops 100 mV and dissipates 10 W.

### 1.5 Resistor selection checklist

- Value, tolerance, tempco, power at the worst ambient.
- Voltage rating (especially high-value resistors in high-voltage dividers).
- Pulse/surge rating.
- Package thermal resistance and derating.
- Noise (metal film is better than carbon composition; wirewound is inductive).
- For shunts: Kelvin, low TCR (e.g., 50 ppm/°C), and power derating.

---

## 2. Capacitors

### 2.1 Charge, current, energy

$Q=CV,\qquad I=C\frac{dV}{dt},\qquad E=\frac12CV^2.$

Impedance:

$Z_C=\frac{1}{j\omega C}.$

A capacitor resists voltage change, not current change. The current is set by how fast the voltage is forced to change.

### 2.2 RC time constant and bandwidth

Step response:

$V(t)=V_\infty\left(1-e^{-t/\tau}\right),\qquad \tau=RC.$

10–90% rise time:

$t_r=2.2\tau=2.2RC.$

−3 dB bandwidth:

$f_{-3\,\text{dB}}=\frac{1}{2\pi RC},\qquad t_r\approx\frac{0.35}{f_{-3\,\text{dB}}}.$

The $0.35$ constant is for a single-pole system; a higher-order filter has a different constant, so use the actual transfer function.

### 2.3 Droop and decoupling

For a load step $\Delta I$ lasting $\Delta t$:

$\Delta V\approx\frac{\Delta I\,\Delta t}{C}.$

For a 1 A load step lasting 20 ns with 100 nF:

$\Delta V=\frac{(1)(20\times10^{-9})}{100\times10^{-9}}=0.2\,\text{V}.$

The capacitor's ESR adds $\Delta I\cdot\text{ESR}$; its ESL adds $L_{ESL}\,di/dt$. The PCB loop inductance is often larger than the capacitor's own ESL.

### 2.4 ESR, ESL, and resonance

A real capacitor is $C$ in series with ESR and ESL. The impedance magnitude:

$|Z|=\sqrt{\text{ESR}^2+\left(\omega L_{ESL}-\frac{1}{\omega C}\right)^2}.$

Self-resonant frequency:

$f_0=\frac{1}{2\pi\sqrt{L_{ESL}C}}.$

Above $f_0$ the capacitor looks inductive. A 100 nF cap with 5 nH of loop inductance resonates at

$f_0=\frac{1}{2\pi\sqrt{(5\times10^{-9})(100\times10^{-9})}}\approx7.1\,\text{MHz}.$

At 100 MHz its impedance is dominated by $2\pi fL\approx3.14\,\Omega$ for 5 nH, or 0.314 Ω for 0.5 nH. That is why via placement and loop area matter more than the capacitor value at high frequency.

### 2.5 Ripple current and lifetime

RMS ripple current through the capacitor causes ESR heating:

$P_{ripple}=I_{rms}^2\,\text{ESR}.$

Check the capacitor's ripple-current rating at the actual frequency and temperature. Electrolytics age; every 10 °C below the maximum rated temperature roughly doubles life (a rule of thumb, not a guarantee).

### 2.6 MLCC derating

Class II ceramics (X5R, X7R) lose capacitance with DC bias, temperature, and aging. A “10 µF” 6.3 V X5R at 5 V bias may be 3–5 µF. Use the vendor's bias curves; do not assume the nameplate value. C0G/NP0 is stable but limited in capacitance. Y5V is poor for timing and filters.

### 2.7 Capacitor selection checklist

- Voltage derating (often 50% for ceramics, more for transients).
- DC-bias capacitance loss.
- ESR/ESL and self-resonance.
- Ripple current and lifetime.
- Dielectric class (C0G for filters/timing, X7R for bypass, electrolytic/polymer for bulk).
- Physical size and thermal cycling.
- Polarity (electrolytic/tantalum) and inrush.

---

## 3. Inductors, ferrites, chokes, transformers

### 3.1 Fundamental relations

$V=L\frac{di}{dt},\qquad E=\frac12LI^2,\qquad Z_L=j\omega L.$

An inductor resists current change. The current cannot jump; the voltage can.

### 3.2 Saturation and thermal limits

- **Saturation current** $I_{sat}$: the current at which inductance drops by a specified percentage (often 10–30%). Above it, $di/dt$ rises and the switch current can run away.
- **RMS current** $I_{rms}$: the thermal limit set by DCR and core loss.
- **DCR**: copper loss $P=I_{rms}^2R_{DCR}$.
- **Core loss**: depends on flux density, frequency, and material; use the vendor's loss curves.
- **Self-resonant frequency**: above SRF the inductor looks capacitive.

### 3.3 Flyback and snubbers

When an inductive load is switched off, the inductor current must continue. Without a path, the voltage spikes until something breaks down:

$V=L\frac{di}{dt}.$

A flyback diode gives the current a path and clamps the voltage to $V_{supply}+V_f$. A snubber (RC or RCD) trades efficiency for damping and EMI control.

### 3.4 Common-mode chokes

A common-mode choke presents high impedance to current flowing the same direction on both lines (common mode) and low impedance to differential signal current. Its impedance is specified at a frequency; check the impedance vs frequency curve, the DC current rating, and the differential-mode impedance (which can distort high-speed signals).

### 3.5 Magnetics checklist

- Inductance at the actual DC bias.
- $I_{sat}$ and $I_{rms}$ at the worst-case temperature.
- DCR and core loss.
- SRF versus switching frequency.
- Winding capacitance and isolation (for transformers).
- Turns ratio, polarity, leakage inductance, and creepage/clearance.

---

## 4. Diodes, LEDs, Zeners, TVS

### 4.1 Forward drop and power

$I_D=I_S\left(e^{V_D/(nV_T)}-1\right),\qquad P_D\approx V_D I_D.$

For a first-order LED design, use the datasheet's $V_f$ at the target current:

$R=\frac{V_{CC}-V_f}{I}.$

The resistor power is $I^2R$; the LED power is $V_f I$. Check the LED's thermal pad and derating.

### 4.2 Reverse recovery

A PN diode does not turn off instantly. Reverse recovery charge $Q_{rr}$ and time $t_{rr}$ cause switching loss and ringing:

$P_{rr}\approx Q_{rr}V_{reverse}f_{sw}.$

Schottky diodes have essentially no reverse recovery but higher leakage and lower reverse voltage. Use them for low-voltage, high-frequency rectification and flyback clamps.

### 4.3 Zener and TVS

A Zener regulates by reverse breakdown; a TVS clamps a transient. Key TVS numbers:

- Standoff voltage $V_{WM}$: must be above the normal signal/supply.
- Breakdown voltage $V_{BR}$: starts conducting.
- Clamping voltage $V_C$ at the surge current: what the protected circuit sees.
- Peak pulse power/energy and waveform (8/20 µs, 10/1000 µs, ESD).
- Capacitance: high-capacitance TVS loads high-speed lines; use low-capacitance or a protected interface.

A TVS is not a precision clamp. It is a surge absorber; the series resistor or fuse must limit the current so the TVS survives and the protected pin stays within absolute maximum.

### 4.4 ESD

Human-body model: roughly 100 pF charged to a few kV, discharged through 1.5 kΩ. The peak current can be amps for tens of nanoseconds. The current path must go to the connector's ground/ chassis, not through the signal trace and the IC.

---

## 5. BJTs and MOSFETs as switches

### 5.1 BJT low-side switch

$I_C=\beta I_B,\qquad V_{BE}\approx0.7\,\text{V}.$

For forced saturation, use $I_B\approx I_C/10$ (a forced beta of 10), not the datasheet's maximum $\beta$:

$R_B=\frac{V_{drive}-V_{BE}}{I_B}.$

Conduction loss: $P=V_{CE(sat)}I_C$. Base loss: $P_{base}=V_{BE}I_B$. Check the safe operating area (SOA) during turn-off of an inductive load.

### 5.2 MOSFET low-side switch

In saturation (fully on):

$P_{cond}=I_D^2R_{DS(on)}.$

$R_{DS(on)}$ rises with temperature; use the hot value, often 1.5–2× the 25 °C value.

Gate charge:

$Q_g=\int i_g\,dt,\qquad I_{gate}\approx\frac{Q_g}{t_{switching}},\qquad P_{drive}=Q_gV_{GS}f_{sw}.$

Switching loss (linearized):

$P_{sw}\approx\frac12V_{DS}I_D(t_r+t_f)f_{sw}.$

Thermal:

$T_J=T_A+P\theta_{JA}.$

Check $V_{GS(th)}$, $R_{DS(on)}$ at the actual $V_{GS}$, $Q_g$, $C_{oss}$, body-diode recovery, avalanche rating, and SOA. A logic-level MOSFET is not automatically a 3.3 V MOSFET; read the curve at 3.3 V.

### 5.3 Gate drive

The gate is a capacitor. The driver must supply the charge quickly:

$I_{peak}\approx\frac{Q_g}{t_{rise}},\qquad P_{driver}=Q_gV_{GS}f_{sw}.$

The gate resistor sets the switching speed and damps ringing:

$R_g\approx\frac{V_{drive}}{I_{peak}}.$

Too small: fast edges, ringing, EMI, Miller turn-on. Too large: slow edges, high switching loss, shoot-through risk.

---

## 6. Op-amps and comparators

### 6.1 Closed-loop gain and bandwidth

Non-inverting: $G=1+R_F/R_G$. Inverting: $G=-R_F/R_G$. Noise gain for both: $1+R_F/R_G$ (for the inverting case, the noise gain is not the signal gain).

Gain-bandwidth product (GBW):

$f_{-3\,\text{dB}}\approx\frac{\text{GBW}}{G}.$

Slew-rate limit:

$\text{SR}=2\pi fV_{pk}\quad\Rightarrow\quad f_{max}=\frac{\text{SR}}{2\pi V_{pk}}.$

Offset and bias current errors:

$\Delta V_{out}=V_{OS}\left(1+\frac{R_F}{R_G}\right)+I_B\left(R_F\parallel R_G\right).$

CMRR and PSRR are error terms, not just datasheet bragging rights. A unity-gain buffer does not have infinite input impedance at high frequency; the input capacitance and the feedback network set the real input impedance.

### 6.2 Comparator hysteresis

For a comparator with positive feedback, the hysteresis window is set by the feedback ratio and the output swing. A simple inverting comparator with $R_1$ from the reference to the input and $R_2$ from the output to the input has thresholds shifted by

$\Delta V_{th}\approx V_{out,swing}\frac{R_1}{R_1+R_2}.$

The exact expression depends on the topology. Hysteresis prevents chatter, but it also adds measurement error; budget it.

### 6.3 Op-amp/comparator checklist

- Supply range, input common-mode range, output swing.
- GBW, slew rate, settling time.
- Offset, bias current, noise, CMRR, PSRR.
- Capacitive-load stability.
- Input protection and phase reversal.
- Comparator propagation delay and output type (push-pull vs open-drain).

---

## 7. Crystals and oscillators

### 7.1 Equivalent circuit

A quartz crystal is a high-Q RLC resonator:

- Motional inductance $L_m$
- Motional capacitance $C_m$
- Motional resistance $R_m$ (ESR)
- Shunt/static capacitance $C_0$

Series resonance:

$f_s=\frac{1}{2\pi\sqrt{L_mC_m}}.$

Parallel resonance (unloaded):

$f_p=f_s\sqrt{1+\frac{C_m}{C_0}}.$

With a load capacitance $C_L$, the operating resonance is approximately

$f_L\approx f_s\left(1+\frac{C_m}{2(C_0+C_L)}\right).$

The load capacitance is the series combination of the two load caps plus stray capacitance:

$C_L=\frac{C_1C_2}{C_1+C_2}+C_{stray}.$

For equal caps:

$C_1=C_2=2(C_L-C_{stray}).$

### 7.2 Pullability

$\frac{\Delta f}{f}\approx-\frac{C_m}{2(C_0+C_L)^2}\Delta C_L.$

A typical crystal pulls tens of ppm per pF. A 0.5 pF layout error can eat the entire tolerance budget of a cheap crystal. Use the vendor's load-capacitance and pullability data, not a generic number.

### 7.3 ESR, Q, drive level, startup

$Q=\frac{1}{R_m}\sqrt{\frac{L_m}{C_m}},\qquad Q\approx\frac{\omega_sL_m}{R_m}.$

Drive power:

$P_{drive}=I_{rms}^2R_m.$

Do not exceed the crystal's maximum drive level; too much drive ages or cracks the crystal, too little prevents startup. The oscillator's negative resistance must exceed the ESR with margin:

$|R_{neg}|\ge(3\text{ to }5)R_m.$

Startup is slow because Q is high: the envelope time constant is roughly $2Q/\omega_s$. A high-Q crystal can take milliseconds to start; a microcontroller's oscillator-startup timeout must allow it.

### 7.4 ppm

$1\,\text{ppm}=1\,\mu\text{s/s}=1\,\text{Hz/MHz}.$

At 8 MHz, 1 ppm = 8 Hz. A ±20 ppm crystal can be ±160 Hz; over a UART bit time this is usually fine, over a CAN bit time or a long time interval it may not be. Add the crystal tolerance, temperature drift, aging, and load-capacitance error.

### 7.5 Crystal layout checklist

- Crystal and load caps at the MCU pins; short traces.
- Solid ground under the crystal; guard ring tied to ground.
- No signals, especially switching nodes, under or near the crystal.
- Load caps returned to the same ground as the MCU.
- Series resistor if the vendor requires it to limit drive or suppress spurious modes.
- For 32.768 kHz RTC crystals: even more care; stray capacitance and flux residue matter.
- For canned oscillators: decouple VDD, terminate the clock line if it is long, and keep the output away from sensitive analog.

---

## 8. LDOs and linear power

Dropout:

$V_{in,min}=V_{out}+V_{dropout}+V_{ripple}.$

Power dissipation:

$P=(V_{in}-V_{out})I_{out}+V_{in}I_{q}.$

Junction temperature:

$T_J=T_A+P\theta_{JA}.$

PSRR is frequency-dependent; an LDO that rejects 60 dB at 1 kHz may reject only 20 dB at 1 MHz. Stability depends on the output capacitor's ESR and capacitance; read the datasheet's stable range. Reverse current, load dump, and input transient protection are separate requirements.

---

## 9. Buck, boost, and switched-mode supplies

### 9.1 Buck (continuous conduction, ideal)

$D=\frac{V_{out}}{V_{in}},\qquad \Delta I_L=\frac{V_{in}D(1-D)}{Lf_{sw}},$

$\Delta V_{out}\approx\frac{\Delta I_L}{8C f_{sw}}.$

Input capacitor RMS current is approximately $I_{out}\sqrt{D(1-D)}$; output capacitor RMS current is approximately $\Delta I_L/\sqrt{12}$.

### 9.2 Boost (continuous conduction, ideal)

$D=1-\frac{V_{in}}{V_{out}},\qquad \Delta I_L=\frac{V_{in}D}{Lf_{sw}}.$

The output capacitor carries pulses; its RMS current is much higher than a buck's. The right-hand-plane zero of a boost converter complicates the loop; do not assume a buck compensation network transfers.

### 9.3 Layout

The **hot loop** is the input capacitor → switch → inductor/ground return. Minimize its area. The feedback divider senses at the output capacitor's terminals, not after a trace drop. Kelvin the current-sense resistor. Keep the switch node short and away from sensitive analog; it is a capacitively coupled noise source.

### 9.4 Power supply checklist

- Input/output voltage range, load range, transient response.
- Inductor saturation and DCR at the worst case.
- Capacitor ripple current and derating.
- Switch node ringing, snubber, EMI.
- Feedback, compensation, soft start, current limit.
- Thermal at the worst ambient and worst load.
- Protection: input reverse, overvoltage, short circuit, thermal.

---

## 10. Isolation and creepage

- **Functional isolation** separates grounds for noise; **safety isolation** protects a human. They are not the same requirement.
- **Clearance** is the shortest path through air; **creepage** is along the surface. Both depend on voltage, pollution degree, material group, altitude, and the standard (IEC 60664-1, IEC 62368-1, UL 60950/62368).
- **CMTI** (common-mode transient immunity) is the isolator's ability to reject a fast $dV/dt$ across the barrier. A digital isolator with a high CMTI can still fail if the PCB couples the transient around the barrier.
- **Barrier capacitance** couples noise: $i=C_{barrier}\,dV/dt$. A 1 pF barrier and a 10 kV/µs transient injects 10 mA. Plan the return path and the Y-capacitor/stitching strategy.
- **Propagation delay, pulse-width distortion, and skew** matter for PWM, serial, and encoder signals. Check them at the actual supply and temperature.
- **Isolated supply**: the barrier is only as good as the power converter across it. Check its isolation rating, switching noise, and output capacitance.

---

## 11. Transmission lines and 50 Ω

### 11.1 When a trace is a line

$Z_0=\sqrt{\frac{L}{C}},\qquad v=\frac{1}{\sqrt{LC}},\qquad t_{pd}=\frac{1}{v}.$

For FR-4 microstrip, a 50 Ω line is roughly 150 ps/inch (6 ns/m). A trace is electrically long when the round-trip delay is comparable to the edge, or conservatively when

$t_r<6t_{pd}.$

A 1 ns edge on a 10 cm trace: $t_{pd}\approx0.6$ ns one-way, round trip 1.2 ns; the line matters.

### 11.2 Reflection

$\Gamma_L=\frac{Z_L-Z_0}{Z_L+Z_0},\qquad \Gamma_S=\frac{Z_S-Z_0}{Z_S+Z_0}.$

Open load: $\Gamma_L=+1$, the load voltage doubles at the first arrival. Short load: $\Gamma_L=-1$, the voltage goes to zero. Matched load: $\Gamma_L=0$, no reflection.

A source with $Z_S=Z_0$ absorbs the reflection; a source with $Z_S\ll Z_0$ rings. Series termination at the source makes the driver look like $Z_0$; parallel termination at the load absorbs the wave but costs DC current.

### 11.3 Microstrip first-order estimate

IPC-2141 style:

$Z_0\approx\frac{87}{\sqrt{\varepsilon_r+1.41}} \ln\left(\frac{5.98h}{0.8w+t}\right).$

This is a starting point, not a production answer. For a 4-layer FR-4 board with $h=0.2\,\text{mm}$, $\varepsilon_r=4.2$, $t=35\,\mu\text{m}$:

- IPC estimate: $w\approx0.34\,\text{mm}$ (13.4 mil).
- Hammerstad/Jensen estimate: $w\approx0.40\,\text{mm}$ (15.7 mil).

The 15% difference is why you use the fab's field solver and the actual stackup. Solder mask, copper thickness, and dielectric variation move the answer.

### 11.4 Differential pairs and crosstalk

- Differential impedance: $Z_{diff}\approx2Z_0$ for loosely coupled pairs; tight coupling lowers it.
- Match the lengths to a fraction of the rise time; the exact tolerance depends on the protocol. For a 1 ns edge, 1 mm is about 6 ps, usually negligible; for 10 ps edges, it is not.
- Keep 3W spacing between parallel single-ended traces; route orthogonal layers; avoid stubs.
- A reference-plane slot forces the return current to detour, increasing loop inductance and crosstalk.

---

## 12. Thermal

$T_J=T_A+P\theta_{JA},\qquad P=I^2R_{DS(on)}+P_{switching}.$

$\theta_{JA}$ is not a constant: it depends on copper area, airflow, board thickness, thermal vias, and nearby heat sources. Use the datasheet's test condition, then derate. For a power pad, use a via array into a copper plane; solder voiding and thermal cycling matter.

**Thermal checklist:** worst-case ambient, worst-case load, hot $R_{DS(on)}$, switching loss, gate-drive loss, body-diode loss, thermal resistance, junction-to-case, heatsink interface, and a thermocouple/thermal camera check.

---

## 13. Fuses, PTCs, and TVS

- **Fuse:** $I^2t$ rating must be below the protected component's surge withstand and above the normal inrush. A fuse is not a fast semiconductor protector; it is a fire/backup device.
- **PTC:** hold current at the actual ambient, trip current, time-to-trip, and reset behavior. It is slow and temperature-dependent.
- **TVS:** standoff, breakdown, clamping voltage at the surge current, peak pulse power, capacitance, and energy. Coordination with the fuse/PTC and the series resistor is the design.
- **Coordinated protection:** connector → fuse/PTC → series impedance → TVS → clamp diodes/series resistor → IC. Each stage shares the surge; no single device does everything.

---

## 14. PCB trace and via math

### 14.1 Trace resistance

$R=\rho\frac{l}{A}=\rho\frac{l}{wt}.$

For 1 oz copper, $\rho=1.72\times10^{-8}\,\Omega\cdot\text{m}$, $t=35\,\mu\text{m}$:

$R_{sheet}=\frac{\rho}{t}\approx0.49\,\text{m}\Omega/\text{square}.$

A trace 50 mil (1.27 mm) wide and 2 in (50.8 mm) long is 40 squares:

$R\approx40(0.49\,\text{m}\Omega)=19.6\,\text{m}\Omega.$

At 2 A: 39.3 mV drop, 78.6 mW. At 10 A: 196.6 mV drop, 1.97 W. The 10 A case needs more copper or a plane.

### 14.2 IPC current rule of thumb

For external traces, a common IPC-2221 approximation is

$I=k\,\Delta T^{0.44}A^{0.725},$

with $I$ in A, $A$ in mil², $\Delta T$ in °C, and $k\approx0.048$ for external layers (0.024 for internal). This is a starting point; IPC-2152 and the fab's charts are better for production.

A 50 mil wide, 1 oz trace has $A\approx68.9\,\text{mil}^2$; at 10 °C rise the estimate is about 2.8 A. For 10 A, you need roughly 280 mil at 1 oz, or 140 mil at 2 oz, or a plane/busbar.

### 14.3 Via resistance and inductance

$R_{via}\approx\rho\frac{t}{\pi d\,t_{wall}},$

where $t$ is the board thickness and $t_{wall}$ the plating thickness. A via also adds roughly 0.5–1 nH; a via array lowers both resistance and inductance. For high current, use many vias and a copper pour, not one “big” via.

### 14.4 Loop inductance and ground bounce

A current changing in a loop of inductance $L$ creates

$V=L\frac{di}{dt}.$

A 5 nH return path with 1 A rising in 10 ns:

$V=(5\times10^{-9})\frac{1}{10\times10^{-9}}=0.5\,\text{V}.$

That is enough to corrupt a 3.3 V logic threshold. The fix is a shorter loop, a nearby return plane, and more parallel vias—not a bigger capacitor alone.

---

## 15. Connectors and ESD

- Connectors are the entry point for ESD, surge, and ground offset. Protect at the connector, not at the IC.
- Check current per pin, derating, mating cycles, contact resistance, and creepage/clearance.
- For high-speed connectors, the footprint and pinout are part of the transmission line; a bad connector launch causes reflections.
- Tie the connector shield/chassis to the board ground at the intended point; do not create an unintended ground loop.
- Use a TVS with low capacitance on high-speed lines; use a series resistor/ferrite to share the surge.
- Keep the protected trace short and the return current path direct. The pin sees the TVS clamp plus the loop-inductance drop: $V_{pin}\approx V_{clamp}+(L_t+L_g)\,di/dt$, and the local ground moves by $L_g\,di/dt$. A 15 nH loop at 30 A/ns adds 450 V before the TVS can help.

---

## 16. The one-page design review

Before you send the board out, answer these:

1. Every net has a source, a load, and a return path.
2. Every power pin has decoupling with a tight via loop.
3. Every high-current path is sized for the worst-case temperature and has a Kelvin sense where needed.
4. Every high-voltage barrier has the required creepage/clearance and a defined bridge (Y-cap, stitching, or none).
5. Every fast edge has a controlled-impedance path, a termination strategy, and no stubs.
6. Every crystal has the right load caps, a ground guard, and no noise underneath.
7. Every connector has ESD/surge protection and a defined chassis/ground strategy.
8. Every power stage has a small hot loop, a gate loop, a current-sense filter, and a thermal path.
9. Every ADC input is bounded, filtered, and low enough impedance for the sampling network.
10. Every fault path has a hardware trip that does not depend on firmware.
11. Every test point is accessible, and every rail has a bring-up procedure.
12. The board can be manufactured: minimum trace/space, annular ring, solder mask, fiducials, panel, and assembly.
