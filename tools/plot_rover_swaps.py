"""Render the primary rover comparison from the per-answer CSV."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from rover_swaps import ROOT, inputs, read_table, validate


def main():
    rows = read_table()
    validate(rows, inputs())
    colors = ["#525C68", "#3478AE", "#166A9E", "#006D5D"]
    arms = ["original", "measured", "springs", "both"]
    labels = ["Original prediction", "+ Measured travel", "+ Derived springs", "+ Matched damping"]
    ink, muted = "#142E43", "#445A6C"
    fig = plt.figure(figsize=(10.5, 5.25), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.text(.045, .90, "Which suspension choices change the result?",
            color=ink, weight="bold", fontsize=20)
    ax.text(.045, .822, "Same rover geometry and course. Each of the 14 estimates retains its predicted masses.",
            color=muted, fontsize=12)
    names = sorted((k for k in rows if "__withheld__" in k),
                   key=lambda k: (next(i for i, a in enumerate(arms) if rows[k][a] == "pass"), k))
    for i, (arm, label, color) in enumerate(zip(arms, labels, colors)):
        y = .68 - .143*i
        ax.text(.045, y, label, va="center", color=ink, weight="bold" if i == 3 else "normal", fontsize=13)
        counts = [rows[k][arm] == "pass" for k in names]
        for j, ok in enumerate(counts):
            x = .335 + j*.037
            ax.add_patch(Rectangle((x, y-.043), .032, .086, color=color if ok else "#E5EBEF", lw=0))
            if not ok:
                ax.text(x+.016, y, "×", color="#647589", ha="center", va="center", fontsize=12)
        ax.text(.96, y, f"{sum(counts)} / {len(names)}", ha="right", va="center",
                color=color, weight="bold", fontsize=15)
    ax.text(.045, .108, "Each column tracks one answer. A filled block passes all four v2 tests at both timesteps.",
            fontsize=11, color=muted)
    ax.text(.045, .050, "Exploratory replay   /   One design at two sizes   /   Gemini, GPT and Claude",
            fontsize=10, color=muted)
    fig.savefig(ROOT / "docs/figures/rover_swaps.png", dpi=160)


if __name__ == "__main__":
    main()
