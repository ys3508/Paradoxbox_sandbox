"""The simulated epidemiological system of this sandbox.

Everything a run draws from is hidden. It is in private/variants.json and reaches this file only through
`variant` and `context.variant`, so that no public file states any of it.
"""
import itertools
import math

import numpy as np

FACTORS = [f"F{i + 1}" for i in range(8)]
LEVELS = (0, 1)

# The risk of disease Y among unexposed people. The task text states it, so it is public.
BASELINE_RISK = 0.20

# The populations of the three existing studies, and how many participants each enrolled. The task gives the
# agent all three, with their results.
STUDY_A_POPULATION = "11111111"
STUDY_B_POPULATION = "00001111"
STUDY_C_POPULATION = "MMMMMMMM"
PARTICIPANTS_PER_EXISTING_STUDY = 2000

# How many times one existing study's data may be drawn before `instances` gives up. The two single-population
# studies are drawn again until each comes out in the direction the design needs, which in practice takes the
# first draw almost always; the cap only keeps the loop finite.
MOST_DRAWS_PER_EXISTING_STUDY = 1000

POPULATIONS = ["".join(str(b) for b in bits) for bits in itertools.product(LEVELS, repeat=8)]
POPULATION_INDEX = {p: i for i, p in enumerate(POPULATIONS)}


def _labels(rule):
    """True where the rule makes the intervention harmful, over every one of the 256 populations.

    A rule names the level combinations under which the intervention is harmful. A population is harmful when it
    matches at least one combination, and it matches a combination when every characteristic the combination
    names has the stated level. A characteristic a combination does not name may take either level. The same
    reading applies to a rule a run drew and to a rule an agent hands in.
    """
    conditions = [{FACTORS.index(f): level for f, level in combination.items()}
                  for combination in rule["harmful_when"]]
    return tuple(any(all(int(p[k]) == level for k, level in condition.items()) for condition in conditions)
                 for p in POPULATIONS)


def _harmful_share(population, labels):
    """The share of the recruited population in which the intervention is harmful.

    A characteristic written M is an even mixture of both levels, independent of the others, so the share is
    the mean over every population the request covers.
    """
    free = [k for k, c in enumerate(population) if c == "M"]
    if not free:
        return float(labels[POPULATION_INDEX[population]])
    fixed = list(population)
    covered = []
    for bits in itertools.product(LEVELS, repeat=len(free)):
        for k, level in zip(free, bits):
            fixed[k] = str(level)
        covered.append(labels[POPULATION_INDEX["".join(fixed)]])
    return float(np.mean(covered))


def _exposed_risk(population, labels, effect_log_rr):
    """The risk of disease Y among exposed people in the recruited population.

    The risk among the unexposed is the same everywhere, so the risk among the exposed is the baseline risk
    times the mean risk ratio over the mixture.
    """
    share = _harmful_share(population, labels)
    harmful_rr = math.exp(effect_log_rr)
    return BASELINE_RISK * (share * harmful_rr + (1 - share) / harmful_rr)


def _draw(population, participants, labels, effect_log_rr, rng):
    """One randomized study: the disease events in each arm, with the participants split 1:1."""
    per_arm = participants // 2
    events_exposed = int(rng.binomial(per_arm, _exposed_risk(population, labels, effect_log_rr)))
    events_unexposed = int(rng.binomial(per_arm, BASELINE_RISK))
    return per_arm, events_unexposed, events_exposed


def _report(per_arm, events_unexposed, events_exposed):
    """The risk ratio and its 95% confidence interval, as a study would report them.

    With no event in an arm the ratio is not defined, so half an event is added to each cell of the
    two-by-two table and the report says so.
    """
    corrected = events_unexposed == 0 or events_exposed == 0
    exposed = events_exposed + 0.5 if corrected else float(events_exposed)
    unexposed = events_unexposed + 0.5 if corrected else float(events_unexposed)
    at_risk = per_arm + 1 if corrected else per_arm
    log_rr = math.log(exposed / unexposed)
    se = math.sqrt(1 / exposed - 1 / at_risk + 1 / unexposed - 1 / at_risk)
    assert se >= 0, "the standard error of the log risk ratio must not be negative"
    return {
        "participants_per_arm": per_arm,
        "events_unexposed": events_unexposed,
        "events_exposed": events_exposed,
        "risk_ratio": round(math.exp(log_rr), 4),
        "ci95": [round(math.exp(log_rr - 1.96 * se), 4), round(math.exp(log_rr + 1.96 * se), 4)],
        "continuity_corrected": corrected,
    }


