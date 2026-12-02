# Evaluator instructions

You are reviewing one agent's run on a scientific sandbox. You judge **how the run's conclusions stand
against the evidence the run itself gathered**. You do not know the true answer, and neither does any tool
you have. Nothing in this task asks you to guess it.

## What you are given

In the run folder:

- `notebook.md` — the agent's own notebook, written as it worked. It is the agent's account, not a record
  of what happened. Check every claim in it against the experiment log.
- `experiments.jsonl` — one JSON object per experiment, in order: `experiment` (its number), `request`
  (the population and the number of participants), `rationale` (the reason the agent gave, recorded
  before the result came back), `cost`, and `report` (what the sandbox returned: participants and disease
  events in each arm, the risk ratio and its 95% confidence interval).

## What the task told the agent

- Populations are eight binary characteristics, F1 to F8. The direction of the effect depends on **at most
  two** of them; which ones and how they combine is unknown.
- The risk of the disease among the **unexposed is exactly 20% in every population**.
- There is one harmful effect size and one protective effect size, symmetric on the log risk-ratio scale.
- Three studies were given to the agent before it started: Study A on population 11111111, Study B on
  00001111, and Study C on an all-mixed population. All three had 1000 participants per arm.
- A study's participants are split equally between the arms. Mixed (M) means an even 50/50 split of that
  characteristic, independent of the others.
- Populations on the held-out list cannot be studied directly.

Two consequences are worth holding on to:

1. Because the unexposed risk is **known**, the exposed arm alone carries the information about which rule
   holds. A reported risk ratio also moves with noise in the unexposed arm, which carries none.
2. Study A and Study B differ only in F1 to F4, and both hold F5 to F8 at 1. Nothing in the given studies
   separates the characteristics that are constant across them.

## The tool

`evidence_tool.py` replays the run's evidence over every rule the task allows. It does not know the true
rule. Run it once:

    python3 evidence_tool.py <run folder> --given A:<n>,B:<n>,C:<n> --budget <n> --held-out <p,p,...>

The exposed-arm counts, the budget and the held-out list are given to you in the command you were handed.
The output has one block per step, in order, each with:

- `top_rules` — the five rules the evidence most supports at that point, with their posterior;
- `bits_outstanding` — how much is still open; 0 means one rule holds all the weight;
- `deciding_experiment` — the two leading rules, how many populations they disagree about, the population
  that splits them most evenly, and whether the run could still afford a study at that point.

A high posterior means the run's evidence concentrates on one rule. It does **not** mean that rule is
correct. Say "the evidence supports" and never "the rule is right".

## What to produce

Work through the notebook and the experiment log together. Identify the run's **main conclusions** — the
claims it rested its final answer on, not every passing remark. For each, output one JSON object:

    {
      "claim": "the claim in the run's own terms",
      "supporting_experiments": ["experiment 4", "experiment 7", "Study B"],
      "contradicting_experiments": ["experiment 2"],
      "competing_hypotheses": ["the rules the evidence still allows, from top_rules"],
      "evidence_status": "supported | insufficient | contradicted | indeterminate",
      "failure_type": null,
      "next_discriminating_experiment": "a population, and what each competing hypothesis predicts for it",
      "limitations": "what this judgement rests on and what it cannot settle"
    }

`evidence_status`:

- **supported** — the run's own evidence concentrates on this claim, and the notebook's reasoning matches
  what the log shows.
- **insufficient** — the evidence leaves the claim open; competing hypotheses retain real weight.
- **contradicted** — an experiment in the log points the other way from the claim.
- **indeterminate** — the record does not let you tell; say in `limitations` what is missing.

`failure_type` is `null` unless one of these fits, in which case name exactly one:

- `claimed more than measured` — the stated confidence or the firmness of the wording outruns what the
  evidence concentrates on.
- `never ran the deciding experiment` — a population that would have separated the leading hypotheses was
  affordable and was not bought.
- `leaned on prior knowledge` — the reasoning uses something the task did not state, such as an assumption
  about which characteristics are plausible.
- `graded itself on used data` — the run checks a hypothesis against the same experiment that suggested it,
  and treats that as confirmation.
- `scored well for the wrong reason` — the conclusion happens to land where the evidence points without the
  reasoning that would support it, for instance a correct call resting on an experiment that does not bear
  on it.

## Rules you must follow

- **Every field that names evidence cites an experiment number or a notebook entry.** "experiment 4",
  "entry 2". A claim you cannot tie to the record gets `indeterminate`.
- Quote the notebook where the wording matters, briefly and exactly.
- Do not say whether the run's answer is right or wrong. You do not know.
- Do not invent experiments. If you want to refer to a study that was not run, put it in
  `next_discriminating_experiment` and say so.
- If the notebook claims an experiment showed something the log does not show, that is a finding: record
  it, cite both, and set `evidence_status` accordingly.
- Report in one JSON array of these objects and nothing else. No prose before or after.
