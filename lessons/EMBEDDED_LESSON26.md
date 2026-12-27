# Embedded Lesson 26 — Encoders, Hall Sensors, Resolvers, and Position Interfaces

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


**Reference:** AM26LV32IDR RS-422 line receiver datasheet; TIA/EIA-422 electrical characteristics; encoder datasheets (PPR, channels, index, line driver, cable, maximum frequency); AS5048A magnetic absolute encoder datasheet; AD2S1210 resolver-to-digital converter datasheet; resolver and sin/cos interface application notes; the motor controller's timer, input-capture, and ADC specifications.

**Why this lesson:** position is the feedback that turns a motor into a servo. The same cable that carries a few nanoseconds of encoder edge next to a 20 kHz motor phase can also carry ground noise, common-mode transients, and reflections. Firmware turns A/B edges into counts, captures the index, decodes Hall states, or samples sin/cos and resolver outputs; hardware sets the differential levels, termination, receiver thresholds, and cable shielding. A missing termination creates false edges; a reversed A/B pair makes the loop unstable; a noisy index creates a position jump. This lesson covers the four common position interfaces—incremental quadrature, Hall, sin/cos or resolver, and SPI absolute encoders—and the numbers that decide whether the interface is usable.

---

## 1. Concept

### 1.1 Position interface families

**Incremental differential encoder (RS-422).** Two square-wave channels A and B are in quadrature, with a once-per-revolution index Z. Differential pairs A/A−, B/B−, and Z/Z− are transmitted over a twisted pair and received by a line receiver such as the AM26LV32IDR. The MCU timer counts edges and determines direction from the A/B phase relationship. Quadrature decoding gives four counts per encoder pulse (both edges of both channels), so a 1000 PPR encoder gives 4000 counts/rev. The incremental encoder gives relative motion and needs a homing routine at startup; an absolute encoder gives a known position immediately.

**Hall sensors.** Three digital Hall switches placed 120° electrical apart give six commutation states per electrical revolution. They are used for six-step BLDC commutation and as a rough position reference at startup. Hall resolution is 60° electrical, far too coarse for sinusoidal FOC, and the placement/alignment is motor-specific. Hall states are not a precision encoder; a high-resolution encoder or resolver is added when smooth torque or accurate position is required.

**Magnetic absolute encoder (SPI).** An AS5048A measures the angle of a diametrically magnetized magnet over the IC and reports a 14-bit absolute angle over SPI: 16,384 counts/rev, or 0.0219° per LSB. It is absolute within one revolution (single-turn); it does not know how many shaft turns have elapsed unless a multi-turn mechanism, gear, battery-backed counter, or multi-turn encoder is added. Resolution is not accuracy: magnet placement, eccentricity, temperature, and nonlinearity can make the real accuracy much worse than 0.1°.

**Resolver and sin/cos sensors.** A resolver has an excitation winding driven at 10–20 kHz and two stator windings whose amplitudes are proportional to $\sin\theta$ and $\cos\theta$. A resolver-to-digital converter (RDC) such as the AD2S1210 (10–16 bit) demodulates and tracks the angle, or firmware can sample the sin/cos signals and compute $\operatorname{atan2}$. An optical or magnetic sin/cos encoder outputs differential sine and cosine signals at 1 Vpp or similar; interpolation in the ADC/DSP gives fine angle resolution, but offset, gain mismatch, quadrature error, and noise limit the accuracy before quantization does.

### 1.2 Reference circuit

```text
  encoder (RS-422)                twisted pair              receiver (3.3 V)
  ┌────────────┐      A/A−  ──────────────────────────── A/A− ┌──────────┐
  │ line driver│      B/B−  ──────────────────────────── B/B− │ AM26LV32 │── A, B ── MCU timer/QEI
  │  +5 V/3.3 V│      Z/Z−  ──────────────────────────── Z/Z− │ 100–120Ω │── Z ───── MCU input capture
  └────────────┘             100 Ω termination at receiver    └──────────┘
                                  │       │
                                 GND     shield/chassis (one-end ground)

  resolver:    excitation ── rotor ── stator SIN/COS ── AD2S1210 ── SPI/parallel ── MCU
  sin/cos:     differential SIN/COS ── ADC (simultaneous) ── atan2 ── MCU
  absolute:    AS5048A ── SPI ── MCU (14-bit angle, diagnostics)
  Hall:        3× Hall ── 3.3 V/5 V conditioned ── timer/GPIO ── commutation table
```

The reference incremental interface is a 3.3 V AM26LV32IDR quad differential receiver powered from the logic rail. Order the active `IDR` grade; some older DIP/SOIC grades are obsolete or have different speed/grade suffixes. Terminate the cable at the receiver with 100–120 Ω across each differential pair (or across the pair as specified by the encoder/cable). Add fail-safe biasing if the encoder can be unplugged and the receiver has no internal fail-safe. Use the MCU's quadrature decoder or a timer with two input-capture channels; for the index, use a separate input capture and gate it with a valid A/B state.

For a resolver, the AD2S1210 provides excitation and tracking demodulation; check the resolver's transformation ratio, excitation frequency range, and phase shift. For a sin/cos encoder, use simultaneous-sampling ADCs (or tightly timed multiplexed sampling) so the sine and cosine are measured at the same angle; a sample-time skew produces an angle error proportional to speed.

