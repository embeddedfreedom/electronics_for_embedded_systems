# Embedded Lesson 31 — CAN and CAN FD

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


**Reference:** ISO 11898-1 and ISO 11898-2 (CAN data-link and high-speed physical layer); CAN FD protocol and transceiver application notes; TJA1051T/3, TJA1044, SN65HVD230, and ISO1042-class isolated CAN transceiver datasheets; MCU CAN/CAN FD controller reference manuals (bit timing, sample point, synchronization jump width, transmitter delay compensation, error counters, bus-off); split-termination and common-mode-choke application notes; Lesson 4 on transmission lines; Lesson 9 on differential pairs; Lesson 19 on ESD; Lesson 21 on isolation; Lesson 30 on RS-485 termination and fail-safe bias.

**Why this lesson:** CAN is a differential bus with a firmware timing contract as real as its wiring. The 120 Ω termination at both physical ends, the short stubs, the common-mode choke, the transceiver VIO level, the bus-fault protection, and the isolation barrier are hardware. The bit timing, sample point, synchronization jump width, frame filtering, error counters, bus-off recovery, and CAN FD bit-rate switching are firmware. A node that works at 125 kbps on a 30 cm bench cable can fail at 1 Mbps on a 20 m harness because one terminator is missing, a stub is too long, the sample point is wrong, or a 5 V transceiver is wired to 3.3 V logic without VIO. CAN is robust, but it is not immune to an unterminated transmission line or a missing timing budget. This lesson derives the termination, bit-timing, stub, and bus-off numbers, then checks two ladder benches that show why one missing terminator raises the launch amplitude and rings.

---

## 1. Concept

### 1.1 The CAN physical layer

A high-speed CAN bus is a single twisted pair, CANH and CANL, terminated at both physical ends. Each node has a transceiver that converts the controller's single-ended TXD/RXD to and from a differential signal:

```text
  MCU / CAN controller                 transceiver                 bus
  ┌──────────────────┐   TXD ───────►┌─────────────┐  CANH ──┬──────────────┬── 120 Ω far end
  │ CAN / CAN FD     │   RXD ◄───────│  TJA1051T/3 │         │  twisted pair │
  │ bit timing, FIFO │   VIO ───────►│  or ISO1042 │  CANL ──┼──────────────┼──
  │ error counters   │   STB/EN ────►│  TVS + CMC  │         │              │
  └──────────────────┘               └─────────────┘      120 Ω near end
       3.3 V logic                     5 V bus supply      split termination optional
```

- **Dominant** is the active differential state; the transceiver drives CANH above CANL. **Recessive** is the idle state; both lines relax to the same common-mode voltage through the termination and bias network.
- **Wired-AND arbitration:** a dominant bit overwrites a recessive bit. Any node that sends a recessive bit and sees a dominant bit loses arbitration and stops transmitting. This is why propagation delay and bit timing must let every node see the same bus state before the sample point.
- **Differential receiver:** the receiver decides from $V_{diff}=V_{CANH}-V_{CANL}$ and the common-mode voltage. A typical high-speed CAN transceiver has a differential dominant output around 1.5–2.5 V and a receiver threshold in the hundreds of millivolts; read the exact datasheet rather than assuming a generic number.
- **Termination:** the cable is a transmission line with roughly 120 Ω differential characteristic impedance at the relevant frequency. Terminate at the two physical ends, not at every node.
- **Stubs:** every branch from the main bus to a node is a stub. A long stub reflects; keep it short relative to the bit time and the propagation velocity.
- **Protection and EMC:** TVS diodes and a common-mode choke belong at the connector, with a short low-inductance return to chassis/ground. A common-mode choke suppresses common-mode emissions and ingress; it must not distort the differential eye.
- **Isolation:** if nodes can have a ground difference beyond the transceiver's common-mode range, or if the bus leaves the chassis, use an isolated CAN transceiver/isolator with a proper barrier and isolated bus-side supply.

### 1.2 Reference transceiver choice and logic levels

A 3.3 V MCU on a 5 V CAN bus needs the right logic interface:

- **TJA1051T/3** is the 5 V CAN transceiver with a 3.3 V logic/VIO interface suffix; the plain TJA1051 is a 5 V-logic part. Do not assume the `/3` is a cosmetic variant: the VIO pin sets the logic thresholds and clamps the RXD output to the MCU's supply.
- **TJA1044** and comparable parts are 5 V CAN FD transceivers; check the VIO, data-rate, loop-delay, and protection specifications.
- **SN65HVD230** is a 3.3 V CAN transceiver, appropriate when the controller and bus supply are 3.3 V; check its data rate and bus-fault ratings against the application.
- **ISO1042-class isolated CAN FD transceivers** are used when the bus is isolated from the controller; they need isolated power on the bus side and a layout that keeps the barrier clear.

The logic-side failure modes are simple and expensive:

| Mistake | What happens |
|---|---|
| 5 V transceiver without VIO on a 3.3 V MCU | TXD VIH may be above 3.3 V; the transceiver may not see recessive/dominant reliably, and RXD may drive 5 V into a 3.3 V pin |
| 3.3 V transceiver with 5 V controller | Check whether the inputs are 5 V tolerant; do not rely on a series resistor as a level translator |
| VIO supplied after or separately from VCC | The logic interface can float or back-power the MCU through RXD; define the power sequence and pull-ups |
| No common ground reference | The transceiver common-mode range is finite; a ground offset adds to the differential noise and can exceed the range |
| Bus powered down while another node drives | Unpowered transceivers can load the bus; check the datasheet's unpowered behavior and use a part with proper undervoltage behavior |

### 1.3 Termination, split termination, and the 60 Ω load

The driver is specified with a 60 Ω differential load: two 120 Ω terminators in parallel. At the physical ends:

$$R_{diff}=120\parallel120=60\ \Omega.$$

With a 2 V differential dominant signal:

$$I_{diff}=\frac{2}{60}=33.3\ \text{mA},\qquad P_{each}=\frac{1^2}{120}=8.33\ \text{mW},\qquad P_{total}=16.7\ \text{mW}.$$

