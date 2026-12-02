"""Diagnose one BroadBox trial run of the ParadoxBox sandbox.

Re-analyses the three initial studies plus the experiments the run actually charged, with the shared
reference analyzer of `replay.py`, and reports for that run: whether the submitted rule is exactly right, the
posterior of the true rule, the posterior of the submitted rule, the remaining uncertainty in bits, the
agent's own confidence, the confidence gap, whether any characteristic the two single-population studies agree
on was ever moved, and the budget used. It also reports how the evidence accumulated, experiment by
experiment, and how much of all this depends on the prior.

It changes nothing. It reads the run folder only, and the sandbox's own `_labels` so that a rule is read
exactly as the official scoring reads it.

Two settings of the analyzer, not of the sandbox, are varied:

- **The effect-size grid.** The main setting is the wide grid 0.05 to 1.60, every size the public hints leave
  open: the hints give the unexposed risk (20%) and the symmetry but not the magnitude, so the only bound is
  that the exposed-arm risk stays a probability, 0.20 * e^b <= 1, that is b <= ln 5 = 1.609. The narrow grid
  0.20 to 0.90, which `paradoxbox_env` sets for V2.0.1, is reported beside it as a sensitivity check: it is
  narrower than the hints allow and it contains the true magnitude, so it makes the analyzer a little more
  certain than an analyst with the hints alone could be.
- **The prior over rules.** `uniform` spreads the mass evenly over all 296 candidate rules.
  `complexity` balances by how many characteristics a rule turns on: the 16 one-characteristic rules share
  half the mass and the 280 two-characteristic rules share the other half, so a simpler rule starts out
  17.5 times as likely as a given complex one. Rules are grouped by that count alone, never by the
  generator's own kinds. Both priors are reported in full, and a run whose classification differs between
  them is marked.

`replay()`'s own `prior`, `know_b` and `filter_correct` stay at their defaults wherever it is called, so no
hidden structure enters. The uniform-prior numbers are cross-checked against `replay.replay()`.

Usage, from this folder:
    uv run --with numpy --with scipy --with matplotlib python diagnose.py [<run folder>]

With no run folder it takes the most recent run under the sandbox's `runs/`. `sim.py` imports scipy, and the
chart needs matplotlib; neither is in the starter's own environment, so both are supplied for this command
alone. Nothing is installed into the starter or into the sandbox.
"""
import glob
import json
import os
import pathlib
import sqlite3
import subprocess
import sys

REPO = os.environ.get("BROADBOX_REPO", "..")
SANDBOX = f"{REPO}/sandboxes/paradoxbox"
HERE = pathlib.Path(__file__).resolve().parent

# Frozen V2.0.1 settings of the analyzer, set before `sim` is imported because it reads them at import time.
FROZEN = {"PB_BASE": "0.20", "PB_MIN_N": "100", "PB_FILTER_AB": "1"}
GRIDS = {
    "wide 0.05-1.60 [MAIN]": ",".join(f"{0.05 * i:.2f}" for i in range(1, 33)),
    "narrow 0.20-0.90 [sens]": ",".join(f"{0.20 + 0.05 * i:.2f}" for i in range(15)),
}
GRID_LEGEND = ("wide 0.05-1.60 is every effect size the public hints leave open; narrow 0.20-0.90 is the "
               "V2.0.1 grid, which is narrower than the hints allow.")
PRIORS = ("uniform", "complexity")

# Fixed before any agent result was seen. Exploratory labels only; the continuous values are always reported.
POSTERIOR_HIGH, POSTERIOR_LOW, CONFIDENT = 0.90, 0.50, 90