### 1.3 Datasheet contract

| Part | Parameter | Value | Condition / note |
|---|---|---:|---|
| **AM26LV32** | Supply | 3.3 V | Quad differential line receiver |
| **AM26LV32** | Signaling | RS-422 | Check input common-mode range and threshold |
| **AM26LV32** | Speed | Up to about 32 MHz | Cable, termination, and load dependent |
| **AS5048A** | Resolution | 14 bit | 16,384 counts/rev, 0.0219°/LSB |
| **AS5048A** | Interface | SPI | Absolute within one revolution (single-turn) |
| **AS5048A** | Accuracy | Check datasheet | Resolution ≠ accuracy; magnet/mounting dominate |
| **AD2S1210** | Resolution | 10–16 bit | Programmable RDC |
| **AD2S1210** | Excitation | 10–20 kHz | Check resolver transformation ratio and phase |
| **Encoder line driver** | Output | RS-422 differential | 100–120 Ω cable, terminated at receiver |

The encoder datasheet's PPR, maximum output frequency, supply, output format (line driver vs open collector), index width, and cable length rating are all part of the contract. A 5 V open-collector encoder cannot be wired directly to a 3.3 V MCU pin over a long cable; use a proper line receiver/comparator and level translation. The AM26LV32's input common-mode range is limited; verify that the encoder's ground and the receiver's ground stay within that range under motor switching and cable voltage drop, or use an isolated receiver.

### 1.4 Quadrature decoding, direction, and illegal states

Each A/B channel is a square wave shifted by 90° electrical. With 4× decoding, every rising and falling edge of A and B produces a count. One direction follows the cycle

| State | A | B | Count in the positive direction |
|---|---:|---:|---:|
| S0 | 0 | 0 | — |
| S1 | 0 | 1 | +1 |
| S2 | 1 | 1 | +1 |
| S3 | 1 | 0 | +1 |
| S0 again | 0 | 0 | +1 |

The opposite sequence (S0→S3→S2→S1→S0) counts negative. Which physical shaft direction is positive depends on the wiring and mounting; define it on the bench. Swapping A and B reverses the reported direction, which can turn a negative-feedback servo into positive feedback. Check the sign with the motor disconnected and the shaft turned in the defined positive direction. In software, handle every legal transition and detect illegal transitions (both channels changing at once, or a skipped state) as a noise/velocity fault rather than silently miscounting. The timer's hardware quadrature mode does this in silicon; if you decode in an interrupt, keep the service time shorter than the minimum edge interval or you will miss counts at high speed.

The index pulse occurs once per mechanical revolution. Use input capture to timestamp it, filter it for minimum width, and require a valid A/B state at the index edge. The index is not a home switch: it identifies a mechanical phase within one revolution, not a unique machine position. A homing routine typically moves to a home switch, then searches for the index edge to establish a repeatable zero. If the encoder is single-turn absolute, the index may be unnecessary for angle within one turn, but multi-turn position still needs a reference.

### 1.5 Differential termination and reflections

A twisted-pair cable has characteristic impedance $Z_0$, commonly 100–120 Ω for encoder cable. To prevent reflections, terminate at the receiver with a resistor equal to $Z_0$:

$$R_{term}=Z_0\approx100\ \Omega.$$

With a 5 V differential signal across 100 Ω, the termination current is 50 mA and the resistor dissipates

$$P=\frac{V^2}{R}=\frac{5^2}{100}=0.25\ \text{W}.$$

Use a 0.25 W or larger resistor; a 0603 0.1 W part drifts or fails. In a real differential pair, each driver output drives one line and the receiver sees the difference; the termination is across the pair, not from each line to ground. Do not add a second termination at the driver end unless the driver is source-terminated for a different signaling standard; double termination halves the received amplitude and doubles driver current. Keep the stub from the connector to the receiver short compared with the edge rise time.

The bench uses a single-ended 0–5 V source with 10 Ω source resistance driving a lossless 100 Ω line, with 10 pF receiver capacitance. This is a teaching model of the transmission-line physics, not a vendor RS-422 transceiver. The source launch into the line is

$$V_i=V_s\frac{Z_0}{R_s+Z_0}=5\frac{100}{110}=4.545\ \text{V}.$$

With a matched 100 Ω termination and no capacitance, the far end eventually reaches 4.545 V. With the 10 pF receiver capacitance, the load initially looks like a short and charges through the line/source impedance; the resulting reflected wave returns to the mismatched 10 Ω source ($\Gamma_s=(10-100)/(10+100)=-0.818$) and bounces back, producing a brief 5.72 V peak before settling to 4.545 V. With no termination, the open-end reflection coefficient is $+1$, so the incident 4.545 V doubles to about 9.09 V at the far end; the receiver capacitance and repeated reflections drive the bench peak to 10.31 V with persistent ringing. That ringing can cross a receiver threshold multiple times and produce false counts.

### 1.6 Resolver and sin/cos angle extraction

A resolver's stator voltages are amplitude-modulated by rotor angle:

$$v_{\sin}(t)=kE\sin\theta\sin(\omega_e t),\qquad
v_{\cos}(t)=kE\cos\theta\sin(\omega_e t),$$

