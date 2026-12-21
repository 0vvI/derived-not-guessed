"""Draw the closest sampled foot poses from MuJoCo, in side view (facing right)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import mujoco
import numpy as np

from foot_clearance import CANDIDATE, STEP_DEG, STUDY, analyse, parameters

INK, MUTED = "#172D42", "#465F75"
FRONT, REAR = "#1674BD", "#EA8532"
REAR_TEXT = "#A9500E"


def _fmt_deg(v):
    return f"−{abs(v):g}°" if v < 0 else f"+{v:g}°"


def draw(ax, title, subtitle, p):
    result, pose, xml = analyse("full", p)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    data.qpos[:] = pose
    mujoco.mj_forward(model, data)
    # Mirror x = -y so the dog faces right (Front on right, Rear on left), matching dog-clearance.mp4.
    ax.set(xlim=(-.405, .29), ylim=(-.02, .56), aspect="equal")
    ax.axis("off")

    def pt(v):
        return np.array([-float(v[1]), float(v[2])])

    hips = [pt(data.body(leg + "_thigh").xpos) for leg in result.legs]
    ax.plot(*zip(*hips), lw=7, c="#D8E2EA", solid_capstyle="round")
    feet = []
    radii = []
    for i, (leg, color, txt_color) in enumerate(zip(result.legs, (FRONT, REAR), (FRONT, REAR_TEXT))):
        knee = pt(data.body(leg + "_shin").xpos)
        foot = pt(data.geom(leg + "_foot").xpos)
        radius = float(model.geom(leg + "_foot").size[0])
        feet.append(foot)
        radii.append(radius)
        ax.plot(*zip(hips[i], knee, foot), lw=4, c=color, solid_capstyle="round")
        ax.plot(*zip(hips[i], knee), "o", c="white", mec=color, mew=2.2, ms=9, zorder=3)
        ax.add_patch(Circle(foot, radius, fc=color, alpha=.20, zorder=4))
        ax.add_patch(Circle(foot, radius, fc="none", ec=color, lw=2.3, ls="--" if i else "-", zorder=6))
        ax.text(hips[i][0], .535, ("Front", "Rear")[i], color=txt_color, weight="bold", ha="center", fontsize=11.5)

    overlap = result.gap < 0
    if overlap:
        # Highlight physical intersection lens with pale coral fill + diagonal red hatching.
        clip_circle = Circle(feet[0], radii[0], transform=ax.transData)
        lens = Circle(feet[1], radii[1], fc="#E05A47", alpha=.28, ec="#AD3627", lw=0, hatch="////", zorder=5)
        ax.add_patch(lens)
        lens.set_clip_path(clip_circle)
        ax.annotate(
            "2 feet overlap",
            xy=(feet[0][0] + radii[0] * .75, feet[0][1] - radii[0] * .45),
            xytext=(feet[0][0] + .115, feet[0][1] - .065),
            color="#AD3627", fontsize=10, weight="bold", ha="left", va="center",
            arrowprops=dict(arrowstyle="-", color="#AD3627", lw=1.4),
            zorder=7,
        )
    else:
        # Draw a crisp witness leader directly to the open gap between the two foot spheres.
        mid = (feet[0] + feet[1]) / 2.0
        ax.annotate(
            f"{result.gap * 1000:.1f} mm gap",
            xy=(mid[0], mid[1]),
            xytext=(mid[0] - .115, mid[1] - .095),
            color="#006D5D", fontsize=10, weight="bold", ha="right", va="center",
            arrowprops=dict(arrowstyle="->", color="#006D5D", lw=1.5, shrinkA=0, shrinkB=2),
            zorder=7,
        )

    ax.text(.5, 1.16, title, transform=ax.transAxes, color=INK, fontsize=15, weight="bold", ha="center")
    lo, hi = p["hip_range_deg"]
    ax.text(.5, 1.065, f"{subtitle}   {_fmt_deg(lo)} to {_fmt_deg(hi)}", transform=ax.transAxes,
            ha="center", color=MUTED, fontsize=11.5)
    label = "overlap" if overlap else "clearance"
    ax.text(.5, -.07, f"{abs(result.gap)*1000:.1f} mm {label}", transform=ax.transAxes,
            color="#AD3627" if overlap else "#006D5D", fontsize=16, weight="bold", ha="center")


def main():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.65))
    fig.subplots_adjust(left=.04, right=.96, bottom=.18, top=.76, wspace=.12)
    fig.text(.5, .93, "What happens when both legs move?", color=INK, weight="bold", fontsize=21, ha="center")
    p = parameters("full")
    draw(axes[0], "Single-leg limits", "Archived hip range:", p)
    draw(axes[1], "Paired limits", "Candidate hip range:", dict(p, hip_range_deg=CANDIDATE))
    fig.text(.5, .045, f"Closest sampled poses  ·  {STEP_DEG}° grid  ·  0.9 m robot dog  ·  Foot spheres only",
             ha="center", color=MUTED, fontsize=11.5)
    fig.savefig(STUDY.parent / "docs/figures/foot_clearance.png", dpi=160)


if __name__ == "__main__":
    main()
