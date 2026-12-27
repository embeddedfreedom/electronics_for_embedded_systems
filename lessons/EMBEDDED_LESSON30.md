# Embedded Lesson 30 — UART, RS-485, and Modbus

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


**Reference:** TIA/EIA-485-A electrical specifications (differential output, receiver threshold, common-mode range, unit load, termination); SN65HVD72, SN65HVD75, THVD1450, SN65HVD3082E, and MAX485 datasheets; isolated RS-485 transceiver and isolator datasheets; Modbus over Serial Line Specification and Implementation Guide (RTU framing, inter-frame gap, baud rates, CRC); UART/USART baud-rate and oversampling documentation; TVS and common-mode choke datasheets; Lesson 4 on transmission lines; Lesson 10 on ESD and surge; Lesson 19 on UART levels and protection; Lesson 21 on isolation.

**Why this lesson:** RS-485 is a firmware interface with analog failure modes. The UART settings, DE/RE timing, turnaround delay, retry policy, and Modbus framing live in firmware, while termination, fail-safe bias, common-mode range, ground offset, protection, and cable topology live in hardware. A node that works on a 30 cm bench cable can fail in the field because the bias network is too weak with two terminations, because DE is released before the last stop bit, because a ground offset exceeds the transceiver's common-mode range, or because a floating bus leaves RX oscillating. Firmware cannot fix a missing termination or an electrically invalid idle state. This lesson derives the bias and timing numbers, verifies them in two benches, and gives the bring-up and protocol contract.

---

## 1. Concept

### 1.1 The half-duplex RS-485 node

```text
  MCU 3.3 V                         isolated or non-isolated transceiver
  ┌─────────┐   TX  ───────────────► DI    A ──┬── 120 Ω at each physical end
  │  UART   │   RX  ◄─────────────── RO    B ──┴── twisted pair, 100–120 Ω
  │  GPIO   │   DE  ───────────────► DE/RE
  └─────────┘   RE  ───────────────►      │
                                        680 Ω / 390 Ω fail-safe bias
                                        TVS + common-mode choke at connector
                                        shield / chassis / ground per EMC plan
```

A half-duplex RS-485 link uses one differential pair, A and B. The transceiver converts the MCU's single-ended UART TX to a differential driver output when DE is asserted, and converts the differential bus to a single-ended RX when the receiver is enabled. Because only one driver may be active at a time, the protocol (for example Modbus RTU master/slave) must guarantee a single talker. Two enabled drivers fight each other and can exceed the transceiver's current or thermal ratings.

The interface has two boundaries:

- **Logic side:** 3.3 V or 5 V UART levels, TX/RX/DE/RE pins, baud-rate accuracy, interrupts, DMA or FIFO, and the firmware's turnaround timing.
- **Bus side:** differential termination, fail-safe idle bias, common-mode voltage range, cable impedance and length, ESD/surge protection, isolation if ground offsets are large, and connector/shield grounding.

For a 3.3 V design, the SN65HVD72 (3.3 V, 250 kbps, ±15 kV IEC ESD, 1/8 unit load) is a reasonable slow/medium Modbus part; SN65HVD75 or THVD1450 are faster 3.3 V options. For legacy 5 V buses, SN65HVD3082E is a current 5 V choice. The classic MAX485 is a legacy part; obsolete MAX3485/SP3485 designs should not be started for new hardware. Check the exact suffix, supply, data rate, fail-safe behavior, and common-mode range in the datasheet; a pin-compatible name is not a specification.

### 1.2 Termination: two ends, not every node

A twisted-pair cable has a characteristic impedance of roughly 100–120 Ω. To prevent reflections, terminate the cable at both physical ends with a resistor equal to its differential characteristic impedance:

$$R_{term}=Z_0\approx120\ \Omega.$$

Two 120 Ω terminations in parallel give 60 Ω differential, which is the load RS-485 drivers are specified for. One termination leaves the other end mismatched; reflections corrupt the far-end eye, especially at higher baud and longer cables. Terminating every node in a multi-drop network is also wrong: it lowers the differential load below 60 Ω, over-loads the driver, reduces the amplitude, and creates unnecessary power dissipation.

Put the termination resistor at the connector/end of the cable, not in the middle of a stub. Keep the stub from the connector to the transceiver short. With a 2 V differential signal across a single 120 Ω terminator, the current is

$$I=\frac{2}{120}=16.7\ \text{mA},\qquad P=\frac{2^2}{120}=33.3\ \text{mW}.$$

With two terminations, the differential load is 60 Ω, the driver supplies 33.3 mA, each resistor sees 1 V and dissipates 8.3 mW, and the total termination power is 16.7 mW (the driver supplies 66.7 mW). Use resistor power ratings with margin and check the driver's specified differential load; the 33.3 mW is average for a 2 V differential waveform and rises if the driver output is larger or the termination value is lower.

### 1.3 Fail-safe bias: keeping the idle bus defined

When no driver is active, the differential bus is high-impedance. Without bias, noise can pull A and B around and the receiver output can oscillate; the UART then sees false start bits. A fail-safe bias network holds A above B with no driver so the receiver output stays in the idle (mark) state. A common arrangement is a resistor from A to the positive supply and a resistor from B to ground at one node:

```text
        +Vbias
          │
         Rbias
          │
    A ────┼──── bus A
    B ────┼──── bus B
          │
         Rbias
          │
        GND
```

Only **one** node should carry the bias network. Two bias networks in parallel change the equivalent resistance and shift the idle differential voltage. The receiver load also matters: a standard RS-485 receiver is one unit load, nominally 12 kΩ; a 1/8-unit-load transceiver is about 96 kΩ. The bench uses 12 kΩ as a conservative receiver load and compares one 120 Ω termination with two 120 Ω terminations (60 Ω differential).

The idle differential voltage is

$$V_{AB}=V_{bias}\frac{R_L}{2R_{bias}+R_L},\qquad
R_L=R_{term}\parallel R_{rx}.$$

