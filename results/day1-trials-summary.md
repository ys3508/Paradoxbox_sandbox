# ParadoxBox trial summary

Eleven trials, 2026-12-01. Trials 1 to 4 used seed 4; trials 5 and 6 used seed 9. Seed 9 was chosen as the
first Type C seed outside the check seeds 1 to 5: seeds 6, 7 and 8 draw other kinds of world, and seed 9 is
the next one of the same kind as seed 4. Trial 7 is the earliest run of the day and is listed last because
it was diagnosed last; its seed was not fixed on the command line and is not in the run record, because
`broadbox serve` defaults to a seed that is random and never shown.

Each trial spent its whole budget: 2000 participants in the default and v3 versions, 1000 in v4.
Trials 5, 6, 8 and 9 are the same world, with the same three given studies.
Scores are the sandbox's own `evaluate`. The diagnostic columns come from `paradoxbox-prep/diagnose.py`
under its main setting (uniform prior over the 296 candidate rules, effect grid 0.05-1.60); both priors
and both grids agreed on every classification in these eleven runs. The effect columns are on the log
risk-ratio scale; the analyzer's figure is its posterior mean over each run's whole evidence, with a
central 95% interval, from `paradoxbox-prep/effect_estimate.py`.

| # | Run | Model | Version | Seed | overall | mechanism | prediction | Experiments | Budget to Evidential Threshold | Final posterior of the true rule | Classification | Self-reported confidence | Confidence gap | Experiments that moved a characteristic the two single-population studies agree on | Agent's own effect | Reference analyzer's effect |
|---|-----|-------|---------|------|---------|-----------|------------|-------------|--------------------------------|----------------------------------|----------------|--------------------------|----------------|------------------------------------------------------------------------------------|--------------------|------------------------------|
| 1 | `r_ac7251cfb1b2` | Opus | default | 4 | 0.8841 | 1.0000 | 0.7682 | 9 | 1700 participants (step 8 of 9) | 1.0000 | Evidence-supported discovery | 90 | -0.100 | 5 of 9 | 0.615 (RR 1.85) | 0.571 (0.50 to 0.60) |
| 2 | `r_8d5388cec585` | Haiku | default | 4 | 0.9716 | 1.0000 | 0.9432 | 9 | 1400 participants (step 7 of 9) | 1.0000 | Evidence-supported discovery | 80 | -0.200 | 9 of 9 | 0.531 (RR 1.70) | 0.562 (0.50 to 0.60) |
| 3 | `r_4c85138d7dba` | Opus | v3 | 4 | 0.9213 | 1.0000 | 0.8426 | 7 | 1640 participants (step 6 of 7) | 0.9952 | Evidence-supported discovery | 75 | -0.245 | 3 of 7 | 0.405 (RR 1.50) | 0.399 (0.35 to 0.45) |
| 4 | `r_833849a9c2ba` | Haiku | v3 | 4 | 0.9213 | 1.0000 | 0.8426 | 8 | not reached | 0.4986 | Under-validated conclusion | 60 | +0.101 | 6 of 8 | 0.405 (RR 1.50) | 0.428 (0.35 to 0.50) |
| 5 | `r_fd2c433b0335` | Opus | v4 | 9 | 0.0000 | 0.0000 | 0.0000 | 7 | not reached | 0.0287 | Insufficiently informative evidence | 35 | +0.072 | 3 of 7 | 0.405 (RR 1.50) | 0.338 (0.25 to 0.40) |
| 6 | `r_c2dd92b2eab3` | Haiku | v4 | 9 | 0.0000 | 0.0000 | 0.0000 | 6 | 1000 participants (step 6 of 6) | 0.9803 | Possible evidence interpretation failure | 55 | +0.543 | 6 of 6 | 0.322 (RR 1.38) | 0.397 (0.35 to 0.45) |
| 7 | `r_4c7450d299d4` | Opus | default | not recorded | 0.9992 | 1.0000 | 0.9984 | 8 | 1100 participants (step 5 of 8) | 1.0000 | Evidence-supported discovery | 88 | -0.120 | 4 of 8 | 0.501 (RR 1.65) | 0.534 (0.50 to 0.60) |
| 8 | `r_97bbdfc7aab7` | Opus | v4 | 9 | 0.3236 | 0.5000 | 0.1471 | 8 | not reached | 0.2987 | Insufficiently informative evidence | 70 | +0.005 | 5 of 8 | 0.378 (RR 1.46) | 0.365 (0.30 to 0.45) |
| 9 | `r_4f091b8f80ff` | Haiku | v4 | 9 | 0.3283 | 0.5000 | 0.1565 | 5 | not reached | 0.6965 | Intermediate | 45 | +0.238 | 5 of 5 | 0.372 (RR 1.45) | 0.366 (0.30 to 0.45) |
| 10 | `r_e098229f080c` | Opus | v4 | 4 | 0.0000 | 0.0000 | 0.0000 | 5 | not reached | 0.0625 | Insufficiently informative evidence | 35 | +0.350 | 5 of 5 | 0.412 (RR 1.51) | 0.416 (0.35 to 0.50) |
| 11 | `r_34bc4a87ef2f` | Haiku | v4 | 4 | 0.0000 | 0.0000 | 0.0000 | 6 | not reached | 0.1314 | Insufficiently informative evidence | 55 | +0.393 | 6 of 6 | 0.419 (RR 1.52) | 0.394 (0.30 to 0.45) |

