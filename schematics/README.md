# Schematics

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

Editable **aiSPICE / LTspice-format (`.asc`)** circuit sources corresponding 1:1 to the rendered schematic PNGs in `../figures/`.

## Contents

**88 editable `.asc` files** covering Lessons 1–35:

| Track | Lessons | `.asc` files |
|---|---|---:|
| Foundations | 1–10 | 19 |
| Board Core | 11–20 | 21 |
| Isolation, Power & Motor Drive | 21–28 | 31 |
| Industrial I/O & EMC | 29–33 | 10 |
| Capstones | 34–35 | 7 |
| **Total** | **1–35** | **88** |

## Notes

- Every `.asc` file retains its SPICE `TEXT` directives (`.tran`, `.ac`, `.control`, `.model`, etc.) for editing and re-netlisting.
- The rendered PNGs in `../figures/` were exported from `TEXT`-stripped copies at 2× scale so only the circuit diagram appears.
- See `SCHEMATIC_CONVERSION.md` in this folder for the aiSPICE conversion procedure and roundtrip verification workflow.
- Corresponding standalone ngspice decks live in `../embedded_sim/` (146 `.cir` files) and `../netlist/` (80 extracted `.cir` files).

## License

GPLv3 — see `../LICENSE` for details.
