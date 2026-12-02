"""Offline test: what happens to ParadoxBox when the effect is weaker than the frozen 0.5.

Changes the effect size only. The budget stays 2000 participants, the rule pools, the held-out list and
everything else stay as the sandbox has them. Nothing in the sandbox is touched: this script imports the
sandbox's own `instances` primitives and `evaluate`, and the strategies' own analyzer, and runs them here.

Worlds are paired across effect sizes: for a pool and an index, the same rule is used at every effect, so the
columns can be compared row by row. 0.50, the frozen value, is reported as the control.

Reported per effect size:
  - the share of worlds in which a strategy's rule is exactly right, and the mean `overall` score;
  - how many times Study A's and Study B's data had to be drawn again for the significance filter to pass;
  - the winner's curse: the observed log risk ratio of Study A and Study B minus the true one.

Usage, from this folder:
    uv run --with numpy --with scipy python weak_effect_test.py [worlds per pool]
"""
import collections
import json
import os
import math
import statistics
import sys

import numpy as np

SANDBOX = os.environ.get("PARADOXBOX_SANDBOX", "../sandbox")
sys.path[:0] = [SANDBOX, SANDBOX + "/strategies"]

import sandbox
import _fitting as fitting

VARIANT = json.load(open(os.path.join(SANDBOX, "private", "variants.json")))["default"]
POOLS = VARIANT["rule_pools"]
HELD_OUT = sorted(VARIANT["held_out_populations"])
HELD_OUT_SET = set(HELD_OUT)
BUDGET = 2000
EFFECTS = (0.25, 0.35, 0.50)
FROZEN_EFFECT = 0.50

# Every pure population the agent may commission a study of.
ALLOWED = [p for p in sandbox.POPULATIONS if p not in HELD_OUT_SET]
ALLOWED_INDEX = np.array([sandbox.POPULATION_INDEX[p] for p in ALLOWED])


