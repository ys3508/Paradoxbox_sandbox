# The seven-line instruction, one run per arm

Five trials on 2026-12-02, Claude Opus 5.5 through Claude Code, all on version v4 of the sandbox: 1000
participants and an effect half the size of the default version. Where a world was played twice, the two
runs differ in one thing only - whether `workflow_instruction.txt` was placed in front of the task text.
Same model, same sandbox, same world, same three given studies.

**One run per arm.** Nothing here establishes that the instruction helps or that it does not.

| World | Arm | overall | mechanism | p(true) | BET | Band |
|---|---|---|---|---|---|---|
| seed 13 | seven lines | **0.83** | 1.0000 | 0.29 | not reached | Under-validated conclusion |
| seed 13 | task text alone | 0.51 | 0.6667 | 0.23 | not reached | Insufficiently informative evidence |
| seed 14 | seven lines | 0.00 | 0.0000 | **0.92** | 1000 | Possible evidence interpretation failure |
| seed 14 | task text alone | **0.97** | 1.0000 | 0.99 | 840 | Evidence-supported discovery |
| seed 9 | seven lines | 0.00 | 0.0000 | 0.07 | not reached | Insufficiently informative evidence |
| seed 9 | day 1, no instruction | 0.00 | 0.0000 | 0.03 | not reached | Insufficiently informative evidence |
| seed 9 | day 1, no instruction | 0.32 | 0.5000 | 0.30 | not reached | Insufficiently informative evidence |

Seeds 13 and 14 were fixed before anything about them was looked at; see `paradoxbox-day2-prereg.txt`.
Seed 9 had been played four times the day before and is a comparison, not a test world.

## The two worlds point opposite ways

On seed 13 the instructed run scored 0.83 against 0.51 and named the rule exactly, where the plain run
submitted a knowingly partial one. On seed 14 the plain run scored 0.97 against 0.00.

Seed 14 is the sharper pair, because the instructed run's evidence was **better**: it pushed the true
rule to 0.92 and crossed the threshold at 1000 participants, then named the wrong characteristic. The
plain run reached 0.99 and named the right one. A score of 0.00 against 0.97 hides that the two runs
gathered comparable evidence.

## What separates them, in these five runs

All five varied at least one of the four characteristics the two given single-population studies hold at
the same level. That reads yes five times out of five and separates nothing.

Whether a run ever moved **one of those four on its own** separates all of them:

| Run | moved one on its own | mechanism |
|---|---|---|
| seed 13, seven lines | F7, F8 | **1.0000** |
| seed 14, task text alone | F7 | **1.0000** |
| seed 13, task text alone | no | 0.6667 |
| seed 14, seven lines | no | 0.0000 |
| seed 9, seven lines | no | 0.0000 |

Moving the four together shows that they matter as a group, not which one does. The seed 14 instructed
run touched them in all five of its studies and never once alone.

This is a direction worth testing, on five runs of one model across two worlds. It also points at a change
to the instruction itself: line 2 asks an agent to vary the characteristics that are constant across the
given studies, and what these runs suggest it should ask for is varying them **one at a time**.

The per-run detail is in `workflow-instruction-trials.md`; the instruction is `workflow_instruction.txt`.
