"""The reference adaptive design's Budget to Evidential Threshold on seed 1, per variant.

Same world the overnight runs were played on, same three given studies. Only the bought experiments are
redrawn. Read-only with respect to the sandbox.
"""
import json
import os
import math
import statistics
import sys

import numpy as np

sys.path.insert(0, os.environ.get("PARADOXBOX_PREP", "../paradoxbox-prep"))
import weak_effect_test as base

sandbox, fitting = base.sandbox, base.fitting
RULES = fitting.candidate_rules()
SEED, THRESHOLD, SMALLEST = 1, 0.90, 100
BUDGET = {"default": 2000, "small": 1000, "v3": 2000, "v4": 1000}
VARIANTS = json.load(open(os.path.join(base.SANDBOX, "private", "variants.json")))


def main(repeats=200):
    print(f"Seed {SEED}. {repeats} repeats per variant. Eight adaptive studies sized to the budget.")
    print(f"{'variant':9s} {'studies':>14s} {'reached 0.90':>13s} {'BET median':>11s} {'BET range':>14s}")
    out = {}
    for v, budget in BUDGET.items():
        h = sandbox.instances(SEED, VARIANTS[v])["hidden"]
        labels = tuple(bool(x) for x in h["labels"])
        effect = float(h["effect_log_rr"])
        given = [(s["population"], s["participants_per_arm"], s["events_unexposed"], s["events_exposed"])
                 for s in h["existing_studies"]]
        true_i = next(i for i, r in enumerate(RULES) if tuple(r["labels"]) == labels)
        size = max(SMALLEST, int(budget / 8) // 2 * 2)
        count = min(8, budget // size)
        bets = []
        for rep in range(repeats):
            rng = np.random.default_rng([SEED, rep, 77])
            studies, spent, bet = list(given), 0, None
            for _ in range(count):
                w = np.asarray(fitting.analyse(studies))
                share = base.harmful_probability(w)[base.ALLOWED_INDEX]
                pick = base.ALLOWED[int(np.argmax(np.minimum(share, 1 - share)))]
                studies.append(base.commission(pick, size, labels, effect, rng))
                spent += size
                p = np.asarray(fitting.analyse(studies)).sum(axis=1)
                p = p / p.sum()
                if bet is None and p[true_i] >= THRESHOLD:
                    bet = spent
                    break
            bets.append(bet)
        got = [b for b in bets if b]
        out[v] = {"median": statistics.median(got) if got else None,
                  "reached": len(got), "repeats": repeats,
                  "min": min(got) if got else None, "max": max(got) if got else None}
        print(f"{v:9s} {f'{count} x {size}':>14s} {f'{len(got)}/{repeats}':>13s} "
              f"{(f'{out[v][chr(109)+chr(101)+chr(100)+chr(105)+chr(97)+chr(110)]:.0f}' if got else '-'):>11s} "
              f"{(f'{out[v][chr(109)+chr(105)+chr(110)]}-{out[v][chr(109)+chr(97)+chr(120)]}' if got else '-'):>14s}")
    json.dump(out, open("overnight/reference_bet.json", "w"), indent=1)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 200)
