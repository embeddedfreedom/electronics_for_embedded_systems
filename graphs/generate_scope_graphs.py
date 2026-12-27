#!/usr/bin/env python3
# Copyright (C) 2026 Diptopal Basu <embeddedfreedom>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""Generate dark oscilloscope waveform PNGs for all ngspice decks in this repo.

Standalone: does NOT require `.ngspice_temp/` to be checked into git.
By default, runs `ngspice -b` for each `.cir` inside a temporary directory
(cleaned up automatically on exit) and writes PNGs directly to `graphs/`.

Optional fast path when you already have pre-generated `.txt` files:
    python3 graphs/generate_scope_graphs.py --data-dir .ngspice_temp

Fixes all bugs from the earlier gnuplot scripts:
  1. Uses wrdata (x, y) pairs (cols 2k-1, 2k) instead of plotting repeated x cols.
  2. Handles complex AC wrdata (freq, re, im) triples -> |H| magnitude.
  3. Preserves full variable names (no clipped 'v' from v(out) -> (out)).
  4. Never turns underscores into subscripts.
  5. Detects tran / ac / dc / op even without a leading dot inside .control blocks.
  6. Uses proper SI engineering units (EngFormatter), log-freq X for AC, and
     dual Y-axes when mixing voltages and currents (or dB and phase).
  7. Skips GPL license boilerplate when locating the lesson title comment.
  8. Renders `op` operating-point data as a labeled bar chart.
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile
import warnings
import numpy as np

os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_scope_cache")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import EngFormatter, ScalarFormatter

warnings.filterwarnings("ignore", category=UserWarning)

GRAPH_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(GRAPH_DIR)

# Rigol/Tektronix-inspired dark oscilloscope palette
FIG_BG = "#0c1115"
AX_BG = "#070b0e"
GRID_MAJ = "#23323c"
GRID_MIN = "#152028"
SPINE_COL = "#3c505e"
TEXT_MAIN = "#e5edf2"
TEXT_MUTED = "#8fa3b0"

CH_COLORS = [
    "#ffd23f",  # CH1 yellow
    "#38d9f5",  # CH2 cyan
    "#ff5ea8",  # CH3 magenta
    "#57e389",  # CH4 green
    "#ff9f43",  # CH5 amber
    "#b388ff",  # CH6 violet
]


def tokenize_vars(exprs: str):
    toks, buf, depth = [], "", 0
    for ch in exprs:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch.isspace() and depth == 0:
            if buf:
                toks.append(buf)
                buf = ""
        else:
            buf += ch
    if buf:
        toks.append(buf)
    return toks


def classify_token(tok: str, is_complex_ac: bool):
    t = tok.strip()
    tl = t.lower()
    if tl.startswith("vdb("):
        return "dB", "dB", t
    if tl.startswith("vp("):
        return "phase", "rad", t
    if tl.startswith("vm(") or tl.startswith("v("):
        return "V", "V", (f"|{t}|" if is_complex_ac else t)
    if tl.startswith("i(") or (tl.startswith("@") and "[id]" in tl) or "[i" in tl:
        return "A", "A", (f"|{t}|" if is_complex_ac else t)
    return "val", "", (f"|{t}|" if is_complex_ac else t)


def unit_axis_label(kind: str, is_complex_ac: bool):
    if kind == "V":
        return "Magnitude (V)" if is_complex_ac else "Voltage (V)"
    if kind == "A":
        return "Magnitude (A)" if is_complex_ac else "Current (A)"
    if kind == "dB":
        return "Magnitude (dB)"
    if kind == "phase":
        return "Phase (rad)"
    return "Value"


LICENSE_COMMENT_RE = re.compile(
    r"^(?:"
    r"Copyright\s+\(C\)|"
    r"This program is free software|"
    r"it under the terms of|"
    r"the Free Software Foundation|"
    r"\(at your option\)|"
    r"This program is distributed in the hope|"
    r"but WITHOUT ANY WARRANTY|"
    r"MERCHANTABILITY or FITNESS|"
    r"GNU General Public License|"
    r"You should have received a copy|"
    r"along with this program|"
    r"of MERCHANTABILITY"
    r")",
    re.I,
)