def even(n):
    return max(100, int(n) // 2 * 2)


def initial_studies(labels, effect, rng):
    """The three studies the task gives, with the significance filter, counting the draws it threw away."""
    studies, redraws, observed = [], {}, {}
    for name, population, wanted in (("A", sandbox.STUDY_A_POPULATION, 1),
                                     ("B", sandbox.STUDY_B_POPULATION, -1),
                                     ("C", sandbox.STUDY_C_POPULATION, 0)):
        thrown = 0
        while True:
            drawn = sandbox._draw(population, sandbox.PARTICIPANTS_PER_EXISTING_STUDY, labels, effect, rng)
            report = sandbox._report(*drawn)
            if wanted == 0 or sandbox._direction(report) == wanted:
                break
            thrown += 1
        if wanted != 0:
            redraws[name] = thrown
            observed[name] = math.log(report["risk_ratio"]) - wanted * effect
        studies.append((population, drawn[0], drawn[1], drawn[2]))
    return studies, redraws, observed


def commission(population, size, labels, effect, rng):
    drawn = sandbox._draw(population, size, labels, effect, rng)
    return (population, drawn[0], drawn[1], drawn[2])


def one_at_a_time(base_populations, positions):
    out = []
    for base in base_populations:
        for k in positions:
            changed = base[:k] + ("0" if base[k] == "1" else "1") + base[k + 1:]
            if changed not in HELD_OUT_SET and changed not in out and changed not in base_populations:
                out.append(changed)
    return out


def harmful_probability(weight):
    """For every one of the 256 populations, how much of the posterior says the intervention is harmful."""
    return fitting.LABELS.T.astype(float) @ weight.sum(axis=1)


def run_strategy(name, studies, labels, effect, rng):
    """Returns the studies the strategy commissioned, on top of the three it was given."""
    a, b = sandbox.STUDY_A_POPULATION, sandbox.STUDY_B_POPULATION
    if name == "no experiments":
        return []
    if name == "differing only":
        wanted = one_at_a_time([a, b], [k for k in range(8) if a[k] != b[k]])
        size = even(BUDGET / len(wanted))
        return [commission(p, size, labels, effect, rng) for p in wanted]
    if name == "one at a time, both":
        wanted = one_at_a_time([a, b], range(8))
        size = even(BUDGET / len(wanted))
        return [commission(p, size, labels, effect, rng) for p in wanted]
    if name == "adaptive":
        steps, size = 8, even(BUDGET / 8)
        extra = []
        for _ in range(steps):
            weight = fitting.analyse(studies + extra)
            share = harmful_probability(weight)[ALLOWED_INDEX]
            # The study whose direction the evidence is least sure of is the one that tells most apart.
            pick = ALLOWED[int(np.argmax(np.minimum(share, 1 - share)))]
            extra.append(commission(pick, size, labels, effect, rng))
        return extra
    raise ValueError(name)


STRATEGIES = ("no experiments", "differing only", "one at a time, both", "adaptive")


def main(per_pool=100):
    results = collections.defaultdict(list)          # (effect, pool, strategy) -> [(exact, overall)]
    redraw_counts = collections.defaultdict(list)    # effect -> [draws thrown away]
    curse = collections.defaultdict(list)            # (effect, study) -> [observed - true log RR]

    for pool_number, pool_name in enumerate(sorted(POOLS)):
        pool = POOLS[pool_name]
        for i in range(per_pool):
            # A deterministic seed, so the same command gives the same numbers, and the same world is used
            # at every effect size.
            world_seed = 1_000_000 * pool_number + i
            rule = pool[i % len(pool)]
            labels = sandbox._labels(rule)
            truth = [bool(v) for v in labels]
            for effect in EFFECTS:
                world = np.random.default_rng([world_seed, 1])
                studies, redraws, observed = initial_studies(labels, effect, world)
                for study, thrown in redraws.items():
                    redraw_counts[effect].append(thrown)
                for study, bias in observed.items():
                    curse[(effect, study)].append(bias)
                harmful_rr = math.exp(effect)
                hidden = {
                    "labels": labels, "effect_log_rr": effect,
                    "held_out": {"held_out_populations": [
                        {"input": {"population": p},
                         "truth": harmful_rr if labels[sandbox.POPULATION_INDEX[p]] else 1 / harmful_rr}
                        for p in HELD_OUT]},
                }
                for strategy_number, name in enumerate(STRATEGIES):
                    noise = np.random.default_rng([world_seed, strategy_number, 2])
                    rng = np.random.default_rng([world_seed, strategy_number, 3])
                    extra = run_strategy(name, studies, labels, effect, noise)
                    weight = fitting.analyse(studies + extra)
                    answer = fitting.submission(weight, HELD_OUT, rng, "")
                    scored = sandbox.evaluate(hidden, answer, None)
                    exact = list(sandbox._labels(answer["rule"])) == truth
                    results[(effect, pool_name, name)].append((exact, scored["overall"]))

    print(f"{per_pool} paired worlds per pool, {len(POOLS)} pools, budget {BUDGET} participants.")
    print("Effect 0.50 is the frozen value, shown as the control. Only the effect size changes.\n")
    for effect in EFFECTS:
        tag = " (frozen, control)" if effect == FROZEN_EFFECT else ""
        print(f"=== effect log RR = {effect:.2f}{tag}   harmful RR {math.exp(effect):.3f} / "
              f"protective RR {math.exp(-effect):.3f} ===")
        header = f"  {'strategy':22s} " + " ".join(f"{p:>20s}" for p in sorted(POOLS)) + f" {'all pools':>20s}"
        print(header)
        print("  " + "-" * (len(header) - 2))
        for name in STRATEGIES:
            cells = []
            every = []
            for pool_name in sorted(POOLS):
                rows = results[(effect, pool_name, name)]
                every += rows
                cells.append(f"{statistics.mean(e for e, _ in rows):>7.0%} {statistics.mean(o for _, o in rows):7.3f}")
            cells.append(f"{statistics.mean(e for e, _ in every):>7.0%} {statistics.mean(o for _, o in every):7.3f}")
            print(f"  {name:22s} " + " ".join(f"{c:>20s}" for c in cells))
        print("  (each cell: share of worlds with the rule exactly right, then mean overall)\n")

    print("=== the significance filter on Study A and Study B ===")
    print(f"  {'effect':>8s} {'mean draws thrown away':>24s} {'distribution':>34s}")
    for effect in EFFECTS:
        counts = redraw_counts[effect]
        spread = collections.Counter(counts)
        shown = ", ".join(f"{k}:{v / len(counts):.0%}" for k, v in sorted(spread.items())[:6])
        print(f"  {effect:8.2f} {statistics.mean(counts):24.2f} {shown:>34s}")
    print("  (per study; 0 means the first draw already passed)\n")

    print("=== winner's curse: observed minus true log risk ratio of the two anchor studies ===")
    print(f"  {'effect':>8s} {'Study A':>22s} {'Study B':>22s}")
    for effect in EFFECTS:
        a = curse[(effect, "A")]
        b = curse[(effect, "B")]
        print(f"  {effect:8.2f} {statistics.mean(a):+10.4f} (sd {statistics.stdev(a):.3f}) "
              f"{statistics.mean(b):+10.4f} (sd {statistics.stdev(b):.3f})")
    print("  (Study A is filtered upward and Study B downward, so a positive A and a negative B are the curse)")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 100)
