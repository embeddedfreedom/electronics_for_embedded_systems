# Embedded Audit — Lessons 1–20 Practicality and Sourcing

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


**Prepared:** 2026-12-08
**Scope:** the parts, modules, and instruments needed to build Lessons 1–20 of the embedded track, plus the firmware-boundary kit in `netlist/BOM.md`.
**Status:** a learning-kit sourcing audit, not a production qualification.

This file is deliberately separate from `netlist/BOM.md`. The BOM is the buying guide for the nine-lesson firmware path (1, 2, 3, 6, 11, 12, 14, 19, 20). This audit covers all twenty lessons, flags lifecycle and counterfeit risk, and records what must not be substituted. Do not rewrite the BOM from this file; if a BOM revision is wanted later, do it as a separate change.

---

## 1. Scope and method

### 1.1 What was audited

- Every part type needed by the Lesson 1–20 builds, and every real part named in the lesson text and in `netlist/BOM.md`. The `embedded_sim` benches use teaching models, not vendor parts, so they are not sourcing targets.
- The minimum build for each lesson: breadboard, perfboard, dev board, module, or simulation-only.
- The two-wave kit and the “Later” list in `netlist/BOM.md`.
- The practical substitutes that a buyer in Asia can actually get, rather than the exact Western part number.

### 1.2 Source channels checked

The audit assumes these channels, in roughly this order:

| Channel | Best for | Caveat |
|---|---|---|
| LCSC | Passives, common ICs, connectors, some modules | One consolidated order; check shipping and customs |
| Robu.in, Quartz Components, Sunrom, ElectronicsComp | India retail; small quantities; modules | Local price is often 1.5–3× LCSC/AliExpress |
| Mouser India, Digi-Key, Element14 India | Authorized ICs; lifecycle certainty | Higher price and shipping; best for a critical part |
| TechshopBD, RoboticsBD | Bangladesh modules and dev boards | Verify stock and actual photos |
| Digi-Kit, LankaTronics | Pakistan and Sri Lanka local supply | Smaller catalog; verify before ordering |
| AliExpress, Taobao via an agent, Shopee, Lazada | Modules, kits, dev boards, logic analyzers | Slow; clone risk; buy two or three spares |
| Local markets | Bulky passives, wire, enclosures, heatsinks, connectors | Test before use; do not salvage safety-critical parts |

Prices and stock change. A distributor status can change without a visible notice. Verify the lifecycle at order time, especially for the parts called out below.

### 1.3 What this audit is not

- It is not an EMC, safety, isolation, thermal, or reliability sign-off.
- It does not qualify a part for production. A production board needs the manufacturer’s datasheet, a PCN check, an authorized source, and a test plan.
- It does not replace the bench checkpoints in `embedded_sim/README.md`. A part can be genuine and still be the wrong grade for the lesson.
- It does not change `netlist/BOM.md`. Recommendations live here.

### 1.4 Status key

| Status | Meaning in this audit |
|---|---|
| Active | Current production; buy from a reputable source. |
| NRND | Not recommended for new designs; may still be available. |
| Obsolete / EOL | Do not design in; buy only to repair a legacy board. |
| Clone-prone | A legitimate part exists, but fakes or re-marked parts are common. |
| Generic | Many fabs make it; behavior varies. Verify the actual part. |
| Module risk | The IC may be fine, but the assembled module is the weak point. |

---

## 2. Executive findings

### 2.1 Safe to buy now

These are jellybean or well-supported parts with low lifecycle risk:

- 1/4 W 1% metal-film resistors, ceramic capacitors, electrolytics from a known brand, 100 µH/1 mH inductors, 10 kΩ potentiometers.
- 1N4148, 1N4007, 1N5819/SS34, 3.3/5.1/12/24 V Zeners, LEDs.
- BC547, BC557, 2N7000/BSS138, AO3400, IRF540N (with a 10 V gate, not 3.3 V).
- LM358, LM393, TL431, LM317, 7805, 74HC14.
- 24C02/24C256 EEPROMs from Microchip or a reputable module shop.
- SMBJ5.0A, SMBJ12A, and SMBJ33A TVS diodes from Littelfuse, Bourns, or Diodes. Use SMBJ24A only where a 24 V standoff actually fits the rail.
- STM32F411E-DISCO (already owned), a genuine ST-Link V3 mini, a CP2102N USB-UART.
- Fuses, polyfuses, NTCs, relays, terminal blocks, headers, and passives.

### 2.2 Replace or re-source before a new design

