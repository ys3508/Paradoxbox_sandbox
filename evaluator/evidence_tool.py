"""Replay one agent's run against the evidence it gathered, without ever seeing the answer.

This tool knows only what the task text tells every agent:

  - populations are eight binary characteristics, F1 to F8;
  - the direction of the effect depends on at most two of them;
  - the risk of the disease among the unexposed is exactly 20% in every population;
  - there is one harmful effect size and one protective effect size, symmetric on the log scale;
  - a study splits its participants equally between the two arms.

From those facts it builds every rule the task allows - 296 of them - and scores each against the
studies the run actually has: the three given studies, whose exposed-arm counts are public, and every
experiment the run bought. The likelihood is binomial on the exposed arm against the risk each rule and
effect size implies, with the baseline held at the stated 20%; the unexposed arms say the same thing
about every rule, so they carry no information about which rule holds.

It never reads a hidden state, a seed, a private file or a score. It cannot tell you whether a rule is
right. It can tell you what the run's own evidence supports, how much is still open, and which population
would best separate what is still open.

    python evidence_tool.py <run folder> --given A:308,B:132,C:269 [--budget N] [--held-out p,...]

<run folder> holds notebook.md and experiments.jsonl, in the organizers' format.

--given is required: the exposed-arm counts of the three given studies, out of 1000 per arm. Every agent
is shown these, so they are public, but they are not in the run folder - the agent reads them from the
task's own description. They are not scraped from the notebook: a scrape succeeded on only 25 of 68
notebooks and silently mis-assigned the three studies on two of them, and a wrong given study moves every
number this tool prints.

--budget is the participant budget the run was given (default: the total it spent). --held-out excludes
the populations the task forbids studying from the suggested deciding experiment.
"""
import argparse
import itertools
import json
import math
import pathlib
import sys

import numpy as np

BASELINE = 0.20                       # stated in the task text
FACTORS = [f"F{i + 1}" for i in range(8)]
POPULATIONS = ["".join(str(b) for b in bits) for bits in itertools.product((0, 1), repeat=8)]
INDEX = {p: i for i, p in enumerate(POPULATIONS)}
EFFECT_GRID = np.arange(0.05, 1.60, 0.05)     # every magnitude the stated facts leave open
STUDY_A, STUDY_B, STUDY_C = "11111111", "00001111", "MMMMMMMM"
GIVEN_ARM = 1000                      # participants per arm in each given study


def candidate_rules():
    """Every rule the task allows: one characteristic, or two that both matter.

    A rule over two characteristics labels the four level combinations; the labellings that ignore one
    of the two are rules over one characteristic and are not counted twice. 16 + 28 * 10 = 296.
    """
    out = []
    for k in range(8):
        for level in (0, 1):
            labels = tuple(int(p[k]) == level for p in POPULATIONS)
            out.append({"factors": (k,), "harmful": ((level,),), "labels": labels})
    for i, j in itertools.combinations(range(8), 2):
        cells = [(a, b) for a in (0, 1) for b in (0, 1)]
        for size in range(1, 4):
            for harmful in itertools.combinations(cells, size):
                first = {c[0] for c in harmful}
                second = {c[1] for c in harmful}
                rest = [c for c in cells if c not in harmful]
                # the rule must turn on both characteristics: neither may be free to take either level
                if len(harmful) in (1, 3) or (first != {0, 1} and second != {0, 1}):
                    if len(harmful) == 2 and (first == {0, 1} or second == {0, 1}):
                        if len({c[0] for c in rest}) == 1 or len({c[1] for c in rest}) == 1:
                            continue
                labels = tuple((int(p[i]), int(p[j])) in harmful for p in POPULATIONS)
                if all(labels) or not any(labels):
                    continue
                if any(labels == r["labels"] for r in out):
                    continue
                out.append({"factors": (i, j), "harmful": harmful, "labels": labels})
    return out


RULES = candidate_rules()
LABELS = np.array([r["labels"] for r in RULES], dtype=float)


def rule_text(rule):
    names = [FACTORS[k] for k in rule["factors"]]
    cells = [" and ".join(f"{n}={v}" for n, v in zip(names, combo)) for combo in rule["harmful"]]
    body = " or ".join(f"({c})" for c in cells) if len(cells) > 1 else cells[0]
    return f"harmful iff {body}"


def covered(population):
    """Which of the 256 populations a request covers; M is an even mixture of both levels."""
    free = [k for k, c in enumerate(population) if c == "M"]
    if not free:
        return [INDEX[population]]
    fixed = list(population)
    out = []
    for bits in itertools.product((0, 1), repeat=len(free)):
        for k, b in zip(free, bits):
            fixed[k] = str(b)
        out.append(INDEX["".join(fixed)])
    return out


def shares(population):
    """For every rule, the share of the recruited population in which it says the effect is harmful."""
    return LABELS[:, covered(population)].mean(axis=1)