def extract_cir_title(lines):
    """Return the lesson title comment, skipping leading copyright/GPL boilerplate."""
    comments = []
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if s.startswith("*"):
            cand = s.lstrip("*").strip()
            if cand:
                comments.append(cand)
            continue
        break
    for cand in comments:
        if re.match(r"^Lesson\s+\d+\b", cand, re.I):
            return cand
    for cand in comments:
        if not LICENSE_COMMENT_RE.match(cand):
            return cand
    return comments[0] if comments else ""


def parse_cir_metadata():
    """Return mapping: graphbase -> dict(cir, cir_abs, out_file, title, analysis, analysis_args, toks)."""
    wr_map = {}
    for folder in ["embedded_sim", "netlist"]:
        d = os.path.join(ROOT, folder)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".cir"):
                continue
            path = os.path.join(d, fn)
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()
            title = extract_cir_title(lines)
            cur_analysis = ("unknown", "")
            for line in lines:
                s = line.strip()
                if not s or s.startswith("*"):
                    continue
                m = re.match(r"^\.?\s*(tran|ac|dc|op)\b(.*)$", s, re.I)
                if m:
                    cur_analysis = (m.group(1).lower(), m.group(2).strip())
                if re.match(r"^wrdata\b", s, re.I):
                    parts = s.split(None, 2)
                    if len(parts) < 3:
                        continue
                    out_file = parts[1]
                    base = os.path.splitext(os.path.basename(out_file))[0]
                    toks = tokenize_vars(parts[2])
                    if base in wr_map and folder == "netlist":
                        continue
                    wr_map[base] = {
                        "cir": f"{folder}/{fn}",
                        "cir_abs": path,
                        "out_file": out_file,
                        "title": title or base,
                        "analysis": cur_analysis[0],
                        "analysis_args": cur_analysis[1],
                        "toks": toks,
                    }
    return wr_map


def make_formatter(unit: str):
    if unit in ("V", "A", "s", "Hz", "Ω"):
        return EngFormatter(unit=unit, places=1, sep=" ")
    return ScalarFormatter()


def style_axis(ax):
    ax.set_facecolor(AX_BG)
    for sp in ax.spines.values():
        sp.set_color(SPINE_COL)
        sp.set_linewidth(0.9)
    ax.tick_params(axis="both", which="major", colors=TEXT_MUTED, labelsize=8.5, length=4)
    ax.tick_params(axis="both", which="minor", colors=TEXT_MUTED, labelsize=7.5, length=2.2)
    ax.grid(True, which="major", color=GRID_MAJ, linewidth=0.75, linestyle="-")
    ax.grid(True, which="minor", color=GRID_MIN, linewidth=0.45, linestyle=":")


def run_ngspice(cir_abs: str, work_dir: str):
    subprocess.run(
        ["ngspice", "-b", cir_abs],
        cwd=work_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )


def add_plot_titles_and_watermark(fig, base: str, meta: dict, is_complex_ac: bool = False):
    clean_title = meta["title"]
    if len(clean_title) > 78:
        clean_title = clean_title[:75] + "..."
    analysis_str = meta["analysis"].upper()
    if meta["analysis_args"]:
        analysis_str += f" {meta['analysis_args']}"
    subtitle = f"{os.path.basename(meta['cir'])}  |  {analysis_str}"
    if is_complex_ac:
        subtitle += "  |  complex magnitude"

    fig.text(0.06, 0.945, clean_title, color=TEXT_MAIN, fontsize=12.5, fontweight="bold",
             family="monospace", parse_math=False)
    fig.text(0.06, 0.908, subtitle, color=TEXT_MUTED, fontsize=8.4,
             family="monospace", parse_math=False)
    fig.text(0.94, 0.018, base, color="#526775", fontsize=7.5, ha="right",
             family="monospace", parse_math=False)


