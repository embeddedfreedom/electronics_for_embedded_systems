# Embedded Lesson 32 — USB, Ethernet, and Connectors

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


**Reference:** USB 2.0 specification (full-speed 12 Mbps, high-speed 480 Mbps, low-speed 1.5 Mbps; 90 Ω differential data pair; VBUS and connector requirements); USB Type-C specification (CC termination, Rp/Rd, VBUS current advertisement); USB PHY and ESD protection datasheets; IEEE 802.3 Ethernet physical layer (100BASE-TX/1000BASE-T, 100 Ω differential MDI pair); Ethernet magnetics and common-mode choke datasheets; Bob Smith termination application notes (75 Ω per pair to chassis through a high-voltage capacitor); ESD/TVS datasheets (capacitance, standoff, clamping, IEC 61000-4-2); connector datasheets (mating cycles, current, contact resistance, impedance, shielding); Lesson 4 on transmission lines; Lesson 9 on differential pairs; Lesson 10 on ESD and TVS layout; Lesson 19 on digital interface protection; Lesson 21 on isolation.

**Why this lesson:** USB and Ethernet are high-speed differential ports with a connector at the boundary of the board. The schematic can look perfect and still fail because a 10 pF ESD diode loads the USB high-speed edge, because the Ethernet common-mode choke resonates with the Bob Smith capacitor, because the magnetics barrier is shorted by a ground pour, or because the ESD return loop is 20 mm long. A connector is not a passive mechanical part; it is an impedance discontinuity, an ESD entry point, a shield bond, and a strain-relief point. This lesson derives the USB RC edge budget, exposes the Ethernet common-mode resonance that a naive choke-plus-capacitor design creates, and builds the connector/shield/protection discipline around both ports.

---

## 1. Concept

### 1.1 Two ports, one boundary discipline

USB and Ethernet differ in protocol, speed, and isolation, but at the PCB boundary they share the same problems:

```text
  MCU / PHY                         protection + connector                  cable
  ┌──────────┐  differential pair  ┌──────────────────────────┐
  │ USB PHY  │◄───────────────────►│ series damping          │
  │ or MAC   │  VBUS/CC/control    │ low-cap ESD at connector │── USB-C / micro-B
  │ Ethernet │                     │ short chassis return      │
  │ MAC/PHY  │                     │ shield / strain relief    │
  └──────────┘                     └──────────────────────────┘
                                            │
  Ethernet adds: magnetics (isolation), common-mode choke, Bob Smith termination,
                 chassis-side ESD, MDI differential pairs, link magnetics rating.
```

The physical-layer contract is:

- **Impedance:** USB 2.0 data is a 90 Ω differential pair; Ethernet MDI is a 100 Ω differential pair. The connector, ESD pads, magnetics, and package break the impedance if placed badly.
- **Edge budget:** high-speed edges are sub-nanosecond. Series resistance and ESD capacitance form an RC low-pass that can eat the eye. USB full-speed is more forgiving, but the same capacitor and connector can still create reflections and EMC problems.
- **Isolation:** Ethernet magnetics provide galvanic isolation between the cable and the PHY. The isolation barrier is real: do not pour PHY ground across it, do not tie the cable-side center-tap/shield network directly to PHY ground, and keep creepage/clearance. USB is not isolated unless you add an isolator; its shield and ground are part of the cable reference.
- **ESD/surge:** the connector is the entry point for cable ESD, hot-plug transients, and (for Ethernet) surge/EFT. The protection device must be at the connector, with a short return to chassis/ground; a long trace adds inductance and defeats it.
- **Shield and chassis:** the connector shell/shield bonds to chassis with a short, wide connection or a 360° clamp. A long pigtail is an inductor (Lesson 33). The shield/chassis connection is not the same as the signal ground.
- **Mechanical:** connector strain relief, latch/screw lock, mating cycles, contact resistance, keying, and creepage/clearance. A connector that is mechanically stressed transfers that stress to the solder joints and PCB pads.

### 1.2 USB 2.0 edge budget and ESD capacitance

The lesson bench models a USB-style data line driven by a 3.3 V source with a 100 ps edge, a 22 Ω series resistor, a 5 pF receiver capacitance, and an ESD diode capacitance of either 0.5 pF (low-capacitance ESD) or 10 pF (ordinary diode/array):

```text
  3.3 V source ── 22 Ω ──┬── 5 pF receiver
     (100 ps edge)        │
                          └── C_ESD = 0.5 pF or 10 pF
```

The total capacitance is $C_{load}=C_{receiver}+C_{ESD}$: 5.5 pF for the good case, 15 pF for the bad case. The 22 Ω resistor and the load form a first-order RC low-pass with

$$\tau=R C_{load},\qquad t_{10-90}\approx 2.197\tau.$$

The numbers:

- 0.5 pF ESD: $C=5.5$ pF, $\tau=22\times5.5\,\text{p}=121$ ps, $2.197\tau=265.8$ ps. The bench gives 276.4 ps 10–90% because the source edge is also finite (100 ps).
- 10 pF ESD: $C=15$ pF, $\tau=22\times15\,\text{p}=330$ ps, $2.197\tau=725.0$ ps. The bench gives 726.4 ps.

The 10 pF ESD diode slows the edge by a factor of about 2.6 and cuts the −3 dB bandwidth from about 1.3 GHz to 480 MHz. At USB high-speed (480 Mbps), one bit is only 2.083 ns; a 726 ps 10–90% edge is about 35% of a bit and is no longer a clean high-speed edge. Even if the link enumerates at full-speed, the eye margin and EMC spectrum are compromised. At full-speed (12 Mbps, 83.3 ns bit), both edges are short relative to a bit, so the RC alone is not catastrophic; but the ESD capacitance still loads the pair, reflects the edge, and can degrade the eye at the connector. Do not choose an ESD diode by standoff voltage alone: check its capacitance at the actual bias and its clamp voltage/current under the IEC ESD waveform.

**Series resistance.** The bench's 22 Ω is a source-damping/series element; its correct value is PHY- and layout-specific. Some USB PHYs use external series resistors for full-speed source termination; high-speed designs often integrate termination or use small series elements for ESD/EMI, and the PHY datasheet/layout guide is the authority. Adding a large series resistor slows the edge further and can break impedance matching; removing it can let the driver ring into the cable/connector. Do not copy 22 Ω from a full-speed reference design into a high-speed layout without checking the PHY requirements.

**ESD protection selection.** A USB connector-exposed data line needs low-capacitance ESD protection (often 0.2–0.5 pF class for high-speed USB), placed at the connector with a short return to the connector ground/chassis. The diode's standoff must exceed the signal swing and any VBUS fault; its clamp must protect the PHY; its capacitance must keep the eye open. The PHY may already include some ESD, so coordinate the external TEC/TVS with the PHY's absolute maximum ratings and the product's ESD/surge requirements.

