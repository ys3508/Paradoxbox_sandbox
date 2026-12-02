"""BET of every overnight run, four variants side by side, coloured by harness."""
import json
import pathlib
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

HERE = pathlib.Path(__file__).resolve().parent
VARIANTS = ["default", "small", "v3", "v4"]
BUDGET = {"default": 2000, "small": 1000, "v3": 2000, "v4": 1000}
EFFECT = {"default": "0.50", "small": "0.50", "v3": "0.35", "v4": "0.35"}
COLOUR = {"Claude Code": "#1f6fb4", "Codex": "#c4461f",
          "Antigravity CLI": "#2c8a4a", "OpenCode": "#8a5bb8"}
MISS = 1.14          # where "not reached" markers sit, as a share of the budget


def main(out):
    rep = json.loads((HERE / "replay.json").read_text())
    ref = json.loads((HERE / "reference_bet.json").read_text())

    plt.rcParams.update({"font.size": 8.5, "axes.titlesize": 10, "axes.labelsize": 9,
                         "xtick.labelsize": 8.5, "ytick.labelsize": 8, "legend.fontsize": 8})
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=300)

    rng = np.random.default_rng(7)
    for i, v in enumerate(VARIANTS):
        rows = [o for o in rep if o["variant"] == v]
        budget = BUDGET[v]
        # the budget itself, and the reference design's median
        ax.plot([i - 0.34, i + 0.34], [1, 1], color="#999999", linewidth=1.0, zorder=1)
        if ref[v]["median"]:
            y = ref[v]["median"] / budget
            ax.plot([i - 0.34, i + 0.34], [y, y], color="#333333", linestyle=(0, (5, 3)),
                    linewidth=1.3, zorder=2)
        for o in rows:
            x = i + float(rng.uniform(-0.26, 0.26))
            c = COLOUR.get(o["harness"], "#666666")
            if o["bet"]:
                ax.plot(x, o["bet"] / budget, "o", color=c, markersize=6,
                        markeredgecolor="white", markeredgewidth=0.6, zorder=4)
            else:
                ax.plot(x, MISS, "o", color="white", markersize=6.5, markeredgecolor=c,
                        markeredgewidth=1.4, zorder=4)

    ax.axhline(MISS - 0.055, color="#bbbbbb", linewidth=0.8, linestyle=":")
    ax.text(-0.46, MISS, "never\nreached", fontsize=7.5, color="#555555", va="center", ha="left")
    ax.set_xticks(range(4))
    ax.set_xticklabels([f"{v}\neffect {EFFECT[v]}, budget {BUDGET[v]}" for v in VARIANTS])
    ax.set_ylabel("Budget to Evidential Threshold,\nas a share of that variant's budget")
    ax.set_title("What each overnight run spent before the true rule's posterior passed 0.90")
    ax.set_ylim(0, 1.22)
    ax.set_xlim(-0.5, 3.5)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0", "25%", "50%", "75%", "the whole\nbudget"])
    ax.grid(True, axis="y", linewidth=0.4, alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)

    handles = [Line2D([], [], marker="o", linestyle="", color=c, markersize=6,
                      markeredgecolor="white", label=h) for h, c in COLOUR.items()]
    handles += [Line2D([], [], color="#333333", linestyle=(0, (5, 3)), linewidth=1.3,
                       label="reference adaptive design, median"),
                Line2D([], [], marker="o", linestyle="", color="white", markeredgecolor="#666666",
                       markeredgewidth=1.4, markersize=6.5, label="never passed 0.90")]
    ax.legend(handles=handles, loc="lower left", frameon=False, ncol=3, columnspacing=1.2)
    fig.tight_layout()
    fig.savefig(out)
    print(f"wrote {out}")
    for v in VARIANTS:
        rows = [o for o in rep if o["variant"] == v]
        got = [o["bet"] for o in rows if o["bet"]]
        print(f"  {v:8s} reference median {ref[v]['median']}, agents "
              f"{min(got)}-{max(got)} (median {sorted(got)[len(got)//2]}), "
              f"{len(rows) - len(got)} never reached")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "bet-by-variant.png")
