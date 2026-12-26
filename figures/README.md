# Figures

Rendered schematic PNG diagrams for the **Electronics for Embedded Systems** course (Lessons 1–35).

## Contents

**88 rendered PNGs** generated from the matching editable aiSPICE `.asc` schematics in `../schematics/` using `TEXT`-stripped render copies so diagrams show components and wires only (no SPICE directives below the drawing):

| Track | Lessons | PNGs |
|---|---|---:|
| Foundations | 1–10 | 19 |
| Board Core | 11–20 | 21 |
| Isolation, Power & Motor Drive | 21–28 | 31 |
| Industrial I/O & EMC | 29–33 | 10 |
| Capstones | 34–35 | 7 |
| **Total** | **1–35** | **88** |

## Naming Convention

Each file is named `lesson-<N>-<circuit-slug>.png` and has a 1:1 matching editable source `../schematics/lesson-<N>-<circuit-slug>.asc`.

All 88 plates are browsable with full-resolution zoom and checkpoint notes in `../index.html`.

## Conversion Notes

See `../schematics/SCHEMATIC_CONVERSION.md` for the aiSPICE `draw` / `render` / `netlist` pipeline and roundtrip verification notes.

## License

GPLv3 — see `../LICENSE` for details.