**VBUS and USB-C.** USB VBUS needs a fuse/PTC or current-limited switch, TVS, and bulk capacitance. USB-C adds a configuration channel: a sink exposes $R_d$ (typically 5.1 kΩ) from each CC pin to ground; a source advertises current with $R_p$ pulls on CC. Do not leave CC floating or short it to ground; a USB-C port that lacks CC termination may not receive VBUS or may negotiate the wrong current. Check the connector's CC/SBU pins, shield, and creepage; USB 2.0 data on a USB-C connector uses the D+/D− pair (and orientation handling if using both sides). Do not assume a USB-C connector means USB 3.x or Power Delivery; the circuit must match the actual PHY and power role.

**USB connector layout.** Route D+/D− as a 90 Ω differential pair, tightly coupled, with the connector and ESD array close to the PHY and no long stubs. Keep the pair away from VBUS switching, crystals, and motor noise. Put the ESD return directly to the connector ground with a short, wide path; do not route ESD current across the PHY or through a long ground trace. The connector shell/shield bonds to chassis with a short connection or 360° clamp; the shield is not a substitute for a solid signal ground reference.

### 1.3 Ethernet: magnetics, common-mode choke, and Bob Smith

A twisted-pair Ethernet port has differential MDI pairs (100 Ω class), isolation magnetics, and a cable-side termination network:

```text
  PHY ── differential pair ── magnetics ── common-mode choke ── RJ45
          (100 Ω MDI)           │ 1:1, isolation              │
                                 │ center-tap decoupling       │ Bob Smith:
                                 │                             │ 75 Ω from each
                                 │                             │ pair center tap
                                 │                             │ to chassis via
                                 │                             │ 1 nF high-voltage cap
```

- **Magnetics:** isolation transformers (often integrated with common-mode chokes in an RJ45 magjack) provide galvanic isolation and impedance coupling. Check the turns ratio, isolation voltage, common-mode rejection, current rating (especially for PoE), and PHY-side center-tap requirements. Do not short the cable side to the PHY side; the barrier must be kept clear of copper.
- **Common-mode choke:** a common-mode choke at the cable side suppresses common-mode emissions/ingress. It has high common-mode inductance and low differential leakage inductance. Its differential leakage, winding capacitance, and current rating matter at 100/1000 Mbps.
- **Bob Smith termination:** each pair's center tap is terminated to chassis through a resistor (typically 75 Ω per pair in many Ethernet reference designs) and a high-voltage capacitor (commonly 1 nF, rated for the applicable isolation/transient requirement). The resistors terminate common-mode energy; the capacitor provides a chassis return while blocking DC/low-frequency withstand. The exact network depends on the PHY, magnetics, pair count, and reference design. In the lesson bench, the cable-side common-mode path is modeled as a 25 Ω source, a 100 µH common-mode choke, a 37.5 Ω resistor (representing two 75 Ω terminations in parallel for the two-pair common-mode equivalent), and a 1 nF capacitor to chassis; the output is across the capacitor.
- **Cable-side ESD:** place low-capacitance ESD/TVS at the connector, returning to chassis/connector shield/ground as the reference design requires. The magnetics provide isolation, but common-mode transients can still couple across the transformer capacitance; coordinate the ESD/TVS, Bob Smith cap, and magnetics barrier. Do not route a cable-side ESD current through the PHY side or across the barrier.

### 1.4 The Bob Smith resonance trap

The bench's common-mode model is a series RLC:

```text
  V_cm (1 V AC) ── 25 Ω ── 100 µH ── 37.5 Ω ──┬── 1 nF ── chassis
                                                    │
                                                   Vout across C
```

The total series resistance is $R_s+R_f=25+37.5=62.5\,\Omega$, the inductance is 100 µH, and the capacitance is 1 nF. The output across the capacitor is

$$H_{full}(j\omega)=\frac{Z_C}{R_s+R_f+j\omega L+Z_C},\qquad Z_C=\frac{1}{j\omega C}.$$

At the series resonance

$$f_0=\frac{1}{2\pi\sqrt{LC}}=\frac{1}{2\pi\sqrt{100\,\mu\text{H}\cdot1\,\text{nF}}}=503.3\ \text{kHz},$$

the inductive and capacitive reactances cancel ($\omega_0L=1/(\omega_0C)=316.2\,\Omega$), leaving only the series resistance. The transfer is

$$H(j\omega_0)=\frac{X_C}{R}=\frac{316.2}{62.5}=5.06,$$

or $20\log_{10}(5.06)=14.08$ dB. The bench's AC sweep (20 points/decade, nearest grid point 501.2 kHz) gives a peak of 5.076 at 501.2 kHz, +14.11 dB. This is a **common-mode resonance**, not attenuation: the choke and Bob Smith capacitor form a high-Q LC circuit, and at about 500 kHz the common-mode voltage across the capacitor is about five times the source. A real Ethernet common-mode choke and Bob Smith network has loss, winding capacitance, and a different source/load impedance, but the mechanism is real: adding a large common-mode choke to a capacitor can create a resonance in the conducted-emission band unless the network is damped/characterized.

The plain comparison removes the choke and keeps the same 25 Ω source, 37.5 Ω resistor, and 1 nF capacitor:

$$H_{plain}(j\omega)=\frac{Z_C}{R_s+R_f+Z_C}.$$

This is a first-order low-pass with the same total R and C: at 100 kHz it is about 0.9992 (−0.007 dB), at 1 MHz 0.9308 (−0.62 dB), at 10 MHz 0.2468 (−12.15 dB), and at 100 MHz 0.0255 (−31.88 dB). It has no resonance; above the RC corner (about 2.55 MHz for 62.5 Ω × 1 nF) it falls at 20 dB/decade. The choke adds a second pole/zero pair: it gives much more attenuation above resonance (−51.9 dB at 10 MHz and −91.9 dB at 100 MHz in the bench) but creates the +14 dB peak near 500 kHz. The design question is not "choke good, no choke bad"; it is whether the common-mode impedance is controlled across the whole conducted/radiated band and whether the resonance is damped or placed where it cannot amplify emissions or coupling.

**Practical implications.** Measure or simulate the common-mode impedance of the actual magnetics + choke + Bob Smith network with the intended source/load; do not assume a 100 µH choke is a simple low-pass. A 1000BASE-T design has four pairs and a different common-mode equivalent (four 75 Ω in parallel = 18.75 Ω, which changes Q and frequency; also the four-pair common-mode coupling and PHY topology matter). Check the magnetics/choke datasheets for common-mode and differential characteristics, saturation, and PoE current. If the resonance falls near a switching harmonic or an immunity test frequency, add loss/damping or change the choke/capacitor network; do not blindly increase the capacitor (it lowers $f_0$ and can make the peak worse or move it into another band). The Bob Smith capacitor to chassis must be rated for the isolation/transient requirement (often a 1 nF/2 kV safety-rated part) and its chassis return must be short; an ordinary 50 V ceramic from line/cable side to chassis is a safety and EMC mistake.