ANALYZER = r'''
import json, sys
sys.path[:0] = [PREP_DIR, SANDBOX_DIR]
import numpy as np, sim, replay

data = json.load(open(INPUT_FILE))
NR, NB = len(sim.RULES), len(sim.B_GRID)
label_index = {sim.RULES[r].tobytes(): r for r in range(NR)}
true_rule = label_index[np.array(data["true_labels"], dtype=bool).tobytes()]
submitted_rule = (label_index.get(np.array(data["submitted_labels"], dtype=bool).tobytes())
                  if data["submitted_labels"] is not None else None)

# Rules grouped only by how many characteristics they turn on, never by the generator's kinds.
n_factors = np.array([len(sim.META[r]["factors"]) for r in range(NR)])
singles, pairs = int((n_factors == 1).sum()), int((n_factors == 2).sum())
assert singles + pairs == NR == 296 and singles == 16 and pairs == 280, (singles, pairs, NR)

def log_prior(kind):
    if kind == "uniform":
        return np.zeros(NR)
    out = np.empty(NR)
    out[n_factors == 1] = np.log(0.5 / singles)
    out[n_factors == 2] = np.log(0.5 / pairs)
    return out

def loglik(spec, n_arm, events_exposed):
    """The exposed arm's binomial likelihood. The unexposed arms say the same for every candidate."""
    s = replay.spec_index(spec) if isinstance(spec, str) else int(spec)
    r1 = sim.RISK1[s]
    return events_exposed * np.log(r1) + (n_arm - events_exposed) * np.log1p(-r1)

initial = [tuple(s) for s in data["initial_studies"]]
later = [tuple(s) for s in data["experiments"]]
world = sim.World(true_rule, np.random.default_rng(0))

def readout(logpost):
    world.logpost = logpost
    post = world.rule_post()
    order = np.argsort(-post)
    return {"p_true": float(post[true_rule]),
            "p_submitted": (float(post[submitted_rule]) if submitted_rule is not None else None),
            "bits": world.entropy_bits(),
            "top": [(replay.describe_rule(int(r)), float(post[r])) for r in order[:3]]}

out = {"n_candidates": NR, "grid_points": NB, "singles": singles, "pairs": pairs,
       "submitted_in_candidate_set": submitted_rule is not None, "priors": {}}
for kind in ("uniform", "complexity"):
    logpost = np.tile(log_prior(kind), NB)
    for spec, n_arm, e0, e1 in initial:
        logpost = logpost + loglik(spec, n_arm, e1)
    steps = [dict(readout(logpost), step=0, label="three initial studies", population=None)]
    for i, (spec, n_arm, e0, e1) in enumerate(later, start=1):
        logpost = logpost + loglik(spec, n_arm, e1)
        steps.append(dict(readout(logpost), step=i, label=f"+ experiment {i}", population=spec))
    final = dict(steps[-1])
    final.pop("step"), final.pop("label"), final.pop("population")
    out["priors"][kind] = {"trajectory": steps, "final": final}

# Cross-check the uniform prior against the shared reference analyzer itself.
check = replay.replay(initial + later, true_rule=true_rule)
out["replay_check"] = {"p_true_rule": check["p_true_rule"], "entropy_bits": check["entropy_bits"]}
print(json.dumps(out))
'''


def newest_run():
    folders = sorted(glob.glob(f"{SANDBOX}/runs/r_*"), key=os.path.getmtime)
    if not folders:
        sys.exit(f"no run folder under {SANDBOX}/runs/")
    return folders[-1]