With $V_{bias}=5$ V, $R_{rx}=12$ kΩ, and one 120 Ω terminator, $R_L=118.81\,\Omega$. With two terminations, $R_L=60\parallel12\text{k}=59.70\,\Omega$. The receiver threshold requirement is at least ±200 mV (the receiver must resolve a differential greater than 200 mV; a receiver may have an internal threshold offset within the standard window). Table 30.1 shows the result.

**Table 30.1 — Fail-safe idle differential voltage, 5 V bias, 12 kΩ receiver load**

| Bias resistor (each) | One 120 Ω termination | Two terminations (60 Ω) | Comment |
|---:|---:|---:|---|
| 680 Ω | 0.4017 V | 0.2103 V | Two-term margin only 10 mV above 200 mV; not robust |
| 390 Ω | 0.6609 V | 0.3555 V | Two-term margin 155 mV; preferred in this example |

The symmetric divider puts A and B at $V_{cm}=2.5$ V with $V_A=2.5+V_{AB}/2$ and $V_B=2.5-V_{AB}/2$. The bench's operating point confirms both the common-mode and differential values. The 680 Ω/two-termination case is the trap: it looks fine with one termination or a short bench setup, but it is only 10 mV above the guaranteed receiver threshold and will fail with resistor tolerance, supply variation, ground noise, or a slightly heavier receiver load. At 3.3 V the situation is worse: with 680 Ω, two terminations give only 0.139 V; with 390 Ω, 0.235 V (still only 35 mV margin). At 3.3 V, choose the bias resistors from the actual receiver thresholds and supply, or use a transceiver with a strong internal fail-safe and verify the worst-case bus load.

The bias resistors also load the active driver. When a node drives the bus, the driver must supply current through the termination and the bias network. Check the driver's output current and differential voltage with the actual bias values and both terminations; a very strong bias can prevent the driver from reaching the required differential level or increase power dissipation.

### 1.4 Cable length, stub, and topology

A useful first-order rule for RS-485 cable length is

$$L\times \text{baud}\le 10^7,$$

where $L$ is in metres and baud is bits per second. At 9600 baud, $L\le1042$ m; at 115200 baud, $L\le87$ m; at 1 Mbps, $L\le10$ m. The rule is about cable rise time, attenuation, and sampling margin, not a hard physical limit; a lower-capacitance cable, slew-limited transceiver, or lower baud can go farther. A daisy-chain (bus) topology with short stubs is much better than a star. Each stub adds reflection and capacitance; keep stubs short compared with the bit time and cable delay. Use twisted pair for A/B, keep the pair together, and keep the cable away from motor phase and switching-node wiring.

Cable characteristic impedance varies with frequency and cable construction. Measure or obtain the cable datasheet; do not assume every "RS-485 cable" is exactly 120 Ω at every frequency. For long or high-surge installations, add a common-mode choke and TVS diodes at the connector, with the TVS placed so its return current has a short path to chassis/earth ground. The transceiver's ±15 kV IEC ESD rating is an ESD rating, not a complete surge protection design for industrial surge/EFT; check the installation environment and add coordinated TVS/series impedance/gas discharge or isolation as required.

### 1.5 Ground offset, common mode, and isolation

RS-485 receivers have a finite common-mode range, commonly −7 V to +12 V for parts such as SN65HVD72. The transceiver can tolerate a ground difference within that range, but the difference reduces noise margin and may exceed the range during a fault, a motor switching event, or a long cable with high current in the ground conductor. If nodes are on different power systems, in different buildings, or near a motor drive, use an isolated transceiver or an isolated repeater. The isolation barrier has the same creepage, clearance, barrier capacitance, CMTI, and layout rules as Lesson 21.

Do not assume the shield is the signal ground. The cable shield is a chassis/EMC shield; it may be bonded at one or both ends depending on the EMC plan, but it should not carry the signal return current. Provide a dedicated signal reference conductor or isolation. A shield connected through a long pigtail has high inductance and is ineffective at high frequency; bond it to the chassis with a short, wide connection or a 360° clamp.

### 1.6 UART framing and Modbus RTU timing

A UART character has a start bit, data bits (usually 8), optional parity, and one or more stop bits. Modbus RTU commonly uses 8 data bits, even parity, one stop bit (11 bits total including start/parity/stop), or 8-N-2 depending on the device; both ends must match exactly. At 9600 baud,

$$T_{char}=\frac{11}{9600}=1.146\ \text{ms}.$$

The RTU inter-frame gap is at least 3.5 character times, or

$$T_{3.5}=3.5\times1.146=4.01\ \text{ms}.$$

At 115200 baud, $T_{char}=11/115200=95.5\,\mu$s and $T_{3.5}=334\,\mu$s. A frame is separated from the next by at least this idle gap; the receiver uses the gap to detect frame boundaries. If the transmitter or DE turnaround violates the gap, the slave may merge frames or reject the frame. Use a hardware timer or UART idle-line detection, not a low-priority software delay, and account for the last stop bit, the transceiver enable/disable time, and the turnaround delay of the other node.

Modbus RTU also adds a 16-bit CRC over the address, function, and data; the CRC is checked before acting on a frame. Broadcast address 0 is write-only and produces no response. Exception responses report illegal function, illegal data address, illegal data value, or device failure. The firmware should validate function code, address, length, CRC, and register bounds before touching hardware. A malformed frame must not write a relay or a motor command.

### 1.7 DE/RE timing and the last byte

DE (driver enable) must be asserted before the first start bit appears on the bus and held until the last stop bit has finished, including the transceiver's driver enable/disable delay. A common firmware bug is to release DE as soon as the UART's transmit data register is empty (TXE) rather than waiting for the transmit shift register to finish and the last stop bit to leave the pin (TC/transmission complete). The last byte is then truncated at the connector, and the receiver sees a missing or shortened stop bit.

At 115200 baud one bit is

$$T_{bit}=\frac{1}{115200}=8.681\ \mu\text{s}.$$

