"""Counterfactual: what would each overnight design have covered in two other worlds?

Each of the 68 overnight runs is reduced to the bare set of populations it studied and the sample size it
gave each, in the order it ran them. Adaptivity is discarded: the design is replayed as a fixed list. The
data are drawn fresh from the target world, together with that world's own three given studies.

This tests the coverage of a population set and nothing else. A real run chooses each study after seeing
the last, so these numbers say what these designs would have covered, never what these agents would do.

Read-only with respect to the sandbox.

    uv run --with numpy --with scipy python overnight/counterfactual.py [repeats]
"""
import json
import os
import pathlib
import statistics
import sys

import numpy as np

sys.path.insert(0, os.environ.get("PARADOXBOX_PREP", "../paradoxbox-prep"))
import weak_effect_test as base

sandbox, fitting = base.sandbox, base.fitting
RULES = fitting.candidate_rules()
HERE = pathlib.Path(__file__).resolve().parent
WORLDS = [("seed 13, v4", 13, "v4"), ("seed 9, v4", 9, "v4")]
CAP = int(__import__("os").environ.get("PB_CAP", "0"))   # 0 = each design at its own size
THRESHOLD = 0.90
VARIANTS = json.load(open(os.path.join(base.SANDBOX, "private", "variants.json")))


def world(seed, variant):
    h = sandbox.instances(seed, VARIANTS[variant])["hidden"]
    labels = tuple(bool(v) for v in h["labels"])
    given = [(s["population"], s["participants_per_arm"], s["events_unexposed"], s["events_exposed"])
             for s in h["existing_studies"]]
    i = next(k for k, r in enumerate(RULES) if tuple(r["labels"]) == labels)
    return given, labels, float(h["effect_log_rr"]), i


def main(repeats=50):
    runs = json.loads((HERE / "runs.json").read_text())
    results = {}
    for name, seed, variant in WORLDS:
        given, labels, effect, true_i = world(seed, variant)
        for r in runs:
            design, running = [], 0
            for p, n in zip(r["populations"], r["sizes"]):
                if not isinstance(n, int) or n < 100:
                    continue
                if CAP and running + n > CAP:
                    break                      # the design is held to v4's own budget
                design.append((p, n))
                running += n
            if not design:
                continue
            finals = []
            for rep in range(repeats):
                rng = np.random.default_rng([seed, rep, abs(hash(r["folder"])) % 10_000])
                studies = list(given)
                for p, n in design:
                    studies.append(base.commission(p, n, labels, effect, rng))
                w = np.asarray(fitting.analyse(studies))
                post = w.sum(axis=1)
                finals.append(float(post[true_i] / post.sum()))
            results.setdefault(r["folder"], {})[name] = {
                "median": statistics.median(finals),
                "share_at_threshold": sum(1 for f in finals if f >= THRESHOLD) / len(finals),
                "studies": len(design),
                "spent": sum(n for _, n in design),
            }
    (HERE / "counterfactual.json").write_text(json.dumps(results, indent=1))

    by = {r["folder"]: r for r in runs}
    print(f"Counterfactual. {repeats} draws per design per world. "
          f"The design is the population set and the sizes only; adaptivity is discarded."
          + (f" Held to {CAP} participants." if CAP else "") + "\n")
    for name, _, _ in WORLDS:
        print(f"=== {name}")
        groups = {True: [], False: []}
        for folder, got in results.items():
            if name in got:
                groups[by[folder]["shared_moved_at_a_fixed_level"]].append((folder, got[name]))
        for moved, rows in ((True, groups[True]), (False, groups[False])):
            if not rows:
                continue
            meds = [g["median"] for _, g in rows]
            reach = sum(1 for _, g in rows if g["share_at_threshold"] >= 0.5)
            spend = [g["spent"] for _, g in rows]
            label = ("set one of F5-F8 to a fixed 0" if moved
                     else "never set any of F5-F8 to a fixed 0")
            print(f"  {label}: {len(rows)} designs")
            print(f"    median of the per-design median posterior : {statistics.median(meds):.4f}")
            print(f"    designs whose median posterior >= 0.90    : "
                  f"{sum(1 for m in meds if m >= THRESHOLD)} of {len(rows)}")
            print(f"    designs reaching 0.90 in most draws       : {reach} of {len(rows)}")
            print(f"    participants bought, median               : {statistics.median(spend):.0f}")
        print()


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 50)