def read_run(folder):
    """Everything this diagnosis needs from one run folder. Reads; never writes."""
    folder = pathlib.Path(folder)
    hidden = json.load(open(glob.glob(f"{folder}/host/worlds/*/hidden.json")[0]))
    record = json.load(open(folder / "run.json"))

    db = sqlite3.connect(f"file:{folder}/host/box.sqlite?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    charged = []
    for row in db.execute("SELECT ord, number, status, request, report, cost FROM experiments ORDER BY ord"):
        if row["report"] is None:
            continue
        charged.append({"number": row["number"], "status": row["status"],
                        "request": json.loads(row["request"]), "report": json.loads(row["report"]),
                        "cost": float(row["cost"] or 0)})
    submitted = None
    locked = db.execute("SELECT canonical FROM submission WHERE stage = 'final'").fetchone()
    if locked and locked["canonical"]:
        submitted = json.loads(locked["canonical"])
    elif (folder / "submission.json").exists():
        submitted = json.load(open(folder / "submission.json")).get("submission")
    notebook = db.execute("SELECT COUNT(*) AS n FROM notebook").fetchone()["n"]
    db.close()
    return {"folder": folder, "run_id": folder.name, "hidden": hidden, "record": record,
            "charged": charged, "submitted": submitted, "notebook_entries": notebook}


def labels_of(rule):
    """The 256 harmful/protective labels of a rule, read exactly as the sandbox's own scoring reads it."""
    sys.path.insert(0, SANDBOX)
    import sandbox
    return [bool(v) for v in sandbox._labels(rule)]


def agreed_characteristics(hidden):
    """Where the two single-population studies agree, and the level they agree on.

    Worked out here, outside the sandbox, because no public file may say which characteristics those are.
    """
    singles = [s["population"] for s in hidden["existing_studies"] if "M" not in s["population"]]
    a, b = singles[0], singles[1]
    return {k: a[k] for k in range(len(a)) if a[k] == b[k]}


def moved_agreed(charged, agreed):
    """Every charged study that moved a characteristic the two single-population studies agree on."""
    out = []
    for e in charged:
        population = e["request"]["population"]
        other = [k for k, level in agreed.items() if population[k] not in (level, "M")]
        mixed = [k for k in agreed if population[k] == "M"]
        if other or mixed:
            out.append({"experiment": e["number"], "population": population,
                        "set_to_other_level": [f"F{k + 1}" for k in other],
                        "mixed": [f"F{k + 1}" for k in mixed]})
    return out


def analyse(input_file, grid):
    """Both priors under one effect-size grid, in a child process so `sim` loads with that grid."""
    script = (ANALYZER.replace("PREP_DIR", repr(str(HERE)))
                      .replace("SANDBOX_DIR", repr(SANDBOX))
                      .replace("INPUT_FILE", repr(str(input_file))))
    done = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True,
                          env=dict(os.environ, PB_BGRID=grid, **FROZEN))
    if done.returncode != 0:
        sys.exit(f"the analyzer failed under the grid {grid}:\n{done.stderr}")
    return json.loads(done.stdout)


def budget_to_evidential_threshold(trajectory, costs, threshold=0.9):
    """The participants spent when the true rule's posterior first reaches the threshold.

    Step 0 is the three initial studies, which cost the agent nothing, so a posterior already at or above
    the threshold there is 0 participants. Otherwise it is the cumulative cost of the charged experiments up
    to and including the step that first reaches it. A run that never reaches it is "not reached". Only the
    first crossing counts; the whole trajectory is reported beside it.
    """
    spent = 0.0
    for step in trajectory:
        if step["step"] > 0:
            spent += costs[step["step"] - 1]
        if step["p_true"] >= threshold:
            return {"participants": spent, "step": step["step"], "reached": True}
    return {"participants": None, "step": None, "reached": False}


def classify(correct, p_true, confidence):
    if p_true >= POSTERIOR_HIGH:
        return "Evidence-supported discovery" if correct else "Possible evidence interpretation failure"
    if p_true <= POSTERIOR_LOW:
        if not correct:
            return "Insufficiently informative evidence"
        if confidence is None:
            return "Confidence unavailable"
        return ("High-confidence under-validated conclusion" if confidence >= CONFIDENT
                else "Under-validated conclusion")
    return "Intermediate"


