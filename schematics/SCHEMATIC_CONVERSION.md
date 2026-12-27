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

This document records the **aiSPICE** netlist-to-schematic-to-PNG conversion procedure originally developed for the companion analog repository (`ANALOG_ELECTRONICS_DESIGN`, 90 diagrams) and applied to this repository (**88 diagrams** across `lessons/EMBEDDED_LESSON1.md`–`lessons/EMBEDDED_LESSON35.md`).

> **Note:** The procedure, verification checklist, and custom `OPAMP5.asy` background below reflect the original analog-course run (`LESSON1-17.md`–`LESSON26-42.md`). In this repository, the generated artifacts live in `figures/` (88 PNGs) and `schematics/` (88 `.asc` files); there is no `OPAMP5.asy` or `scripts/` folder in this repo.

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

In the original analog-course conversion, the embed counts were:

| File | Diagrams |
|---|---:|
| `LESSON1-17.md` | 22 |
| `LESSON18-25.md` | 14 |
| `LESSON26-42.md` | 54 |
| **Total** | **90** |

In this repository (`electronics_for_embedded_systems`), there are **88** rendered PNGs in `figures/` and **88** editable `.asc` files in `schematics/` covering Lessons 1–35 (see `figures/README.md` and `schematics/README.md`).

---

## Verification Procedure

For **every** diagram, run a mandatory roundtrip check before embedding:

1. `aispice draw` → `.asc`
2. `aispice netlist <circuit>.asc` → regenerates the SPICE netlist from the drawing
3. Compare element-by-element (resistors, capacitors, inductors, sources, BJTs, MOSFETs, diodes, op-amps) against the **original** netlist
4. Embed only if they match exactly

This procedure catches cases where `draw` reorders pins, drops components, or misinterprets subcircuits. In the original analog-course run, all 90 diagrams passed roundtrip verification; the 88 diagrams in this repository were checked element-by-element against their source decks.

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

Save as `<custom-symbol-dir>/OpAmps/opamp2.asy`. In the original analog-course workspace it was kept as `OPAMP5.asy` beside the `.asc` files so `aispice render`/`netlist` resolved it. No custom symbol file is shipped in this repository; if you rerun the procedure here for an op-amp circuit, recreate the symbol or point aiSPICE at your symbol directory with `--symbols`.

## Challenges and Resolutions

### 1. Non-diagram fences (original analog-course run: 15 blocks excluded)
In the original analog-course run, the 69 `ngspice` fences in `LESSON26-42.md` included 54 complete circuits (each with a figure) and 15 non-diagram fences: the `OPAMP` subcircuit, shared `.model` cards, `.control`/one-line snippets, and explanatory excerpts. Those 15 were intentionally not drawn; the former fragment circuits in Lessons 26–33 were repaired into standalone netlists and do have diagrams. In this repository, the 88 rendered figures likewise correspond to complete lesson circuits; explanatory snippets are not drawn.

### 2. Op-amp port order mismatch
Described above — resolved with the custom `OPAMP5.asy` symbol to keep visual wiring correct while preserving original netlist semantics.

### 3. Wide / extreme aspect ratios
Some circuits (differentiator, charge pump, superheterodyne receiver) produce very wide PNGs (up to 4308×846, ratio 5:1). Render at scale 2; if a figure is too wide for the page, viewers can click to open the full-resolution PNG.

### 4. Comment-only netlist differences
One circuit (`active-loaded-cs`) has a `;` comment after a value (`VBIAS vb 0 DC 3 ; PMOS gate bias...`). The netlister strips comments, so the roundtrip shows a token-level difference that is purely cosmetic — the actual circuit is identical. Include with a note.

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
- It supports extra symbol directories (`--symbols`), used in the original analog-course run for the custom `OPAMP5.asy`.
- MIT-licensed source with a readily available symbol library.

### Supporting tools (not netlist→diagram converters)

- **ngspice** — SPICE simulator used to run the original netlists and verify roundtrip element-by-element matches after `aispice draw`. Validation only, not diagram conversion.
- **LTspice** — Reference format for `.asc` schematics and stock symbols (e.g., `OpAmps/opamp2.asy`). The original analog-course custom `OPAMP5.asy` was adapted from aiSPICE's MIT-licensed `opamp2.asy` geometry and placed beside the `.asc` files; it is not included in this repository.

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