### 1.5 Connector and ESD layout

The connector is where the cable's common-mode current, ESD, and mechanical load enter the board. The layout rules:

- **Protection at the connector.** Place TVS/ESD diodes immediately behind the connector pads, before long traces to the PHY/transceiver. The return path from the TVS to the connector/chassis ground must be short and wide; every millimetre of return trace adds inductance.
- **Return-loop inductance.** An ESD current with a 1 ns rise and a 10 mm return trace (say 8 nH) generates $L\,di/dt=8$ V for a 1 A/ns edge. The clamp voltage at the protected pin is the TVS clamp plus the inductive drop in the protection loop. A long, thin ESD return can make a 5 V TVS look like a 20 V clamp at the IC.
- **Differential pair continuity.** Do not route the pair through a long stub to the ESD array and back; the stub is an impedance discontinuity. Use flow-through ESD arrays or place the diodes in a way that keeps the differential path continuous.
- **Shield and chassis.** The connector shell/shield bonds to chassis with a short, wide connection or 360° clamp; avoid a long wire pigtail. The shield is not the signal ground; keep the chassis/earth and signal ground architecture intentional and documented.
- **Isolation barrier.** For Ethernet, no copper (power, ground, or signal) crosses the magnetics barrier. Keep the Bob Smith/chassis network on the cable side; keep the PHY-side center-tap decoupling on the PHY side; maintain creepage/clearance and any board slot required by the isolation voltage. For an isolated USB or isolated interface, the same barrier rules apply.
- **Impedance and length matching.** Route USB D+/D− as 90 Ω differential; Ethernet MDI as 100 Ω differential. Match intra-pair length; avoid unnecessary vias and layer changes; keep reference planes continuous under the pair. Check the connector footprint and magnetics pinout for stubs and clearance.
- **Strain relief and mechanical.** Use connectors with latches/screws or cable glands; provide board support/edge clearance; check solder-joint stress, insertion/extraction forces, and mating cycles. A connector that hangs off the PCB edge without mechanical support will eventually crack pads.
- **Power and hot-plug.** USB VBUS needs a fuse/PTC/current-limited switch, TVS, and bulk capacitance; USB-C CC termination; Ethernet PoE (if used) needs the correct magnetics current rating, PD detection/classification, and isolation/thermal design. Do not add PoE to a magnetics part that is not rated for it.

### 1.6 Firmware-visible behavior

**USB.** Firmware sees enumeration speed, descriptor requests, suspend/resume, VBUS presence, and bus resets. The physical-layer problems appear as:

- high-speed link instability or fallback to full-speed,
- enumeration failures after ESD or hot-plug,
- CRC/bit errors under cable stress,
- VBUS droop/reset when a load is plugged in,
- PHY/ESD damage after repeated connect/disconnect.

Firmware should monitor VBUS and the PHY's link status, handle suspend/resume, log disconnect/reset counters, and provide a recoverable state machine. It cannot fix a 10 pF ESD diode or a broken shield bond.

**Ethernet.** Firmware/MAC sees link up/down, autonegotiation, speed/duplex, CRC/alignment errors, dropped frames, and PHY interrupt status. Check:

- PHY strap/configuration and reset timing,
- magnetics center-tap and PHY reference clock,
- link at 10/100/1000 Mbps with the actual cable,
- ESD/EFT recovery (PHY may need a reset after a cable transient),
- error counters (CRC, symbol errors, collisions in half-duplex—rare in modern switched networks),
- thermal/current if PoE is fitted.

Log the PHY link/error state before and after a transient; an "Ethernet flaky" report is often a magnetics/ESD/chassis issue, not a MAC bug.

### 1.7 Bring-up and pre-compliance contract

Before connecting a cable:

1. Inspect the connector, magnetics orientation, ESD array, CC resistors (USB-C), and shield/chassis bond.
2. With power off, check D+/D− and MDI pairs for shorts/opens; check ESD diodes with a diode test; verify VBUS fuse and TVS.
3. Power the board current-limited without a cable; measure VBUS/PHY rails; check for excessive current.
4. Connect USB: verify enumeration at the expected speed; inspect D+/D− eye/rise at the connector and at the PHY; test hot-plug and cable removal; verify VBUS current and CC negotiation (USB-C).
5. Connect Ethernet: verify link at each supported speed, check magnetics center-tap voltages, run traffic and read PHY error counters; check shield/chassis continuity and Bob Smith network.
6. Measure ESD/EFT/surge at the connector with the product's test plan; verify the PHY/transceiver survives and recovers; inspect the clamp path with a current probe or near-field probe where possible.
7. Run a common-mode current measurement or pre-compliance scan; investigate resonances near switching harmonics and the Bob Smith network. Do not wait for the certification lab to find a 500 kHz peak.
8. Check mechanical strain relief, mating cycles, and connector solder joints after flexing.
9. Record all measurements, cable types/lengths, and link/error counters in the bring-up log.

---

## 2. Hand derivation

### 2.1 USB RC edge and bandwidth

For a first-order RC with $R=22\,\Omega$ and total load capacitance $C$:

$$\tau=RC,\qquad t_{10-90}=\ln(9)\,\tau=2.197\,RC,\qquad f_{-3dB}=\frac{1}{2\pi RC}.$$

**Low-capacitance ESD (0.5 pF):**

$$C=5\,\text{pF}+0.5\,\text{pF}=5.5\,\text{pF},\qquad \tau=22\times5.5\times10^{-12}=121\ \text{ps},$$

$$t_{10-90}=2.197\times121\ \text{ps}=265.8\ \text{ps},\qquad f_{-3dB}=\frac{1}{2\pi(121\ \text{ps})}=1.315\ \text{GHz}.$$

The bench response is 276.4 ps because the source itself has a 100 ps edge; convolving a finite source edge with the RC adds a few tens of ps.

**Ordinary 10 pF ESD:**

$$C=5\,\text{pF}+10\,\text{pF}=15\,\text{pF},\qquad \tau=22\times15\times10^{-12}=330\ \text{ps},$$

$$t_{10-90}=2.197\times330\ \text{ps}=725.0\ \text{ps},\qquad f_{-3dB}=\frac{1}{2\pi(330\ \text{ps})}=482\ \text{MHz}.$$

The bench gives 726.4 ps; the 100 ps source edge is small relative to 725 ps, so the result is close to the ideal RC. The 10 pF ESD slows the edge by $726.4/276.4=2.63\times$ and lowers the bandwidth by the same ratio.

At USB high-speed, one bit is $1/480\,\text{Mbps}=2.083$ ns. The 726 ps edge occupies $726/2083=34.9\%$ of a bit, and the 276 ps edge occupies 13.3%. The eye margin, symbol timing, and cable/connector reflections all consume part of the remaining margin; that is why low-capacitance ESD is mandatory for high-speed USB and why a "working at full-speed" board can fail at high-speed.

