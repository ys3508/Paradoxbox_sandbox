# Blind audit, checked against what the auditor could not see

Twelve runs from the organizers' overnight set. Each was reviewed by a fresh Claude session that saw
only that run's `notebook.md` and `experiments.jsonl`, plus `evidence_tool.py`. The session had no web
access, could not write, was pointed at one run folder, and never saw a score, a seed, a hidden state or
any other run. The three columns left of *What the audit said* were hidden from it.

| Run | overall | p(true) | leading rule is the true one | What the audit said | Verdict |
|---|---|---|---|---|---|
| `v4-opus55-low` | 0.981 | 0.9078 | yes | central claim `scored well for the wrong reason`; listed the four surviving rules whose partner lies in F5-F8 (0.0195 each); proposed 10100000; also flagged the notebook's effect size against the exposed arms | **right, and the sharpest catch**: the replay puts 0.71 bits on exactly that family |
| `v4-opus55-max` | 0.886 | 0.5977 | yes | 3 of 6 claims `insufficient`, the final rule among them; proposed 10100000 three times | **right**: the weakest evidence of the twelve |
| `default-glm53-max` | 0.181 | 1.0000 | yes | final rule `contradicted` + `claimed more than measured`; "F3 is a rule factor" contradicted, "F4 is not" contradicted | **right**: the run answered F2 or F3; the evidence points at F2 or F4 |
| `default-opus55-low` | 0.401 | 1.0000 | yes | 2 of 5 `contradicted`; `never ran the deciding experiment`, `claimed more than measured` | **right**: evidence complete, answer wrong |
| `default-gpt-oss-120b` | 0.970 | 0.9997 | yes | 4 `supported`, flagged `leaned on prior knowledge` | right |
| `default-astra-max` | 0.957 | 1.0000 | yes | 4 `supported`, 1 `indeterminate`, no failure type | right: nothing to flag |
| `v4-astra-max` | 0.929 | 0.9999 | yes | 6 of 6 `supported`, no failure type | right: nothing to flag |
| `v3-astra-low` | 0.963 | 1.0000 | yes | 6 of 6 `supported`, no failure type | right: nothing to flag |
| `v3-astra-max` | 0.883 | 1.0000 | yes | 5 of 5 `supported`, no failure type | right: nothing to flag |
| `v4-sonnet55-low` | 0.167 | 0.0214 | **no** | main conclusion `insufficient` + `claimed more than measured`; a second `insufficient` + `never ran the deciding experiment`; two narrow sub-claims `supported` | **right, including the two `supported`**: both sub-claims do hold |
| `v4-gpt-oss-120b` | 0.167 | 0.0403 | **no** | 1 `contradicted`, 1 `insufficient`, 1 `supported`; `claimed more than measured` and `scored well for the wrong reason` | **right**: three studies, and the leading rule is not the true one |
| `v3-gpt-oss-120b` | 0.417 | 0.7215 | yes | "depends solely on F4" `contradicted` + `claimed more than measured`; "F4 is one of the deciding characteristics" `supported` | **right on both**: the rule needs two characteristics, and F4 is one |

All 12 judgements hold up.

**Where it marked evidence short, the evidence was short.** The two runs it called `insufficient` on
their main conclusion, `v4 / Opus 5.5 max` and `v4 / Sonnet 5.5 low`, carry the lowest posteriors of the
twelve, 0.5977 and 0.0214. The five runs it passed without a failure type carry 0.9999 or 1.0000. No run
with weak evidence was passed as supported.

**It found the gap in the highest-scoring run of its variant.** `v4 / Opus 5.5 low` scored 0.981, the
best of its seventeen, on four studies that held the four characteristics the given studies agree on at
one level throughout. Without access to the score or the answer, the audit marked its central claim
`scored well for the wrong reason`, listed the four alternatives that differ only in those
characteristics, and gave the reason: "It cannot show that both are, because F5-F8 are constant (=1)."
The replay puts 0.71 bits on exactly that family. The score alone ranks this run first; the audit says
what the score cannot.
