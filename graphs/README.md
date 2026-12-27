# Graphs — Dark Oscilloscope Plots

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

Rendered dark-oscilloscope plots for **146 generated outputs** in this folder. They are produced by the **145 `../embedded_sim/*.cir` benches that emit `wrdata`** (134 lesson outputs + 12 reference-track outputs): `lesson02_rc.cir` writes both transient and AC outputs, while `lesson16_bridge_zero.cir` has no `wrdata` line. `../netlist/*.cir` mirrors the same decks; when an output basename already exists in `embedded_sim/`, the generator skips the duplicate `netlist/` entry.

- **Generator script:** `generate_scope_graphs.py` (tracked right here in `graphs/`)
- **Output:** 146 PNGs (`1024×640`, dark oscilloscope theme) in this folder — 143 waveform plots plus 3 operating-point bar charts
- **Stack:** Python 3, `numpy`, `matplotlib`, and `ngspice` (no temporary folder needs to be committed to Git)

---

## Prerequisites

- Python 3
- `numpy` and `matplotlib`
- `ngspice` (validated with ngspice 36)
- Optional: `gnuplot` only if you use the manual fallback below
- Reference: [Ngspice tutorials](https://ngspice.sourceforge.io/tutorials.html) and [documentation](https://ngspice.sourceforge.io/docs.html) for control blocks and batch-mode behavior

On Debian/Ubuntu:

```bash
sudo apt install ngspice python3-numpy python3-matplotlib
```

---

## Quick Start

### Regenerate all 146 graphs

From the repository root, run:

```bash
python3 graphs/generate_scope_graphs.py
```

By default, the script runs `ngspice -b` for each `.cir` inside a **disposable OS temp directory** (automatically deleted when finished), leaving no `.txt` or `.log` clutter in the repository. At the end it prints:

```text
=== Generated: 146 / 146  |  Failed: 0 ===
```

PNGs are always written to `graphs/<base>.png`, where `<base>` is the `wrdata` output filename without its extension (for example, `wrdata lesson18_flyback_zener.txt ...` produces `graphs/lesson18_flyback_zener.png`). Failures are listed after the summary and make the script exit with status 1.

### Generate one graph

1. Edit the netlist in `embedded_sim/`.
2. Run the script with `--only` and a substring of the **graph base name**:

```bash
python3 graphs/generate_scope_graphs.py --only lesson18_flyback_zener
```

This prints `=== Generated: 1 / 1  |  Failed: 0 ===` and overwrites `graphs/lesson18_flyback_zener.png`.

`--only` is a plain substring match on the graph base name, not the `.cir` path. For example, `--only lesson02_rc` regenerates both `lesson02_rc_ac.png` and `lesson02_rc_tran.png`, while `--only lesson02_rc_ac` regenerates only the AC graph. If you add a new `.cir` file to `embedded_sim/` with a valid `wrdata` line, no registry needs updating; just run the full script (or `--only <new-base>`).

### Optional flags

```bash
# Regenerate only graphs matching a substring (e.g. one lesson)
python3 graphs/generate_scope_graphs.py --only lesson13

# Reuse existing pre-generated .txt waveform files instead of re-running ngspice
python3 graphs/generate_scope_graphs.py --data-dir /path/to/txt_outputs
```

With `--data-dir`, the script looks for `<wrdata output filename>` inside that directory. If a particular file is absent there, it falls back to running `ngspice -b` in a temp directory for that netlist.

---

## End-to-End Walkthrough: `.cir` → PNG

The generator follows this path:

```text
.cir netlist
  → scan leading comments + wrdata lines
  → parse title, active analysis, output filename, token list
  → run ngspice in a temp folder (or use --data-dir)
  → read the wrdata .txt file
  → inspect column count: 2×N real pairs, 3×N complex triples, or single-row op
  → decide trace kinds, axes, scales, labels, legend, and limits
  → save graphs/<base>.png
```

### Step 1 — Discover and parse `.cir` metadata

The script scans every `.cir` in `embedded_sim/` first, then `netlist/`. If a `netlist/` file would write the same output basename that already came from `embedded_sim/`, the `netlist/` entry is skipped; `embedded_sim/` takes priority.

For each netlist it reads:

1. **Title — leading comments only.**
   It collects the leading `*` comment lines at the top of the file and skips the copyright/GPL boilerplate. The first leading comment matching `Lesson N...` becomes the title (for example, `* Lesson 18: same coil with a 60 V Zener clamp`). If no `Lesson N` line exists, the first comment that is not GPL/copyright boilerplate is used. If only license comments are present, the first such comment is used; if there are no leading comments (or the extracted title is empty), the output base name is the fallback title.

2. **Active analysis — the most recent analysis command before each `wrdata` line.**
   Every non-comment line is checked for:
   ```regex
   ^\.?\s*(tran|ac|dc|op)\b(.*)$
   ```
   The leading dot is optional because these benches run analyses inside `.control ... .endc` blocks without a dot. The first capture group becomes the analysis type (`tran`, `ac`, `dc`, or `op`) and the remainder becomes `analysis_args`. Each `wrdata` line captures whatever analysis was most recently seen before it, so one `.cir` can emit multiple graphs with different analyses (as `lesson02_rc.cir` does with `tran` then `ac`). The type starts as `unknown` and is updated only by a recognized `tran`/`ac`/`dc`/`op` line; other commands (for example `print` or `run`) do not reset it, so a graph is `unknown` only when `wrdata` appears before the first recognized analysis command.

3. **`wrdata` output and expression tokens.**
   A line beginning with `wrdata` is split into at most three parts:
   ```text
   wrdata <out_file> <expr1> <expr2> ...
   ```
   - The output base is `basename(<out_file>)` without its extension. This becomes the PNG filename.
   - The expression list is tokenized by whitespace at parenthesis depth 0, so `v(out)`, `i(Vsense)`, and expressions containing parenthesized arguments stay intact as single tokens.
   - A `wrdata` line without any expressions is ignored.

### Step 2 — Run ngspice and locate the output data

For each graph base, the loop does this:

1. If `--data-dir` was supplied and `<data-dir>/<wrdata output filename>` exists, use that text file.
2. Otherwise run `ngspice -b <path-to-cir>` with the temp directory as the working directory. Each `.cir` is run at most once per script invocation even if it emits multiple `wrdata` files (which is why `lesson02_rc.cir` produces both its AC and transient graphs from one ngspice run).
3. Look for the output file in the temp directory. If it was not produced, record a failure (`data file not produced by ngspice`) and continue.
4. Load the data with `numpy.loadtxt`. A single-row file is reshaped to one row; invalid/empty data or an unexpected column count is reported as a failure for that graph while the rest continue.

### Step 3 — Decode `wrdata` columns and build traces

Raw `wrdata` files are **not** `(x, y1, y2, y3)`. The script counts the actual columns (`ncols`) against the number of expression tokens (`N`):

| Shape | Meaning | How each trace is extracted |
|---|---|---|
| `ncols == 2 × N` | Real data: `tran`, `dc`, `op`, or AC `vdb()`/`vp()` outputs | For token `k` (0-based): `x = arr[:, 2k]`, `y = arr[:, 2k+1]` |
| `ncols == 3 × N` | Complex AC vectors written without `mag()`/`vdb()`/`vp()` (currently 17 plots from 17 decks) | For token `k`: `x = arr[:, 3k]`, `re = arr[:, 3k+1]`, `im = arr[:, 3k+2]`, then `y = hypot(re, im)` |
| Single row of `(x, y)` pairs (`op`) | Operating-point solution; the repeated `x` is a scale placeholder, not a sweep | Each token's value is read as `y[-1]` (normally the only row) and drawn as a bar |

The complex-magnitude decision is based purely on **column count** (`ncols == 3 × N`), not on whether the analysis keyword says `ac`. When true:

- `v(...)` and `i(...)` labels become wrapped as `|v(...)|` and `|i(...)|`.
- Voltage/current Y-axis labels become `Magnitude (V)` / `Magnitude (A)`.
- The subtitle gets ` | complex magnitude`.
- The Y-axis is allowed to switch to logarithmic (see below).

`vdb(...)` and `vp(...)` remain their original labels because ngspice already writes them as real scalar columns.

### Step 4 — Decide axes, labels, scales, and trace styles

#### X-axis (line plots)

The analysis type and arguments determine the horizontal axis:

| Analysis | X-axis label | Tick formatter | Scale |
|---|---|---|---|
| `tran ...` | `Time (s)` | `EngFormatter("s")` (`ns`, `µs`, `ms`) | Linear |
| `ac ...` | `Frequency` | `EngFormatter("Hz")` (`Hz`, `kHz`, `MHz`) | Log if every finite `x > 0`; otherwise linear with the same Hz formatter |
| `dc V...` / other first arg | `Sweep voltage <var> (V)` | `EngFormatter("V")` | Linear |
| `dc I...` | `Sweep current <var> (A)` | `EngFormatter("A")` | Linear |
| `op` | `Operating-point variable` | Variable names (`v(p)`, `i(...)`) | Categorical bars |
| `unknown` | `Sweep` | Default Matplotlib formatter | Linear |

Important details:

- For `dc`, `<var>` is the **first whitespace-delimited token after `dc` in the argument string** (for example `dc V1 0 3.3 0.01` gives `<var> = V1`). If that name starts with `i` (case-insensitive), it is treated as a current sweep (`Sweep current Iload (A)`); everything else is treated as a voltage sweep. This is a name-prefix heuristic, not a check of the circuit element, so keep current-source names beginning with `I` and voltage-source names beginning with `V`.
- For `ac`, the label is always `Frequency` without `(Hz)` appended because the tick formatter already carries the Hz unit. If any trace contains a non-positive `x`, the axis stays linear but still uses the Hz formatter.
- For `unknown`, no axis unit is added; the subtitle will say `UNKNOWN`. Ensure the netlist has a `tran`, `ac`, `dc`, or `op` line before the `wrdata` line.

#### Y-axis classification and labels

Each `wrdata` token is classified case-insensitively by these prefix/pattern rules (checked in this order):

| Token pattern | Kind | Unit | Legend label | Y-axis label |
|---|---|---|---|---|
| `vdb(...)` | `dB` | `dB` | unchanged | `Magnitude (dB)` |
| `vp(...)` | `phase` | `rad` | unchanged | `Phase (rad)` |
| `vm(...)` or `v(...)` | `V` | `V` | unchanged, or `\|token\|` if complex AC | `Magnitude (V)` if complex AC, else `Voltage (V)` |
| `i(...)`, `@m...[id]`, or any token containing `[i` | `A` | `A` | unchanged, or `\|token\|` if complex AC | `Magnitude (A)` if complex AC, else `Current (A)` |
| Anything else | `val` | none | unchanged, or `\|token\|` if complex AC | `Value` |

For **single-axis line plots**, the Y tick formatter uses the unit of the first trace: `EngFormatter(..., places=1, sep=" ")` for `V`, `A`, `s`, `Hz`, or `Ω`; `ScalarFormatter` for `dB`, `rad`, and unknown units.

#### Dual-axis decision

Kinds are collected in order of first appearance in the token list:

1. If there is only one kind, all traces share the **left** Y-axis.
2. If at least two kinds are present:
   - If both `V` and `A` are present → **left = V, right = A**.
   - Else if both `dB` and `phase` are present → **left = dB, right = phase**.
   - Else → left = first kind seen, right = second kind seen.
3. Traces whose kind equals the chosen `right_kind` are plotted on the right axis as **dashed** lines (`--`); all others remain on the left axis as **solid** lines (`-`). Any additional third kind is left-side by this rule.
4. In dual-axis mode, every legend label gets a `[L]` or `[R]` suffix. In single-axis mode, no side suffix or dashed line is used.

`maybe_logy` applies independently to each Y-axis: it switches that axis to logarithmic only when the plot is complex AC (`3 × N`), the axis kind is `V` or `A`, there are positive finite values, and `max_positive / min_positive > 50`. Real `tran`/`dc` plots are never auto-log-scaled.

#### Trace colors, legend, and limits (line plots)

- Channel colors cycle through `CH1` yellow `#ffd23f`, `CH2` cyan `#38d9f5`, `CH3` magenta `#ff5ea8`, `CH4` green `#57e389`, `CH5` amber `#ff9f43`, `CH6` violet `#b388ff`, then repeat.
- Legend labels are `CH<index> · <label>` (plus `  [L]` or `  [R]` in dual-axis mode). The legend sits above the axes; when there are more than four traces the top margin is increased.
- Line width is 1.65 px; traces with more than two channels use alpha 0.86 otherwise 0.96, and earlier channels are drawn on top (`zorder = 10 - index`).
- The X limits are set to the finite `min`/`max` of the X data when there is more than one distinct X value; otherwise Matplotlib auto-scales. The Y limits are auto-scaled by Matplotlib for line plots.

#### Operating-point bar charts (`op`)

`op` bypasses the line-plot X-axis logic and calls `render_op_plot`:

- Each token becomes one bar (`v(p)`, `v(n)`, etc.); bar labels are the token labels and the X-axis label is `Operating-point variable`.
- Bar colors use the same channel palette cycling per variable.
- The Y-axis uses the common kind/unit when all bars match (`Voltage (V)`, `Current (A)`, etc.); if kinds/units are mixed it uses `Value`. For a common `V` or `A` unit the Y-ticks use `EngFormatter(places=2)`.
- Each bar is annotated with its value formatted with `EngFormatter(unit, places=3)` when the token has a unit, otherwise `{value:.4g}`.
- Bars start from zero; the Y range gets bottom padding only for negative values and 17% headroom above the maximum for value labels. Long/many bar labels rotate 20° when there are more than 8 bars or a label exceeds 10 characters.
- There is no legend; the bar labels themselves identify the traces.

### Step 5 — Titles, layout, theme, and output

- **Title:** the parsed netlist title (for example `Lesson 18: same coil with a 60 V Zener clamp`). Titles longer than 78 characters are truncated to the first 75 characters plus `...`.
- **Subtitle:** `<cir basename>  |  <ANALYSIS>` followed by the analysis arguments verbatim when present. Examples: `lesson18_flyback_zener.cir  |  TRAN 100n 5m`, `lesson27_kelvin.cir  |  OP`. Complex AC plots add `  |  complex magnitude`.
- **Watermark:** the graph base name appears in the bottom-right corner.
- **Figure:** `10.24 × 6.4` inches at 100 dpi = **1024 × 640** pixels. Background `#0c1115`; axes background `#070b0e`; major grid `#23323c`; minor dotted grid `#152028`; spines `#3c505e`; text `#e5edf2` / `#8fa3b0`.
- **Fonts/math:** title, subtitle, legend, ticks, and watermark use monospace text with `parse_math=False` so underscores and Unicode symbols render literally.
- **Margins:** line plots use `left=0.095`, `right=0.955` (or `0.905` with dual axes), `top=0.825` (`0.795` with more than four legend entries), `bottom=0.115`. OP bar charts use `left=0.12`, `right=0.955`, `top=0.825`, `bottom=0.16`.
- **Output:** `graphs/<base>.png` is overwritten on each run.

### Worked Example 1 — `lesson18_flyback_zener.cir`

Netlist excerpts:

```ngspice
* Lesson 18: same coil with a 60 V Zener clamp
.control
tran 100n 5m
setplot tran1
wrdata lesson18_flyback_zener.txt v(d) i(Lcoil) v(gate)
.endc
```

The generator decides:

1. **Title** = `Lesson 18: same coil with a 60 V Zener clamp` (GPL header lines skipped).
2. **Analysis** = `tran`, args = `100n 5m` (from the most recent command before `wrdata`).
3. **Graph base** = `lesson18_flyback_zener`, **tokens** = `["v(d)", "i(Lcoil)", "v(gate)"]`.
4. `ngspice -b` runs in a temp folder and writes `lesson18_flyback_zener.txt`.
5. The file has `ncols = 6 = 2 × 3`: real pairs. Trace extraction:
   - `v(d)` → `x = time` (col 1), `y = v(d)` (col 2), kind `V`
   - `i(Lcoil)` → `x = time` (col 3), `y = i(Lcoil)` (col 4), kind `A`
   - `v(gate)` → `x = time` (col 5), `y = v(gate)` (col 6), kind `V`
6. Kinds present = `[V, A]`, so **left Y = Voltage (V)** solid, **right Y = Current (A)** dashed. Trace order gives `CH1 · v(d) [L]` yellow, `CH2 · i(Lcoil) [R]` cyan dashed, `CH3 · v(gate) [L]` magenta.
7. **X-axis** = `Time (s)` linear with `ns`/`ms` ticks; **Y-axis** = `Voltage (V)` left and `Current (A)` right, both `EngFormatter` places=1. No auto-log Y because this is not complex AC.
8. **Subtitle** = `lesson18_flyback_zener.cir  |  TRAN 100n 5m`; output = `graphs/lesson18_flyback_zener.png`.

### Worked Example 2 — `lesson02_rc.cir` (one netlist → two graphs)

```ngspice
.control
tran 1n 1u
setplot tran1
wrdata lesson02_rc_tran.txt v(out) v(in)
ac dec 100 1k 100Meg
setplot ac1
wrdata lesson02_rc_ac.txt v(out)
.endc
```

Parsing produces two graph bases: `lesson02_rc_tran` (analysis `tran`) and `lesson02_rc_ac` (analysis `ac`). The `.cir` runs once in the temp folder and writes both `.txt` files.

- `lesson02_rc_tran` has 2 tokens (`v(out)`, `v(in)`), `ncols = 4 = 2 × 2` → real pairs; X = `Time (s)`, Y = `Voltage (V)`, left axis only.
- `lesson02_rc_ac` has 1 token (`v(out)`), `ncols = 3 = 3 × 1` → complex AC magnitude; X = `Frequency` log scale (Hz formatter), Y = `Magnitude (V)`, label `|v(out)|`, subtitle includes ` | complex magnitude`. If its positive dynamic range exceeds 50×, its Y-axis becomes logarithmic.

### Worked Example 3 — `lesson27_kelvin.cir` (`op` bar chart)

```ngspice
.control
op
setplot op1
wrdata lesson27_kelvin.txt v(p) v(n) v(k) v(s)
.endc
```

Analysis = `op`; tokens = `["v(p)", "v(n)", "v(k)", "v(s)"]`. The data is one row of four `(x, y)` pairs, so the script takes the four `y` values (`0.06`, `0.04`, `2.0`, `6.0`) and renders four bars labeled `v(p)`, `v(n)`, `v(k)`, `v(s)` with values `60.000 mV`, `40.000 mV`, `2.000 V`, `6.000 V`. X-axis = `Operating-point variable`, Y-axis = `Voltage (V)`, subtitle = `lesson27_kelvin.cir  |  OP`.

---

## Adding or Fixing a Graph — Checklist

1. **Put the deck in `embedded_sim/`** (or `netlist/` if it has no duplicate output basename). Add a leading `* Lesson N: ...` comment if you want a readable title.
2. **Inside `.control ... .endc`, put a supported analysis command before the `wrdata` line:** `tran`, `ac`, `dc`, or `op` (leading dot optional).
3. **Give `wrdata` a unique output filename and space-separated expressions:**
   ```ngspice
   wrdata my_new_graph.txt v(out) i(L1)
   ```
   The PNG will be `graphs/my_new_graph.png`; token order sets channel order (`CH1`, `CH2`, ...) and axes side/color.
4. **Run the matching generator command:**
   ```bash
   python3 graphs/generate_scope_graphs.py --only my_new_graph
   ```
5. **Check the output** in `graphs/my_new_graph.png` and the summary line. For a new deck with no existing `graphs/` entry, `--only` creates that graph; before committing, run the full generator once to confirm the complete set still reports `Generated: <total> / <total> | Failed: 0`.

### Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `FAIL <base>: data file not produced by ngspice` | Run `cd embedded_sim && ngspice -b <file>.cir` to see the simulation error; verify the `wrdata` filename matches what the netlist writes. |
| `unexpected cols=... for ... vars` | The `wrdata` file has a column count other than `2×N` or `3×N`. Check for missing/extra tokens or malformed expressions; expressions with spaces must stay inside parentheses so they remain one token. |
| Subtitle says `UNKNOWN`, X-axis says `Sweep` | No recognized `tran`/`ac`/`dc`/`op` command appeared before `wrdata`; add one inside `.control`. |
| Y-axis says `Value` or legend shows raw/odd expression text | Token does not match `v(...)`, `vm(...)`, `vdb(...)`, `vp(...)`, or `i(...)`. Use those forms or extend `classify_token()` in `generate_scope_graphs.py`. |
| `dc` sweep label says voltage when it is a current sweep | The `dc` heuristic checks the first letter of the sweep variable name: rename the current source with an `I...` name (or update the script). |
| Graph is missing after adding a `.cir` | Ensure it has a `wrdata` line; if the same output basename already exists in `embedded_sim/`, `netlist/` duplicates are intentionally skipped. |
| Wrong title in a graph | Title comes from the leading comment. Add or correct `* Lesson N: ...` near the top (GPL license lines are skipped automatically). |

---

## Manual Fallback (Optional, Not Used by the Generator)

The generator above is the source of truth for all 146 graphs. The steps below are only for inspecting one output manually or prototyping a plot without the Python script; they do not reproduce all of the generator's automatic decisions and styling. They produce `*_manual.png` so they never overwrite tracked PNGs.

For example, using `lesson18_flyback_zener.cir`:

### Step 1 — Run the netlist in `ngspice`

```bash
cd embedded_sim
ngspice -b lesson18_flyback_zener.cir
```

This writes `lesson18_flyback_zener.txt` (because the netlist contains `wrdata lesson18_flyback_zener.txt v(d) i(Lcoil) v(gate)`).

### Step 2 — Check the column layout

Because `wrdata` repeats the X-axis before **every** variable:

- **Real DC / transient (`2 × N` columns):** `v(d)` is `col 1:2`, `i(Lcoil)` is `col 3:4`, `v(gate)` is `col 5:6`.
- **Complex AC (`3 × N` columns):** `col 1` = frequency, `col 2` = `Re`, `col 3` = `Im` (compute magnitude as `sqrt(Re² + Im²)`).
- **Operating point (`op`):** a single row of pairs; use the second column of each pair as the value (or use the script's bar-chart renderer).

Confirm quickly with:

```bash
head -n 2 lesson18_flyback_zener.txt
```

### Step 3A — Plot one diagram with `gnuplot` (dual V/I axes)

```bash
gnuplot -e "
  set terminal pngcairo noenhanced size 1024,640 background rgb '#0c1115';
  set output '../graphs/lesson18_flyback_zener_manual.png';
  set border lc rgb '#3c505e';
  set tics tc rgb '#8fa3b0';
  set grid lc rgb '#23323c';
  set title 'Lesson 18: same coil with a 60 V Zener clamp' tc rgb '#e5edf2';
  set xlabel 'Time (s)' tc rgb '#e5edf2';
  set ylabel 'Voltage (V)' tc rgb '#e5edf2';
  set y2label 'Current (A)' tc rgb '#e5edf2';
  set y2tics tc rgb '#8fa3b0';
  set key top left tc rgb '#e5edf2';
  plot 'lesson18_flyback_zener.txt' using 1:2 with lines lc rgb '#ffd23f' title 'v(d) [L]', \
       '' using 5:6 with lines lc rgb '#ff5ea8' title 'v(gate) [L]', \
       '' using 3:4 axes x1y2 with lines dt 2 lc rgb '#38d9f5' title 'i(Lcoil) [R]'
"
```

*(Notice `noenhanced` so underscores never turn into subscripts, and `using 1:2`, `3:4`, `5:6` instead of `1:2`, `1:3`, `1:4`.)*

For a **complex AC** file (e.g., `lesson02_rc_ac.txt` with `freq, Re, Im`):

```bash
gnuplot -e "
  set terminal pngcairo noenhanced size 1024,640 background rgb '#0c1115';
  set output '../graphs/lesson02_rc_ac_manual.png';
  set logscale xy;
  set border lc rgb '#3c505e'; set tics tc rgb '#8fa3b0'; set grid lc rgb '#23323c';
  set xlabel 'Frequency (Hz)' tc rgb '#e5edf2';
  set ylabel '|v(out)| (V)' tc rgb '#e5edf2';
  plot 'lesson02_rc_ac.txt' using 1:(sqrt(\$2*\$2 + \$3*\$3)) with lines lc rgb '#ffd23f' title '|v(out)|'
"
```

### Step 3B — Or inspect/plot with a quick Python snippet

```bash
python3 -c "
import numpy as np, matplotlib.pyplot as plt
a = np.loadtxt('lesson18_flyback_zener.txt')
fig, ax = plt.subplots()
ax2 = ax.twinx()
ax.plot(a[:,0], a[:,1], label='v(d)')
ax.plot(a[:,4], a[:,5], label='v(gate)')
ax2.plot(a[:,2], a[:,3], '--', color='tab:cyan', label='i(Lcoil)')
ax.set_xlabel('Time (s)'); ax.set_ylabel('Voltage (V)'); ax2.set_ylabel('Current (A)')
plt.savefig('../graphs/lesson18_flyback_zener_manual.png', dpi=120, bbox_inches='tight')
"
```

When done, delete the generated `.txt` files and any `.log` file you created by redirecting stdout/stderr (all are git-ignored by `.gitignore`).

---

## Pitfalls Caught From the Earlier Gnuplot Scripts

The earlier local gnuplot scripts (`regen.sh` and `relabel.sh`, not tracked in Git) had six bugs that produced confusing labels and wrong curves:

1. **Repeated X-axis plotted as data:** Using `1:2`, `1:3`, `1:4` instead of `(2k-1):(2k)` caused every even variable to plot the sweep axis itself (for example, `i(V1)` in `lesson01_led_dc` drew a 45° line `y = x`, and `i(L1)` in `lesson13_buck` drew flat `time`).
2. **Complex AC real part plotted instead of magnitude:** `3N` AC files were plotted using column 2 (`Re(v)`) on a linear frequency axis instead of `sqrt(Re² + Im²)` on a log-frequency axis.
3. **Chopped first character in legend labels:** `awk '{$1=$2=""; print substr($0,4)}'` trimmed one extra character, turning `v(a)` → `(a)`, `v(out)` → `(out)`, and `v(sw)` → `(sw)`.
4. **Underscores turned into subscripts:** Gnuplot's `pngcairo` enhanced mode rendered `lesson01_led_dc` as `lesson01ₗed_dc` and `lesson02_rc_ac` as `lesson02ᵣcₐc`.
5. **X-axis stuck on `"index"`:** Grepping `^\s*\.\s*tran` missed `.control`-block commands (`tran`, `ac`, `dc` without a leading dot), and checking variable names for `"time"` never matched because `wrdata` puts the axis in column 1 implicitly.
6. **Generic `"value"` Y-axis:** Volts, Amps, dB, and radians shared one unlabeled scale.

---

## License

GPLv3 — see `../LICENSE` for details.