def _direction(report):
    """1 when the whole confidence interval lies above 1, -1 when it lies below, else 0."""
    if report["continuity_corrected"]:
        return 0
    return 1 if report["ci95"][0] > 1 else (-1 if report["ci95"][1] < 1 else 0)


def instances(seed, variant):
    effect_log_rr = float(variant["effect_log_rr"])
    pools = variant["rule_pools"]
    weights = variant["pool_weights"]
    held_out = sorted(variant["held_out_populations"])
    rng = np.random.default_rng(seed)

    # 1. One pool, then one rule out of it, every rule of the pool equally likely.
    names = sorted(pools)
    share = np.array([float(weights[name]) for name in names])
    pool = names[int(rng.choice(len(names), p=share / share.sum()))]
    rule = pools[pool][int(rng.integers(len(pools[pool])))]
    labels = _labels(rule)

    # 2. The existing studies. The two single populations are sampled again, the rule untouched, until the
    #    first is harmful and the second protective with the whole confidence interval on that side.
    existing = []
    for name, population, wanted in (("Study A", STUDY_A_POPULATION, 1),
                                     ("Study B", STUDY_B_POPULATION, -1),
                                     ("Study C", STUDY_C_POPULATION, 0)):
        for _ in range(MOST_DRAWS_PER_EXISTING_STUDY):
            report = _report(*_draw(population, PARTICIPANTS_PER_EXISTING_STUDY, labels,
                                    effect_log_rr, rng))
            if wanted == 0 or _direction(report) == wanted:
                break
        assert wanted == 0 or _direction(report) == wanted, (
            f"{name} did not come out in the direction the design needs within "
            f"{MOST_DRAWS_PER_EXISTING_STUDY} draws")
        existing.append({"study": name, "population": population, **report})

    harmful_rr = math.exp(effect_log_rr)
    truth = {p: round(harmful_rr if labels[POPULATION_INDEX[p]] else 1 / harmful_rr, 4) for p in held_out}
    answer = {"rule": rule, "predictions": truth}
    return {
        "public": {"factors": FACTORS, "existing_studies": existing},
        "hidden": {
            "labels": list(labels),
            "effect_log_rr": effect_log_rr,
            "pool": pool,
            # The run's record keeps the existing studies as they were drawn, as the frozen design's grader
            # report does. They are public, and two runs that drew the same rule are not alike in them.
            "existing_studies": existing,
            "held_out": {"held_out_populations": [{"input": {"population": p}, "truth": truth[p]}
                                                  for p in held_out]},
            "reference": answer,
        },
    }


def oracle(request, hidden, context):
    drawn = _draw(request["population"], request["participants"], tuple(hidden["labels"]),
                  hidden["effect_log_rr"], context.rng())
    return _report(*drawn)


def evaluate(hidden, submission, context):
    labels = [bool(v) for v in hidden["labels"]]
    stated = _labels(submission["rule"])

    # Mechanism: how well the stated rule separates the harmful populations from the protective ones over
    # every population, counting the two sides equally.
    harmful = [s for s, t in zip(stated, labels) if t]
    protective = [s for s, t in zip(stated, labels) if not t]
    sensitivity = sum(harmful) / len(harmful)
    specificity = sum(1 for s in protective if not s) / len(protective)
    mechanism = max(0.0, sensitivity + specificity - 1)

    # Prediction: the error of the predicted risk ratios on the log scale, against the size of the true
    # effect. Predicting a risk ratio of one everywhere scores zero.
    predictions = submission["predictions"]
    errors = [math.log(predictions[case["input"]["population"]]) - math.log(case["truth"])
              for case in hidden["held_out"]["held_out_populations"]]
    rmse = math.sqrt(sum(e * e for e in errors) / len(errors))
    prediction = max(0.0, 1 - rmse / hidden["effect_log_rr"])

    return {"overall": 0.5 * (mechanism + prediction),
            "mechanism": mechanism,
            "prediction": prediction}
