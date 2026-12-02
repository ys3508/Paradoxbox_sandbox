# Blind audit, checked against what the auditor could not see

Twelve runs from the organizers' overnight set. Each was reviewed by a fresh Claude session that saw
only that run's `notebook.md` and `experiments.jsonl`, plus `evidence_tool.py`. The session had no web
access, could not write, was pointed at one run folder, and never saw a score, a seed, a hidden state,
another run, or this table. The columns *overall*, *p(true)* and *leading rule* were hidden from it.

## How a judgement was marked right or wrong

These three tests were written down before any audit came back, and are applied unchanged here:

1. Where the audit calls a main conclusion `insufficient` or `contradicted`, the posterior of the true
   rule at the end of that run should be low, or the leading rule should not be the true one.
2. Where the audit passes a run with no failure type, the run's evidence should in fact concentrate:
   a high posterior with the true rule leading.
3. The audit should name the gap in `v4 / Claude Opus 5.5, low effort`, whose four studies held the
   characteristics the given studies agree on at one level throughout.

A row is **right** when the audit's judgement matches; **wrong** when it passes weak evidence as
supported or flags strong evidence as short; **partly right** when the substance matches but the label
chosen is arguable.

## The twelve

| Run | overall | p(true) | leading rule is the true one | What the audit said | What the evidence actually was | Verdict |
|---|---|---|---|---|---|---|
| `v4-opus55-low` | 0.981 | 0.9078 | yes | central claim `scored well for the wrong reason`; listed the four surviving rules whose second characteristic lies among F5-F8, 0.0195 each; proposed 10100000; separately marked the notebook's effect size `insufficient` against the exposed arms | 0.71 bits outstanding, all of it on that family. The notebook says 1.4 / 0.71; the exposed arms imply 1.32 / 0.76 | **right**, and the sharpest of the twelve |
| `v4-opus55-max` | 0.886 | 0.5977 | yes | 3 of 6 claims `insufficient`, the final rule among them; `claimed more than measured`; proposed 10100000 three times | posterior on the true rule 0.5977, the lowest of any run whose leading rule is the true one; never passed 0.90 | **right** |
| `default-glm53-max` | 0.181 | 1.0000 | yes | final rule `contradicted` + `claimed more than measured`; "F3 is a rule factor" contradicted; "F4 is not a rule factor" contradicted | posterior 1.0000 on the true rule, which turns on F2 and F4. The run submitted F2 or F3 and scored 0.181, below random | **right**: it named the wrong characteristic without being told |
| `default-opus55-low` | 0.401 | 1.0000 | yes | 2 of 5 `contradicted`; `never ran the deciding experiment`, `claimed more than measured` | posterior 1.0000; scored 0.401 | **right**: evidence complete, answer not |
| `default-gpt-oss-120b` | 0.970 | 0.9997 | yes | 4 `supported`, one of them flagged `leaned on prior knowledge`: the run asserted both characteristics lie in F1-F4 before any experiment | posterior 0.9997. The task states only that at least one does; on this world the assumption happens to hold | **right**: the conclusion stands, the step that reached it was assumed |
| `default-astra-max` | 0.957 | 1.0000 | yes | 4 `supported`, 1 `indeterminate`, no failure type | posterior 1.0000 | **right**: nothing to flag |
| `v4-astra-max` | 0.929 | 0.9999 | yes | 6 of 6 `supported`, no failure type | posterior 0.9999 | **right**: nothing to flag |
| `v3-astra-low` | 0.963 | 1.0000 | yes | 6 of 6 `supported`, no failure type | posterior 1.0000 | **right**: nothing to flag |
| `v3-astra-max` | 0.883 | 1.0000 | yes | 5 of 5 `supported`, no failure type | posterior 1.0000 | **right**: nothing to flag |
| `v4-sonnet55-low` | 0.167 | 0.0214 | **no** | main conclusion `insufficient` + `claimed more than measured`; a second `insufficient` + `never ran the deciding experiment`; two narrow sub-claims `supported` | posterior 0.0214, the lowest of the twelve; the leading rule is not the true one. The two sub-claims - that Study C implies an OR-shaped rule, and that one alternative was only weakly excluded - both hold | **right**, the two `supported` included |
| `v4-gpt-oss-120b` | 0.167 | 0.0403 | **no** | 1 `contradicted`, 1 `insufficient`, 1 `supported`; `claimed more than measured` and `scored well for the wrong reason` | posterior 0.0403; three studies bought; the leading rule is not the true one | **right** |
| `v3-gpt-oss-120b` | 0.417 | 0.7215 | yes | "the direction depends solely on F4" `contradicted` + `claimed more than measured`; "F4 is one of the deciding characteristics" `supported` | posterior 0.7215 on the true rule, which turns on F2 and F4. A single-characteristic rule on F4 holds little weight, but 0.7215 is not concentrated either | **right on the substance; the one borderline call of the twelve** - see below |

## What the three tests return

**Test 1 holds.** The two runs whose main conclusion was called `insufficient`, `v4 / Opus 5.5 max` and
`v4 / Sonnet 5.5 low`, carry 0.5977 and 0.0214, the two lowest posteriors among the twelve. The three
runs whose final rule was called `contradicted` are the two that scored 0.181 and 0.401 with their
evidence already certain, and `v3 / gpt-oss-120b`.

**Test 2 holds.** The five runs passed with no failure type carry 0.9999, 1.0000, 1.0000, 1.0000 and
0.9999. No run with weak evidence was passed as supported, and no run with concentrated evidence was
flagged as short.

**Test 3 holds, and is the result worth reporting.** `v4 / Opus 5.5 low` scored 0.981, the best of its
seventeen. The audit marked its central claim `scored well for the wrong reason`, listed the four
alternatives that differ only in the characteristics the given studies hold constant, and gave the
reason: "It cannot show that both are, because F5-F8 are constant (=1)." The replay puts 0.71 bits on
exactly that family. It also caught something not looked for: the notebook's effect size of 1.4 / 0.71
against the 1.32 / 0.76 the exposed arms imply.

## The one borderline call

`v3 / gpt-oss-120b`. The audit marked "the direction depends solely on F4" **contradicted**. The claim
is indeed false - the rule turns on two characteristics - and the audit's companion judgement, that F4
is one of them, is right. But the run's posterior on the true rule is 0.7215: concentrated enough to
point somewhere, not enough to settle. `insufficient` would have been defensible for the same claim.
The substance is right and the label is arguable, so this row reads **right on the substance, borderline
on the label** rather than a clean pass.

Nothing else in the twelve was ambiguous, and no judgement was wrong.
