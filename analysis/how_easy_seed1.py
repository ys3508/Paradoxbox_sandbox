"""How much easier is seed 1 than the two worlds we tested by hand?

The same two designs are run on seeds 1, 9 and 13 under one variant, so effect size and budget are held
fixed and only the world changes. Each world keeps its own three given studies; only the bought
experiments are redrawn.

  differences only  knock out, one at a time, the characteristics the two single-population studies
                    differ in - and nothing else. This is the design that recurs in the overnight runs.
  adaptive          eight studies sized to the budget, each chosen after the last.

Read-only with respect to the sandbox.
"""
import json
import os
import statistics
import sys

import numpy as np

sys.path.insert(0, os.environ.get("PARADOXBOX_PREP", "../paradoxbox-prep"))
import weak_effect_test as base

sandbox, fitting = base.sandbox, base.fitting
RULES = fitting.candidate_rules()
A, B = sandbox.STUDY_A_POPULATION, sandbox.STUDY_B_POPULATION
VARIANTS = json.load(open(os.path.join(base.SANDBOX, "private", "variants.json")))
BUDGET = {"default": 2000, "small": 1000, "v3": 2000, "v4": 1000}
SMALLEST, THRESHOLD = 100, 0.90


def main(variant="v4", repeats=200):
    budget = BUDGET[variant]
    differing = [k for k in range(8) if A[k] != B[k]]
    plans = {
        "differences only": base.one_at_a_time([A, B], differing),
        "all eight, one at a time": base.one_at_a_time([A, B], range(8)),
    }
    print(f"variant {variant}: effect {VARIANTS[variant]['effect_log_rr']}, budget {budget}. "
          f"{repeats} repeats per cell.\n")
    print(f"{'world':24s} {'design':26s} {'exact rule':>11s} {'median p(true)':>15s} "
          f"{'p(true) >= 0.90':>16s}")
    print("-" * 96)
    for seed in (1, 9, 13):
        h = sandbox.instances(seed, VARIANTS[variant])["hidden"]
        labels = tuple(bool(v) for v in h["labels"])
        truth_list = [bool(v) for v in h["labels"]]
        effect = float(h["effect_log_rr"])
        given = [(s["population"], s["participants_per_arm"], s["events_unexposed"], s["events_exposed"])
                 for s in h["existing_studies"]]
        true_i = next(i for i, r in enumerate(RULES) if tuple(r["labels"]) == labels)
        held = sorted(VARIANTS[variant]["held_out_populations"])
        kind = {"pool_a": "one characteristic", "pool_b": "two, both in F1-F4",
                "pool_c": "two, one in F5-F8"}[h["pool"]]
        for name, wanted in list(plans.items()) + [("adaptive", None)]:
            exact, posts = [], []
            for rep in range(repeats):
                noise = np.random.default_rng([seed, rep, 31])
                tie = np.random.default_rng([seed, rep, 32])
                studies = list(given)
                if wanted is not None:
                    size = max(SMALLEST, int(budget / len(wanted)) // 2 * 2)
                    count = min(len(wanted), budget // size)
                    for p in wanted[:count]:
                        studies.append(base.commission(p, size, labels, effect, noise))
                else:
                    size = max(SMALLEST, int(budget / 8) // 2 * 2)
                    for _ in range(min(8, budget // size)):
                        w = np.asarray(fitting.analyse(studies))
                        share = base.harmful_probability(w)[base.ALLOWED_INDEX]
                        pick = base.ALLOWED[int(np.argmax(np.minimum(share, 1 - share)))]
                        studies.append(base.commission(pick, size, labels, effect, noise))
                w = np.asarray(fitting.analyse(studies))
                post = w.sum(axis=1); post = post / post.sum()
                posts.append(float(post[true_i]))
                answer = fitting.submission(w, held, tie, "")
                exact.append(list(sandbox._labels(answer["rule"])) == truth_list)
            print(f"{f'seed {seed} ({kind})':24s} {name:26s} {statistics.mean(exact):10.0%} "
                  f"{statistics.median(posts):15.4f} {statistics.mean(1 for p in posts if p >= THRESHOLD) if False else sum(1 for p in posts if p >= THRESHOLD)/repeats:16.0%}")
        print()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "v4",
         int(sys.argv[2]) if len(sys.argv) > 2 else 200)
