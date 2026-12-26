# Graphs — Dark Oscilloscope Waveform Plots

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

Rendered waveform plots for all **146 ngspice simulation decks** in this repository (`../embedded_sim/*.cir` and `../netlist/*.cir`).

- **Generator script:** `generate_scope_graphs.py` (tracked right here in `graphs/`)
- **Output:** 146 PNGs (`1024×640`, dark oscilloscope theme) in this folder
- **Stack:** Python 3, `numpy`, `matplotlib`, and `ngspice` (no temporary folder needs to be committed to Git)

---

## Quick Start (Regenerate All 146 Graphs)

From the repository root, run:

```bash
python3 graphs/generate_scope_graphs.py
```

By default, the script runs `ngspice -b` for each `.cir` inside a **disposable OS temp directory** (automatically deleted when finished), leaving no `.txt` or `.log` clutter in the repository.

Optional flags:

```bash
# Regenerate only graphs matching a substring (e.g. one lesson)
python3 graphs/generate_scope_graphs.py --only lesson13

# Reuse existing pre-generated .txt waveform files instead of re-running ngspice
python3 graphs/generate_scope_graphs.py --data-dir /path/to/txt_outputs
```

---

## End-to-End Process

### 1. Discover metadata from every `.cir` file

For each `.cir` file in `embedded_sim/` and `netlist/` (preferring `embedded_sim/` when both reference the same output name), the script parses:

1. **Title:** The first non-empty `*` comment line at the top of the netlist (e.g., `* Lesson 1: 3.3 V GPIO driving a red LED`).
2. **Active analysis type & arguments:** The most recent `tran`, `ac`, or `dc` command **before** the `wrdata` line, matching **with or without a leading dot**:
   ```regex
   ^\.?\s*(tran|ac|dc)\b(.*)$
   ```
   *(This is critical because these netlists run `tran`, `ac`, and `dc` inside `.control ... endc` blocks without a leading dot.)*
3. **Output filename & plotted expressions:** From each `wrdata <out_file> <expr1> <expr2> ...` line, tokenized while respecting balanced parentheses so expressions like `v(out)` or `i(Vsense)` stay intact.

### 2. Decode `ngspice wrdata` column layout

Raw `wrdata` files are **not** `(x, y1, y2, y3)`. The script checks the actual column count (`ncols`) against the number of expressions (`N`):

- **`ncols == 2 × N` (real DC / transient / `vdb()` / `vp()`):**
  ngspice writes an `(x, y)` pair **for every variable**:
  ```text
  col 1 = x1,  col 2 = y1,  col 3 = x2,  col 4 = y2, ...
  ```
  Trace `k` is extracted as `x = arr[:, 2*k]`, `y = arr[:, 2*k + 1]`.

- **`ncols == 3 × N` (complex AC vector, 17 decks):**
  When an AC vector is written without `mag()` / `vdb()` / `vp()`, ngspice writes `(freq, real, imag)` triples:
  ```text
  col 1 = freq,  col 2 = Re(y1),  col 3 = Im(y1), ...
  ```
  The script extracts `x = arr[:, 3*k]` and computes true magnitude `y = np.hypot(re, im)` = $\sqrt{\text{Re}^2 + \text{Im}^2}$.

### 3. Determine X-axis label, units, and scale

| Detected analysis | X-axis label | Tick formatter | Scale |
|---|---|---|---|
| `tran ...` | `Time (s)` | `EngFormatter("s")` (`ns`, `µs`, `ms`) | Linear |
| `ac ...` | `Frequency` | `EngFormatter("Hz")` (`Hz`, `kHz`, `MHz`) | Log (when all `x > 0`) |
| `dc V...` | `Sweep voltage <var> (V)` | `EngFormatter("V")` | Linear |
| `dc I...` | `Sweep current <var> (A)` | `EngFormatter("A")` | Linear |

### 4. Classify trace labels, Y-axis units, and dual axes

Each expression token is classified to choose its display label, unit, and axis side:

| Token pattern | Kind | Axis label | Legend format | Formatter |
|---|---|---|---|---|
| `vdb(...)` | `dB` | `Magnitude (dB)` | `vdb(...)` | `ScalarFormatter` |
| `vp(...)` | `phase` | `Phase (rad)` | `vp(...)` | `ScalarFormatter` |
| `v(...)`, `vm(...)` | `V` | `Voltage (V)` or `Magnitude (V)` (AC) | `v(...)` or `\|v(...)\|` | `EngFormatter("V")` |
| `i(...)`, `@m1[id]` | `A` | `Current (A)` or `Magnitude (A)` (AC) | `i(...)` or `\|i(...)\|` | `EngFormatter("A")` |
| Other | `val` | `Value` | Raw token | `ScalarFormatter` |

- **Dual Y-axes (`[L]` / `[R]`):** When a plot mixes two different kinds (most commonly **Voltage + Current** or **dB + Phase**), the first kind goes on the left Y-axis (solid lines) and the second goes on the right Y-axis (dashed lines), with `[L]` / `[R]` tags in the channel legend.
- **Automatic log-Y for AC magnitude:** For complex AC voltage/current plots whose positive dynamic range exceeds **50×** (such as PDN impedance, RC roll-off, and common-mode filters), the Y-axis automatically switches to logarithmic so notches and anti-resonance peaks remain clearly visible.
- **Trace layering:** When more than 2 traces share a plot, earlier channels (`CH1`, `CH2`) use higher `zorder` and subtle alpha (`0.86`) so primary outputs stay legible over dense switching waveforms.

### 5. Render the oscilloscope layout

- Dark charcoal frame (`#0c1115`), phosphor-black graticule (`#070b0e`), major/minor gridlines (`#23323c` / `#152028`), high-contrast channel colors (yellow, cyan, magenta, green, amber, violet).
- Title & subtitle (`<cir_file> | <ANALYSIS args>`) rendered with `parse_math=False` so underscores and symbols stay literal.
- Channel legend bar placed **above** the graticule so it never covers waveforms.
- Small filename watermark (`<base>`) in the bottom-right corner.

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