### 2.2 USB series resistor trade-off

Keeping the 15 pF load but changing the series resistor to 33 Ω:

$$\tau=33\times15\,\text{p}=495\ \text{ps},\qquad t_{10-90}=2.197\times495\ \text{ps}=1.088\ \text{ns}.$$

That is 52% of a 2.083 ns high-speed bit—too slow. A smaller series resistor (for example 0 Ω or a ferrite bead) speeds the edge but may allow ringing because the driver, package, connector, and cable are not matched. The right value comes from the PHY's source-termination requirement and the measured eye/EMI, not from a blind rule. A ferrite bead on USB data is especially suspect: its impedance is frequency-dependent and can distort the differential signal; if used, verify the eye and common-mode/differential behavior at the protocol speed.

### 2.3 Ethernet Bob Smith series-RLC resonance

The full circuit is a series RLC driven by $V_s$:

$$H_{full}(j\omega)=\frac{Z_C}{R_s+R_f+j\omega L+Z_C},\qquad Z_C=\frac{1}{j\omega C}.$$

With $R_s=25\,\Omega$, $R_f=37.5\,\Omega$, $L=100\,\mu$H, $C=1$ nF:

$$R=62.5\,\Omega,\qquad f_0=\frac{1}{2\pi\sqrt{100\times10^{-6}\times1\times10^{-9}}}=503.3\ \text{kHz},$$

$$Z_0=\sqrt{\frac{L}{C}}=\sqrt{\frac{100\times10^{-6}}{1\times10^{-9}}}=316.2\,\Omega,\qquad Q=\frac{Z_0}{R}=\frac{316.2}{62.5}=5.06.$$

At resonance the capacitor voltage is $Q$ times the source: $5.06\times1=5.06$ V for a 1 V source, or $+14.08$ dB. The bench's 20-point/decade sweep samples 501.2 kHz, where the magnitude is 5.076 (+14.11 dB); the peak frequency on the grid is close to the ideal 503.3 kHz. The slight difference between 5.06 and 5.076 is the finite sweep step and the exact grid frequency.

At other frequencies, with $\omega=2\pi f$:

- 100 kHz: $X_L=62.83\,\Omega$, $X_C=1591.5\,\Omega$, so the capacitor dominates and $|H|\approx1.040$ (+0.34 dB).
- 1 MHz: $X_L=628.3\,\Omega$, $X_C=159.15\,\Omega$, so $|H|=0.3363$ (−9.47 dB).
- 10 MHz: $X_L=6283\,\Omega$, $X_C=15.915\,\Omega$, so $|H|=0.002539$ (−51.91 dB).
- 100 MHz: $|H|=2.533\times10^{-5}$ (−91.93 dB), 40 dB/decade above resonance.

The plain RC (no choke) uses the same $R=62.5\,\Omega$ and $C=1$ nF:

$$H_{plain}(j\omega)=\frac{Z_C}{R+Z_C}=\frac{1}{1+j\omega RC}.$$

Its magnitude at 100 kHz is 0.9992 (−0.0067 dB), at 1 MHz 0.9308 (−0.6229 dB), at 10 MHz 0.2468 (−12.154 dB), and at 100 MHz 0.02546 (−31.884 dB). It is monotonic, first-order, and has no resonance.

The full circuit's extra attenuation above 1 MHz is real: at 1 MHz the choke already reduces the common-mode amplitude from 0.931 to 0.336, and at 100 MHz from 0.0255 to $2.5\times10^{-5}$ (60 dB better). But at 500 kHz it amplifies by 5×; that is the trap. If the common-mode excitation has energy near 500 kHz (a switching supply harmonic, motor PWM edge, or EMC test frequency), the network can make it worse. Damping or re-tuning is required.

### 2.4 Four-pair vs two-pair Bob Smith termination

The bench's 37.5 Ω is two 75 Ω resistors in parallel, appropriate for a two-pair common-mode equivalent. A four-pair 1000BASE-T Bob Smith network has four 75 Ω resistors in parallel:

$$R_{BS,4}=75/4=18.75\,\Omega.$$

If the source is still 25 Ω, the total series resistance becomes $25+18.75=43.75\,\Omega$; if the choke and capacitor remain 100 µH/1 nF, the Q rises to $316.2/43.75=7.23$ and the resonance peak rises to about +17.2 dB. The common-mode topology of a four-pair PHY is more complex than a single parallel resistor, but the lesson is clear: the 37.5 Ω bench is not a universal four-pair model; recalculate the actual network. Lower resistance does not necessarily mean better; it can raise the Q of the choke-capacitor resonance unless the network is damped by the magnetics/choke losses and the actual source/load impedances.

### 2.5 ESD return inductance

If an ESD protection diode's return path is 10 mm long and has roughly 8 nH of loop inductance, an ESD current with a 1 A/ns edge develops

$$V_L=L\frac{di}{dt}=8\times10^{-9}\times10^9=8\ \text{V}$$

across that return alone. The protected IC sees the TVS clamp voltage plus this inductive drop. Shortening the return to 2 mm/1.6 nH would reduce the drop to 1.6 V for the same edge. This is why "put the TVS near the connector" is not enough: the entire current loop (connector → TVS → chassis/ground return → connector shield) must be short and wide. A via to a distant ground plane is not a low-inductance return at 1 ns edges.

### 2.6 Differential impedance and connector discontinuity

A 90 Ω USB pair and a 100 Ω Ethernet pair are not interchangeable, and a connector footprint can create a capacitive or inductive discontinuity. A short capacitive discontinuity (connector pads, ESD diode capacitance) creates a negative reflection; a long via or trace stub creates an inductive discontinuity. The reflection coefficient for a small impedance change is

$$\Gamma\approx\frac{Z_1-Z_0}{Z_1+Z_0}.$$

A 10 pF ESD load at 1 GHz has $|Z|=1/(2\pi\times10^9\times10\times10^{-12})=15.9\,\Omega$; in a differential/single-ended line this is a substantial shunt discontinuity, not just a rise-time issue. At 100 MHz, $|Z|=159\,\Omega$; at 500 MHz, 31.8 Ω. This is why capacitance at the connector must be low for high-speed ports, and why length matching and reference-plane continuity matter.

---

## 3. Worked numerical example

**Example 32.1 — a USB 2.0 high-speed port and a two-pair 100BASE-TX Ethernet port on an industrial controller.** The USB data pair uses a PHY with external series elements and low-capacitance ESD at the connector. The Ethernet port uses integrated magnetics, a cable-side common-mode choke, and a Bob Smith network to chassis.