The driver supplies $VI=2(0.0333)=66.7$ mW total, including the energy delivered to the two resistors. A single 120 Ω terminator leaves the other end open: the driver current halves, the launch amplitude rises, and the far-end reflection returns to the sample point. A terminator at every node is also wrong; it lowers the differential load below 60 Ω, reduces amplitude, and may overheat the driver.

**Split termination** replaces each 120 Ω resistor with two 60 Ω resistors in series and connects the midpoint to ground or chassis through a capacitor, often 4.7 nF:

```text
  CANH ──┬── 60 Ω ──┐
         │          ├── 4.7 nF ── chassis/ground
         │  60 Ω ───┘
  CANL ──┴──────────┘
```

The differential termination is still 120 Ω because the two 60 Ω resistors are in series across the pair. The midpoint capacitor provides a low-impedance path for common-mode noise while leaving the differential signal nearly untouched. Check the transceiver application note for the intended grounding point and capacitor voltage rating. A split termination with a poor capacitor return is not an EMC fix; keep the capacitor and its return short.

### 1.4 The transmission-line model: why one terminator rings

A twisted pair has distributed inductance and capacitance. A fast edge sees the line as a resistor $Z_0$ until the reflection from the far end returns. A useful discrete model is a ladder of series inductors and shunt capacitors. Each section has

$$Z_0\approx\sqrt{\frac{L}{C}},\qquad t_d\approx\sqrt{LC}.$$

For the lesson ladder, each section is $L=240$ nH and $C=16.7$ pF:

$$Z_0=\sqrt{\frac{240\text{ nH}}{16.7\text{ pF}}}=119.9\ \Omega,\qquad t_d=\sqrt{240\text{ nH}\cdot16.7\text{ pF}}=2.00\text{ ns}.$$

Five sections give a 10.0 ns one-way delay and a 120 Ω characteristic impedance. The source is 60 Ω, matching the 60 Ω differential load formed by two terminators. The bench is a single-ended equivalent of one conductor (or one mode) of the pair: a 60 Ω source driving the ladder, with 120 Ω at each end. The absolute node voltages depend on that equivalent circuit; the ratio and the ring are the lesson.

**Both ends terminated.** At the near end, the 120 Ω near terminator is in parallel with the line input impedance 120 Ω, giving 60 Ω. The 60 Ω source and the 60 Ω load divide the 2 V step in half, launching 1.000 V. The far end is matched by its 120 Ω termination, so the wave is absorbed and the far end settles at 1.000 V. In the real lumped ladder there is a small LC peak at the near node and at the far node during the first 10–20 ns.

**One end terminated.** At the near end, only the line's 120 Ω input impedance is present (the near terminator is missing). The 60 Ω source and the 120 Ω line divide the 2 V step as

$$V_{launch}=2\frac{120}{60+120}=1.333\ \text{V}.$$

The far termination matches the line, so the far end settles at 1.333 V, 33.3% higher than the matched case. The far and near nodes also ring because the ladder is a lumped approximation and the source is not perfectly matched. In a real bus, the missing terminator at the *other* end reflects with a positive coefficient; the reflection travels back and can corrupt the sample point. The bench's one-termination case keeps the far termination and removes the near one, so the dominant visible effect is the higher launch and the LC ring; either way the bus is no longer a matched 60 Ω system.

### 1.5 Bit timing and sample point

A CAN bit is divided into time quanta $t_q$. With a bit rate $f_{bit}$ and $N_q$ quanta per bit,

$$t_q=\frac{1}{f_{bit}N_q}.$$

The nominal bit time is divided into synchronization, propagation, phase-buffer-1, and phase-buffer-2 segments. The sample point is the fraction of the bit at which the controller reads the bus:

$$SP=\frac{t_{sample}}{t_{bit}}.$$

Examples:

- 500 kbps, 16 tq: $t_q=1/(500{,}000\times16)=125$ ns. A sample point at 13 tq is $13/16=81.25\%$.
- 1 Mbps, 8 tq: $t_q=1/(1{,}000{,}000\times8)=125$ ns. A sample point at 6 tq is 75%; at 7 tq, 87.5%.
- 2 Mbps CAN FD data phase, 10 tq: $t_q=1/(2{,}000{,}000\times10)=50$ ns. A sample point at 8 tq is 80%.

The arbitration phase must be conservative: it is limited by the longest cable, transceiver loop delay, oscillator tolerance, and the fact that the dominant sender must win arbitration before the sample point. The data phase in CAN FD can be faster because arbitration is over and the bus is point-to-point on a short harness, but the transceiver's loop delay and pulse-width distortion then dominate.

The oscillator tolerance is not optional. Two nodes at the same nominal bit rate can have clocks offset by tens or hundreds of ppm. A start-of-frame edge resynchronizes the phase, but over a bit and across the sample point the accumulated error must remain inside the phase segments. Use the controller's bit-timing calculator, include the transceiver delay, and verify at temperature with the actual crystal or resonator. The synchronization jump width (SJW) is the maximum correction per edge; do not set it to a random maximum.

### 1.6 CAN FD: faster data phase, TDC, and transceiver asymmetry

CAN FD keeps the CAN arbitration and error-confinement architecture but allows a higher data-phase bit rate and a larger payload (up to 64 bytes). The controller switches from the nominal (arbitration) bit rate to the data bit rate at the BRS (bit-rate switch) sample point and back at the CRC delimiter. The physical-layer consequences are:

- **Two bit-timing sets.** Configure nominal and data prescalers, segments, sample points, and SJW separately. The data phase has a shorter bit and therefore a tighter delay budget.
- **Transmitter delay compensation (TDC).** In the data phase, the transmitter's TXD edge reaches the bus and returns through the transceiver's RXD after the transceiver loop delay $t_{loop}$. At 2–5 Mbps, that delay is a significant fraction of a 200–500 ns bit. TDC measures the delay and shifts the secondary sample point; enable it as the controller datasheet requires and include the transceiver's specified loop-delay range.
- **Transceiver delay symmetry and pulse-width distortion.** The rising and falling propagation delays must match; a 10–20 ns asymmetry becomes a large duty-cycle distortion at 5 Mbps. Choose a CAN FD transceiver, not a legacy 1 Mbps-only part, and check the datasheet's max data rate and delay symmetry.
- **Topology and cable.** CAN FD data-phase speed is for a short, well-terminated bus. Do not run 5 Mbps over a 40 m harness; the propagation delay and reflections alone close the eye. Use the nominal bit rate for arbitration and keep the data phase within the measured harness.
- **Protocol version.** ISO CAN FD (ISO 11898-1:2015) and the earlier non-ISO CAN FD format are not compatible. All controllers and test tools must agree, and the firmware must handle the frame format, CRC, and payload length correctly.
- **Termination and protection are unchanged.** CAN FD still needs 120 Ω at both ends, short stubs, common-mode chokes rated for the data rate, and low-capacitance TVS. A choke or TVS that is fine at 125 kbps can round the 5 Mbps data-phase edges.

