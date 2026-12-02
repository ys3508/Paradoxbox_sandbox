"""Replay every overnight run against the world it was actually run on.

The world was recovered from the exposed-arm counts the notebooks quote for the three given studies:
they are identical within each variant and match exactly one seed. Nothing in the sandbox is written.
"""
import json
import os
import math
import pathlib
import sys

import numpy as np

SANDBOX = os.environ.get("PARADOXBOX_SANDBOX", "../sandbox")
sys.path[:0] = [SANDBOX, SANDBOX + "/strategies"]
import sandbox
import _fitting as fitting

HERE = pathlib.Path(__file__).resolve().parent
SEED = 1                       # recovered, unique match in both variant groups
THRESHOLD = 0.90
VARIANTS = json.load(open(os.path.join(SANDBOX, "private", "variants.json")))
RULES = fitting.candidate_rules()


def world(variant):
    out = sandbox.instances(SEED, VARIANTS[variant])
    h = out["hidden"]
    given = [(s["population"], s["participants_per_arm"], s["events_unexposed"], s["events_exposed"])
             for s in h["existing_studies"]]
    labels = tuple(bool(v) for v in h["labels"])
    index = next(i for i, r in enumerate(RULES) if tuple(r["labels"]) == labels)
    return given, labels, float(h["effect_log_rr"]), index, h["reference"]["rule"], h["pool"]


def posterior(studies):
    w = np.asarray(fitting.analyse(studies))
    p = w.sum(axis=1)
    return p / p.sum()


def rule_text(rule):
    names = [f"F{k + 1}" for k in rule["factors"]]
    cells = [" and ".join(f"{n}={v}" for n, v in zip(names, combo)) for combo in rule["harmful"]]
    return " or ".join(f"({c})" for c in cells)


def main():
    runs = json.loads((HERE / "runs.json").read_text())
    cache = {}
    out = []
    for r in runs:
        v = r["variant"]
        if v not in cache:
            cache[v] = world(v)
        given, labels, effect, true_i, true_rule, pool = cache[v]

        studies = list(given)
        spent, bet, trace = 0, None, []
        for e in r["experiments"]:
            rep, req = e.get("report") or {}, e.get("request") or {}
            if not rep or "events_exposed" not in rep:
                continue
            studies.append((req["population"], rep["participants_per_arm"],
                            rep["events_unexposed"], rep["events_exposed"]))
            spent += req.get("participants") or 0
            p = posterior(studies)
            trace.append((spent, float(p[true_i])))
            if bet is None and p[true_i] >= THRESHOLD:
                bet = spent
        p = posterior(studies)
        order = np.argsort(p)[::-1]
        bits = float(-np.sum(p[p > 0] * np.log2(p[p > 0])))
        start = posterior(given)
        out.append({
            "folder": r["folder"], "variant": v, "model": r["model"], "harness": r["harness"],
            "n_experiments": r["n_experiments"], "spent": r["spent"], "sizes": r["sizes"],
            "shared_set_to_0": r["shared_set_to_0"],
            "shared_moved_at_a_fixed_level": r["shared_moved_at_a_fixed_level"],
            "n_experiments_touching_shared": r["n_experiments_touching_shared"],
            "notebook_entries": r.get("notebook_entries", 0),
            "p_true_start": float(start[true_i]), "p_true_final": float(p[true_i]),
            "bits_final": bits, "bet": bet,
            "map_rule": rule_text(RULES[int(order[0])]), "map_p": float(p[order[0]]),
            "map_is_true": bool(int(order[0]) == true_i),
            "second_rule": rule_text(RULES[int(order[1])]), "second_p": float(p[order[1]]),
            "trace": trace,
        })

    (HERE / "replay.json").write_text(json.dumps(out, indent=1))
    for v, (given, labels, effect, _, rule, pool) in cache.items():
        text = " or ".join("(" + " and ".join(f"{f}={c[f]}" for f in sorted(c)) + ")"
                           for c in rule["harmful_when"])
        print(f"variant {v:8s} seed {SEED}  type {pool}  effect log RR {effect}  harmful iff {text}")
        print(f"   harmful populations {sum(labels)}/256   "
              f"posterior of the true rule from the three given studies alone: "
              f"{posterior(given)[next(i for i,r in enumerate(RULES) if tuple(r['labels'])==labels)]:.4f}")
    print()
    print(f"{'variant':8s} {'model':42s} {'exp':>4s} {'p(true)':>8s} {'bits':>6s} {'BET':>6s} "
          f"{'MAP = truth':>12s} {'shared':>7s}")
    for o in sorted(out, key=lambda x: (x["variant"], -x["p_true_final"])):
        print(f"{o['variant']:8s} {o['model'][:42]:42s} {o['n_experiments']:4d} "
              f"{o['p_true_final']:8.4f} {o['bits_final']:6.2f} "
              f"{(str(o['bet']) if o['bet'] else '-'):>6s} {str(o['map_is_true']):>12s} "
              f"{('yes' if o['shared_moved_at_a_fixed_level'] else 'no'):>7s}")


if __name__ == "__main__":
    main()