1. **USB data capacitance.** A 5 pF PHY receiver plus a 0.5 pF ESD diode gives 5.5 pF total. With 22 Ω series, $\tau=121$ ps and $t_{10-90}=266$ ps ideal; the 100 ps source edge and layout add a little, for 276 ps in the bench. A 10 pF ESD diode gives 15 pF total, $\tau=330$ ps, $t_{10-90}=725$ ps, 726 ps in the bench. At 480 Mbps (2.083 ns bit), the 10 pF case uses 35% of a bit for the edge—unacceptable for a robust high-speed eye. Choose a 0.2–0.5 pF class low-capacitance ESD array and verify the eye with the actual connector/cable.
2. **USB VBUS and connector.** Provide a current-limited VBUS switch/PTC and a TVS at the connector; place the ESD array immediately behind the connector; route D+/D− as 90 Ω differential with no stubs; keep the ESD return to the connector ground short and wide. If USB-C is used, fit 5.1 kΩ $R_d$ on each CC pin for a sink (or the correct source $R_p$ network) and do not leave CC floating. Bond the shell to chassis with a short wide connection or 360° clamp, and provide strain relief.
3. **USB result.** The 0.5 pF ESD case keeps the edge at 276 ps and bandwidth above 1 GHz; the 10 pF case is a full-speed-era part and is wrong for high-speed. The 22 Ω value is PHY-specific; the PHY datasheet and series-element recommendation must be followed, and the eye must be checked at the connector and at the PHY with the cable attached.
4. **Ethernet common-mode.** The cable-side common-mode model is 25 Ω source + 100 µH choke + 37.5 Ω (two 75 Ω parallel) + 1 nF to chassis. The series resonance is at 503 kHz with Q=5.06, so the capacitor voltage at 503 kHz is 5.06× the source (about +14 dB). That is a real resonance trap; it is not enough to say "the choke filters common mode." Use a damped/characterized choke and Bob Smith network, measure the common-mode impedance/current, and avoid placing a sensitive harmonic or immunity band at the resonance.
5. **Ethernet at 1/10/100 MHz.** With the choke, the common-mode transfer is 0.336 at 1 MHz (−9.47 dB), 0.00254 at 10 MHz (−51.91 dB), and $2.53\times10^{-5}$ at 100 MHz (−91.93 dB); without the choke, the plain RC is 0.931 (−0.62 dB), 0.247 (−12.15 dB), and 0.0255 (−31.88 dB). The choke gives much better high-frequency attenuation, but the 500 kHz resonance must be managed. A four-pair 1000BASE-T network has four 75 Ω terms (18.75 Ω equivalent), which changes Q/peak; analyze the actual pair topology.
6. **Ethernet barrier and chassis.** Keep the magnetics barrier clear: no copper, ground pour, or signal across the transformer barrier. Bob Smith components and cable-side ESD return to chassis/cable-side ground as the reference design requires; PHY-side center-tap decoupling stays on the PHY side. Use a safety-rated 1 nF class capacitor for the cable-side chassis return, not an ordinary 50 V MLCC.
7. **Ethernet protection and connector.** Place low-capacitance ESD/TVS at the RJ45/connector, with a short chassis return. Use 100 Ω differential routing for the MDI pairs and keep length matching; check magnetics current rating and PoE support (if any) before adding PoE. Use a shielded RJ45 with a short shield-to-chassis bond and mechanical strain relief; avoid a long shield pigtail (Lesson 33).
8. **Layout and EMC.** The ESD return and connector shield are part of the high-frequency current path. Estimate the return-loop inductance; a 10 mm/8 nH return with a 1 A/ns edge already drops 8 V. Keep protection at the connector and the return short. Run a pre-compliance scan and a common-mode current measurement; investigate any peak near 500 kHz and any harmonic below 30 MHz before certification.
9. **Firmware/validation.** Check USB enumeration at high-speed and full-speed, VBUS/CC behavior, and error counters before/after ESD. Check Ethernet link at each speed, CRC/alignment errors, and PHY recovery after transients. Log the connector/cable type, speed, and test conditions.
10. **Bring-up result.** The board should pass functional USB/Ethernet traffic, survive the specified ESD/EFT/surge tests, and show no unexpected common-mode resonance peak. If it fails, change one physical variable at a time (ESD capacitance, series element, choke/damping, shield bond) and re-measure.

---

## 4. Circuit

### 4.1 USB edge with 0.5 pF versus 10 pF ESD capacitance

**Netlist (`../embedded_sim/lesson32_usb_esd.cir`):**

```ngspice
* Lesson 32: USB edge with 0.5 pF versus 10 pF ESD capacitance
* 3.3 V source, 22 ohm series, 5 pF receiver capacitance plus ESD diode capacitance
Vsrc src 0 PULSE(0 3.3 20n 100p 100p 20n 100n)
Rsg src good 22
Ccg good 0 5p
Ceg good 0 0.5p
Rsb src bad 22
Ccb bad 0 5p
Ceb bad 0 10p
.control
tran 5p 80n
setplot tran1
wrdata lesson32_usb_esd.txt v(good) v(bad)
.endc
.end
```

![Schematic — Lesson 32: USB edge with 0.5 pF versus 10 pF ESD capacitance](../figures/lesson-32-usb-edge-with-0-5-pf-versus-10-pf-esd-capacitance.png)

![Waveform — Lesson 32: USB edge with 0.5 pF versus 10 pF ESD capacitance](../graphs/lesson32_usb_esd.png)

Both branches have the same 3.3 V pulse source, 22 Ω series resistor, and 5 pF receiver capacitor. The only difference is the ESD capacitor: 0.5 pF (`good`) versus 10 pF (`bad`). The data file has two vectors, so the columns are `time, v(good), time, v(bad)`; use columns 0, 1, and 3. The source starts at 20 ns with a 100 ps edge; the 10–90% rise is 276.4 ps for the good case and 726.4 ps for the bad case (raw grid values; interpolated crossings are 279.3 ps and 726.4 ps). The final value is 3.3 V after the 20 ns pulse; the pulse returns low at 60 ns.

The model is an RC edge-budget model, not a USB transceiver/PHY. It omits driver impedance variation, package inductance, connector/cable impedance, and the PHY's own ESD. It shows why ESD diode capacitance must be checked for high-speed USB and why 22 Ω/series elements must come from the PHY design guide.

### 4.2 Ethernet common-mode choke and Bob Smith termination

**Netlist (`../embedded_sim/lesson32_bob_smith.cir`):**

```ngspice
* Lesson 32: Ethernet common-mode choke and Bob Smith termination
* CM source 25 ohm, 100 uH common-mode choke, 37.5 ohm (two 75 ohm) + 1 nF to chassis
Vfull full 0 AC 1
Rsf full n1 25
Lf n1 n2 100u
Rf n2 n3 37.5
Cf n3 0 1n
* Without the common-mode choke, only the Bob Smith termination remains
Vplain plain 0 AC 1
Rsp plain p1 25
Rp p1 p2 37.5
Cp p2 0 1n
.control
ac dec 20 100k 100Meg
setplot ac1
wrdata lesson32_bob_smith.txt v(n3) v(p2)
.endc
.end
```

