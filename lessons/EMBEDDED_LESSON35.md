# Embedded Lesson 35 — Capstone: USB-C Powered STM32F411CEU6 Handheld Controller Board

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


**Reference:** Lessons 1, 2, 3, 5, 8, 10, 11, 12, 14, 15, 19, 20, 26, 32, 33, and 34; USB 2.0 and USB Type-C specifications; STM32F411CEU6 and STM32F411xC/xE datasheets and reference manual (RM0383); ST application notes AN4488 (hardware development), AN2867 (oscillator design), AN2606 (system bootloader), and AN4879 (USB hardware/PCB guidelines); AP2112K, TPS2116, USBLC6-2SC6, SSD1306, EC11-style encoder, and USB-C receptacle datasheets; USB Type-C cable/connector and ESD application notes.

**Why this lesson:** the course has built individual blocks—power entry, LDO, MCU minimum system, I²C, ESD, USB, buttons, encoders, and layout—but a board is not a pile of blocks. A handheld controller board has to survive USB plug/unplug and a debugger that may also try to supply 3.3 V; it has to enumerate as a full-speed USB device with the correct 1.5 kΩ D+ pull-up; it has to show a readable OLED while a clickable encoder and three buttons feel responsive; and it has to be built on a 4-layer stackup where the USB pair really is 90 Ω and the ground return under the crystal and USB pair is never broken. This capstone ties all of those pieces together on an 80 × 55 mm, 1.6 mm, 4-layer STM32F411CEU6 board. Five validated benches anchor the power ORing and switchover, USB-C CC and D+ attach, USB 5 V → 3.3 V LDO and PTC drop, OLED I²C pull-up rise time, and encoder/button RC filtering. The rest is the board architecture, schematic, stackup, floorplan, firmware contract, bring-up plan, and fault-injection matrix that turn those blocks into one buildable design.

---

## 1. Concept

### 1.1 Requirements and architecture

The reference design is a compact USB-C powered STM32F411CEU6 handheld controller: a small I²C OLED at the top of the board, a clickable quadrature encoder below it, two user buttons to the left of the encoder, one user button to the right, and a 4-pin SWD debug/power header. It is a teaching and bring-up board, not a product enclosure design; the mechanical size, connector placement, and protection values are design targets that must be checked against the actual parts, cable, debug probe, and firmware.

| Item | Target | Design note |
|---|---|---|
| MCU | STM32F411CEU6, UFQFPN48 (7 × 7 mm, exposed pad) | 100 MHz Cortex-M4F with FPU/DSP, 512 KB flash, 128 KB SRAM, USB OTG FS device, ADC1, I²C1, TIM3; 84 MHz SYSCLK + 48 MHz USB from 8 MHz HSE |
| Power input | USB-C 5 V sink, default USB power | No USB-PD; independent 5.1 kΩ Rd on CC1 and CC2 |
| USB data | USB 2.0 full-speed device (12 Mbps) | 22 Ω series on D+/D−, 1.5 kΩ D+ pull-up to 3.3 V (external footprint; see F411 internal pull-up note), 90 Ω differential routing |
| Onboard regulator | AP2112K-3.3, 600 mA, SOT-23-5 | Low-dropout linear regulator with ceramic-compatible output capacitor |
| Debug power ORing | TPS2116 automatic power mux, 1.6–5.5 V, 2.5 A, 40 mΩ | Automatic higher-voltage selection; reverse-current blocking; no back-feed between USB and SWD |
| SWD header | 4-pin, 2.54 mm: 3V3, SWDIO, SWCLK, GND | 3.3 V only; keyed/labeled; series PPTC and ESD protection; PA13/PA14 |
| Display | 0.96 in, 128 × 64, I²C SSD1306 module | 4-pin 2.54 mm header, 3.3 V, address 0x3C (verify module) |
| User input | Clickable EC11-style quadrature encoder + 3 tactile buttons | Encoder below OLED; two buttons left of encoder; one right of encoder |
| Mechanical | 80 × 55 mm board, 1.6 mm FR4, 4 layers | Signal–GND–power–signal stackup; M3 corner mounting holes |
| Board power budget | < 100 mA at 3.3 V | MCU + OLED + LED + pull-ups + quiescent; regulator/PTC sized with margin |
| Debug/bring-up | Test points on VBUS, 3V3, GND, NRST, SWD, I²C, encoder | Current-limited first power-up; SWD and USB separately and together |

```text
                         left board edge
                         ┌───────────────┐
  USB-C receptacle ──────┤ VBUS  D+/D−   │
  5 V sink, CC1/CC2 Rd   │ CC1/CC2, GND  │
                         └───┬───────┬───┘
                             │       │
             TVS + PTC + ESD │       └── USBLC6-2SC6 ── 22 Ω ── PA11/PA12 (USB FS)
                             │
                      AP2112K-3.3 ──► VIN1 ┌─────────────┐
                      (USB 5 V → 3.3 V)    │   TPS2116   │──► 3.3 V board rail
  SWD 3V3 (protected) ────────────────► VIN2 │  power mux  │     (MCU, OLED, UI, pull-ups)
  SWDIO, SWCLK, GND ────────────────────────└─────────────┘
                                                 ▲
                                           ST (open drain) ── optional PB0

  ┌───────────────────────── 80 mm × 55 mm, 4 layers ─────────────────────────┐
  │  SWD header      0.96 in OLED, 128 × 64, I²C (top/upper board)           │
  │  [3V3 SWDIO      ┌──────────────────────────────────────┐                 │
  │   SWCLK GND]     │ GND  VCC  SCL  SDA  (2.54 mm, 4-pin)  │                 │
  │                  └──────────────────────────────────────┘                 │
  │  crystal + MCU             [ clickable quadrature encoder ]              │
  │  STM32F411CEU6             (below the OLED)                               │
  │  USB-C left edge                                                          │
  │  LDO + TPS2116   [BTN1] [BTN2]          [BTN3]                            │
  │  (near USB)       two left of encoder   one right of encoder              │
  │  reset button                                                             │
  │  M3 hole                                                          M3 hole │
  └───────────────────────────────────────────────────────────────────────────┘
```

**What must be true at the end.** USB-only power brings up 3.3 V; SWD-only 3.3 V power brings up 3.3 V; both connected together never back-feed one source into the other; the board enumerates with the correct D+ pull-up and 22 Ω series resistors; the OLED shows readable text on the 2.2 kΩ I²C pull-ups; the encoder counts in the right direction and the three buttons debounce cleanly; and the USB pair is routed as a 90 Ω differential pair over an unbroken ground plane.

### 1.2 Power tree and protection architecture

Power enters at the USB-C receptacle and at the 4-pin SWD header. They are deliberately different voltages and different roles:

