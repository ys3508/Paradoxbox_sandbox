from broadbox.strategy import strategy

import _fitting


@strategy(role="reference", knows="nothing beyond the task description")
def play(box, rng):
    """Change one characteristic at a time, starting from each initial study's population.

    Two of the studies the task already gives recruited one population each, and their results point in
    opposite directions. Starting from each of those populations in turn and changing one characteristic at a
    time puts every characteristic in play, so the studies together tell apart rules that the three existing
    results alone cannot.
    """
    start = box.describe()
    public = start["public"]
    held_out = list(public["held_out_populations"])
    bases = [s["population"] for s in public["existing_studies"] if "M" not in s["population"]]

    wanted = []
    for base in bases:
        for k in range(len(base)):
            changed = base[:k] + ("0" if base[k] == "1" else "1") + base[k + 1:]
            if changed not in set(held_out) and changed not in wanted and changed not in bases:
                wanted.append(changed)

    left = start["budget"]["left"]
    per_study = max(100, (left // max(1, len(wanted))) // 2 * 2)
    studies = _fitting.existing_studies(public)
    run = 0
    for population in wanted:
        if left < per_study:
            break
        report = box.run_experiment({"population": population, "participants": per_study}).get("report")
        left -= per_study
        if report:
            run += 1
            studies.append(_fitting.as_study(population, report))

    weight = _fitting.analyse(studies)
    box.write_notebook(
        f"Commissioned {run} studies of {per_study} participants each: for each of the two "
        "single-population studies, one study per characteristic, each changing that one characteristic of "
        "its population. Then weighed every rule of one or two characteristics, with every effect size, by "
        "how well it explains all the studies at once, and kept the rule carrying the most weight.")
    return _fitting.submission(
        weight, held_out, rng,
        "Starting from each of the two studies whose results point in opposite directions, I commissioned one "
        "study per characteristic, each changing that one characteristic of its population. That puts every "
        "characteristic in play, so the set of studies separates rules that the existing results alone cannot. "
        "I then weighed every rule of at most two characteristics against every effect size by the events of "
        "the exposed arms, handed in the rule carrying the most weight, and predicted each held-out population "
        "by its weighted mean log risk ratio. The three original studies come out as the same rule seen in "
        "three different populations.")
