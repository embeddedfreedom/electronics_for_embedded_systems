# Netlists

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


Extracted ngspice netlists from the embedded electronics lesson Markdown files.

## Source files

- `../lessons/EMBEDDED_LESSON1.md` through `../lessons/EMBEDDED_LESSON35.md` — Lessons 1–35

## Contents

80 complete, standalone ngspice netlists covering:

- **Lesson 1**: GPIO LED drive, 12 V divider with ADC leakage
- **Lesson 2**: RC step/AC response, decoupling loop with ESL
- **Lesson 3**: PCB trace current/thermal, ground bounce
- **Lesson 4**: Transmission line reflections
- **Lesson 5**: 8 MHz crystal model
- **Lesson 6**: Relay driver with flyback diode, MOSFET static switch, MOSFET switching with gate resistance
- **Lesson 7**: Non-inverting op-amp (AC and transient), comparator with hysteresis
- **Lesson 8**: PDN impedance (bulk + ceramic), PDN transient response
- **Lesson 9**: Quarter-wave stub notch filter
- **Lesson 10**: ESD clamp with TVS loop inductance, ESD clamp with series resistor + IC input cap
- **Lesson 11**: Hot-plug inrush, P-channel MOSFET reverse-polarity protection
- **Lesson 12**: Discrete PNP LDO DC load sweep
- **Lesson 13**: Open-loop buck converter, open-loop boost converter
- **Lesson 14**: NRST reset network, POR comparator with brownout dip
- **Lesson 15**: SAR sampling (Rs=10k), charge kickback into source capacitor
- **Lesson 16**: Wheatstone bridge with instrumentation amp, Sallen-Key anti-alias filter
- **Lesson 17**: High-side shunt with difference amplifier
- **Lesson 18**: Low-side MOSFET with inductive load and gate drive
- **Lesson 19**: I²C open-drain rise time, SPI trace with series damping, clamp diodes on input
- **Lesson 20**: Ideal voltage source charging cap, current-limited bench supply, CMOS output short, 10:1 probe loading, buck with input pi filter
- **Lesson 21**: CMTI barrier, barrier impedance versus frequency, isolated module + LDO, isolator timing model, switched flyback
- **Lesson 22**: Bootstrap droop, half-bridge with no dead time, half-bridge with 300 ns dead time
- **Lesson 23**: H-bridge PWM, brake (both low sides on), coast (all switches off with body diodes)
- **Lesson 24**: Low-side shunt window at D=0.95 and D=0.10
- **Lesson 25**: Stepper winding current rise, slow-decay phase chopper
- **Lesson 26**: RS-422 encoder line, terminated and unterminated receiver
- **Lesson 27**: Hot-loop inductance (20 nH vs 2 nH bus), Kelvin versus shared-path shunt sensing
- **Lesson 28**: Precharge (47 Ω into 1000 µF), direct no-precharge inrush, brake chopper regen clamp
- **Lesson 29**: Comparator overcurrent trip with RC blanking, desaturation detection
- **Lesson 30**: RS-485 fail-safe bias (one vs two terminations), DE driver release timing
- **Lesson 31**: CAN bus termination (120 Ω at both ends vs far end only)
- **Lesson 32**: USB ESD edge (0.5 pF vs 10 pF), Ethernet common-mode choke and Bob Smith termination
- **Lesson 33**: Common-mode filter (CM vs DM), shield pigtail inductance (5 nH vs 50 nH)
- **Lesson 34**: Capstone 48 V DC link with ESR/ESL ripple, shunt trip chain with RC blanking and latched gate shutdown
- **Lesson 35**: Capstone dual 3.3 V ORing with TPS2116 switchover/backfeed, USB-C CC sink and D+ 1.5 kΩ vs 10 kΩ, USB 5 V → 3.3 V LDO load step/PTC drop, OLED I²C pull-up 2.2 kΩ vs 4.7 kΩ, encoder/button RC filter 10 nF vs 100 nF

## Naming convention

Each file is named `lessonNN_<circuit-name>.cir`, where `NN` is the lesson number and `<circuit-name>` is derived from the circuit title comment in the lesson Markdown, lowercased with non-alphanumerics replaced by hyphens and truncated to 50 characters. Lesson 24's two shunt-window variants share a 50-character prefix, so their full slug (`...-d-0-95` and `...-d-0-10`) is kept to avoid a filename collision.

Example:
- `lesson01_lesson-1-3-3-v-gpio-driving-a-red-led.cir`
- `lesson13_lesson-13-open-loop-24-v-to-5-v-buck-500-khz-2-a.cir`
- `lesson20_lesson-20-5-v-1-a-current-limited-bench-supply-cha.cir`
- `lesson21_lesson-21-cmti-3-pf-barrier-20-kv-us-common-mode-s.cir`
- `lesson24_lesson-24-low-side-shunt-window-center-aligned-pwm-d-0-95.cir`
- `lesson35_lesson-35-dual-3-3-v-oring-with-tps2116-switchover.cir`

## How to run

```bash
cd netlist
ngspice -b lesson01_lesson-1-3-3-v-gpio-driving-a-red-led.cir
```

Or run all netlists:

```bash
for f in *.cir; do
  echo "=== $f ==="
  ngspice -b "$f" > "${f%.cir}.log" 2>&1
  tail -5 "${f%.cir}.log"
done
```

## Notes

- All 80 netlists were extracted from complete ```ngspice``` fenced blocks in the lesson Markdown files and match the corresponding `embedded_sim/` benches.
- Each netlist includes `.control` blocks with analysis commands (`.op`, `.tran`, `.ac`, `.dc`) and `wrdata` directives.
- Netlists with behavioral sources (`B1`, `B2`, etc.) require ngspice with behavioral source support.
- Across Lessons 1–35 there are 88 rendered schematic PNGs in `../figures/` and 88 editable aiSPICE `.asc` sources in `../schematics/`; the `.asc` files passed element-level netlist roundtrip checks against their source decks.

## License

GPLv3 — see `../LICENSE` for details.