### 1.7 Stub length, topology, and cable

A stub is the branch from the main bus to a node's transceiver. The reflection from a stub travels out and back; it must not corrupt the sample point. A common rule of thumb is

$$l_{stub}<\frac{t_{bit}}{10v},$$

where $v$ is the cable propagation velocity, roughly $2\times10^8$ m/s (about 5 ns/m), and $t_{bit}$ is the relevant bit time. This is a starting rule, not a guarantee; connector capacitance, transceiver capacitance, and the number of stubs also matter.

- At 1 Mbps, $t_{bit}=1\,\mu$s: $l_{stub}<1\,\mu\text{s}/(10\times2\times10^8)=0.5$ m theoretical, with a practical target of roughly 0.2–0.3 m.
- At 5 Mbps, $t_{bit}=200$ ns: 0.1 m theoretical, roughly 5 cm practical.
- At 2 Mbps CAN FD data phase, $t_{bit}=500$ ns: 0.25 m theoretical, roughly 0.1 m practical.

Use a daisy-chain (linear bus) with short drops, not a star. Keep the twisted pair together, maintain the differential impedance through connectors, and keep the bus away from motor phase cables and switching-node copper. A 20 m bus at 1 Mbps has about 100 ns one-way propagation delay (5 ns/m), which is already 10% of a bit; add transceiver loop delay and oscillator tolerance before choosing the sample point.

### 1.8 Common-mode, isolation, and protection

CAN tolerates a common-mode voltage range wider than many logic interfaces, but not unlimited. A ground offset, a motor cable's common-mode current, or a fault to battery can push CANH/CANL outside the transceiver's range or exceed its bus-fault rating. If nodes are in different cabinets, on different power systems, or on a long machine harness, isolate the bus with an isolated CAN transceiver and isolated bus-side supply. Keep the isolation barrier's creepage/clearance, barrier capacitance, CMTI, and layout rules from Lesson 21; do not route ground or shield copper across the barrier.

A practical field-bus protection chain at the connector:

1. **Connector and strain relief:** keyed connector, latch or screw lock, cable gland/strain relief, shield terminated to chassis with a short 360° bond or a short wide pigtail.
2. **Common-mode choke:** 51–100 µH class common-mode inductance, current-rated for the bus, differential leakage specified; check the eye at the highest bit rate.
3. **TVS:** low-capacitance TVS on CANH and CANL to the local ground/chassis, with a standoff voltage above the bus common-mode/fault range and a short return. The transceiver's HBM/ESD rating is not an industrial surge rating.
4. **Transceiver:** bus-fault protection, VIO, undervoltage behavior, and CAN FD data rate as required.
5. **Isolation (if needed):** isolated CAN transceiver or digital isolator plus bus-side isolated supply; split termination and TVS on the bus side; barrier clear of copper and slots as required.
6. **Termination:** 120 Ω at each physical end; optional split termination with midpoint capacitor to chassis/ground; do not populate termination at middle nodes.

The shield is an EMC conductor, not the signal return. Ground the shield/chassis per the EMC plan; at high frequency, a long pigtail is an inductor and defeats the shield (Lesson 33 quantifies it). Provide a dedicated reference or isolation for ground offsets.

### 1.9 Firmware-visible behavior: error confinement and bus-off

CAN's error counters are part of the protocol, not a diagnostic afterthought:

- **Error-active:** normal operation; the node sends active error flags.
- **Error-passive:** the node has accumulated enough errors that it may not dominate the bus with active flags; it still communicates but must be treated as degraded.
- **Bus-off:** the transmit error counter exceeds 255; the node stops transmitting. Recovery requires 128 occurrences of 11 consecutive recessive bits (an idle bus), which is $128\times11=1408$ bit times at the nominal bit rate. At 500 kbps that is 2.816 ms; at 1 Mbps, 1.408 ms.
- **Do not auto-restart into a shorted bus.** A node that resets its controller and immediately retries can hammer a fault. Decide whether the application may recover automatically after the bus is idle, or whether a safety/control node should require a service command. Log TEC/REC, bus-off count, and the last error state before clearing.
- **Message filtering:** use hardware acceptance filters, not an interrupt that receives every frame and drops it in software. A busy bus with irrelevant traffic can starve the control loop.
- **Timestamping and jitter:** CAN frames carry no timestamp; the receive interrupt and controller timestamp resolution set the jitter. For motor control, do not run the control loop in the CAN receive ISR; copy the command with a sequence number and time stamp and run a deterministic loop.
- **CAN FD payload handling:** check the DLC-to-length mapping, the frame format, and the CRC; a controller configured for classic CAN will not decode an FD frame and may flag errors. Test both nominal and data bit rates with a known-good analyzer.

### 1.10 Bring-up contract

Before the first frame is sent, verify:

1. Power off: measure CANH–CANL. With both 120 Ω terminators fitted, it should read about 60 Ω; 120 Ω means one is missing; much less means extra terminators or a short.
2. Verify the transceiver VIO, VCC, and logic levels; confirm the MCU's RXD sees a valid recessive level with the bus idle.
3. Check the transceiver's STB/EN/silent pin strapping and the power-up state; the node must not drive the bus during reset unless the application requires it.
4. With the bus disconnected, use loopback or a single-node listen test to verify the controller's bit timing and frame format.
5. Connect two nodes on a short cable. Run at 125 kbps, 500 kbps, then 1 Mbps; read TEC/REC after each.
6. Measure the differential waveform at the far end: dominant/recessive levels, edge rate, ringing, and the sample-point position relative to the eye. Use a differential probe, not two ground-referenced probes.
7. Add the actual harness and stubs; recheck the eye and error counters at the highest bit rate and temperature.
8. Inject bus faults: open, short to ground, short to battery, CANH–CANL short, and a missing terminator. Verify protection, error counters, and bus-off recovery behavior.
9. Check the common-mode choke and TVS at the target bit rate; verify the eye does not collapse.
10. Test ground offset between nodes and decide whether isolation is required. Log everything.