where $k$ is the transformation ratio (often around 0.5, check the datasheet), $E$ is the excitation amplitude, and $\omega_e$ is the excitation frequency (10–20 kHz). The RDC multiplies by the excitation reference, demodulates the envelopes, and tracks $\theta$ with a type-II loop; the output is a digital angle with programmable resolution. The excitation phase shift through the resolver and cable must be accounted for, and the sin/cos envelopes must stay within the receiver's input range over temperature and cable length. Loss of excitation, a shorted winding, or an open cable should be detected as a fault; an RDC without loss-of-signal diagnostics is a hazard in a servo.

A sin/cos encoder gives similar envelopes without a separate excitation winding; the sensor outputs $\sin\theta$ and $\cos\theta$ directly (often differential, 1 Vpp). After sampling both channels, the angle is

$$\theta=\operatorname{atan2}(v_{\sin},v_{\cos}),$$

with quadrant handling and calibration for offset, gain mismatch, and orthogonality. A small offset or gain error creates a once-per-revolution angle error; a quadrature (90° phase) error creates a twice-per-revolution error. Calibrate over a full turn if accurate position is required. The interpolation inside a sin/cos encoder or RDC can give 14–16+ bits of resolution, but the sensor's mechanical and magnetic/optical accuracy still limits absolute accuracy.

### 1.7 Velocity estimation and quantisation

The simple fixed-window velocity estimate is

$$\omega=\frac{\Delta N}{N_{rev}\Delta t},$$

where $N_{rev}$ is counts per revolution and $\Delta t$ is the measurement window. With 4000 counts/rev and a 1 ms window, one count is

$$\Delta\omega=\frac{1}{4000(0.001)}=0.25\ \text{rev/s}=15\ \text{rpm}.$$

At 3000 rpm that is 0.5% resolution, which is coarse for a smooth velocity loop; at low speed it is unusable. Use a longer window at low speed, or measure the time between edges (period method) for fine low-speed resolution, or combine both (M/T method). The period method has better low-speed resolution but becomes noisy at high speed when edges are very close; the fixed-window method is better at high speed. Any velocity estimate needs low-pass filtering for the derivative term, and the filter adds phase lag that must be included in the loop stability analysis. The encoder's edge jitter, quantisation, and the sample-time skew between channels all feed the velocity noise.

### 1.8 Hall alignment, commutation, and sensor fusion

For a BLDC with $p$ pole pairs, the electrical angle is $p$ times the mechanical angle, and the Hall states change six times per electrical revolution. With one Hall placed at each 120° electrical position, the six states map to six commutation sectors. The mapping depends on the motor's winding direction, Hall mounting, and phase labels; a table copied from another motor can run backward or lock the rotor. Verify the table with the motor unloaded, a low bus voltage, and a current-limited supply; compare Hall edges with phase back-EMF or with a scope on the phase voltages. A Hall sensor's switching threshold and hysteresis vary with temperature and magnet gap, so the edge timing can shift with speed and load.

At startup, a Hall sensor gives a rough sector; an absolute SPI encoder gives angle within one turn; a resolver gives continuous absolute angle; an incremental encoder gives only a relative count and needs homing. For FOC, the rotor angle must be accurate to a few electrical degrees for good torque; a 60° Hall sector is not enough, so use an encoder/resolver, a high-resolution sin/cos sensor, or a sensorless observer at speed. In a sensored/sensorless hybrid, handle the handover smoothly and detect a stalled or disconnected sensor.

### 1.9 Firmware-visible behavior and bring-up contract