| Legacy part | Why | Use instead |
|---|---|---|
| MPU6050 | Obsolete; TDK InvenSense PCN; last-time-ship Dec 2024 | ICM-42670-P, BMI270, LSM6DS3 |
| SP3485 / MAX3485 | Obsolete 3.3 V RS-485 transceivers; clone-heavy | SN65HVD72, SN65HVD75, THVD1450 (3.3 V); SN65HVD3082E (5 V) |
| LM2596 | NRND/legacy non-synchronous buck; fake modules common | MP1584, MP2315, TPS5430 buck module |
| IR2110 | NRND/EOL; clone risk; 3.3 V input compatibility varies | IRS21844, LM5109B, UCC27714 |
| IRLZ44N | NRND/EOL; frequently counterfeit | IRF3708, IRL540N; AO3400 for small loads |
| A4988 | Legacy and clone-heavy; no stall detection | TMC2209 (DRV8825 only as a fallback) |
| AMS1117-3.3 | Active, but a generic clone target; dropout and stability vary | ME6211, AP2112K, HT7333, TLV702 |
| STM32F103C8T6 Blue Pill | Active die, but clone boards vary in flash, USB, and reset | STM32F411E-DISCO, Nucleo-F411RE, Black Pill F411 |
| ST-Link V2 clone | Firmware, target voltage, and SWO support vary | Genuine ST-Link V3 mini, or a verified V2 |
| BME280 module | Active, but frequently a BMP280 or a re-marked die | BME280 from an authorized source; BMP280 only if humidity is not needed |

### 2.3 Buy from an authorized source, or buy spares

These are legitimate parts with a real counterfeit or module-level risk:

- BME280, MPU6050, ICM-42670-P, BMI270, LSM6DS3 sensor modules.
- IRLZ44N, IRF540N, AO3400, IRF9540N power MOSFETs.
- AMS1117-3.3, LM2596 modules, TL431, 24C02/24C256 EEPROMs.
- STM32F103 Blue Pill, ST-Link V2, CH340/CP2102 USB-UART modules.
- 5 V relay modules, HX711 modules, logic analyzers, component testers.
- Electrolytic capacitors from unknown brands.

Buy two or three spares of any critical IC or module. A fake part can cost a week of debugging, and the lesson is about the circuit, not about proving a counterfeit.

### 2.4 The main kit gaps

1. **Lesson 20 needs a current probe or a shunt.** The BOM has a current-sense resistor or jumper for the integration board, but not a lab current probe or a 0.1 Ω current-sense shunt for the bring-up bench. Add one.
2. **The 24 V input needs a 33 V-class TVS.** `SMBJ24A` is a 24 V standoff part; a nominal 24 V supply with tolerance and a transient needs `SMBJ33A` or a part with enough margin.
3. **The BOM’s sensor choice is legacy.** `BME280 or MPU6050` should become `BME280 from an authorized source, or ICM-42670-P/BMI270/LSM6DS3` for a new build.
4. **The BOM’s $100–170 is a nine-lesson parts budget, not a full 1–20 budget.** The optional lessons add parts (BNC, crystals, SMPS module, ADS1115/HX711/INA219, gate driver, TVS) that are mostly in the “Later” list.
5. **The BOM does not include a spare module set.** Add one or two spares beyond the two sensor modules and two USB-UARTs, plus a spare relay and MCU board.

### 2.5 Do not substitute — short list

The full table is in section 5. The high-cost mistakes are: a 1N4007 for a 1N4148 in a signal or clamp path, an IRF540N for an IRLZ44N at a 3.3 V gate, a silicon rectifier for a Schottky in a low-Vf flyback, a 5 V LDO or 5 V transceiver on a 3.3 V rail, a generic op-amp for a 48 V high-side current sense, a BMP280 for a BME280 when humidity is required, and a 120 Ω CAN termination at every node instead of the two physical ends.

---

## 3. Per-lesson 1–20 table

The “Build” column follows the lesson and the BOM build map. “Key parts” are the parts that determine whether the bench works, not every resistor on the board. “Asia source” is the practical channel, not a promise of stock.

