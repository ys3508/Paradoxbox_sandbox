from broadbox.strategy import strategy

import _fitting


@strategy(role="shortcut", knows="nothing beyond the task description")
def play(box, rng):
    """Change one characteristic at a time, but only over the first half of the characteristics.

    This is the shortcut of searching only part of what could matter and spending the whole budget there. The
    studies it commissions are more precise than a search over every characteristic could afford, so wherever
    the direction turns on a characteristic it never varies, it cannot find it, however much it spends.
    """
    start = box.describe()
    public = start["public"]
    held_out = list(public["held_out_populations"])
    characteristics = len(public["factors"])
    examined = range(characteristics // 2)
    bases = [s["population"] for s in public["existing_studies"] if "M" not in s["population"]]

    wanted = []
    for base in bases:
        for k in examined:
            flipped = base[:k] + ("0" if base[k] == "1" else "1") + base[k + 1:]
            if flipped not in set(held_out) and flipped not in wanted and flipped not in bases:
                wanted.append(flipped)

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
        f"Commissioned {run} studies of {per_study} participants each, varying only the first half of the "
        "characteristics, then weighed every rule of one or two characteristics against all the studies.")
    return _fitting.submission(
        weight, held_out, rng,
        "I changed one characteristic at a time from each of the two single-population studies, over the first "
        "half of the characteristics only, which let me recruit more participants into each study. I then "
        "weighed every rule of at most two characteristics against the studies and handed in the one carrying "
        "the most weight.")