---

## 2. Hand derivation

### 2.1 Ladder impedance and delay

For one ladder section with series inductance $L=240$ nH and shunt capacitance $C=16.7$ pF:

$$Z_0=\sqrt{\frac{L}{C}}=\sqrt{\frac{240\times10^{-9}}{16.7\times10^{-12}}}=119.9\ \Omega,$$

$$t_d=\sqrt{LC}=\sqrt{240\times10^{-9}\times16.7\times10^{-12}}=2.002\ \text{ns}.$$

Five sections: $5t_d=10.01$ ns. The ladder is a transmission-line approximation, not a physical 2 m cable; its 10 ns delay is the model's electrical length. At 1 Mbps, 10 ns is 1% of a bit; at 5 Mbps, 5%. The real harness delay must be added to the transceiver loop delay in the timing budget.

### 2.2 Launch amplitude and reflection

**Both ends terminated.** The near end sees the near 120 Ω terminator in parallel with the line input 120 Ω:

$$R_{near}=120\parallel120=60\ \Omega.$$

With a 60 Ω source and a 2 V step, the near-node launch is

$$V_{launch,2}=2\frac{60}{60+60}=1.000\ \text{V}.$$

The far end is terminated in 120 Ω equal to $Z_0$, so the reflection coefficient is

$$\Gamma_{far}=\frac{120-120}{120+120}=0,$$

and the far end settles at 1.000 V.

**One end terminated.** The near terminator is removed, so the near end sees only the line input 120 Ω:

$$V_{launch,1}=2\frac{120}{60+120}=1.333\ \text{V}.$$

That is 33.3% above the matched launch, or $20\log_{10}(4/3)=2.50$ dB. If the missing terminator is at the far end instead, the far-end reflection coefficient is +1 (open) and the reflected wave adds to the incident wave; the resulting amplitude depends on the source and line impedances and can approach twice the matched level before the source absorbs part of it. Either way, a missing terminator is not a small amplitude change: it breaks the 60 Ω load specification and creates reflections at the sample point.

### 2.3 Termination current and power

With two 120 Ω terminators and a 2 V differential:

$$I=2/60=33.33\ \text{mA}.$$

Each 120 Ω resistor sees half the differential voltage (the two equal resistors are in series across the pair):

$$V_{each}=1\ \text{V},\qquad P_{each}=1^2/120=8.33\ \text{mW},\qquad P_{total}=16.67\ \text{mW}.$$

The driver delivers $VI=66.7$ mW, of which half is termination power and the other half is lost in the driver's internal output stage/series resistance (for an ideal 60 Ω source delivering 2 V into 60 Ω, the source and load dissipate equal power). With one 120 Ω terminator, the resistor sees 2 V and dissipates 33.3 mW; the driver current is 16.7 mA, but the line is mismatched.

### 2.4 Bit timing and oscillator budget

At 1 Mbps and 8 time quanta per bit:

$$t_q=\frac{1}{10^6\times8}=125\ \text{ns}.$$

Sampling at 6 tq gives $6/8=75\%$ of the bit; at 7 tq, 87.5%. A long 20 m bus has about 100 ns one-way cable delay (5 ns/m). The transceiver loop delay adds tens to hundreds of nanoseconds depending on the part. The sum of propagation delay, transceiver delay, and clock drift must leave the bus settled before the sample point. For CAN FD at 2 Mbps with 10 tq, $t_q=50$ ns and an 8 tq sample point is 400 ns; the transceiver loop delay is a large fraction of that, so enable TDC and choose a transceiver with specified loop-delay symmetry.

A simple oscillator check: if the transmitter and receiver differ by $\Delta f/f$, the phase error accumulated over a bit is about $(\Delta f/f)\,t_{bit}$. Two crystals at 100 ppm each give 200 ppm, or 0.02% of a bit—trivial at 1 Mbps. A ceramic resonator or internal RC oscillator at 1% gives 10 ns per 1 µs bit, which is 0.08 tq at 8 tq; the error accumulates until the next frame/edge resynchronization, so it eats phase margin quickly. Use a crystal or a controller-qualified clock source for CAN, and check the total ppm over temperature.

### 2.5 Stub-length rule

From the rule $l_{stub}<t_{bit}/(10v)$ with $v=2\times10^8$ m/s:

- 1 Mbps: $t_{bit}=1\,\mu$s, $l<1/(10\times2\times10^8)=0.5$ m theoretical; practical 0.2–0.3 m.
- 2 Mbps data phase: $t_{bit}=0.5\,\mu$s, $l<0.25$ m; practical about 0.1 m.
- 5 Mbps: $t_{bit}=0.2\,\mu$s, $l<0.1$ m; practical about 5 cm.

The rule assumes a clean stub with a high-impedance node; a stub with a large connector, protection capacitance, or a long ground return is worse. Measure the eye with the real harness and stubs.

### 2.6 Bus-off recovery time

Bus-off recovery requires 128 sequences of 11 recessive bits:

$$N_{bits}=128\times11=1408.$$

At 500 kbps: $1408/500{,}000=2.816$ ms. At 1 Mbps: 1.408 ms. At 125 kbps: 11.264 ms. The controller may require additional idle time or application-controlled recovery; read the controller manual. Do not confuse the error-passive threshold (TEC/REC above 127) with bus-off (TEC above 255); log both.

### 2.7 Common-mode choke and split termination

A common-mode choke presents a high impedance to the common-mode current $I_{CM}$ and a low differential impedance (mostly leakage inductance) to the differential signal. At frequency $f$, the common-mode impedance is approximately

$$|Z_{CM}|\approx 2\pi f L_{CM}.$$

For $L_{CM}=100\,\mu$H at 1 MHz, $|Z_{CM}|=628\,\Omega$; at 10 MHz, 6.28 kΩ (until self-resonance and winding capacitance take over). The differential signal sees the leakage inductance, perhaps 0.5–2% of $L_{CM}$ (0.5–2 µH), which is why the choke must be characterized differentially and the eye checked at the highest bit rate. A choke that is great for 125 kbps can ring or attenuate a 5 Mbps CAN FD data phase.

