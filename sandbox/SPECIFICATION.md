# Specification: ParadoxBox
Authors: Yeque Sun

## 1. What should the agent discover?
Question: The hidden conditions and interactions that cause the direction of an intervention's effect to reverse
across populations, and the intervention's effect in previously unstudied populations.
Hints given to the agent: "All potentially relevant characteristics are listed."; "The direction of the
intervention effect depends on no more than two of them."; "The risk of disease Y among unexposed people is 20% in
every population."; "The intervention has one harmful effect size and one protective effect size. Each is the same
in every population where it applies, and the two are symmetric on the log risk-ratio scale (harmful risk
ratio = 1 / protective risk ratio). Their exact magnitudes are unknown."

## 2. What system will it investigate, and what stays hidden?
The system: A simulated epidemiological system: intervention X and disease outcome Y. Populations are described by
eight coded binary characteristics (F1-F8). The rules are invented; names are coded so the agent cannot use
background knowledge.
Oracle (where the feedback comes from): rules we wrote
The hidden system is: invented, modelled on a real field
The hidden system is (v3): invented, modelled on a real field. The same as the default except for one hidden
setting that makes the effects smaller and the evidence noisier; its value is recorded in the hidden notes.
The hidden system is (v4): invented, modelled on a real field. Exactly what v3 draws, that hidden setting
included; the two versions are alike apart from the budget below.
The agent is told it is: an abstract description
Hidden information
- The agent knows from the start: three existing studies with contradictory findings. Study A and Study B each
  recruited one specific population; Study C recruited a mixed population in which every characteristic is
  split evenly. For each study: the population, participants and events per arm, the risk ratio and its
  confidence interval. Also the four facts under Hints, and the list of 24 held-out populations it must
  predict but cannot study directly.
- It learns only by experiment: how the effect changes across population conditions.
- It is never shown: which characteristics matter and how they combine; any direct result for a held-out
  population; which type of world it is in. The agent is not told the effect size directly; it can estimate
  it from the existing studies and the hints.
- Where else this exists: nowhere. The system and its rules were invented for this sandbox, and each hidden
  world is drawn from a seed.
What a well-read agent could guess with no experiments: The three existing studies alone are consistent with
many rules, so an ideal analyst who runs no new experiment picks the exact rule in about 4 to 5% of worlds.
(drafted by the assistant, confirmed)

## 3. What experiments can it run?
One experiment: a new randomized study. For each characteristic the agent chooses 0, 1, or M (Mixed, an even
50/50 split, independent of the other characteristics), and an even number of participants, at least 100.
Allocation is always 1:1. Back come participants and disease events in each arm, the risk ratio and its 95%
confidence interval. No subgroup or individual-level results. Zero events in an arm: counts are returned as
they are; the risk ratio uses a 0.5 continuity correction and is flagged in the report. Refused at no charge:
an odd, non-integer or below-100 size; a request above the remaining budget; a fully specified population on
the held-out list (a Mixed study that includes it is allowed).
Example (invented numbers; only the form matters): | population 11M01111, 200 participants | exposed: 100 participants, 27 events; unexposed: 100 participants, 20 events; risk ratio 1.35, 95% CI 0.81 to 2.24 |
Results before the final answer: yes, after each experiment
Budget (default): 2000 participants in total. The agent decides which populations to study, how many
participants to allocate, and when to stop.
Budget (small): 1000 participants in total, with everything else the same.
Budget (v3): 2000 participants in total, as in the default version.
Budget (v4): 1000 participants in total, as in the small version, with everything else as in v3.

## 4. What should it submit?
Final submission: (1) the rule: 1-2 characteristics, and the level combinations under which the intervention is
harmful; compared with the truth. (2) a predicted risk ratio for each held-out population: one positive
number per population, sensible range 0.1 to 10; compared with the truth. (3) confidence that the rule is
exactly correct, 0 to 100; diagnostic only, not scored. (4) reasoning, including how it explains the three
original studies; read by reviewers.

## 5. How will we evaluate success?
Held-out cases: told to the agent, 24 fully specified populations per world. What is new: the agent can never
commission a study of exactly that population.
Evaluation: (1) overall: the mean of the mechanism and the prediction result, 50% each; higher is better; the
main evidence that the agent learned something. The two parts are strongly correlated (r = 0.98 on the
reference analyzer); they are reported separately but not claimed to measure independent abilities.
(2) mechanism: the submitted rule is expanded to all 256 population profiles; score = max(0, sensitivity +
specificity - 1), with harmful as positive; higher is better. An all-harmful or all-protective rule scores 0;
an inverted rule scores 0. (3) prediction: max(0, 1 - RMSE of log RR / true |log RR|) over the 24 held-out
populations; higher is better. Predicting RR 1 everywhere scores 0. In some worlds an approach that leaves
some characteristics unexamined scores as high as the reference, because the characteristics that matter
happen to be among those it examined. Single-run scores therefore vary between worlds; agents should be
compared over several runs. The largest difference in the overall score I would still call noise: 0.05
Shortcuts: averaging the existing studies; repeating them; one large mixed study; investigating only some of
the characteristics.

## 6. How do we know the sandbox works?
Why the experiments are informative: The three initial studies are consistent with many candidate rules, so
their results alone cannot identify which characteristics matter. Follow-up studies in chosen populations can
separate the competing rules. A scripted reference strategy, changing one characteristic at a time starting
from each initial study's population, recovers the rule within budget; adaptive designs need fewer
participants.
