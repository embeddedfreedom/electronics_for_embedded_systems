# Schematic Diagram Conversion — Procedure and Notes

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


## Overview

This document records the **aiSPICE** netlist-to-schematic-to-PNG conversion procedure used to generate the **88 schematic diagrams** in this repository (`figures/` and `schematics/`, across `lessons/EMBEDDED_LESSON1.md`–`lessons/EMBEDDED_LESSON35.md`).

> **Note:** No custom symbol file (`OPAMP5.asy`) or `scripts/` folder is shipped in this repository. The op-amp symbol notes below are kept only as a general reference if you rerun aiSPICE on custom 5-pin op-amp subcircuits.

---

## Software Used

**aiSPICE** v0.3.0 — an open-source (MIT-licensed) SPICE schematic tool by Daniel Tyukov.

- **Binary:** `<aispice-install-dir>/aispice` (pre-built Rust binary; substitute the actual path to your aiSPICE CLI binary)
- **Source symbols:** aiSPICE symbol library at `<aispice-source>/crates/aispice-core/symbols/`

---

## Conversion Procedure

For each selected netlist, run a three-step pipeline.

### Step 1: Netlist → Schematic (`.asc`)

```
aispice draw --effort 3 --output <circuit>.asc <circuit>.cir
```

- `draw` reads a SPICE netlist (`.cir`) and auto-places components/wires into an LTspice-style `.asc` schematic.
- `--effort 3` searches the widest set of candidate layouts for the cleanest drawing.
- Output: an editable `.asc` file containing symbols, wires, flags, and `TEXT` directive lines (`.tran`, `.ac`, `.control`, `.model`, etc.).

### Step 2: Clean the `.asc` for rendering

For the **embedded PNG only**, create a "clean render copy" of the `.asc` with all `TEXT ` directive lines removed:

```
TEXT 79 336 Left 2 !.tran 100n 10m   <- strip
TEXT 79 384 Left 2 !.ac dec 200 100 100k   <- strip
```

This keeps the embedded diagram clean — components and wires only, with no SPICE text dump below the drawing. The **full `.asc` files in `schematics/` retain all directives** for editing and re-netlisting.

### Step 3: Schematic → PNG

```
aispice render <circuit>.clean.asc -o <circuit>.png --scale 2
```

- `--scale 2` renders at 2× resolution for legibility.
- Output: PNG in `figures/`.

---

## Embedding in the Lessons

Scan each lesson file line-by-line, counting fenced blocks whose opening line is ```` ```ngspice ````. For each selected (complete) circuit block, append immediately after the closing ```` ``` ```` fence:

For example, an embedded diagram uses a plain relative-path Markdown image reference (with no base64, no HTML, and no custom renderer). In this repository, the 88 rendered PNGs live in `figures/` (referenced from `lessons/` as `../figures/<name>.png`):

```markdown
![Schematic — Lesson 1: 3.3 V GPIO Driving a Red LED](../figures/lesson-1-3-3-v-gpio-driving-a-red-led.png)
```

In this repository (`electronics_for_embedded_systems`), there are **88** rendered PNGs in `figures/` and **88** editable `.asc` files in `schematics/` covering Lessons 1–35 (see `figures/README.md` and `schematics/README.md`):

| Track | Lessons | Diagrams |
|---|---|---:|
| Foundations | 1–10 | 19 |
| Board Core | 11–20 | 21 |
| Isolation, Power & Motor Drive | 21–28 | 31 |
| Industrial I/O & EMC | 29–33 | 10 |
| Capstones | 34–35 | 7 |
| **Total** | **1–35** | **88** |

---

## Verification Procedure

For **every** diagram, run a mandatory roundtrip check before embedding:

1. `aispice draw` → `.asc`
2. `aispice netlist <circuit>.asc` → regenerates the SPICE netlist from the drawing
3. Compare element-by-element (resistors, capacitors, inductors, sources, BJTs, MOSFETs, diodes, op-amps) against the **original** netlist
4. Embed only if they match exactly

This procedure catches cases where `draw` reorders pins, drops components, or misinterprets subcircuits. All 88 diagrams in this repository were checked element-by-element against their source decks.

---

## Custom Op-Amp Symbol (`OPAMP5.asy`)

### Problem

Lesson op-amp subcircuits use port order:

```
X... inp inn out vcc vee OPAMP
```

But aiSPICE's stock `OpAmps/opamp2` symbol uses SpiceOrder:

```
In+ In- V+ V- OUT   (pins 1,2,4,5,3)
```

Using the stock symbol visually miswires the output and supply pins in the schematic, and re-netlisting swaps signals.

### Fix

Create a custom symbol with identical geometry to stock `opamp2.asy` but with SpiceOrder permuted to match the lesson port order:

| Pin | Position | SpiceOrder | Lesson port |
|---|---|---|---|
| Pin 1 | left top | 1 | `In+` (`inp`) |
| Pin 2 | left mid | 2 | `In-` (`inn`) |
| Pin 3 | right mid | 3 | `OUT` (`out`) |
| Pin 4 | right top | 4 | `V+` (`vcc`) |
| Pin 5 | right bot | 5 | `V-` (`vee`) |

Save as `<custom-symbol-dir>/OpAmps/opamp2.asy` (or pass `--symbols` to aiSPICE). No custom symbol file is shipped in this repository.

## Challenges and Resolutions

### 1. Non-diagram fences
The 88 rendered figures correspond to complete standalone lesson circuits. Subcircuit definitions, shared `.model` cards, `.control`/one-line snippets, and explanatory excerpts are intentionally not drawn.

### 2. Op-amp port order mismatch
Described above — resolved with the custom `OPAMP5.asy` symbol to keep visual wiring correct while preserving original netlist semantics.

### 3. Wide / extreme aspect ratios
Some multi-stage circuits produce very wide PNGs. Render at scale 2; if a figure is too wide for the page, viewers can click to open the full-resolution PNG.

### 4. Comment-only netlist differences
If a circuit line has a trailing `;` comment after a value, the netlister strips comments, so the roundtrip can show a cosmetic token-level difference even though the circuit is identical.

### 5. `TEXT` directive text appearing in PNGs
Rendering directly from full `.asc` files that still contain `TEXT` directive lines causes aiSPICE to render SPICE text (`.tran`, `.ac`, `.control`, models) **below** the schematic diagram. Resolve by rendering from `TEXT`-stripped copies so embedded PNGs show the circuit diagram only, matching the style of the original figures.

### 6. CRLF / encoding issues
All lesson files are UTF-8 with LF line endings. Assert no CRLF and no pre-existing figure links before embedding to avoid corrupting files.

---

## Tools for Netlist ↔ Diagram Conversion

The **only** tool used for netlist-to-diagram conversion in this repo was **aiSPICE**. Alternative tools that were evaluated and mentioned but not used:

| Tool | Best for | Notes |
|---|---|---|
| **aiSPICE** (`aispice`) | Editable LTspice `.asc` schematics | Used for this conversion. `draw` → `.asc`, `render` → PNG/SVG, `netlist` → roundtrip verify, `xschem` → `.sch`. MIT license, prebuilt binary. |
| **NetlistDraw** | Clean schematic images (SVG/PNG) | github.com/flxkrlv/NetlistDraw · MIT. Reads SPICE/ngspice, CDL, Spectre; outputs SVG, PNG, Analog Canvas. Analog-aware layout (mirrors, diff pairs, rails) with ELK fallback. Requires Node.js ≥ 20.19. Displays assumed W=1.00um L=1.00um for MOSFETs without W/L. Not used here. |
| **BetterSPICE** | KiCad `.kicad_sch` | v1.2.0 · github.com/arwidcool/BetterSPICE · web app / desktop simulator (~180 MB). Imports `.cir`/`.net` → drawn schematic → exports KiCad 9/10 schematic. License: AGPLv3 + Commons Clause (source-available, no resale). Needs glibc 2.39 for Linux binary. Not used here. |
| **SpiceVision PRO** | Production-grade netlist reverse-engineering | Commercial (Concept Engineering / Altair). Multi-dialect support with editable exports. Not used here. |

### Why aiSPICE was used

- It draws a netlist directly to a schematic (`draw`) without manual component placement.
- It renders the schematic to PNG (`render`) for embedding.
- It netlists a drawn schematic back to SPICE (`netlist`) for roundtrip verification against the original netlist.
- It supports extra symbol directories (`--symbols`) if you need custom subcircuit symbols.
- MIT-licensed source with a readily available symbol library.

### Supporting tools (not netlist→diagram converters)

- **ngspice** — SPICE simulator used to run the original netlists and verify roundtrip element-by-element matches after `aispice draw`. Validation only, not diagram conversion.
- **LTspice** — Reference format for `.asc` schematics and stock symbols (e.g., `OpAmps/opamp2.asy`).

---

## Repository Layout (This Repo)

```
electronics_for_embedded_systems/
├── index.html                        # standalone circuit & simulation atlas
├── README.md                         # repository index & checkpoint tables
├── CNAME                             # GitHub Pages custom domain
├── LICENSE                           # GPLv3
├── figures/                          # 88 rendered PNGs (diagram only)
│   └── README.md
├── schematics/                       # 88 editable .asc sources
│   ├── README.md
│   └── SCHEMATIC_CONVERSION.md       # this document
├── embedded_sim/                     # 146 validated ngspice .cir decks + README.md
├── netlist/                          # 80 extracted .cir decks, README.md, BOM.md
├── graphs/                           # 146 generated plots, generator script, README.md
└── lessons/                          # EMBEDDED_LESSON1–35.md & companion guides
```

All `.asc` files keep SPICE directives for editing; embedded PNGs omit them and show the circuit diagram only.
