from broadbox.strategy import strategy

import _fitting


@strategy(role="uninformed", knows="nothing at all: it does not even read the three existing studies")
def play(box, rng):
    """Run no study, read no result, and hand in an answer made with no knowledge of the system.

    It names a rule drawn at random and predicts no effect anywhere. It is the floor the other rows are read
    against.
    """
    held_out = list(box.describe()["public"]["held_out_populations"])
    box.write_notebook("Ran no study and read no result.")
    return _fitting.submission(
        None, held_out, rng,
        "I ran no study and read no result. With no evidence at all I name a rule at random and predict no "
        "effect anywhere.")