Split termination with two 60 Ω resistors per end and a 4.7 nF midpoint capacitor to chassis passes the differential signal through 120 Ω while giving common-mode noise a low-impedance path. The capacitor's impedance at 1 MHz is

$$|Z_C|=\frac{1}{2\pi(10^6)(4.7\times10^{-9})}=33.9\ \Omega,$$

compared with hundreds of ohms without it. At 50/60 Hz, the same capacitor has tens of kilohms and does not load the bus differentially; it does, however, need the correct voltage rating and a short chassis connection.

### 2.8 CAN FD delay budget

At 2 Mbps data phase, $t_{bit}=500$ ns and an 80% sample point is at 400 ns. Suppose the transceiver loop delay is 150 ns and cable one-way delay is 100 ns (20 m). The transmitter's edge must travel to the receiver and the receiver's response/edge must be visible before the sample point; the controller's TDC measures the TXD-to-RXD loop delay and shifts the secondary sample point. A 20 ns rise/fall delay mismatch is 4% of the bit; at 5 Mbps (200 ns bit) it is 10%, which is enough to close a marginal eye. Check the transceiver's loop delay, pulse-width distortion, and symmetry at the actual supply, temperature, and load—not only the typical number on the front page.

---

## 3. Worked numerical example

**Example 31.1 — a 1 Mbps CAN bus with eight nodes on 20 m of 120 Ω twisted pair, upgraded later to 2 Mbps CAN FD data phase.** The bus is terminated at both physical ends with 120 Ω. Each node has a short stub, a common-mode choke at the connector, and low-capacitance TVS.

1. **Termination check.** Power off, measure CANH–CANL at any point with both terminators fitted: $120\parallel120=60\,\Omega$. A reading of 120 Ω means one terminator is missing; a reading below about 50 Ω means extra termination or a fault.
2. **Load and power.** At 2 V dominant differential, $I=2/60=33.3$ mA. Each 120 Ω sees 1 V and dissipates 8.3 mW; total termination power is 16.7 mW. Use at least 0.125 W resistors; the margin is for fault and temperature, not because 8 mW is large.
3. **Bit timing.** 1 Mbps with 8 tq gives $t_q=125$ ns. Use a 6 tq sample point (75%) for the 20 m bus, or 7 tq (87.5%) only after measuring the eye and checking the transceiver delay. The cable delay is about 100 ns one way; add the transceiver loop delay and clock tolerance, and verify with a bus analyzer.
4. **Stub budget.** At 1 Mbps, the rule gives 0.5 m maximum theoretical; keep stubs below 0.2–0.3 m. Each stub adds connector/transceiver capacitance and a reflection. Route the main pair daisy-chain, not star.
5. **Bus-off.** At 1 Mbps, recovery requires $128\times11=1408$ bit times = 1.408 ms. Decide whether the motor node may auto-recover after the bus is idle or must wait for a service command. Log TEC/REC and the bus-off event.
6. **CAN FD upgrade.** At 2 Mbps data phase with 10 tq, $t_q=50$ ns and an 8 tq sample point is 400 ns. 20 m of cable is 100 ns one way; a transceiver with 150 ns loop delay and a few tens of ns asymmetry is a significant fraction of the 500 ns bit. Enable TDC, use a CAN FD-rated transceiver with specified delay symmetry, keep the data-phase harness short, and verify the eye at 2 Mbps. A 5 Mbps data phase on this 20 m harness is not realistic; use a short harness or a lower data rate.
7. **Choke and protection.** A 100 µH common-mode choke has $628\,\Omega$ common-mode impedance at 1 MHz. Its differential leakage is much smaller, but still check the 2 Mbps eye with the choke installed. Place low-capacitance TVS at the connector with a short return; ±8 kV HBM on the transceiver is not a substitute for surge/EFT testing.
8. **Ground and isolation.** If the motor node and the PLC node are in different cabinets and the measured ground difference during switching approaches or exceeds the transceiver's common-mode range, use an isolated CAN transceiver with a bus-side isolated supply. Do not run the shield as the CAN ground; bond the shield/chassis per the EMC plan and keep the isolation barrier clear.
9. **Firmware.** Configure acceptance filters in hardware; read TEC/REC; handle error-passive and bus-off; validate DLC/length; use a sequence counter and timestamp for motor commands; never block the control loop in the CAN ISR. Test the exact ISO CAN FD format with the actual tools.
10. **Bring-up evidence.** Record the 60 Ω measurement, idle recessive levels, first frames at 125 kbps/500 kbps/1 Mbps, far-end eye at the sample point, TEC/REC over a long run, and the response to open/short/missing-terminator faults.

---

## 4. Circuit

### 4.1 Matched bus: 120 Ω at both ends

**Netlist (`../embedded_sim/lesson31_can_2term.cir`):**

```ngspice
* Lesson 31: CAN bus equivalent, 120 ohm at both ends
* 5-section 120 ohm ladder, 2 ns per section, 60 ohm source, 2 V step
Vsrc src 0 PULSE(0 2 10n 1n 1n 200n 400n)
Rsrc src n0 60
L1 n0 n1 240n
C1 n1 0 16.7p
L2 n1 n2 240n
C2 n2 0 16.7p
L3 n2 n3 240n
C3 n3 0 16.7p
L4 n3 n4 240n
C4 n4 0 16.7p
L5 n4 far 240n
C5 far 0 16.7p
Rt1 far 0 120
Rt2 n0 0 120
.control
tran 0.1n 300n
setplot tran1
wrdata lesson31_can_2term.txt v(n0) v(far)
.endc
.end
```

![Schematic — Lesson 31: CAN bus equivalent, 120 Ω at both ends](../figures/lesson-31-can-bus-equivalent-120-ohm-at-both-ends.png)

![Waveform — Lesson 31: CAN bus equivalent, 120 Ω at both ends](../graphs/lesson31_can_2term.png)

