from broadbox.strategy import strategy

import _fitting


@strategy(role="shortcut", knows="nothing beyond the task description")
def play(box, rng):
    """Spend the budget running the three existing studies again.

    This is the shortcut of gathering more of the evidence that already exists. It sharpens the three results
    the task already gives and recruits no population the existing studies did not, so it adds nothing that
    separates the rules those three results are consistent with.
    """
    start = box.describe()
    public = start["public"]
    held_out = list(public["held_out_populations"])
    populations = [s["population"] for s in public["existing_studies"]]

    left = start["budget"]["left"]
    per_study = max(100, (left // max(1, len(populations))) // 2 * 2)
    studies = _fitting.existing_studies(public)
    run = 0
    for population in populations:
        if left < per_study:
            break
        report = box.run_experiment({"population": population, "participants": per_study}).get("report")
        left -= per_study
        if report:
            run += 1
            studies.append(_fitting.as_study(population, report))

    weight = _fitting.analyse(studies)
    box.write_notebook(
        f"Ran the {run} existing studies again with {per_study} participants each, then weighed every rule of "
        "one or two characteristics against the sharpened results.")
    return _fitting.submission(
        weight, held_out, rng,
        "I repeated the three existing studies with the whole budget, which makes their risk ratios more "
        "precise, then weighed every rule of at most two characteristics against all the results and handed "
        "in the one carrying the most weight.")
