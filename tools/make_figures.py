#!/usr/bin/env python3
"""Figures for the derived-not-guessed README.

F1 main_result, F2 bomber_envelope, F3 lift_artefact, F4 dog_contact, F5 timeline, and a contact sheet.

Every number is read from the study data; nothing is written back to it. Each figure runs the asserts listed in
the build plan before it is drawn. A failed assert stops that figure only, and the failure is reported at the end
with a non-zero exit code.

usage:
    DNG_STUDY=/path/to/study python3 tools/make_figures.py [--out DIR] [--sheet FILE.jpg] [--only F1,F2,...]
                                                          [--v3b-npz FILE]

DNG_STUDY defaults to the study/ folder next to this repository's tools/ folder. Figures go to docs/figures/
(PNG at 200 dpi, about 1600 px wide, plus SVG). F5 also writes docs/figures/timeline.csv, from the modification
times of the study files (copies made without times will give different times).
"""
import argparse
import csv
import datetime as dt
import json
import math
import os
import sys
import textwrap

import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402
import matplotlib.transforms as mtransforms  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STUDY = os.environ.get("DNG_STUDY") or os.path.join(ROOT, "study")
OUT = os.path.join(ROOT, "docs", "figures")

# ---- style (GH_DEMO_PLAN, Task B) -------------------------------------------------------------------------------
WHITE = "#ffffff"
INK = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"
DERIVED = "#257de0"     # derived, pass share, inconclusive outline
GUESSED = "#f47230"     # guessed answers, only where two series must be told apart
TRACK = "#ececec"       # fail track
BLOCK = "#4d4d4d"       # blocked contact cells
FREE = "#f2f2f2"        # free contact cells
DPI = 200
W_IN = 8.0              # 8 in x 200 dpi = 1600 px wide


def pick_font():
    for name in ("Helvetica", "DejaVu Sans"):
        try:
            font_manager.findfont(font_manager.FontProperties(family=name), fallback_to_default=False)
            return name
        except ValueError:
            continue
    return "DejaVu Sans"


FONT = pick_font()
plt.rcParams.update({
    "font.family": FONT, "font.size": 11, "text.color": INK,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "axes.facecolor": WHITE,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": MUTED, "ytick.color": INK, "xtick.labelsize": 9.5, "ytick.labelsize": 10,
    "figure.facecolor": WHITE, "savefig.facecolor": WHITE,
    "svg.fonttype": "path",
})