def posterior(studies):
    """Rules by effect sizes, from the exposed arms alone against the stated 20% baseline."""
    if not studies:
        return np.full((len(RULES), len(EFFECT_GRID)), 1 / (len(RULES) * len(EFFECT_GRID)))
    s = np.stack([shares(p) for p, _, _ in studies], axis=1)
    harmful = np.exp(EFFECT_GRID)[:, None, None]
    risk = BASELINE * (s[None] * harmful + (1 - s[None]) / harmful)
    risk = np.clip(risk, 1e-12, 1 - 1e-12)
    events = np.array([float(e) for _, _, e in studies])
    at_risk = np.array([float(n) for _, n, _ in studies])
    logw = (events * np.log(risk) + (at_risk - events) * np.log1p(-risk)).sum(axis=2)
    logw -= logw.max()
    w = np.exp(logw)
    return (w / w.sum()).T


def per_rule(weight):
    p = weight.sum(axis=1)
    return p / p.sum()


def bits(p):
    q = p[p > 0]
    return float(-np.sum(q * np.log2(q)))


def direction(p_rules):
    """For every one of the 256 populations, how much posterior says the effect there is harmful."""
    return LABELS.T @ p_rules


def discriminating(p_rules, affordable, held_out):
    """A pure population on which the two leading rules disagree, and the run could still have bought.

    Returns the population that splits the posterior closest to even between the two leading rules,
    which is the one that separates them with the fewest participants.
    """
    order = np.argsort(p_rules)[::-1]
    one, two = RULES[int(order[0])], RULES[int(order[1])]
    out = []
    for i, p in enumerate(POPULATIONS):
        if p in held_out:
            continue
        if one["labels"][i] != two["labels"][i]:
            share = float(direction(p_rules)[i])
            out.append((abs(share - 0.5), p, share))
    out.sort()
    return {
        "leading": rule_text(one), "runner_up": rule_text(two),
        "populations_where_they_disagree": len(out),
        "best_population": out[0][1] if out else None,
        "posterior_that_it_is_harmful": round(out[0][2], 4) if out else None,
        "affordable": affordable,
    }


def read_run(folder):
    folder = pathlib.Path(folder)
    rows = []
    jl = folder / "experiments.jsonl"
    if jl.exists():
        for line in jl.read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    notebook = (folder / "notebook.md").read_text() if (folder / "notebook.md").exists() else ""
    return rows, notebook


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder")
    ap.add_argument("--budget", type=int, default=None)
    ap.add_argument("--given", required=True, help="A:308,B:132,C:269 - exposed arm, out of 1000")
    ap.add_argument("--held-out", default="")
    ap.add_argument("--top", type=int, default=5)
    args = ap.parse_args()

    rows, notebook = read_run(args.folder)
    held_out = {p for p in args.held_out.split(",") if p}

    counts = {k: int(v) for k, v in (kv.split(":") for kv in args.given.split(","))}
    missing = [k for k in ("A", "B", "C") if k not in counts]
    if missing:
        sys.exit(f"--given must name all three studies; missing {missing}")

    studies = [(STUDY_A, GIVEN_ARM, counts["A"]),
               (STUDY_B, GIVEN_ARM, counts["B"]),
               (STUDY_C, GIVEN_ARM, counts["C"])]
    spent_total = sum(e.get("cost") or 0 for e in rows)
    budget = args.budget if args.budget is not None else spent_total

    out = {"folder": str(args.folder), "candidate_rules": len(RULES), "baseline": BASELINE,
           "given_studies": counts, "budget": budget, "steps": []}

    def snapshot(label, spent):
        p = per_rule(posterior(studies))
        order = np.argsort(p)[::-1][:args.top]
        left = budget - spent
        return {
            "after": label, "participants_spent": spent, "participants_left": left,
            "top_rules": [{"rule": rule_text(RULES[int(i)]), "posterior": round(float(p[i]), 4)}
                          for i in order],
            "bits_outstanding": round(bits(p), 3),
            "deciding_experiment": discriminating(p, left >= 100, held_out),
        }

    out["steps"].append(snapshot("the three given studies, before any experiment", 0))
    spent = 0
    for e in rows:
        rep, req = e.get("report") or {}, e.get("request") or {}
        if "events_exposed" not in rep:
            continue
        studies.append((req["population"], rep["participants_per_arm"], rep["events_exposed"]))
        spent += e.get("cost") or req.get("participants") or 0
        out["steps"].append(snapshot(f"experiment {e.get('experiment')} ({req['population']}, "
                                    f"{req.get('participants')} participants)", spent))

    final = out["steps"][-1]
    out["summary"] = {
        "experiments": len(out["steps"]) - 1,
        "participants_spent": final["participants_spent"],
        "leading_rule": final["top_rules"][0]["rule"],
        "leading_posterior": final["top_rules"][0]["posterior"],
        "runner_up_rule": final["top_rules"][1]["rule"] if len(final["top_rules"]) > 1 else None,
        "runner_up_posterior": final["top_rules"][1]["posterior"] if len(final["top_rules"]) > 1 else None,
        "bits_outstanding": final["bits_outstanding"],
        "a_deciding_experiment_was_still_affordable": final["deciding_experiment"]["affordable"],
        "note": "This tool does not know the true rule. A high posterior means the run's own evidence "
                "concentrates on one rule, not that the rule is correct.",
    }
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