![Schematic — Lesson 32: Ethernet common-mode choke and Bob Smith termination](../figures/lesson-32-ethernet-common-mode-choke-and-bob-smith-terminati.png)

![Waveform — Lesson 32: Ethernet common-mode choke and Bob Smith termination](../graphs/lesson32_bob_smith.png)

The full branch models a common-mode source (1 V AC, 25 Ω source impedance) driving a 100 µH common-mode choke, a 37.5 Ω Bob Smith equivalent (two 75 Ω in parallel for the two-pair common-mode path), and a 1 nF capacitor to chassis. `v(n3)` is the voltage across the capacitor. The plain branch removes the choke and keeps the 25 Ω source, 37.5 Ω resistor, and 1 nF capacitor; `v(p2)` is the capacitor voltage. The AC sweep has two complex vectors, so the file has six columns: `frequency, v(n3) real, v(n3) imag, frequency, v(p2) real, v(p2) imag`. Use the first three columns for the full branch and the last three for the plain branch; do not read only one block for both.

The full branch peaks at 5.076 (+14.11 dB) near 501.2 kHz on the 20-points/decade grid, close to the ideal 503.3 kHz resonance; the exact ideal peak is $Q=5.06$ (+14.08 dB). At 100 kHz it is 1.040 (+0.343 dB); at 1 MHz 0.3363 (−9.466 dB); at 10 MHz 0.002539 (−51.91 dB); at 100 MHz $2.533\times10^{-5}$ (−91.93 dB). The plain branch is 0.9992 (−0.0067 dB) at 100 kHz, 0.9308 (−0.6229 dB) at 1 MHz, 0.2468 (−12.154 dB) at 10 MHz, and 0.02546 (−31.884 dB) at 100 MHz. The comparison makes both halves of the story visible: the choke improves high-frequency attenuation by 40 dB/decade after resonance, but the LC resonance around 500 kHz is a +14 dB peak that must be damped or avoided. The bench is a single-ended common-mode equivalent, not a full Ethernet PHY/magnetics/PoE model; the actual Bob Smith network, magnetics losses, choke self-capacitance, and pair topology must be checked in the real design.

### 4.3 USB/Ethernet connector and layout sketch

```text
  USB-C / micro-B connector                    Ethernet RJ45 with magnetics
  ┌─────────────────────┐                     ┌────────────────────────────┐
  │ VBUS ── fuse/TVS ───┼─► 5 V              │ shield ── short chassis bond│
  │ CC1/CC2 ── Rd/Rp ───┼─► controller       │ Bob Smith 75 Ω/pair + 1 nF  │
  │ D+/D− ── ESD array ─┼─► 90 Ω pair ── PHY │     to chassis (cable side) │
  │ GND ── short return ┼─► signal GND       │ magnetics isolation barrier │
  │ shell ── chassis ───┘                     │ MDI 100 Ω pairs ── PHY      │
  └─────────────────────┘                     └────────────────────────────┘
       ESD at connector, short return             PHY side center-tap decoupling
       no long stub; shield 360°/wide bond        no copper across barrier
```

- **USB:** ESD array at the connector with a short return; series element per PHY guide; 90 Ω differential pair; VBUS protection and VBUS bulk; USB-C CC termination; shell/chassis short bond; strain relief.
- **Ethernet:** magnetics with the required isolation/current rating; cable-side common-mode choke/ESD and Bob Smith network; chassis return short; PHY-side center-tap decoupling; 100 Ω MDI pairs; barrier clear of copper; shield/chassis bond; strain relief.
- **Test points:** USB D+/D−, VBUS, CC (if USB-C), shield/chassis, Ethernet MDI pairs, center-tap/Bob Smith node, and chassis. Use a differential probe for high-speed pairs; a ground-referenced probe on one side of a differential pair can load it and create a ground loop.

### 4.4 Bring-up checklist

1. Power off: inspect connector, magnetics orientation, ESD diodes, fuse/PTC, TVS, USB-C CC resistors, and shield/chassis bond. Check continuity/shorts on pairs and power.
2. Power current-limited with no cable: verify rails, VBUS switch, and quiescent current. Check for hot ESD diodes or miswired magnetics.
3. USB: plug in and verify enumeration speed; capture D+/D− edge/eye at the connector and near the PHY; test all cable orientations (USB-C) and cable types; check VBUS/CC negotiation and hot-plug current.
4. USB ESD/transient: verify protection placement/return; test with the product's ESD plan; confirm enumeration recovery after transient.
5. Ethernet: connect a known link partner; verify 10/100/1000 Mbps as applicable; check PHY error counters; verify magnetics center-tap and Bob Smith voltages; check shield/chassis continuity.
6. Ethernet common-mode: measure common-mode current/voltage or run a pre-compliance scan; investigate 100 kHz–30 MHz peaks, especially near the choke/Bob Smith resonance.
7. Ethernet ESD/surge: verify cable-side ESD/TVS and magnetics barrier; test recovery and error counters after transients.
8. Mechanical: flex/route the cable, check strain relief and shield bond; inspect solder joints and connector pads.
9. Run sustained traffic and log errors; repeat at temperature extremes and with the maximum cable length/type.
10. Record all results, cable models, connector type, and test conditions in the bring-up log.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson32_usb_esd.cir
ngspice -b lesson32_bob_smith.cir
```

Analyze the USB edge and the Ethernet common-mode response:

```python
import numpy as np
import math

d = np.loadtxt("lesson32_usb_esd.txt")
t, good, bad = d[:, 0], d[:, 1], d[:, 3]

def rise_10_90(v, t):
    lo, hi = 0.1 * 3.3, 0.9 * 3.3
    def cross(th):
        i = np.where((v[:-1] <= th) & (v[1:] >= th))[0][0]
        return t[i] + (th - v[i]) / (v[i+1] - v[i]) * (t[i+1] - t[i])
    t10, t90 = cross(lo), cross(hi)
    return (t90 - t10) * 1e12, t10, t90

for name, v in (("good 0.5 pF", good), ("bad 10 pF", bad)):
    tr, t10, t90 = rise_10_90(v, t)
    print(name, "interp rise ps", tr)
    k10 = np.where(v >= 0.33)[0][0]
    k90 = np.where(v >= 2.97)[0][0]
    print("  raw grid rise ps", (t[k90] - t[k10]) * 1e12)

d = np.loadtxt("lesson32_bob_smith.txt")
f = d[:, 0]
for base, name in ((0, "choke + Bob Smith v(n3)"), (3, "plain RC v(p2)")):
    z = d[:, base+1] + 1j * d[:, base+2]
    mag = np.abs(z)
    k = np.argmax(mag)
    print(name, "peak", mag[k], "at Hz", f[k], "dB", 20*math.log10(mag[k]))
    for fq in (100e3, 500e3, 1e6, 10e6, 100e6):
        j = np.argmin(abs(f - fq))
        print(f"  {fq/1e6:g} MHz: {mag[j]:.6g} ({20*math.log10(mag[j]):.3f} dB)")
