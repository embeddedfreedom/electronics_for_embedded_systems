# Figures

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