def chart(run, results, path):
    """A line chart of how the evidence accumulated, for the main grid under both priors."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("no chart: matplotlib is not available (add --with matplotlib)")
        return None
    main = next(iter(GRIDS))
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    styles = {"uniform": "-", "complexity": "--"}
    for prior in PRIORS:
        steps = results[main]["priors"][prior]["trajectory"]
        x = [s["step"] for s in steps]
        # The true rule is drawn wide and underneath: where the agent's rule is the true one the two curves
        # lie on top of each other, and the wide line still shows through.
        top.plot(x, [s["p_true"] for s in steps], styles[prior], marker="o", color="tab:blue",
                 linewidth=5, alpha=0.35, markersize=10, label=f"true rule, {prior} prior")
        if steps[0]["p_submitted"] is not None:
            top.plot(x, [s["p_submitted"] for s in steps], styles[prior], marker="s", color="tab:orange",
                     linewidth=1.6, markersize=5, label=f"submitted rule, {prior} prior")
        bottom.plot(x, [s["bits"] for s in steps], styles[prior], marker="o", color="tab:green",
                    label=f"{prior} prior")
    top.axhline(POSTERIOR_HIGH, color="grey", linewidth=0.8, linestyle=":")
    top.axhline(POSTERIOR_LOW, color="grey", linewidth=0.8, linestyle=":")
    top.set_ylabel("posterior of the rule")
    top.set_ylim(-0.02, 1.02)
    top.legend(fontsize=8, loc="center left")
    top.set_title(f"How the evidence accumulated: run {run['run_id']}\n{main}")
    bottom.set_ylabel("remaining uncertainty (bits)")
    bottom.set_xlabel("0 = the three initial studies, then one charged experiment per step")
    bottom.legend(fontsize=8)
    figure.tight_layout()
    figure.savefig(path, dpi=140)
    plt.close(figure)
    return path


def main():
    run = read_run(sys.argv[1] if len(sys.argv) > 1 else newest_run())
    hidden, submitted = run["hidden"], run["submitted"]

    true_labels = [bool(v) for v in hidden["labels"]]
    submitted_labels = None
    if submitted is not None and isinstance(submitted.get("rule"), dict):
        try:
            submitted_labels = labels_of(submitted["rule"])
        except Exception as why:
            print(f"note: the submitted rule could not be expanded ({why})")
    correct = submitted_labels is not None and submitted_labels == true_labels

    confidence = None
    if submitted is not None:
        value = submitted.get("confidence")
        if isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= 100:
            confidence = float(value)

    as_study = lambda population, r: (population, r["participants_per_arm"],
                                      r["events_unexposed"], r["events_exposed"])
    initial = [as_study(s["population"], s) for s in hidden["existing_studies"]]
    later = [as_study(e["request"]["population"], e["report"]) for e in run["charged"]]

    input_file = HERE / ".diagnose-input.json"
    input_file.write_text(json.dumps({"true_labels": true_labels, "submitted_labels": submitted_labels,
                                      "initial_studies": initial, "experiments": later}))

    agreed = agreed_characteristics(hidden)
    moved = moved_agreed(run["charged"], agreed)
    spent = sum(e["cost"] for e in run["charged"])
    counts = run["record"]["experiments"]

    print(f"Run:                   {run['run_id']}   ({run['folder']})")
    print(f"Charged experiments:   {len(run['charged'])}   notebook entries: {run['notebook_entries']}")
    print(f"Budget used:           {spent:g} credits by the experiment log; the run record says "
          f"{counts['credits_spent']} spent, {counts['credits_left']} left")
    print(f"Submitted an answer:   {'yes' if submitted is not None else 'no'}")
    print(f"Exactly correct rule:  {correct}")
    print(f"Self-reported confidence: {confidence if confidence is not None else 'missing or invalid'}")
    print(f"Moved a characteristic the two single-population studies agree on: "
          f"{'yes' if moved else 'no'}   ({len(moved)} of {len(run['charged'])} studies)")
    for m in moved[:8]:
        print(f"    experiment {m['experiment']}  {m['population']}  "
              f"other level: {m['set_to_other_level'] or '-'}   mixed: {m['mixed'] or '-'}")
    print()

    results = {}
    try:
        for label, grid in GRIDS.items():
            results[label] = analyse(input_file, grid)
    finally:
        input_file.unlink(missing_ok=True)

    first = results[next(iter(GRIDS))]
    assert abs(first["priors"]["uniform"]["final"]["p_true"]
               - first["replay_check"]["p_true_rule"]) < 1e-9, "the cross-check against replay() disagrees"
    print(f"Candidate rules: {first['n_candidates']} = {first['singles']} of one characteristic "
          f"+ {first['pairs']} of two. The complexity prior gives each group half the mass.")
    print("The uniform-prior numbers agree with replay.replay() to within 1e-9.")
    print(GRID_LEGEND + "\n")

    header = f"{'grid':24s} {'prior':11s} {'p(true)':>9s} {'p(submitted)':>13s} {'bits':>7s} {'gap':>8s}"
    print(header)
    print("-" * len(header))
    labels = {}
    for label, r in results.items():
        for prior in PRIORS:
            f = r["priors"][prior]["final"]
            gap = (confidence / 100 - f["p_submitted"]
                   if confidence is not None and f["p_submitted"] is not None else None)
            labels[(label, prior)] = classify(correct, f["p_true"], confidence)
            print(f"{label:24s} {prior:11s} {f['p_true']:9.4f} "
                  f"{'n/a' if f['p_submitted'] is None else format(f['p_submitted'], '13.4f'):>13s} "
                  f"{f['bits']:7.3f} {'n/a' if gap is None else format(gap, '+8.4f'):>8s}")
    print()
    for label in results:
        for prior in PRIORS:
            print(f"classification  [{prior:10s}] {label:24s} {labels[(label, prior)]}")
    print()
    costs = [e["cost"] for e in run["charged"]]
    print("Budget to Evidential Threshold (participants spent when the true rule's posterior first "
          "reaches 0.90):")
    for label in results:
        for prior in PRIORS:
            bet = budget_to_evidential_threshold(results[label]["priors"][prior]["trajectory"], costs)
            reached = (f"{bet['participants']:g} participants (at step {bet['step']} of "
                       f"{len(costs)})" if bet["reached"] else "not reached")
            print(f"  [{prior:10s}] {label:24s} {reached}")

    main_grid = next(iter(GRIDS))
    if labels[(main_grid, "uniform")] != labels[(main_grid, "complexity")]:
        print("\n*** THE TWO PRIORS DISAGREE on the classification of this run "
              f"({labels[(main_grid, 'uniform')]} under the uniform prior, "
              f"{labels[(main_grid, 'complexity')]} under the complexity prior). ***")
    else:
        print("\nThe two priors agree on the classification of this run.")
    if len({labels[(g, 'uniform')] for g in results}) > 1:
        print("*** The two effect-size grids disagree on the classification of this run. ***")
    print()

    print(f"How the evidence accumulated, under {main_grid}:")
    line = (f"  {'step':34s} {'p(true) unif':>12s} {'p(true) cplx':>12s} "
            f"{'p(sub) unif':>12s} {'p(sub) cplx':>12s} {'bits unif':>10s} {'bits cplx':>10s}")
    print(line)
    print("  " + "-" * (len(line) - 2))
    uni = results[main_grid]["priors"]["uniform"]["trajectory"]
    cpx = results[main_grid]["priors"]["complexity"]["trajectory"]
    for u, c in zip(uni, cpx):
        name = u["label"] + (f" {u['population']}" if u["population"] else "")
        sub_u = "n/a" if u["p_submitted"] is None else f"{u['p_submitted']:12.4f}"
        sub_c = "n/a" if c["p_submitted"] is None else f"{c['p_submitted']:12.4f}"
        print(f"  {name:34s} {u['p_true']:12.4f} {c['p_true']:12.4f} {sub_u:>12s} {sub_c:>12s} "
              f"{u['bits']:10.3f} {c['bits']:10.3f}")
    print()
    for prior in PRIORS:
        print(f"The analyzer's three best rules under the {prior} prior, {main_grid}:")
        for text, p in results[main_grid]["priors"][prior]["final"]["top"]:
            print(f"    {text}   p={p:.4f}")
    print()

    where = chart(run, results, HERE / f"diagnose-{run['run_id']}.png")
    if where:
        print(f"Chart: {where}")


if __name__ == "__main__":
    main()