The bench sends 0x55 LSB-first (bits 1,0,1,0,1,0,1,0) with a start bit and a stop bit. The last data bit is low from about 79.45 µs to 88.12 µs; the stop bit and idle mark begin at 88.13 µs. The "good" DE stays high through the frame; the "early" DE releases at 82 µs, during the last data bit. The driver then turns off and the line is left at the fail-safe mark level (0.24 V at the receiver in this simplified model) instead of returning to the active high level (1.98 V). At 88.2 µs, the good line is already rising to 1.926 V and reaches 1.98 V after 90 µs; the early-disabled line is 0.24 V from 83 µs onward. The receiver sees a corrupt last bit/stop bit. The bench makes the failure obvious; a real UART may report a framing error, drop the byte, or accept a corrupted value.

Firmware should:

1. Assert DE (and disable receiver if half-duplex RE is tied to DE) before writing the first byte; wait for the transceiver's enable time if it is slow.
2. Load the UART FIFO/transmit register and let the UART send the bytes; do not toggle DE from a "TX empty" interrupt.
3. Wait for the UART's transmission-complete flag (shift register empty and last stop bit sent), then wait at least the driver disable time before releasing DE.
4. If RE is controlled, wait for the bus to settle before enabling RX; if RE is tied low/enabled, ensure the receiver ignores its own transmission (or mask it in software).
5. Respect the Modbus 3.5-character gap before the next transmit opportunity, including the other node's response time.
6. On error (framing, parity, CRC, timeout), count the error, back off, and retry according to the protocol rather than hammering the bus.

If a hardware auto-direction transceiver is used, verify its automatic DE timing at the highest baud and temperature; some auto-direction circuits can truncate the last bit or respond to the wrong bus state. For deterministic timing, a GPIO-controlled DE with a UART TC interrupt/timer is often clearer.

### 1.8 Physical layer protection and layout

- Place the RS-485 transceiver close to the connector; keep A/B as a tight differential pair with controlled spacing and a short stub.
- Put TVS diodes at the connector, with low-capacitance parts for the chosen baud; check that the TVS capacitance does not round the edge or distort the eye. Add series resistors or a common-mode choke if the EMC/surge plan requires; check the choke's differential impedance and current rating.
- Provide a common-mode choke for emissions/immunity in noisy installations, but verify the differential signal at the highest baud. A choke's leakage inductance and winding capacitance can degrade the eye.
- Use a ground reference conductor or isolation; do not rely on the cable shield as the only ground return.
- Keep the bias network at one node, near the transceiver, with a clean supply and decoupling. The bias node is a DC network; it should not inject switching noise into A/B.
- Terminate at the physical cable ends; if the connector is not at the end, account for the stub from the connector to the termination.
- Protect the logic side: series resistors on TX/DE/RE, ESD diodes on connector-exposed signals, and level translation if the MCU is 3.3 V and the transceiver is 5 V.
- Keep isolation creepage/clearance if an isolated transceiver is used; do not cross the barrier with control traces or with the shield.

### 1.9 Firmware-visible failure modes

- **Idle/float:** with no bias or missing termination, RX may chatter; configure fail-safe and verify idle differential at the far end with a meter/scope.
- **DE timing:** last byte corrupt; verify TX complete and DE timing at the connector, not just at the MCU pin.
- **Turnaround race:** master/slave response collides; verify the 3.5-character gap and driver disable/enable times.
- **Ground offset:** communication fails when another load switches; measure ground difference with a differential probe/isolated scope; isolate if outside common-mode range.
- **Reflections/termination:** works at 9600 baud on a short cable, fails at 115200 or long cable; measure eye and termination.
- **Bias overload:** works with one node, fails with two terminations; measure $V_{AB}$ with all nodes powered and no driver.
- **Protocol/CRC:** framing/parity/CRC errors point to baud mismatch, parity mismatch, noise, or timing; log the raw bytes and error counters.
- **Surge/ESD:** transceiver resets or latches after cable event; check TVS, ground path, and isolation.

---

## 2. Hand derivation

### 2.1 Bias network with one and two terminations

The bias divider has $R_{bias}$ from A to $V_{bias}$, $R_{bias}$ from B to ground, and a differential load $R_L$ between A and B. By symmetry, the common-mode node is $V_{bias}/2$; the differential current flows from $V_{bias}$ through the top resistor, through $R_L$, and through the bottom resistor to ground. The total series resistance is $2R_{bias}+R_L$, so

$$V_{AB}=V_{bias}\frac{R_L}{2R_{bias}+R_L}.$$

The receiver and termination loads are in parallel across A/B. For one 120 Ω termination and a 12 kΩ receiver:

$$R_L=120\parallel12{,}000=\frac{120\times12{,}000}{12{,}120}=118.81\ \Omega.$$

With two 120 Ω terminations, the termination equivalent is 60 Ω:

$$R_L=60\parallel12{,}000=\frac{60\times12{,}000}{12{,}060}=59.70\ \Omega.$$

Then:

$$V_{AB,680,1}=5\frac{118.81}{1360+118.81}=0.4017\ \text{V},\qquad
V_{AB,680,2}=5\frac{59.70}{1360+59.70}=0.2103\ \text{V},$$

$$V_{AB,390,1}=5\frac{118.81}{780+118.81}=0.6609\ \text{V},\qquad
V_{AB,390,2}=5\frac{59.70}{780+59.70}=0.3555\ \text{V}.$$

The node voltages are $V_A=2.5+V_{AB}/2$ and $V_B=2.5-V_{AB}/2$. The bench returns 2.70086/2.29914 V, 2.60513/2.39487 V, 2.83047/2.16953 V, and 2.67775/2.32225 V for the four cases, confirming the differential values to five decimal places. The 680 Ω two-termination case leaves only 10.3 mV above a 200 mV receiver threshold; 390 Ω leaves 155.5 mV.

### 2.2 Termination current and power

With two 120 Ω terminations, the differential load is 60 Ω. For a 2 V differential driver:

$$I_{diff}=\frac{2}{60}=33.3\ \text{mA};$$

each termination sees 1 V (the two equal resistors divide the differential voltage), so

$$P_{each}=\frac{1^2}{120}=8.33\ \text{mW},\qquad P_{total}=16.7\ \text{mW}.$$

The driver supplies $P=V I=2(0.0333)=66.7\ \text{mW}$. With one 120 Ω termination, the driver supplies 16.7 mA and the single resistor dissipates 33.3 mW, but the line is mismatched. Check the driver's output current and thermal rating with the bias network included; the bias current adds to the termination current when the driver is active.