- **USB 5 V path.** VBUS from the receptacle is clamped by a 5 V TVS near the connector, then passes through a 500 mA hold-current PPTC (resettable fuse) to the input of the AP2112K-3.3 LDO. A USBLC6-2SC6 ESD array sits at the connector for D+/D− and VBUS. The LDO has 4.7 µF + 100 nF at its input and 10 µF + 100 nF at its output (check the AP2112K datasheet's capacitor requirements; the bench also models 0.1 Ω ESR on the 10 µF output).
- **SWD 3.3 V path.** The debug header accepts 3.3 V only, on the 3V3 pin. A low-resistance 200 mA PPTC limits fault current from the debug probe, a low-capacitance ESD clamp sits at the header, and the protected 3.3 V rail feeds TPS2116 VIN2 through a 1 µF local capacitor. The header is keyed and clearly marked; it is not 5 V tolerant and must never be connected to a 5 V debug supply.
- **Power mux.** TPS2116 is configured for automatic higher-voltage selection (sometimes called ideal-diode/autoswitch mode): MODE is tied to GND and PR1 is tied to GND (the datasheet requires both low for this mode; PR1 high while MODE is low places the device in shutdown). The higher of VIN1 (USB LDO 3.3 V) and VIN2 (SWD 3.3 V) is connected to VOUT. TPS2116 blocks reverse current when VOUT is above either input, uses a typical 40 mΩ pass switch, supports 1.6–5.5 V and up to 2.5 A, and has a typical break-before-make switchover time of 6.2 µs at 3.3 V (8 µs at 5 V) plus low quiescent current. Its ST pin is open drain, pulled low when VIN1 is not in use; it may be routed to PB0 through a 100 kΩ pull-up as an optional status input.
- **3.3 V rail.** TPS2116 VOUT feeds the MCU, OLED header, pull-ups, LED, VBUS-sense divider, and I²C/UI circuits. A 10 µF + 100 nF bulk/ceramic pair sits close to the mux output and the MCU. VDDA is filtered separately from VDD with a ferrite bead or 10 Ω resistor and local 1 µF + 100 nF.
- **No back-feed.** When only USB is present, VIN1 supplies VOUT. When only SWD 3.3 V is present, VIN2 supplies VOUT. When both are present, the higher voltage wins; the other channel's reverse-current blocking keeps it from being charged. The shared ground means the board is not galvanically isolated: the USB host, the debug probe, and the board share ground, which is normal for a bench-powered USB device but must be understood before connecting other grounded equipment.

**Important datasheet-level check.** TPS2116 is a power mux, not a regulator. Its output is approximately the selected input minus the pass-switch drop. Do not connect a 5 V source to the SWD 3V3 pin: TPS2116 would pass up to 5.5 V and the MCU, OLED, and 3.3 V logic would be overstressed. Do not exceed the 5.5 V maximum on either input. Verify the MODE/PR1 truth table, the exact DRL (SOT-23-8) pinout, and the reverse-current/switchover behavior against the latest TI datasheet before layout.

**Alternative ORing options.** Two Schottky diodes or two ideal-diode controllers also prevent back-feed, but they drop more voltage, dissipate more power, and may not coordinate the two sources as cleanly as an integrated power mux. A discrete P-MOSFET ORing pair is possible but needs careful gate drive and reverse-current control. TPS2116 is chosen here because it combines reverse blocking, automatic selection, small package, and low quiescent current in one specified part. The bench in this lesson models the ideal-diode behavior with 40 mΩ switches and does not model every TPS2116 timing detail; see the errata.

### 1.3 USB-C and USB full-speed physical layer

- **Receptacle.** Use a 16-pin USB-C receptacle (USB 2.0, no SuperSpeed pairs). Tie VBUS pins A4/A9/B4/B9 together at the connector; tie GND pins A1/A12/B1/B12 and the shield tabs to the ground plane with short, wide connections and nearby stitching vias. Tie A6 to B6 for D+ and A7 to B7 for D− so the cable works in either orientation. Leave SBU1/SBU2 unconnected unless a specific use is added later.
- **CC sink.** Each configuration-channel pin gets its own 5.1 kΩ, 1% resistor to GND: CC1 (A5) to GND and CC2 (B5) to GND. Do not share one resistor between CC1 and CC2. A 5.1 kΩ Rd on each CC pin tells a USB-C source that this is a power sink (upstream-facing port) and requests default USB power (5 V, up to 500 mA class). This board does not implement USB-PD and does not request higher voltage or current. Add about 10 pF of modeling capacitance on CC in the bench; keep actual CC traces short and away from noisy switching nodes.
- **VBUS protection and sensing.** VBUS at the connector goes to a 5 V TVS and the VBUS pin of the USBLC6-2SC6, then through the 500 mA PPTC to the LDO input. A 100 kΩ / 47 kΩ divider from protected VBUS to PA3 (ADC1_IN3) with 100 nF to GND lets firmware detect USB presence: the divider ratio is 47/(100 + 47) = 0.320, so 5 V becomes 1.60 V and the ADC input stays below 3.3 V even with VBUS transients. The divider draws about 34 µA at 5 V and has a Thevenin resistance of about 32 kΩ (RC ≈ 3.2 ms with 100 nF). The LED on PC13 is a user indicator, not a power indicator.
- **USB full-speed data.** STM32F411CEU6 USB OTG FS uses PA11 (USB_FS_DM, pin 32) and PA12 (USB_FS_DP, pin 33). Place the USBLC6-2SC6 directly at the receptacle. Route D+ (A6/B6) through line 1 (pins 1–6) and D− (A7/B7) through line 2 (pins 3–4); pin 2 goes to GND with a low-inductance via pair and pin 5 to the connector VBUS. From the protected side, put 22 Ω series resistors in each line close to the MCU, and put the 1.5 kΩ pull-up from D+ to 3.3 V at the device side of the series resistors (the bench topology is 3.3 V → 1.5 kΩ → D+ node → 22 Ω → connector/load). The board keeps the specified external 1.5 kΩ D+ pull-up footprint and the 22 Ω series resistors, which are the parts modeled in the bench; the F411's internal FS PHY already handles impedance matching, so the 22 Ω parts are retained as the specified series damping/current-limiting elements. The wrong 10 kΩ pull-up is included in the bench as a failure case because it produces only about 1.98 V on D+ when the host's 15 kΩ pull-down is attached, far below the full-speed idle high level.
- **F411 internal D+ pull-up conflict.** STM32F411CEU6 also integrates a software-controlled USB FS D+ pull-up in its OTG_FS PHY (datasheet RPU 1.5–2.1 kΩ, 1.8 kΩ typical; soft disconnect via `OTG_FS_DCTL.SDIS`). Do not run the internal and external pull-ups in parallel in a real build: a 1.5 kΩ external in parallel with the internal 1.5–2.1 kΩ gives roughly 0.75–0.9 kΩ equivalent, lowers the D+ idle level to about 3.1 V, increases sink current, and is not the specified single 1.5 kΩ pull-up. Keep the external 1.5 kΩ footprint in the schematic/BOM exactly as specified, but at assembly choose one effective pull-up: normally leave the external resistor unpopulated and use the F411 internal pull-up (set `OTG_FS_DCTL.SDIS = 0` when attached), or hold the internal pull-up disconnected (`SDIS = 1`) and fit the external 1.5 kΩ. Measure D+ with the host's 15 kΩ pull-down attached during bring-up and verify the ~3.0 V idle level.

- **Differential routing.** Route D+/D− as a 90 Ω differential pair on L1 over the solid L2 ground plane. Keep the pair short, avoid stubs and layer changes, keep other signals at least 3W away, and match the two lengths to about ±0.15 mm (more than adequate at 12 Mbps; the tight target is good layout discipline). Put the ESD array at the connector and the series resistors near the MCU. Use the fab's controlled-impedance calculator for the actual stackup; the geometry in section 1.5 is a starting point, not a substitute for the fab's field solver.
- **Enumeration.** The board is a bus-powered full-speed device. Full-speed idle has D+ high through the selected effective 1.5 kΩ pull-up, and the host detects attachment by the D+ level. The 22 Ω series resistors limit edge rate and reflections; the ESD array's low capacitance (USBLC6-2SC6) is chosen so it does not ruin the eye at 12 Mbps. Firmware must configure the OTG_FS device peripheral and the 48 MHz USB clock from the 8 MHz HSE before enumeration; with the F411 internal pull-up, OTG_FS soft disconnect (`SDIS`) can detach/re-attach the device in firmware, while an external hard-wired pull-up prevents full soft detach.

### 1.4 MCU minimum system, user interface, and SWD pin map

**STM32F411CEU6 support.** The MCU runs from the 3.3 V rail (VDD 1.7–3.6 V) in a 7 × 7 mm UFQFPN48 package. The exposed pad (pin 49) is the main ground/thermal pad: solder it to the L2 ground plane with a via array under the package. Decouple each VDD pin—24, 36, and 48—with 100 nF placed at the pin, add 4.7–10 µF bulk near the MCU, tie VBAT (pin 1) to 3.3 V with 100 nF, and filter VDDA/VREF+ (pin 9; VSSA/VREF− is pin 8) with a ferrite bead or 10 Ω resistor plus 1 µF and 100 nF. VCAP_1 (pin 22) is the internal core-regulator output: connect a 4.7 µF ceramic capacitor to GND with ESR < 1 Ω, placed immediately at the pin; do not use VCAP_1 as a supply rail, test point, or load. Use an 8 MHz HSE crystal between PH0 (OSC_IN, pin 5) and PH1 (OSC_OUT, pin 6), placed immediately at the pins with the crystal load capacitors to GND and no traces routed under the crystal. Choose the load capacitors from the crystal's specified $C_L$ and the estimated stray capacitance:

$$C_L = \frac{C_1 C_2}{C_1 + C_2} + C_{\text{stray}} \quad\Rightarrow\quad C_1 = C_2 = 2(C_L - C_{\text{stray}})$$

For a crystal with $C_L = 12$ pF and $C_{\text{stray}} \approx 3$ pF, the external capacitors are about 18 pF; for $C_L = 20$ pF they are about 34 pF. Pick the nearest standard C0G/NP0 value and verify the actual crystal's $C_L$ and startup margin. Verify the crystal's ESR, drive level, and startup margin per ST AN2867; do not copy a reference F411 board's crystal value blindly. Keep the crystal ground return and load-cap ground vias short, guard the crystal with ground, and keep the USB pair, clock lines, and I²C lines away from switching or connector-edge noise.

**Reset and boot.** NRST (pin 7) has a 10 kΩ pull-up to 3.3 V and a 100 nF capacitor to GND, plus a tactile reset button to GND near the USB/SWD edge. BOOT0 (pin 44, a dedicated input) has a 10 kΩ pull-down to GND and an optional 2-pin jumper to 3.3 V for the STM32 system bootloader; PB2/BOOT1 (pin 20) has a 10 kΩ pull-down. The F411 ROM bootloader supports USB DFU on the USB-C port with a suitable HSE crystal (verify the exact bootloader interfaces and pins in AN2606), so BOOT0 high plus reset gives a recovery path without a separate programmer; PA9/PA10 test pads can be added for USART1 recovery if desired. Mark the reset button separately from the three user buttons so it cannot be confused with BTN1–BTN3.

**Pin map.** The pin assignment is chosen to keep the USB pair, crystal, I²C, encoder timer inputs, and buttons on convenient pins with no conflicts.

| Function | MCU pin (UFQFPN48) | Board connection | Notes |
|---|---|---|---|
| USB D− | PA11 (pin 32) | 22 Ω → USBLC6-2SC6 → USB-C A7/B7 | USB_FS_DM, full-speed |
| USB D+ | PA12 (pin 33) | 22 Ω → USBLC6-2SC6 → USB-C A6/B6; 1.5 kΩ to 3.3 V | USB_FS_DP; external footprint retained, use one effective pull-up (F411 internal note) |
| SWDIO | PA13 (pin 34) | SWD header pin 2 | 3.3 V domain; no 5 V |
| SWCLK | PA14 (pin 37) | SWD header pin 3 | 3.3 V domain; no 5 V |
| HSE crystal | PH0 / PH1 (pins 5 / 6) | 8 MHz crystal + load caps to GND | OSC_IN / OSC_OUT |
| OLED SCL | PB6 (pin 42) | I²C1_SCL → OLED 4-pin header | 2.2 kΩ pull-up to 3.3 V, verify module |
| OLED SDA | PB7 (pin 43) | I²C1_SDA → OLED 4-pin header | 2.2 kΩ pull-up to 3.3 V, verify module |
| Encoder A | PA6 (pin 16) | EC11 A; 10 kΩ pull-up to 3.3 V, 10 nF to GND | TIM3_CH1; firmware debounce required |
| Encoder B | PA7 (pin 17) | EC11 B; 10 kΩ pull-up to 3.3 V, 10 nF to GND | TIM3_CH2; firmware debounce required |
| Encoder push | PB12 (pin 25) | EC11 switch to GND; 10 kΩ pull-up, 100 nF to GND | Active low; treated as a button |
| Left button 1 | PA0 (pin 10) | BTN1 to GND; 10 kΩ pull-up, 100 nF to GND | Active low; PA0 is a 3.3 V-only TC pin |
| Left button 2 | PA1 (pin 11) | BTN2 to GND; 10 kΩ pull-up, 100 nF to GND | Active low |
| Right button | PA2 (pin 12) | BTN3 to GND; 10 kΩ pull-up, 100 nF to GND | Active low |
| VBUS sense | PA3 (pin 13) | 100 kΩ from protected VBUS, 47 kΩ + 100 nF to GND | ADC1_IN3; about 0.32 × VBUS |
| User LED | PC13 (pin 2) | 3.3 V → 1 kΩ → LED → PC13 | Active low, about 1.3 mA; backup-domain pin, keep ≤ 3 mA |
| Power-mux status | PB0 (pin 18) | TPS2116 ST open drain, 100 kΩ pull-up to 3.3 V | Optional; low when VIN1 is not selected |
| NRST | NRST (pin 7) | 10 kΩ to 3.3 V, 100 nF to GND, reset button to GND | Test point; debug reset |
| BOOT0 / BOOT1 | BOOT0 (pin 44) / PB2 (pin 20) | 10 kΩ pull-downs to GND; optional BOOT0 jumper to 3.3 V | BOOT0 high enters STM32 system bootloader |
| VCAP_1 | pin 22 | 4.7 µF ceramic to GND, ESR < 1 Ω | Internal core-regulator output; no external loads |
| Power / ground | VDD 24, 36, 48; VSS 23, 35, 47; VDDA 9 / VSSA 8; VBAT 1; EP 49 | 100 nF per VDD pin, 4.7–10 µF bulk, filtered VDDA 1 µF + 100 nF, VBAT 100 nF + 3.3 V, exposed pad 49 to GND | Tight decoupling and thermal/ground vias under the UFQFPN exposed pad |
| SWD power | 3V3 header pin 1 | 200 mA PPTC + ESD → TPS2116 VIN2 | 3.3 V only; never 5 V |
| SWD ground | SWD pin 4 | GND | Common ground with USB |

**OLED header.** Use a 4-pin 2.54 mm header with clear silkscreen for GND, 3V3, SCL, SDA. Many 0.96 in SSD1306 modules have a different pin order and may include onboard pull-ups or a small regulator; verify the actual module's schematic and pin order before plugging it in. The board's default pull-ups are 2.2 kΩ to 3.3 V on SCL and SDA, which give about 186 ns 30–70% rise into 100 pF (section 2.4). If the module already has 4.7 kΩ or 10 kΩ pull-ups, the parallel value drops; check the resulting low-level sink current and do not fit two 2.2 kΩ sets in parallel. The SSD1306 is a 3.3 V part; if a module contains a 3.3 V regulator, confirm that it works with a 3.3 V supply or supply the module from the appropriate rail without pulling I²C above 3.3 V.

**Encoder and buttons.** The clickable EC11-style encoder sits below the OLED. Its A and B contacts are pulled up with 10 kΩ to 3.3 V and filtered with 10 nF to GND; its common terminal goes to GND. Its push switch, the two left buttons, and the one right button are active-low contacts to GND with 10 kΩ pull-ups and 100 nF to GND. The 10 nF encoder capacitors keep the A/B edges fast enough (about 220 µs 10–90% rise) but do not suppress a 200 µs contact bounce, so firmware debounce is mandatory. The 100 nF button capacitors do suppress the 200 µs bounce in the bench (bounce peak about 0.59 V, below the 1.5 V logic threshold) but still need firmware debounce for real switches and noise.

### 1.5 Four-layer stackup, floorplan, and layout rules

**Stackup.** The board is 1.6 mm nominal FR4, four layers, with the traditional signal–ground–power–signal arrangement. All high-speed and controlled-impedance routing (USB and the crystal) stays on L1, directly over the solid L2 ground plane. L3 is a 3.3 V power pour with a small local 5 V island near the USB/LDO input; L4 carries only slow signals and a ground flood. The exact dielectric thicknesses and prepreg/core construction must come from the chosen fab's stackup; the values below are a representative 1.6 mm four-layer build.

| Layer | Use | Copper | Notes |
|---|---|---|---|
| L1 (top) | Components, USB pair, crystal, I²C, encoder/button, SWD | 1 oz (35 µm) | Controlled-impedance USB pair over L2; short traces; ENIG preferred for UFQFPN and USB-C |
| L2 | Solid GND plane | 1 oz | No splits under USB, crystal, reset, or ESD return; reference for L1 |
| L3 | Power plane: 3.3 V pour with local 5 V island | 1 oz | Keep high-speed signals off L3; local 5 V only from USB-C through PTC to LDO input |
| L4 (bottom) | Slow signals + ground flood | 1 oz | Buttons/encoder/OLED breakout if needed; stitch ground to L2 and L3 return |

Representative dielectric: L1–L2 about 0.20–0.21 mm prepreg ($\varepsilon_r \approx 4.1$), L2–L3 about 1.0–1.2 mm core, L3–L4 about 0.20–0.21 mm prepreg, total 1.6 mm nominal. Solder mask, copper thickness, etch factor, and finite trace width all shift the impedance. Ask the fab for its impedance coupon and calculator.

**USB 90 Ω geometry starting point.** On L1 over L2 with $h \approx 0.21$ mm and $\varepsilon_r \approx 4.1$, a coupled differential pair around $w = 0.30$ mm and gap $s = 0.15$ mm gives roughly 92.5 Ω by a 2-D field-solver estimate; $w = 0.28$ mm, $s = 0.12$ mm is about 91.5 Ω; $w = 0.32$ mm, $s = 0.15$ mm is about 89.3 Ω. These numbers are starting points for the fab calculator, not a guarantee. A first-order single-ended microstrip estimate for $w = 0.30$ mm over $h = 0.21$ mm is about 56 Ω; odd-mode coupling between the two traces brings the differential impedance into the 90 Ω neighborhood. Solder mask lowers the impedance by a few percent; confirm with the actual stackup and adjust $w$ or $s$ so the fab reports 90 Ω ±10% (or tighter if the fab supports it). Do not use a generic "90 Ω" rule without the fab's stackup.

**Floorplan (top view, not to scale).**

```text
 y = 55 mm (top edge)
 ┌──────────────────────────────────────────────────────────────────────┐
 │  M3 hole          [SWD 4-pin header]        ┌───────────────┐       │
 │  (4, 51)          [3V3 SWDIO SWCLK GND]     │ 0.96" OLED    │  M3   │
 │                                             │ 128x64, I2C   │ (76,51)│
 │  USB-C receptacle                           │ 4-pin top     │       │
 │  left edge, 5 V sink                        └───────────────┘       │
 │  ESD/PTC/TVS at connector                                           │
 │  LDO + TPS2116 near USB         [ clickable quadrature encoder ]   │
 │                                 (below the OLED, around x=49,y=20)   │
 │  reset button       [BTN1] [BTN2]              [BTN3]               │
 │  (near edge)        two left of encoder        one right            │
 │  MCU + 8 MHz crystal                                                │
 │  (center-left, under/near the display's left edge)                  │
 │  M3 hole                                                      M3 hole│
 │  (4, 4)                                                       (76,4) │
 └──────────────────────────────────────────────────────────────────────┘
 x = 0 (left/USB-C edge)                                      x = 80 mm
```

The placement is driven by signal integrity and usability, not symmetry:

- **USB-C on the left edge.** The receptacle is the only user-accessible connector needed on that edge. Put the USBLC6-2SC6, VBUS TVS, and PTC within a few millimetres of the connector, then the LDO and TPS2116 just inboard. Keep the VBUS input loop (connector → TVS → PTC → LDO input capacitor → GND) small. The USB pair goes right/up toward the MCU, away from the crystal and OLED.
- **OLED at the top/upper board.** The 4-pin 0.96 in OLED module sits at the top center/right with its header accessible. Keep the I²C traces short and route them along the top/right region, away from the USB pair and crystal. Put the 2.2 kΩ pull-ups near the OLED header (or verify the module's onboard pull-ups and fit only one effective set).
- **Encoder below the OLED.** The clickable encoder sits directly below the OLED, in the right-center/lower-center area, so the user's thumb can reach it without covering the display. A/B traces route to PA6/PA7 on the left side of the encoder; the RC networks are near the MCU pins.
- **Two buttons left of the knob, one right of the knob.** BTN1 and BTN2 are stacked to the left of the encoder; BTN3 is to its right. Keep the same active-low RC network at each button. The reset button is separate, near the USB/SWD edge, and is not one of the three user buttons.
- **MCU and crystal center-left.** Place the UFQFPN48 so the USB pins (PA11/PA12) face the USB-C side, SWD pins (PA13/PA14) face the SWD header side, and the crystal pins (PH0/PH1) have a short, clean path to the crystal. The crystal and its load capacitors are within a few millimetres of PH0/PH1, with a local ground guard and no traces under them. Place the exposed-pad via array under U1 to L2 for ground and heat spreading. Keep the VCAP_1 4.7 µF capacitor immediately at pin 22 and do not route other signals through its return via.
- **SWD header at the top/left edge.** A 4-pin 2.54 mm keyed/shrouded header at the top-left, labeled 3V3, SWDIO, SWCLK, GND and pin 1. Put the series PPTC and ESD protection at the header. The debug cable should not cross the OLED or encoder.
- **Mounting holes.** Four corner M3 holes (3.2 mm drill) with a component/copper keepout under the screw head and washer; do not route traces through the mounting-hole keepout. Tie the holes to board GND only if the enclosure/standoff grounding plan requires it; otherwise keep them isolated or connect through an optional 0 Ω link. Use short standoffs so the bottom-side test points remain accessible if needed.
- **Test points and silkscreen.** Bring out VBUS (after PTC), 3.3 V (at mux output), GND, NRST, SWDIO, SWCLK, SCL, SDA, and encoder A/B. Label pin 1 of every header, mark the USB-C edge, mark the OLED pin order, and print "SWD 3V3 ONLY — NO 5V" next to the debug header.

**Layout rules that matter on this board.**

1. **L2 is sacred.** Keep L2 a solid, unbroken ground plane under the USB pair, the crystal, NRST, and the ESD return. Do not route any signal on L2. Do not split L2 between the connector and the MCU to "separate" USB or analog ground.
2. **USB pair.** Route D+/D− together, 90 Ω differential, no stubs, no vias if possible, and no layer transitions. Keep ≥ 3W clearance to other traces and keep away from the crystal, encoder, and button lines. Match lengths to about ±0.15 mm. Place ESD at the connector, 22 Ω series resistors near the MCU, and the 1.5 kΩ D+ pull-up at the device side of the series resistors.
3. **Crystal.** Short traces, load-cap ground vias right at the crystal ground pads, ground guard around the crystal, no traces under the crystal or load caps, and no switching or connector-edge currents nearby.
4. **Decoupling.** Each VDD/VSS pair gets a 100 nF capacitor with a short via pair to L2 and the power pin; 10 µF bulk sits near the MCU/mux output. VDDA has its own ferrite/10 Ω and 1 µF + 100 nF at the MCU. Place the LDO input/output capacitors at the LDO pins, not across the board.
5. **ESD and connector returns.** USBLC6-2SC6 pin 2 and the VBUS TVS return go directly to L2 with short, wide connections and nearby vias. The connector shield tabs connect to the ground plane at the connector edge with multiple vias; keep the return current off the MCU-side signal ground. Stitch L2 to L4/L3 ground around the board edge and around the USB connector.
6. **User-interface RC.** Put the 10 kΩ pull-ups and 10 nF/100 nF capacitors near the MCU pins (or at the header/button entry) and keep the switch traces short. The long user-facing wires are the switch leads inside the enclosure; if a panel-mounted button is wired off-board, use twisted pair or a short cable and keep the RC at the board.
7. **Power copper.** Use a wide connection from USB-C VBUS through the TVS/PTC to the LDO input and from the TPS2116 output to the 3.3 V pour. The board only draws < 100 mA, so 0.5 mm–1 mm copper at the connector and LDO is ample thermally, but keep the high-frequency input loop small for ESD and surge.
8. **No connector-edge routing under the USB-C shell.** Keep copper and vias out from under the receptacle's mechanical shell except the intended pads and ground tabs; check the footprint's keepout and the board-edge setback with the fab.

### 1.6 Power and thermal budget

The load budget is deliberately conservative so the 500 mA USB-C default input, the 600 mA AP2112K, and the 2.5 A TPS2116 all have margin.

| Load | Typical / budget | Notes |
|---|---:|---|
| STM32F411CEU6 at 84 MHz + peripherals | 45 mA (conservative; datasheet run current is ~20–25 mA at 100 MHz) | Check ST datasheet/run-mode current for the actual clock and peripherals |
| OLED module, 128 × 64 SSD1306 | 20 mA | Module charge pump + panel; depends on contrast and module design |
| PC13 user LED (1 kΩ) | 1.3 mA | Active low; keep under PC13's backup-domain current limit |
| Encoder A/B pull-ups | 0.7 mA | Worst case both contacts low: 2 × 3.3 V / 10 kΩ |
| Encoder push + three buttons pull-ups | 1.3 mA | Four contacts low; normally none or one |
| VBUS sense divider | 0.034 mA | 100 kΩ + 47 kΩ from 5 V |
| LDO quiescent + TPS2116 quiescent | < 0.1 mA | Microamp-class quiescent currents |
| Leakage/margin | ~10 mA | Rounding, tolerances, future small add-ons |
| **Total budget** | **~80 mA** | Design regulator, PTC, and copper for **100 mA** |

**LDO thermal check.** The AP2112K-3.3 is a linear regulator, so its worst-case dissipation is approximately

$$P_{\text{LDO}} = (V_{\text{IN}} - V_{\text{OUT}}) I_{\text{LOAD}}$$

At USB 5.25 V and 100 mA, $P \approx (5.25 - 3.3)(0.1) = 0.195$ W. A SOT-23-5 on modest copper can have $\theta_{JA}$ around 200–250 °C/W, giving a 39–49 °C rise. At 25 °C ambient that puts the junction around 64–74 °C; at 60 °C ambient it is roughly 99–109 °C, still below the typical 125 °C limit but with modest margin. Use solid copper on VIN, GND, and VOUT and consider thermal vias; check the actual AP2112K datasheet's $\theta_{JA}$ for the copper area and measure the board. Do not rely on a tiny SOT-23-5 land pattern in still air for a worst-case 100 mA load at elevated ambient.

**DROP check.** At the minimum USB VBUS (4.75 V for USB 2.0), the PTC drop at 100 mA is only about 50 mV in the 0.5 Ω bench model, leaving about 4.70 V at the LDO input. The AP2112K dropout at 100 mA is well below this; even at 600 mA it is a few hundred millivolts, so there is more than 1 V of headroom at the board's load. Verify dropout from the datasheet at the actual load and temperature. The PTC's hold current must be at least 500 mA at the maximum ambient; its trip current is higher, and a 500 mA hold PTC will not trip at 100 mA. Keep the PTC away from the LDO and other heat sources so its thermal derating does not cause nuisance trips.

**Capacitor selection.** Use 4.7 µF + 100 nF at the LDO input and 10 µF + 100 nF at the output, close to the pins. USB 2.0 bus-powered devices must limit VBUS capacitance/inrush; the 4.7 µF + 100 nF input plus the PTC is conservative, while the 10 µF output sits behind the LDO and is not directly across VBUS. Check MLCC DC-bias derating: a 6.3 V X5R 10 µF capacitor at 5 V may lose much of its capacitance; choose a higher-voltage (10 V or 16 V) X5R/X7R or verify effective capacitance for the input. The AP2112K is designed for ceramic output capacitors, but verify the minimum effective output capacitance from its datasheet.

**Power-mux loss and SWD path.** At 100 mA the TPS2116's 40 mΩ switch drops only 4 mV and dissipates $I^2R = 0.4$ mW. The SWD 3V3 path's 200 mA PPTC adds a small series resistance; ensure its hold current and voltage drop are acceptable when the board is SWD-powered. The debug header's 3V3 pin is protected by the PPTC, ESD clamp, and TPS2116 reverse-current blocking, not by a regulator. If the debug probe's 3.3 V is slightly above the LDO output, the TPS2116 selects SWD; if slightly below, it selects USB. Both sources are blocked from back-feeding the other, and the load stays powered from the higher source.

### 1.7 Firmware contract, bring-up, and test plan

The hardware is only half of the capstone. Firmware must make the board observable and must not defeat the protection.

**Firmware contract.**

- **Clock and debug.** Start from the 8 MHz HSE and configure the main PLL for 84 MHz SYSCLK and 48 MHz USB clock: PLLM = 4 (2 MHz PLL input), PLLN = 168 (336 MHz VCO), PLLP = 4 (84 MHz SYSCLK), PLLQ = 7 (48 MHz USB). Set voltage scale 2 (`PWR_CR.VOS[1:0] = 10`, max 84 MHz) and 2 flash wait states at 3.3 V (RM0383 Table 5: 2.7–3.6 V range, 64 < HCLK ≤ 90 MHz), then set the APB/AHB prescalers (for example, APB1 /2 = 42 MHz, APB2 /1 = 84 MHz); enable SWD on PA13/PA14 and keep the SWD pins free of conflicting GPIO use. Start with a safe clock (HSI) and switch to HSE only after checking the crystal is running.
- **USB device.** Configure USB 2.0 full-speed device mode on PA11/PA12 (`OTG_FS` peripheral) with the 48 MHz clock from the PLL. Implement a minimal HID or CDC device for bring-up: enumerate with a readable product string (for example, "STM32F411 Controller"), send encoder delta and button mask in one direction, and accept an LED/display test command in the other. Because PA9 is not wired to VBUS, disable hardware VBUS sensing (`OTG_FS_GCCFG.NOVBUSSENS = 1`) and use the PA3 divider for VBUS presence, or wire a verified divider to PA9 in a revision; verify in RM0383. If the external 1.5 kΩ D+ resistor is not fitted, the F411 internal pull-up can be enabled/disabled in firmware through `OTG_FS_DCTL.SDIS` for soft detach. If the external 1.5 kΩ resistor is fitted, keep the internal pull-up disconnected (`SDIS = 1` in device mode) and remember the device is then visible whenever the board and cable are powered.
- **OLED.** Initialize the SSD1306 at 0x3C (or 0x3D if the module's SA0 is strapped high), 128 × 64, I²C at 400 kHz or 100 kHz depending on the measured rise time. Use a small framebuffer or direct writes to show: power-source status (VBUS sense and optional TPS2116 ST), encoder count, button states, and a heartbeat. Do not block the main loop with long `delay_ms()` calls; refresh at a modest rate and handle NACK/timeout so a missing display does not hang the controller.
- **Encoder.** Decode A/B as a Gray-code quadrature pair on PA6/PA7. The 10 nF RC network limits edge rate but does not remove a 200 µs bounce, so implement a real debounce: sample every 100–250 µs and require 2–4 consistent samples (about 0.5–1 ms) before accepting an A/B state transition, or use a timer/interrupt state machine with an equivalent stable-time requirement. Decode valid single-bit transitions, ignore impossible double-bit transitions, and choose direction from the A/B phase relationship. Do not rely on the STM32 timer input filter alone for mechanical contact bounce: it is a clock-rate glitch filter, not a millisecond debounce. Tune the debounce window against the fastest intended turn; 24 PPR × 4 edges = 96 transitions/rev, so a 5 rev/s turn is about 480 transitions/s, or roughly 2 ms per transition—a 5 ms debounce would miss counts.
- **Buttons and encoder switch.** Treat BTN1 (PA0), BTN2 (PA1), BTN3 (PA2), and the encoder push switch (PB12) as active-low inputs with 10–20 ms firmware debounce. Report press/release edges, not continuous raw levels, and ensure release is detected after a long hold. The 100 nF capacitor suppresses short contact bounce but is not a substitute for firmware debounce.
- **VBUS sense and mux status.** Sample PA3 through the 100 kΩ/47 kΩ divider. With 12-bit ADC and 3.3 V reference, 5 V VBUS gives about 1.60 V (about 1985 counts); treat VBUS as present above roughly 4.3–4.5 V with hysteresis, and absent below about 4.0 V. PB0, if fitted, is the TPS2116 ST pin with a 100 kΩ pull-up: read it as "high = VIN1/USB selected; low = VIN2/SWD selected or shutdown". PA3 can still read VBUS present while the mux is running from a slightly higher SWD supply, so report both indicators separately.
- **LED and watchdog.** Blink the PC13 LED at a heartbeat rate, enable the independent watchdog early, and refresh it only from the main loop or a dedicated supervisory task. A hung I²C wait or a dead bus must not lock up the controller; on reset, the board should re-enumerate USB and restart the display cleanly.
- **Boot pins.** BOOT0 (pin 44) is pulled low for normal flash boot; the optional jumper pulls it high for the STM32 system bootloader. With the 8 MHz HSE, the F411 ROM bootloader supports USB DFU on the USB-C port via BOOT0 high plus reset (verify the exact bootloader interfaces in AN2606); break out PA9/PA10 test pads if USART1 bootloader recovery is wanted. PB2/BOOT1 (pin 20) is pulled low. Remember that the F411 BOOT0 pin is a dedicated input with a 10 kΩ pull-down; do not leave it floating.

**Bring-up sequence.** Power the board current-limited and verify rails before connecting a USB host or a debugger.

| Test | Setup | Pass criterion | Evidence / note |
|---|---|---|---|
| T0 — Visual and ohmmeter | No power. Inspect orientation of U1, USB-C, LDO, TPS2116, OLED header, SWD, diode/polarized parts. Measure 5 V-to-GND and 3.3 V-to-GND resistance. | No solder bridges; no short on VBUS or 3V3; connector pins correct | Photo, DMM reading; verify USB-C A/B ties and CC resistors |
| T1 — USB-only power | Bench 5 V through USB-C or test pads, current limit 200 mA; no SWD, no OLED at first. | VBUS ≈ 5 V after PTC; LDO output ≈ 3.3 V; VOUT ≈ 3.3 V; current < 20 mA without OLED/MCU load; no heating | Scope/ DMM at VBUS, LDO out, VOUT; confirm TPS2116 selects VIN1 (ST high if fitted) |
| T2 — SWD-only power | 3.3 V current-limited (100–200 mA) into SWD header 3V3/GND; USB disconnected. | VOUT ≈ 3.3 V; board current < 100 mA; VIN1/LDO output is not back-fed (measure < 50 mV at LDO output/VIN1) | Important back-feed check; ST low if fitted; confirm no current flows into LDO output |
| T3 — Both sources / switchover | USB 5 V plus SWD 3.3 V (and 3.4 V) with board running; scope VOUT and measure source currents. | Output stays within about 3.0–3.5 V; no reverse current above 1 mA into the inactive source; no reset; controlled handover | Compare with power-OR bench: SWD 3.4 V wins; USB takes over when SWD falls; test USB unplug/replug and SWD unplug/replug |
| T4 — CC and USB-C sink | USB-C source or USB-C tester on CC1/CC2; measure CC1 and CC2 with Rp 56 kΩ source, and with a passive cable. | CC1 ≈ 0.42 V with Rp; CC2 ≈ 0 V with passive single-CC cable; 5.1 kΩ each to GND | Verify both cable orientations; no PD; VBUS stays 5 V |
| T5 — USB enumeration | Connect to host; test both orientations; measure D+ idle voltage and enumeration in device manager/lsusb. | Full-speed device enumerates with the expected VID/PID/string; D+ idle ≈ 3.0 V when host 15 kΩ is attached; 22 Ω series fitted | Wrong 10 kΩ pull-up would sit near 1.98 V and fail attach; check ESD array capacitance and pair routing |
| T6 — OLED and I²C | Fit verified 3.3 V OLED module; scan I²C; measure SDA/SCL rise time at 100 pF-equivalent setup. | Address 0x3C ACKs; readable display; 30–70% rise < 300 ns for 400 kHz fast mode with 2.2 kΩ pull-ups; low-level sink current within I²C limit | Do not parallel 2.2 kΩ with low onboard pull-ups; scope SCL/SDA at header |
| T7 — Encoder and buttons | Scope A/B at MCU pins with 10 nF; turn slowly and fast; press BTN1, BTN2, BTN3, encoder switch. | Count increments/decrements once per detent in the correct direction; fast spins do not lose or add counts; all four switches produce one press/release event each | Check bounce at pins and firmware debounce; test 47 nF/longer debounce variant if speed margin is tight |
| T8 — Reset and boot | Press reset; observe NRST; try BOOT0 jumper and serial recovery if fitted; attach SWD. | NRST cleanly resets and releases; firmware restarts and re-enumerates; SWD reads device ID; BOOT0 low boots flash | Keep reset separate from BTN1–BTN3; verify BOOT0/PB2 pull-downs |
| T9 — Thermal/current soak | Run OLED full-on, LED on, encoder/buttons active, USB powered, 10–30 minutes; measure LDO, MCU, board temperature and rail current. | Rail current < 100 mA; LDO/board temperature stable; estimated Tj below datasheet limit with margin; PTC not tripped | IR camera or thermocouple; compare AP2112K dissipation estimate; check 3.3 V and 5 V ripple |
| T10 — ESD/EMC pre-check | Inspect ESD placement/returns, USB pair, crystal guard, ground stitching; if equipment is available, pre-scan radiated/conducted emissions. | ESD parts at every external connector; no pair stubs; ground unbroken; pre-scan has margin | This is not certification; Lesson 33/20 pre-compliance only |
| T11 — Debug-port protection | Inspect keyed header, silkscreen, PPTC, ESD clamp; measure header 3V3 and confirm 3.3 V-only marking. | Header cannot be inserted backwards; 3V3-only warning visible; PPTC holds at 100 mA and is not overheated | Do not apply 5 V to 3V3; a keyed housing and clear label are mandatory |

### 1.8 Fault-injection and validation matrix

Perform fault injection with a current-limited supply and a scope on VOUT and the 3.3 V rail. Record the hardware response and the firmware state; "it still works" is not evidence.

| Fault / event | Injection | Expected hardware/firmware response | What to measure |
|---|---|---|---|
| USB unplug while SWD supplies | Pull USB-C cable with SWD 3.3 V attached | TPS2116 keeps VIN2 selected; VOUT stays ≈ 3.3 V; no reset; VBUS-sense drops; ST stays low | VOUT, 3.3 V rail, SWD current, PB0, PA3 ADC |
| SWD unplug while USB supplies | Remove SWD 3.3 V while USB 5 V attached | VIN1 takes over; VOUT stays ≈ 3.3 V; no back-feed into SWD header | VOUT transient, USB current, ST high, header 3V3 = 0 V |
| Both sources removed | Remove USB and SWD | VOUT decays through load; MCU browns out/resets cleanly; no reverse current into either input | VOUT decay, NRST, source currents; re-plug boots |
| USB attach while SWD supplies | Plug USB 5 V while SWD 3.3 V is present | No back-feed into LDO output/VIN1; if LDO 3.3 V is higher than SWD, switchover is controlled; no reset if output stays above BOR | VIN1 voltage, reverse current, VOUT, ST/PA3 |
| SWD attach at higher voltage while USB supplies | Set SWD source to 3.4 V while USB LDO is 3.3 V | TPS2116 selects VIN2; USB/LDO output is not back-fed; VOUT ≈ SWD − drop; break-before-make transient is bounded by 10 µF | VIN1, VOUT min/max, USB input current, reset behavior |
| VBUS brownout/slow ramp | Ramp USB VBUS slowly or dip to 4 V and back | LDO stays within dropout until VBUS falls; MCU resets/re-enumerates cleanly; PTC does not trip on normal ramp | VBUS, 3.3 V, NRST, USB current, PTC temperature |
| OLED disconnected during operation | Unplug OLED header with power on (or use a switch on SDA/SCL) | Firmware sees NACK/timeout and continues; SCL/SDA pulled high; no bus hang; reconnecting after power cycle restores display | SDA/SCL, firmware state/heartbeat, USB enumeration |
| I²C SDA stuck low | Hold SDA low with a current-limited jumper | Firmware times out; if recovery is implemented, send up to 9 clocks and stop; no permanent wedge | SDA/SCL, firmware timeout/recovery, heartbeat |
| Encoder A/B disconnected/stuck | Disconnect one encoder channel or hold it low/high | Pull-up/RD defines a static state; firmware accepts no phantom counts; opposite channel still works or is ignored consistently | PA6/PA7, decoded count, display |
| Button or encoder switch shorted | Hold a button line to GND | Reads pressed; no damage; release/recovery works; debounce does not produce chatter | Pin voltage, reported events |
| SWD 3V3 overcurrent/short | Current-limited 3.3 V supply into header with 3V3 shorted to GND (use current limit) | Series PPTC limits current; remove fault and allow reset; no damage to TPS2116/MCU | Header current, PPTC temperature, VOUT; do not test with an unlimited bench supply |
| LDO/3.3 V output overload or short | Current-limited USB supply, load 3.3 V rail to GND through a current-limited test setup | AP2112K current limit/thermal protection and/or PTC limits current; remove fault, rails recover; no reverse feed into SWD | VBUS, VOUT, LDO temperature, PTC state |
| Firmware hang / I²C deadlock | Inject a blocking wait or stop the main loop in debug build | Independent watchdog resets MCU; OLED and USB restart; no hardware damage | NRST, heartbeat, USB re-enumeration |
| Wrong D+ pull-up (design check, not on production) | Assemble a test board with 10 kΩ instead of 1.5 kΩ | Host does not attach/enumerate reliably; D+ sits near 1.98 V instead of 3.0 V | D+ idle, host enumeration; confirms why 1.5 kΩ is mandatory |

---

## 2. Hand derivation

Every number below is derived before comparing with the bench. The bench models are simplified but the arithmetic explains why each result has the size it does.

### 2.1 Two-source ORing, switchover, and reverse current

Let the higher of the two sources be $V_S$ and let each source have series resistance $R_S$ plus the mux switch resistance $R_{ON}$ and the load current $I_L$. While one channel conducts,

$$V_{\text{OUT}} = V_S - I_L(R_S + R_{ON}).$$

With the bench values $R_S = 0.15\ \Omega$, $R_{ON} = 0.040\ \Omega$, and $V_{\text{SWD}} = 3.40$ V, the SWD source supplies the load because it is higher than USB's 3.30 V:

- At 20 mA: $V_{\text{OUT}} = 3.40 - 0.020(0.15+0.04) = 3.3962$ V. Bench: 3.3962 V.
- At 120 mA: $V_{\text{OUT}} = 3.40 - 0.120(0.19) = 3.3772$ V. Bench: 3.3772 V.

When SWD falls to 3.20 V at 100 µs, it is below USB's 3.30 V. The ideal-diode bench turns the SWD switch off when $V_{\text{SWD}} < V_{\text{OUT}}$ and turns the USB switch on when $V_{\text{USB}} > V_{\text{OUT}}$. At 120 mA, USB's steady loaded output is

$$V_{\text{OUT}} = 3.30 - 0.120(0.19) = 3.2772\ \text{V}.$$

The output has to fall from 3.3772 V to 3.2772 V, a 100 mV drop. Ignoring load-current change during the handover, the output-capacitance discharge time is

$$t \approx \frac{C_{\text{OUT}}\Delta V}{I_L} = \frac{(10\ \mu\text{F}+100\ \text{nF})(0.100\ \text{V})}{0.120\ \text{A}} \approx 8.4\ \mu\text{s}.$$

That is why the bench's 100–120 µs window spans 3.3772 V down to 3.2773975 V (99.8 mV), with the output flat at the USB-loaded value by 120 µs. A real TPS2116 has a typical break-before-make switchover time of 6.2 µs at 3.3 V and 8 µs at 5 V (datasheet), so with 10.1 µF and 120 mA the expected dip is roughly

$$\Delta V_{\text{SW}} \approx \frac{I_L t_{\text{SW}}}{C_{\text{OUT}}}
= \frac{0.120(6.2\ \mu\text{s})}{10.1\ \mu\text{F}} \approx 74\ \text{mV}$$

plus the source/ESR steps. At the board's ~80 mA budget the dip is smaller; the bench deliberately uses 120 mA to make the handover visible. If the system must ride through switchover without any dip, add local bulk capacitance; do not rely on a power mux to hold the rail perfectly.

**Inrush on return.** At 200 µs SWD ramps from 3.20 V to 3.40 V. The output has settled to 3.2962 V at 20 mA. When SWD again exceeds the output, the output capacitor recharges toward $3.40-I_L(0.19)$. The initial voltage difference across the 0.19 Ω path is roughly 3.40 − 3.296 = 0.104 V (the bench ramps over 1 µs), so an ideal step would draw about $0.104/0.19 \approx 0.55$ A. The bench's 1 µs ramp and the 10 µF output limit the peak to 373.018 mA and the 200–202 µs output range to 3.2962–3.345471 V. Check the real TPS2116's controlled slew/current limit and the source capacitor's ability to supply this transient; the USB and SWD source capacitors (4.7 µF and 1 µF in the bench) are part of the loop.

**Reverse current.** When USB is unplugged at 300–301 µs while SWD supplies 120 mA, the ideal USB switch is off and the reverse current in the USB source is only −1.6 nA. When SWD is also removed at 400–401 µs, the reverse currents are nanoamp-level (−3.4 nA), and the 10.1 µF output plus the 20 mA load decays from 3.3962 V to 3.2962218 V in about 50 µs:

$$\Delta V \approx \frac{I_L\Delta t}{C_{\text{OUT}}}
= \frac{0.020(49\ \mu\text{s})}{10.1\ \mu\text{F}} \approx 97\ \text{mV}.$$

The TPS2116 implements reverse-current blocking with a 42 mV rising threshold and a 17 mV falling threshold (datasheet typical) and specifies reverse leakage in the µA range at temperature (0.001 µA typical at 25 °C, 0.05 µA max at 85 °C). That is still far below milliamps, but it is not zero: do not claim "infinite" isolation, and do not put a battery or a sensitive load on the inactive input without checking leakage. The bench's ideal switches give nA because they are literal open circuits once reverse-biased.

**Why the bench is ideal-diode, not a TPS2116 vendor model.** The real part selects the higher voltage when MODE = GND and PR1 = GND (truth-table row "External Bias ≤ 0.35 V, PR1 Low"), blocks reverse current, and has break-before-make and soft-start behavior. It is not a regulator: its output is the selected input minus the pass-switch drop. The bench uses two behavioral switches with 40 mΩ on-resistance, threshold 0 V, and no propagation/slew limit; it proves the ORing/backfeed arithmetic and the capacitor/load behavior, not every TPS2116 timing specification. Verify the real part's MODE/PR1 pins, ST open-drain behavior, RCB thresholds, thermal shutdown, and output capacitor recommendation on the bench (section 1.2 and the errata).

### 2.2 USB-C CC sink and USB full-speed D+ attach

**CC divider.** Each configuration-channel pin has its own 5.1 kΩ Rd to GND. A default-power USB-C source presents a 56 kΩ Rp to VBUS on the connected CC wire, so the steady CC voltage is

$$V_{\text{CC}} = V_{\text{VBUS}}\frac{R_d}{R_p+R_d}
= 5.0\frac{5.1}{56+5.1} = 0.41735\ \text{V}.$$

The bench gives 0.417348609 V on CC1; CC2 is 0 V because the passive cable in the bench connects only one CC wire and CC2's Rd holds it low. A full-featured cable's other CC wire is VCONN, not a second Rd path; the sink still needs independent Rd on both pins so either plug orientation works. The Thevenin resistance seen by the CC node is

$$R_{\text{th}} = R_p \parallel R_d = \frac{56\times5.1}{61.1} = 4.674\ \text{k}\Omega.$$

With the bench's 10 pF CC capacitance, $\tau = 4.674\ \text{k}\Omega \times 10\ \text{pF} = 46.74$ ns and the 10–90% rise is $2.197\tau = 102.7$ ns. Bench: 102.614 ns (5.00545–5.10806 µs, after the 5 µs VBUS step). The real board has no intentional 10 pF CC capacitor; the model represents pin/trace capacitance and keeps the edge finite. Keep CC traces short and away from noisy nodes; do not add a large capacitor that slows the source's CC debounce/detection.

**D+ pull-up divider.** Full-speed attach is signaled by pulling D+ high through 1.5 kΩ to 3.3 V while the host has 15 kΩ to ground. The 22 Ω series resistor is in the DC path, so at the connector side

$$V_{D+} = V_{DD}\frac{R_{\text{host}}}{R_{\text{host}}+R_{pu}+R_{\text{series}}+R_{\text{switch}}}.$$

With the bench's 1 Ω host switch, the good 1.5 kΩ pull-up gives

$$V_{D+} = 3.3\frac{15000}{15000+1500+22+1} = 2.9958\ \text{V},$$

and the bench gives 2.99602372 V. The wrong 10 kΩ pull-up gives

$$V_{D+} = 3.3\frac{15000}{15000+10000+22+1} = 1.97818\ \text{V},$$

and the bench gives 1.97831195 V. USB full-speed idle high is specified at 2.8 V minimum (datasheet/test-load context), so the 1.5 kΩ value passes and the 10 kΩ value fails. Do not substitute a 10 kΩ resistor "because it works on some boards"; it does not meet the full-speed attach level.

**Edge response when the host attaches.** The bench applies the host's 15 kΩ pulldown at 10 µs, so D+ falls from its unloaded 3.3 V to the divider value. The fall time constant is $(R_{pu}\parallel R_{\text{host}} + R_{\text{series}})C$ with $C = 55.5$ pF:

- Good 1.5 kΩ: $(1.364\ \text{k}\Omega + 22\ \Omega)(55.5\ \text{pF}) = 76.9$ ns; 30–70% is $\ln(7/3)\tau = 65.2$ ns and 10–90% is $\ln(9)\tau = 169$ ns. Bench: 64.956 ns and 168.470 ns.
- Bad 10 kΩ: $(6.0\ \text{k}\Omega + 22\ \Omega)(55.5\ \text{pF}) = 334.2$ ns; 30–70% is 283 ns and 10–90% is 734 ns. Bench: 282.522 ns and 732.654 ns.

The 55.5 pF is the bench's lumped cable/connector/ESD load, not a single board capacitor. Keep the USBLC6-2SC6 close to the receptacle, keep the pair over L2, and do not add extra capacitance to D+/D−. The F411's internal pull-up is a second 1.5–2.1 kΩ source if enabled; choose either the external 1.5 kΩ footprint or the internal pull-up as described in section 1.4, never both in parallel.

### 2.3 LDO load step, PTC drop, and thermal budget

The bench uses the Lesson 12 behavioral PNP LDO with a 1.2 V reference and feedback divider $R_2 = 10\ \text{k}\Omega$ (out to FB), $R_3 = 5.7\ \text{k}\Omega$ (FB to GND). Its ideal setpoint is

$$V_{\text{OUT}} = V_{\text{ref}}\left(1+\frac{R_2}{R_3}\right)
= 1.2\left(1+\frac{10}{5.7}\right) = 3.3053\ \text{V}.$$

The bench's actual no-load-ish baseline at 20 mA is 3.31677383 V; the 11.5 mV difference is the simplified error amplifier/finite loop gain, not a different reference. At 20 mA the 0.5 Ω Rptc drop is 10.2 mV, matching bench `vin` = 4.98982457 V. At 120 mA the bench input current is 121.862 mA and `vin` = 4.93906872 V, a 60.93 mV drop; the extra ~1.86 mA is the LDO's own quiescent/feedback current.

**Load-step droop.** The load steps 20 → 120 mA at 200 µs with a 1 µs edge, stays high for 500 µs, and returns at 700 µs. The 10 µF output capacitor has 0.1 Ω ESR, plus 100 nF bypass. Before the loop can respond, the ESR makes an immediate step

$$\Delta V_{\text{ESR}} = \Delta I \cdot R_{\text{ESR}} = 0.100 \times 0.1 = 10\ \text{mV}.$$

If the loop takes about 1 µs to react, the capacitance loses another

$$\Delta V_C \approx \frac{\Delta I\,t_{\text{resp}}}{C} = \frac{0.100(1\ \mu\text{s})}{10.1\ \mu\text{F}} \approx 9.9\ \text{mV}.$$

Sum: about 20 mV, close to the bench minimum of 3.29573663 V at 203.3 µs, which is 21.04 mV below the 3.31677383 V baseline. The recovery overshoot at 704.1 µs is 21.40 mV (max 3.33817228 V). Steady-state 120 mA mean is 3.31600 V, so the DC load regulation from 20 to 120 mA is only about 0.77 mV in this model; a real LDO's load regulation and transient response must come from its datasheet and measurement. The benchmark shows why the 10 µF ceramic and 100 nF pair belong at the LDO output pins and why ESR matters.

**Drop and dissipation.** At 100 mA the 0.5 Ω PTC/wiring model drops 50 mV, so from the USB 2.0 minimum 4.75 V the LDO input is about 4.70 V. The AP2112K dropout at 100 mA is well below 1 V, so there is ample headroom; still verify dropout over temperature at the actual load. The LDO's worst-case dissipation is

$$P_{\text{LDO}} = (V_{\text{IN}} - V_{\text{OUT}})I_{\text{LOAD}}.$$

At 5.00 V and 100 mA: $(5.0-3.3)(0.100) = 0.170$ W. At 5.25 V and 100 mA: $(5.25-3.3)(0.100) = 0.195$ W. With a SOT-23-5 $\theta_{JA}$ of roughly 200–250 °C/W on modest copper, the rise is 39–49 °C: about 64–74 °C junction at 25 °C ambient, or 99–109 °C at 60 °C ambient. That is still below the usual 125 °C limit but the worst-case margin at 60 °C is only about 16 °C. Use a solid copper pour on VIN/GND/VOUT and thermal vias, measure the real board, and derate if the enclosure ambient is high. The PTC itself dissipates only $I^2R = 0.100^2\times0.5 = 5$ mW at 100 mA; its job is fault current, not normal operation. At 120 mA it is 7.2 mW. A 500 mA hold PPTC does not trip at 100 mA; check its hold current at maximum ambient.

### 2.4 OLED I²C pull-up rise and fall

The I²C bus is open-drain: the driver sinks current on a falling edge, and the pull-up resistor charges the bus capacitance on a rising edge. For a step to $V_{DD}$ through $R_{pu}$ into $C_b$,

$$v(t) = V_{DD}\left(1-e^{-t/(R_{pu}C_b)}\right).$$

The 30–70% rise time is $\ln(7/3)\,R_{pu}C_b \approx 0.847\,RC$; the 10–90% rise time is $\ln 9\,RC \approx 2.197\,RC$. With the bench's $C_b = 100$ pF:

| Pull-up | $\tau = R_{pu}C_b$ | 30–70% rise (calc) | 30–70% bench | 10–90% rise (calc) | 10–90% bench |
|---|---:|---:|---:|---:|---:|
| 2.2 kΩ | 220 ns | 186.4 ns | 186.405 ns | 483.4 ns | 483.387 ns |
| 4.7 kΩ | 470 ns | 398.2 ns | 398.228 ns | 1032.7 ns | 1032.691 ns |

I²C Fast-mode (400 kHz) allows a maximum rise time of 300 ns (measured 30–70%); Standard-mode (100 kHz) allows 1000 ns. The 2.2 kΩ pull-up passes Fast-mode (186 ns < 300 ns); the 4.7 kΩ case is 398 ns and is too slow for 400 kHz, though it would pass 100 kHz. That is why the board defaults to 2.2 kΩ if the OLED module has no strong onboard pull-ups. The falling edge is set by the open-drain sink resistance and capacitance; with the bench's 20 Ω sink, $\tau \approx 20\ \Omega\times100\ \text{pF}=2$ ns and the 70–30% fall is about 1.7 ns (bench 1.732 ns at 2.2 kΩ and 1.720 ns at 4.7 kΩ between 70% and 30% of the 3.3 V rail; about 1.69–1.70 ns using the actual minimum/maximum endpoints), far below the 300 ns Fast-mode limit. Check the low-level sink current: with 2.2 kΩ and a 0.4 V low level, one line sinks about $(3.3-0.4)/2.2\ \text{k}\Omega = 1.32$ mA, below the 3 mA I²C low-level specification. If the OLED module already has 4.7 kΩ onboard pull-ups and the board also fits 2.2 kΩ, the parallel value is 1.50 kΩ; if it has 10 kΩ, the parallel value is 1.80 kΩ. Both raise sink current (~1.9–2.2 mA) and speed up the edge; do not fit a second 2.2 kΩ set in parallel with a module that already has 2.2 kΩ (1.1 kΩ, ~2.6 mA at 0.4 V, close to the limit and more sensitive to noise). Verify the actual module.

### 2.5 Encoder and button RC filtering, bounce, and debounce

Each switch is a 10 kΩ pull-up to 3.3 V with a capacitor to GND. A contact opening lets the node charge through the pull-up; a contact closing discharges it through the switch. With the bench's values:

- Encoder A/B: $R C = 10\ \text{k}\Omega \times 10\ \text{nF} = 100\ \mu\text{s}$; 10–90% rise $= 2.197(100\ \mu\text{s}) = 219.7\ \mu\text{s}$. Bench: 219.729 µs.
- Buttons and encoder push: $R C = 10\ \text{k}\Omega \times 100\ \text{nF} = 1.00$ ms; 10–90% rise $= 2.197$ ms. Bench: 2.197291 ms.

The bench injects a 200 µs bounce interval (the PWL has 195–200 µs open/closed intervals). For a node starting at 0 V, the peak reached during a 200 µs open interval is

$$V_{\text{bounce}} = 3.3\left(1-e^{-t_b/(RC)}\right).$$

- 10 nF encoder: $3.3(1-e^{-200/100}) = 2.85$ V (bench 2.851 V). That is above the STM32 input-high threshold (about 0.7 VDD = 2.31 V), so the 200 µs bounce passes right through the RC filter. The bench records all 10 threshold crossings (five at press and five at release) on that channel.
- 100 nF button: $3.3(1-e^{-200/1000}) = 0.597$ V (bench 0.597 V). That is below the STM32 input-low maximum (about 0.3 VDD = 0.99 V), so the bounce never reaches a guaranteed logic high; the bench records only two crossings (press at 1.00231 ms and release at 6.4087 ms).
- 47 nF is sometimes suggested as a compromise: $\tau = 470\ \mu\text{s}$, 10–90% rise 1.033 ms, and bounce peak $3.3(1-e^{-0.2/0.47}) = 1.14$ V. That is below the 1.5 V bench midpoint but above the 0.99 V VIL maximum, so it is not guaranteed to be seen as a logic low. It is not used in the final board; if you evaluate it, check the real STM32 input thresholds and noise margin, not just the bench midpoint.

The practical conclusion is not "add more capacitance until the scope looks smooth." The encoder needs edges fast enough for motion and contact timing, so it uses 10 nF and **firmware debounce is mandatory**. The buttons use 100 nF to suppress short bounce, but firmware debounce is still mandatory for contact wear, noise, and long cables. For the encoder, 24 PPR × 4 edges = 96 transitions/rev; at 5 rev/s that is 480 transitions/s, or about 2.08 ms per transition. A 0.5–1 ms stable-time debounce leaves margin; a 5 ms debounce would miss counts at that speed. The bench's 10 nF response shows why you cannot simply rely on the timer input filter: it is a clock-rate glitch filter, not a millisecond mechanical-contact debounce. The button 100 nF RC itself gives a 2.2 ms 10–90% rise, so a button response slower than a few milliseconds is expected; choose the firmware debounce (10–20 ms is typical for buttons) and the RC together.

### 2.6 USB 90 Ω geometry and length matching

A first-order single-ended microstrip estimate (IPC-2141 style, $h$ = dielectric height, $w$ = trace width, $t$ = copper thickness, $\varepsilon_r$ = relative permittivity) is

$$Z_0 \approx \frac{87}{\sqrt{\varepsilon_r+1.41}}
\ln\left(\frac{5.98h}{0.8w+t}\right).$$

For $h = 0.21$ mm, $w = 0.30$ mm, $t = 0.035$ mm (1 oz), and $\varepsilon_r = 4.1$:

$$Z_0 \approx \frac{87}{\sqrt{5.51}}
\ln\left(\frac{1.2558}{0.275}\right)
\approx 56.3\ \Omega.$$

That is a single trace; a USB pair is edge-coupled. The two traces' odd-mode fields reduce the odd-mode impedance to roughly 46 Ω for $w = 0.30$ mm and gap $s = 0.15$ mm over $h = 0.21$ mm, so the differential impedance $Z_{\text{diff}} = 2Z_{\text{odd}}$ is about 92.5 Ω by the 2-D field-solver estimate used for the starting geometry. The simple closed-form formulas ignore solder mask, finite copper thickness, edge shape, and the exact etch factor; use the fab's controlled-impedance calculator for the real stackup. A useful starting table is:

| Width $w$ | Gap $s$ | Estimated $Z_{\text{diff}}$ (field solver, $h\approx0.21$ mm, $\varepsilon_r\approx4.1$) |
|---:|---:|---:|
| 0.28 mm | 0.12 mm | ~91.5 Ω |
| 0.30 mm | 0.15 mm | ~92.5 Ω |
| 0.32 mm | 0.15 mm | ~89.3 Ω |

Target 90 Ω ±10% (or the fab's tighter tolerance), then measure/verify with a TDR coupon if available. The pair runs on L1 over solid L2, no vias/stubs, with at least 3W clearance to other traces. For length matching, the propagation velocity in the microstrip is roughly

$$v \approx \frac{c}{\sqrt{\varepsilon_{\text{eff}}}}
\approx \frac{3\times10^8}{\sqrt{3.05}} \approx 1.72\times10^8\ \text{m/s}
\approx 0.172\ \text{mm/ps}.$$

A 0.15 mm length mismatch is only about 0.9 ps, tiny compared with the 12 Mbps full-speed unit interval (83.3 ns) and the nanosecond-scale edges; ±0.15 mm is a good layout discipline rather than a difficult timing constraint. The real reasons for the layout rules are return-path continuity, low mode conversion, and EMC: do not route the pair across a plane split, do not put the crystal or switching nodes next to it, and keep ESD at the connector and 22 Ω series resistors near the MCU.

### 2.7 Power budget, F411 clock, and decoupling check

Re-summing the budget of section 1.6 gives:

$$45 + 20 + 1.3 + 0.7 + 1.3 + 0.034 + 0.1 + 10 \approx 78.4\ \text{mA} \approx 80\ \text{mA}.$$

Designing for 100 mA leaves 20% margin; the USB-C default-power limit is 500 mA, the AP2112K is rated 600 mA, the 500 mA-hold PPTC is comfortably below trip, and the TPS2116's 2.5 A switch is far oversized for this load. The F411 datasheet's typical run current at 100 MHz is only ~20–25 mA with peripherals, so the 45 mA MCU line is a conservative allowance for clock/peripheral/GPIO/analog overhead. Check the actual current on the built board before claiming a battery life or thermal number.

**Clock.** From an 8 MHz HSE crystal, choose PLLM = 4 (2 MHz PLL input, the datasheet's recommended jitter point), PLLN = 168 (336 MHz VCO, within 100–432 MHz), PLLP = 4 (84 MHz SYSCLK), and PLLQ = 7 (48 MHz USB OTG FS). That gives

$$f_{\text{VCO,in}} = \frac{8\ \text{MHz}}{4}=2\ \text{MHz},\quad
f_{\text{VCO}} = 2\ \text{MHz}\times168 = 336\ \text{MHz},$$
$$f_{\text{SYSCLK}} = \frac{336}{4}=84\ \text{MHz},\quad
f_{\text{USB}} = \frac{336}{7}=48\ \text{MHz}.$$

84 MHz is within the F411 limit and gives an exact 48 MHz USB clock from 8 MHz. At 3.3 V, 84 MHz requires voltage scale 2 (`PWR_CR.VOS[1:0] = 10`, max 84 MHz) and 2 flash wait states (RM0383 Table 5: 2.7–3.6 V range, 64 < HCLK ≤ 90 MHz); set them before switching the clock. Use HSI initially, wait for HSERDY, then switch to the PLL. Verify the crystal startup and load capacitors with AN2867: for $C_L = 12$ pF and 3 pF stray, $C_1=C_2=2(12-3)=18$ pF; for $C_L = 20$ pF, 34 pF.

**Decoupling and VCAP.** The F411 has VDD pins 24, 36, and 48, VSS pins 23, 35, and 47, VBAT pin 1, VDDA/VREF+ pin 9, VSSA/VREF− pin 8, and exposed pad 49. Fit 100 nF at each VDD pin (plus 100 nF at VBAT), 4.7–10 µF bulk near the mux output/MCU, and a bead/10 Ω plus 1 µF + 100 nF for VDDA. VCAP_1 (pin 22) needs the datasheet's 4.7 µF ceramic to GND (ESR < 1 Ω) right at the pin; it is the internal core-regulator node, not a 3.3 V supply. Do not put other loads or test points on VCAP_1. The NRST network ($10\ \text{k}\Omega\times100\ \text{nF}=1$ ms) gives a clean reset delay; BOOT0 and PB2 have 10 kΩ pull-downs. The USB D+ pull-up choice and VBUS sensing (`NOVBUSSENS`) firmware configuration are part of the hardware contract, not optional afterthoughts.

---

## 3. Worked numerical example

**Example 35.1 — design and validate the STM32F411CEU6 USB-C handheld controller.** Requirements: STM32F411CEU6 controller; USB-C 5 V sink with CC1/CC2 Rd and full-speed USB; 3.3 V from USB or protected SWD 3V3 with no back-feed; 0.96 in I²C OLED; clickable quadrature encoder with two buttons left and one right; 4-pin 3V3/SWDIO/SWCLK/GND debug header; 80 × 55 mm 4-layer board with 90 Ω USB routing; 5 validated benches, schematic, BOM, firmware contract, test plan, and fault-injection matrix.

1. **Architecture and protection.** Put USB-C, USBLC6-2SC6, VBUS TVS, 500 mA PTC, AP2112K-3.3, and TPS2116 at the left edge; put the SWD header at top-left with a 200 mA PTC and 3.3 V ESD clamp feeding TPS2116 VIN2; put the OLED at top, encoder below it, two buttons left, one button right, and the F411 plus 8 MHz crystal center-left. The power tree is USB 5 V → AP2112K 3.3 V → VIN1, SWD 3.3 V → VIN2, TPS2116 higher-voltage selection → 3.3 V rail. Tie MODE = GND and PR1 = GND and remember TPS2116 is a mux, not a regulator; never connect 5 V to the SWD 3V3 pin.
2. **Power ORing and back-feed.** With 0.15 Ω source resistance and 0.04 Ω switch resistance, 120 mA drops 22.8 mV. The 3.40 V SWD source supplies the load; when it falls to 3.2 V, the 3.30 V USB LDO takes over. The ideal-diode bench gives 3.2772002 V minimum at 139.925 µs, 3.3962 V maximum, a 100–120 µs handover range of 3.2773975–3.3772 V, a 200–202 µs return range of 3.2962–3.345471 V with 373.018 mA inrush, and nA-level reverse current when the inactive source is unplugged. The real TPS2116's 6.2 µs typical switchover at 3.3 V and 40 mΩ switch should be tested on the built board with the actual 10 µF + 100 nF output; its reverse leakage is µA-class at temperature, not zero, and its Mode/PR1 truth table must be checked against the latest datasheet.
3. **USB-C sink and D+ attach.** Each CC pin gets its own 5.1 kΩ 1% Rd to GND; 56 kΩ Rp gives 0.41735 V on the attached CC (bench 0.417348609 V, 10–90% rise 102.6 ns). Tie A6/B6 and A7/B7; place USBLC6-2SC6 at the connector; put 22 Ω in D+/D− near the MCU. With the host's 15 kΩ pulldown, the 1.5 kΩ D+ pull-up gives 2.996 V (bench 2.99602372 V; 30–70% fall 64.96 ns, 10–90% 168.47 ns), while the wrong 10 kΩ gives 1.978 V (bench 1.97831195 V; 30–70% 282.52 ns, 10–90% 732.65 ns). The external 1.5 kΩ footprint is retained; choose either it or the F411 internal pull-up (in series with the 22 Ω), never both. Disable hardware VBUS sensing on PA9 (`OTG_FS_GCCFG.NOVBUSSENS = 1`) and use the PA3 divider, or add a verified PA9 divider.
4. **LDO, PTC, and rail.** USB 5 V passes a 5 V TVS and 500 mA PTC to AP2112K-3.3 with 4.7 µF + 100 nF input and 10 µF/0.1 Ω + 100 nF output. With 0.5 Ω Rptc, the bench's 1.5 ms run gives baseline 3.31677383 V, minimum 3.29573663 V (21.04 mV droop at 203.3 µs), maximum 3.33817228 V (21.40 mV overshoot at 704.1 µs), Vin minimum 4.9218215 V, steady 120 mA Vin 4.93906872 V, and USB source current −156.357 to −0.176 mA. Hand estimate: 10 mV ESR step + ~10 mV capacitive/loop droop = ~20 mV, matching 21.04 mV. At 100 mA the LDO dissipates 0.17–0.195 W, giving a 39–49 °C rise at 200–250 °C/W; use copper/vias and verify junction temperature at maximum ambient. The 500 mA PTC drops only 50 mV at 100 mA (0.5 Ω model), leaving > 1 V dropout headroom from 4.75 V VBUS.
5. **OLED I²C.** Default 2.2 kΩ pull-ups to 3.3 V on PB6 (SCL) and PB7 (SDA), 4-pin 2.54 mm header with GND/3V3/SCL/SDA clearly marked. At 100 pF, 2.2 kΩ gives 186.4 ns 30–70% rise and 483.4 ns 10–90% (bench 186.405 ns / 483.387 ns), passing I²C Fast-mode 400 kHz 300 ns rise limit; 4.7 kΩ gives 398.2 ns / 1032.7 ns (bench 398.228 ns / 1032.691 ns) and is only suitable for 100 kHz. Falling edges are ~1.7 ns with the 20 Ω bench sink. Do not parallel the board's 2.2 kΩ with module pull-ups; inspect the actual module and its regulator/pin order.
6. **Encoder and buttons.** EC11 clickable encoder below the OLED; encoder A/B on PA6/PA7 (TIM3_CH1/2) with 10 kΩ pull-ups and 10 nF to GND; encoder push on PB12; BTN1/2 left of the encoder on PA0/PA1; BTN3 right on PA2. Buttons and encoder push use 10 kΩ + 100 nF. Bench: raw channel has 10 crossings from a 200 µs bounce; 10 nF encoder still has 10 crossings with 2.851 V bounce peak and 219.7 µs 10–90% rise; 100 nF button has only 2 crossings, 0.597 V bounce peak, and 2.197 ms 10–90% rise. Therefore firmware debounce is mandatory for the encoder (0.5–1 ms stable samples, ≤1 ms to support 5 rev/s) and still required for buttons (10–20 ms); a 47 nF capacitor's 1.14 V bounce peak is above the 0.99 V VIL max and is not a guaranteed fix. Keep encoder A/B away from the USB pair and crystal.
7. **Clock, reset, boot, and decoupling.** Use an 8 MHz crystal between PH0/PH1 with 18 pF load caps for CL = 12 pF (34 pF for CL = 20 pF), local ground guard, and no traces under it. Program PLLM = 4, PLLN = 168, PLLP = 4, PLLQ = 7 for 84 MHz SYSCLK and 48 MHz USB; voltage scale 2 (`VOS = 10`) and 2 flash wait states at 3.3 V. APB2 /1 = 84 MHz and APB1 /2 = 42 MHz (APB1 max 50 MHz, APB2 max 100 MHz). NRST has 10 kΩ + 100 nF + reset button; BOOT0 (pin 44) and PB2 (pin 20) have 10 kΩ pulldowns; a BOOT0 jumper enables the ROM DFU/USART bootloader. VDD pins 24/36/48 each get 100 nF; VBAT 100 nF; VDDA filtered with 1 µF + 100 nF; VCAP_1 pin 22 gets 4.7 µF to GND; exposed pad 49 gets a ground/thermal via array. SWD is PA13 (pin 34), PA14 (pin 37), 3V3, GND.
8. **Four-layer stackup and USB routing.** 1.6 mm FR4, L1 signal/components, L2 solid GND, L3 3.3 V power (small local 5 V island at USB/LDO), L4 slow signals + ground flood. On L1 over L2, $h\approx0.21$ mm, $\varepsilon_r\approx4.1$, start with $w=0.30$ mm/s=0.15 mm (~92.5 Ω field-solver estimate; $w=0.28$/s=0.12 ~91.5 Ω, $w=0.32$/s=0.15 ~89.3 Ω) and tune with the fab's calculator to 90 Ω ±10%. Keep the pair short, no stubs/vias, ≥3W clearance, length match ~±0.15 mm (0.9 ps), solid L2 underneath, ESD at connector, 22 Ω near MCU. Keep the crystal and USB pair away from the OLED/encoder/button traces.
9. **Firmware and bring-up.** Start HSI, bring up rails/current-limited supplies, check SWD, then switch to HSE/PLL; initialize OTG_FS device with VBUS sensing disabled and PA3 divider; enumerate a minimal CDC/HID device reporting encoder delta and button mask; initialize SSD1306 at 0x3C with timeout/NACK handling; sample PA3 for VBUS; read PB0 for optional TPS2116 ST; blink PC13 LED at heartbeat; enable IWDG. Run the T0–T11 bring-up tests in section 1.7: visual/ohmmeter, USB-only, SWD-only, both/switchover, CC, enumeration, OLED/I²C, encoder/buttons, reset/boot, thermal soak, ESD/EMC pre-check, and debug-port protection.
10. **Fault injection and release gate.** Test USB unplug with SWD, SWD unplug with USB, both removed, USB attach while SWD supplies, SWD 3.4 V attach while USB supplies, VBUS brownout, OLED disconnect, I²C stuck low, encoder/button stuck, SWD 3V3 overcurrent, LDO short/overload, firmware hang/watchdog, and the intentional 10 kΩ D+ failure board. Record VOUT, source currents, ST/PA3, display state, and USB enumeration. Do not release a board that has not passed the back-feed and fault-injection matrix; "it enumerates" is not enough.
11. **Validation summary.** The five benches give the reference checkpoints: power OR min 3.2772002 V, max 3.3962 V, 373.018 mA return inrush, nA-level reverse currents; CC1 0.417348609 V with 102.614 ns rise, good D+ 2.99602372 V / 168.470 ns 10–90% fall, bad D+ 1.97831195 V / 732.654 ns; LDO baseline 3.31677383 V with 21.04 mV droop / 21.40 mV overshoot and 4.9218215 V Vin minimum; OLED 2.2 kΩ 186.405 ns 30–70% rise vs 4.7 kΩ 398.228 ns; encoder 10 nF 10 crossings/2.851 V bounce vs button 100 nF 2 crossings/0.597 V bounce. These are the lesson's numerical references, not production guarantees.

---

## 4. Circuit

### 4.1 Dual 3.3 V ORing with TPS2116: switchover and back-feed

**Netlist (`../embedded_sim/lesson35_power_or.cir`):**

```ngspice
* Lesson 35: dual 3.3 V ORing with TPS2116, switchover, backfeed
* Behavioral ideal-diode OR: higher source supplies load through 40 mOhm,
* reverse current blocked. Both sources present at t=0: SWD 3.40 V > USB 3.30 V.
* 100-101 us: SWD falls to 3.20 V; 200-201 us: SWD returns to 3.40 V;
* 300-301 us: USB unplugged; 400-401 us: SWD unplugged.
* Load: 20 mA baseline, steps to 120 mA at 40, 250 us; returns 20 mA at 140, 350 us.
Vusb usbsrc 0 PWL(0 3.3 300u 3.3 301u 0)
Rusb usbsrc usb 0.15
Cusb usb 0 4.7u
Vswd swdsrc 0 PWL(0 3.4 100u 3.4 101u 3.2 200u 3.2 201u 3.4 400u 3.4 401u 0)
Rswd swdsrc swd 0.15
Cswd swd 0 1u
* TPS2116 auto switchover/ideal-diode behavioral equivalent: 40 mOhm Ron
Vsen_u usb usb_ch 0
Bdu udiff 0 V = v(usb)-v(vout)
S1 usb_ch vout udiff 0 SW_OR
Vsen_w swd swd_ch 0
Bdw wdiff 0 V = v(swd)-v(vout)
S2 swd_ch vout wdiff 0 SW_OR
.model SW_OR SW(Ron=0.04 Roff=1G Vt=0 Vh=0)
Cout vout out_esr 10u
Resr out_esr 0 0.05
Cbyp vout 0 100n
Iload vout 0 PWL(0 20m 40u 20m 41u 120m 140u 120m 141u 20m 250u 20m 251u 120m 350u 120m 351u 20m)
.control
tran 0.05u 450u
setplot tran1
wrdata lesson35_power_or.txt v(vout) v(usb) v(swd) i(Vsen_u) i(Vsen_w)
.endc
.end
```

![Schematic — Lesson 35: dual 3.3 V ORing with TPS2116 switchover/backfeed](../figures/lesson-35-dual-3-3-v-oring-with-tps2116-switchover-backfeed.png)

![Waveform — Lesson 35: dual 3.3 V ORing with TPS2116 switchover/backfeed](../graphs/lesson35_power_or.png)

This bench is the behavioral equivalent of the two-source power mux, not a TPS2116 vendor model. `Vusb` is 3.30 V behind 0.15 Ω and 4.7 µF; `Vswd` is 3.40 V behind 0.15 Ω and 1 µF, falling to 3.20 V during 100–101 µs, returning to 3.40 V during 200–201 µs, and turning off during 400–401 µs; USB turns off during 300–301 µs. `S1` and `S2` are 40 mΩ switches controlled by the sign of `usb − vout` and `swd − vout`, so the higher source conducts and the lower source is reverse-blocked. `Cout` is 10 µF with 50 mΩ ESR plus 100 nF; `Iload` steps 20 → 120 mA at 41 µs, back to 20 mA at 141 µs, to 120 mA at 251 µs, and back to 20 mA at 351 µs. The data file has five vectors, so columns are `time, v(vout), t, v(usb), t, v(swd), t, i(Vsen_u), t, i(Vsen_w)`; the values are columns 1, 3, 5, 7, and 9.

Key results: `vout` minimum is 3.2772002 V at 139.925 µs and maximum is 3.3962 V at t = 0; the 0–300 µs range is 3.2772002–3.3962 V. At 100 µs `vout` is 3.3772 V; during the SWD fall it is 3.3608781 V at 101 µs, 3.3136504 V at 105 µs, 3.2834024 V at 110 µs, and 3.2773975 V at 120 µs, so the 100–120 µs range is 3.2773975–3.3772 V (99.8 mV). On SWD return, 200–202 µs gives `vout` 3.2962–3.3454711 V and a peak SWD inrush of 373.018 mA. At 300–301 µs, while SWD supplies 120 mA, the USB branch reverse current is about 1.6 nA (minimum −1.61378 nA); with both sources off at 400–401 µs the largest reverse current is about 3.4 nA (minimum −3.3962 nA). After both sources are removed, `vout` decays to 3.2962218 V at 450 µs. Those numbers show both requirements at once: no back-feed into the inactive source, and a bounded dip during handover.

### 4.2 USB-C CC sink and USB FS D+ 1.5 kΩ vs 10 kΩ

**Netlist (`../embedded_sim/lesson35_usb_c.cir`):**

```ngspice
* Lesson 35: USB-C CC sink and USB FS D+ 1.5k vs 10k
* CC1: source Rp 56 kOhm to VBUS (default USB power) and board Rd 5.1 kOhm.
* CC2: board Rd 5.1 kOhm only (passive cable connects one CC wire).
* D+: 1.5 kOhm (correct) vs 10 kOhm (wrong) pull-up to 3.3 V, 22 ohm series,
* 55.5 pF cable/ESD/connector load; host 15 kOhm pulldown applied at 10 us.
Vvbus vbus 0 PULSE(0 5 5u 1n 1n 100u 200u)
Rp cc1 vbus 56k
Rd1 cc1 0 5.1k
Ccc1 cc1 0 10p
Rd2 cc2 0 5.1k
Ccc2 cc2 0 10p
V3v3 v3 0 DC 3.3
Rpu_good v3 dp_good 1.5k
Rser_good dp_good dpc_good 22
Cgood dpc_good 0 55.5p
Rpu_bad v3 dp_bad 10k
Rser_bad dp_bad dpc_bad 22
Cbad dpc_bad 0 55.5p
Vhost en 0 PULSE(0 3.3 10u 10n 10n 100u 200u)
Rhost_good dpc_good host_good 15k
Shost_good host_good 0 en 0 SW_HOST
Rhost_bad dpc_bad host_bad 15k
Shost_bad host_bad 0 en 0 SW_HOST
.model SW_HOST SW(Ron=1 Roff=1G Vt=1.5 Vh=0)
.control
tran 0.005u 30u
setplot tran1
wrdata lesson35_usb_c.txt v(cc1) v(cc2) v(dpc_good) v(dpc_bad)
.endc
.end
```

![Schematic — Lesson 35: USB-C CC sink and USB FS D+ 1.5k vs 10k](../figures/lesson-35-usb-c-cc-sink-and-usb-fs-d-1-5k-vs-10k.png)

![Waveform — Lesson 35: USB-C CC sink and USB FS D+ 1.5k vs 10k](../graphs/lesson35_usb_c.png)

`Vvbus` applies 5 V at 5 µs. `Rp` is the 56 kΩ source pull-up to VBUS on CC1 with the board's 5.1 kΩ `Rd1`; CC2 has only the board's 5.1 kΩ `Rd2` (passive single-CC cable), and each CC node has 10 pF to ground. The two D+ branches compare the correct 1.5 kΩ pull-up against the wrong 10 kΩ pull-up, each through 22 Ω into 55.5 pF. At 10 µs `Vhost` closes the 15 kΩ host pulldowns through 1 Ω switches. The data file has four vectors, so the values are columns 1, 3, 5, and 7: `v(cc1)`, `v(cc2)`, `v(dpc_good)`, and `v(dpc_bad)`.

Key results: CC1 settles to 0.417348609 V and CC2 to 0 V; CC1's 10–90% rise is 102.614 ns (5.00545–5.10806 µs). Before host attach at 10 µs both D+ nodes are near 3.3 V (3.299995 V good, 3.299967 V bad). With the host attached, the good 1.5 kΩ branch settles to 2.99602372 V; its fall when the host attaches has a 10–90% time of 168.470 ns and a 30–70% time of 64.956 ns. The bad 10 kΩ branch settles to 1.97831195 V, with a 10–90% fall of 732.654 ns and a 30–70% fall of 282.522 ns. The 1.5 kΩ branch is the only one that provides a valid full-speed idle high; the 10 kΩ branch is kept in the bench as a documented failure mode.

### 4.3 USB 5 V to 3.3 V LDO load step and PTC drop

**Netlist (`../embedded_sim/lesson35_ldo.cir`):**

```ngspice
* Lesson 35: USB 5 V to 3.3 V LDO load step, PTC drop
* Behavioral Lesson 12 PNP LDO model, 3.3 V rail; Rptc lumps PTC and wiring.
Vvbus vbus 0 DC 5
Rptc vbus vin 0.5
Cin vin 0 4.7u
Cinv vin 0 100n
Vref vref 0 DC 1.2
* Behavioral error amplifier and PNP pass transistor (Lesson 12 model)
G1 0 ea fb vref 10m
R1 ea 0 100k
C1 ea 0 1n
E2 eb 0 ea 0 1
Rb eb base 100
Q1 out base vin 2N3906
.model 2N3906 PNP(Is=1.1f Xti=3 Eg=1.11 Vaf=75 Bf=180 Ne=1.5 Ise=1.1f Ikf=80m Xtb=1.5 Br=4 Nc=2 Isc=0 Ikr=0 Rc=0.5 Cjc=9p Mjc=0.4 Vjc=0.75 Fc=0.5 Cje=25p Mje=0.4 Vje=0.75 Tr=100n Tf=500p Itf=0.5 Vtf=4 Xtf=2 Rb=10)
R2 out fb 10k
R3 fb 0 5.7k
Cout out nc 10u
Resr nc 0 0.1
Cbyp out 0 100n
Iload out 0 PULSE(20m 120m 200u 1u 1u 500u 1.5m)
.control
tran 0.2u 1.5m
setplot tran1
wrdata lesson35_ldo.txt v(out) v(vin) v(vbus) i(Vvbus)
.endc
.end
```

![Schematic — Lesson 35: USB 5 V to 3.3 V LDO load step, PTC drop](../figures/lesson-35-usb-5-v-to-3-3-v-ldo-load-step-ptc-drop.png)

![Waveform — Lesson 35: USB 5 V to 3.3 V LDO load step, PTC drop](../graphs/lesson35_ldo.png)

`Vvbus` is 5 V; `Rptc` is the 0.5 Ω lumped PTC + wiring; `Cin`/`Cinv` are 4.7 µF + 100 nF at the LDO input; `Cout`/`Resr`/`Cbyp` model 10 µF with 0.1 Ω ESR plus 100 nF at the output. This is the Lesson 12 discrete PNP LDO with a behavioral gm error amplifier, not an AP2112K vendor model: it tests the scale, ESR step, PTC drop, and loop recovery, not the real regulator's stability, PSRR, or current limit. `Iload` steps 20 → 120 mA at 200 µs with 1 µs edges and returns at 700 µs; the run is 1.5 ms. The data file has four vectors, so the values are columns 1, 3, 5, and 7: `v(out)`, `v(vin)`, `v(vbus)`, and `i(Vvbus)`.

Key results: baseline `v(out)` is 3.31677383 V; the minimum is 3.29573663 V at 203.3 µs (21.0372 mV droop) and the maximum is 3.33817228 V at 704.1 µs (21.39845 mV overshoot); the ringing settles to the 3.31677 V baseline by about 800 µs and remains there to the end (at 750 µs it is still about 1.5 mV high). `v(vin)` baseline is 4.98982457 V, minimum 4.9218215 V at 211.3 µs, and steady at 4.93906872 V while delivering 120 mA. The output mean during the 120 mA plateau (450–700 µs) is 3.31599979 V. `i(Vvbus)` ranges from −156.357 mA to −0.17617 mA; baseline is −20.35086 mA and steady 120 mA is −121.86239 mA (the negative sign is current delivered from the 5 V source). The 21 mV droop is the 10 mV ESR step plus roughly 10 mV of capacitor discharge while the loop responds, as derived in section 2.3.

### 4.4 OLED I²C pull-up: 2.2 kΩ vs 4.7 kΩ at 100 pF

**Netlist (`../embedded_sim/lesson35_oled_i2c.cir`):**

```ngspice
* Lesson 35: OLED I2C pull-up, 2.2k vs 4.7k at 100 pF
Vcc vcc 0 DC 3.3
Rp_fast vcc fast 2.2k
Cb_fast fast 0 100p
Rp_slow vcc slow 4.7k
Cb_slow slow 0 100p
* Open-drain drivers: control high closes the switch to ground
Vdrive drive 0 PULSE(0 3.3 1u 1n 1n 5u 10u)
Sfast fast 0 drive 0 SW
Sslow slow 0 drive 0 SW
.model SW SW(Ron=20 Roff=1e9 Vt=1.5 Vh=0.2)
.control
tran 1n 12u
setplot tran1
wrdata lesson35_oled_i2c.txt v(fast) v(slow)
.endc
.end
```

![Schematic — Lesson 35: OLED I²C pull-up 2.2 kΩ vs 4.7 kΩ at 100 pF](../figures/lesson-35-oled-i2c-pull-up-2-2k-vs-4-7k-at-100-pf.png)

![Waveform — Lesson 35: OLED I²C pull-up 2.2 kΩ vs 4.7 kΩ at 100 pF](../graphs/lesson35_oled_i2c.png)

`Vcc` is 3.3 V. `fast` has a 2.2 kΩ pull-up and `slow` has 4.7 kΩ, each into 100 pF. `Vdrive` pulses high for 5 µs starting at 1 µs; the 1.5 V switches with 20 Ω on-resistance pull each line low (open-drain sink) and release it at 6 µs, so the falling edge and the rising edge both appear in the 12 µs run. The data file has two vectors, so the values are columns 1 and 3: `v(fast)` and `v(slow)`.

Key results: the 2.2 kΩ branch has a 30–70% rise of 186.405 ns, a 10–90% rise of 483.387 ns, and a 70–30% fall of 1.732 ns (between 70% and 30% of the 3.3 V rail; 1.691 ns using the actual waveform endpoints). The 4.7 kΩ branch has a 30–70% rise of 398.228 ns, a 10–90% rise of 1032.691 ns, and a 70–30% fall of 1.720 ns (1.701 ns using actual endpoints). The 2.2 kΩ rise passes the I²C Fast-mode 400 kHz 300 ns 30–70% limit; the 4.7 kΩ rise fails it. The falling edge is dominated by the 20 Ω open-drain sink and is rapid in both cases, so the pull-up choice is driven by rise time and sink current, not fall time. Keep in mind this bench's 100 pF is a representative bus load; measure the real board with the OLED module fitted.

### 4.5 Encoder and button RC filter: 10 nF vs 100 nF

**Netlist (`../embedded_sim/lesson35_encoder_debounce.cir`):**

```ngspice
* Lesson 35: encoder/button RC filter, 10 nF vs 100 nF
* Same contact bounce on three branches: raw (100 pF), encoder (10 nF), button (100 nF)
Vcc vcc 0 DC 3.3
Rpu_raw vcc raw 10k
Craw raw 0 100p
Sraw raw 0 vb 0 SWB
Rpu_enc vcc enc 10k
Cenc enc 0 10n
Senc enc 0 vb 0 SWB
Rpu_btn vcc btn 10k
Cbtn btn 0 100n
Sbtn btn 0 vb 0 SWB
.model SWB SW(Ron=1 Roff=1G Vt=1.5 Vh=0)
* Press at 1 ms, 200 us open/closed bounces, final closed at 1.8 ms;
* release at 5 ms, 200 us bounces, final open at 5.8 ms.
Vbounce vb 0 PWL(0 0 1m 0 1.005m 3.3 1.2m 3.3 1.205m 0 1.4m 0 1.405m 3.3 1.6m 3.3 1.605m 0 1.8m 0 1.805m 3.3 5m 3.3 5.005m 0 5.2m 0 5.205m 3.3 5.4m 3.3 5.405m 0 5.6m 0 5.605m 3.3 5.8m 3.3 5.805m 0 10m 0)
.control
tran 0.5u 10m
setplot tran1
wrdata lesson35_encoder_debounce.txt v(raw) v(enc) v(btn)
.endc
.end
```

![Schematic — Lesson 35: encoder/button RC filter 10 nF vs 100 nF](../figures/lesson-35-encoder-button-rc-filter-10-nf-vs-100-nf.png)

![Waveform — Lesson 35: encoder/button RC filter 10 nF vs 100 nF](../graphs/lesson35_encoder_debounce.png)

All three branches have the same 10 kΩ pull-up and the same behavioral bounce switch controlled by `vb`; the only difference is the capacitor: 100 pF raw, 10 nF encoder, 100 nF button. `Vbounce` switches the contacts at 1.005, 1.2, 1.405, 1.6, 1.805, 5.005, 5.2, 5.405, 5.6, and 5.805 ms, producing 200 µs class open/closed intervals with a final press at 1.8 ms and final release at 5.8 ms. The data file has three vectors, so values are columns 1, 3, and 5: `v(raw)`, `v(enc)`, `v(btn)`.

Key results at the 1.5 V threshold:

- Raw: 10 crossings at 1.00222, 1.20328, 1.40222, 1.60327, 1.80222, 5.00328, 5.20222, 5.40327, 5.60222, 5.80327 ms.
- 10 nF encoder: 10 crossings at 1.00223, 1.26327, 1.40222, 1.66326, 1.80222, 5.06327, 5.20222, 5.46326, 5.60222, 5.86326 ms; bounce peak 2.851 V; 10–90% rise 0.219729 ms.
- 100 nF button: 2 crossings at 1.00231 and 6.4087 ms; bounce peak 0.597 V; 10–90% rise 2.197291 ms.

The lower excursions on the raw and 10 nF traces (−0.0047 V and −0.2456 V minimum) are numerical artifacts of the ideal switch and the 0.5 µs sample grid, not a real negative voltage; the 100 nF trace stays near 0 V (minimum 0.00033 V). The important result is the crossing count: 10 nF still passes the 200 µs bounce into logic crossings and therefore needs firmware debounce, while 100 nF rejects the bounce below VIL but still requires firmware debounce for real switches. Section 2.5 gives the hand calculations and the speed budget.

### 4.6 Board-level schematic and connection tables

The five benches above are the circuit-level models. The complete board schematic adds the STM32F411CEU6 minimum system, the USB-C/USBLC6 front end, the protected SWD header, the OLED header, and the encoder/button networks. The netlist below is an ASCII schematic of the board-level connections; the detailed pin map is in section 1.4 and the reference designators match the BOM in section 4.7.

```text
  USB-C J1 (left edge, 16-pin USB 2.0 receptacle)
    VBUS A4/A9/B4/B9 ──┬── D1 5 V TVS ── GND
                       ├── U2 pin 5 (USBLC6-2SC6 VBUS)
                       └── F1 500 mA PPTC ── VBUS_PROT
    CC1 A5 ─── R1 5.1 kΩ ── GND
    CC2 B5 ─── R2 5.1 kΩ ── GND
    D+  A6/B6 ─ U2 pins 1–6 ── R3 22 Ω ── PA12 (U1 pin 33)
                                   └── R5 1.5 kΩ to 3V3 (DNP if F411 internal pull-up used)
    D−  A7/B7 ─ U2 pins 3–4 ── R4 22 Ω ── PA11 (U1 pin 32)
    GND A1/A12/B1/B12 + shield tabs ── GND (multiple short vias to L2)

  USB 5 V → 3.3 V LDO
    VBUS_PROT ── C12 4.7 µF + C13 100 nF ── GND
    VBUS_PROT ── U3 AP2112K-3.3 pin 1 VIN; pin 3 EN ── VBUS_PROT
    U3 pin 2 GND; pin 4 NC; pin 5 VOUT = LDO_3V3
    LDO_3V3 ── C14 10 µF + C15 100 nF ── GND ── U4 pin 3 VIN1

  Protected SWD header J2 (top-left, 4-pin 2.54 mm, keyed, "3V3 ONLY — NO 5V")
    J2 pin 1 (3V3) ── D2 3.3 V ESD clamp ── F2 200 mA PPTC ── VIN2_SWD
    VIN2_SWD ── C16 1 µF ── GND ── U4 pin 6 VIN2
    J2 pin 2 (SWDIO) ── U5 low-cap ESD ── PA13 (U1 pin 34)
    J2 pin 3 (SWCLK) ── U5 low-cap ESD ── PA14 (U1 pin 37)
    J2 pin 4 (GND) ── GND

  TPS2116 power mux U4 (DRL, SOT-23-8)
    pin 1 GND; pin 4 PR1 ── GND; pin 5 MODE ── GND
    pin 2, pin 7 VOUT = 3V3 rail
    pin 8 ST (open drain) ── R17 100 kΩ ── 3V3; optional tap to PB0 (U1 pin 18)
    3V3 ── C7 10 µF + C8 100 nF ── GND (at U4 output / U1)

  VBUS sense
    VBUS_PROT ── R6 100 kΩ ── PA3 (U1 pin 13) ── R7 47 kΩ ── GND
    PA3 ── C18 100 nF ── GND

  OLED header J3 (top/upper, 4-pin 2.54 mm; verify the actual module pin order)
    J3 pin 1 GND; pin 2 3V3
    J3 pin 3 SCL ── PB6 (U1 pin 42) ── R9 2.2 kΩ ── 3V3
    J3 pin 4 SDA ── PB7 (U1 pin 43) ── R10 2.2 kΩ ── 3V3

  Encoder ENC1 (below OLED, clickable EC11-style)
    ENC1 A ── PA6 (U1 pin 16) ── R11 10 kΩ to 3V3; C23 10 nF to GND
    ENC1 B ── PA7 (U1 pin 17) ── R12 10 kΩ to 3V3; C24 10 nF to GND
    ENC1 push ── PB12 (U1 pin 25) ── R13 10 kΩ to 3V3; C22 100 nF to GND; other side GND
    ENC1 common ── GND

  Three user buttons (BTN1/BTN2 left of encoder, BTN3 right)
    BTN1 SW2: PA0 (pin 10) ── R14 10 kΩ to 3V3; C19 100 nF to GND; switch to GND
    BTN2 SW3: PA1 (pin 11) ── R15 10 kΩ to 3V3; C20 100 nF to GND; switch to GND
    BTN3 SW4: PA2 (pin 12) ── R16 10 kΩ to 3V3; C21 100 nF to GND; switch to GND

  STM32F411CEU6 U1 support (UFQFPN48, exposed pad 49)
    VDD 24/36/48 ── C3/C4/C5 100 nF each ── GND; VBAT 1 ── 3V3, C6 100 nF
    VSS 23/35/47 ── GND; EP 49 ── GND via array under package
    VDDA/VREF+ 9 ── FB1 ferrite (or 10 Ω) ── 3V3; C10 1 µF + C11 100 nF
    VSSA/VREF− 8 ── GND
    VCAP_1 22 ── C9 4.7 µF ceramic ── GND (ESR < 1 Ω; no other load/test point)
    PH0 5 ── Y1 8 MHz ── PH1 6; C1/C2 18 pF to GND (for CL = 12 pF crystal)
    NRST 7 ── R18 10 kΩ to 3V3; C17 100 nF to GND; SW1 reset tactile to GND
    BOOT0 44 ── R19 10 kΩ to GND; J4 jumper to 3V3
    PB2/BOOT1 20 ── R20 10 kΩ to GND
    3V3 ── R8 1 kΩ ── D3 user LED ── PC13 (pin 2), active low
```

**Key IC pin connections.**

| Ref | Part | Pinout and board connections |
|---|---|---|
| U2 | USBLC6-2SC6, SOT-23-6 | 1 D+ connector side; 2 GND; 3 D− connector side; 4 D− MCU side; 5 connector VBUS before PTC; 6 D+ MCU side |
| U3 | AP2112K-3.3, SOT-23-5 | 1 VIN = VBUS_PROT; 2 GND; 3 EN = VBUS_PROT; 4 NC; 5 VOUT = LDO_3V3 (feeds TPS2116 VIN1) |
| U4 | TPS2116DRL, SOT-23-8 | 1 GND; 2 VOUT; 3 VIN1 = LDO_3V3; 4 PR1 = GND; 5 MODE = GND; 6 VIN2 = VIN2_SWD; 7 VOUT; 8 ST open-drain status → R17 → 3V3 / optional PB0 |
| U1 | STM32F411CEU6, UFQFPN48 | See the pin map in section 1.4; the exposed pad 49 and VSS pins return to L2 GND |

**Connector pinouts.** These are the board-side pin orders; label them on the silkscreen and verify the purchased parts/modules.

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Notes |
|---|---|---|---|---|---|
| J1 USB-C | VBUS (A4/A9/B4/B9) | D+ (A6/B6) | D− (A7/B7) | GND/shield (A1/A12/B1/B12) | 16-pin USB 2.0 receptacle; CC1 A5, CC2 B5; short wide shield/GND vias |
| J2 SWD | 3V3 | SWDIO | SWCLK | GND | Keyed/shrouded; **3.3 V only — never 5 V**; F2 + D2 + U5 at header |
| J3 OLED | GND | 3V3 | SCL | SDA | 2.54 mm 4-pin; many modules use a different order — check before plugging in |
| J4 BOOT0 | BOOT0 | 3V3 | — | — | Fit jumper to enter STM32 ROM bootloader; remove for normal flash boot |

**Schematic review notes.**

- The external D+ pull-up footprint R5 is kept exactly as specified, but it is **DNP by default** if firmware uses the F411 internal 1.5–2.1 kΩ pull-up; fit R5 only if the internal pull-up is held off (`OTG_FS_DCTL.SDIS = 1`). Never fit both pull-ups in parallel.
- The 1.5 kΩ pull-up/R3 connection is on the MCU side of the 22 Ω series resistor, matching the bench topology. Place R3/R4 and R5 close to U1; place U2, D1, and F1 next to J1.
- U4 is a power mux, not a regulator. With MODE = GND and PR1 = GND it passes the higher of VIN1/VIN2; its output is the selected input minus the pass-switch drop. If the SWD supply is 3.0 V, the 3.3 V rail becomes about 3.0 V, not regulated 3.3 V.
- U4 ST is pulled up to VOUT (3V3) through R17. High means VIN1/USB is selected; low means VIN2/SWD is selected, both are off, or thermal shutdown is active. The optional PB0 connection must not load ST so heavily that its low level rises.
- The SWD 3V3 pin is protected by F2, D2, and the reverse-current blocking of U4, but none of those parts turns a 5 V debug supply into 3.3 V. A 5 V connection exceeds the 3.3 V rail and can destroy U1/U3/U4 and the OLED. The keyed connector and "SWD 3V3 ONLY — NO 5V" silkscreen are part of the protection.
- The OLED header is 3.3 V. If the module has its own 3.3 V regulator, confirm its input/output arrangement before connecting; if it has onboard I²C pull-ups, account for them in parallel with R9/R10 or leave R9/R10 unpopulated as appropriate.
- J2/J3/J4 pin 1 markings and the reset button (SW1) must be visually distinct from BTN1–BTN3. Keep the debug cable away from the OLED and encoder.

### 4.7 Bill of materials and build notes

This is a teaching BOM, not a production AVL. Check lifecycle, package, tolerance, voltage rating, and derating for the actual vendor parts. Passive reference designators match section 4.6.

| Ref | Part / value | Package | Qty | Notes |
|---|---|---|---:|---|
| U1 | STM32F411CEU6 | UFQFPN48 7 × 7 mm, EP | 1 | 512 KB flash, 128 KB SRAM, USB OTG FS; solder exposed pad to L2 |
| U2 | USBLC6-2SC6 | SOT-23-6 | 1 | USB D+/D−/VBUS ESD array; low capacitance |
| U3 | AP2112K-3.3 | SOT-23-5 | 1 | 600 mA LDO; 4.7 µF + 100 nF in, 10 µF + 100 nF out; verify MLCC derating |
| U4 | TPS2116DRL | SOT-23-8 (DRL) | 1 | 1.6–5.5 V, 2.5 A power mux; MODE = PR1 = GND; 40 mΩ typical at 3.3 V |
| U5 | Low-capacitance 3.3 V ESD array | SOT-23-6 or equivalent | 1 | SWDIO/SWCLK ESD clamp at J2; verify standoff and capacitance |
| D1 | 5 V TVS | SMA/SOD-323 or equivalent | 1 | VBUS at J1; verify clamping voltage against U2/U3 absolute maximum and surge requirement |
| D2 | 3.3 V ESD/TVS clamp | SOD-323 or equivalent | 1 | SWD 3V3 at J2; 3.3 V working voltage; verify capacitance |
| D3 | User LED | 0603/0805 | 1 | With R8 1 kΩ from 3V3 to PC13; ~1.3 mA |
| F1 | PPTC, 500 mA hold | 1206/1812 or equivalent | 1 | VBUS input; verify hold current at max ambient and voltage rating |
| F2 | PPTC, 200 mA hold | 0603/0805 or equivalent | 1 | SWD 3V3; series protection, not a precision current source |
| J1 | USB-C receptacle, 16-pin, USB 2.0 | SMT | 1 | USB 2.0 only; tie A/B power and data pins; shield tabs to GND |
| J2 | 4-pin 2.54 mm keyed/shrouded header | TH/SMT | 1 | 3V3, SWDIO, SWCLK, GND; pin 1 marked |
| J3 | 4-pin 2.54 mm header | TH/SMT | 1 | GND, 3V3, SCL, SDA; verify OLED module pin order |
| J4 | 2-pin 2.54 mm jumper header | TH | 1 | BOOT0 to 3V3; removable |
| SW1 | Tactile switch, reset | TH/SMT | 1 | NRST to GND; separate from user buttons |
| SW2–SW4 | Tactile switches, BTN1–BTN3 | TH/SMT | 3 | Active low to GND; two left of encoder, one right |
| ENC1 | EC11-style quadrature encoder with push switch | TH | 1 | Below OLED; A/B/push/common; select detent/PPR and shaft height |
| Y1 | 8 MHz crystal, CL = 12 pF target | SMD 3225/2016 or HC-49 | 1 | Verify ESR, drive level, and load capacitance; C1/C2 18 pF nominal |
| FB1 | Ferrite bead for VDDA (or 10 Ω alternative) | 0603/0805 | 1 | With C10 1 µF + C11 100 nF; verify DC resistance/current |
| R1, R2 | 5.1 kΩ, 1% | 0603 | 2 | Independent CC1/CC2 Rd to GND; do not share |
| R3, R4 | 22 Ω, 1% | 0603 | 2 | USB D+/D− series, near U1 |
| R5 | 1.5 kΩ, 1% | 0603 | 1 | External D+ pull-up footprint; DNP by default with F411 internal pull-up; never parallel both |
| R6, R7 | 100 kΩ / 47 kΩ, 1% | 0603 | 2 | VBUS divider to PA3 (0.32 × VBUS); C18 100 nF |
| R8 | 1 kΩ, 1% | 0603 | 1 | PC13 LED current limit |
| R9, R10 | 2.2 kΩ, 1% | 0603 | 2 | OLED I²C pull-ups; verify module onboard pull-ups |
| R11–R16 | 10 kΩ, 1% | 0603 | 6 | Encoder A/B, encoder push, BTN1–BTN3 pull-ups |
| R17 | 100 kΩ, 1% | 0603 | 1 | TPS2116 ST pull-up; optional PB0 status tap |
| R18 | 10 kΩ, 1% | 0603 | 1 | NRST pull-up to 3V3 |
| R19, R20 | 10 kΩ, 1% | 0603 | 2 | BOOT0 and PB2/BOOT1 pull-downs |
| C1, C2 | 18 pF C0G/NP0 | 0603 | 2 | Crystal load caps for CL = 12 pF; adjust to actual crystal |
| C3–C6, C8, C11, C13, C15, C17–C22 | 100 nF X7R, 16 V | 0603 | 14 | VDD decoupling (C3–C5), VBAT (C6), 3V3/mux (C8), VDDA (C11), LDO in/out (C13/C15), NRST (C17), VBUS sense (C18), buttons/encoder push (C19–C22) |
| C7, C14 | 10 µF X5R/X7R, 10 V or 16 V | 0805 | 2 | C7 at TPS2116 VOUT/U1; C14 at LDO output; verify DC-bias derating |
| C9 | 4.7 µF ceramic, ESR < 1 Ω | 0603/0805 | 1 | VCAP_1 (pin 22) only; place at pin; do not load |
| C10 | 1 µF X7R, 10 V | 0603 | 1 | VDDA filter with C11 |
| C12 | 4.7 µF X7R/X5R, 10 V/16 V | 0805 | 1 | LDO input; check effective capacitance at 5 V |
| C16 | 1 µF X7R, 10 V | 0603 | 1 | TPS2116 VIN2 local decoupling |
| C23, C24 | 10 nF X7R, 16 V | 0603 | 2 | Encoder A/B RC filter; firmware debounce mandatory |
| TP1–TP12 | Test points/solder pads | — | 12 | VBUS_PROT, 3V3, GND, NRST, SWDIO, SWCLK, SCL, SDA, ENC A, ENC B, PA3, ST/PB0 |
| PCB | 80 × 55 mm, 4-layer, 1.6 mm FR4, 1 oz Cu, ENIG, M3 holes | — | 1 | L1 signal/GND–power–signal; controlled-impedance USB pair; verify fab stackup |

**Build notes.**

- Fit R5 **or** use the F411 internal pull-up, never both. Record which choice was made on the bring-up sheet; measure D+ idle with the host attached (about 3.0 V) and confirm enumeration.
- The 10 µF and 4.7 µF MLCCs need effective-capacitance checks at their DC bias; an 0805 10 V X5R part can lose a substantial fraction of its nominal capacitance. The AP2112K is ceramic-compatible, but verify its minimum effective output capacitance and stability from the datasheet.
- The OLED module is not included in the BOM as a bare part because its pin order, onboard regulator, and pull-ups vary. Acquire a verified 3.3 V, I²C, 128 × 64 SSD1306 module with the pin order documented and matching J3, or make a small keyed adapter.
- The EC11 encoder is electromechanical: confirm the A/B phase for clockwise rotation, detent count, and push-switch pinout before soldering. The RC values assume a 10 kΩ pull-up and a switch to GND; if the selected encoder has a different internal arrangement, adjust the network.
- The SWD header/pin order is a board-specific 4-pin order (3V3, SWDIO, SWCLK, GND). Verify the debug probe's cable pinout and orientation before connecting; many probes use a different 4-pin/10-pin order. Do not rely on colour alone; use pin 1 marking and continuity.
- The TVS/ESD parts must be selected so their clamp voltage at the expected surge/ESD current stays below the absolute maximum of U2/U3/U1 and the connector; a generic "5 V TVS" part number is not enough.

### 4.8 Schematic-to-layout handoff checklist

1. **Power-path placement.** J1 → D1/U2/F1 → U3/C12/C13 → U4 → C7/C8 → U1/Oled/UI. Keep the VBUS loop, TPS2116 input/output capacitors, and LDO capacitors tight; use the 3.3 V pour on L3 and wide copper at the connector/LDO.
2. **USB pair.** J1 → U2 → R3/R4 → U1 on L1 over solid L2; D+ and D− matched ±0.15 mm; 90 Ω differential per fab; ESD at J1; series 22 Ω near U1; no stubs/vias/layer changes; keep crystal, encoder, and button traces away.
3. **MCU support.** UFQFPN48 exposed-pad via array to L2; 100 nF at VDD 24/36/48 and VBAT 1; VCAP_1 4.7 µF at pin 22; VDDA filter and 1 µF + 100 nF at pin 9; crystal and 18 pF load caps within a few millimetres of PH0/PH1 with ground guard and no traces beneath; NRST short and guarded; BOOT0/PB2 pull-downs near pins.
4. **SWD.** Keyed J2 at top-left with F2/D2/U5 and short protected traces to PA13/PA14; clearly mark "3V3 ONLY — NO 5V"; do not route SWD through the OLED/encoder area.
5. **UI/OLED.** OLED header at top with 2.2 kΩ pull-ups; encoder below OLED; BTN1/BTN2 left, BTN3 right; reset separate near the edge; RC networks near U1; test points accessible.
6. **Ground/planes.** L2 unbroken under USB, crystal, NRST, ESD returns; L3 3.3 V pour with local 5 V island only at USB/LDO; stitch L2/L3/L4 ground; keep mounting holes isolated or optionally grounded per enclosure plan.
7. **DFM and silkscreen.** Check USB-C shell keepout/edge setback, UFQFPN paste/stencil and via-in-pad treatment, connector pin 1 labels, OLED pin order, polarity marks, and fab impedance coupon; print board revision and assembly options (R5 DNP, etc.) on the silkscreen or build sheet.

The firmware contract, bring-up tests T0–T11, and fault-injection matrix are in sections 1.7 and 1.8. The board does not release until the back-feed tests, USB enumeration, I²C rise time, debounce behavior, and protection checks in those tables pass with recorded evidence.

---

## 5. Analysis commands

```bash
cd embedded_sim
ngspice -b lesson35_power_or.cir
ngspice -b lesson35_usb_c.cir
ngspice -b lesson35_ldo.cir
ngspice -b lesson35_oled_i2c.cir
ngspice -b lesson35_encoder_debounce.cir
```

Some ngspice 36 `.control` decks return a nonzero shell status in batch mode even though the analysis completes. Check the `.log` for errors and confirm the `.txt` file was refreshed; do not rely on the exit code alone.

Analyze the five benches:

```python
import numpy as np


def crossing(t, v, th, rising=True, after=0.0, before=1e9):
    idx = np.where((t >= after) & (t <= before))[0]
    for i in idx[:-1]:
        if rising and v[i] <= th < v[i + 1]:
            return t[i] + (th - v[i]) / (v[i + 1] - v[i]) * (t[i + 1] - t[i])
        if (not rising) and v[i] >= th > v[i + 1]:
            return t[i] + (th - v[i]) / (v[i + 1] - v[i]) * (t[i + 1] - t[i])
    return None


# Power OR: time, vout, time, vusb, time, vswd, time, i(Vsen_u), time, i(Vsen_w)
d = np.loadtxt("lesson35_power_or.txt")
t, vout, vusb, vswd, iu, iw = (d[:, 0], d[:, 1], d[:, 3], d[:, 5],
                               d[:, 7], d[:, 9])
print("POWER OR")
print("vout min/max", vout.min(), t[np.argmin(vout)] * 1e6,
      vout.max(), t[np.argmax(vout)] * 1e6)
for a, b in ((100e-6, 120e-6), (200e-6, 202e-6),
             (300e-6, 301e-6), (400e-6, 401e-6)):
    m = (t >= a) & (t <= b)
    print(f"{a*1e6:.0f}-{b*1e6:.0f} us: vout {vout[m].min():.8f}-{vout[m].max():.8f}, "
          f"iu {iu[m].min():.3e}, iw {iw[m].min():.3e}")
print("vout 100/120/450 us",
      vout[np.argmin(abs(t - 100e-6))],
      vout[np.argmin(abs(t - 120e-6))], vout[-1])

# USB-C: time, cc1, time, cc2, time, dpc_good, time, dpc_bad
d = np.loadtxt("lesson35_usb_c.txt")
t, cc1, cc2, good, bad = (d[:, 0], d[:, 1], d[:, 3], d[:, 5], d[:, 7])
print("USB-C")
tr1 = crossing(t, cc1, 0.1 * cc1[-1], True, 4.9e-6)
tr9 = crossing(t, cc1, 0.9 * cc1[-1], True, 4.9e-6)
print("cc1/cc2 final", cc1[-1], cc2[-1], "cc rise 10-90 ns", (tr9 - tr1) * 1e9)
for name, v in (("good", good), ("bad", bad)):
    lo, hi = v[-1], 3.3
    f10 = crossing(t, v, lo + 0.1 * (hi - lo), False, 9.9e-6)
    f30 = crossing(t, v, lo + 0.3 * (hi - lo), False, 9.9e-6)
    f70 = crossing(t, v, lo + 0.7 * (hi - lo), False, 9.9e-6)
    f90 = crossing(t, v, lo + 0.9 * (hi - lo), False, 9.9e-6)
    print(name, "final", v[-1], "fall 30-70 ns", (f30 - f70) * 1e9,
          "10-90 ns", (f10 - f90) * 1e9)

# LDO: time, vout, time, vin, time, vbus, time, i(Vvbus)
d = np.loadtxt("lesson35_ldo.txt")
t, vout, vin, iv = d[:, 0], d[:, 1], d[:, 3], d[:, 7]
base = vout[np.argmin(abs(t - 100e-6))]
print("LDO")
print("baseline/min/max", base, vout.min(), t[np.argmin(vout)] * 1e6,
      vout.max(), t[np.argmax(vout)] * 1e6)
print("droop/overshoot mV", (base - vout.min()) * 1e3,
      (vout.max() - base) * 1e3)
print("vin base/min/steady", vin[np.argmin(abs(t - 100e-6))], vin.min(),
      vin[np.argmin(abs(t - 500e-6))])
m = (t >= 450e-6) & (t <= 700e-6)
print("out mean 450-700 us", vout[m].mean())
print("iv base/steady/min/max", iv[np.argmin(abs(t - 100e-6))],
      iv[np.argmin(abs(t - 500e-6))], iv.min(), iv.max())

# OLED I2C: time, fast, time, slow
d = np.loadtxt("lesson35_oled_i2c.txt")
t, fast, slow = d[:, 0], d[:, 1], d[:, 3]
print("OLED I2C")
for name, v in (("2.2k", fast), ("4.7k", slow)):
    lo, hi = v.min(), v.max()
    r10 = crossing(t, v, lo + 0.1 * (hi - lo), True, 5.5e-6)
    r30 = crossing(t, v, lo + 0.3 * (hi - lo), True, 5.5e-6)
    r70 = crossing(t, v, lo + 0.7 * (hi - lo), True, 5.5e-6)
    r90 = crossing(t, v, lo + 0.9 * (hi - lo), True, 5.5e-6)
    f7 = crossing(t, v, 0.7 * 3.3, False, 0.5e-6, 2e-6)
    f3 = crossing(t, v, 0.3 * 3.3, False, 0.5e-6, 2e-6)
    print(name, "rise 30-70 ns", (r70 - r30) * 1e9,
          "10-90 ns", (r90 - r10) * 1e9, "fall 70-30 ns", (f3 - f7) * 1e9)

# Encoder/button: time, raw, time, enc, time, btn
d = np.loadtxt("lesson35_encoder_debounce.txt")
t, raw, enc, btn = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
print("ENCODER/BUTTON")
for name, v in (("raw", raw), ("enc", enc), ("btn", btn)):
    cr = []
    for i in range(len(t) - 1):
        if v[i] <= 1.5 < v[i + 1] or v[i] >= 1.5 > v[i + 1]:
            cr.append(t[i] + (1.5 - v[i]) / (v[i + 1] - v[i]) * (t[i + 1] - t[i]))
    print(name, len(cr), "crossings at ms",
          [round(x * 1e3, 5) for x in cr],
          "min/max", round(float(v.min()), 4), round(float(v.max()), 4))
```

Compute the hand-design numbers:

```python
import math

# Clock and PLL
print("PLL input/VCO/sys/USB MHz", 8 / 4, (8 / 4) * 192, (8 / 4) * 192 / 4, (8 / 4) * 192 / 8)
print("load caps 12/20 pF", 2 * (12 - 3), 2 * (20 - 3))

# CC and D+ attach
print("CC V", 5 * 5.1 / (56 + 5.1), "Rth k", 56 * 5.1 / (56 + 5.1))
print("CC 10-90 ns", math.log(9) * (56e3 * 5.1e3 / (56e3 + 5.1e3)) * 10e-12 * 1e9)
for Rpu in (1500, 1800, 10000):
    v = 3.3 * 15000 / (15000 + Rpu + 22 + 1)
    tau = (Rpu * 15000 / (Rpu + 15000) + 23) * 55.5e-12
    print("D+ Rpu", Rpu, "V", v, "tau ns", tau * 1e9,
          "30-70 ns", math.log(7 / 3) * tau * 1e9,
          "10-90 ns", math.log(9) * tau * 1e9)
Rpar = 1500 * 1800 / (1500 + 1800)
print("parallel 1.5k/1.8k", Rpar, "V", 3.3 * 15000 / (15000 + Rpar + 23))

# LDO step and thermal
print("LDO 100 mA droop mV (100 mOhm ESR, 1 us, 10.1 uF)",
      100e-3 * 0.1 * 1e3 + 100e-3 * 1e-6 / 10.1e-6 * 1e3)
print("LDO 100 mA droop mV (50 mOhm ESR, 1.5 us)",
      100e-3 * 0.05 * 1e3 + 100e-3 * 1.5e-6 / 10.1e-6 * 1e3)
print("LDO P at 5.0/5.25 V", (5.0 - 3.3) * 0.1, (5.25 - 3.3) * 0.1)
print("LDO rise C", (5.25 - 3.3) * 0.1 * 220, "Tj at 60 C", 60 + (5.25 - 3.3) * 0.1 * 220)

# I2C
for R in (1500, 2200, 4700):
    tau = R * 200e-12
    print("I2C", R, "200 pF tau ns", tau * 1e9,
          "30-70 ns", math.log(7 / 3) * tau * 1e9,
          "10-90 ns", math.log(9) * tau * 1e9,
          "sink mA at 0.4 V", (3.3 - 0.4) / R * 1e3)
print("max R for 300 ns at 200 pF", 300e-9 / (math.log(7 / 3) * 200e-12))

# Encoder/button RC
for C in (10e-9, 47e-9, 100e-9):
    print("RC C nF", C * 1e9, "bounce peak 200 us",
          3.3 * (1 - math.exp(-200e-6 / (10e3 * C))),
          "10-90 ms", math.log(9) * 10e3 * C * 1e3)
print("min C for 0.99 V peak, 200 us",
      200e-6 / (math.log(3.3 / (3.3 - 0.99)) * 10e3) * 1e9, "nF")

# USB pair and VBUS divider
print("edge mismatch ps 1.5/0.15 mm", 1.5 / 0.172, 0.15 / 0.172)
print("USB UI ns", 1 / 12e6 * 1e9)
print("VBUS sense ratio/5V/4.75V", 47 / 147, 5 * 47 / 147, 4.75 * 47 / 147)
print("VBUS divider Rth k, tau ms", 100 * 47 / 147, 100 * 47 / 147 * 1e3 * 100e-9 * 1e3)
print("budget mA", 45 + 20 + 1.3 + 0.7 + 1.3 + 0.034 + 0.1 + 10)
```

---

## 6. Comparison table

| Quantity | Hand | Simulation | Difference | Why |
|---|---:|---:|---:|---|
| Power OR, 20 mA, SWD 3.40 V | 3.3962 V | 3.3962 V | 0 V | $V_S - I_L(R_S+R_{ON})$ |
| Power OR, 120 mA, SWD 3.40 V | 3.3772 V | 3.3772 V (100 µs) | 0 V | 0.19 Ω total drop |
| USB branch at 120 mA | 3.2772 V | 3.2772002 V min at 139.925 µs | 0.0002 mV | Loaded USB value |
| SWD fall 3.40 → 3.20 V handover | ~8.4 µs for 100 mV | 100–120 µs range 3.2773975–3.3772 V | — | Cap discharge into 120 mA |
| Real TPS2116 handover estimate | ~74 mV for 6.2 µs | Behavioral bench has no fixed tSW | — | Replace switch with vendor model |
| Return from 3.20 → 3.40 V, 200–202 µs | 0.55 A ideal step | 373.018 mA peak, 3.2962–3.3454711 V | — | 1 µs ramp and loop resistance |
| Reverse current, USB off 300–301 µs | ~0 A (blocked) | −1.6 nA min | — | Ideal open switch |
| Both sources off 400–401 µs | ~0 A | −3.4 nA min | — | Ideal open switches; real TPS2116 µA-class leakage |
| Output decay after both off | 97.0 mV in 49 µs | 99.978 mV (3.3962 → 3.2962218 V at 450 µs) | 3.0 mV | 20 mA into 10.1 µF |
| CC1 with 56 kΩ Rp, 5.1 kΩ Rd | 0.41735 V | 0.417348609 V | ~0 V | Divider |
| CC Thevenin R, 10 pF | 4.674 kΩ, τ 46.74 ns | 10–90% 102.614 ns | 0.05 ns | 2.197τ |
| CC2 with passive cable | 0 V | 0 V | 0 V | Only one CC wire connected |
| D+ good 1.5 kΩ + 15 kΩ host | 2.9958 V | 2.99602372 V | 0.2 mV | 22 Ω + 1 Ω switch |
| D+ bad 10 kΩ + 15 kΩ host | 1.97818 V | 1.97831195 V | 0.1 mV | Fails full-speed idle |
| D+ good fall τ / 30–70% / 10–90% | 76.9 / 65.2 / 169 ns | 76.9 ns / 64.956 / 168.470 ns | < 0.5 ns | 55.5 pF load |
| D+ bad fall τ / 30–70% / 10–90% | 334.2 / 283 / 734 ns | 334.2 ns / 282.522 / 732.654 ns | < 1.5 ns | 10 kΩ × 55.5 pF |
| LDO setpoint from 1.2 V ref | 3.3053 V | baseline 3.31677383 V | 11.5 mV | Behavioral finite loop gain |
| LDO input at 20 mA, 0.5 Ω Rptc | 4.9898 V | 4.98982457 V | ~0 V | 10.2 mV PTC drop |
| LDO input at 120 mA | 4.9391 V | 4.93906872 V | ~0 V | 60.9 mV drop at 121.86 mA |
| LDO droop at 200 µs step | ~19.9 mV | 21.0372 mV at 203.3 µs | 1.1 mV | 10 mV ESR + cap/loop |
| LDO overshoot at 700 µs release | — | 21.39845 mV at 704.1 µs | — | Loop recovery |
| LDO 120 mA plateau output | ~3.316 V | 3.31599979 V mean | ~0 | Load regulation |
| USB source current at 120 mA | ~−121.86 mA | −121.86239 mA | ~0 | Negative sign = delivered |
| LDO dissipation at 100 mA, 5.25 V | 0.195 W | — | — | Thermal estimate, not bench |
| I²C 2.2 kΩ, 100 pF 30–70% rise | 186.4 ns | 186.405 ns | ~0 ns | 0.847RC |
| I²C 2.2 kΩ, 100 pF 10–90% rise | 483.4 ns | 483.387 ns | ~0 ns | 2.197RC |
| I²C 4.7 kΩ, 100 pF 30–70% rise | 398.2 ns | 398.228 ns | ~0 ns | Passes 100 kHz only |
| I²C 4.7 kΩ, 100 pF 10–90% rise | 1032.7 ns | 1032.691 ns | ~0 ns | 2.197RC |
| I²C 70–30% fall at 100 pF | ~1.4 ns open-drain + 20 Ω | 1.732 / 1.720 ns | — | Threshold/endpoint choices |
| Encoder 10 nF 10–90% rise | 219.7 µs | 219.729 µs | ~0 µs | 2.197RC |
| Button 100 nF 10–90% rise | 2.197 ms | 2.197291 ms | ~0 ms | 2.197RC |
| Encoder 10 nF bounce peak | 2.85 V | 2.851 V | 1 mV | 200 µs into 100 µs τ |
| Button 100 nF bounce peak | 0.597 V | 0.597 V | ~0 V | 200 µs into 1 ms τ |
| Raw/10 nF/100 nF threshold crossings | 10 / 10 / 2 | 10 / 10 / 2 | 0 | 1.5 V threshold |
| 47 nF bounce peak / 10–90% rise | 1.14 V / 1.033 ms | 47 nF variant 1.0327 ms | — | Not used; peak > 0.99 V VIL |
| Clock from 8 MHz HSE | 2 MHz / 336 MHz / 84 MHz / 48 MHz | — | — | PLLM/N/P/Q |
| Flash wait states at 84 MHz, 3.3 V | 2 WS | — | — | RM0383 Table 5 |
| USB pair mismatch 0.15 mm | 0.9 ps | — | — | 0.172 mm/ps, UI 83.3 ns |
| Power budget | 78.4 mA | — | — | 100 mA design target |

The five benches confirm the hand derivations within the tolerances of the simplified models. The power-OR bench confirms the loaded drops, handover dip, return inrush, and absence of reverse current with ideal switches; the real TPS2116 still needs a vendor-model or hardware check for its 6.2 µs switchover, soft-start, and leakage. The USB-C bench confirms the 0.417 V CC divider and shows why a 10 kΩ D+ pull-up fails. The LDO bench confirms the ~20 mV load-step excursion and PTC drop, but it is a Lesson 12 PNP model, not the AP2112K. The I²C bench shows the Fast-mode rise-time margin at 2.2 kΩ and the failure at 4.7 kΩ for 100 pF. The encoder/button bench shows why 10 nF is not a debounce and why 100 nF alone still needs firmware.

---

## 7. Numericals to solve

1. **Power-OR drops.** Each source has 0.15 Ω series resistance and the mux has 0.040 Ω on-resistance. With SWD at 3.40 V and USB at 3.30 V, find $V_{\text{OUT}}$ at 20 mA and 120 mA. Then find the loaded USB output at 120 mA and the voltage window the rail traverses during handover. How long does 10.1 µF take to fall 100 mV at 120 mA? What is the dip for a real 6.2 µs switchover?
2. **Return inrush and decay.** The output sits at 3.2962 V with a 20 mA load when SWD steps back to 3.40 V through 0.19 Ω. What is the ideal initial current? Why is the bench peak only 373 mA? If both sources are removed, how much does 10.1 µF drop in 49 µs at 20 mA? Compare with the bench value.
3. **USB-C sink.** A 56 kΩ Rp and 5.1 kΩ Rd connect to 5 V. Find the steady CC voltage, Thevenin resistance, current drawn from VBUS, and 10–90% rise with 10 pF. Why must CC1 and CC2 each have their own 5.1 kΩ resistor?
4. **Full-speed D+ attach.** With a 15 kΩ host pulldown, 22 Ω series, and 55.5 pF load, find the D+ idle voltage for (a) 1.5 kΩ external pull-up, (b) 10 kΩ wrong pull-up, (c) the F411's 1.8 kΩ internal pull-up alone, and (d) 1.5 kΩ external in parallel with 1.8 kΩ internal. Also find the fall time constant and 30–70% and 10–90% times for (a) and (b). Which cases pass the 2.8 V full-speed idle minimum?
5. **LDO step and thermal.** A 100 mA load step with 10 µF + 100 nF and 0.1 Ω ESR occurs with a 1 µs loop response. Estimate the ESR step, capacitive drop, and total droop. Repeat with 50 mΩ ESR and a 1.5 µs response. What capacitance gives 15 mV total with 50 mΩ and 1.5 µs? Separately, at 5.25 V input and 100 mA load, find the AP2112K dissipation, temperature rise for $\theta_{JA}=220$ °C/W, junction temperature at 60 °C ambient, and maximum ambient for a 125 °C junction limit.
6. **I²C at 200 pF.** For 2.2 kΩ and 4.7 kΩ pull-ups into 200 pF, find $\tau$, 30–70% and 10–90% rise, and low-level sink current at 0.4 V. What is the largest pull-up that meets the 300 ns 30–70% Fast-mode rise limit at 200 pF? What is the parallel value and rise time if the module adds 4.7 kΩ in parallel with the board's 2.2 kΩ?
7. **Contact bounce.** A 10 kΩ pull-up feeds a capacitor and a switch to GND with 200 µs open intervals. Find the minimum capacitance that keeps the bounce peak below the 0.99 V $V_{IL}$ maximum. For 10 nF, 47 nF, and 100 nF, find the bounce peak and 10–90% rise time. If the encoder is 24 PPR decoded 4× and spins at 5 rev/s, what is the time per transition, and why is a 5 ms debounce unacceptable?
8. **USB pair.** A microstrip edge travels at about 0.172 mm/ps. What timing skew results from 1.5 mm and 0.15 mm mismatch? Compare with the 12 Mbps unit interval and 30 mm of trace delay. Why is length matching still recommended for a full-speed pair? Using the IPC-2141 estimate with $h=0.21$ mm, $w=0.30$ mm, $t=0.035$ mm, and $\varepsilon_r=4.1$, find the single-ended $Z_0$; why is the differential target around 90 Ω set by the field solver/fab, not this formula alone?
9. **Clock and crystal.** From 8 MHz HSE with PLLM = 4, PLLN = 168, PLLP = 4, PLLQ = 7, find the PLL input, VCO, SYSCLK, and USB clocks. Check them against the RM0383 limits (VCO input 1–2 MHz, VCO 100–432 MHz, SYSCLK ≤ 100 MHz; voltage scale 2 allows up to 84 MHz). What voltage scale and flash wait states are required at 3.3 V? For a crystal with $C_L=12$ pF and $C_{\text{stray}}=3$ pF, find $C_1=C_2$; repeat for $C_L=20$ pF.
10. **VBUS sense, budget, and release.** A 100 kΩ/47 kΩ divider with 100 nF senses VBUS to PA3. Find the divider ratio, voltage at 5.0 V and 4.75 V, Thevenin resistance, RC time constant, and divider current. How many 12-bit ADC counts (3.3 V reference) is 5.0 V VBUS? Sum the 45 + 20 + 1.3 + 0.7 + 1.3 + 0.034 + 0.1 + 10 mA budget and state the margin at a 100 mA design target. List the minimum T0–T11 and fault-injection evidence required before release; why can neither the keyed SWD header nor TPS2116 tolerate a 5 V debug supply?

**Selected checks:**

- (1) SWD: $3.40-0.020(0.19)=3.3962$ V; $3.40-0.120(0.19)=3.3772$ V. USB: $3.30-0.120(0.19)=3.2772$ V, bench min 3.2772002 V. Window 3.3772 to 3.2773975 V (99.8 mV). $t=C\Delta V/I=10.1\,\mu\text{F}\times0.100/0.120=8.42\,\mu\text{s}$. Real 6.2 µs switchover: $\Delta V=0.120\times6.2\,\mu\text{s}/10.1\,\mu\text{F}\approx73.7$ mV plus source/ESR steps.
- (2) $I=(3.40-3.2962)/0.19\approx0.546$ A ideal; the 1 µs ramp and source/output impedance limit the bench peak to 373.018 mA. Decay: $0.020\times49\,\mu\text{s}/10.1\,\mu\text{F}=97.0$ mV; bench drops 99.978 mV from 3.3962 V to 3.2962218 V at 450 µs.
- (3) $V_{CC}=5(5.1)/(56+5.1)=0.41735$ V (bench 0.417348609 V); $R_{th}=56\parallel5.1=4.674$ kΩ; $I=5/61.1\,\text{k}\Omega=81.8$ µA; $\tau=4.674\,\text{k}\Omega\times10\,\text{pF}=46.74$ ns; 10–90% $=2.197\tau=102.7$ ns (bench 102.614 ns). Separate Rd resistors guarantee sink detection in both orientations and with electronically marked/full-featured cables where the two CC wires have different roles.
- (4) (a) $3.3\times15000/(15000+1500+22+1)=2.9958$ V (passes; bench 2.99602372 V); (b) $3.3\times15000/(15000+10000+23)=1.97818$ V (fails; bench 1.97831195 V); (c) 1.8 kΩ alone: 2.9424 V (passes); (d) parallel $1500\parallel1800=818.2$ Ω: $3.3\times15000/(15000+818.2+23)=3.1248$ V (still above 2.8 V but violates the single specified 1.5 kΩ effective pull-up and doubles pull-up current; never fit both). (a) $\tau=(1.364\,\text{k}\Omega+23\,\Omega)(55.5\,\text{pF})=76.9$ ns, 30–70% 65.2 ns, 10–90% 169 ns; (b) $\tau=(6.0\,\text{k}\Omega+23\,\Omega)(55.5\,\text{pF})=334.2$ ns, 30–70% 283 ns, 10–90% 734 ns.
- (5) 0.1 Ω ESR: $0.100\times0.1=10$ mV + $0.100\times1\,\mu\text{s}/10.1\,\mu\text{F}=9.9$ mV ≈ 19.9 mV (bench 21.04 mV). 50 mΩ/1.5 µs: $5.0+14.9=19.9$ mV. For 15 mV total: $C=0.100\times1.5\,\mu\text{s}/(0.015-0.005)=15.0\,\mu\text{F}$. Thermal: $P=(5.25-3.3)(0.100)=0.195$ W; rise $0.195\times220=42.9$ °C; $T_j=60+42.9=102.9$ °C; $T_{A,\max}=125-42.9=82.1$ °C (idealized, before copper/ambient derating).
- (6) 2.2 kΩ/200 pF: $\tau=440$ ns, 30–70% 372.8 ns, 10–90% 966.8 ns, sink $(3.3-0.4)/2.2\,\text{k}\Omega=1.32$ mA. 4.7 kΩ: $\tau=940$ ns, 30–70% 796.5 ns, 10–90% 2065.4 ns, sink 0.617 mA. Both fail 300 ns at 200 pF; max pull-up $=300\,\text{ns}/(0.847\times200\,\text{pF})=1.77$ kΩ. Board 2.2 kΩ in parallel with module 4.7 kΩ is 1.499 kΩ: $\tau=299.8$ ns, 30–70% 254.2 ns, sink 1.93 mA (passes 300 ns but increases sink current).
- (7) Need $3.3(1-e^{-200\mu/(10k\cdot C)})\le0.99$ V: $RC\ge200\,\mu\text{s}/\ln(3.3/2.31)=560.7\,\mu\text{s}$, $C\ge56.1$ nF. Peaks: 10 nF 2.56 V (bench 2.851 V with 195–200 µs intervals), 47 nF 1.14 V, 100 nF 0.597 V. 10–90% rises: 0.220 ms, 1.033 ms, 2.197 ms. At 5 rev/s: 480 transitions/s, 2.083 ms/transition; a 5 ms debounce would miss transitions—use 0.5–1 ms stable-time debounce for the encoder.
- (8) 1.5 mm/0.172 mm/ps = 8.7 ps; 0.15 mm = 0.87 ps. 12 Mbps UI = 83.3 ns; 30 mm ≈ 174 ps. The mismatch skew is tiny compared with the UI, but matching avoids mode conversion, common-mode noise, and EMC degradation, and costs little. Single-ended $Z_0=(87/\sqrt{4.1+1.41})\ln(5.98\times0.21/(0.8\times0.30+0.035))=56.3$ Ω; the edge-coupled odd-mode loading brings the pair to roughly 92.5 Ω for 0.30/0.15 mm, sensitive to solder mask, copper thickness, etch factor, and stackup—hence the fab's field solver and coupon.
- (9) PLL input $8/4=2$ MHz; VCO $2\times168=336$ MHz; SYSCLK $336/4=84$ MHz; USB $336/7=48$ MHz—all within limits (VCO input 2 MHz, VCO 336 MHz, SYSCLK 84 MHz ≤ 100 MHz). Voltage scale 2 (`VOS = 10`, max 84 MHz) and 2 wait states at 2.7–3.6 V for 64 < HCLK ≤ 90 MHz (RM0383 Table 5). $C_1=C_2=2(12-3)=18$ pF; for $C_L=20$ pF, $2(20-3)=34$ pF.
- (10) Ratio $47/147=0.3197$; at 5.0 V: 1.5986 V; at 4.75 V: 1.5187 V. $R_{th}=100\parallel47=31.97$ kΩ; $RC=31.97\,\text{k}\Omega\times100\,\text{nF}=3.197$ ms; current $5/147\,\text{k}\Omega=34.0$ µA. 12-bit counts (full scale 3.3 V): $1.5986/3.3\times4095\approx1984$. Budget $=78.434$ mA; 100 mA target leaves 21.566 mA (21.6%). Release requires the recorded T0–T11 results, back-feed tests with USB and SWD separately and together, USB-C CC both orientations, enumeration, OLED I²C rise time, encoder/button debounce at speed, reset/boot, thermal soak, and all fault-injection cases passing with evidence. The keyed/labeled 3V3-only header prevents misconnection; TPS2116 blocks reverse current but does not regulate or clamp an overvoltage—applying 5 V to SWD passes up to 5.5 V to VOUT and can destroy U1/U3/U4 and the OLED.

---

## Errata and traps

- **The power-OR bench is an ideal-diode behavioral model, not a TPS2116 model.** The 40 mΩ switches with zero threshold prove the drop/handover/back-feed arithmetic, but not the real part's 6.2 µs (3.3 V) break-before-make timing, soft-start, current limit, reverse-current-blocking thresholds (42 mV rising / 17 mV falling typical), ST behavior, or leakage (0.001 µA typical, 0.05 µA max at 85 °C). Put the real part on the bench/hardware and check its MODE/PR1 truth table; MODE = GND with PR1 = HIGH is shutdown, not automatic mode.
- **TPS2116 is a power mux, not a regulator and not a 5 V protector.** Its output is the selected input minus the switch drop; a 3.0 V SWD input gives about 3.0 V, not 3.3 V. Applying 5 V to the SWD 3V3 pin is outside the design intent and can pass near 5 V to the 3.3 V rail. Keyed connectors, clear silkscreen, and probe verification are mandatory; the PPTC/ESD/TPS2116 chain does not turn 5 V into 3.3 V.
- **The switchover dip and inrush depend on the real part and capacitors.** The bench's ideal switches switch faster/differently than TPS2116; the 373 mA return inrush is an ideal-switch/1 µs-ramp result, not a guaranteed TPS2116 current. Check the datasheet's switchover, soft-start, and output-capacitor guidance, and measure VOUT with the actual 10 µF + 100 nF output at the board's load.
- **Do not share a single 5.1 kΩ resistor between CC1 and CC2.** Each CC pin needs its own Rd to GND for both plug orientations and for cables/ports where only one CC wire is connected as CC (the other may be VCONN). The bench's CC2 = 0 V is the passive single-CC-cable case, not a reason to omit the second resistor.
- **The bench's 10 pF CC capacitor is a modeling convenience.** Real boards have no intentional CC capacitor; adding a large CC capacitor can corrupt source detection and PD/VCONN behavior. Keep CC traces short and protected from nearby noise; no USB-PD is implemented.
- **The wrong 10 kΩ D+ pull-up is a real failure mode.** It gives only ~1.98 V with the 15 kΩ host pulldown, below the full-speed idle minimum; some hosts may still limp along, which makes it a nasty intermittent bug. The 1.5 kΩ pull-up must go to the MCU side of the 22 Ω series resistors as modeled; the 22 Ω parts are not a substitute for the correct pull-up.
- **Never parallel the external 1.5 kΩ D+ pull-up and the F411 internal pull-up.** The internal pull-up is 1.5–2.1 kΩ (1.8 kΩ typical) and combined with 1.5 kΩ gives about 0.75–0.9 kΩ and ~3.1 V idle. Pick one at assembly and record it; the external footprint is kept in the schematic/BOM as specified. With the external pull-up fitted, the device is always attached when powered; firmware soft-detach via `OTG_FS_DCTL.SDIS` only works cleanly with the internal pull-up.
- **PA9 is not wired for USB VBUS sensing.** Do not copy firmware that enables hardware VBUS sensing on PA9 without checking the board; set `OTG_FS_GCCFG.NOVBUSSENS = 1` and use the PA3 divider, or add a verified PA9 divider in a revision. Also configure the exact 48 MHz USB clock from the PLL before enabling the USB peripheral; HSI is not an acceptable USB clock source.
- **The LDO bench is the Lesson 12 PNP behavioral regulator, not an AP2112K.** It matches the ~20 mV load-step scale and PTC drop, but not AP2112K dropout, PSRR, current limit, stability, or thermal shutdown. Verify the AP2112K datasheet's minimum effective output capacitance, ESR range, dropout over temperature, and current limit; measure the real board's load step.
- **MLCC capacitance is not the nominal number at DC bias.** A 10 µF 0805 X5R at 5 V can lose a large fraction of its capacitance. Use 10 V/16 V parts or verify effective capacitance; keep 4.7 µF + 100 nF at LDO input and 10 µF + 100 nF at output close to the pins. The 0.1 Ω ESR in the bench is a representative value, not a spec for every ceramic.
- **The 500 mA PPTC does not trip at 100 mA and is not a precision current limiter.** Its hold/trip current depends on ambient temperature and mounting; check derating, voltage rating, and fault current. At 5.25 V and 100 mA the LDO dissipates ~0.195 W and can get hot in a small SOT-23-5 footprint; copper pour, thermal vias, and enclosure ambient matter. Do not test shorts with an unlimited bench supply.
- **The OLED bench assumes 100 pF and no module pull-ups/regulator.** Real 0.96 in SSD1306 modules vary in pin order, onboard 3.3 V regulator, and pull-ups (often 4.7 kΩ or 10 kΩ). Measure the actual bus capacitance and rise time; account for parallel pull-ups and keep low-level sink current within the I²C limit. The 4.7 kΩ bench fails Fast-mode 400 kHz at 100 pF (398 ns > 300 ns) but passes 100 kHz; the 2.2 kΩ board value passes Fast-mode at 100 pF. Consider shielding/ESD and keep SCL/SDA away from USB/clock.
- **The OLED module is not in the BOM as a bare part.** Its pin order and regulator can differ; document the exact module and use a keyed adapter if needed. A 3.3 V-only module on a 3.3 V header must not be replaced by a 5 V-only module or plugged in reversed. Also include the module's panel current in the budget verification (the 20 mA allowance is an estimate).
- **The encoder/button bench uses an ideal switch and ideal 200 µs bounce.** Real contacts bounce differently, have contact resistance, and can be much noisier. The 10 nF encoder network still produces 10 logic crossings and a 2.851 V bounce peak, so firmware debounce is mandatory; 100 nF suppresses the bench's bounce but still needs firmware debounce, and its 2.2 ms rise limits how fast a press can be recognized. The 47 nF compromise leaves a 1.14 V bounce peak above the 0.99 V $V_{IL}$ max—do not assume it is safe.
- **The negative swings on the raw and 10 nF traces (−0.0047 V and −0.2456 V) are numerical artifacts**, caused by the ideal switch model and the 0.5 µs grid; they are not real negative pin voltages. Do not add clamp diodes based on that artifact alone, but check the real waveform for ringing and contact noise.
- **A timer input filter is not a millisecond debounce.** TIM3's digital filter rejects short clock-rate glitches; it does not replace sampling a mechanical contact over 0.5–1 ms. At 24 PPR × 4 edges and 5 rev/s there are 480 transitions/s (2.08 ms/transition); a 5 ms debounce would lose counts. Also validate encoder direction and detent/PPR against the actual part, and do not rely on the PCB silkscreen alone for A/B phase.
- **UFQFPN48 thermal/ground pad and VCAP_1 are easy to get wrong.** Solder the exposed pad 49 to L2 GND with a via array and proper stencil/paste; each VDD pin 24/36/48 needs its own 100 nF close to the pin. VCAP_1 (pin 22) needs 4.7 µF ceramic, ESR < 1 Ω, immediately at the pin and with no other load or test point—do not treat it as a 3.3 V rail. Verify VDDA filtering (ferrite/10 Ω + 1 µF + 100 nF) and VREF+ connection.
- **Crystal load capacitors are not universal.** 18 pF is for $C_L=12$ pF and 3 pF stray; a 20 pF crystal needs ~34 pF. Check the crystal's ESR, drive level, and startup margin per AN2867, keep it close to PH0/PH1 with a solid ground guard and no traces underneath, and do not substitute a random 8 MHz crystal without rechecking. Without a working 8 MHz HSE, the exact 48 MHz USB clock and 84 MHz SYSCLK plan fails; HSI cannot give an exact USB clock.
- **The stackup and 90 Ω geometry are starting points.** The 0.30 mm/0.15 mm geometry (~92.5 Ω) is an estimate, not a fab sign-off; use the fab's controlled-impedance field solver for the real 1.6 mm 4-layer stackup and add an impedance coupon. Keep L2 unbroken under the USB pair, crystal, NRST, and ESD returns; no vias/stubs/layer changes on the pair; maintain ≥3W clearance and length match ~±0.15 mm. L3 carries the 3.3 V pour with a small 5 V island only at the USB/LDO front end.
- **The SWD/power header and debug probe pinout are a human-factors hazard.** The 4-pin order (3V3, SWDIO, SWCLK, GND) is board-specific; verify the probe cable and use pin-1 marking/continuity. Keep it keyed, labeled "3V3 ONLY — NO 5V", and do not route it through the OLED/encoder area. Check the optional PB0/ST tap does not unduly load the open-drain ST pin (100 kΩ pull-up only).
- **The bring-up and fault-injection matrix is the release gate.** "It enumerates and the OLED lights up" is not validation: run T0–T11 with current-limited supplies, record VOUT/source currents/PA3/ST, test USB-only, SWD-only, both, unplug/replug, SWD 3.4 V takeover, SWD 5 V misconnection as a design review (never on a live board), VBUS brownout, OLED/I²C faults, encoder/button faults, LDO/PTC overload limits, watchdog, and the intentional 10 kΩ D+ failure board. Replace every behavioral bench block with a specified part and measured hardware before claiming production readiness.

---

**Next:** This concludes Lessons 1–35. Go back to the Lesson 20 bring-up/integration checklist and Lesson 35's T0–T11 test plan and fault-injection matrix; build or review a real board against the full lesson set, record the measurements, and replace each behavioral bench block with a specified component before release. The compact notes in `EMBEDDED_REFERENCE_21-33.md` remain quick summaries; the full lessons and this capstone are the design record.