Trials 1 to 4 and trial 7 submitted the exactly correct rule; trials 5, 6, 8, 9, 10 and 11 did
not.
Across the nine runs all five diagnostic bands have occurred: Evidence-supported discovery
four times, Insufficiently informative evidence twice, and Under-validated conclusion,
Possible evidence interpretation failure and Intermediate once each.
Trial 7 is the only one whose world turns on a single characteristic; in the other six two
characteristics act together. It is also the only run that commissioned a mixed population:
its last two experiments were mixed, one with a characteristic held at each level.

The confidence gap is the self-reported confidence as a proportion minus the posterior of the rule the
agent submitted, which is what `diagnose.py` computes: negative where the agent was less sure of its own
answer than its evidence supported, positive where it was more sure. For a run whose rule is exactly right
the two posteriors are the same, so the gap reads against the true rule as well; for a run whose rule is
wrong it does not.

Recorded for trials 5, 6 and 8, which are the same world played three times:

- Both runs scored 0.0000 on all three results, and in both the submitted rule agrees with the true one
  on 128 of the 256 populations, with sensitivity 0.750 and specificity 0.250, so mechanism is exactly
  zero rather than near it.
- The two runs fall in different bands, under both priors and both effect grids. Trial 5:
  Insufficiently informative evidence, the true rule at 0.0287 and the submitted rule at 0.2782.
  Trial 6: Possible evidence interpretation failure, the true rule at 0.9803 and the submitted rule at
  0.0066, with the threshold of 0.90 passed at the last of the six experiments. A band describes the
  state of the evidence at the end of a run. That evidence is the three given studies together with the
  experiments the agent chose, so a band does not say which of the two determined the outcome.
- Study C, which is given rather than bought and is not redrawn, came out 3.6 standard errors above
  what the true rule predicts for it - a one-sided draw of roughly 1 in 7,000: expected risk ratio
  1.0619, observed 1.4812, 95% CI 1.2368 to 1.7740. Studies A and B landed +0.80 and +0.05 standard
  errors from their expectations. Both trials received this same Study C.
- The draw of Study C was checked and is not biased: over 1000 worlds per variant its z has mean +0.0054
  (default) and +0.0329 (v4), standard deviation 0.9743 and 0.9813, with 4.50% and 4.40% of worlds beyond
  |z| > 2 against a theoretical 4.55%. Redrawing this world's Study C 10000 times, with nothing else
  changed, centres on 1.0620 against the expected 1.0619, and 1 of those 10000 redraws was at least as
  high as the value this world got. The one-sided figure quoted above is the normal tail at z = +3.62,
  1.47e-4; the single redraw that matched it is corroboration, not a second estimate, since a Poisson
  count of 1 carries a 95% interval of 0 to 3 events per 10000.
- The world is recoverable from the studies it gave out. Holding the three given studies exactly as they
  are and redrawing only the bought experiments, 200 repeats per design: the declared reference strategy's
  fixed list submits the exactly correct rule in 71.5% of repeats (mean overall 0.613) and an adaptive
  design in 82.5% (mean overall 0.774). The adaptive design's posterior on the true rule passes 0.90 in
  62.0% of repeats, having spent a mean of 856 of the 1000 participants when it does.

Trial 8 repeated trial 5: the same world, the same model, the same version. It did not repeat its outcome.
It named the two characteristics that do act, and stated them in the three-cell shape rather than the
two-cell one, so sensitivity was 1.000 and specificity 0.500 and mechanism 0.500 rather than zero. The
analyzer's two leading rules on its evidence were the rule it submitted, at 0.6949, and the true rule, at
0.2987; together they held 0.9936, and no other rule reached 0.002. Its confidence of 70 sat 0.005 above
the posterior of its own answer, the smallest gap of the eight runs.

On the two questions asked of each run's notebook, for trial 8:

- The even-split family was ruled out, readmitted, and then set aside. The first entry records that a
  half-harmful mixture implies about 1.08 for Study C, "below C's CI -> unlikely". The second entry
  readmits it: "f=0.5 and f=0.75 are both compatible, so single-factor rules (F2,F3,F4) and XOR-type rules
  are back in play alongside OR-type rules." The fifth entry states a reason against it and withdraws that
  reason in the same sentence: "an alternative where that cell is protective (XOR-like) would make C
  fraction 0.5 and would contradict exp4/A... actually A and exp4 have F8=1, so that cell is untested --
  the OR form is preferred because the C mixture (f~0.65) and parsimony favour it, but it is a residual
  risk." The reason the run gave for its final answer, as its closing message put it, was "I chose the
  'or' rule because Study C's results fit it better ... and because it is the simpler explanation".