### 2.3 Cable length and bit timing

Using $L\times\text{baud}\le10^7$:

- 9600 baud: $L\le10^7/9600=1042$ m.
- 19200 baud: $L\le521$ m.
- 115200 baud: $L\le86.8$ m.
- 1 Mbps: $L\le10$ m.

At 115200 baud, the bit time is

$$T_{bit}=\frac{1}{115200}=8.681\ \mu\text{s}.$$

A 10-bit frame (start + 8 data + stop) is 86.81 µs. The bench sends one start-like low interval, 0x55 LSB-first, and the stop bit; the good driver is enabled from 0.6 µs to 100 µs, and the early driver is disabled at 82 µs, about 6.1 µs before the stop bit and 6.7 µs before the end of the bit period. The disabled driver clamps the modeled line at 0.4 V source through a 40 Ω/60 Ω divider = 0.24 V, while the enabled high level is 3.3 V × 60/(40+60) = 1.98 V. The early release loses the final transition; at 88.2 µs the good line is 1.926 V and the bad line is 0.24 V.

### 2.4 Modbus RTU inter-frame timing

For 11 bits/character at 9600 baud, $T_{char}=11/9600=1.146$ ms and $T_{3.5}=3.5T_{char}=4.01$ ms. At 115200 baud, $T_{char}=95.49\,\mu$s and $T_{3.5}=334.2\,\mu$s. At 57600 baud, $T_{char}=190.97\,\mu$s and $T_{3.5}=668.4\,\mu$s. The receiver's frame detector must see at least 3.5 character times of idle; if the transmitter starts the next frame sooner, or the slave replies before the master has released the bus, bytes can be lost or merged. A practical firmware implementation uses a hardware timer with a 3.5-character timeout and a byte-complete/timeout interrupt, and validates CRC and length before processing. For baud >19200, Modbus RTU commonly uses a fixed 1.75 ms inter-frame gap (check the protocol revision and device compatibility) rather than scaling 3.5 characters; the firmware should follow the product's protocol specification and test both ends together.

### 2.5 UART sampling margin

A typical UART samples each bit with 16× oversampling and detects the start-bit edge, then samples near the middle of each bit. With 11 bits in a frame, the accumulated timing error from the transmitter and receiver clocks must be less than about half a bit over the frame, or roughly ±2% for a 10–11 bit frame depending on the sampling scheme. A crystal or ceramic resonator with ±0.5% initial tolerance plus temperature drift is usually acceptable; an internal RC oscillator with several percent error can be marginal at 115200. Use a crystal/resonator or calibrate the internal oscillator, and verify the baud error at temperature. The protocol's clock tolerance and the receiver's resynchronization on start bits matter; start bits reset the phase each character, so the relevant accumulation is over one character, not the whole frame. Still, a 3% error on an 11-bit character is about 0.33 bit at the last stop bit, leaving little margin with noise and cable distortion.

### 2.6 Bias resistor dissipation and driver loading

With 5 V bias and 390 Ω resistors, the bias network draws $5/(390+390)=6.41$ mA when the bus is undriven (ignoring receiver current) and dissipates $P=5^2/(780)=32.1$ mW total, about 16 mW per resistor. With 680 Ω, the current is 3.68 mA and total power 18.4 mW. When a driver drives the bus, the bias resistors carry additional current depending on the driver polarity; the driver's output stage must source/sink the termination current plus the bias current. A 680 Ω bias that gives marginal idle voltage may reduce driver load, but the receiver margin is more important; use a fail-safe transceiver with adequate threshold and verify the driver's differential output under the full load. Do not use 120 Ω bias resistors unless the driver can handle the current and power; the idle voltage would be higher but so would the power and driver load.

### 2.7 Ground-offset example

Suppose two nodes have a 5 V ground difference and the transceiver common-mode range is −7 V to +12 V. The transceiver still has 2 V to the upper limit and 12 V to the lower limit, so a 5 V offset is within range but reduces noise margin. If the ground difference is 15 V, the common-mode input is outside the range; the receiver may misread or be damaged. If the difference is caused by motor current through a shared ground, use a separate signal reference, a heavy bond, or isolation. Measure the ground difference with a differential probe while the motor/load switches; a DC meter may miss the transient.

---

## 3. Worked numerical example

**Example 30.1 — a 3.3 V Modbus RTU slave at 115200 baud on a 100 m twisted-pair cable with two terminations.** The transceiver is a 3.3 V fail-safe-capable part; the bus bias network is at the master; the slave has a 120 Ω termination at its connector; the master has 120 Ω at the far end. The slave MCU runs from a crystal.