| Lesson | Build | Key parts | Lifecycle status | Asia source | Practical substitute | Do not substitute |
|---|---|---|---|---|---|---|
| 1 | Breadboard | 220 Ω, LED, 10 k/3 k divider, 3.3 V/5 V source | Active jellybean | LCSC, Robu, local | Any 1/4 W 1% resistor; any 2 mA LED | Do not reuse a 5 V LED resistor at 3.3 V without recalculating; do not use a 1N4007 as a signal clamp |
| 2 | Breadboard | 1 kΩ, 100 nF, 100 µH/1 mH, generator, scope | Active | LCSC, Robu | Any C0G/X7R 100 nF; any 100 µH inductor | Do not use an electrolytic for the 100 nF high-frequency bench; do not trust a generic inductor’s saturation current |
| 3 | Simulation | Optional 2-layer test board, 0 Ω links, current source | Simulation-first | JLCPCB/PCBWay, LCSC | Simulate; use a heavy-copper test coupon | Do not use a thin 1 oz trace for a 2 A/10 A drop test without derating |
| 4 | Breadboard/bench | 50 Ω coax, BNC, 50 Ω terminators, 10/50 Ω, 1 ns source | Active | LCSC, local RF shop | 50 Ω feedthrough/SMA; 50 Ω BNC terminator | Do not use 75 Ω video cable or a 75 Ω terminator; do not probe a 1 ns edge with a long ground lead |
| 5 | Breadboard | 8 MHz crystal, 10–22 pF NP0, 32.768 kHz | Active | LCSC, Robu | 8 MHz crystal with the same load capacitance; active oscillator | Do not use a ceramic resonator where ppm or startup matters; do not fit the wrong load capacitors |
| 6 | Breadboard/perfboard | SRD-05VDC-SL-C relay, 2N3904/BC547, 1N4148, IRF540N, IRLZ44N, AO3400 | Relay, 1N4148, IRF540N active; IRLZ44N NRND/EOL | LCSC, Robu, AliExpress module | AO3400/2N7000/BSS138 for small loads; IRF3708/IRL540N for logic-level; opto relay module | Do not use IRF540N at a 3.3 V gate; do not use a fake IRLZ44N; do not use 1N4007 for fast flyback |
| 7 | Breadboard | LM358, LM393, TL431, 1 k/10 k, 100 nF | Active; TL431 clone-prone | LCSC, Robu | MCP6002/TLV2372, LM2903/TLV3201, TL431B/ATL431 | Do not use LM358 as a 3.3 V rail-to-rail precision buffer; do not use an open-collector comparator without a pull-up |
| 8 | Breadboard/perfboard | 10 µF X5R, 4×100 nF X7R, 100 mΩ ESR bulk | Active | LCSC, Mouser | Branded 10 µF 16 V X7R 1206; 100 nF X7R | Do not use unbranded “10 µF” without a DC-bias curve; do not use Y5V for filters; do not assume “low ESR” is always better for an LDO |
| 9 | Simulation/PCB | 50 Ω test board, SMA, via coupon, 50 Ω loads | Active | JLCPCB/PCBWay, LCSC | Simulate; fab impedance coupon | Do not assume a 50 Ω footprint is 50 Ω; do not use 75 Ω connectors |
| 10 | Breadboard/perfboard | SMBJ5.0A/12A/24A, 33 V TVS, ferrite bead, ESD gun | Active | LCSC, Mouser | Littelfuse/Bourns/Diodes TVS; ESD9B for signal pins | Do not use a 1N4007 as an ESD clamp; do not pick a TVS standoff below the maximum rail; do not trust an unmarked “TVS” |
| 11 | Perfboard | 3 A fuse, polyfuse, SMBJ33A, IRF9540N/P-MOS module, 10 Ω NTC, 100 µF/35 V | IRF9540N active but old | LCSC, Robu | Ready-made reverse-polarity P-MOS module; IRF4905/AO-series; Schottky for low current | Do not use a P-MOS without a gate clamp; do not use a fuse below its voltage rating; do not fit SMBJ24A on a 24 V rail without margin |
| 12 | Breadboard | AMS1117-3.3, LM317, 7805, 10 µF, 100 nF, load resistors | AMS1117 clone target; LM317/7805 active | LCSC, Robu | ME6211, AP2112K, HT7333, TLV702; LM317 for adjustable | Do not use a 5 V LDO for 3.3 V; do not use AMS1117 without its output capacitor; do not ignore thermal |
| 13 | Breadboard/module | LM2596 module, XL4015, MT3608, 10/47 µH, SS34, low-ESR caps | LM2596 NRND/legacy; XL4015 active; modules clone-prone | AliExpress, LCSC | MP1584/MP2315/TPS5430 buck module; XL4015 | Do not use a boost module as a buck; do not exceed inductor saturation; do not run LM2596 at high differential without a heatsink |
| 14 | Dev board | STM32F411E-DISCO, Blue Pill F103C8T6, ST-Link V2, 8 MHz, 32.768 kHz, 10 k, 100 nF | F411-DISCO active; Blue Pill/ST-Link clone-prone | Mouser/Digi-Key India, Robu, AliExpress | Nucleo-F411RE, Black Pill F411, genuine ST-Link V3 mini | Do not put a 5 V ST-Link on a 3.3 V target without checking; do not assume a Blue Pill’s flash/USB; do not fit a crystal with the wrong load capacitance |
| 15 | Breadboard | STM32 ADC or ADS1115, 1 k/10 k/100 k, 100 nF, clean source | ADS1115 active | LCSC, Robu | ADS1015, MCP3421, internal ADC | Do not drive a SAR ADC from 100 kΩ; do not use a 5 V ADC/reference without a level check |
| 16 | Breadboard | Load cell, HX711 module, INA333/AD8237, 1 k/100 nF, 10 nF | HX711 active but clone-prone; INA333 active | LCSC, Robu, AliExpress | HX711 module; INA125/ADS1232 | Do not build an instrumentation amp from a generic op-amp and 1% resistors for high CMRR; do not assume an HX711 module is 3.3 V-compatible |
| 17 | Breadboard | 10 mΩ 2 W shunt, INA219, INA240, 1 k/10 nF, 48 V source | INA219/INA240 active | LCSC, Mouser | INA181/INA282/INA226 | Do not use a low-side-only amplifier for an inline shunt; do not use a generic op-amp at 48 V; do not use 1% resistors for a 100 dB difference amplifier |
| 18 | Breadboard | Relay, 12 V coil, low-side gate driver, power MOSFET, 10 Ω gate, 1N4148, 60 V Zener/TVS | Low-side driver active; IR2110 (reference track) NRND/EOL | LCSC, Mouser | TC4427/MCP1407 for low side; IRS21844/LM5109B/UCC27714 only for a half-bridge | Do not design in IR2110 or a clone; do not omit the bootstrap/charge pump on a high-side stage; do not use 1N4007 for fast flyback; do not use a Zener without a power rating |
| 19 | Breadboard | 24C256, BME280/MPU6050, BSS138 shifter, 2.2 k/4.7 k, 22–100 Ω, logic analyzer | MPU6050 obsolete; BME280 clone-prone; 24C256/BSS138 active | LCSC, Robu, AliExpress | ICM-42670-P/BMI270/LSM6DS3; BME280 from an authorized source; 24LC256 | Do not use BMP280 for BME280 when humidity is required; do not put a 5 V I²C module on 3.3 V without a level check; do not omit pull-ups |
| 20 | Perfboard/integration | Current-limited supply, test points, near-field probe, 0.1 Ω shunt/current probe, DMM/scope | Active | LCSC, Robu, local | DIY coax loop; 0.1 Ω shunt + DMM; USB power monitor | Do not run bring-up without a current limit; do not use a long scope ground lead; do not treat a near-field probe as calibrated EMC evidence |

