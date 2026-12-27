# BOM — Firmware-Boundary Kit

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


**Scope.** The nine lessons for a firmware/integration path — 1, 2, 3, 6, 11, 12, 14, 19, 20 — plus one integration board. This is the hardware you need to read a schematic, power a board, switch a load, bring up an MCU, debug a bus, and document a bring-up.

**Not in scope.** PCB design, signal integrity, EMC certification, switched-mode supply design, motor drives, isolation, and industrial networks. Those parts are listed under **Later** and should be bought only when a project requires them.

**Rule.** Buy for the boundary, not the full curriculum. Use kits, modules, and jellybean parts. Substitute by function, not by exact Western part number.

---

## 1. What “firmware boundary” means

You are not building a production PCB. You are building enough hardware to answer:

- What powers this board, and what protects it?
- What does the MCU need to boot and be debuggable?
- What happens at the pins when the firmware drives or reads them?
- How do I bring it up without damaging it?
- How do I prove what I measured?

That is why the kit is small. Most of the money is in reusable passives, a few modules, and one board.

---

## 2. Buy in two waves

| Wave | When | What it covers | Approx. cost |
|---|---|---|---:|
| 1 | Now | Breadboard core, passives, jellybean semiconductors, basic ICs, MCU, test aids | $70–110 |
| 2 | When the board is specified | Board power/protection, connectors, sensor/actuator, PCB or perfboard | $30–60 |

Prices are online-marketplace class, before shipping and customs. Local retail is often 1.5–3× more. Shipping and import charges can add 20–40%; consolidate orders.

**Already owned:** DS1054Z, two signal generators, current-limited supplies, DMM, soldering tools. Do not rebuy them.

---

## 3. Wave 1 — core kit

### 3.1 Prototyping and wire

- [ ] 830-point breadboard ×2
- [ ] Jumper wire kit, 22 AWG solid core, M–M / M–F / F–F
- [ ] 30 AWG insulated wire for perfboard, 1 spool
- [ ] 22 AWG tinned wire for power rails, 1 spool
- [ ] Perfboard / zero PCB / dot matrix board, 10 × 15 cm ×5
- [ ] Header strips, male and female, 2.54 mm
- [ ] Screw terminals, 2-pin and 3-pin, 5 each
- [ ] Solder 0.6–0.8 mm, flux, desoldering wick, tip cleaner
- [ ] Side cutters, needle-nose pliers, tweezers, small screwdriver set
- [ ] Heat-shrink tubing assortment

### 3.2 Passives

- [ ] Resistor kit, 1/4 W, 1% metal film, 10 Ω–1 MΩ, 10 each (~600 pcs)
- [ ] Power resistors: 1, 10, 22, 100 Ω, 5 W or 10 W, 2 each
- [ ] Ceramic capacitor kit, 50 V, 10 pF–1 µF, 10 each
- [ ] Electrolytic capacitor kit, 16–50 V, 1–1000 µF, 5–10 each
- [ ] Inductors: 100 µH, 1 mH, 10 mH, 5 each (Lesson 2 RL and decoupling)
- [ ] Potentiometers: 10 kΩ linear ×10

### 3.3 Semiconductors

- [ ] 1N4148 signal diode ×50
- [ ] 1N4007 rectifier ×50
- [ ] 1N5819 or SS34 Schottky ×20
- [ ] Zener assortment: 3.3, 5.1, 12, 24 V ×10 each
- [ ] LED assortment ×50
- [ ] BC547 NPN ×50 (pinout C-B-E)
- [ ] BC557 PNP ×50
- [ ] 2N7000 or BSS138 small-signal N-MOSFET ×20
- [ ] IRF540N N-MOSFET, TO-220 ×5 (not logic-level; needs ~10 V gate drive)
- [ ] IRLZ44N logic-level N-MOSFET ×5 (verify authenticity)
- [ ] AO3400 SOT-23 N-MOSFET or breakout ×10

### 3.4 Analog and power ICs

- [ ] LM358 dual op-amp ×5 (useful for the board’s analog output; not required by the nine core lessons)
- [ ] LM393 dual comparator ×5 (optional, same reason)
- [ ] TL431 adjustable shunt reference ×10
- [ ] LM317 adjustable linear regulator ×5
- [ ] 7805 fixed regulator ×5
- [ ] AMS1117-3.3 ×10 (needs output capacitance; check stability)
- [ ] 74HC14 Schmitt inverter ×5 (optional; useful for reset/conditioning)

### 3.5 Electromechanical

- [ ] 5 V relay module ×2 (or bare SRD-05VDC-SL-C relays ×5)
- [ ] 12 V lamp, fan, or solenoid for a real load ×1
- [ ] Tactile switches ×20
- [ ] 5 V and 12 V power adapters, 2 A, with barrel jacks ×1 each