1. **Termination:** two 120 Ω terminators give 60 Ω differential; a 2 V differential driver supplies 33.3 mA and 66.7 mW total. Each resistor sees 1 V and 8.3 mW; use at least 0.125 W or 0.25 W resistors with margin. One terminator at each physical end, not at every node.
2. **Bias:** for 5 V bias and 390 Ω, one termination gives 0.6609 V, two terminations give 0.3555 V, both above the 200 mV receiver threshold. With 680 Ω, two terminations give only 0.2103 V, which is too close to the threshold for production. For a 3.3 V bias, 390 Ω gives about 0.2346 V with two terminations; check the actual receiver threshold and tolerances, and consider a lower bias resistor or a fail-safe transceiver. At 3.3 V, 680 Ω gives only 0.139 V, so do not copy a 5 V 680 Ω bias blindly.
3. **Cable length:** 115200 baud × 100 m = $1.152\times10^7$, slightly above the $10^7$ rule of thumb. A 100 m cable at 115200 is possible with good cable and slew-limited transceivers, but it is at the edge; verify the eye and error rate, reduce baud to 57600 or 38400 for margin, or use a better cable/repeater. At 38400 baud, 100 m gives $3.84\times10^6$, comfortable.
4. **Modbus timing:** 11-bit character at 115200 is 95.5 µs; 3.5 characters is 334 µs. The slave must detect the gap, parse the frame, compute CRC, access registers, and begin its response only after the gap. The master must keep DE asserted through its last stop bit and release within the protocol's turnaround budget. If using a fixed 1.75 ms gap for baud >19200, check the master/slave implementation.
5. **DE timing:** the last data bit ends at 88.12 µs and the stop bit runs to about 96.8 µs. Releasing DE at 82 µs truncates the frame; the early bench leaves the line at 0.24 V instead of 1.98 V at 88.2 µs. Wait for UART TC (shift register empty and last stop bit sent), plus driver disable time, before releasing DE. Leave margin for the transceiver's enable/disable delay and the cable delay.
6. **Ground offset/isolation:** if the master and slave are in different cabinets with a measured 15 V peak ground difference, the transceiver common-mode range is exceeded. Use an isolated transceiver/isolator with a proper barrier, or bond/route a signal reference; do not rely on the cable shield as the only return. Check the isolation barrier's creepage, CMTI, and EMC layout per Lesson 21.
7. **Protection:** add TVS diodes and a common-mode choke at the connector, check the TVS capacitance and the choke's differential impedance at 115200, and ensure the shield/chassis bond is short. The transceiver's ±15 kV IEC ESD rating is not a substitute for industrial surge testing.
8. **Firmware:** validate address, function, length, CRC, and register bounds before acting; count framing/parity/CRC/timeouts; use bounded retries with backoff; do not auto-reset the transceiver on every error. Log the first bad bytes and bus state for debugging.

---

## 4. Circuit

### 4.1 Fail-safe bias: one versus two terminations

**Netlist (`../embedded_sim/lesson30_rs485_bias.cir`):**

```ngspice
* Lesson 30: RS-485 fail-safe bias, one versus two terminations
* Receiver differential load 12 k ohm; bias 680 or 390 ohm
Vcc vcc 0 DC 5
Rb1 vcc a1 680
Rb2 b1 0 680
Rt1 a1 b1 120
Rrx1 a1 b1 12k
Rb3 vcc a2 680
Rb4 b2 0 680
Rt2 a2 b2 60
Rrx2 a2 b2 12k
Rb5 vcc a3 390
Rb6 b3 0 390
Rt3 a3 b3 120
Rrx3 a3 b3 12k
Rb7 vcc a4 390
Rb8 b4 0 390
Rt4 a4 b4 60
Rrx4 a4 b4 12k
.control
op
setplot op1
wrdata lesson30_rs485_bias.txt v(a1) v(b1) v(a2) v(b2) v(a3) v(b3) v(a4) v(b4)
.endc
.end
```

![Schematic — Lesson 30: RS-485 fail-safe bias, one versus two terminations](../figures/lesson-30-rs-485-fail-safe-bias-one-versus-two-terminations.png)

![Waveform — Lesson 30: RS-485 fail-safe bias, one versus two terminations](../graphs/lesson30_rs485_bias.png)

The four networks are independent DC operating-point circuits. `Rt2` and `Rt4` are 60 Ω to model two 120 Ω terminators in parallel; `Rrx` is the 12 kΩ receiver load. The operating-point `wrdata` file has one scale value (5 V, the operating-point temperature/source scale in this deck) before each vector, producing 16 numbers; reshape it as pairs or read every second value. The differential values are $V_A-V_B$: 0.4017 V and 0.2103 V for 680 Ω, 0.6609 V and 0.3555 V for 390 Ω. The common-mode voltage is 2.5 V in every case.

### 4.2 DE release timing: proper versus early disable

**Netlist (`../embedded_sim/lesson30_rs485_de.cir`):**

```ngspice
* Lesson 30: RS-485 DE release timing, proper versus early driver disable
* 115200 baud, 0x55 (LSB first) with one start bit and one stop bit
Vtx tx 0 PWL(18.6786u 0 18.6826u 1 27.3591u 1 27.3631u 0 36.0397u 0 36.0437u 1 44.7202u 1 44.7242u 0 53.4008u 0 53.4048u 1 62.0813u 1 62.0853u 0 70.7619u 0 70.7659u 1 79.4424u 1 79.4464u 0 88.1230u 0 88.1270u 1 110u 1)
Vdeg deg 0 PWL(0 0 0.5u 0 0.6u 3.3 100u 3.3 100.1u 0 110u 0)
Vdeb deb 0 PWL(0 0 0.5u 0 0.6u 3.3 82u 3.3 82.1u 0 110u 0)
* Differential driver: 3.3 V enabled swing, 0.4 V fail-safe mark when disabled
Bdg drvg 0 V = 3.3*u(v(tx)-0.5)*u(v(deg)-1.5) + 0.4*(1-u(v(deg)-1.5))
Bdb drvb 0 V = 3.3*u(v(tx)-0.5)*u(v(deb)-1.5) + 0.4*(1-u(v(deb)-1.5))
Rsg drvg lineg 40
Rlg lineg 0 60
Clg lineg 0 1n
Rsb drvb lineb 40
Rlb lineb 0 60
Clb lineb 0 1n
.control
tran 20n 110u
setplot tran1
wrdata lesson30_rs485_de.txt v(lineg) v(lineb) v(deg) v(deb)
.endc
.end
```

![Schematic — Lesson 30: RS-485 DE release timing, proper versus early drive](../figures/lesson-30-rs-485-de-release-timing-proper-versus-early-drive.png)

![Waveform — Lesson 30: RS-485 DE release timing, proper versus early drive](../graphs/lesson30_rs485_de.png)

`Vtx` sends the 0x55 pattern at 115200 baud (bit time 8.681 µs), with the last data bit low from 79.45 to 88.12 µs and the stop/idle high from 88.13 µs. The two behavioral drivers are single-ended teaching models of a differential output: when enabled, the source is 3.3 V when TX is high and 0 V when TX is low; when disabled, it presents a 0.4 V fail-safe mark. The 40 Ω series and 60 Ω load divide by 0.6, giving 1.98 V high and 0.24 V disabled at the line node. `Vdeg` stays enabled through 100 µs; `Vdeb` disables at 82 µs, in the middle of the last low bit. The data file has four vectors, so `lineg`, `lineb`, `deg`, and `deb` are columns 1, 3, 5, and 7.

