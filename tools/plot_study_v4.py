"""Render the W1-W9 multi-family follow-up overview directly from the shipped CSVs."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import joint_results as jr
import paired
import study_v4_recount as sv4

ROOT = TOOLS_DIR.parent
OUT = ROOT / "docs/figures/study_v4_overview.png"


def main():
    heli = sv4.summarize_helicopter(sv4.read_csv(sv4.HELI_CSV))
    jrows = jr.read_table()
    _, w4_cnt, _ = jr.summarize(jrows, "W4")
    n5, w5_cnt, _ = jr.summarize(jrows, "W5")
    n6, w6_cnt, _ = jr.summarize(jrows, "W6")
    brows = paired.read_table()
    paired.validate(brows)
    n_shove, f_shove, _ = paired.summary(brows, "W7", 9, 12)
    n_stat, f_stat, _ = paired.summary(brows, "W7", 2, 8)

    ink = "#142E43"
    muted = "#445A6C"
    teal = "#006D5D"
    blue = "#166A9E"
    slate = "#525C68"
    amber = "#D96B27"
    crimson = "#A93226"
    track = "#E5EBEF"
    grid_c = "#D7E0E6"

    fig = plt.figure(figsize=(14.0, 6.0), facecolor="white")
    fig.suptitle(
        "Follow-up campaign (W1–W9): explicit measurements & requirements drive most of the gain",
        x=0.03, y=0.955, ha="left", fontsize=16, weight="bold", color=ink,
    )
    fig.text(
        0.03, 0.895,
        "Computed directly from docs/helicopter_blind.csv, docs/joint_results.csv and docs/bipeds.csv "
        "(each panel uses its own protocol & denominator).",
        fontsize=10.2, color=muted,
    )

    gs = fig.add_gridspec(1, 3, left=0.095, right=0.985, top=0.77, bottom=0.19, wspace=0.52)

    # --- Panel A: W2H Helicopter blind test (44 answers) ---
    ax1 = fig.add_subplot(gs[0, 0])
    conds = ["withheld", "plain", "informed", "derived"]
    c_labels = ["Withheld\n(n=14)", "Plain geom.\n(n=14)", "Informed\n(n=14)", "Derived\n(n=2)"]
    v4_pct = [
        100 * heli["v4_verdict"][c].get("pass", 0) / sum(heli["v4_verdict"][c].values())
        for c in conds
    ]
    v4_txt = [
        f"{heli['v4_verdict'][c].get('pass', 0)}/{sum(heli['v4_verdict'][c].values())}"
        for c in conds
    ]
    v3_inc = [heli["v3_verdict"][c].get("inconclusive", 0) for c in conds]
    y = np.arange(len(conds))
    ax1.barh(y, [100] * 4, height=0.52, color=track, zorder=1)
    bar_colors = [slate, blue, "#2B8CBE", teal]
    ax1.barh(y, v4_pct, height=0.52, color=bar_colors, zorder=2)
    for yi, pct, txt, inc in zip(y, v4_pct, v4_txt, v3_inc):
        if pct >= 85:
            ax1.text(pct - 3.5, yi, txt, va="center", ha="right", color="white", weight="bold", fontsize=10.5, zorder=3)
        else:
            ax1.text(max(pct + 3.5, 4), yi, txt, va="center", ha="left", color=ink, weight="bold", fontsize=10.2, zorder=3)
        if inc:
            ax1.text(103, yi, f"v3: {inc} inc.", va="center", ha="left", color=amber, fontsize=8.5, weight="bold")
    ax1.set_yticks(y, c_labels, fontsize=9.3, color=ink)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 142)
    ax1.set_xticks([0, 50, 100])
    ax1.set_xticklabels(["0%", "50%", "100%"], fontsize=9, color=muted)
    ax1.set_xlabel("Pass share (v4 band rule)", fontsize=9.2, color=muted)
    ax1.set_title("A. W2H Helicopter blind test\n(v4 band rule; 0 inconclusive)", loc="left", fontsize=11.3, weight="bold", color=ink, pad=10)
    ax1.grid(axis="x", color=grid_c, linestyle="--", linewidth=0.7, zorder=0)
    for s in ("top", "right"):
        ax1.spines[s].set_visible(False)
    ax1.spines["left"].set_color(grid_c)
    ax1.spines["bottom"].set_color(grid_c)

    # --- Panel B: W4-W6 Rigged humanoids info ablation (GPT text) ---
    ax2 = fig.add_subplot(gs[0, 1])
    w56_n = n5 + n6
    stages = [
        ("Withheld W\n(W4, n=64)", w4_cnt["gpt_W"] / 64 * 100, f"{w4_cnt['gpt_W']}/64", slate),
        ("Nominal brief A\n(W5+W6, n=118)", (w5_cnt["gpt_A"] + w6_cnt["gpt_A"]) / w56_n * 100,
         f"{w5_cnt['gpt_A'] + w6_cnt['gpt_A']}/{w56_n}", "#4E79A7"),
        ("+ Test rules R\n(W5+W6, n=118)", (w5_cnt["gpt_R"] + w6_cnt["gpt_R"]) / w56_n * 100,
         f"{w5_cnt['gpt_R'] + w6_cnt['gpt_R']}/{w56_n}", blue),
        ("+ Meas. geom E\n(W5+W6, n=118)", (w5_cnt["gpt_E"] + w6_cnt["gpt_E"]) / w56_n * 100,
         f"{w5_cnt['gpt_E'] + w6_cnt['gpt_E']}/{w56_n}", "#2A9D8F"),
        ("Derived D2\n(W5+W6, n=118)", (w5_cnt["D2"] + w6_cnt["D2"]) / w56_n * 100,
         f"{w5_cnt['D2'] + w6_cnt['D2']}/{w56_n}", teal),
    ]
    y2 = np.arange(len(stages))
    ax2.barh(y2, [100] * len(stages), height=0.54, color=track, zorder=1)
    ax2.barh(y2, [s[1] for s in stages], height=0.54, color=[s[3] for s in stages], zorder=2)
    for yi, (_, pct, txt, _) in enumerate(stages):
        if pct >= 82:
            ax2.text(pct - 3.5, yi, txt, va="center", ha="right", color="white", weight="bold", fontsize=9.8, zorder=3)
        else:
            ax2.text(pct + 3.5, yi, txt, va="center", ha="left", color=ink, weight="bold", fontsize=9.8, zorder=3)
    ax2.set_yticks(y2, [s[0] for s in stages], fontsize=9, color=ink)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 114)
    ax2.set_xticks([0, 50, 100])
    ax2.set_xticklabels(["0%", "50%", "100%"], fontsize=9, color=muted)
    ax2.set_xlabel("Pass share (eligible C2–C8)", fontsize=9.2, color=muted)
    ax2.set_title("B. W4–W6 Rigged bipeds (GPT)\n(9 designs; D1 static = 0%)", loc="left", fontsize=11.3, weight="bold", color=ink, pad=10)
    ax2.grid(axis="x", color=grid_c, linestyle="--", linewidth=0.7, zorder=0)
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)
    ax2.spines["left"].set_color(grid_c)
    ax2.spines["bottom"].set_color(grid_c)

    # --- Panel C: W7 Two-sided shove & static misses (9 rigged humans, 196 feasible cases) ---
    ax3 = fig.add_subplot(gs[0, 2])
    arms_w7 = ["D2", "E", "D3", "K10"]
    arm_labels = [
        "D2\n(stance+crouch)",
        "GPT E\n(equal info)",
        "D3\n(shove-tuned)",
        "K10\n(fixed high gain)",
    ]
    shove_miss = [f_shove[a] for a in arms_w7]
    stat_miss = [f_stat[a] for a in arms_w7]
    y3 = np.arange(len(arms_w7))
    ax3.barh(y3, shove_miss, height=0.50, color=crimson, label=f"Shove misses (of {n_shove})", zorder=2)
    ax3.barh(y3, stat_miss, left=shove_miss, height=0.50, color=amber, label=f"Static misses (of {n_stat})", zorder=2)
    for yi, sm, st in zip(y3, shove_miss, stat_miss):
        tot = sm + st
        ax3.text(tot + 0.55, yi, f"{tot} ({sm}+{st})", va="center", ha="left", color=ink, weight="bold", fontsize=9.6)
    ax3.set_yticks(y3, arm_labels, fontsize=9.2, color=ink)
    ax3.invert_yaxis()
    ax3.set_xlim(0, 28)
    ax3.set_xticks([0, 5, 10, 15, 20, 25])
    ax3.set_xlabel("Failing cells (lower is better)", fontsize=9.2, color=muted)
    ax3.set_title("C. W7 Shoves vs static tasks\n(9 designs, 196 cells; p = 0.25)", loc="left", fontsize=11.3, weight="bold", color=ink, pad=10)
    ax3.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=grid_c, fontsize=8.3)
    ax3.grid(axis="x", color=grid_c, linestyle="--", linewidth=0.7, zorder=0)
    for s in ("top", "right"):
        ax3.spines[s].set_visible(False)
    ax3.spines["left"].set_color(grid_c)
    ax3.spines["bottom"].set_color(grid_c)

    fig.text(
        0.03, 0.055,
        "Notes: W2H uses Gemini, GPT & Opus (42 predictions + 2 derived); the old v3 half-step rule flagged 29/44 inconclusive. "
        "In W5/W6, replacing masses and ranges with shared values shrinks E − A",
        fontsize=8.7, color=muted,
    )
    fig.text(
        0.03, 0.022,
        "from +39.0 / +30.2 pp to +2.6 / +2.4 pp. In W7, D3 − E on shoves is +6.94 pp (2 wins, 7 ties; +1.56 pp without deckhand); "
        "in W9 (ZU14c), all four arms passed 22/22 feasible cells.",
        fontsize=8.7, color=muted,
    )

    fig.savefig(OUT, dpi=160)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
