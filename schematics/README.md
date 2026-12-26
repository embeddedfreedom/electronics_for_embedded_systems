# Schematics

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