The real bus is differential: A and B switch in opposite directions around a common-mode voltage, and the receiver senses $V_A-V_B$. The teaching model uses one line to ground to make the DE timing visible. In a real design, verify the differential output with a differential probe and check the transmitter's actual enable/disable times and the receiver's fail-safe behavior.

### 4.3 RS-485 node topology and layout

```text
  MCU/UART                         transceiver + protection                cable
  ┌─────────┐  TX/DI ────────────►┌──────────────────────┐
  │ 3.3 V   │  RX/RO ◄────────────│ TX/RX/DE             │  A ──┬── 120 Ω at far end
  │ UART    │  DE/RE ────────────►│ 3.3 V or 5 V         │      │    (master)
  │ GPIO    │  fault/ESD          │ Vcc decoupled        │  B ──┴── twisted pair
  └─────────┘                     │ TVS + CM choke      │
                                  │ bias network (one)  │
                                  └──────────┬──────────┘
                                             │
                                      connector shield/chassis
                                      (bond per EMC plan)
```

- **Termination:** 120 Ω at each physical cable end, at the connector. The bench's 60 Ω resistor models two 120 Ω terminators in parallel.
- **Bias:** populate the bias network at one node only; check the worst-case termination count and receiver load. For 3.3 V systems, recompute the resistors or use a fail-safe transceiver; do not copy the 5 V 680 Ω values blindly.
- **Protection:** TVS at the connector, low capacitance for the baud; common-mode choke if required; series resistors/level translation on the logic side; shield/chassis bond. Check TVS standoff voltage versus the common-mode range and supply.
- **Isolation:** use an isolated transceiver/isolator when ground differences can exceed the common-mode range; maintain barrier creepage/clearance and do not route the shield or signal ground across it.
- **Layout:** keep A/B tight, short stub to the connector, controlled differential spacing if needed, and away from motor phase/switch-node and power-input copper. Place the transceiver's decoupling close to its pins. Do not run the RS-485 pair under the MCU crystal or across a split in the reference plane.
- **Test points:** A, B, DE, RO, TX, bias node, and shield/chassis. Use a differential probe for A/B and an isolated probe for any floating node.

### 4.4 Bring-up checklist

1. Power off: verify the transceiver part/suffix, supply voltage, logic levels, 120 Ω termination at both ends, bias resistor placement and values, TVS polarity, and isolation barrier if fitted.
2. With power on and all drivers disabled, measure $V_{AB}$ at the far end with the actual terminators and receiver load; verify adequate margin above the receiver threshold (measure at both ends/temperature extremes if possible).
3. Measure the termination resistance across A-B with power off; two 120 Ω terminators should read about 60 Ω. An infinite/open or 120 Ω reading indicates missing termination; a much lower value indicates extra terminators.
4. With the transmitter enabled, measure the differential output, rise/fall time, and eye at the far end at the target baud and cable length. Confirm the driver is not loaded excessively by the bias network.
5. Scope DE, TX, and the differential bus on one screen at the last byte; verify DE stays asserted through the last stop bit and releases after the transmission-complete time. Inspect the line for the early-disable failure.
6. Run a known register read/write and a broadcast at each baud; check CRC, timeouts, error counters, and turnaround against the protocol's inter-frame gap. Test the longest cable and the maximum node count/termination.
7. Inject a ground offset between two nodes and increase it until failure; verify the common-mode range and decide whether isolation is required. Measure during motor/load switching, not only at DC.
8. Test ESD/surge/EFT per the product plan; verify the TVS and choke, the connector shield bond, and no latch-up or reset of the MCU. Check the protection capacitance at the highest baud.
9. Disconnect/open the bus, short A-B, short A/B to ground separately, and leave the bus floating; verify fail-safe behavior and fault recovery. A shorted bus should not damage the transceiver or lock up firmware.
10. Run a long soak with noise and log framing/parity/CRC/timeouts and retries; verify no unbounded retry storm, no buffer overflow, and correct recovery after a bus fault.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson30_rs485_bias.cir
ngspice -b lesson30_rs485_de.cir
```

Analyze the bias operating point and DE timing:

```python
import numpy as np

d = np.loadtxt("lesson30_rs485_bias.txt").reshape(-1, 2)
# file has repeated operating-point scale columns; pair columns are (scale, value)
v = d[:, 1]
print("v =", v)
print("680 one-term  VAB", v[0] - v[1])
print("680 two-term  VAB", v[2] - v[3])
print("390 one-term  VAB", v[4] - v[5])
print("390 two-term  VAB", v[6] - v[7])

d = np.loadtxt("lesson30_rs485_de.txt")
t, lineg, lineb, deg, deb = d[:, 0], d[:, 1], d[:, 3], d[:, 5], d[:, 7]
for tc in (50e-6, 80e-6, 82e-6, 83e-6, 88.2e-6, 90e-6, 100e-6):
    k = np.argmin(abs(t - tc))
    print(f"{tc*1e6:6.1f} us good={lineg[k]:.4f} early={lineb[k]:.4f} deg={deg[k]:.2f} deb={deb[k]:.2f}")
print("bit time us", 1e6 / 115200)
```

Compute the design numbers:

```python
import math
Vb = 5.0
Rrx = 12e3
for Rb in (680, 390):
    for Rterm in (120, 60):
        Rl = Rterm * Rrx / (Rterm + Rrx)
        Vab = Vb * Rl / (2 * Rb + Rl)
        print(Rb, Rterm, "Rl", Rl, "VAB", Vab)