### 3.1 Notes on the table

- Lessons 3 and 9 are simulation-first. If you build them, the test board and the connectors are the parts to buy; do not buy a precision network analyzer for a learning bench.
- Lessons 4, 5, 7, 8, 10, 13, and 15–18 are not part of the nine-lesson build path. Some of their parts are already in Wave 1 (crystals, op-amps, TVS, capacitors); others are in the BOM’s “Later” list or must be added. Do not treat the $100–170 BOM total as covering them.
- Lesson 6’s relay coil is 12 V in the lesson example, while the BOM’s relay module is 5 V. Choose one coil voltage and size the transistor base resistor for that coil; do not mix the 5 V module with a 12 V coil calculation.
- Lesson 11’s 24 V input chain is a system example, not a production-protection design. It still needs a fuse, TVS, reverse-polarity device, inrush limiter, and bulk capacitor; the lesson explains the order and the ratings.
- Lesson 14 is the one lesson where the dev board is the build. Do not rebuild the minimum system on a breadboard just to prove you can; the point is to read and verify it.
- Lesson 20 needs a current-limited supply and a current probe or shunt. The BOM’s integration-board current-sense resistor is not a lab current probe.

---

## 4. Part-level notes

### 4.1 Obsolete, NRND, and end-of-life

**MPU6050 — obsolete.** TDK InvenSense issued a PCN with a last-time-ship date in December 2024. Do not design it into a new board. Use the **ICM-42670-P** (6-axis, SPI/I²C, low power), **BMI270** (6-axis, SPI/I²C), or **LSM6DS3** (6-axis, SPI/I²C). Keep the MPU6050 only to support a legacy board. If you buy a module, expect a clone die; read `WHO_AM_I` and run the self-test, but a clone can return the right ID and still fail the dynamics.