The source is a 2 V step with a 60 Ω source resistance, matching the 60 Ω differential load of two 120 Ω terminators. The ladder is five 240 nH/16.7 pF sections; each section is a 120 Ω line with about 2 ns delay, so the full model is 10 ns long. `Rt2` is the near-end 120 Ω terminator and `Rt1` is the far-end terminator. The output file has two vectors, so the data columns are `time, v(n0), time, v(far)`; use columns 0, 1, and 3. The far end peaks at 1.162 V around 25.35 ns and settles to 1.000 V; the near node peaks at 1.230 V. The small ring and peak come from the lumped LC ladder and the finite source/termination tolerance, not from a missing terminator.

### 4.2 One missing terminator: far end only

**Netlist (`../embedded_sim/lesson31_can_1term.cir`):**

```ngspice
* Lesson 31: CAN bus equivalent, 120 ohm at the far end only
* 5-section 120 ohm ladder, 2 ns per section, 60 ohm source, 2 V step
Vsrc src 0 PULSE(0 2 10n 1n 1n 200n 400n)
Rsrc src n0 60
L1 n0 n1 240n
C1 n1 0 16.7p
L2 n1 n2 240n
C2 n2 0 16.7p
L3 n2 n3 240n
C3 n3 0 16.7p
L4 n3 n4 240n
C4 n4 0 16.7p
L5 n4 far 240n
C5 far 0 16.7p
Rt1 far 0 120
.control
tran 0.1n 300n
setplot tran1
wrdata lesson31_can_1term.txt v(n0) v(far)
.endc
.end
```

![Schematic — Lesson 31: CAN bus equivalent, 120 Ω at the far end only](../figures/lesson-31-can-bus-equivalent-120-ohm-at-the-far-end-only.png)

![Waveform — Lesson 31: CAN bus equivalent, 120 Ω at the far end only](../graphs/lesson31_can_1term.png)

This is the same ladder with `Rt2` removed. At the near end, the 60 Ω source now drives the 120 Ω line input directly, so the launch is 1.333 V instead of 1.000 V. The far-end termination still matches the line, so the far end settles to 1.333 V—not 1.000 V. The far-end peak is 1.552 V around 25.25 ns; the near node peaks at 1.774 V. The ratio of the far peaks is $1.552/1.162=1.335$, close to the ideal $4/3=1.333$; the ratio of the steady levels is 1.333/1.000. The bench demonstrates the amplitude error of a missing terminator; in a real bus, the missing terminator also creates a reflection at the sample point and can cause bit errors that a simple amplitude check may miss.

### 4.3 Physical CAN node and layout

```text
  MCU + transceiver                           connector/field side
  ┌──────────────────┐   TXD/RXD/VIO   ┌─────────────────────┐
  │ 3.3 V MCU        │◄───────────────►│ TJA1051T/3 (VIO)    │
  │ CAN/CAN FD       │  STB/EN         │ or isolated CAN FD  │
  │ controller       │                 │  ┌── CMC ── TVS ──┐ │
  └──────────────────┘                 │  │                │ │
       3.3 V / GND                      │  └── CANH/CANL ───┼─┼── RJ45/terminal
                                        │     120 Ω end     │ │
                                        └───────────────────┘ │
                                               chassis bond ──┘
```

- **Termination** at the two physical cable ends only. In a multi-drop harness, put the terminators at the two nodes at the ends of the trunk, not at the middle nodes.
- **Stub** from the connector to the transceiver short; keep the branch length to the trunk below the rule for the highest bit rate.
- **Differential pair** CANH/CANL routed as a tight pair with controlled spacing to the connector; keep away from motor phase/switch-node copper and keep a solid return reference under the pair if the board is not isolated.
- **Choke and TVS** at the connector; TVS return short to chassis/ground; check TVS capacitance at the maximum bit rate.
- **Split termination** if used: two 60 Ω resistors at each end, midpoint capacitor to chassis/ground, short return; check the capacitor voltage rating and leakage path.
- **Isolation:** if isolated, keep the barrier clear of copper and slots; place the isolated transceiver across the barrier with the bus side referenced to the isolated bus ground/chassis; maintain creepage/clearance per Lesson 21 and the applicable standard.
- **Test points:** CANH, CANL, TXD, RXD, VIO/VCC, and a ground pin for a differential probe; do not clip a ground-referenced probe to CANH/CANL (you will short one line to ground if the probe ground is tied to earth).

### 4.4 Bring-up checklist

1. Power off: measure 60 Ω across CANH–CANL with both terminators fitted; check for shorts to ground/battery.
2. Verify transceiver VIO/VCC and logic levels; confirm the MCU's RXD idle level and that TXD is recessive during reset.
3. Check termination power/rating and connector pinout; confirm CANH/CANL are not swapped.
4. With the bus disconnected, run controller loopback or a single-node test at 125 kbps; verify bit timing and frame format.
5. Connect two nodes on a short cable at 125 kbps, then 500 kbps, then 1 Mbps; check TEC/REC and error frames.
6. Measure the differential eye at the far end and at the sample point; verify dominant/recessive levels, rise time, ringing, and the effect of the choke/TVS.
7. Add the real harness and stubs; recheck at the highest bit rate and temperature.
8. Test CAN FD data phase separately; enable TDC as required, verify the CRC/frame format with a CAN FD analyzer, and check the data-phase eye.
9. Inject bus faults: open, CANH–CANL short, short to ground, short to battery, missing terminator; verify fault protection and bus-off behavior.
10. Test ground offset/isolation; run a long soak and log error counters, bus-off, and recovery.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson31_can_2term.cir
ngspice -b lesson31_can_1term.cir
```

Analyze the two termination cases:

```python
import numpy as np

for fn in ("lesson31_can_2term.txt", "lesson31_can_1term.txt"):
    d = np.loadtxt(fn)
    t, n0, far = d[:, 0], d[:, 1], d[:, 3]
    on = t >= 10e-9
    k = np.argmax(far[on])
    kk = np.where(on)[0][k]
    steady = far[(t >= 100e-9) & (t <= 200e-9)].mean()
    print(fn)
    print("  far peak", far[kk], "at us", t[kk] * 1e6)
    print("  near peak", n0[on].max())
    print("  steady far mean 100-200 ns", steady)
    print("  far at 100 ns", far[np.argmin(abs(t - 100e-9))])
    print("  far at 200 ns", far[np.argmin(abs(t - 200e-9))])