def rgb(hex_):
    hex_ = hex_.lstrip("#")
    return np.array([int(hex_[i:i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255.0


# ---- helpers ----------------------------------------------------------------------------------------------------
class CheckFailed(AssertionError):
    pass


def check(cond, msg):
    if not cond:
        raise CheckFailed(msg)


def study_path(rel):
    return os.path.join(STUDY, *rel.split("/"))


def jload(rel):
    p = study_path(rel)
    if not os.path.exists(p):
        raise FileNotFoundError(f"missing input {rel} under {STUDY} (set DNG_STUDY)")
    with open(p) as f:
        return json.load(f)


def parse_label(lab):
    pred, machine, size, variant, seed = lab.split("__")
    return pred, machine, size, variant, seed


def header(fig, W, H, title, subtitle, source):
    """Title, subtitle (wrapped to the figure width) at the top; the source line(s) at the bottom left.

    Positions are inches from the top (title, subtitle) or the bottom (source), converted to figure fractions.
    """
    fig.text(0.25 / W, 1 - 0.28 / H, title, ha="left", va="top", fontsize=13, fontweight="bold", color=INK)
    sub_lines = textwrap.wrap(subtitle, width=int(W * 13.2))
    for k, line in enumerate(sub_lines):
        fig.text(0.25 / W, 1 - (0.62 + 0.19 * k) / H, line, ha="left", va="top", fontsize=10.5, color=MUTED)
    src_lines = textwrap.wrap(source, width=int(W * 16))
    for k, line in enumerate(reversed(src_lines)):
        fig.text(0.25 / W, (0.14 + 0.135 * k) / H, line, ha="left", va="bottom", fontsize=8.5, color=MUTED)
    return 1 - (0.62 + 0.19 * len(sub_lines)) / H


def save(fig, name, out):
    os.makedirs(out, exist_ok=True)
    png = os.path.join(out, name + ".png")
    fig.savefig(png, dpi=DPI, facecolor=WHITE)
    fig.savefig(os.path.join(out, name + ".svg"), facecolor=WHITE)
    plt.close(fig)
    return png


def ax_inches(fig, W, H, x0, y0, w, h):
    """Axes from inches measured from the figure's bottom-left corner."""
    return fig.add_axes([x0 / W, y0 / H, w / W, h / H])


def new_figure(W, H):
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.set_facecolor(WHITE)
    return fig


def pct(x):
    return f"{100 * x:.0f}%"


# ---- F1 main_result -----------------------------------------------------------------------------------------------
HALF_STEP_TOL = {  # (machine, test, field): (kind, threshold); tolerance is 2 % of the threshold (RESULTS D-10)
    ("rover_truck", "v2_R0_contact", "bump_over_clearance"): ("max", 1.0),
    ("rover_truck", "R1_rest", "q_over_travel"): ("absdiff", 0.05),
    ("rover_truck", "R2_drop", "max_q_over_bump"): ("max", 0.98),
    ("rover_truck", "R2_drop", "settle_over_tau"): ("scalar", 3.0),
    ("stealth_fighter", "v2_F0_contact", "bump_over_stroke"): ("max", 1.0),
    ("stealth_fighter", "F1_rest", "q_over_travel"): ("absdiff", 0.05),
    ("stealth_fighter", "F2_drop", "max_q_over_bump"): ("max", 0.98),
    ("stealth_fighter", "F3_settle", "settle_over_tau"): ("scalar", 3.0),
    ("robot_dog", "D3_stand", "max_joint_dev_deg"): ("scalar", 3.0),
}


def _metric(rec, test, field, kind):
    x = rec[test][field]
    if kind == "max":
        return float(x) if isinstance(x, (int, float)) else max(x)
    return float(x)


def half_step_moved(lab, rec):
    """Tests whose metric moves by more than 2 % of its threshold between dt and dt/2 (RESULTS D-10).

    score.py only checks pass/fail flips; this is the post-hoc metric rule the results report.
    """
    _, machine, _, _, _ = parse_label(lab)
    a, b = rec["dt"], rec["dt_half"]
    moved = []
    for (mach, test, field), (kind, thr) in HALF_STEP_TOL.items():
        if mach != machine or test not in a or field not in a[test]:
            continue
        if kind == "absdiff":
            d = max(abs(x - y) for x, y in zip(a[test][field], b[test][field]))
        else:
            d = abs(_metric(a, test, field, kind) - _metric(b, test, field, kind))
        if d > 0.02 * thr:
            moved.append(test)
    return moved


def v1_verdict(rec):
    return "pass" if rec["functional"] else "fail"


def v2_verdict(lab, rec):
    if not rec["functional_v2"]:
        return "fail"
    return "inconclusive" if half_step_moved(lab, rec) else "pass"


def v3b_verdict(rec):
    return rec["tests"]["verdict"]


def tally(records, keep, verdict):
    c = {"pass": 0, "inconclusive": 0, "fail": 0, "n": 0}
    for lab, rec in records.items():
        if keep(lab):
            c["n"] += 1
            c[verdict(lab, rec)] += 1
    return c


def fig_f1(out):
    v1 = jload("results/scores_rover_truck_stealth_fighter_robot_dog.json")["results"]
    v2 = jload("results/scores_v2_rover_truck_stealth_fighter_robot_dog.json")["results"]
    v3 = jload("v3/results/scores_v3b.json")["results"]

    def cond(var, pred=None):
        return lambda lab: parse_label(lab)[3] == var and (pred is None or parse_label(lab)[0] == pred)

    derived = lambda lab: parse_label(lab)[0] == "derived"  # noqa: E731
    bomber = lambda lab: parse_label(lab)[1] == "heavy_bomber"  # noqa: E731

    def row(c):
        return (c["pass"], c["inconclusive"], c["n"], c["fail"])

    counts = {
        "v1": {
            "W": None,
            "plain": row(tally(v1, cond("plain"), lambda l, r: v1_verdict(r))),
            "informed": row(tally(v1, cond("informed"), lambda l, r: v1_verdict(r))),
            "derived": row(tally(v1, derived, lambda l, r: v1_verdict(r))),
        },
        "v2": {
            "W": row(tally(v2, cond("withheld"), v2_verdict)),
            "plain": row(tally(v2, cond("plain"), v2_verdict)),
            "informed": row(tally(v2, cond("informed"), v2_verdict)),
            "derived": row(tally(v2, derived, v2_verdict)),
        },
        "v3b": {
            "W": row(tally(v3, lambda l: bomber(l) and cond("withheld")(l), lambda l, r: v3b_verdict(r))),
            "plain": row(tally(v3, lambda l: bomber(l) and cond("plain")(l), lambda l, r: v3b_verdict(r))),
            "informed": row(tally(v3, lambda l: bomber(l) and cond("informed")(l), lambda l, r: v3b_verdict(r))),
            "derived": row(tally(v3, lambda l: bomber(l) and derived(l), lambda l, r: v3b_verdict(r))),
        },
    }
    # the asserts the plan lists (pass, inconclusive, n, fail)
    expect = {
        "v1": {"plain": (0, 0, 42), "informed": (10, 0, 42), "derived": (2, 0, 6)},
        "v2": {"W": (5, 0, 42), "plain": (18, 0, 42), "informed": (37, 1, 42), "derived": (6, 0, 6)},
        "v3b": {"W": (1, 0, 14), "plain": (13, 1, 14), "informed": (10, 4, 14), "derived": (2, 0, 2)},
    }
    for panel, rows in expect.items():
        for key, (p, i, n) in rows.items():
            got = counts[panel][key]
            check((got[0], got[1], got[2]) == (p, i, n),
                  f"F1 {panel} {key}: expected {p}/{n} +{i} inconclusive, got {got[0]}/{got[2]} +{got[1]}")
    # the v2 informed inconclusive answer is the Opus full-size fighter (RESULTS, v2 section)
    flagged = [lab for lab, rec in v2.items() if parse_label(lab)[3] == "informed" and rec["functional_v2"]
               and half_step_moved(lab, rec)]
    check(flagged == ["opus__stealth_fighter__full__informed__s1"], f"F1 v2 inconclusive answer: {flagged}")
    # the v3b bomber rows: derived rows are the two bomber rule runs
    check(sum(1 for lab in v3 if derived(lab) and bomber(lab)) == 2, "F1 v3b derived rows")

    # ---- layout (inches) ----
    row_h, bar_h = 0.42, 0.5
    panel_title_h, panel_gap = 0.34, 0.30
    panel_h = panel_title_h + 4 * row_h
    top_pad = 1.18
    bottom_pad = 1.2
    H = top_pad + 3 * panel_h + 2 * panel_gap + bottom_pad
    fig = new_figure(W_IN, H)
    header(fig, W_IN, H, "Pass share by condition across the three test versions",
           "Pass share of answers per condition. v2 plain and informed are exploratory (tests written after those "
           "answers were scored).",
           "Source: study/results/scores_rover_truck_stealth_fighter_robot_dog.json (v1), "
           "study/results/scores_v2_rover_truck_stealth_fighter_robot_dog.json (v2), "
           "study/v3/results/scores_v3b.json (v3b). Inconclusive: a pass at dt and dt/2 with a metric moving more "
           "than 2% of its threshold (RESULTS D-10), counted as not passed.")

    row_labels = [
        ("W", "Guessed: length\nand joints only (W)"),
        ("plain", "+ measured geometry\n(plain)"),
        ("informed", "+ requirements and\nload case (informed)"),
        ("derived", "Derived by rule"),
    ]
    panels = [
        ("v1 · frozen tests (prespecified; dog crouch as run, D-7)", "v1", False),
        ("v2 · repaired tests (post-hoc); plain and informed exploratory", "v2", True),
        ("v3b · blind test, bomber only", "v3b", False),
    ]
    for k, (ptitle, pkey, _) in enumerate(panels):
        top_of_panel = H - top_pad - k * (panel_h + panel_gap)
        y_axes_bottom = top_of_panel - panel_title_h - 4 * row_h
        fig.text(2.1 / W_IN, (top_of_panel - 0.04) / H, ptitle, ha="left", va="top", fontsize=11,
                 fontweight="bold", color=INK)
        ax = ax_inches(fig, W_IN, H, 2.15, y_axes_bottom, 4.1, 4 * row_h)
        ax.set_xlim(0, 1)
        ax.set_ylim(-0.5, 3.5)
        ax.set_yticks([3, 2, 1, 0])
        ax.set_yticklabels([lbl for _, lbl in row_labels], linespacing=1.15)
        ax.tick_params(axis="y", length=0, pad=8)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
        ax.set_xticklabels([pct(v) for v in (0, 0.25, 0.5, 0.75, 1.0)] if k == 2 else [])
        ax.tick_params(axis="x", length=0, pad=4)
        ax.grid(axis="x", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_visible(False)
        right_trans = mtransforms.blended_transform_factory(ax.transAxes, ax.transData)
        for yi, (key, _) in zip([3, 2, 1, 0], row_labels):
            r = counts[pkey][key]
            ax.barh(yi, 1.0, height=bar_h, color=TRACK, linewidth=0, zorder=1)
            if r is None:
                ax.text(0.5, yi, "not asked", ha="center", va="center", fontsize=10, color=MUTED,
                        style="italic", zorder=4)
                continue
            p, inc, n, _ = r
            if p:
                ax.barh(yi, p / n, height=bar_h, color=DERIVED, linewidth=0, zorder=2)
            if inc:
                ax.barh(yi, inc / n, left=p / n, height=bar_h, facecolor="none", edgecolor=DERIVED,
                        linewidth=1.1, zorder=3)
            label = f"{p}/{n}"
            if inc:
                label += f"\n+{inc} inconclusive"
            ax.text(1.03, yi, label, transform=right_trans, ha="left", va="center", fontsize=10.5,
                    linespacing=1.1, color=INK)
    return save(fig, "main_result", out)


# ---- F2 bomber_envelope -------------------------------------------------------------------------------------------
def fig_f2(out):
    v3 = jload("v3/results/scores_v3b.json")["results"]
    arm_name = {"gem": "Gemini", "gpt": "GPT", "opus": "Opus", "derived": "derived"}
    groups = [("withheld", "Guessed: length and joints only (W)"),
              ("plain", "Plus measured geometry (plain)"),
              ("informed", "Plus requirements and load case (informed)"),
              ("rule", "Derived by rule")]
    arm_order = {"gem": 0, "gpt": 1, "opus": 2, "derived": 3}
    size_order = {"full": 0, "tabletop": 1}
    rows = []  # (group, label, filled, hollow, verdict)
    for var, gtitle in groups:
        items = []
        for lab, rec in v3.items():
            pred, machine, size, v, seed = parse_label(lab)
            if machine != "heavy_bomber" or v != var:
                continue
            a = rec["dt"]
            stroke_ratio = a["v2_F0_contact"]["bump_over_stroke"][1]
            filled = stroke_ratio
            hollow = a["v2_F2_drop"]["max_q_over_bump"][1] * stroke_ratio
            items.append((arm_order[pred], size_order[size], seed, lab, filled, hollow, rec["tests"]["verdict"]))
        items.sort()
        rows.append(("group", gtitle, len(items)))
        for _, _, _, lab, filled, hollow, verdict in items:
            pred, _, size, _, seed = parse_label(lab)
            name = f"{arm_name[pred]} · {size}" + ("" if pred == "derived" else f" · {seed}")
            rows.append(("row", name, filled, hollow, verdict, var))

    W_rows = [r for r in rows if r[0] == "row" and r[5] == "withheld"]
    check(len(W_rows) == 14, f"F2: expected 14 W answers, got {len(W_rows)}")
    check(max(r[3] for r in W_rows) <= 0.56, f"F2: a W hollow dot exceeds 0.56 ({max(r[3] for r in W_rows):.3f})")
    check(sum(1 for r in W_rows if r[2] > 1.02) == 13, "F2: expected 13 W filled dots above 1.02")
    n_rows = sum(1 for r in rows if r[0] == "row")
    check(n_rows == 44, f"F2: expected 44 answer rows, got {n_rows}")
    # the larger main-gear reading (0.016) over the smaller one (0.006), from the stroke sensitivity file
    sens = jload("v3/results/v3b_stroke_sensitivity.json")
    larger_ratio = sens["strokes_larger"]["main"] / sens["strokes_used"]["main"]
    check(abs(larger_ratio - 2.667) < 0.005, f"F2: larger main reading ratio {larger_ratio:.3f}")

    # ---- layout ----
    row_h = 0.145
    group_h = 0.30
    plot_h = sum(row_h if r[0] == "row" else group_h for r in rows)
    top_pad, bottom_pad = 1.6, 0.85
    H = top_pad + plot_h + bottom_pad
    fig = new_figure(W_IN, H)
    header(fig, W_IN, H, "Guessed travel overshoots the strut; the landing never needs the extra travel",
           "Blind test, bomber, main gear. One row per answer. Filled dot: declared travel ÷ measured stroke. "
           "Hollow dot: peak compression in the drop ÷ measured stroke. Stroke: the smaller of two readings, used.",
           "Source: study/v3/results/scores_v3b.json (dt record: v2_F0_contact.bump_over_stroke[1]; "
           "v2_F2_drop.max_q_over_bump[1]); study/v3/results/v3b_stroke_sensitivity.json (larger reading). "
           "Test: v3b (condition W, plain, informed, derived; bomber only).")
    y_top = H - top_pad
    ax_bottom = bottom_pad
    ax = ax_inches(fig, W_IN, H, 2.05, ax_bottom, 5.55, plot_h)
    ax.set_xlim(0, 3.0)
    ax.set_ylim(0, plot_h)
    ax.invert_yaxis()
    ax.set_xticks([0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
    ax.set_xlabel("multiple of the measured main-gear stroke", fontsize=10, color=INK, labelpad=6)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ypos = 0.0
    ticks, ticklabels = [], []
    for r in rows:
        if r[0] == "group":
            ax.text(0.0, ypos + group_h * 0.45, f"{r[1]}  ({r[2]})", ha="left", va="center", fontsize=9.5,
                    fontweight="bold", color=INK, clip_on=False, zorder=6,
                    bbox=dict(facecolor=WHITE, edgecolor="none", pad=1.2))
            ypos += group_h
            continue
        _, name, filled, hollow, verdict, var = r
        yc = ypos + row_h / 2
        ticks.append(yc)
        ticklabels.append(name)
        ax.plot([hollow, filled], [yc, yc], color=GRID, linewidth=1.0, zorder=1)
        ax.scatter([filled], [yc], s=16, color=GUESSED, zorder=3, edgecolors="none")
        ax.scatter([hollow], [yc], s=16, facecolors=WHITE, edgecolors=DERIVED, linewidths=0.9, zorder=3)
        ypos += row_h
    ax.set_yticks(ticks)
    ax.set_yticklabels(ticklabels, fontsize=8.5)
    ax.axvline(1.0, color=INK, linewidth=0.9, zorder=2)
    ax.axvline(larger_ratio, color=MUTED, linewidth=0.9, linestyle=(0, (4, 2)), zorder=2)
    ax.text(1.0, -0.22, "measured stroke (smaller reading, used)", ha="center", va="bottom", fontsize=8.5,
            color=INK, clip_on=False)
    ax.text(larger_ratio, -0.22, f"larger reading ({larger_ratio:.2f}×)", ha="center", va="bottom",
            fontsize=8.5, color=MUTED, clip_on=False)
    handles = [Line2D([], [], marker="o", linestyle="none", markersize=5, color=GUESSED,
                      label="declared travel ÷ measured stroke"),
               Line2D([], [], marker="o", linestyle="none", markersize=5, markerfacecolor=WHITE,
                      markeredgecolor=DERIVED, label="peak compression in the drop ÷ measured stroke")]
    ax.legend(handles=handles, loc="upper right", bbox_to_anchor=(1.0, 0.6), frameon=False, fontsize=9,
              handletextpad=0.3, ncol=1)
    return save(fig, "bomber_envelope", out)


# ---- F3 lift_artefact ---------------------------------------------------------------------------------------------
def fig_f3(out, v3b_path):
    if not os.path.exists(v3b_path):
        raise FileNotFoundError("F3 skipped: v3b trajectory not present yet (builder C): " + v3b_path)
    z2 = np.load(study_path("clips/stealth_fighter/traj_gpt__stealth_fighter__full__withheld__s2.npz"),
                 allow_pickle=True)
    z3 = np.load(v3b_path, allow_pickle=True)
    course2 = json.loads(str(z2["course"]))
    course3 = json.loads(str(z3["course"]))
    tau, L = course2["tau"], course2["L"]
    check(abs(tau - math.sqrt(L / 9.81)) < 1e-3, f"F3: tau {tau} is not sqrt(L/g) = {math.sqrt(L / 9.81)}")
    check(abs(course3["tau"] - tau) < 1e-9 and course3["L"] == L, "F3: v2 and v3b courses differ")
    res2 = json.loads(str(z2["result"]))
    res3 = json.loads(str(z3["result"]))
    check(res2["v2_F2_drop"]["pass"] is False, "F3: the v2 run should fail the v2 drop test (stop strike)")
    check(res3["v2_F2_drop"]["pass"] is True and res3["functional_v2"] is True, "F3: the v3b run should pass")
    check(np.allclose(z2["bump"], z3["bump"]), "F3: bump stops differ between runs")
    reg = jload("v3/results/regress_fighter_b.json")["answers"]["gpt__stealth_fighter__full__withheld__s2"]
    check(reg["v2_functional"] is False and reg["v3_tests"]["verdict"] == "pass",
          f"F3: regression record for this answer: {reg}")

    # each run keeps its own time base (v2 305 frames, v3b 211 frames)
    t2 = z2["times"] / tau
    t3 = z3["times"] / tau
    bump = z2["bump"]

    def ratios(z):
        q = z["q"]
        nose = q[:, 0] / bump[0]
        main = np.maximum(q[:, 1] / bump[1], q[:, 2] / bump[2])   # the larger of the two main struts
        return nose, main

    nose2, main2 = ratios(z2)
    nose3, main3 = ratios(z3)
    lift2 = z2["lift"]
    lift3 = z3["lift"]
    # a strike is q > bump - 0.02 (bump + droop), as in study/sim.py; here as a fraction of bump
    stop = 1 - 0.02 * (bump + z2["droop"]) / bump
    check(abs(stop[1] - stop[2]) < 1e-9, f"F3: the two main struts have different stops {stop}")
    lowest = min(v.min() for v in (nose2, main2, nose3, main3))
    check(lowest > -0.6, f"F3: a trace leaves the axis at {lowest:.3f}")
    xmin = -0.4
    xmax = float(min(t2.max(), t3.max(), 6.0))
    check(xmax >= 4.0, f"F3: x range ends at {xmax:.2f} tau")

    H = 8.9
    fig = new_figure(W_IN, H)
    header(fig, W_IN, H, "Same answer, two drop tests: the float-and-drop phase made the failure",
           f"Fighter, full size (L = {L:.0f} m), GPT answer, condition W, sample s2. Strut position ÷ bump stop; "
           f"time in τ = √(L/g) = {tau:.2f} s. Lift as a fraction of weight under each schedule.",
           "Source: study/clips/stealth_fighter/traj_gpt__stealth_fighter__full__withheld__s2.npz (v2 lift schedule), "
           "study/clips/stealth_fighter/traj_gpt__stealth_fighter__full__withheld__s2_v3b.npz (v3b). "
           "Test: v2 (lift = weight to 1.5 τ, then ramped off) against v3b (lift ends when the airframe stops "
           "descending).")
    x0, w = 1.05, 6.0
    specs = [("v2 lift schedule", t2, nose2, main2, 2.25), ("v3b lift schedule", t3, nose3, main3, 2.25)]
    y = H - 1.45
    for name, t, nose, main, hh in specs:
        ax = ax_inches(fig, W_IN, H, x0, y - hh, w, hh)
        ax.plot(t, nose, color=INK, linewidth=1.2)
        ax.plot(t, main, color=DERIVED, linewidth=1.2)
        ax.axhline(stop[0], color=INK, linewidth=0.8, linestyle=(0, (3, 2)))      # nose 0.969, main 0.970
        ax.axhline(stop[1], color=DERIVED, linewidth=0.8, linestyle=(3, (3, 2)))
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(-0.85, 1.95)
        ax.set_yticks([-0.5, 0, 0.5, 1.0, 1.5])
        ax.set_xticklabels([])
        ax.grid(axis="both", color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.text(0.01, 0.95, name, transform=ax.transAxes, ha="left", va="top", fontsize=10,
                fontweight="bold", color=INK)
        if name.startswith("v2"):          # label the flat stretch in flight: the traces cross further right
            ax.text(1.5, -0.44, "main (larger of two)", ha="center", va="bottom", fontsize=9, color=DERIVED)
            ax.text(1.5, -0.62, "nose", ha="center", va="top", fontsize=9, color=INK)
        else:
            xe = xmax - 0.05
            ax.text(xe, nose[np.argmin(np.abs(t - xe))] + 0.12, "nose", ha="right", va="bottom", fontsize=9,
                    color=INK)
            ax.text(xe, main[np.argmin(np.abs(t - xe))] - 0.14, "main (larger of two)", ha="right", va="top",
                    fontsize=9, color=DERIVED)
        ax.text(xmin + 0.05, stop[1] + 0.03, "stop strike", ha="left", va="bottom", fontsize=8.5, color=MUTED)
        ax.set_ylabel("strut ÷ bump stop", fontsize=9.5)
        y = y - hh - 0.32
    ax_l = ax_inches(fig, W_IN, H, x0, y - 1.25, w, 1.25)
    ax_l.plot(t2, lift2, color=GUESSED, linewidth=1.3)
    ax_l.plot(t3, lift3, color=DERIVED, linewidth=1.3, linestyle=(0, (4, 2)))
    ax_l.set_xlim(xmin, xmax)
    ax_l.set_ylim(-0.05, 1.12)
    ax_l.set_yticks([0, 0.5, 1.0])
    ax_l.grid(axis="both", color=GRID, linewidth=0.6)
    ax_l.set_axisbelow(True)
    ax_l.set_xlabel("time (τ)", fontsize=10)
    ax_l.set_ylabel("lift ÷ weight", fontsize=9.5)
    ax_l.text(xmax - 0.05, 0.52, "v2 schedule", ha="right", va="bottom", fontsize=9, color=GUESSED)
    ax_l.text(xmax - 0.05, 0.12, "v3b schedule", ha="right", va="bottom", fontsize=9, color=DERIVED)
    return save(fig, "lift_artefact", out)


# ---- F4 dog_contact -----------------------------------------------------------------------------------------------
def fig_f4(out):
    z = np.load(study_path("results/dog_contact.npz"))
    limits = jload("results/dog_limits.json")
    v2 = jload("results/scores_v2_rover_truck_stealth_fighter_robot_dog.json")
    hips, knees = z["hips"], z["knees"]
    legs = ["FL", "FR", "RL", "RR"]
    names = {"FL": "front left", "FR": "front right", "RL": "rear left", "RR": "rear right"}
    lim = limits["derived_limits"]
    derived_hip, derived_knee = lim["hip_range_deg"], lim["knee_range_deg"]
    check(derived_hip == [-48.0, 37.0] and derived_knee == [-10.0, 77.0],
          f"F4: derived box {derived_hip} {derived_knee}")
    d_full = jload("results/derived_all_v2.json")["robot_dog__full"]
    check([d_full["hip_range_deg"][0], d_full["hip_range_deg"][1]] == derived_hip and
          [d_full["knee_range_deg"][0], d_full["knee_range_deg"][1]] == derived_knee,
          "F4: dog_limits box differs from derived_all_v2 robot_dog__full")
    guessed_rec = v2["params"]["gem__robot_dog__full__withheld__s2"]
    g_hip, g_knee = guessed_rec["hip_range_deg"], guessed_rec["knee_range_deg"]
    check(g_hip == [-100.0, 70.0] and g_knee == [-35.0, 105.0], f"F4: guessed box {g_hip} {g_knee}")
    for leg in legs:
        grid = z[leg + "_grid"]
        blocked = int((~grid).sum())
        check(blocked == limits[leg]["blocked_cells"], f"F4 {leg}: blocked {blocked} vs {limits[leg]['blocked_cells']}")

    H = 9.8
    fig = new_figure(W_IN, H)
    header(fig, W_IN, H, "Joint limits: where the parts touch",
           "Hip × knee grid per leg on the hero mesh (1° steps, the D-6 filled solids). Blocked = penetration deeper "
           "than the threshold (0.003 L, the 0.002 L rule plus one voxel) at the 0.050 knee ring. Free cells in grey, "
           "blocked cells dark.",
           "Source: study/results/dog_contact.npz (D-6 grid, same bytes as dog_contact_D6.npz), "
           "study/results/dog_limits.json (derived box), study/results/scores_v2_rover_truck_stealth_fighter_robot_dog.json "
           "(guessed box: Gemini s2, full size, condition W). Test: D1 contact, v2 dog tests.")
    free_rgb, block_rgb = rgb(FREE), rgb(BLOCK)
    panel_w, panel_h = 3.1, 2.95
    gx = [0.95, 4.35]
    gy_top = H - 1.55
    for k, leg in enumerate(legs):
        col, row = k % 2, k // 2
        x0 = gx[col]
        y0 = gy_top - (row + 1) * panel_h - row * 0.5
        ax = ax_inches(fig, W_IN, H, x0, y0, panel_w, panel_h)
        grid = z[leg + "_grid"]
        img = np.where(grid.T[..., None], free_rgb, block_rgb)
        ax.imshow(img, origin="lower", interpolation="nearest", aspect="auto",
                  extent=[hips[0] - 0.5, hips[-1] + 0.5, knees[0] - 0.5, knees[-1] + 0.5])
        ax.add_patch(Rectangle((derived_hip[0], derived_knee[0]), derived_hip[1] - derived_hip[0],
                               derived_knee[1] - derived_knee[0], fill=False, edgecolor=DERIVED,
                               linewidth=2 * 72 / DPI, zorder=4))
        ax.add_patch(Rectangle((g_hip[0], g_knee[0]), g_hip[1] - g_hip[0], g_knee[1] - g_knee[0], fill=False,
                               edgecolor=GUESSED, linewidth=1.2, linestyle=(0, (4, 2)), zorder=5))
        ax.set_xlim(hips[0], hips[-1])
        ax.set_ylim(knees[0], knees[-1])
        ax.set_xticks([-120, -60, 0, 60, 120])
        ax.set_yticks([-60, 0, 60, 120, 180])
        ax.set_title(f"{leg} · {names[leg]}", loc="left", fontsize=11, fontweight="bold", color=INK, pad=6)
        ax.tick_params(length=0)
        if col == 0:
            ax.set_ylabel("knee (deg)", fontsize=10)
        if row == 1:
            ax.set_xlabel("hip (deg)", fontsize=10)
        for sp in ax.spines.values():
            sp.set_visible(False)
    handles = [Rectangle((0, 0), 1, 1, fill=False, edgecolor=DERIVED, linewidth=1.4,
                         label=f"derived box: hip {derived_hip[0]:.0f}…{derived_hip[1]:.0f}°, "
                               f"knee {derived_knee[0]:.0f}…{derived_knee[1]:.0f}°"),
               Rectangle((0, 0), 1, 1, fill=False, edgecolor=GUESSED, linewidth=1.4, linestyle=(0, (4, 2)),
                         label=f"guessed, Gemini s2 full: hip {g_hip[0]:.0f}…{g_hip[1]:.0f}°, "
                               f"knee {g_knee[0]:.0f}…{g_knee[1]:.0f}°"),
               Rectangle((0, 0), 1, 1, facecolor=block_rgb, edgecolor="none", label="blocked"),
               Rectangle((0, 0), 1, 1, facecolor=free_rgb, edgecolor=MUTED, linewidth=0.4, label="free")]
    fig.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.25 / W_IN, 0.62 / H), frameon=False,
               fontsize=9, ncol=2, handlelength=2.2, columnspacing=1.6)
    return save(fig, "dog_contact", out)


# ---- F5 timeline ------------------------------------------------------------------------------------------------
def mtime(rel):
    return int(os.stat(study_path(rel)).st_mtime)


def fmt_est(epoch):
    return dt.datetime.fromtimestamp(epoch).strftime("%H:%M:%S")


def fig_f5(out):
    freezes = [("v1 hash", "FROZEN.sha256"), ("v2 hash", "FROZEN_v2.sha256"),
               ("v3 hash", "FROZEN_v3.sha256"), ("v3b hash", "FROZEN_v3b.sha256")]
    freeze_t = {name: mtime(f) for name, f in freezes}
    # the v2 list hashes the amendment; the first W answer must come 81 s before it
    raw1 = sorted((mtime("predict/raw/" + f), f) for f in os.listdir(study_path("predict/raw"))
                  if f.endswith(".txt"))
    raw_w = [t for t, f in raw1 if "withheld" in f]
    raw_v1 = [t for t, f in raw1 if "withheld" not in f]
    raw_v3b = sorted(mtime("v3/raw/" + f) for f in os.listdir(study_path("v3/raw")) if f.endswith(".txt"))
    check(len(raw_v1) == 84 and len(raw_w) == 42 and len(raw_v3b) == 42,
          f"F5: answer counts {len(raw_v1)}, {len(raw_w)}, {len(raw_v3b)}")
    check(freeze_t["v2 hash"] - min(raw_w) == 81, f"F5: first W answer {freeze_t['v2 hash'] - min(raw_w)} s before v2 hash")
    check(fmt_est(min(raw_w)) == "07:14:42", f"F5: first W answer at {fmt_est(min(raw_w))}")
    check(fmt_est(freeze_t["v2 hash"]) == "07:16:03", "F5: v2 hash time")
    check(fmt_est(freeze_t["v1 hash"]) == "06:51:04" and fmt_est(freeze_t["v3 hash"]) == "13:44:28"
          and fmt_est(freeze_t["v3b hash"]) == "15:06:30", "F5: freeze times")

    # events table
    events = []
    for name, f in freezes:
        events.append(("freeze", name, fmt_est(freeze_t[name]), freeze_t[name], f"study/{f}"))
    events.append(("text marker", "v3 halted, before any prediction", "14:45", None,
                   "study/v3/DEVIATIONS_v3.md V3-F1 (text, not a file time)"))
    for t in raw_v1:
        events.append(("answer v1", "", fmt_est(t), t, "study/predict/raw"))
    for t in raw_w:
        events.append(("answer v2 W", "", fmt_est(t), t, "study/predict/raw (withheld)"))
    for t in raw_v3b:
        events.append(("answer v3b", "", fmt_est(t), t, "study/v3/raw"))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "timeline.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["kind", "label", "time_est", "epoch_s", "source"])
        for e in events:
            wr.writerow([e[0], e[1], e[2], "" if e[3] is None else e[3], e[4]])

    def tod(epoch):
        d = dt.datetime.fromtimestamp(epoch)
        return mdates.date2num(d)

    H = 4.9
    fig = new_figure(W_IN, H)
    header(fig, W_IN, H, "Rules frozen before answers arrived — with one exception noted",
           "Pre-registration timeline, 18 Dec 2026, EST. Freeze times are the modification times of each FROZEN list; "
           "answer times are the modification times of each raw answer file.",
           "Source: study/FROZEN.sha256, study/FROZEN_v2.sha256, study/FROZEN_v3.sha256, study/FROZEN_v3b.sha256; "
           "study/predict/raw/*.txt (v1, and withheld = v2 W); study/v3/raw/*.txt (v3b); "
           "v3 halt from study/v3/DEVIATIONS_v3.md (V3-F1).")
    ax = ax_inches(fig, W_IN, H, 1.55, 0.85, 6.1, 2.95)
    day = dt.datetime(2026, 12, 18)
    ax.set_xlim(mdates.date2num(day.replace(hour=6, minute=30)), mdates.date2num(day.replace(hour=16, minute=0)))
    ax.set_ylim(-0.75, 4.25)
    ax.set_yticks([2, 1, 0])
    ax.set_yticklabels([f"v1 answers ({len(raw_v1)})", f"v2 W answers ({len(raw_w)})",
                        f"v3b answers ({len(raw_v3b)})"], fontsize=9.5)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_locator(mdates.HourLocator(byhour=range(7, 17, 1)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.tick_params(axis="x", labelsize=9)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False)
    rows = [(2, raw_v1, DERIVED), (1, raw_w, GUESSED), (0, raw_v3b, DERIVED)]
    for yrow, times, col in rows:
        ax.scatter([tod(t) for t in times], [yrow] * len(times), s=9, color=col, alpha=0.55, linewidths=0,
                   zorder=3)
    # freeze ticks and labels (two levels to keep them apart)
    levels = {"v1 hash": 3.85, "v2 hash": 3.35, "v3 hash": 3.85, "v3b hash": 3.35}
    align = {"v1 hash": "left", "v2 hash": "left", "v3 hash": "left", "v3b hash": "right"}
    for name, _ in freezes:
        x = tod(freeze_t[name])
        ax.axvline(x, color=INK, linewidth=0.8, linestyle=(0, (2, 2)), zorder=2)
        pad = 0.005 if align[name] == "left" else -0.005
        ax.text(x + pad, levels[name], f"{name} {fmt_est(freeze_t[name])}", ha=align[name], va="center",
                fontsize=8.5, color=INK, zorder=6, bbox=dict(facecolor=WHITE, edgecolor="none", pad=1.0))
    halt = tod(dt.datetime(2026, 12, 18, 14, 45).timestamp())
    ax.axvline(halt, color=MUTED, linewidth=0.8, linestyle=(0, (1, 2)), zorder=2)
    ax.text(halt - 0.005, -0.55, "v3 halted 14:45, before any prediction", ha="right", va="center", fontsize=8.5,
            color=MUTED, zorder=6, bbox=dict(facecolor=WHITE, edgecolor="none", pad=1.0))
    first_w = min(raw_w)
    ax.annotate("first W answer 07:14:42,\n81 s before the v2 hash",
                xy=(tod(first_w), 1), xytext=(mdates.date2num(day.replace(hour=7, minute=26)), 2.45),
                fontsize=8.5, color=GUESSED, ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=GUESSED, linewidth=0.8, shrinkA=0, shrinkB=3),
                zorder=5)
    fig.canvas.draw()
    return save(fig, "timeline", out)


# ---- contact sheet ------------------------------------------------------------------------------------------------
def contact_sheet(files, sheet_path, width=1800):
    from PIL import Image, ImageDraw, ImageFont
    cols = 2
    pad = 24
    cell_w = (width - pad * (cols + 1)) // cols
    thumbs = []
    for f in files:
        im = Image.open(f).convert("RGB")
        s = cell_w / im.width
        thumbs.append((os.path.basename(f), im.resize((cell_w, int(im.height * s)), Image.LANCZOS)))
    rows = []
    for i in range(0, len(thumbs), cols):
        rows.append(thumbs[i:i + cols])
    label_h = 30
    total_h = pad
    for r in rows:
        total_h += max(im.height for _, im in r) + label_h + pad
    sheet = Image.new("RGB", (width, total_h), (255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 20)
    except OSError:
        font = ImageFont.load_default()
    y = pad
    for r in rows:
        for c, (name, im) in enumerate(r):
            x = pad + c * (cell_w + pad)
            draw.text((x, y), name, fill=(102, 102, 102), font=font)
            sheet.paste(im, (x, y + label_h))
        y += max(im.height for _, im in r) + label_h + pad
    os.makedirs(os.path.dirname(sheet_path), exist_ok=True)
    sheet.save(sheet_path, quality=90)
    return sheet_path


# ---- main ------------------------------------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--sheet", default=None, help="write the contact sheet (JPEG) to this path")
    ap.add_argument("--only", default="F1,F2,F3,F4,F5")
    ap.add_argument("--v3b-npz", default=None,
                    help="v3b fighter trajectory (default: study/clips/stealth_fighter/..._s2_v3b.npz)")
    args = ap.parse_args(argv)
    v3b_npz = args.v3b_npz or study_path(
        "clips/stealth_fighter/traj_gpt__stealth_fighter__full__withheld__s2_v3b.npz")
    wanted = [s.strip() for s in args.only.split(",") if s.strip()]
    jobs = {
        "F1": lambda: fig_f1(args.out),
        "F2": lambda: fig_f2(args.out),
        "F4": lambda: fig_f4(args.out),
        "F5": lambda: fig_f5(args.out),
        "F3": lambda: fig_f3(args.out, v3b_npz),   # last: needs builder C's file
    }
    failures, made = [], []
    for key in ["F1", "F2", "F4", "F5", "F3"]:
        if key not in wanted:
            continue
        try:
            made.append(jobs[key]())
            print(f"{key}: ok -> {made[-1]}")
        except CheckFailed as e:
            failures.append(f"{key}: ASSERT {e}")
            print(f"{key}: ASSERT FAILED: {e}", file=sys.stderr)
        except FileNotFoundError as e:
            failures.append(f"{key}: {e}")
            print(f"{key}: not made: {e}", file=sys.stderr)
    if args.sheet and made:
        pngs = [os.path.join(args.out, n) for n in sorted(os.listdir(args.out)) if n.endswith(".png")]
        contact_sheet(pngs, args.sheet)
        print("sheet ->", args.sheet)
    if failures:
        for f in failures:
            print("FAILED", f, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