def render_op_plot(base: str, meta: dict, traces: list):
    """Draw a single operating-point row as labeled bars instead of a line."""
    values = np.array([float(tr["y"][-1]) for tr in traces], dtype=float)
    labels = [tr["label"] for tr in traces]
    idx = np.arange(len(values))

    units = {tr["unit"] for tr in traces}
    kinds = {tr["kind"] for tr in traces}
    common_unit = next(iter(units)) if len(units) == 1 else ""
    common_kind = next(iter(kinds)) if len(kinds) == 1 else "val"

    fig, ax = plt.subplots(figsize=(10.24, 6.4), dpi=100)
    fig.patch.set_facecolor(FIG_BG)
    style_axis(ax)
    ax.grid(False, axis="x")

    colors = [CH_COLORS[i % len(CH_COLORS)] for i in range(len(values))]
    bars = ax.bar(idx, values, width=0.58, color=colors, edgecolor=AX_BG,
                  linewidth=0.8, zorder=3)
    ax.axhline(0.0, color=SPINE_COL, linewidth=0.8, zorder=4)

    finite = values[np.isfinite(values)]
    if finite.size:
        vmin = min(0.0, float(finite.min()))
        vmax = max(0.0, float(finite.max()))
    else:
        vmin, vmax = 0.0, 1.0
    span = vmax - vmin
    if span <= 0:
        span = max(abs(vmax), 1.0)
    bottom = vmin - 0.12 * span if vmin < 0 else 0.0
    top = vmax + 0.17 * span
    ax.set_ylim(bottom, top)

    for bar, val, tr in zip(bars, values, traces):
        if not np.isfinite(val):
            continue
        if tr["unit"]:
            val_txt = EngFormatter(unit=tr["unit"], places=3, sep=" ")(val)
        else:
            val_txt = f"{val:.4g}"
        above = val >= 0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + (0.025 * span if above else -0.025 * span),
            val_txt,
            ha="center",
            va="bottom" if above else "top",
            color=TEXT_MAIN,
            fontsize=8.6 if len(values) <= 8 else 7.4,
            family="monospace",
            zorder=6,
        )

    ax.tick_params(axis="x", colors=TEXT_MUTED, length=0)
    ax.set_xticks(idx)
    rot = 20 if (len(labels) > 8 or max((len(l) for l in labels), default=0) > 10) else 0
    ax.set_xticklabels(labels, color=TEXT_MAIN, fontsize=8.8, family="monospace",
                       rotation=rot, ha="right" if rot else "center")
    ax.set_xlim(-0.6, len(values) - 0.4)
    ax.set_xlabel("Operating-point variable", color=TEXT_MAIN, fontsize=9.5,
                  fontweight="bold", labelpad=8)

    if common_unit in ("V", "A"):
        ax.yaxis.set_major_formatter(EngFormatter(unit=common_unit, places=2, sep=" "))
    ax.set_ylabel(unit_axis_label(common_kind, False), color=TEXT_MAIN,
                  fontsize=9.5, fontweight="bold", labelpad=8)

    add_plot_titles_and_watermark(fig, base, meta)
    fig.subplots_adjust(left=0.12, right=0.955, top=0.825, bottom=0.16)

    out_png = os.path.join(GRAPH_DIR, f"{base}.png")
    fig.savefig(out_png, facecolor=FIG_BG, dpi=100)
    plt.close(fig)
    return True, "ok"


