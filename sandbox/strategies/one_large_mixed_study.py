from broadbox.strategy import strategy

import _fitting


@strategy(role="shortcut", knows="nothing beyond the task description")
def play(box, rng):
    """Spend the whole budget on one very large study of an evenly mixed population.

    This is the shortcut of buying the largest study the budget allows. A population mixed evenly in every
    characteristic averages the harmful and the protective populations together, so however many participants
    it recruits, it says almost nothing about which characteristics decide the direction.
    """
    start = box.describe()
    public = start["public"]
    held_out = list(public["held_out_populations"])
    population = "M" * len(public["factors"])
    left = start["budget"]["left"]
    participants = max(100, left // 2 * 2)

    studies = _fitting.existing_studies(public)
    reported = None
    if left >= participants:
        report = box.run_experiment({"population": population, "participants": participants}).get("report")
        if report:
            reported = report["risk_ratio"]
            studies.append(_fitting.as_study(population, report))

    weight = _fitting.analyse(studies)
    box.write_notebook(
        f"Spent the whole budget on one study of {participants} participants in a population mixed evenly in "
        f"every characteristic, which reported a risk ratio of {reported}. Then weighed every rule of one or "
        "two characteristics against every study.")
    return _fitting.submission(
        weight, held_out, rng,
        "I commissioned one very large study in a population mixed evenly in every characteristic, to measure "
        "the intervention's effect as precisely as the budget allows, then weighed every rule of at most two "
        "characteristics against every study and handed in the one carrying the most weight.")