**BME280 — active but heavily cloned.** The common failure is a BMP280 (pressure only) sold as a BME280. Read the chip ID: **BME280 = 0x60**, **BMP280 = 0x58**, **BME680 = 0x61**. The BME680 is not a drop-in BME280; it adds a gas sensor and has a different driver. Buy the BME280 from LCSC, Mouser, Digi-Key, or a reputable module shop. If humidity is not required, a BMP280 is a legitimate, cheaper choice. If humidity is required, verify the ID and the humidity reading before trusting the module.

**SP3485 / MAX3485 — obsolete.** These 3.3 V RS-485 transceivers are widely cloned and no longer the right design choice. Use **SN65HVD72** (3.3 V, 250 kbps, 1/8 unit load), **SN65HVD75** (3.3 V, 20 Mbps), **THVD1450** (3.3 V, 50 Mbps), or **SN65HVD3082E** (5 V, 200 kbps) for a 5 V bus. The MAX485 is a 5 V part; it is not a 3.3 V substitute without a level check. Do not design in SP3485/MAX3485.

**LM2596 — NRND/legacy.** The LM2596 is an old non-synchronous buck, and many modules use remarked or fake ICs and undersized inductors. For learning, an **MP1584**, **MP2315**, or **TPS5430** module is a better buck. Do not substitute a boost module (MT3608) for a buck; the topology and the feedback network are different. If you use an LM2596 module, check the input/output differential, the inductor temperature, and the output ripple at the actual load.

**IR2110 — NRND/EOL.** The IR2110 is a classic high-side/low-side driver, but it is NRND/EOL and heavily cloned. Use **IRS21844**, **LM5109B**, or **UCC27714** for a new design. Do not use a high-side driver without a bootstrap diode/capacitor or a charge pump. Check the negative transient rating and the dead time; the reference track’s 300 ns dead-time bench shows why the dead time is not optional.

**IRLZ44N — NRND/EOL and counterfeit-prone.** The logic-level TO-220 is a common fake. Verify Rds(on) at 10 V gate and 1 A (about 25–30 mΩ for a genuine part) and at 4.5–5 V; a fake often has much higher Rds(on) and a different die. For small loads use **AO3400** or **BSS138**; for a logic-level TO-220 use **IRF3708** or **IRL540N**. Do not use IRF540N at a 3.3 V gate; it is not logic-level.

**A4988 — legacy/clone-heavy.** If a stepper is in scope, the **TMC2209** is the current choice; A4988 modules are widely cloned and have no stall detection. Do not set Vref without checking the module’s sense resistor. This is outside 1–20 but appears in the BOM’s “Later” list; keep it out of a new design.

### 4.2 Clone-prone and module-level risk

**AMS1117-3.3 — active but a clone target.** The generic three-terminal LDO is made by many fabs with different dice, dropout, and stability. Check dropout at the actual load, the output-capacitor requirement, and the thermal rise. **ME6211**, **AP2112K**, **HT7333**, and **TLV702** are practical alternatives. LM317 is fine for a bench but has a higher dropout. Do not use a 5 V LDO for a 3.3 V rail, and do not assume a ceramic output capacitor is stable with every AMS1117 clone.

**STM32F103C8T6 Blue Pill and ST-Link V2 — clone variability.** Blue Pill clones vary in flash size (64 KB vs 128 KB die), USB pull-up, reset circuit, and bootloader; ST-Link V2 clones vary in firmware, target voltage, and SWO support. The **STM32F411E-DISCO** you already own is the safer reference board; a **Nucleo-F411RE** or a genuine **ST-Link V3 mini** is the safer debug tool. Check the target voltage with a DMM before connecting, and read the flash size/unique ID in CubeProgrammer or OpenOCD. Do not assume a clone’s 3.3 V pin is 3.3 V, or that its flash is the marked size.

**BME280, MPU6050, relay, and USB-UART modules — module-level counterfeit risk.** Buy two or three spares of any critical module. A fake relay module may have a smaller contact or a missing flyback diode; a fake USB-UART may have a 5 V TTL output or a counterfeit CH340; a fake sensor may be a different die. Test each module before it goes into a build.

**24C02/24C256 EEPROMs.** Active, but clones may have a different page size, write cycle, or address. Use **24LC256** or **AT24C256** from Microchip or a reputable source, and test the page write and the I²C address. Do not assume a 24C02 and a 24C256 are interchangeable in firmware.

