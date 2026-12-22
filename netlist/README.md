# Netlists

Extracted ngspice netlists from the embedded electronics lesson Markdown files.

## Source files

- `EMBEDDED_LESSON1.md` through `EMBEDDED_LESSON20.md` — Lessons 1–20

## Contents

40 complete, standalone ngspice netlists covering:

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

## Naming convention

Each file is named `lessonNN_<circuit-name>.cir`, where `NN` is the lesson number and `<circuit-name>` is derived from the circuit title comment in the lesson Markdown.

Example:
- `lesson01_lesson-1-3-3-v-gpio-driving-a-red-led.cir`
- `lesson13_lesson-13-open-loop-24-v-to-5-v-buck-500-khz-2-a.cir`
- `lesson20_lesson-20-5-v-1-a-current-limited-bench-supply-cha.cir`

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

- All 40 netlists were extracted from complete ```ngspice``` fenced blocks in the lesson Markdown files.
- Each netlist includes `.control` blocks with analysis commands (`.op`, `.tran`, `.ac`, `.dc`) and `wrdata` directives.
- Netlists with behavioral sources (`B1`, `B2`, etc.) require ngspice with behavioral source support.

## License

GPLv3 — see `../LICENSE` for details.