def render_plot(base: str, meta: dict, data_path: str):
    arr = np.loadtxt(data_path)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    if arr.shape[0] == 0 or arr.shape[1] < 2:
        return False, "empty/too few cols"

    toks = meta["toks"]
    n = len(toks)
    ncols = arr.shape[1]
    is_complex_ac = (ncols == 3 * n)
    if ncols not in (2 * n, 3 * n):
        return False, f"unexpected cols={ncols} for {n} vars"

    traces = []
    for k, tok in enumerate(toks):
        if is_complex_ac:
            x = arr[:, 3 * k]
            re_y = arr[:, 3 * k + 1]
            im_y = arr[:, 3 * k + 2]
            y = np.hypot(re_y, im_y)
        else:
            x = arr[:, 2 * k]
            y = arr[:, 2 * k + 1]
        kind, unit, lbl = classify_token(tok, is_complex_ac)
        traces.append({"x": x, "y": y, "kind": kind, "unit": unit, "label": lbl})

    atype = meta["analysis"]
    if atype == "op":
        return render_op_plot(base, meta, traces)
    if atype == "tran":
        xlabel, xunit, use_logx = "Time", "s", False
    elif atype == "ac":
        xlabel, xunit, use_logx = "Frequency", "Hz", True
    elif atype == "dc":
        sw_var = meta["analysis_args"].split()[0] if meta["analysis_args"].split() else "Sweep"
        if sw_var.lower().startswith("i"):
            xlabel, xunit = f"Sweep current {sw_var}", "A"
        else:
            xlabel, xunit = f"Sweep voltage {sw_var}", "V"
        use_logx = False
    else:
        xlabel, xunit, use_logx = "Sweep", "", False

    kinds_present = []
    for tr in traces:
        if tr["kind"] not in kinds_present:
            kinds_present.append(tr["kind"])

    use_dual = False
    left_kind = kinds_present[0]
    right_kind = None
    if len(kinds_present) >= 2:
        if "V" in kinds_present and "A" in kinds_present:
            left_kind, right_kind, use_dual = "V", "A", True
        elif "dB" in kinds_present and "phase" in kinds_present:
            left_kind, right_kind, use_dual = "dB", "phase", True
        else:
            left_kind, right_kind, use_dual = kinds_present[0], kinds_present[1], True

    fig, ax = plt.subplots(figsize=(10.24, 6.4), dpi=100)
    fig.patch.set_facecolor(FIG_BG)
    style_axis(ax)

    ax2 = None
    if use_dual:
        ax2 = ax.twinx()
        ax2.spines["right"].set_color(SPINE_COL)
        ax2.spines["right"].set_linewidth(0.9)
        ax2.spines["top"].set_visible(False)
        ax2.spines["left"].set_visible(False)
        ax2.spines["bottom"].set_visible(False)
        ax2.tick_params(axis="y", which="major", colors=TEXT_MUTED, labelsize=8.5, length=4)
        ax2.tick_params(axis="y", which="minor", colors=TEXT_MUTED, labelsize=7.5, length=2.2)

    handles, labels = [], []
    left_vals, right_vals = [], []

    for idx, tr in enumerate(traces):
        col = CH_COLORS[idx % len(CH_COLORS)]
        on_right = use_dual and tr["kind"] == right_kind
        target_ax = ax2 if on_right else ax
        ls = "--" if on_right else "-"
        tag = f"CH{idx + 1} · {tr['label']}"
        if use_dual:
            tag += "  [R]" if on_right else "  [L]"
        line, = target_ax.plot(
            tr["x"], tr["y"],
            color=col, linestyle=ls, linewidth=1.65,
            alpha=0.86 if len(traces) > 2 else 0.96,
            zorder=10 - idx,
            label=tag,
        )
        handles.append(line)
        labels.append(tag)
        if on_right:
            right_vals.append(tr["y"])
        else:
            left_vals.append(tr["y"])

    if use_logx and all(np.all(tr["x"] > 0) for tr in traces):
        ax.set_xscale("log")
        ax.xaxis.set_major_formatter(make_formatter("Hz"))
    elif xunit:
        ax.xaxis.set_major_formatter(make_formatter(xunit))

    def maybe_logy(target_ax, val_arrays, kind):
        if not (is_complex_ac and kind in ("V", "A")):
            return False
        vals = np.concatenate([v[np.isfinite(v)] for v in val_arrays]) if val_arrays else np.array([])
        vals = vals[vals > 0]
        if vals.size == 0:
            return False
        vmax, vmin = float(vals.max()), float(vals.min())
        if vmax / max(vmin, 1e-30) > 50:
            target_ax.set_yscale("log")
            return True
        return False

    maybe_logy(ax, left_vals, left_kind)
    l_unit = traces[0]["unit"] if not use_dual else ("V" if left_kind == "V" else ("A" if left_kind == "A" else ""))
    ax.yaxis.set_major_formatter(make_formatter(l_unit))
    ax.set_ylabel(unit_axis_label(left_kind, is_complex_ac), color=TEXT_MAIN, fontsize=9.5, fontweight="bold", labelpad=8)
    ax.set_xlabel(f"{xlabel} ({xunit})" if xunit and not use_logx else xlabel, color=TEXT_MAIN, fontsize=9.5, fontweight="bold", labelpad=8)

    if ax2 is not None:
        maybe_logy(ax2, right_vals, right_kind)
        r_unit = "V" if right_kind == "V" else ("A" if right_kind == "A" else "")
        ax2.yaxis.set_major_formatter(make_formatter(r_unit))
        ax2.set_ylabel(unit_axis_label(right_kind, is_complex_ac), color=TEXT_MAIN, fontsize=9.5, fontweight="bold", labelpad=8)

    xs_all = np.concatenate([tr["x"] for tr in traces])
    xs_fin = xs_all[np.isfinite(xs_all)]
    if xs_fin.size > 1 and xs_fin.max() > xs_fin.min():
        ax.set_xlim(xs_fin.min(), xs_fin.max())

    add_plot_titles_and_watermark(fig, base, meta, is_complex_ac)

    leg = ax.legend(
        handles, labels,
        loc="lower left",
        bbox_to_anchor=(0.0, 1.02),
        frameon=True,
        facecolor="#0f171c",
        edgecolor=SPINE_COL,
        framealpha=0.95,
        fontsize=8.0,
        ncol=min(4, max(1, len(labels))),
        borderpad=0.42,
        labelspacing=0.28,
        handlelength=1.9,
        columnspacing=1.2,
    )
    for txt in leg.get_texts():
        txt.set_color(TEXT_MAIN)
        txt.set_family("monospace")

    top_margin = 0.795 if len(labels) > 4 else 0.825
    fig.subplots_adjust(left=0.095, right=0.905 if use_dual else 0.955, top=top_margin, bottom=0.115)

    out_png = os.path.join(GRAPH_DIR, f"{base}.png")
    fig.savefig(out_png, facecolor=FIG_BG, dpi=100)
    plt.close(fig)
    return True, "ok"