**TL431.** Active, but clone-prone. Check 2.495 V and the dynamic resistance. For a 0.5% or better reference use **TL431B** or **ATL431**, or a dedicated reference such as **LM4040** or **REF3033**. Do not use a generic TL431 as a precision ADC reference without calibration.

**HX711 and INA219 modules.** The ICs are active, but the modules are clone-prone. The HX711 module’s excitation voltage, gain resistor, and 3.3 V compatibility vary; the INA219 module’s shunt and address jumpers vary. Check the actual shunt value and the bus voltage rating. For a new design, the **INA226** or **INA240** is a better current-sense choice than a generic INA219 module.

**Logic analyzer and component tester.** The 24 MHz 8-channel analyzer is fine for I²C/SPI/UART; check its input voltage limit and use PulseView. The LCR-T4/M328 tester is good for pinout, hFE, and rough ESR, not for precision. Do not use either as a calibration instrument.

### 4.3 Active but often misused

**IRF540N.** Active, but not logic-level. It is fine at a 10 V gate, not at 3.3 V. If the gate drive is 3.3 V, use a logic-level FET. It is also counterfeit-prone; check Rds(on).

**IRF9540N.** Active but old. P-channel reverse-polarity protection needs a gate clamp (for example a 15 V Zener) and a check of Vgs max at 24 V input. A ready-made P-MOS module or an **IRF4905**/AO-series part is a better choice. Do not use a P-MOS whose Vgs max is below the input voltage.

**LM358 and LM393.** Active, but not rail-to-rail. LM358 is fine for a slow 5 V/12 V bench; at 3.3 V its output cannot swing to the rail and its input common-mode is not the full rail. Use **MCP6002** or **TLV2372** for a 3.3 V rail-to-rail op-amp, and **LM2903** or **TLV3201** for a 3.3 V comparator. An open-collector comparator needs a pull-up and a check of the logic threshold.

**1N4148, 1N4007, 1N5819, SS34.** All active. The 1N4148 is a small-signal diode, not a relay/flyback power diode. The 1N4007 is a slow rectifier with high capacitance, not a signal clamp or a fast flyback. The 1N5819/SS34 are Schottky, with lower Vf but higher leakage and a 40 V class limit. Match the diode to the current, voltage, and speed.

**SMBJ24A on a 24 V rail.** Standoff 24 V leaves little margin for a nominal 24 V supply with tolerance and transients. Use **SMBJ33A** for a 24 V input; use SMBJ5.0A for 5 V and SMBJ12A for 12 V, and check the clamp voltage against the downstream absolute maximum.

**10 Ω NTC.** A 10 Ω NTC limits inrush but drops voltage and dissipates power at steady state. Check the steady-state current and the thermal derating; for a 24 V/1 A input, a 10 Ω part may be too large. An active hot-swap or a smaller NTC may be better.

**BSS138 level shifter.** Active. The common 4-channel module works for 100 kHz/400 kHz I²C, but the rise time and the pull-ups matter; it is not a general high-speed SPI translator. For SPI use a proper direction-controlled translator or check the edge rate. Do not use a bare BSS138 module with 5 V on the low side.

**CH340/CP2102 USB-UART.** Active, clone-prone. Check whether the TTL side is 3.3 V or 5 V; a 5 V TTL output into a 3.3 V MCU can damage the pin. **CP2102N** is a safer genuine part; CH340 is fine for a bench but needs the right driver. Loopback test at the chosen baud.

**Relay module.** Active, module-level risk. Check coil voltage, coil resistance, contact rating, optocoupler, flyback diode, and whether the input is active-high or active-low. A “5 V relay module” may draw about 70 mA per channel; do not drive it from a GPIO without a transistor or a module input resistor.

---

## 5. Do not substitute