### 3.6 MCU and digital

Use the STM32F411E-DISCO you already have, or a Blue Pill/Black Pill if you want a smaller carrier.

- [ ] STM32F103C8T6 Blue Pill ×2, or STM32F411 Black Pill ×2 (only if not using the Discovery board)
- [ ] ST-Link V2 clone ×1
- [ ] USB-UART module (CH340 or CP2102) ×2
- [ ] 8 MHz and 32.768 kHz crystals ×5 each, plus 10–22 pF load caps
- [ ] 24C02 or 24C256 I²C EEPROM module ×2
- [ ] BME280 or MPU6050 I²C sensor module ×2
- [ ] BSS138 4-channel bidirectional level shifter ×5
- [ ] I²C pull-ups: 2.2 kΩ and 4.7 kΩ ×20 each
- [ ] Series resistors: 22, 33, 47, 100 Ω ×20 each
- [ ] Tactile reset button, 10 kΩ pull-up, 100 nF debounce cap

### 3.7 Input protection and board power

- [ ] Fuse holders and fuses: 0.5 A, 1 A, 2 A ×2 each
- [ ] Resettable fuse / polyfuse: 0.5 A, 1 A ×2 each
- [ ] TVS diodes: SMBJ5.0A, SMBJ12A, SMBJ24A ×5 each
- [ ] P-MOSFET reverse-polarity module, or IRF9540N ×2
- [ ] 10 Ω NTC inrush limiter ×2
- [ ] Bulk capacitors: 100 µF, 470 µF, 1000 µF, 25–35 V ×2 each
- [ ] 10 µF ceramic or tantalum ×10
- [ ] 100 nF ceramic ×50

### 3.8 Test aids

- [ ] Component tester (LCR-T4 / M328) — about $10–15; identifies pinout, hFE, R, C, L, and rough ESR
- [ ] 8-channel USB logic analyzer (24 MHz clone) — about $8–15; use PulseView/sigrok
- [ ] BNC cables and 50 Ω terminators (for Lesson 2 and generator work)
- [ ] Extra scope probes, 100 MHz 10× (if your DS1054Z has only two)
- [ ] Near-field probe for Lesson 20: buy a cheap one or make a coax loop

---

## 4. Wave 2 — integration board

Buy these after you write the one-page board specification. Do not buy them in advance.

### 4.1 Board substrate and connectors

- [ ] Perfboard, or a 2-layer PCB order (5 pcs, 100 × 100 mm class)
- [ ] Headers for the MCU module, SWD, and UART
- [ ] Screw terminals or JST/relimate connectors for power and I/O
- [ ] Test-point pins or loops ×20
- [ ] Strain relief, mounting holes, standoffs

### 4.2 Board power and protection

- [ ] 5 V input barrel jack or terminal
- [ ] Fuse, TVS, reverse-polarity P-MOSFET, bulk capacitor
- [ ] AMS1117-3.3 or HT7333/ME6211 for the 3.3 V rail
- [ ] Decoupling: 10 µF + 100 nF per rail, plus 100 nF at each IC
- [ ] Power LED and resistor

### 4.3 Board I/O

- [ ] One protected digital input: series resistor, TVS or clamp, pull-up
- [ ] One protected digital output: series resistor, MOSFET or relay driver, flyback diode
- [ ] One I²C sensor (BME280 or MPU6050 module)
- [ ] One actuator: relay module, small solenoid, or low-voltage fan
- [ ] Optional: one analog input with an RC filter and clamp

### 4.4 Debug and bring-up

- [ ] SWD header for ST-Link
- [ ] UART header for the serial console
- [ ] Reset button and boot jumper
- [ ] Test points on 5 V, 3.3 V, GND, reset, SWDIO, SWCLK, SDA, SCL
- [ ] Current-sense resistor or jumper for measuring board current

---

## 5. What not to buy now

Do not buy these for the nine-lesson path:

- Isolation parts: B0505S, ADuM1201, ISO7721, AMC1301, isolated amplifiers.
- Motor parts: DRV8871, DRV8833, A4988, BLDC ESC, motors, encoders.
- Industrial communications: RS-485, CAN, Ethernet modules.
- SMPS design parts: power inductors, Schottky diodes, low-ESR capacitor sets, XL4015.
- Precision parts: REF3033, 0.1% resistors, 10 mΩ shunts, low-drift references.
- 4-layer PCBs, controlled-impedance test boards, EMC chamber time.
- Parts for the full 35-lesson track, including both capstone boards.

If a project later needs one of these, buy it then. The lessons and modules are still available.

---

## 6. Substitutions for a constrained market

