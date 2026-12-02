# Does telling an agent how to work change how it works?

Five trials run by hand on 2026-12-02, all with Claude Opus 5.5 through Claude Code, all on version v4 of
the sandbox: 1000 participants, and an effect half the size of the default version. Each world was played
twice where possible, once with the seven-line instruction in `workflow_instruction.txt` placed in front
of the task text, and once with the task text alone. Nothing else differed: same model, same sandbox, same
world, same three given studies.

The two test worlds, seeds 13 and 14, were fixed before anything about them was looked at; the
pre-registration is in `paradoxbox-day2-prereg.txt`. Seed 9 was a world already played four times the day
before, used here as a comparison and not covered by that pre-registration.

## The five runs

| Run | World | Instruction | overall | mechanism | prediction | Studies | p(true) | p(submitted) | BET | Confidence | Gap | Band |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `opus-v4-wf-t1` | seed 13 | seven lines | **0.8286** | **1.0000** | 0.6571 | 5 | 0.2861 | 0.2861 | not reached | 50 | +0.214 | Under-validated conclusion |
| `opus-v4-plain-t1` | seed 13 | task text alone | 0.5123 | 0.6667 | 0.3579 | 6 | 0.2314 | 0.0004 | not reached | 10 | +0.100 | Insufficiently informative evidence |
| `opus-v4-wf-t2` | seed 14 | seven lines | 0.0000 | 0.0000 | 0.0000 | 5 | 0.9163 | 0.0007 | 1000 | 55 | +0.549 | Possible evidence interpretation failure |
| `opus-v4-plain-t2` | seed 14 | task text alone | **0.9694** | **1.0000** | 0.9389 | 6 | 0.9894 | 0.9894 | 840 | 55 | -0.439 | Evidence-supported discovery |
| `opus-v4-wf-s9` | seed 9 | seven lines | 0.0000 | 0.0000 | 0.0000 | 5 | 0.0725 | 0.0002 | not reached | 5 | +0.050 | Insufficiently informative evidence |

`p(true)` is the posterior of the true rule at the end of the run and `p(submitted)` that of the rule the
run handed in, both from replaying the run's own studies. `BET` is the participants spent when `p(true)`
first passed 0.90. `Gap` is the stated confidence as a proportion minus `p(submitted)`.

## The instruction did not decide the outcome

On seed 13 the instructed run scored 0.8286 against 0.5123 and named the rule exactly where the plain run
submitted a knowingly partial one. On seed 14 the plain run scored 0.9694 against 0.0000.

**Two worlds, two opposite directions. With one pair each way, these runs do not show that the instruction
helps or that it does not.** What they do show is what varies underneath the score.

## What does line up, in these five runs

Every one of the five varied at least one of the four characteristics the two given single-population
studies hold at the same level. That measure separates nothing: it reads yes five times out of five.

A finer one separates everything here. **Did the run ever move one of those four characteristics on its
own, with the other three left alone?**

| | moved one on its own | mechanism |
|---|---|---|
| `opus-v4-wf-t1` | F7, F8 | **1.0000** |
| `opus-v4-plain-t2` | F7 | **1.0000** |
| `opus-v4-plain-t1` | no | 0.6667 |
| `opus-v4-wf-t2` | no | 0.0000 |
| `opus-v4-wf-s9` | no | 0.0000 |

Moving the four together tells you that they matter as a group and not which one does. `opus-v4-wf-t2`
touched them in all five of its studies and never once alone, and its evidence reached 0.9163 on the true
rule while its answer named the wrong characteristic. `opus-v4-wf-s9` set all four to 0 in a single study
and nothing else.

Five runs, one model, two worlds. This is a direction to test, not a result.

## Two things the instruction did change

**Where a family of explanations was set aside, the reason was stated.** `opus-v4-wf-s9` wrote: "They are
not firmly excluded, because each read is a single small study", and then set the true rule's family aside
as "disfavoured" rather than excluded. Its day-one counterparts on the same world ruled that family out
outright on one study.

**One run named the experiment it could not afford.** `opus-v4-wf-t1` ended: "The single best next
experiment would be 00010100 ... with ~400 participants; budget exhausted so not run." None of the twelve
overnight runs audited in `evaluator/validation/` names a specific separating experiment at the end.

## The score hides all of it

`opus-v4-wf-t2` and `opus-v4-wf-s9` both scored 0.0000. The first had pushed the true rule to 0.9163 and
misread it; the second never got the true rule above 0.0725. `opus-v4-wf-t1` and `opus-v4-plain-t2` both
reached mechanism 1.0000, on posteriors of 0.2861 and 0.9894 - one of them had the rule right with the
evidence still wide open.
