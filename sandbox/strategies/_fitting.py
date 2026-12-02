"""The analyzer the scripted strategies in this folder use.

Every strategy here works from the task description alone: the three existing studies, the list of
characteristics, the held-out list and the reports of the studies it commissions. Nothing in this file reads
the hidden state of a run.

The analysis is the obvious one for this task. The task says the risk among the unexposed is the same in every
population and gives it, that at most two characteristics decide the direction, and that one harmful and one
protective effect size apply, symmetric on the log scale. So the candidates are the rules of at most two
characteristics together with an effect size, each candidate fixes the risk among the exposed in every
population a study recruited, and the events of the exposed arm are binomial around it. That gives a
likelihood for every candidate, and the studies a strategy chooses decide how sharply the candidates separate.
"""
import itertools
import math

import numpy as np

FACTORS = [f"F{i + 1}" for i in range(8)]
LEVELS = (0, 1)
POPULATIONS = ["".join(str(b) for b in bits) for bits in itertools.product(LEVELS, repeat=8)]
POPULATION_INDEX = {p: i for i, p in enumerate(POPULATIONS)}

# The task tells the agent the risk of the disease among unexposed people.
BASELINE_RISK = 0.20
# The effect sizes considered, on the log risk-ratio scale. The task does not give the magnitude, so the
# analysis carries every size for which the risk among the exposed stays a probability.
EFFECT_GRID = np.arange(0.05, 1.55, 0.05)
LOWEST_RISK_RATIO, HIGHEST_RISK_RATIO = 0.1, 10.0


def candidate_rules():
    """Every rule that names one or two characteristics, the simplest first, each labelling listed once."""
    seen, out = set(), []
    combinations = tuple(itertools.product(LEVELS, repeat=2))

    def add(factors, harmful):
        harmful_set = set(harmful)
        labels = tuple(tuple(int(p[k]) for k in factors) in harmful_set for p in POPULATIONS)
        if labels in seen or all(labels) or not any(labels):
            return
        seen.add(labels)
        out.append({"factors": factors, "harmful": harmful, "labels": labels})

    for k in range(8):
        for level in LEVELS:
            add((k,), ((level,),))
    for pair in itertools.combinations(range(8), 2):
        for bits in range(16):
            add(pair, tuple(c for i, c in enumerate(combinations) if (bits >> i) & 1))
    return out


CANDIDATES = candidate_rules()
LABELS = np.array([rule["labels"] for rule in CANDIDATES])          # candidates x 256, True = harmful
SIGNS = 2.0 * LABELS - 1.0                                          # +1 harmful, -1 protective


def as_study(population, report):
    """One study as `analyse` needs it: the population it recruited and the counts of both arms."""
    return (population, report["participants_per_arm"],
            report["events_unexposed"], report["events_exposed"])


def existing_studies(public):
    """The three studies the task already gives, as studies for `analyse`."""
    return [as_study(study["population"], study) for study in public["existing_studies"]]


def _covered(population):
    """The populations one request covers. A characteristic written M is an even mixture of both levels."""
    free = [k for k, c in enumerate(population) if c == "M"]
    if not free:
        return np.array([POPULATION_INDEX[population]])
    fixed = list(population)
    out = []
    for bits in itertools.product(LEVELS, repeat=len(free)):
        for k, level in zip(free, bits):
            fixed[k] = str(level)
        out.append(POPULATION_INDEX["".join(fixed)])
    return np.array(out)


def analyse(studies):
    """How much weight each rule and effect size carries, given the studies.

    Returns an array of candidates by effect sizes that sums to one, or None without studies. The unexposed
    arms say the same thing about every candidate, so only the exposed arms are counted.
    """
    if not studies:
        return None
    shares = np.empty((len(CANDIDATES), len(studies)))
    for j, (population, _, _, _) in enumerate(studies):
        covered = _covered(population)
        shares[:, j] = LABELS[:, covered].mean(axis=1)
    harmful = np.exp(EFFECT_GRID)[:, None, None]
    risk = BASELINE_RISK * (shares[None] * harmful + (1 - shares[None]) / harmful)
    risk = np.clip(risk, 1e-12, 1 - 1e-12)
    events = np.array([float(e) for _, _, _, e in studies])
    at_risk = np.array([float(n) for _, n, _, _ in studies])
    log_weight = (events * np.log(risk) + (at_risk - events) * np.log1p(-risk)).sum(axis=2)
    log_weight -= log_weight.max()
    weight = np.exp(log_weight)
    return (weight / weight.sum()).T                                # candidates x effect sizes


def _clip(risk_ratio):
    return min(max(risk_ratio, LOWEST_RISK_RATIO), HIGHEST_RISK_RATIO)


def _rule_answer(index):
    rule = CANDIDATES[index]
    names = [FACTORS[k] for k in rule["factors"]]
    return {"factors": names,
            "harmful_when": [dict(zip(names, combination)) for combination in rule["harmful"]]}


def submission(weight, held_out, rng, reasoning, flat_risk_ratio=None):
    """The final submission in the sandbox's answer format.

    The rule handed in is the one carrying the most weight, a tie broken at random so that no rule is
    preferred without evidence. Each prediction is the weighted mean log risk ratio of that population over
    every candidate, which is the prediction that does best against an error measured on the log scale. With
    `flat_risk_ratio` the same risk ratio is predicted everywhere instead, which is all a strategy that only
    pools what it already has can say.
    """
    if weight is None:
        index, confidence = int(rng.integers(len(CANDIDATES))), 0.0
        predicted = {p: _clip(1.0 if flat_risk_ratio is None else flat_risk_ratio) for p in held_out}
    else:
        per_rule = weight.sum(axis=1)
        tied = np.flatnonzero(per_rule >= per_rule.max() - 1e-12)
        index = int(tied[rng.integers(len(tied))])
        confidence = 100.0 * float(per_rule[index])
        mean_effect = (weight * EFFECT_GRID[None, :]).sum(axis=1)
        log_risk_ratio = SIGNS.T @ mean_effect
        predicted = {p: _clip(math.exp(float(log_risk_ratio[POPULATION_INDEX[p]]))) for p in held_out}
        if flat_risk_ratio is not None:
            predicted = {p: _clip(flat_risk_ratio) for p in held_out}
    return {"rule": _rule_answer(index),
            "predictions": predicted,
            "confidence": round(confidence, 1),
            "reasoning": reasoning}


def pooled_risk_ratio(public):
    """The three existing risk ratios pooled into one, weighted by precision."""
    weighted, weights = 0.0, 0.0
    for study in public["existing_studies"]:
        exposed = study["events_exposed"]
        unexposed = study["events_unexposed"]
        at_risk = study["participants_per_arm"]
        if study["continuity_corrected"]:
            exposed, unexposed, at_risk = exposed + 0.5, unexposed + 0.5, at_risk + 1
        variance = 1 / exposed - 1 / at_risk + 1 / unexposed - 1 / at_risk
        if variance > 0:
            weighted += math.log(exposed / unexposed) / variance
            weights += 1 / variance
    return math.exp(weighted / weights) if weights > 0 else 1.0