```

Compute the design numbers:

```python
import math

for cesd in (0.5e-12, 10e-12):
    C = 5e-12 + cesd
    tau = 22 * C
    print("C", C, "tau ps", tau*1e12, "tr ps", 2.197*tau*1e12, "f3dB MHz", 1/(2*math.pi*tau)/1e6)

L, C, R = 100e-6, 1e-9, 62.5
print("Bob Smith f0 Hz", 1/(2*math.pi*math.sqrt(L*C)))
print("Z0", math.sqrt(L/C), "Q", math.sqrt(L/C)/R, "dB", 20*math.log10(math.sqrt(L/C)/R))
print("4-pair R", 75/4, "Q with 25 source", math.sqrt(L/C)/(25+75/4))
```

The USB file has two vectors, so the columns are `time, v(good), time, v(bad)`. The Bob Smith file has two complex AC vectors, so it has six columns: `frequency, v(n3) real, v(n3) imag, frequency, v(p2) real, v(p2) imag`.

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| USB good total load | 5.5 pF | 5.5 pF | 0% | 5 pF + 0.5 pF |
| USB good $\tau$ | 121 ps | — | — | $22\times5.5$ pF |
| USB good $t_{10-90}$ ideal | 265.8 ps | 276.4 ps (raw grid) | ~4% | 100 ps source edge |
| USB good $f_{-3dB}$ | 1.315 GHz | — | — | $1/(2\pi\tau)$ |
| USB bad total load | 15 pF | 15 pF | 0% | 5 pF + 10 pF |
| USB bad $\tau$ | 330 ps | — | — | $22\times15$ pF |
| USB bad $t_{10-90}$ ideal | 725.0 ps | 726.4 ps (raw grid) | 0.2% | Source edge small |
| USB bad $f_{-3dB}$ | 482 MHz | — | — | $1/(2\pi\tau)$ |
| USB edge penalty | 2.63× | 2.63× | — | 726.4/276.4 |
| HS bit time at 480 Mbps | 2.083 ns | — | — | $1/480$ Mbps |
| HS edge share, good / bad | 13.3% / 34.9% | — | — | Edge/bit |
| Series 33 Ω with 15 pF $\tau$ | 495 ps | — | — | $33\times15$ pF |
| Series 33 Ω $t_{10-90}$ | 1.088 ns | — | — | 2.197τ |
| Bob Smith full $f_0$ | 503.3 kHz | peak near 501.2 kHz (grid) | 0.4% | 20 points/decade grid |
| Bob Smith full $Q$ | 5.06 | 5.076 peak | 0.3% | Grid point near resonance |
| Bob Smith full peak | +14.08 dB | +14.11 dB | <0.1 dB | Q |
| Full at 100 kHz | 1.040 | 1.04023 | <0.03% | LC reactances |
| Full at 1 MHz | 0.336 | 0.33626 | <0.1% | LC reactance |
| Full at 10 MHz | 0.00254 | 0.002539 | <0.1% | 40 dB/dec |
| Full at 100 MHz | $2.53\times10^{-5}$ | $2.533\times10^{-5}$ | <0.2% | 40 dB/dec |
| Plain at 100 kHz | 0.9992 | 0.99923 | <0.01% | RC |
| Plain at 1 MHz | 0.9308 | 0.93080 | <0.01% | RC |
| Plain at 10 MHz | 0.2468 | 0.24677 | <0.01% | RC |
| Plain at 100 MHz | 0.02546 | 0.02546 | <0.01% | RC |
| Full vs plain at 10 MHz | 40 dB better | 39.75 dB | ~0.3 dB | 12.154 vs 51.91 dB |
| 4-pair Bob Smith R | 18.75 Ω | — | — | 4×75 Ω parallel |
| 4-pair Q with 25 Ω source | 7.23 | — | — | $316.2/43.75$ |
| ESD return 8 nH, 1 A/ns | 8 V | — | — | $L\,di/dt$ |

The USB bench confirms the RC edge-budget scaling: 10 pF of ESD capacitance roughly doubles the load and slows the edge by 2.6×. The Ethernet bench shows the other side of the choke story: the choke gives large high-frequency common-mode attenuation, but the 100 µH choke and 1 nF Bob Smith capacitor resonate at about 503 kHz with Q≈5; a real design must control that resonance. Both benches are simplified teaching models, not USB PHY/Ethernet compliance simulations.

---

## 7. Numericals to solve

1. **USB RC.** A 22 Ω series element drives a 5 pF receiver plus a 2 pF ESD diode. What are $\tau$, the ideal 10–90% rise, and $f_{-3dB}$? How does the edge compare with a 480 Mbps bit?
2. **USB ESD choice.** The same port uses either a 0.5 pF or a 10 pF ESD diode. What are the two total capacitances and 10–90% rise times? Which one is suitable for high-speed USB?
3. **USB bit share.** At 480 Mbps, what fraction of a bit is a 726 ps edge? A 276 ps edge? At 12 Mbps, what fraction is a 726 ps edge?
4. **Series resistor.** With a 15 pF load, what 10–90% rise does a 33 Ω series resistor give? Is that acceptable for high-speed USB? Why might a designer still add series resistance or a ferrite?
5. **Bob Smith resonance.** A 100 µH common-mode choke and 1 nF capacitor are driven by a 25 Ω source and a 37.5 Ω Bob Smith equivalent. What are $f_0$, $Z_0$, and $Q$? What is the peak gain in dB?
6. **Damping.** If the total series resistance is increased to 100 Ω in the same LC network, what is Q and the peak gain? What happens to the high-frequency attenuation? What is the design trade-off?
7. **Full vs plain at 1 MHz.** Calculate $|H|$ for the full series RLC and the plain RC at 1 MHz with the values above. Which is better at 1 MHz, and why?
8. **Four-pair Bob Smith.** A four-pair Ethernet design uses four 75 Ω resistors to chassis instead of two. What is the equivalent Bob Smith resistance? With the same 25 Ω source, 100 µH, and 1 nF, what is Q? Why is the two-pair bench not a universal model?
9. **Ethernet load.** A 1 V differential signal is across a 100 Ω Ethernet load. What is the current and power? If the differential pair is 100 Ω and the connector introduces a 5 Ω discontinuity, what approximate reflection coefficient does that create?
10. **ESD return.** An ESD array's return path has 12 nH of loop inductance. An ESD current edge is 2 A/ns. What inductive voltage appears in the return? If the return is shortened to 3 nH, what is the voltage? What layout choice does this drive?

**Selected checks:**

- (1) $C=7$ pF, $\tau=22\times7\,\text{p}=154$ ps, $t_{10-90}=2.197\times154=338$ ps, $f_{-3dB}=1/(2\pi\times154\,\text{ps})=1.03$ GHz. At 480 Mbps, bit =2.083 ns; 338 ps is 16.2% of a bit (acceptable only with a good eye/layout; bench's 5.5 pF case is 276 ps).
- (2) 5.5 pF: 121 ps, 266 ps ideal (276 ps sim); 15 pF: 330 ps, 725 ps ideal (726 ps sim). The 0.5 pF ESD is the high-speed choice; the 10 pF diode is too slow for a robust 480 Mbps eye.
- (3) 480 Mbps bit =2.083 ns: 726/2083=34.9%; 276/2083=13.3%. At 12 Mbps, bit =83.3 ns: 726 ps/83.3 ns=0.87%.
- (4) $\tau=495$ ps, $t_{10-90}=1.088$ ns, 52% of a 480 Mbps bit—too slow for high-speed USB. Series resistance/ferrite is used for damping/EMI when the PHY/cable needs it, but it must be verified against the eye and the PHY's source-termination requirements; a ferrite can distort the differential signal.
- (5) $f_0=503.3$ kHz, $Z_0=316.2\,\Omega$, $Q=316.2/62.5=5.06$, peak = $20\log_{10}(5.06)=14.08$ dB.
- (6) $Q=316.2/100=3.16$, peak =10.0 dB. Increased series resistance lowers Q and damps the resonance, but it also raises the low-frequency attenuation and reduces the high-frequency attenuation for the same L/C (the RC/RL divider changes); the resistor dissipates more power and may affect the Bob Smith network. Damping must be designed/verified, not added blindly.
- (7) Full: $X_L=628.3\,\Omega$, $X_C=159.15\,\Omega$; $|H|=159.15/\sqrt{62.5^2+(628.3-159.15)^2}=0.3363$ (−9.47 dB). Plain: $1/\sqrt{1+(2\pi\times10^6\times62.5\times10^{-9})^2}=0.9308$ (−0.62 dB). At 1 MHz the plain RC is better because the full network is just above its 503 kHz resonance; above resonance the full network wins.
- (8) $75/4=18.75\,\Omega$; $Q=316.2/(25+18.75)=7.23$; the higher Q gives a larger resonance peak ($20\log_{10}7.23=17.18$ dB). The two-pair bench uses 37.5 Ω; four-pair and PHY topology change the common-mode impedance, so recalculate/re-measure.
- (9) $I=1/100=10$ mA; $P=1^2/100=10$ mW. A 5 Ω discontinuity in a 100 Ω line gives $\Gamma\approx(105-100)/(105+100)=0.0244$, or about 2.4%; a larger/reactive discontinuity (ESD capacitance/via stub) is more significant at high frequency.
- (10) $V=12\times10^{-9}\times2\times10^9=24$ V; with 3 nH, $V=6$ V. The ESD return loop must be short and wide, with the TVS/chassis connection at the connector; a distant ground via can add tens of volts to the clamp at the IC.

---

## Errata and traps

- **10 pF ESD on high-speed USB.** The bench's 10 pF case slows the 10–90% edge to 726 ps, about 35% of a 480 Mbps bit. Use low-capacitance ESD (0.2–0.5 pF class) and verify the eye; do not select ESD by standoff voltage alone.
- **USB series resistors are PHY-specific.** The 22 Ω bench value is a teaching example, not a universal USB requirement. Some PHYs integrate termination; some full-speed designs use external series resistors; high-speed designs may use small series elements/ferrites only per the PHY layout guide. A large series resistor slows the edge and can break the eye.
- **USB-C CC is not optional.** A sink needs $R_d$ (typically 5.1 kΩ on each CC pin to ground); a source needs the proper $R_p$ advertisement. A floating or shorted CC pin can prevent VBUS or negotiate the wrong current. Do not assume a USB-C connector means USB 3.x or Power Delivery.
- **USB VBUS needs protection.** Fuse/PTC or current-limited switch, TVS, and bulk capacitance; hot-plug inrush and a shorted cable can otherwise damage the connector/board. The data ESD array does not protect VBUS.
- **Ethernet choke + Bob Smith capacitor can resonate.** The 100 µH/1 nF/62.5 Ω bench resonates at 503 kHz with Q≈5 (+14 dB). Do not treat the choke as a simple low-pass; measure/simulate the actual common-mode impedance and damp or re-tune if needed.
- **The Bob Smith bench uses 37.5 Ω, not 75 Ω.** It models two 75 Ω resistors in parallel for a two-pair common-mode equivalent. A four-pair 1000BASE-T network uses four 75 Ω resistors (18.75 Ω equivalent) and a different common-mode topology; recalculate.
- **The Bob Smith capacitor is a safety/isolation part.** Use the rated high-voltage capacitor specified by the magnetics/PHY reference design (often 1 nF/2 kV class) and keep its chassis return short; do not fit an ordinary 50 V MLCC from cable side to chassis.
- **Do not pour ground across the Ethernet magnetics barrier.** The transformer isolation is only as good as the layout; keep cable-side Bob Smith/ESD/chassis copper separate from PHY-side ground, and maintain creepage/clearance. If PoE is fitted, verify magnetics current rating, PD detection/classification, and thermal design.
- **Ethernet ESD return goes to chassis/cable side, not through the PHY.** Place low-capacitance TVS at the connector and return it with a short wide path to chassis/connector shield/ground per the reference design; a long return adds inductance and can defeat the clamp. Do not route cable-side ESD current across the barrier.
- **The shield is not the signal ground.** Bond the connector shell/shield to chassis with a short wide connection or 360° clamp; avoid long pigtails. Keep shield/chassis and signal ground architecture explicit; the shield carries common-mode/ESD current, not signal return.
- **The USB bench is not a PHY.** It omits driver impedance, package/connector/cable transmission-line effects, and protocol. Use it to understand the RC/ESD-capacitance trade-off, then verify the real port with an eye/TPT or compliance test.
- **The Ethernet bench is not a full magnetics/PHY model.** It omits transformer/CM choke loss, winding capacitance, pair-to-pair coupling, PoE, and PHY termination. Use it to see the RLC resonance and the 40 dB/decade high-frequency benefit, then verify with the actual magnetics/choke/Bob Smith network and EMC pre-scan.
- **Connector selection is part of the circuit.** Check mating cycles, current rating, contact resistance, differential impedance, shield construction, keying, and strain relief; a connector that meets the protocol but has a 20 mm unshielded pigtail or a weak latch can fail in the field. Provide mechanical support and test after flexing.
- **Do not touch a live cable/connector with a ground-referenced scope probe.** High-speed differential pairs and chassis/shield nodes can have common-mode voltages and ESD/transient energy; use a differential probe/isolated scope and the product's ESD safety procedure.

---

**Next:** Lesson 33 moves from the port boundary to the whole system: grounding architecture, chassis vs signal ground, shields and pigtails, common-mode and differential-mode filters, Y capacitors, EMC pre-scan, and bring-up on a mixed-signal power board.