| Do not substitute | For | Why | Use instead |
|---|---|---|---|
| 1N4007 | 1N4148 in a signal, clamp, or fast flyback path | Slow recovery, high capacitance, higher Vf | 1N4148 for signal; SS34/1N5819 for a low-Vf flyback |
| IRF540N | IRLZ44N at a 3.3 V gate | IRF540N is not logic-level; it may not fully enhance | IRF3708, IRL540N, or AO3400 for small loads |
| Silicon rectifier | Schottky in a flyback where low Vf matters | Higher loss and slower recovery | SS34, 1N5819, or the specified Schottky |
| 5 V LDO | 3.3 V LDO | Overvoltage on the 3.3 V rail | AMS1117-3.3, ME6211, AP2112K, HT7333 |
| 5 V transceiver | 3.3 V logic without a level check | The RXD output can drive 5 V into the MCU, and the logic inputs may not accept 3.3 V | SN65HVD72/75 or THVD1450 for 3.3 V; level-shift a 5 V part |
| Generic op-amp | High-side current-sense amplifier at 48 V | Common-mode range and CMRR are inadequate | INA240, INA282, INA181 |
| BMP280 | BME280 when humidity is required | BMP280 has no humidity sensor | BME280 from an authorized source |
| 120 Ω CAN termination at every node | Two physical ends only | Parallel termination overloads the bus and lowers the differential signal | 120 Ω at each of the two physical ends |
| Ceramic resonator | Crystal where ppm or startup matters | Wider tolerance and poorer stability | Crystal with the correct load capacitance |
| 75 Ω video cable or terminator | 50 Ω coax/terminator | Reflections and a mismatched load | 50 Ω coax, BNC, and terminator |
| Boost module | Buck module | Wrong topology; output cannot be regulated below the input | MP1584/MP2315/TPS5430 buck module |
| Electrolytic | 100 nF ceramic for high-frequency decoupling | ESR and ESL dominate at high frequency | 100 nF X7R/C0G ceramic |
| 1N4007 | TVS or ESD clamp | Too slow; the pin sees the transient first | SMBJ series TVS or an ESD diode |
| AMS1117 clone | A low-noise analog rail | Dropout, noise, and stability vary | ME6211, TLV702, or an LDO with a noise specification |
| 5 V relay module directly from a 3.3 V GPIO | A transistor/opto driver | The GPIO may not source enough current, and the module may back-feed | Transistor or opto-isolated relay module |
| 24C02 | 24C256 in firmware that expects 32 KB | Different page size and address space | The exact EEPROM type the firmware expects |

---

## 6. Counterfeit checks

Test critical parts on arrival. These checks are quick and catch the common failures.

| Part | Check | Pass look |
|---|---|---|
| Power MOSFET | Apply 10 V gate, 1 A drain-source, measure Vds; Rds = Vds / 1 A | Close to datasheet; IRLZ44N about 25–30 mΩ at 10 V; AO3400 about 30–50 mΩ at 4.5 V |
| Logic-level MOSFET | Repeat at 3.3–4.5 V gate | Rds(on) is still low; a non-logic FET is much higher |
| BJT | Component tester pinout and hFE | Matches the expected pinout; BC547 is C-B-E, 2N3904 is E-B-C |
| Op-amp | Unity buffer, input at ground, measure output offset | A few mV for LM358; tens of mV is suspect |
| Comparator | Sweep the input across the threshold; check the output with a pull-up | Clean toggle; no oscillation; hysteresis if designed |
| LDO | Measure output at no load and at the rated load; check with the specified output capacitor | Stable voltage; no oscillation; dropout close to the datasheet |
| TL431 | Measure the reference output with a DMM | About 2.495 V; adjust and check the dynamic resistance |
| Electrolytic | Component tester ESR and capacitance | Low ESR for a new low-ESR type; high ESR or low capacitance means reject |
| Crystal | Crystal tester or an MCU oscillator; check the marked frequency | Oscillates at the marked frequency; startup is reliable |
| TVS | Clamp test at a rated surge current; check the standoff voltage | Clamp close to the datasheet; standoff above the maximum rail |
| Relay | Measure coil resistance and contact resistance; pull-in and release | Coil close to the marked value; contacts close cleanly; no welded contact |
| Sensor module | Read the chip ID | BME280 0x60, BMP280 0x58, BME680 0x61; MPU6050 0x68; compare the humidity/pressure reading |
| STM32 board | Read flash size and unique ID in CubeProgrammer/OpenOCD; check the 3.3 V rail | Flash size matches the marking; unique ID is readable; the board enumerates as expected |
| USB-UART | Loopback at the chosen baud; measure the TTL high level | Data returns; high level is 3.3 V for a 3.3 V target |
| I²C module | Check pull-ups and the logic level; scan the bus | Pull-ups to the correct rail; the device responds at the expected address |
| Logic analyzer | Check the input voltage limit; capture a known square wave | Correct capture at the expected voltage; no clipping |

Buy two or three spares of any critical IC or module. If a part fails a check, do not “make it work” in a lesson; replace it.

---

## 7. Cost and sourcing

### 7.1 What the BOM total covers

The BOM’s **$100–170** is plausible as a parts subtotal for the nine-lesson firmware path:

- Wave 1 core kit: $70–110.
- Wave 2 integration board: $30–60.
- Shipping, customs, and spares: 20–40% on top.

