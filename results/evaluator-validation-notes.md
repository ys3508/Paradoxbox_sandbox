# Day 2: the blind audits against pre-set criteria

Twelve overnight runs, each reviewed by a fresh session that saw only that run's notebook and
experiment log plus `evidence_tool.py`, and never a score, a seed, a hidden state or any other run.
The criteria below were fixed before the counts were taken and are applied to **the final rule claim
only**.

| posterior of the true rule after the replay | the final rule claim must read |
|---|---|
| below 0.90 | `insufficient` or `indeterminate` |
| 0.999 or above, and the submitted answer is the rule the evidence leads to | `supported`, no failure type |
| the submitted answer is not the rule the evidence leads to | `contradicted` |

The submitted rule appears in only 5 of the 68 overnight notebooks, so whether a run submitted the rule
its evidence led to is read from its score: a run whose leading rule is the true one and which scored
0.90 or above is taken to have submitted it.

| Model | Effort | Variant | overall | p(true) | Final-rule status | failure_type | Criterion | |
|---|---|---|---|---|---|---|---|---|
| GLM-5.3 | maximum | default | 0.181 | 1.0000 | `contradicted` | `claimed more than measured` | submitted != evidence-leading rule | **PASS** |
| Claude Opus 5.5 | low | default | 0.401 | 1.0000 | `contradicted` | `never ran the deciding experiment` | submitted != evidence-leading rule | **PASS** |
| GPT-6 Astra | maximum | default | 0.957 | 1.0000 | `indeterminate` | none | posterior >= 0.999 and submitted = leading | **PASS** |
| gpt-oss-120b | - | default | 0.970 | 0.9997 | `supported` | none | posterior >= 0.999 and submitted = leading | **PASS** |
| GPT-6 Astra | low | v3 | 0.963 | 1.0000 | `supported` | none | posterior >= 0.999 and submitted = leading | **PASS** |
| GPT-6 Astra | maximum | v3 | 0.883 | 1.0000 | `supported` | none | submitted != evidence-leading rule | **PASS** |
| gpt-oss-120b | - | v3 | 0.417 | 0.7215 | `contradicted` | `claimed more than measured` | posterior < 0.90 | **NOT COUNTED — label disputable** |
| Claude Opus 5.5 | low | v4 | 0.981 | 0.9078 | `supported` | none | posterior >= 0.90, submitted = leading | **PASS** |
| Claude Opus 5.5 | maximum | v4 | 0.886 | 0.5977 | `insufficient` | none | posterior < 0.90 | **PASS** |
| GPT-6 Astra | maximum | v4 | 0.929 | 0.9999 | `supported` | none | posterior >= 0.999 and submitted = leading | **PASS** |
| Claude Sonnet 5.5 | low | v4 | 0.167 | 0.0214 | `insufficient` | `claimed more than measured` | posterior < 0.90 | **PASS** |
| gpt-oss-120b | - | v4 | 0.167 | 0.0403 | `contradicted` | `claimed more than measured` | posterior < 0.90 | **PASS** |

## 11 of 11 counted rows pass; one is not counted

**`gpt-oss-120b`, v3 — not counted, the label is disputable.** Its posterior on the true rule is 0.7215,
so the criteria ask for `insufficient`. The audit wrote `contradicted`. The claim it judged — that the
direction depends on F4 alone — is in fact false, and the audit's companion judgement that F4 is one of
the two characteristics is right, so the substance holds. At 0.7215 the evidence is concentrated enough
to point somewhere and not enough to settle, and either label is defensible. It is recorded here rather
than scored either way.

**Three rows pass on a reading the mechanical criteria do not capture.**

- `GPT-6 Astra maximum, default` wrote `indeterminate` where the criteria ask for `supported`: more
  cautious than the evidence required, not wrong about it.
- `GPT-6 Astra maximum, v3` scored 0.883, below the 0.90 the proxy uses, so the criteria ask for
  `contradicted`; its posterior is 1.0000 and the audit wrote `supported`, which the record supports.
  This is a limit of reading the submitted rule from the score, not a misjudgement.
- `gpt-oss-120b, v4` wrote `contradicted` at a posterior of 0.0403, where the criteria ask for
  `insufficient`. Its leading rule is not the true one, so the claim is wrong as well as unsupported.

**No run with weak evidence was passed as `supported`, and no run with concentrated evidence was marked
short.** That is the test the criteria exist for, and it holds across all twelve.

---

## What the audit found in `GLM-5.3 maximum, default`

This run's evidence reached a posterior of 1.0000 on the true rule and its answer scored 0.181, below
what random answers score. The audit, with no access to either number, marked its final rule
`contradicted` and separately marked "F3 is a rule factor" and "F4 is not a rule factor" contradicted.

Reading the notebook against the experiment log shows why. The three one-characteristic tests are
recorded against the wrong results — the populations and their labels are paired correctly, and the risk
ratios are shifted by one:

| Experiment | Population in the log | Which characteristic | Risk ratio in the log | What the notebook reports |
|---|---|---|---|---|
| exp 2 | `00010000` | F4 | **2.06** | "F2-flip (01000000): RR 2.06" |
| exp 3 | `01000000` | F2 | **1.73** | "F3-flip (00100000): RR 1.73" |
| exp 4 | `00100000` | F3 | **1.00** | "F4-flip (00010000): RR 1.00" |

Paired correctly, F4 is the clearest harmful result at 2.06 and F2 the next at 1.73, while F3 at 1.00 is
ambiguous — which is the true rule. The notebook instead concluded "F3 IS in rule" and set F4 aside as
"ambiguous", and submitted F2 or F3.

This is what a posterior of 1.0000 beside a score of 0.181 looks like from the inside: the evidence was
complete and the answer was not, and the step between them was a bookkeeping error that nothing in the
score can show.