| Hard or expensive part | Practical substitute | Caveat |
|---|---|---|
| AMS1117-3.3 | HT7333, ME6211, LM317 | Lower current or higher dropout; check thermal |
| IRLZ44N | AO3400 for small loads, or IRF540N + 10 V gate drive | Fake IRLZ44N is common; measure Rds(on) |
| IRF9540N | A ready-made reverse-polarity P-MOS module, or a Schottky for low current | Gate must be clamped; Rds(on) differs |
| 1N5819 | SS34, SS14, 1N5822 | Check voltage and current rating |
| BC547/BC557 | 2N3904/2N3906 | Pinout differs: BC547 is C-B-E, 2N3904 is E-B-C |
| 32.768 kHz crystal | DS3231 RTC module | Module includes the crystal and load caps |
| STM32 Blue Pill | STM32F411E-DISCO you already own, or any dev board with SWD | Pin mapping and clock setup differ |
| ST-Link V2 | Any SWD programmer that supports the MCU | Check voltage levels |
| Logic analyzer | 8-channel clone or FX2 board | Use PulseView/sigrok; check input voltage limits |
| BNC terminators | 50 Ω feedthrough or a T-piece with a 50 Ω load | Do not guess the impedance |
| Near-field probe | DIY coax loop | Relative indicator only; not calibrated |

---

## 7. Counterfeit and quality checks

Test critical parts on arrival. Cheap markets have real risks.

| Part | Check | Pass look |
|---|---|---|
| Power MOSFET | Apply 10 V gate, 1 A drain-source, measure Vds; Rds = Vds / 1 A | Close to datasheet; IRLZ44N roughly 25–30 mΩ at 10 V |
| Op-amp | Unity buffer, input at ground, measure output offset | A few mV for LM358; tens of mV is suspect |
| Regulator | Measure output before connecting the MCU | Stable voltage; no overheating |
| Reference | Measure output with a DMM | TL431 about 2.495 V; LM4040 within its grade |
| Electrolytic | Component tester ESR | Low ESR for new low-ESR types; high ESR means reject |
| Transistor | Component tester pinout and hFE | Matches expected pinout |
| Crystal | Test with a crystal tester or an MCU | Oscillates at the marked frequency |
| I²C module | Check pull-ups and logic level | 3.3 V-safe; pull-ups to the correct rail |
| USB-UART | Loopback test | Data returns correctly at the chosen baud |

Buy two or three spares of any critical IC or module. A fake part can waste a week of debugging.

---

## 8. Breadboard, perfboard, or PCB

| Lessons | Build on | Why |
|---|---|---|
| 1, 2, 6, 12, 19 | Breadboard | Low voltage and current; quick and reversible |
| 11, 20 | Perfboard | Solder joints, short loops, current handling |
| 14 | Dev board | The board is the minimum system; do not rebuild it on a breadboard |
| Integration board | Perfboard or 2-layer PCB | The point is a real, documented board |

### 8.1 Breadboard rules

- Keep it below about 1 MHz and below about 0.5 A.
- Use short leads; do not chain grounds through several jumpers.
- Use one ground bus and one power bus per build.
- A breadboard adds roughly 2–5 pF per row, 10–50 mΩ contact resistance, and about 1 nH/mm. That is fine for DC and low-frequency learning, not for precision or fast edges.
- Do not breadboard a switching converter’s hot loop.

### 8.2 Perfboard rules

- Use double-sided plated perfboard if available; single-sided zero PCB is fine but needs bottom-side bridging.
- Solder a thick tinned copper wire along the power and ground rails.
- Keep high-current loops short and wide; reinforce with solder.
- Mount connectors and relays at the edge; strain-relieve wires.
- Use sockets for DIP ICs if you expect to reuse them.
- Label every board with its lesson, date, and supply voltage.

### 8.3 PCB rules

- A 5-piece 2-layer 100 × 100 mm order is often $5–15 plus shipping.
- Use the fab’s stackup and calculator for trace width; do not guess.
- Add test points, fiducials, and a clear silkscreen.
- Do not order 4-layer until a lesson or project requires it.

---

## 9. Budget

| Item | Low | High |
|---|---:|---:|
| Wave 1 — core kit | $70 | $110 |
| Wave 2 — integration board | $30 | $60 |
| Shipping, customs, spares | 20–40% | 20–40% |
| **Total** | **$100** | **$170** |

The **Total** ($100–$170) is the parts subtotal for Wave 1 + Wave 2; it does not add the 20–40% shipping/customs/spares row. Plan on about $120–$240 landed.

This excludes the lab you already own. It also excludes the later specialization parts.

---

## 10. Per-lesson build map