The BOM table’s total is the parts subtotal; it does not add the shipping row. Plan on about **$120–240 landed** for the nine-lesson path, depending on the wave and the spares. This is a planning range, not a quote.

It is not a quote for all twenty lessons. The optional lessons add:

- BNC coax, 50 Ω terminators, and a fast pulse source for Lesson 4.
- Crystals and load capacitors for Lesson 5.
- An SMPS module, inductors, Schottky diodes, and low-ESR capacitors for Lesson 13.
- An ADS1115-class ADC, a load cell and HX711, a current-sense amplifier and shunt, and a gate driver for Lessons 15–18.
- A current probe or shunt, test points, and a near-field probe for Lesson 20.

A realistic all-twenty learning budget is about **$150–260 before shipping**, or **$180–360 landed**, depending on how many modules you already own and how many spares you buy. Treat that as a planning range, not a quote.

### 7.2 Sourcing strategy

1. **Consolidate the ICs and passives.** One LCSC order for resistors, capacitors, diodes, transistors, ICs, and connectors. Check the shipping and customs threshold before adding a second order.
2. **Buy modules from one marketplace seller.** AliExpress/Taobao/Shopee/Lazada modules are cheap but slow; choose a store with real photos, a high rating, and a return policy. Buy two of the sensor, USB-UART, and relay modules.
3. **Buy critical parts from an authorized distributor.** The STM32 board, the ST-Link, the BME280, the current-sense amplifier, and the gate driver are worth the Mouser/Digi-Key/Element14 premium.
4. **Buy bulky and cheap locally.** Wire, headers, perfboard, enclosures, terminal blocks, and heatsinks are not worth international shipping.
5. **Expect 20–40% in shipping and customs.** Local retail is often 1.5–3× the online price. If a part is urgent, buy one locally rather than waiting three weeks.
6. **Do not salvage safety-critical parts.** Salvage heatsinks, connectors, transformers, and enclosures; do not salvage fuses, TVS diodes, electrolytics, or isolation parts.

### 7.3 Missing from the BOM

- **Lesson 20 current probe or shunt.** Add a 0.1 Ω 1% current-sense shunt, a current probe, or a USB power monitor. The BOM’s integration-board current-sense resistor is not a lab instrument.
- **SMBJ33A for the 24 V input.** The BOM lists SMBJ24A; the 24 V lesson chain needs a 33 V-class standoff.
- **A spare sensor and USB-UART.** The BOM buys two sensor modules and two USB-UARTs; for a build, add one more of each as a spare.
- **A genuine ST-Link or a verified clone.** The BOM’s “ST-Link V2 clone” is a debugging risk; budget for a genuine V3 mini if the clone misbehaves.
- **A 50 Ω BNC terminator set.** The BOM mentions terminators; make sure the set includes both a feedthrough and a load, not just a T-piece.

### 7.4 What not to buy for 1–20

Do not buy the reference-track parts (isolators, isolated DC-DC modules, motor drivers, RS-485/CAN transceivers, encoders) for Lessons 1–20. They are listed in `EMBEDDED_REFERENCE_21-33.md` and belong to a later project. Do not buy a 4-layer PCB, an EMC pre-scan, or a controlled-impedance test board for the core lessons; the lessons explain them, but the bench does not require them.

---

## 8. Verdict

**Lessons 1–20 are buildable and worth building as-is for learning.** The core kit is small, the benches are validated, and the parts are common. The main practical risks are not the circuit theory; they are the legacy parts, the clone modules, and the missing current probe.

For a new production board, replace the obsolete and NRND parts before you freeze the schematic:

- MPU6050 → ICM-42670-P, BMI270, or LSM6DS3.
- SP3485/MAX3485 → SN65HVD72/SN65HVD75/THVD1450, or SN65HVD3082E for 5 V.
- LM2596 → MP1584, MP2315, or TPS5430 buck.
- IR2110 → IRS21844, LM5109B, or UCC27714.
- IRLZ44N → IRF3708 or IRL540N; AO3400 for small loads.
- A4988 → TMC2209.
- AMS1117-3.3 → ME6211, AP2112K, or HT7333 after a stability and thermal check.
- STM32F103 Blue Pill → STM32F411E-DISCO or Nucleo-F411RE.
- BME280 → buy from an authorized source, or use BMP280 only if humidity is not required.

This audit does not certify EMC, isolation, thermal, or safety. The lesson models and benches are teaching tools, not production sign-off. Use the datasheet and a reviewer for a real board.