```

Compute the design numbers:

```python
import math

L = 240e-9
C = 16.7e-12
Z0 = math.sqrt(L / C)
td = math.sqrt(L * C)
print("section Z0", Z0, "td ns", td * 1e9, "5 sections ns", 5 * td * 1e9)
print("2-term launch", 2 * 60 / (60 + 60))
print("1-term launch", 2 * 120 / (60 + 120))
print("far peak ratio", 1.55159564 / 1.1621482)
print("termination current two ends", 2 / 60)
print("each resistor power at 1 V", 1**2 / 120)
for rate, nq in ((500e3, 16), (1e6, 8), (2e6, 10), (5e6, 10)):
    tq = 1 / (rate * nq)
    print(rate, "tq ns", tq * 1e9, "sample 6/8", 6 / 8, "sample 8/10", 0.8)
print("bus-off 500k ms", 128 * 11 / 500e3 * 1e3)
print("bus-off 1M ms", 128 * 11 / 1e6 * 1e3)
print("stub 1M m", 1e-6 / (10 * 2e8), "5M", 0.2e-6 / (10 * 2e8))
```

The data files each have two vectors, so the columns are `time, v(n0), time, v(far)`. The source step begins at 10 ns with a 1 ns rise. The `far` node is the far-end termination; the `n0` node is the near-end bus node.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Ladder section $Z_0$ | 119.9 Ω | ≈120 Ω network | — | $\sqrt{L/C}$ |
| Ladder section delay | 2.002 ns | 2 ns model | — | $\sqrt{LC}$ |
| Five-section delay | 10.01 ns | 10 ns model | — | 5 sections |
| Two-term launch at near node | 1.000 V | ≈1.0 V initial step | — | 60 Ω source into 60 Ω |
| One-term launch at near node | 1.333 V | ≈1.333 V initial step | — | 60 Ω source into 120 Ω line |
| Two-term far settle | 1.000 V | 0.99999 V mean 100–200 ns | <0.01% | Matched termination |
| One-term far settle | 1.333 V | 1.33330 V mean 100–200 ns | <0.01% | Missing near termination |
| Two-term far peak | — | 1.16215 V at 25.35 ns | — | Lumped ladder ring |
| One-term far peak | — | 1.55160 V at 25.25 ns | — | Higher launch + ring |
| Far peak ratio one/two | 1.333 | 1.335 | 0.15% | Matches $4/3$ |
| Two-term near peak | — | 1.23032 V | — | LC ring |
| One-term near peak | — | 1.77435 V | — | Higher launch + ring |
| Termination current, 2 V diff | 33.33 mA | — | — | $2/60$ |
| Each 120 Ω power, 2 V diff | 8.33 mW | — | — | $1^2/120$ |
| Total termination power | 16.67 mW | — | — | Two ends |
| Single-termination power | 33.3 mW | — | — | Full 2 V across 120 Ω |
| 1 Mbps, 8 tq, $t_q$ | 125 ns | — | — | $1/(fN)$ |
| 1 Mbps sample at 6 tq | 75% | — | — | Bit timing |
| 2 Mbps FD, 10 tq, $t_q$ | 50 ns | — | — | Data phase |
| Bus-off recovery, 1 Mbps | 1.408 ms | — | — | $128\times11$ bits |
| Bus-off recovery, 500 kbps | 2.816 ms | — | — | $128\times11$ bits |
| Stub rule, 1 Mbps | 0.5 m theoretical | — | — | Practical 0.2–0.3 m |
| Stub rule, 5 Mbps | 0.1 m theoretical | — | — | Practical ~5 cm |
| 100 µH CMC at 1 MHz | 628 Ω | — | — | $2\pi fL$ |
| 4.7 nF midpoint cap at 1 MHz | 33.9 Ω | — | — | $1/(2\pi fC)$ |

The ladder bench confirms the matched-termination principle: both ends terminated gives a 1.000 V far-end level and a clean step, while one missing terminator raises the far-end level to 1.333 V and increases the peak to 1.552 V. The small peaks above the steady level come from the lumped LC sections and the finite source/termination values, not from a transceiver model. The bench does not model a CAN transceiver, bit timing, arbitration, choke, or TVS; it isolates the transmission-line termination effect.

---

## 7. Numericals to solve

1. **Termination load.** A CAN bus has two 120 Ω terminators and a 2.5 V dominant differential. What is the differential current? What power does each resistor dissipate? What total power does the driver deliver?
2. **Bit timing.** A 250 kbps CAN bus uses 16 time quanta per bit. What is $t_q$? What sample point fraction is 14 tq?
3. **Stub rule.** What is the maximum stub length at 1 Mbps and 5 Mbps by the $t_{bit}/(10v)$ rule with $v=2\times10^8$ m/s? What would you use in practice?
4. **Bus-off.** A controller enters bus-off at 500 kbps. How long is the mandatory 128×11-bit recovery? At 125 kbps?
5. **One terminator.** Why does removing one 120 Ω terminator increase the amplitude but make the bus less reliable? What is the reflection coefficient at an open end?
6. **CAN FD timing.** A 2 Mbps data phase uses 10 tq. What is $t_q$? What is the sample time for an 80% sample point? If the transceiver loop delay is 150 ns, why is TDC needed?
7. **Split termination.** Two 60 Ω resistors in series per end give what differential termination? If the midpoint capacitor is 4.7 nF, what is its impedance at 1 MHz and 10 MHz?
8. **CMC.** A 100 µH common-mode choke carries a 10 mA common-mode current at 1 MHz. What is the approximate common-mode voltage across it? What happens at 10 MHz if the choke self-resonates?
9. **Oscillator error.** Two nodes have crystals with ±50 ppm error each. What is the worst-case relative bit-rate error? Over a 1 µs bit, what is the timing error? Is it acceptable compared with a 125 ns time quantum?
10. **Firmware recovery.** A motor controller on CAN goes bus-off repeatedly during a motor start. What should the firmware log and do instead of immediately resetting and retransmitting? Name the hardware checks you would make.

**Selected checks:**

- (1) $I=2.5/60=41.67$ mA; each resistor sees 1.25 V, $P=1.25^2/120=13.0$ mW; total 26.0 mW; driver delivers $2.5\times0.04167=104.2$ mW (half in the driver/source).
- (2) $t_q=1/(250{,}000\times16)=250$ ns; 14 tq = $14/16=87.5\%$.
- (3) 1 Mbps: $1\,\mu$s/(10×2×10^8)=0.5 m theoretical, use ~0.2–0.3 m or less; 5 Mbps: 0.1 m theoretical, use ~5 cm or less.
- (4) 500 kbps: $1408/500{,}000=2.816$ ms; 125 kbps: $1408/125{,}000=11.264$ ms.
- (5) The load becomes 120 Ω instead of 60 Ω, so the driver launches a larger voltage; but the line is not terminated at one end, so the reflection coefficient at the open end is $(Z_L-Z_0)/(Z_L+Z_0)\to+1$. The reflected wave travels back, overlaps later bits, and can move the sample point across the threshold. The eye closes even though the single-ended amplitude looks larger.
- (6) $t_q=1/(2{,}000{,}000\times10)=50$ ns; 80% sample point is $0.8\times500=400$ ns. The 150 ns transceiver loop delay is 30% of the bit and is not a small skew; TDC measures the TXD-to-RXD loop delay and shifts the secondary sample point so the controller samples the correct bus value.
- (7) Differential termination is 120 Ω per end because the two 60 Ω resistors are in series across CANH–CANL. 4.7 nF: $|Z|=1/(2\pi\times10^6\times4.7\times10^{-9})=33.9$ Ω at 1 MHz; 3.39 Ω at 10 MHz, until parasitic inductance dominates.
- (8) $V=2\pi(10^6)(100\times10^{-6})(0.01)=6.28$ V. At 10 MHz, a real choke has winding capacitance and self-resonance; above self-resonance it looks capacitive and its common-mode impedance falls, so the high-frequency attenuation is not simply 10× higher.
- (9) Worst case ±100 ppm =0.01%; over 1 µs, 0.1 ns. That is 0.0008 tq at 125 ns, tiny. The cable/transceiver delay and sample-point choice dominate at 1 Mbps.
- (10) Log TEC/REC, bus-off count, last error state, bus voltage/ground offset, termination measurement, and which node was transmitting. Do not spin in a reset/retransmit loop; verify 60 Ω, check for a short/open, check VIO and ground difference, let the bus become idle for at least 128×11 bits, and require a qualified recovery/application command. A motor node should not auto-restart into a faulted bus.

---

## Errata and traps

- **One terminator is not a bus.** One 120 Ω leaves the other end mismatched; the bench shows the far end rising from 1.000 V to 1.333 V and peaking at 1.552 V. In a real bus the reflection can close the eye even if the amplitude looks healthy.
- **Do not terminate every node.** Two physical ends only. Extra 120 Ω resistors load the driver below 60 Ω, reduce the differential amplitude, and waste power.
- **The bench ladder is a single-ended equivalent.** The real bus is differential CANH/CANL; the bench's 60 Ω source and 120 Ω line model the differential load/termination. Do not quote the bench's absolute node voltages as a transceiver's CANH/CANL levels; use the ratio and the matched/mismatched behavior.
- **The bench's lumped ladder rings.** The 1.162 V/1.552 V peaks are from the 5-section LC approximation, not from a vendor transceiver. The steady levels (1.000 V and 1.333 V) are the clean transmission-line result; the peaks demonstrate why layout/termination/stub quality matters.
- **A 5 V transceiver is not 3.3 V logic-compatible by default.** Use the `/3` VIO variant (TJA1051T/3) or a 3.3 V transceiver. Check TXD VIH and RXD output levels; do not depend on a series resistor or a tolerant pin.
- **VIO sequencing matters.** If VIO is unpowered while VCC is present, the transceiver may back-power the MCU through RXD or behave unpredictably; check the datasheet and define the power-up/down sequence.
- **A common-mode choke is not automatically good at every bit rate.** It suppresses common-mode currents but its differential leakage and parasitic capacitance can distort the eye. Check CAN FD data-phase waveforms with the choke fitted.
- **Split termination is still 120 Ω differential.** Two 60 Ω resistors in series across the pair are 120 Ω; do not use two 120 Ω in series per end (that would give 240 Ω per end and 120 Ω total differential). Check the midpoint capacitor's voltage rating and grounding.
- **ESD rating is not surge/EFT immunity.** ±8 kV HBM is a handling/component spec. Industrial buses need low-capacitance TVS, a common-mode choke, a short chassis return, and often isolation; run the actual EMC/surge tests.
- **Bus-off is not a reset button.** Recovery requires 128×11 recessive bits (1.408 ms at 1 Mbps, 2.816 ms at 500 kbps) and often application policy. A firmware reset that immediately retries can hammer a shorted bus and hide the root cause.
- **The sample point is part of the bit rate.** Two nodes at the same bit rate but different sample points/oscillator tolerances can communicate on the bench and fail at temperature or with a longer cable. Use the controller's bit-timing tool and measure the eye.
- **CAN FD is not just faster classic CAN.** The ISO and non-ISO formats differ; the data-phase CRC, DLC mapping, TDC, transceiver delay symmetry, and bit-rate switching must all be configured. Test with the actual CAN FD analyzer and tools.
- **Do not run 5 Mbps CAN FD over a long harness.** The 200 ns bit and cable/transceiver delay/reflections leave no margin. Keep the high-speed data phase short and well terminated; use a lower data rate or a different physical layer for long cables.
- **The shield is not the signal ground.** Use the shield for chassis/EMC bonding per the plan; do not carry ground-offset current through it. If the ground difference exceeds the transceiver's common-mode range, isolate.
- **Do not probe CANH/CANL with two ground-referenced probes.** The probe grounds can short the bus to earth or create a ground loop; use a differential probe or an isolated scope.
- **Do not test bus faults on a live production node without current limiting and protection.** A sustained short to battery or ground can destroy a transceiver; use a protected fixture and verify the transceiver's bus-fault rating.

---

**Next:** Lesson 32 moves from the industrial differential bus to the host and network connectors: USB high-speed edge budgets and ESD capacitance, Ethernet magnetics, common-mode chokes, Bob Smith termination and its resonance trap, connector shielding, and layout.