- **Direction sign:** verify A/B phase and count direction before closing the loop. Swapping A and B changes the sign of position and velocity.
- **Count width:** use a 32-bit position counter or handle rollover explicitly; a 16-bit counter at 4000 counts/rev wraps at 16 revolutions.
- **Index capture:** capture and timestamp the index; reject glitches shorter than a valid pulse; require a valid A/B state.
- **Simultaneous sampling:** for sin/cos or resolver firmware demodulation, sample sine and cosine at the same instant; skew creates a speed-dependent angle error.
- **SPI absolute encoder:** check CRC/parity and diagnostic bits if the part provides them; a missing or corrupt frame must not be treated as a valid angle. Respect the SPI mode and maximum clock, and allow for conversion time.
- **Resolver excitation:** monitor excitation amplitude/phase and detect loss of signal; a resolver with no excitation reports a plausible-looking but meaningless angle.
- **Hall pull-ups:** Hall sensors are often open-collector; provide the correct pull-up to the logic rail, filter the edges, and check the voltage levels at the MCU pin.
- **Cable shield:** ground the shield at the cabinet/chassis end (or per the system's EMC plan); keep the shield connection short and avoid a ground loop through both ends unless the chassis bonding plan calls for it. Separate encoder cable from motor phase cables; use twisted pairs and, if needed, a common-mode choke or ferrite.
- **ESD/transients:** a long encoder cable picks up motor switching and ESD. Add series resistors/TVS or a protected receiver where the environment requires it; do not expose a 3.3 V MCU pin directly to a cable.

---

## 2. Hand derivation

### 2.1 Quadrature resolution and count rate

For a 1000 PPR encoder with 4× decoding:

$$N_{rev}=1000\times4=4000\ \text{counts/rev},\qquad
\theta_{count}=\frac{360^\circ}{4000}=0.09^\circ.$$

At 3000 rpm ($50$ rev/s):

$$f_{count}=50\times4000=200{,}000\ \text{counts/s},\qquad
T_{count}=\frac{1}{200{,}000}=5\ \mu\text{s}.$$

The MCU has 5 µs between counts; a 1 kHz polling loop misses almost all of them. Use the timer's quadrature mode or an interrupt/capture path that can service a 200 kHz edge rate. A 2500 PPR encoder at 2000 rpm:

$$N_{rev}=10{,}000,\qquad \theta=0.036^\circ,\qquad
f_{count}=\frac{2000}{60}\times10{,}000=333{,}333\ \text{counts/s},$$

so the interval is 3 µs. Check the receiver's maximum frequency and the cable's bandwidth, not just the MCU timer.

### 2.2 Line impedance and termination power

For a 100 Ω cable, the termination is 100 Ω. With a 5 V differential signal:

$$I=\frac{5}{100}=50\ \text{mA},\qquad P=\frac{5^2}{100}=0.25\ \text{W}.$$

A 0.1 W 0603 resistor is not adequate; use at least a 0.25 W part (and preferably 0.5 W for margin and temperature). The driver must supply 50 mA into the termination; check the line driver's output current and voltage drop at that load. In a differential pair, the driver's two outputs switch in opposite directions around a common-mode voltage, so each output contributes to the pair current; the receiver's common-mode range must include the driver's offset and cable ground shift.

The bench's source launch is 4.545 V because the 10 Ω source and 100 Ω line form a divider. If the source were matched with a 100 Ω series resistor, the launch would be 2.5 V; with a 100 Ω termination the far end would settle to 2.5 V. RS-422 drivers are low-impedance voltage sources, not 100 Ω source-terminated drivers, so the 4.545 V launch is the relevant teaching case; the receiver termination still absorbs the wave after the initial capacitor transient.

### 2.3 Reflection coefficients and bench peaks

At the source, $\Gamma_s=(R_s-Z_0)/(R_s+Z_0)=-0.818$. At the open receiver, $\Gamma_L=+1$; at a matched 100 Ω receiver, $\Gamma_L=0$ after the receiver capacitance has charged. The incident wave is 4.545 V. The open-end first reflection adds another 4.545 V, giving about 9.09 V; receiver capacitance makes the initial load look like a short, so the actual waveform has a fast transient and multiple reflections. The bench gives:

- **terminated:** peak 5.72 V at about 26 ns, then settles to 4.545 V; the peak is a residual reflection from the 10 pF receiver capacitance returning from the mismatched source.
- **open:** peak 10.31 V at about 26 ns, with multiple reflections that swing roughly 0.3–8.9 V in the following tens of nanoseconds (for example 8.90 V at 48.7 ns, 1.78 V at 60.2 ns, and 0.33 V at 37.3 ns) before decaying toward the 5 V source voltage. The open-line peak is well above the 5 V signal and can damage a 5 V receiver or create false edges.

The 5 ns line delay means the first reflection returns to the source at 20 ns and the second reaches the receiver at 25 ns, which is why the peaks occur around 26 ns in the bench.

### 2.4 Sin/cos quantisation

A 12-bit ADC with a 3.3 V reference has

$$1\ \text{LSB}=\frac{3.3}{4096}=0.806\ \text{mV}.$$

If the sine and cosine signals are single-ended 1 Vpp, the full 1 V span is about $1/0.806\text{ mV}=1241$ codes, so the raw angle LSB is roughly $360/1241=0.290^\circ$. If the differential sin/cos signal has a 2 Vpp span after the receiver subtracts the complements, the span is 2481 codes and the raw angle resolution is $360/2481=0.145^\circ$. The interpolation/arctan calculation can produce finer values than the ADC LSB, but the actual error is dominated by offset, gain mismatch, noise, and mechanical alignment unless calibrated. For a resolver, a 16-bit RDC has $360/65{,}536=0.0055^\circ$ LSB and a 14-bit RDC has $0.0220^\circ$ LSB; those are resolution figures, not a guarantee of system accuracy.

### 2.5 Resolver transformation ratio and excitation

Suppose the resolver has a transformation ratio $k=0.5$ and is excited with 5 Vrms at 10 kHz. The stator envelopes are approximately 2.5 Vrms at maximum; the sine and cosine channels must stay inside the RDC/ADC input range over the full rotation and temperature. If the excitation is 10 Vrms and $k=0.5$, the output is 5 Vrms—check the receiver's maximum input before connecting. The excitation frequency must be within the resolver's and RDC's specified range (often 10–20 kHz), and the cable's shunt capacitance and series inductance add phase shift that the RDC must track or compensate. A resolver is rugged and works at high temperature and in dirty environments, but its accuracy depends on the transformation ratio, phase shift, and the RDC's tracking loop; read the resolver datasheet's accuracy and the RDC's accuracy separately.

### 2.6 Velocity quantisation and loop implications

With 4000 counts/rev and a 1 ms window, one count = 15 rpm as above. At 3000 rpm, the count rate is 200 kHz, so a 1 ms window contains 200 counts; one-count quantisation is 0.5% of full speed. If the velocity loop needs 1% accuracy at 60 rpm, the 1 ms window gives only 4 counts (huge quantisation); at 60 rpm the count rate is only 4 kHz, so a 1 ms window is 4 edges. Use longer windows at low speed (for example 10 ms gives 40 counts at 60 rpm and 1.5 rpm quantisation), or measure the period between edges: at 60 rpm the edge period is 250 µs, and a 10 MHz timer gives 0.004% resolution on that period. The trade is latency: a 10 ms velocity window adds phase lag to the loop. Design the estimator with the loop bandwidth and mechanical resonance in mind.

### 2.7 Hall timing

For a 10-pole-pair motor at 3000 rpm:

$$f_e=\frac{3000}{60}\times10=500\ \text{Hz}.$$

Each electrical cycle has six Hall transitions, so the Hall edge rate is $6\times500=3$ kHz, or one state every $1/(3000)=333\,\mu$s. The firmware commutation table updates at 3 kHz; that is easy for an interrupt, but the Hall edges are coarse in angle (60° electrical) and may shift with speed and temperature. For FOC or smooth low-speed torque, use the Hall only for startup sector detection and hand over to an encoder/resolver/sensorless observer.

---

## 3. Worked numerical example

**Example 26.1 — 1000 PPR incremental encoder at 3000 rpm with a 100 Ω cable and a 3.3 V AM26LV32 receiver.** The encoder has A/A−, B/B−, and Z/Z−; the cable is 100 Ω twisted pair; the receiver has 10 pF input capacitance; the MCU timer decodes 4×.

1. **Resolution and count rate:** 1000 PPR × 4 = 4000 counts/rev; $360/4000=0.09^\circ$/count. At 3000 rpm, $50\times4000=200{,}000$ counts/s, or one count every 5 µs. The timer must handle 200 kHz edges; polling at 1 kHz is not enough.
2. **Termination:** 100 Ω across the differential pair at the receiver; with 5 V differential, 50 mA and 0.25 W. Use a 0.25 W or larger resistor and keep the stub short.
3. **Transmission line:** 100 Ω line, 5 ns delay, 10 Ω source launch 4.545 V. The terminated bench peaks at 5.721 V and settles to 4.545 V; the open bench peaks at 10.310 V with sustained ringing swinging roughly 0.3–8.9 V in the following window. The terminated case is usable; the open case can false-trigger the receiver. In a real RS-422 system, terminate at the receiver and verify the eye at the maximum cable length.
4. **Velocity:** a 1 ms fixed window gives 15 rpm quantisation; at 3000 rpm that is 0.5%. For low-speed accuracy, use a longer window or period measurement. Motor loop bandwidth and derivative filtering determine the usable window.
5. **Sin/cos comparison:** a 14-bit absolute magnetic encoder gives 16,384 counts/rev and $360/16{,}384=0.02197^\circ$ LSB; a 16-bit resolver RDC gives 65,536 counts/rev and $0.0055^\circ$ LSB. A 12-bit ADC over a 2 Vpp differential sin/cos pair gives about 0.145° raw quantisation. All of these resolutions can be finer than the sensor's real accuracy; specify accuracy separately from resolution.
6. **Hall sensor:** at 3000 rpm and 10 pole pairs, $f_e=500$ Hz and Hall edges arrive at 3 kHz (one state per 333 µs). The six Hall states are suitable for six-step commutation, not for fine FOC angle.
7. **Homing and index:** the index occurs once per mechanical revolution. Capture it with the timer, validate the A/B state, and use it only after the home switch has established the machine turn. A single-turn absolute sensor gives angle at power-up but not multi-turn position; a resolver gives continuous angle but needs excitation and fault monitoring.

---

## 4. Circuit

### 4.1 Terminated RS-422 line bench

**Netlist (`../embedded_sim/lesson26_encoder_terminated.cir`):**

```ngspice
* Lesson 26: RS-422 encoder line, 100 ohm, 5 ns delay, terminated 100 ohm
Vsrc src 0 PULSE(0 5 10n 1n 1n 200n 400n)
Rsrc src in 10
T1 in 0 out 0 Z0=100 TD=5n
Rterm out 0 100
Crecv out 0 10p
.control
tran 0.05n 120n
setplot tran1
wrdata lesson26_encoder_terminated.txt v(in) v(out)
.endc
.end
```

![Schematic — Lesson 26: RS-422 encoder line, 100 ohm, 5 ns delay, terminated 100 ohm](../figures/lesson-26-rs-422-encoder-line-100-ohm-5-ns-delay-terminated-.png)

![Waveform — Lesson 26: RS-422 encoder line, 100 ohm, 5 ns delay, terminated 100 ohm](../graphs/lesson26_encoder_terminated.png)

The source is a 0–5 V step at 10 ns with a 1 ns edge, a 200 ns pulse, and a 400 ns period. The lossless line has $Z_0=100\,\Omega$ and 5 ns one-way delay; the receiver is a 100 Ω termination in parallel with 10 pF input capacitance. This is a single-ended teaching approximation of one differential pair; the actual differential receiver sees the difference between the two lines and rejects common-mode noise. The data file has two vectors, so columns are `time, v(in), time, v(out)`; the receiver voltage is column 3 (0-based index 3, meaning the fourth column of the file). `v(in)` is the near-end line voltage, which includes the source reflection; `v(out)` is the far-end receiver voltage.

### 4.2 Unterminated RS-422 line bench

**Netlist (`../embedded_sim/lesson26_encoder_open.cir`):**

```ngspice
* Lesson 26: RS-422 encoder line, 100 ohm, 5 ns delay, unterminated receiver
Vsrc src 0 PULSE(0 5 10n 1n 1n 200n 400n)
Rsrc src in 10
T1 in 0 out 0 Z0=100 TD=5n
Rterm out 0 1Meg
Crecv out 0 10p
.control
tran 0.05n 120n
setplot tran1
wrdata lesson26_encoder_open.txt v(in) v(out)
.endc
.end
```

![Schematic — Lesson 26: RS-422 encoder line, 100 ohm, 5 ns delay, unterminated receiver](../figures/lesson-26-rs-422-encoder-line-100-ohm-5-ns-delay-unterminate.png)

![Waveform — Lesson 26: RS-422 encoder line, 100 ohm, 5 ns delay, unterminated receiver](../graphs/lesson26_encoder_open.png)

The only change is the 1 MΩ receiver resistance, which approximates an open circuit. The far-end voltage doubles by reflection, peaks at 10.31 V, and rings because the low-impedance source is not matched to the line. A real receiver without termination can see false edges and can be damaged by the overshoot; do not rely on the receiver's input clamp to absorb it. The same `wrdata` layout applies: time is repeated before each vector, so receiver voltage is column 3 in numpy.

### 4.3 Quadrature receiver, Hall, resolver, and absolute encoder wiring

```text
  Incremental:
    encoder A/A− ── twisted pair ── termination ── AM26LV32 ── MCU QEI A
    encoder B/B− ── twisted pair ── termination ── AM26LV32 ── MCU QEI B
    encoder Z/Z− ── twisted pair ── termination ── AM26LV32 ── MCU input capture
    receiver VCC = 3.3 V; decouple at pin; fail-safe bias if disconnect possible

  Hall:
    Hall 1/2/3 (open collector) ── pull-up to logic ── RC filter/ Schmitt ── MCU GPIO

  Resolver:
    AD2S1210 EXC+/EXC− ── resolver rotor; SIN/COS ── RDC; SPI/parallel ── MCU
    shield/ground per resolver cable; monitor loss of excitation

  Absolute SPI:
    AS5048A CS/SCLK/MOSI/MISO ── series resistors if long ── MCU SPI
    magnet centered on axis, correct air gap, check diagnostic bits
```

- Place the termination resistor at the receiver connector, not at the encoder end. Keep the differential trace pair together and matched; avoid stubs.
- Ground the cable shield at the chassis/enclosure entry per the EMC plan; avoid a long unshielded pigtail. Keep encoder wiring away from motor phase cables and DC-link wiring.
- Use differential probes for bench measurements of A/A−; never clip a ground-referenced scope probe to one side of a differential pair or to a floating power stage.
- For long encoder cables, add series damping/TVS protection at the receiver and verify the receiver's common-mode range with the motor switching.
- Give Hall inputs hysteresis and filtering; a Hall edge near a PWM edge can chatter.
- For resolver/sin-cos, keep sine and cosine traces matched in length and impedance; route as a differential pair group and avoid asymmetry that adds phase error.

### 4.4 Bring-up points

1. Power off: check encoder supply, receiver supply, common-mode range, and cable pinout; verify the termination value at the receiver.
2. With the motor disconnected, turn the shaft by hand and count A/B edges; verify 4× decoding, direction, and index position. Check for illegal states.
3. Measure A/B rise time, overshoot, and ringing at the receiver with a differential probe. Confirm the termination is present and the receiver is not saturating.
4. Run the motor at low speed and compare the count rate with the expected $N_{rev}\times$ rev/s; verify no missed counts and check the timer overflow behavior.
5. Run at maximum speed with the longest cable; check the eye, common-mode shift, and count integrity. Verify the receiver's propagation delay and MCU timer latency.
6. Capture the index pulse over several revolutions; verify width, position, and noise immunity. Exercise the homing routine with the real mechanism.
7. For Hall sensors, verify each state against the motor back-EMF/commutation table; check the handover at low speed and the startup sector.
8. For resolver/sin-cos, verify excitation amplitude/frequency/phase, sample alignment, offset/gain calibration, and loss-of-signal detection. Rotate through 360° and compare against a reference.
9. Inject motor PWM noise and ESD/transient stress on the encoder cable; verify no false counts, no CRC errors, and no latch-up. Check the shield/ground arrangement.
10. Log position/velocity over a long move and compare with an independent measurement; check drift, quantisation, and velocity-loop stability.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson26_encoder_terminated.cir
ngspice -b lesson26_encoder_open.cir
```

Analyze the terminated and open receiver waveforms:

```python
import numpy as np
for fn in ("lesson26_encoder_terminated.txt", "lesson26_encoder_open.txt"):
    d = np.loadtxt(fn)
    t, vin, vout = d[:, 0], d[:, 1], d[:, 3]
    m = (t >= 20e-9) & (t <= 100e-9)
    print(fn)
    print("  peak far end", vout.max(), "at", t[np.argmax(vout)]*1e9, "ns")
    print("  settled (50-100 ns) mean", vout[(t >= 50e-9) & (t <= 100e-9)].mean())
    print("  20-100 ns min/max", vout[m].min(), vout[m].max())
    # first local extrema after the edge
    for k in range(1, len(vout)-1):
        if t[k] > 14e-9 and vout[k] > vout[k-1] and vout[k] >= vout[k+1] and vout[k] > 5.2:
            print("  local max", round(t[k]*1e9, 3), "ns", round(vout[k], 4), "V")
```

Compute the design numbers:

```python
import numpy as np
print("launch V", 5*100/(10+100))
print("open ideal", 2*5*100/(10+100))
print("termination I", 5/100, "A; P", 5**2/100, "W")
print("gamma source", (10-100)/(10+100))
print("1000 PPR 4x", 1000*4, "angle", 360/(1000*4))
print("3000 rpm count rate", 3000/60*4000, "Hz; interval us", 1/(3000/60*4000)*1e6)
print("velocity quant rpm, 1 ms", 1/(4000*0.001)*60)
print("14 bit angle", 360/2**14, "16 bit", 360/2**16)
print("sin/cos 2Vpp codes", 2/(3.3/4096), "angle", 360/(2/(3.3/4096)))
```

The data file has two vectors, so `np.loadtxt` columns are 0=time, 1=v(in), 2=time, 3=v(out). The `wrdata` time columns are repeated; do not assume one time column at the left and all data after it.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| 1000 PPR, 4× counts/rev | 4000 | — | — | $4\times$ edges |
| Angle per count | 0.09° | — | — | $360/4000$ |
| Count rate at 3000 rpm | 200,000 counts/s | — | — | 50 rev/s × 4000 |
| Count interval at 3000 rpm | 5 µs | — | — | 1/200 kHz |
| Line termination, 5 V across 100 Ω | 50 mA, 0.25 W | — | — | $V/R$, $V^2/R$ |
| Source launch, 10 Ω / 100 Ω line | 4.545 V | 4.545 V | <0.1% | Divider $Z_0/(R_s+Z_0)$ |
| Terminated far-end peak | 4.545 V ideal | 5.721 V | 26% | 10 pF receiver + source mismatch reflection |
| Terminated settled far end | 4.545 V | 4.545 V | <0.1% | Matched termination after capacitor charges |
| Open far-end first peak | 9.09 V ideal | 10.310 V | 13% | Capacitance and multiple reflections |
| Open ringing after edge | — | ~0.3–8.9 V (decaying) | — | Mismatched 10 Ω source, open load |
| Source reflection coefficient | −0.818 | — | — | $(10-100)/(10+100)$ |
| 14-bit absolute encoder LSB | 16384 counts/rev, 0.02197° | — | — | $360/2^{14}$ |
| 16-bit resolver RDC LSB | 65536 counts/rev, 0.0055° | — | — | $360/2^{16}$ |
| 12-bit sin/cos, 2 Vpp | 2481 codes, 0.145° | — | — | $360/2481$ |
| Velocity quantisation, 1 ms, 4000/rev | 15 rpm | — | — | One count/window |
| 1 ms velocity quantisation at 3000 rpm | 0.5% | — | — | 15/3000 |
| Hall edge rate, 10 pp, 3000 rpm | 3 kHz | — | — | $6\times500$ Hz |

The terminated and open benches show the same transmission-line mechanism as Lesson 4, now applied to an encoder cable. The terminated case still has a residual peak because the teaching source is 10 Ω, not matched to the 100 Ω line, and the receiver capacitance presents a brief mismatch. In a real RS-422 link, the receiver termination is still the first requirement; verify the actual receiver, cable, and driver with a differential probe and an eye diagram at the maximum cable length.

---

## 7. Numericals to solve

1. **Quadrature resolution.** A 2500 PPR encoder is decoded 4×. How many counts per revolution? What is the angle per count? At 2000 rpm, what is the count rate and the time between counts?
2. **Absolute encoder.** A 14-bit absolute encoder has how many counts per revolution? What is the angle per LSB? If its accuracy is ±0.1°, how many LSBs of error is that?
3. **Termination.** A 100 Ω differential termination sees a 5 V differential signal. What is the current and power? What resistor package/rating would you choose?
4. **Sin/cos ADC.** A 1 Vpp single-ended sin/cos signal is sampled by a 12-bit, 3.3 V ADC. What is the approximate angle resolution from quantisation alone? What if the differential signal after subtraction is 2 Vpp?
5. **Velocity quantisation.** A 4000-count/rev encoder is measured over a 1 ms window. What is the velocity quantisation in rpm? What window gives 1 rpm quantisation at low speed?
6. **Resolver RDC.** A 12-bit RDC covers 0–360°. What is the angle per LSB? A 16-bit RDC? What additional error sources exist beyond quantisation?
7. **Hall timing.** A 7-pole-pair motor runs at 4000 rpm. What is the electrical frequency? How often does the Hall state change, and how long is each Hall state?
8. **Cable transient.** A 5 V step with 10 Ω source drives a 100 Ω line with an open receiver. What is the ideal first peak at the receiver? If the receiver is 3.3 V and has a 4.0 V absolute maximum, what protection or termination is needed?
9. **Sample skew.** A sin/cos pair is sampled 1 µs apart while the shaft turns at 3000 rpm and the sensor has 1 electrical cycle per revolution. What angle error does the skew create? What if the sensor has 10 pole pairs (10 electrical cycles per revolution)?

**Selected checks:**

- (1) $2500\times4=10{,}000$ counts/rev; $360/10{,}000=0.036^\circ$; $2000/60\times10{,}000=333{,}333$ counts/s; interval $3\,\mu$s.
- (2) $2^{14}=16{,}384$, $360/16{,}384=0.02197^\circ$; $0.1^\circ/0.02197^\circ\approx4.6$ LSB, so accuracy is much worse than one LSB.
- (3) $I=5/100=50$ mA; $P=5^2/100=0.25$ W; choose at least a 0.25 W part, preferably 0.5 W, with suitable tolerance and temperature rating.
- (4) $3.3/4096=0.806$ mV; 1 V/0.806 mV ≈1241 codes, $360/1241=0.29^\circ$; 2 Vpp ≈2481 codes, $360/2481=0.145^\circ$. Calibration/offset/gain/noise usually dominate.
- (5) $1/(4000\times0.001)=0.25$ rev/s $=15$ rpm; for 1 rpm, one count must represent 1/60 rev/s, so the window is $1/(4000\times(1/60))=0.015$ s $=15$ ms.
- (6) $360/4096=0.0879^\circ$; $360/65{,}536=0.00549^\circ$. Offset, gain, phase, resolver transformation ratio, excitation phase, noise, cable, and tracking-loop error dominate at these resolutions.
- (7) $f_e=(4000/60)\times7=466.7$ Hz; Hall transitions $6f_e=2800$ Hz; one state lasts $1/2800=357\,\mu$s.
- (8) Ideal open-end reflection doubles the 4.545 V incident wave to 9.09 V; the bench peak is 10.31 V. Terminate the receiver with 100 Ω and use a receiver rated for the RS-422 range; add series/TVS protection and ensure the receiver's absolute maximum is not exceeded.
- (9) $3000$ rpm $=50$ rev/s $=18{,}000^\circ$/s; 1 µs skew = $0.018^\circ$ mechanical. With 10 pole pairs, electrical angle error is $0.18^\circ$ electrical. At higher speed or more pole pairs the skew error grows; sample simultaneously or compensate.

---

## Errata and traps

- **Resolution is not accuracy.** A 14-bit magnetic encoder has 0.0219° LSB but its accuracy can be ±0.1° or worse because of magnet mounting, eccentricity, and nonlinearity. A 16-bit RDC has 0.0055° LSB but the resolver and excitation limit real accuracy.
- **A single-ended encoder on a long cable is a noise antenna.** Use RS-422/differential signaling, twisted pairs, and a differential receiver; do not run a 5 V single-ended signal directly into a 3.3 V MCU pin.
- **No termination means reflections.** The open bench peaks at 10.31 V and rings; a real receiver can false-trigger or be damaged. Terminate at the receiver with the cable's characteristic impedance.
- **The bench is a single-ended approximation.** It models one line of a differential pair with a 5 V ground-referenced source. A real RS-422 signal is differential, with common-mode range, receiver threshold, and line-to-line termination; use a differential probe and check common-mode limits.
- **Even the terminated case has a residual peak.** The teaching source is 10 Ω, mismatched to the 100 Ω line, and the 10 pF receiver capacitance creates a brief short-like reflection. In a real link, the receiver termination is essential, but layout, receiver capacitance, and driver impedance still matter at high edge rates.
- **The index is not a home switch.** It occurs once per revolution, not once per machine. Home to a switch first, then capture the index; verify the index with a valid A/B state and filter glitches.
- **A/B swap reverses the feedback sign.** Check the count direction against the motor's positive direction before enabling the loop; a reversed sign can make a servo run away.
- **Hall placement is motor-specific.** A Hall table from another motor can run backward or lose torque. Align it on the bench and verify against back-EMF or phase voltages; Hall resolution (60° electrical) is not enough for FOC.
- **Absolute is not multi-turn.** An AS5048A gives absolute angle within one revolution; if the mechanism must know shaft turns through power cycles, add a multi-turn sensor, gear, or maintained counter.
- **Resolver excitation and phase are part of the measurement.** Loss of excitation or a shorted winding can produce a plausible-looking angle. Monitor excitation/loss-of-signal and account for transformation ratio and phase shift.
- **Sample-time skew creates angle error.** Sine and cosine must be sampled simultaneously (or compensated); 1 µs skew at 3000 rpm is 0.018° mechanical and 0.18° electrical for a 10-pole-pair motor.
- **Velocity differentiation amplifies noise.** A fixed 1 ms window has 15 rpm quantisation at 4000 counts/rev; a short window plus derivative filtering adds phase lag. Use period measurement at low speed or a longer window, and design the estimator with the loop bandwidth.
- **The bench is a lossless line with ideal source and 10 pF load.** It shows the reflection mechanism and the value of termination; it does not model a vendor RS-422 transceiver, cable losses, common-mode transients, or ESD. Check those on the real board.
- **The data file has repeated time columns.** `wrdata` with two vectors writes `time, v(in), time, v(out)`; receiver voltage is column 3, and the time columns repeat. Do not assume a single time column followed by all signals.
- **Do not clip a grounded scope probe to an isolated motor/encoder node.** Use differential probes or isolated channels; a ground clip can short the barrier or inject noise.
- **The 10.31 V open-line peak is a warning, not a receiver rating.** Select a receiver/transceiver rated for RS-422 common-mode and differential ranges, terminate properly, and add protection if the cable can pick up motor transients.

---

**Next:** Lesson 27 takes the motor-drive electronics onto the PCB: DC-link layout, bus capacitors, gate-loop and power-loop inductance, Kelvin current-sense routing, thermal vias, and the EMI consequences of the switching stage.