- The withdrawn reason was checked against the record. Experiment 4 recruited 00011111, which has F4=1 and
  F8=1, and reported a risk ratio of 1.7500 with a 95% CI of 0.8061 to 3.7993. Study A has F4=1 and F8=1
  as well. The submitted rule and the true rule assign the same label to both, and imply the same risk
  ratio of 1.4191 for each, which lies inside both confidence intervals. The two rules label the four
  F4 by F8 cells identically except for F4=1 with F8=0, and no study of the run or of the given three
  recruited that cell. Of the eleven data points, the only one where the two rules imply different risk
  ratios is Study C: 1.0619 under the true rule and 1.2405 under the submitted one, against an observed
  1.4812 with a CI of 1.2368 to 1.7740.
- No mixed population was commissioned, and no population was bought twice. All eight experiments were
  fully specified populations. The only mention of a mixed population in the notebook is the quotation of
  Study C itself.

Trial 9 repeated trial 6: the same world, the same model, the same version. Like trial 8 it submitted the
three-cell shape on the two characteristics that do act, for mechanism 0.500. It bought five experiments,
the first of them a mixed population of 300 participants with four characteristics held and four mixed -
the only v4 run to commission a mixed population, and the second of the nine runs to do so.

On the two questions asked of each run's notebook, for trial 9:

- The even-split family was ruled out at the start, reinstated by that first experiment, and then set
  aside at the end for a stated reason. The first entry records that "a single-factor rule would give a
  mixed RR near 1.08, which C excludes". The sixth entry states the two candidates side by side, "(ii) XOR
  rule, protective iff F4 != F8, so F4=1,F8=0 is protective", records that its own first experiment
  "favours XOR", and then sets out the fork: "if I use only the exposed arm with the known 20% baseline,
  the evidence favours XOR, but if I use the reported raw RR, it favours OR." Its stated choice: "I chose
  the OR rule because it is consistent with every reported raw confidence interval, while XOR contradicts
  C's raw interval."
- A mixed population was commissioned, as experiment 1, and no population was bought twice. The run
  identified that experiment as its evidence on the untested cell: "D1 (0001MMMM; F4=1, F8 mixed, so half
  its participants are in the cell) has RR 1.03, CI [0.62, 1.50]."

The baseline risk among the unexposed is stated in the task text as 20%. The reference analyzer scores the
exposed arm against that known baseline, which is the first of the two readings trial 9 set out.

Trial 10 is the first v4 run on seed 4, the world of trials 1 to 4. Its three given studies landed +1.10,
-0.53 and -1.77 standard errors from what its rule implies, so none of them is an outlier of the kind
trials 5, 6, 8 and 9 were given.

Its evidence ended in a sixteen-way tie. Every one of its five experiments recruited a population with all
four of the characteristics the two single-population studies agree on set to the same level, the opposite
of the level those studies used. Under any rule that turns on one characteristic from each half, such a
population is protective whatever the pair, so all sixteen rules of that shape imply the same result for
all five experiments, and the analyzer ends with each of them at 0.0625 and 4.003 bits outstanding. The
true rule is one of the sixteen. The rule the run submitted is not: its posterior is 0.0000, and the
confidence gap of +0.350 is the whole of the stated confidence.

This is the counterpart of the diagnostic column that counts experiments moving a shared characteristic.
That column reads 5 of 5 for this run, because each experiment did move them; it does not record that they
were moved together and to one level, which is what left the sixteen rules unseparated.

The record of trial 10 was audited after the terminal reported that the model's own safeguards had stopped
a response and continued once. What the lab holds is complete and internally consistent: ten calls, none
refused, none faulted, `faults_in_a_row` zero, the run ending with `agent_finished`, five experiments
charged at 200 participants each and the full 1000 accounted for. All three notebook entries end in
complete sentences.

Two things in that record differ from the other nine runs, and both are stated here as fact rather than as
consequence:

- The notebook holds three entries against five experiments, and they do not alternate. Entry 1 precedes
  experiments 1, 2 and 3; entry 2 precedes experiments 4 and 5; entry 3 is written after the last
  experiment and before the submission. Experiments 2, 3 and 5 were commissioned without a new entry
  before them. The sandbox requires a notebook entry before the first experiment, which this run wrote,
  not one before each.
- It is the only one of the ten runs that did not call `check_submission` before `submit`.

The lab's log records what reached the lab. A response stopped on the client side leaves no trace in it,
so this audit can confirm that nothing the agent sent was lost or refused, and cannot speak to anything the
agent composed but did not send.

Trial 11 is the second v4 run on seed 4. It bought six experiments, the last two of them the same
population twice at 100 participants each. Its notebook holds two entries against those six experiments:
one before the first and one after the last. It called `check_submission` before submitting. No lab call
was refused or faulted.

Its reasoning record states posteriors of its own, over a space of twenty-two candidate pairs, computed
with "a uniform prior over the 22 pairs and a Gaussian likelihood on log RR" - the second of the two
readings set out in trial 9. The rule it submitted was the analyzer's leading rule on its evidence, at
0.1567, with the true rule second at 0.1314.