print("5V 680 two-term 3.3V check", 3.3 * 59.7015 / (2 * 680 + 59.7015))
print("3.3V 390 two-term", 3.3 * 59.7015 / (2 * 390 + 59.7015))
print("termination power each at 2V diff", 1**2 / 120)
print("modbus char ms 9600", 11 / 9600 * 1e3, "3.5 gap ms", 3.5 * 11 / 9600 * 1e3)
print("modbus char us 115200", 11 / 115200 * 1e6, "3.5 gap us", 3.5 * 11 / 115200 * 1e6)
print("cable max m 115200", 1e7 / 115200)
```

The bias file is an operating-point `wrdata` result with repeated scale columns, not a transient: inspect it before reshaping. The DE file has four vectors and therefore repeated time columns; the line signals are columns 1 and 3, and the DE controls are columns 5 and 7.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| 680 Ω bias, one termination, 12 kΩ receiver | 0.4017 V | 0.4017 V (2.70086−2.29914) | <0.01% | DC divider |
| 680 Ω bias, two terminations | 0.2103 V | 0.2103 V (2.60513−2.39487) | <0.01% | 60 Ω terminator model |
| 390 Ω bias, one termination | 0.6609 V | 0.6609 V (2.83047−2.16953) | <0.01% | DC divider |
| 390 Ω bias, two terminations | 0.3555 V | 0.3555 V (2.67775−2.32225) | <0.01% | DC divider |
| Common-mode voltage, all cases | 2.500 V | 2.500 V | 0% | Symmetric bias |
| Two-termination margin over 200 mV, 680 Ω | 10.3 mV | 10.3 mV | — | Too small for production |
| Two-termination margin over 200 mV, 390 Ω | 155.5 mV | 155.5 mV | — | Better margin |
| Termination power, each 120 Ω at 1 V | 8.33 mW | — | — | $V^2/R$ |
| Termination power total, two ends at 2 V diff | 16.7 mW | — | — | $V I$ |
| Bit time at 115200 baud | 8.681 µs | — | — | $1/\text{baud}$ |
| 11-bit character at 115200 | 95.49 µs | — | — | $11/\text{baud}$ |
| Modbus 3.5-char gap at 115200 | 334.2 µs | — | — | $3.5 T_{char}$ |
| Modbus 3.5-char gap at 9600 | 4.01 ms | — | — | $3.5\times11/9600$ |
| Good DE, line at 88.2 µs | 1.98 V steady high | 1.926 V | ~2.7% | Rising edge/RC load |
| Early DE, line at 88.2 µs | 0.24 V disabled mark | 0.24 V | 0% | DE released at 82 µs |
| Early DE release time relative to stop bit | ~6.1 µs before stop-bit start | Release at 82 µs; stop at 88.13 µs | — | Last data bit truncated |
| Cable length rule at 115200 baud | ≤86.8 m | — | — | $10^7/\text{baud}$ |

The bias bench confirms the DC divider; it is not a transient bus simulation, so it does not model driver output impedance, cable reflections, or receiver threshold spread. The DE bench confirms the last-bit truncation mechanism in a simplified single-ended model; it does not model a real differential transceiver's enable time, fail-safe receiver threshold, or cable. Use both benches to understand the numbers, then verify the actual transceiver and cable with a differential probe and an eye/protocol test.

---

## 7. Numericals to solve

1. **Bias at 3.3 V.** A 3.3 V node uses 560 Ω bias resistors, one 120 Ω termination, and a 12 kΩ receiver. What is $V_{AB}$? What if there are two 120 Ω terminations? Does it meet a 200 mV receiver threshold?
2. **Bias with 1/8-unit-load receiver.** Repeat the 5 V, 390 Ω, two-termination calculation with a 96 kΩ receiver instead of 12 kΩ. How much does the receiver load matter?
3. **Termination power.** A driver produces a 2.5 V differential signal into two 120 Ω terminations. What is the differential current and the power in each resistor? What if the cable is terminated at all four nodes?
4. **Cable length.** What is the maximum length by the $L\times\text{baud}\le10^7$ rule at 19200, 57600, 115200, and 500 kbps? Which baud would you choose for a 200 m industrial cable and why?
5. **Modbus timing.** At 57600 baud with 11 bits/character, what is the character time and the 3.5-character gap? At 115200 with a fixed 1.75 ms gap, how many character times is that?
6. **DE timing.** A UART has a transmission-complete interrupt 1.5 µs after the last stop bit begins, and the transceiver disables in 100 ns. If the stop bit is 8.68 µs at 115200 baud, how early would releasing DE at the interrupt truncate the stop bit?
7. **UART baud error.** A 10-bit character (start + 8 data + stop) is sampled near the bit center with 16× oversampling. If the receiver clock is 2% slower than the transmitter, how far has the sampling point drifted by the stop bit? Is it still inside the bit?
8. **TVS capacitance.** A TVS diode adds 500 pF across A-B. With a 120 Ω cable and a 1 µs bit transition, estimate the added RC time constant and discuss whether it affects 115200 baud. What if the TVS is 5 nF?
9. **Ground offset.** Two nodes have a 20 V peak ground difference. The transceiver common-mode range is −7 V to +12 V. What happens? What are two hardware fixes?
10. **Firmware retry.** A slave receives CRC errors on 30% of frames and the firmware immediately retries every 100 µs. What could go wrong on the bus, and what retry/backoff policy would you implement?

**Selected checks:**

- (1) $R_L=118.81\,\Omega$: $V_{AB}=3.3\times118.81/(1120+118.81)=0.3164$ V; with two terminations, $R_L=59.70\,\Omega$: $3.3\times59.70/(1120+59.70)=0.1670$ V, below 200 mV; 560 Ω is too weak for two terminations at 3.3 V.
- (2) $R_L=60\parallel96{,}000=59.96\,\Omega$ vs 59.70 Ω; $V_{AB}=5\times59.96/(780+59.96)=0.3570$ V, only ~1.5 mV higher than the 12 kΩ case; the termination dominates, but a heavy receiver load can matter if many nodes/terminations are present.
- (3) $I=2.5/60=41.7$ mA; each resistor sees 1.25 V, $P=1.25^2/120=13.0$ mW each (26.0 mW total). At four terminations, the parallel load is 30 Ω, current doubles to 83.3 mA and the driver may not maintain 2.5 V; this is why extra terminators are wrong.
- (4) 521 m, 174 m, 86.8 m, 20 m. For 200 m, 19200 baud (200×19200=3.84×10^6) has good margin; 57600 (1.152×10^7) exceeds the rule; verify with the real cable/transceiver.
- (5) $T_{char}=11/57600=191\,\mu$s; gap=668 µs. At 115200 a 1.75 ms fixed gap is $1.75\text{ ms}/95.49\,\mu\text{s}=18.3$ character times; well above 3.5, so it reduces bus efficiency but is safe for frame separation if the protocol requires it.
- (6) The interrupt occurs 1.5 µs into an 8.68 µs stop bit; releasing DE then leaves about 7.18 µs of the stop bit untransmitted (unless the UART shift register and transceiver hold the line). Wait for true transmission complete (end of stop bit) and add driver disable margin; do not use a TX-empty or early TC event.
- (7) Over 10 bits, 2% drift is 0.2 bit; the stop-bit sample is near the center, so the drift is about 0.2 bit from ideal, still inside the bit, but margin is reduced with noise/parity/clock error; keep total clock error well below ~2% for 10–11 bit frames and verify start-bit resynchronization.
- (8) With a 120 Ω cable, 500 pF adds $\tau\approx R_{eq}C$, roughly 60 Ω × 500 pF = 30 ns, small compared with 8.68 µs bit time at 115200 but significant at high speed; 5 nF gives ~300 ns, which rounds the edge and can distort the eye. Use low-capacitance TVS for high baud and check the eye.
- (9) The common-mode voltage can exceed the +12 V limit or go below −7 V depending on polarity; the receiver may misread or be damaged. Fixes: isolate the link with an isolated transceiver/repeater, or provide a dedicated signal reference/heavy equipotential bond and remove the ground current from the signal path; also check shield/chassis grounding.
- (10) Retrying every 100 µs is shorter than the char/gap time and can collide with the master/other nodes, create a retry storm, fill buffers, and increase errors. Use the protocol timeout/turnaround, exponential or bounded backoff, retry limits, error counters, and log the cause; do not retry while the bus is busy or before the 3.5-character gap.

---

## Errata and traps

- **One termination is not enough.** Terminate at both physical ends with 120 Ω (60 Ω differential). A missing terminator raises the amplitude at DC and creates reflections that corrupt the far-end eye. Do not terminate every node in a star; that overloads the driver and reduces the amplitude.
- **A 680 Ω bias is not safe with two terminations at 5 V.** It gives 0.2103 V, only 10 mV above a 200 mV threshold, and fails with tolerances and noise. Use 390 Ω or calculate from the actual receiver load/threshold; at 3.3 V even 390 Ω gives only ~0.235 V with two terminations, so verify or use a fail-safe transceiver.
- **Bias at one node only.** Two bias networks in parallel shift the idle differential voltage and load the drivers. The bias network is a bus-level DC design, not a per-node default.
- **The bench's 12 kΩ receiver is one unit load.** A 1/8-unit-load transceiver is ~96 kΩ, which slightly raises the idle voltage, but terminations dominate; do not assume the receiver load is negligible if many nodes are attached.
- **The bench's "one termination" and "two terminations" are 120 Ω and 60 Ω.** The 60 Ω resistor models two 120 Ω terminators in parallel, not a 60 Ω cable. In a real bus, the two terminators are at opposite ends of the cable.
- **Releasing DE on TX-empty truncates the last byte.** Wait for transmission complete (last stop bit sent) and the driver disable time. The bench shows a disabled line at 0.24 V instead of the active 1.98 V high at 88.2 µs when DE drops at 82 µs.
- **The DE bench is a single-ended teaching model.** A real RS-485 bus is differential, with common-mode range, differential driver timing, fail-safe receiver thresholds, and cable delay. Check the actual differential waveform with a differential probe; do not infer the real receiver behavior from one line-to-ground waveform.
- **A fixed 1.75 ms Modbus gap is not universal.** It is common at high baud in some Modbus RTU implementations, while other devices use 3.5 character times; at 9600 baud 3.5 characters is 4.01 ms. Match the protocol and the actual master/slave devices; verify with a protocol analyzer.
- **Baud rate is not enough; framing and parity must match.** 8-N-1, 8-E-1, and 8-N-2 are not interchangeable. A mismatch produces framing or CRC errors that look like "noise."
- **The TVS capacitance can distort the eye.** A low-capacitance TVS is required at high baud; a large protection array can round edges. Check the eye at the connector and at the far end with the protection installed.
- **ESD rating is not industrial surge immunity.** ±15 kV IEC ESD is a component-level ESD rating, not a complete surge/EFT design. Use coordinated TVS, common-mode choke, grounding/shielding, and isolation per the environment; do not rely on the transceiver alone.
- **Do not use the cable shield as the signal ground.** The shield is for EMC and chassis bonding; ground offset current on the shield can corrupt communication and create safety/EMC problems. Provide a dedicated reference or isolation.
- **Ground offset is common-mode, not a UART setting.** If nodes are on different power systems or near motor drives, measure the ground difference during switching and use an isolated transceiver/repeater when it can approach or exceed the common-mode range.
- **A floating bus is not idle.** Without bias/fail-safe, RX can oscillate and the UART can see false start bits. Verify the idle differential at the far end with all drivers off and the actual terminations installed.
- **The bias bench is DC only; the DE bench is idealized.** Neither models the real transceiver's output stage, threshold, cable, or protection. Use the numbers for design direction, then measure the built board with a differential probe and run the actual Modbus traffic.
- **The bias file has repeated operating-point scale columns.** It is not a transient file with one time column; read it as pairs or inspect the raw text before writing analysis code.
- **The DE waveform starts low before the first shown data transition.** The bench is a PWL teaching pattern, not a complete UART frame from idle; do not interpret the initial low interval as a real start bit without checking the PWL and the test intent. The lesson's point is the last-bit/stop-bit timing, which is correctly shown at 79–110 µs.
- **Do not short the RS-485 bus to test protection on a production board without current limiting.** Use a proper test fixture and protect the bench supply; an RS-485 driver can be destroyed by sustained contention or miswiring.

---

**Next:** Lesson 31 takes the same differential-bus discipline to CAN and CAN FD: 120 Ω termination at both ends, bit timing and sample point, stubs, common-mode chokes, transceiver VIO, bus-off recovery, and the 5-section transmission-line bench that shows why one missing terminator raises the amplitude and rings.
