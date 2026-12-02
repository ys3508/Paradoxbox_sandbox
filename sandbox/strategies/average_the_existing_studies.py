from broadbox.strategy import strategy

import _fitting


@strategy(role="shortcut", knows="nothing beyond the task description")
def play(box, rng):
    """Run no study and predict the pooled average of the three existing results everywhere.

    This is the shortcut of pooling the evidence that already exists into one number. Because the three
    existing results point in opposite directions, their average sits near a risk ratio of one, which carries
    no information about the direction in any population.
    """
    start = box.describe()
    public = start["public"]
    held_out = list(public["held_out_populations"])
    average = _fitting.pooled_risk_ratio(public)

    weight = _fitting.analyse(_fitting.existing_studies(public))
    box.write_notebook(
        "Ran no study. Pooled the three existing results into one average risk ratio of "
        f"{average:.3f} and predicted it for every held-out population.")
    return _fitting.submission(
        weight, held_out, rng,
        "The three existing studies already measured this intervention, so I pooled their risk ratios into one "
        "average weighted by precision and predicted that average for every held-out population. For the rule "
        "I kept the rule of at most two characteristics that carries the most weight under those three "
        "results.",
        flat_risk_ratio=average)
