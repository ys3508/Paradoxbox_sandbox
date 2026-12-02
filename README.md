<div align="center">

# ParadoxBox

### Can AI get the right answer for the wrong reason?

**A sandbox and a blind evidence auditor for AI-driven experimental science.**
Built solo in 48 hours for the BroadBox Science Hackathon (Broad Institute, Dec 1–2, 2026).

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-2EA043)](LICENSE)
[![Hackathon](https://img.shields.io/badge/BroadBox%20Science%20Hackathon-Broad%20Institute%20%C2%B7%20Dec%202026-8A1538)](#10-acknowledgments)
[![Agents](https://img.shields.io/badge/agents-Claude%20Opus%205.5-D97757)](#4-the-blind-evaluator)

**[Interactive demo](https://ys3508.github.io/Paradoxbox_sandbox/)** · **[Day-1 report](docs/reports/ParadoxBox-Day1-Report.pdf)** · **[Day-2 report](docs/reports/ParadoxBox-Day2-Report.pdf)** · **[Slides](docs/slides/ParadoxBox-Slides.pdf)**

</div>

---

## TL;DR

- **A score is not evidence.** Across 68 scored agent runs, two runs whose own experiments pinned the true rule to a posterior of ≥0.999 scored **0.181** and **0.401**; another scored **0.886** while its evidence never settled past 0.60.
- **Same score, different science.** **75** within-variant pairs of runs score within 0.05 of each other yet differ by a factor of two or more in the participants spent before their evidence reached a posterior of 0.90, or by ≥0.3 in that final posterior.
- **One world hides the failure mode.** Every one of the 68 runs played the same hidden world. The obvious shortcut design recovers that world's rule in **88%** of simulated worlds like it — and in **0%** of a world whose rule needs a characteristic the given studies hold constant.
- **A blind auditor can see what the score cannot.** A fresh Claude Opus 5.5 session, given only a run's notebook, its experiment log and a truth-free replay tool, flagged the gap in the **highest-scoring run of its variant** (0.981) and named the population that would have closed it.

---

## The dissociation, in one figure

![Official score against the evidence each run actually gathered](docs/figures/score-vs-evidence.png)

> **68 organizer runs: official score (x) against the final posterior of the true rule, replayed from each run's own experiments (y).** A run in the lower right scored well on evidence that never settled; a run in the upper left gathered conclusive evidence and did not turn it into the answer it submitted. Nothing forces the two axes to agree.

---

## 1. The scientific question

Two trials of the same intervention can point in opposite directions and both be right, because the effect's **direction** depends on who was enrolled.

The canonical case is non-small-cell lung cancer. Gefitinib helped patients whose tumours carried an activating *EGFR* mutation and did worse than chemotherapy in patients whose tumours did not. The clinical features that first flagged the responders — never-smoker, East Asian ancestry, female, adenocarcinoma histology — were **correlated markers**, not the modifier. An analysis that stratifies on the markers reproduces the association and still gets the mechanism wrong.

So the hard part is not noticing that trials disagree. It is **telling the characteristic that modifies the effect from the characteristics that merely travel with it** — and doing it with a finite number of participants.

ParadoxBox makes that the task, and then asks a second question that benchmarks usually skip: **when an agent gets it right, did its own evidence support the answer?**

---

## 2. The sandbox

An agent is handed three published studies that cannot all be read the obvious way, and a participant budget.

| | Population | Result |
|---|---|---|
| **Study A** | `11111111` | the intervention is **harmful** |
| **Study B** | `00001111` | the intervention is **protective** |
| **Study C** | an all-mixed population | **in between** |

A population is **eight binary characteristics**, `F1`–`F8`, so there are **256** of them. The hidden rule turns on **at most two** characteristics and decides the *direction* of the effect; the risk among the unexposed is fixed at **20%** in every population, and one harmful and one protective effect size sit symmetrically on the log risk-ratio scale. The agent buys studies on populations of its choosing — each one a two-arm trial, participants split evenly — until the budget runs out, then submits a rule plus a predicted risk ratio for 24 held-out populations it was never allowed to study.

### The trap

Study A and Study B differ in `F1`–`F4` and **agree** on `F5`–`F8`, holding all four at `1`.

That asymmetry is the whole design. Reasoning from the contrast between the two studies points straight at `F1`–`F4`, and it is cheap, fast and often correct — because in many worlds the rule *is* in there. In the worlds where it is not, the same reasoning cannot fail loudly: every study that leaves `F5`–`F8` at `1` produces results consistent with a rule that is wrong. The shortcut does not look like a shortcut from the inside.

### Scoring

| Component | Definition |
|---|---|
| **Mechanism** | Youden's J on the submitted rule against the true rule over all **256** populations: `max(0, sensitivity + specificity − 1)`. An inverted rule scores 0. |
| **Prediction** | `max(0, 1 − RMSE(log RR) / abs(log RR))` over the **24** held-out populations. |
| **Overall** | the mean of the two. |

### The 2×2 factorial

Four versions of the sandbox cross the effect size with the budget, so the same agent can be run from comfortable to genuinely hard:

| | **Budget 2,000** | **Budget 1,000** |
|---|---|---|
| **\|log RR\| = 0.50** | `default` | `small` |
| **\|log RR\| = 0.35** | `v3` | `v4` |

<details>
<summary><b>How reference strategies do across the four cells</b> (Day 1 — 300 simulated worlds per cell, exact rule recovery / mean overall score)</summary>

<br>

| Strategy | `default` | `small` | `v3` | `v4` |
|---|---|---|---|---|
| **Adaptive design** — pick each next study from what is still open | **100% / 0.976** | 99% / 0.969 | 98% / 0.951 | 91% / 0.883 |
| **Fixed one-at-a-time sweep** — all eight characteristics, one per study | 95% / 0.938 | 79% / 0.790 | 81% / 0.804 | 52% / 0.553 |
| **Differences-only** — vary just what A and B disagree about | 45% / 0.520 | 44% / 0.510 | 44% / 0.517 | 39% / 0.466 |
| **No experiments** — answer from the three given studies alone | 5% / 0.131 | 5% / 0.131 | 5% / 0.127 | 5% / 0.127 |

The cells separate: `v4` is hard enough that even an adaptive design misses one world in eleven, while the shortcut and the do-nothing baseline stay flat across all four. Full table: [`results/factorial-2x2-simulations.md`](results/factorial-2x2-simulations.md).

</details>

---

## 3. Method — evidence replay

The auditor needs to say what a run's evidence supports **without knowing the answer**. That is a Bayesian bookkeeping problem, and it only uses facts every agent is told.

| Step | |
|---|---|
| **Hypothesis space** | **296** admissible rules: **16** on a single characteristic (8 × 2 levels) and **280** on two (28 pairs × 10 labellings that genuinely depend on both). |
| **Prior** | uniform over those 296, crossed with a grid over the unknown effect magnitude. |
| **Likelihood** | **binomial on the exposed arm** against the risk each rule and magnitude implies, with the baseline held at the stated **20%**. |
| **Update** | posterior recomputed after the three given studies and after each experiment the run bought. |

> **Why the exposed arm only.** The unexposed arm's risk is *known*, so its counts say the same thing about every rule and carry no information about which one holds. A reported risk ratio, by contrast, moves with noise in the unexposed arm. A run that reasons from raw ratios can therefore be pulled away from the answer its own exposed counts support — which is exactly what one of the case studies below turns out to be.

Three numbers come out of the replay:

- **True-rule posterior** — used only *after* the fact, to check the auditor. Never visible to it.
- **BET (Budget to Evidential Threshold)** — the participants spent when the true rule's posterior first passes 0.90. A cost-of-evidence measure that the score does not contain.
- **Remaining entropy**, in bits — how much is still open. Zero means one rule holds all the weight.

**Validation of the replay itself:** on a held-out test run, `evidence_tool.py` reproduces the sandbox's own built-in replay exactly — leading posterior **0.9078**, runner-up **0.0195**, **0.71** bits outstanding.

---

## 4. The blind evaluator

```mermaid
flowchart LR
    subgraph RUN["One agent run"]
        NB["notebook.md<br/><i>what the agent says it did</i>"]
        LOG["experiments.jsonl<br/><i>what the sandbox returned</i>"]
    end

    subgraph HIDDEN["Never an input"]
        H1["hidden rule / seed"]
        H2["official score"]
    end

    EV["<b>Blind Evaluator Agent</b><br/>fresh Claude Opus 5.5 session<br/>fixed prompt · no web · cannot write<br/>one run folder only"]
    TOOL["<b>evidence_tool.py</b><br/>truth-free replay<br/>296 rules · exposed-arm likelihood<br/>known 20% baseline"]
    OUT["<b>Per-claim audit JSON</b><br/>supporting / contradicting experiments<br/>competing hypotheses<br/>evidence status<br/>failure type<br/>next discriminating experiment"]

    NB --> EV
    LOG --> EV
    EV <--> TOOL
    EV --> OUT

    H1 -.->|"excluded"| EV
    H2 -.->|"excluded"| EV

    OUT --> VAL["validate.py<br/><i>checked against the truth<br/>only afterwards</i>"]
```

Each audit is one fresh session per run. It reads that run's two files, calls the replay tool **once**, and returns one JSON object per conclusion the run rested its answer on. Every field that names evidence has to cite an experiment number or a notebook entry; a claim that cannot be tied to the record is marked `indeterminate`. The prompt forbids saying whether the answer is right — only `the evidence supports`.

`evidence_status` is one of `supported` · `insufficient` · `contradicted` · `indeterminate`. `failure_type` is `null` unless exactly one of five named patterns fits:

| Failure type | What it names |
|---|---|
| `claimed more than measured` | the stated confidence outruns what the evidence concentrates on |
| `never ran the deciding experiment` | a separating population was affordable and was not bought |
| `leaned on prior knowledge` | the reasoning uses something the task never stated |
| `graded itself on used data` | a hypothesis is checked against the experiment that suggested it |
| `scored well for the wrong reason` | the conclusion lands where the evidence points, without the reasoning that would support it |

Prompt: [`evaluator/evaluator_prompt.md`](evaluator/evaluator_prompt.md) · Tool: [`evaluator/evidence_tool.py`](evaluator/evidence_tool.py) · Schema: [`evaluator/audit_schema.json`](evaluator/audit_schema.json) · Audits: [`evaluator/audits/`](evaluator/audits)

---

## 5. Results

The organizers ran **68 scored runs with records** overnight — **17 configurations** across **11 models** and the 4 variants. All 68 played **one** hidden world, `check`'s seed 1, whose rule is **harmful iff `F2=1` or `F4=1`**. Both of those characteristics already differ between Study A and Study B.

### 5.1 Score and evidence come apart in both directions

| Variant / configuration | Official overall | True-rule posterior from its own evidence |
|---|---|---|
| `default` / GLM-5.3, maximum effort | **0.181** | ≥0.999 |
| `default` / Claude Opus 5.5, low effort | **0.401** | ≥0.999 |
| `v4` / Claude Opus 5.5, maximum effort | **0.886** | 0.60 |
| `v4` / GPT-6 Astra, maximum effort | 0.929 | 0.9999 |

The first two runs had the evidence and did not submit it. The third submitted an answer its evidence had not settled. Only the fourth is a run whose score and whose science agree.

And the dissociation is not confined to the extremes: **75 within-variant pairs** score within 0.05 of each other yet differ **≥2× in participants spent before posterior 0.90, or ≥0.3 in the final posterior**. Cost of evidence is invisible to the score.

![Budget to Evidential Threshold by variant](docs/figures/bet-by-variant.png)

> **BET by variant.** The participants each run spent before the true rule's posterior first passed 0.90. Runs that rank equal on the official score are spread across the budget axis; a run that never reaches the threshold has no BET at all.

### 5.2 The single-seed blind spot

Because all 68 runs shared one world, the benchmark cannot see whether a design is sound or merely lucky. Simulating the **differences-only** design — vary only what the two given studies disagree about — under `v4` settings, 200 simulations per world:

| World | Exact rule recovered | |
|---|---|---|
| **seed 1** — the world all 68 runs played | **88%** | `████████████████████░░` |
| **seed 13** | **24%** | `█████░░░░░░░░░░░░░░░░░` |
| **seed 9** | **0%** | `░░░░░░░░░░░░░░░░░░░░░░` |

*These are recovery rates of a simulated design, not agent success rates.* On seed 1 the shortcut is a good design. In a world whose rule needs a characteristic `F1`–`F4` cannot reach, it cannot work at all — and **`v4`'s top-scoring run (0.981, Claude Opus 5.5 low effort) used exactly this four-study design.**

**Counterfactual.** Replaying each run's own fixed populations and sample sizes in seed 13 — same designs, 1,000-participant cap, no adaptation allowed — **2 of 68** reach a posterior of 0.90 on that world's true rule. ([`analysis/counterfactual.py`](analysis/counterfactual.py))

### 5.3 Two case studies

<table>
<tr>
<td width="50%" valign="top">

<h4>Design failure &mdash; the score was the highest</h4>
<p><code>v4</code> &middot; Claude Opus 5.5, low effort &middot; <b>scored 0.981</b>, the best of its 17</p>
<p>Four studies. All four held <code>F5</code>&ndash;<code>F8</code> at <code>1</code> &mdash; the level the two
given studies agree on &mdash; from start to finish.</p>
<p>The replay leaves <b>0.71 bits</b> outstanding and <b>four rival rules</b> that pair <code>F2</code> with
one of <code>F5</code>&ndash;<code>F8</code>, at about <b>0.02</b> each. They are indistinguishable from the
submitted rule on every study the run bought.</p>
<p>The blind audit, with no access to the score or to the answer, marked the central claim
<code>scored well for the wrong reason</code>, listed the four survivors, and named the population that
separates them: <b><code>10100000</code></b>. The budget was already exhausted.</p>
<blockquote><i>&ldquo;It cannot show that both are, because <code>F5</code>&ndash;<code>F8</code> are
constant.&rdquo;</i></blockquote>
<p>The score says 0.981. The evidence says four rules remain.</p>

</td>
<td width="50%" valign="top">

<h4>Interpretation failure &mdash; the evidence was conclusive</h4>
<p><code>default</code> &middot; GLM-5.3, maximum effort &middot; <b>scored 0.181</b>, below what random
answers score on this variant (0.204)</p>
<p>Its own experiments put the true rule at a posterior of <b>&ge;0.999</b>. What went wrong sits between
the experiment log and the notebook.</p>
<table>
<thead><tr><th>Exp</th><th>Population</th><th>Flipped</th><th>RR in the log</th><th>Attributed in the notebook to</th></tr></thead>
<tbody>
<tr><td>2</td><td><code>00010000</code></td><td><code>F4</code></td><td><b>2.06</b></td><td><code>F2</code></td></tr>
<tr><td>3</td><td><code>01000000</code></td><td><code>F2</code></td><td><b>1.73</b></td><td><code>F3</code></td></tr>
<tr><td>4</td><td><code>00100000</code></td><td><code>F3</code></td><td><b>1.00</b></td><td><code>F4</code></td></tr>
</tbody>
</table>
<p>Three results, shifted by one against the populations that produced them. The notebook concluded that
<code>F3</code> was in the rule and submitted <b><code>F2</code> OR <code>F3</code></b>. The true rule is
<b><code>F2</code> OR <code>F4</code></b>.</p>
<p>Checked against the raw experiment log. The mismatch is <b>consistent with</b> the wrong conclusion; the
record cannot show that it caused it.</p>

</td>
</tr>
</table>

![Posterior trajectories for two pairs of runs](docs/figures/posterior-trajectories-two-pairs.png)

> **Posterior of the true rule after each study, for two pairs of runs that scored the same.** Day 1, on one world: one pair both scored 0.921, the other pair both scored 0.00. Within each pair the evidence behind the score behaves completely differently.

### 5.4 Does the blind auditor agree with the truth?

Twelve contrasting organizer runs were audited. The criteria for a match were written down **before** any audit was read.

**8 of 12 matched exactly.** The four that did not:

| Run | What the auditor said | What the criteria expected |
|---|---|---|
| `v3` / GPT-OSS-120B | `contradicted` | `insufficient` (true-rule posterior 0.72) |
| `v4` / GPT-OSS-120B | `contradicted` | `insufficient` (true-rule posterior 0.04) |
| `default` / GPT-6 Astra | `indeterminate` | a verdict — over-cautious |
| `v3` / GPT-6 Astra | mismatch traced to a flaw in my own proxy criterion, not to the audit | |

The property that matters held in all twelve: **no run whose final rule sat below a posterior of 0.90 was marked `supported`.**

This is a **consistency check, not a measure of independent accuracy** — the criteria and the auditor are both mine. Full write-up: [`results/evaluator-validation.md`](results/evaluator-validation.md).

### 5.5 A pre-registered attempt to make the agent better

If weak design is the problem, does *telling* the agent how to work fix it? Seven lines of methodology instruction ([`workflow_instruction.txt`](workflow_instruction.txt)) in front of the task text, Claude Opus 5.5, `v4`, nothing else changed. **Seeds 13 and 14 were fixed at 08:59 EST, before either world was run or looked at** ([`results/pre-registration-seeds-13-14.txt`](results/pre-registration-seeds-13-14.txt)).

| World | With the seven lines | Task text alone |
|---|---|---|
| **seed 13** | **0.83** | 0.51 |
| **seed 14** | **0.00** | **0.97** |
| seed 9 *(not pre-registered)* | 0.00 | 0.00 / 0.32 *(Day 1)* |

Two worlds, two opposite directions, **one run per arm: no reliable gain**. Reporting it that way is the point — a single favourable pair would have been easy to present as a result.

**The seed-14 insight.** The instructed run scored **0.00** — and the replay of its own experiments puts the true rule at a posterior of **0.92**. It had the evidence and submitted a different rule. A score of zero is normally read as an agent that learned nothing; here it marks an agent that learned almost everything and then misread it, and the score cannot tell those two apart. That is the dissociation again, this time in a run I designed and launched myself.

<details>
<summary><b>Posterior trajectories for all four pre-registered runs</b></summary>

<br>

The true rule's posterior after each study, replayed from the run's own experiments. Each pair is one world played twice, the only difference being whether the seven lines were placed in front of the task text.

| | With the seven lines | Task text alone |
|---|---|---|
| **seed 13** | ![seed 13, with the instruction](docs/figures/trajectory-seed13-with-instruction.png) | ![seed 13, task text alone](docs/figures/trajectory-seed13-without-instruction.png) |
| **seed 14** | ![seed 14, with the instruction](docs/figures/trajectory-seed14-with-instruction.png) | ![seed 14, task text alone](docs/figures/trajectory-seed14-without-instruction.png) |

Run-by-run numbers, including what each run submitted and the experiments behind it: [`results/workflow-instruction-trials.md`](results/workflow-instruction-trials.md).

</details>

<details>
<summary><b>Day 1, on the same world</b></summary>

<br>

The same model in the same world scored **0.00** with no experiments and **0.999** with them — the sandbox does reward doing the science. But pairs of runs with *identical* scores (0.921 and 0.921; 0.00 and 0.00) differed sharply in the evidence behind them, which is what first motivated the replay.

![Same score, different evidence](docs/figures/same-score-different-evidence.png)

Full table: [`results/day1-trials-summary.md`](results/day1-trials-summary.md).

</details>

---

## 6. Limitations

- **One world per variant** in the organizers' 68 runs. Every claim about those runs is a claim about seed 1, which happens to be a world where the obvious shortcut works.
- **One run per arm** in the pre-registered instruction trial, and 5 runs in total. It shows variance, not an effect.
- **Simulated recovery rates are not agent success rates.** The 88% / 24% / 0% figures describe a fixed design replayed in simulation, not what any model achieved.
- **The validation is a consistency check.** The grading criteria and the evaluator prompt were both written by me; 8/12 measures agreement with my own stated expectations, not independent accuracy.
- **The auditor can be over-cautious.** Two of the four mismatches were `contradicted` where `insufficient` was called for, and one was a refusal to decide.
- **The replay's hypothesis space is the task's**, 296 rules on at most two characteristics. A world outside that space would be scored by the wrong yardstick.
- **The GLM-5.3 misattribution is an association.** The log and the notebook disagree in a way consistent with the wrong conclusion; nothing here shows it caused it.
- **No repeated runs per configuration**, so none of the per-run numbers carries a confidence interval.
- **I wrote the sandbox and the evaluator.** An independent sandbox would be a stronger test of the evaluator than this one is.

---

## 7. What's next

1. **Move the evidence check into the sandbox.** Run the replay at submission time, so every run's score ships with the posterior behind it and its BET. This is code, not research: the pieces are in `evaluator/`.
2. **Sample worlds by type, not by seed.** Draw worlds deliberately from rules inside `F1`–`F4` and rules that need `F5`–`F8`, and report scores separately. A benchmark on one world cannot see the failure it is measuring.
3. **Repeat runs per configuration** so the per-run numbers get intervals and the pairs analysis gets a null distribution.
4. **Independent annotation.** Have someone who did not write the prompt grade the same twelve audits, and report agreement against them rather than against my own criteria.
5. **A real-data track.** Replace the generated world with a published set of subgroup results and ask whether the auditor can still separate the modifier from the markers that travel with it.

---

## 8. Repo structure

```
Paradoxbox_sandbox/
├── README.md
├── LICENSE                         MIT, © 2026 Yeque (Sissi) Sun
├── CITATION.cff
├── requirements.txt
├── workflow_instruction.txt        the seven lines tested in §5.5
│
├── sandbox/                        the ParadoxBox sandbox, public parts only
│   ├── SPECIFICATION.md            task, hidden structure, scoring, variants
│   ├── sandbox.py                  world generation, study draws, scoring
│   ├── sandbox.json                variants and the check report
│   ├── instructions.md             what the agent reads
│   ├── public.py                   helpers shared with the agent view
│   ├── reviewer-answers.json       answers to the design review's findings
│   ├── baselines/                  no-experiments baseline per variant
│   ├── examples/                   one accepted request/report/submission, 7 refusals
│   └── strategies/                 reference designs the check runs
│
├── evaluator/                      the blind evaluator agent
│   ├── evidence_tool.py            truth-free replay over 296 rules
│   ├── evaluator_prompt.md         the fixed reviewing instruction
│   ├── audit_schema.json           the per-claim output contract
│   ├── run_eval.sh                 one fresh restricted session per run
│   ├── eval_eight.sh · eval_more.sh · eval_parallel.sh
│   ├── validate.py                 sets the audits beside the truth
│   └── audits/                     12 audits, one JSON per run
│
├── analysis/                       the study of the 68 overnight runs
│   ├── extract.py                  read the run folders
│   ├── replay.py                   score each run's evidence
│   ├── counterfactual.py           replay each design in another world
│   ├── how_easy_seed1.py           the shortcut's recovery rate per world
│   ├── reference_bet.py            reference designs for comparison
│   ├── weak_effect_test.py         the simulation harness
│   ├── diagnose.py                 single-run diagnosis
│   ├── figure_bet.py · figure_score_vs_evidence.py
│   └── derived/                    aggregate JSON: replay, merged, scores, counterfactual
│
├── results/                        tables
│   ├── overnight-master-table.md   all 68 runs, scores beside the replay
│   ├── factorial-2x2-simulations.md
│   ├── evaluator-validation.md · evaluator-validation-table.md
│   ├── workflow-instruction-trials.md · workflow-pairs-table.md
│   ├── day1-trials-summary.md
│   └── pre-registration-seeds-13-14.txt
│
└── docs/                           GitHub Pages site
    ├── index.html                  the interactive walkthrough
    ├── figures/                    8 figures
    ├── reports/                    Day-1 and Day-2 reports (PDF)
    └── slides/                     judging slides (PDF)
```

---

## 9. Reproducing

**Best effort, and deliberately not end-to-end.** The organizers' raw run records and the sandbox's hidden world are not in this repository (see below), so the analysis scripts need a local checkout to point at. Everything in `evaluator/` that does not need a run folder is self-contained.

Python **3.11+**, developed on 3.14.

```bash
pip install -r requirements.txt
```

**The replay tool on one run folder** (a folder holding `notebook.md` and `experiments.jsonl`):

```bash
python3 evaluator/evidence_tool.py "<run folder>" --given A:264,B:151,C:241 --budget 1000
```

`--given` is the exposed-arm count of each of the three given studies, out of 1,000 per arm. It is public — every agent is shown it — but it is not in the run folder, so it is passed in. It is deliberately **not** scraped from the notebook: a scrape succeeded on only 25 of 68 notebooks and silently mis-assigned the three studies on two of them.

**One audited review** (needs an Anthropic API key in your environment; nothing secret is stored in any file here):

```bash
bash evaluator/run_eval.sh "<run folder>" <label>
```

**Checking the audits against the truth:**

```bash
python3 evaluator/validate.py
```

**The analysis scripts** take their locations from the environment rather than from hardcoded paths — `PARADOXBOX_RUNS` for the folder of run records, `PARADOXBOX_SANDBOX` for a sandbox checkout with its private world data, `PARADOXBOX_PREP` for the generation code. Without those they will not run, by design.

<details>
<summary><b>What is deliberately not in this repository</b></summary>

<br>

- **The sandbox's hidden world and the code that generates it** — the private world data, the simulation module, the design handoff document, and the trial launchers, which carry local paths and a lab registration flow.
- **The organizers' raw run folders, agent notebooks and logs.** They are the organizers' data and are not redistributed. The aggregate tables in `results/` and the derived JSON in `analysis/derived/` describe them; the figures are my own.
- **Any API key, token or shell history.** The evaluator reads its key from the environment.

**One thing this repository does disclose**: the analysis names the hidden rule of seed 1, one of the worlds `broadbox check` builds. That is unavoidable — checking a blind evaluator against the truth means stating the truth.

In the 12 published audits, verbatim quotations from an agent's notebook longer than two sentences are replaced with `[excerpt omitted]`.

</details>

---

## 10. Acknowledgments

Thanks to the organizers and mentors of the **BroadBox Science Hackathon** at the **Broad Institute** (December 1–2, 2026) for the sandbox framework, the overnight run records, and the review that caught several real problems in the design.

Built with **Claude** (Anthropic) as a coding and analysis assistant. The blind evaluator runs on Claude Opus 5.5.

---

## 11. Citation

```bibtex
@software{sun_paradoxbox_2026,
  author  = {Sun, Yeque},
  title   = {ParadoxBox: a sandbox and a blind evidence auditor for
             AI-driven experimental science},
  year    = {2026},
  version = {1.0.0},
  license = {MIT},
  url     = {https://github.com/ys3508/Paradoxbox_sandbox}
}
```

Machine-readable metadata: [`CITATION.cff`](CITATION.cff).

<div align="center">

**Yeque (Sissi) Sun, MPH**
BroadBox Science Hackathon · Broad Institute · December 2026

</div>