| Lesson | Build | Minimum parts |
|---|---|---|
| 1 | Breadboard | Resistors, LED, 5 V source |
| 2 | Breadboard | R, C, L, generator, scope |
| 3 | Simulation | Optional: a narrow PCB trace and a current source |
| 6 | Breadboard/perfboard | Relay module, BJT/MOSFET, flyback diode, 12 V load |
| 11 | Perfboard | Fuse, TVS, P-MOSFET, bulk caps, terminals |
| 12 | Breadboard | AMS1117/LM317, capacitors, load resistors |
| 14 | Dev board | STM32F411E-DISCO or Blue Pill, ST-Link, crystal, reset, decoupling |
| 19 | Breadboard | EEPROM/sensor module, pull-ups, level shifter, logic analyzer |
| 20 | Perfboard or integration board | Current-limited supply, test points, near-field probe |
| Integration board | Perfboard or PCB | MCU carrier, power/protection, protected I/O, sensor/actuator, debug |

---

## 11. Sourcing map

### 11.1 Global and China

- **LCSC** — passives, common ICs, connectors. Good for one consolidated order; check shipping and customs.
- **AliExpress** — modules, kits, dev boards, logic analyzers. Cheap but slow; buy two of critical items and choose stores with real photos and high ratings.
- **Taobao via an agent** — often the widest module selection and lowest price, if you can use an agent.

### 11.2 Regional and local examples

Verify current stock and shipping before ordering; shops change.

- **Global/China** — LCSC for passives and common ICs; AliExpress for modules, kits, dev boards, and logic analyzers. Choose stores with real photos and high ratings; buy two of critical items.
- **Regional marketplaces** — Look for established regional electronics marketplaces with seller ratings and real product photos. Consolidate orders to save on shipping and customs.
- **Local buying** — Buy passives, connectors, wire, and enclosures locally; they are bulky and cheap. ICs and modules are usually better from one consolidated online order. University labs, makerspaces, and local repair shops may have salvageable heatsinks, connectors, transformers, and enclosures — do not salvage safety-critical parts.

### 11.3 Local buying strategy

- Buy passives, connectors, wire, and enclosures locally; they are bulky and cheap.
- Buy ICs and modules from one online order to save shipping.
- Ask local repair shops for salvage: heatsinks, connectors, transformers, enclosures, old power supplies. Do not salvage safety-critical parts.
- University labs and makerspaces often sell or give away excess components.
- If a part is urgent, buy one locally at 1.5–3× the online price rather than waiting three weeks.

---

## 12. Later — when the goal expands

Buy only when a project or lesson requires it.

| Goal | Add lessons | Parts to add then |
|---|---|---|
| Switched-mode supplies | 13 | LM2596/XL4015/MT3608 modules, power inductors, Schottky diodes, low-ESR capacitors |
| ADC and sensors | 15–17 | ADS1115, INA219, HX711 + load cell, shunts, precision resistors |
| Relays and gate drive | 18 | Gate resistors, gate driver, power MOSFETs, Zeners, TVS |
| Isolation and motors | 21–28 | B0505S, optocouplers, isolated amplifiers, motor drivers, motors, encoders, 12–24 V supply |
| Industrial communications | 29–33 | RS-485 and CAN modules, termination, USB-UART, Ethernet module |
| PCB, SI, and EMC | 4, 5, 8, 9, 10 | 4-layer PCB, coax/BNC, controlled-impedance test board, near-field probe, EMC pre-scan |
| USB-C controller capstone | 20, 32, 35 | STM32F411CEU6 (or known-good F411 board), USB-C 16-pin receptacle, USBLC6-2SC6, AP2112K-3.3, TPS2116, SSD1306 128×64 I²C OLED module, EC11 clickable encoder, tactile buttons, crystal/load caps, 4-layer PCB |

The full course map in `../lessons/EMBEDDED_PLAN.md` remains the authority for those goals.

---

## 13. Shopping checklist

### Wave 1

- [ ] Breadboards, jumpers, perfboard, headers, wire
- [ ] Resistor, capacitor, inductor kits
- [ ] Diode, transistor, MOSFET assortment
- [ ] TL431, LM317, 7805, AMS1117
- [ ] Relay module, switches, 5 V/12 V adapters
- [ ] MCU module (or use the Discovery board), ST-Link, USB-UART
- [ ] EEPROM/sensor modules, level shifter, pull-ups, series resistors
- [ ] Fuses, TVS, P-MOSFET, bulk caps
- [ ] Component tester, logic analyzer, BNC cables/terminators
- [ ] Solder, flux, wick, hand tools

### Wave 2

- [ ] Board substrate (perfboard or 2-layer PCB)
- [ ] Connectors, headers, test points
- [ ] Board power/protection parts
- [ ] Sensor and actuator
- [ ] SWD/UART headers, reset/boot
