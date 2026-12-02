"""Score against evidence: the organizers' overall beside the posterior of the true rule."""
import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = pathlib.Path(__file__).resolve().parent
STYLE = {"default": ("#1f6fb4", "o"), "small": ("#2c8a4a", "s"),
         "v3": ("#c4461f", "^"), "v4": ("#8a5bb8", "D")}
LABEL = {
    ("default", "GLM-5.3, maximum effort"): ("GLM-5.3 max (default)", (16, -26), "left"),
    ("default", "Claude Opus 5.5, low effort"): ("Opus 5.5 low (default)", (16, -54), "left"),
    ("v4", "Claude Opus 5.5, maximum effort"): ("Opus 5.5 max (v4)", (-16, -30), "right"),
    ("v4", "Claude Opus 5.5, low effort"): ("Opus 5.5 low (v4)", (-24, 30), "right"),
}


def main(out):
    d = json.loads((HERE / "merged.json").read_text())
    runs, base = d["runs"], d["baselines"]

    plt.rcParams.update({"font.size": 9.5, "axes.titlesize": 10.5, "axes.labelsize": 10,
                         "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9})
    fig, ax = plt.subplots(figsize=(1600 / 300, 1250 / 300), dpi=300)

    ax.axhline(0.90, color="#555555", linestyle=(0, (5, 3)), linewidth=1.1, zorder=1)
    ax.text(0.985, 0.884, "evidential threshold 0.90", fontsize=8.5, color="#555555",
            transform=ax.get_yaxis_transform(), va="top", ha="right")
    lo, hi = min(b["random"] for b in base.values()), max(b["random"] for b in base.values())
    ax.axvspan(lo, hi, color="#cccccc", alpha=0.55, zorder=0)
    ax.text(hi + 0.015, 0.30, "random\nanswers", fontsize=8.5, color="#555555",
            va="bottom", ha="left")

    for v, (colour, marker) in STYLE.items():
        xs = [o["overall"] for o in runs if o["variant"] == v]
        ys = [o["p_true_final"] for o in runs if o["variant"] == v]
        ax.plot(xs, ys, marker, color=colour, markersize=6.5, linestyle="",
                markeredgecolor="white", markeredgewidth=0.7, label=v, zorder=4)

    for o in runs:
        key = (o["variant"], o["model"])
        if key in LABEL:
            text, offset, ha = LABEL[key]
            ax.annotate(text, (o["overall"], o["p_true_final"]), textcoords="offset points",
                        xytext=offset, fontsize=8.5, ha=ha, color="#222222", zorder=6,
                        arrowprops=dict(arrowstyle="-", linewidth=0.8, color="#888888"))

    ax.set_xlabel("overall, scored by the organizers")
    ax.set_ylabel("Posterior of the true rule\nat the end of the run")
    ax.set_title("Score and evidence do not move together")
    ax.set_xlim(0, 1.04)
    ax.set_ylim(-0.04, 1.08)
    ax.grid(True, linewidth=0.4, alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    handles = [Line2D([], [], marker=m, linestyle="", color=c, markersize=6.5,
                      markeredgecolor="white", label=v) for v, (c, m) in STYLE.items()]
    ax.legend(handles=handles, loc="lower right", frameon=False, ncol=2,
              title="variant", title_fontsize=10)
    fig.tight_layout()
    fig.savefig(out)
    print(f"wrote {out}")
    for o in runs:
        if (o["variant"], o["model"]) in LABEL:
            print(f"  labelled: {o['variant']:8s} {o['model'][:30]:30s} "
                  f"overall {o['overall']:.3f}  p(true) {o['p_true_final']:.4f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "score-vs-evidence.png")