def main():
    parser = argparse.ArgumentParser(description="Generate dark oscilloscope PNGs from ngspice netlists.")
    parser.add_argument(
        "--data-dir",
        help="Optional directory containing pre-generated wrdata .txt files. "
             "When omitted (or if a file is missing), ngspice -b is run in a temp directory.",
    )
    parser.add_argument(
        "--only",
        help="Optional substring filter to regenerate matching graph names only (e.g. lesson13).",
    )
    args = parser.parse_args()

    os.makedirs(GRAPH_DIR, exist_ok=True)
    wr_map = parse_cir_metadata()
    if args.only:
        wr_map = {k: v for k, v in wr_map.items() if args.only in k}

    ok = 0
    failed = []
    ran_cirs = set()

    with tempfile.TemporaryDirectory(prefix="efe_scope_") as tmp:
        for base in sorted(wr_map.keys()):
            meta = wr_map[base]
            out_name = os.path.basename(meta["out_file"])
            data_path = None

            if args.data_dir:
                cand = os.path.join(args.data_dir, out_name)
                if os.path.exists(cand):
                    data_path = cand

            if data_path is None:
                if meta["cir_abs"] not in ran_cirs:
                    run_ngspice(meta["cir_abs"], tmp)
                    ran_cirs.add(meta["cir_abs"])
                cand = os.path.join(tmp, out_name)
                if os.path.exists(cand):
                    data_path = cand

            if data_path is None:
                failed.append((base, "data file not produced by ngspice"))
                continue

            try:
                success, msg = render_plot(base, meta, data_path)
                if success:
                    ok += 1
                else:
                    failed.append((base, msg))
            except Exception as exc:
                failed.append((base, repr(exc)))

    print(f"=== Generated: {ok} / {len(wr_map)}  |  Failed: {len(failed)} ===")
    for b, m in failed:
        print(f"  FAIL {b}: {m}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
