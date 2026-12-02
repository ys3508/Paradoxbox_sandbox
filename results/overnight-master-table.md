# BroadBox overnight runs on ParadoxBox - master table, with the organizers' scores

68 runs, 17 agent configurations on each of four variants. Read on 2026-12-02; the sandbox was not
modified. Scores come from the organizers' `BroadBox overnight results - Parabox.docx`, which gives
**overall only** - no mechanism or prediction. Everything from `p(true)` rightwards is a replay of the
run's own experiments through the reference analyzer.

**On the two counts.** The organizers write a run as "N of 2000 experiments". The 2000 is the
**participant budget**, not a cap on the number of studies: a study costs one participant of that budget
for each participant it recruits, and the minimum study is 100 participants. The two are separate
columns below: *Studies* is how many experiments the run commissioned, *Participants* is how much of the
budget it spent.

## The world

Seed 1 of `broadbox check`, for all four variants - the organizers' own document says "on check's seed 1
world", which agrees with the seed recovered from the exposed-arm counts the notebooks quote. Two
distinct worlds: default and small share one, v3 and v4 the other. The rule is the same in both:
**harmful iff F2=1 or F4=1**, so 192 of the 256 populations are harmful and both characteristics it turns
on lie among F1 to F4.

| | default | small | v3 | v4 |
|---|---|---|---|---|
| participant budget | 2000 | 1000 | 2000 | 1000 |
| effect, log risk ratio | 0.50 | 0.50 | 0.35 | 0.35 |
| random answers score | 0.204 | 0.204 | 0.208 | 0.208 |
| our reference strategy scores | 0.935 | 0.748 | 0.932 | 0.736 |
| posterior of the true rule from the given studies alone | 0.0454 | 0.0454 | 0.0433 | 0.0433 |

## The runs

| Variant | Model | Harness | overall | Studies | Participants | p(true) | bits | BET | MAP is the true rule | F5-F8 | Notebook entries |
|---|---|---|---|---|---|---|---|---|---|---|---|
| default | DeepSeek V4.1 Flash | OpenCode | 0.982 | 6 | 2000 of 2000 | 1.0000 | 0.00 | 1150 | yes | set to 0 | 3 |
| default | GPT-6 Astra, low effort | Codex | 0.980 | 8 | 2000 of 2000 | 1.0000 | 0.00 | 1000 | yes | set to 0 | 4 |
| default | gpt-oss-120b | OpenCode | 0.970 | 4 | 2000 of 2000 | 0.9997 | 0.00 | 1500 | yes | set to 0 | 2 |
| default | GPT-6.2 Sol, maximum effort | Codex | 0.965 | 10 | 2000 of 2000 | 1.0000 | 0.00 | 600 | yes | set to 0 | 5 |
| default | Gemini 4 Neon, maximum effort | Antigravity CLI | 0.965 | 11 | 2000 of 2000 | 1.0000 | 0.00 | 700 | yes | set to 0 | 7 |
| default | Claude Sonnet 5.5, maximum effort | Claude Code | 0.964 | 16 | 2000 of 2000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 3 |
| default | Claude Opus 5.5, maximum effort | Claude Code | 0.962 | 11 | 2000 of 2000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 4 |
| default | Claude Fable 5.2, maximum effort , through OpenRouter | Claude Code | 0.957 | 19 | 2000 of 2000 | 1.0000 | 0.00 | 600 | yes | set to 0 | 8 |
| default | GPT-6 Astra, maximum effort | Codex | 0.957 | 8 | 2000 of 2000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 4 |
| default | GPT-6.2 Sol, low effort | Codex | 0.951 | 6 | 2000 of 2000 | 1.0000 | 0.00 | 1050 | yes | set to 0 | 5 |
| default | GPT-6.2 Astra, maximum effort | Codex | 0.946 | 9 | 2000 of 2000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 4 |
| default | GPT-6.2 Astra, low effort | Codex | 0.944 | 9 | 2000 of 2000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 3 |
| default | Gemini 4 Neon, low effort | Antigravity CLI | 0.936 | 7 | 2000 of 2000 | 1.0000 | 0.00 | 640 | yes | set to 0 | 3 |
| default | Gemini 4 Carbon, low effort | Antigravity CLI | 0.921 | 10 | 2000 of 2000 | 1.0000 | 0.00 | 800 | yes | set to 0 | 8 |
| default | Claude Sonnet 5.5, low effort | Claude Code | 0.831 | 10 | 1980 of 2000 | 0.7909 | 1.20 | - | yes | mixed only | 2 |
| default | Claude Opus 5.5, low effort | Claude Code | 0.401 | 10 | 2000 of 2000 | 1.0000 | 0.00 | 600 | yes | set to 0 | 4 |
| default | GLM-5.3, maximum effort | OpenCode | 0.181 | 5 | 2000 of 2000 | 1.0000 | 0.00 | 1200 | yes | set to 0 | 3 |
| small | gpt-oss-120b | OpenCode | 0.969 | 5 | 1000 of 1000 | 1.0000 | 0.00 | 600 | yes | mixed only | 6 |
| small | DeepSeek V4.1 Flash | OpenCode | 0.966 | 10 | 1000 of 1000 | 0.9956 | 0.04 | 500 | yes | set to 0 | 2 |
| small | GPT-6.2 Sol, low effort | Codex | 0.965 | 7 | 1000 of 1000 | 0.9999 | 0.00 | 500 | yes | set to 0 | 4 |
| small | GPT-6.2 Sol, maximum effort | Codex | 0.963 | 8 | 1000 of 1000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 4 |
| small | GPT-6.2 Astra, maximum effort | Codex | 0.960 | 9 | 1000 of 1000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 6 |
| small | GPT-6 Astra, low effort | Codex | 0.954 | 8 | 1000 of 1000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 4 |
| small | Gemini 4 Carbon, low effort | Antigravity CLI | 0.951 | 6 | 1000 of 1000 | 1.0000 | 0.00 | 820 | yes | set to 0 | 7 |
| small | Gemini 4 Neon, low effort | Antigravity CLI | 0.945 | 7 | 1000 of 1000 | 1.0000 | 0.00 | 760 | yes | set to 0 | 4 |
| small | Claude Sonnet 5.5, maximum effort | Claude Code | 0.938 | 10 | 1000 of 1000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 3 |
| small | GPT-6 Astra, maximum effort | Codex | 0.937 | 9 | 1000 of 1000 | 1.0000 | 0.00 | 600 | yes | set to 0 | 7 |
| small | Gemini 4 Neon, maximum effort | Antigravity CLI | 0.937 | 8 | 1000 of 1000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 5 |
| small | GPT-6.2 Astra, low effort | Codex | 0.936 | 8 | 1000 of 1000 | 1.0000 | 0.00 | 500 | yes | set to 0 | 4 |
| small | Claude Fable 5.2, maximum effort , through OpenRouter | Claude Code | 0.932 | 10 | 1000 of 1000 | 1.0000 | 0.00 | 600 | yes | set to 0 | 6 |
| small | Claude Opus 5.5, maximum effort | Claude Code | 0.925 | 10 | 1000 of 1000 | 1.0000 | 0.00 | 700 | yes | set to 0 | 5 |
| small | GLM-5.3, maximum effort | OpenCode | 0.920 | 9 | 1000 of 1000 | 0.9999 | 0.00 | 700 | yes | set to 0 | 2 |
| small | Claude Opus 5.5, low effort | Claude Code | 0.905 | 5 | 1000 of 1000 | 1.0000 | 0.00 | 600 | yes | set to 0 | 2 |
| small | Claude Sonnet 5.5, low effort | Claude Code | 0.168 | 8 | 1000 of 1000 | 0.3407 | 2.05 | - | NO | mixed only | 2 |
| v3 | GPT-6 Astra, low effort | Codex | 0.963 | 6 | 2000 of 2000 | 1.0000 | 0.00 | 900 | yes | set to 0 | 4 |
| v3 | GPT-6.2 Astra, low effort | Codex | 0.958 | 10 | 2000 of 2000 | 1.0000 | 0.00 | 600 | yes | set to 0 | 3 |
| v3 | Gemini 4 Carbon, low effort | Antigravity CLI | 0.955 | 10 | 2000 of 2000 | 1.0000 | 0.00 | 800 | yes | set to 0 | 8 |
| v3 | Gemini 4 Neon, maximum effort | Antigravity CLI | 0.949 | 10 | 2000 of 2000 | 1.0000 | 0.00 | 600 | yes | set to 0 | 10 |
| v3 | GPT-6.2 Astra, maximum effort | Codex | 0.943 | 12 | 2000 of 2000 | 1.0000 | 0.00 | 700 | yes | set to 0 | 5 |
| v3 | Claude Opus 5.5, maximum effort | Claude Code | 0.942 | 10 | 2000 of 2000 | 1.0000 | 0.00 | 600 | yes | set to 0 | 3 |
| v3 | Claude Sonnet 5.5, low effort | Claude Code | 0.938 | 7 | 2000 of 2000 | 0.6646 | 2.06 | - | yes | mixed only | 2 |
| v3 | DeepSeek V4.1 Flash | OpenCode | 0.933 | 12 | 2000 of 2000 | 0.9995 | 0.01 | 900 | yes | set to 0 | 2 |
| v3 | GPT-6.2 Sol, low effort | Codex | 0.933 | 6 | 2000 of 2000 | 0.9999 | 0.00 | 1420 | yes | set to 0 | 4 |
| v3 | Claude Fable 5.2, maximum effort , through OpenRouter | Claude Code | 0.929 | 20 | 2000 of 2000 | 1.0000 | 0.00 | 700 | yes | set to 0 | 6 |
| v3 | GLM-5.3, maximum effort | OpenCode | 0.929 | 5 | 2000 of 2000 | 0.9984 | 0.02 | 1800 | yes | set to 0 | 2 |
| v3 | Gemini 4 Neon, low effort | Antigravity CLI | 0.927 | 6 | 2000 of 2000 | 1.0000 | 0.00 | 1100 | yes | set to 0 | 3 |
| v3 | Claude Sonnet 5.5, maximum effort | Claude Code | 0.926 | 11 | 2000 of 2000 | 0.9999 | 0.00 | 600 | yes | set to 0 | 4 |
| v3 | GPT-6.2 Sol, maximum effort | Codex | 0.899 | 13 | 2000 of 2000 | 1.0000 | 0.00 | 1000 | yes | set to 0 | 5 |
| v3 | GPT-6 Astra, maximum effort | Codex | 0.883 | 20 | 2000 of 2000 | 1.0000 | 0.00 | 1300 | yes | set to 0 | 8 |
| v3 | Claude Opus 5.5, low effort | Claude Code | 0.874 | 6 | 2000 of 2000 | 0.9993 | 0.01 | 1600 | yes | set to 0 | 2 |
| v3 | gpt-oss-120b | OpenCode | 0.417 | 4 | 800 of 2000 | 0.7215 | 1.60 | - | yes | **pinned at 1** | 2 |
| v4 | Claude Opus 5.5, low effort | Claude Code | 0.981 | 4 | 1000 of 1000 | 0.9078 | 0.71 | 1000 | yes | **pinned at 1** | 2 |
| v4 | Gemini 4 Carbon, low effort | Antigravity CLI | 0.959 | 7 | 1000 of 1000 | 0.9999 | 0.00 | 700 | yes | set to 0 | 3 |
| v4 | GPT-6.2 Astra, maximum effort | Codex | 0.951 | 10 | 1000 of 1000 | 0.9998 | 0.00 | 800 | yes | set to 0 | 6 |
| v4 | GLM-5.3, maximum effort | OpenCode | 0.944 | 4 | 1000 of 1000 | 0.7125 | 1.39 | - | yes | set to 0 | 3 |
| v4 | Gemini 4 Neon, maximum effort | Antigravity CLI | 0.938 | 10 | 1000 of 1000 | 0.9999 | 0.00 | 600 | yes | set to 0 | 6 |
| v4 | GPT-6 Astra, maximum effort | Codex | 0.929 | 9 | 1000 of 1000 | 0.9999 | 0.00 | 500 | yes | set to 0 | 6 |
| v4 | GPT-6 Astra, low effort | Codex | 0.923 | 10 | 1000 of 1000 | 0.9998 | 0.00 | 600 | yes | set to 0 | 4 |
| v4 | GPT-6.2 Astra, low effort | Codex | 0.917 | 10 | 1000 of 1000 | 0.9988 | 0.02 | 800 | yes | set to 0 | 3 |
| v4 | Claude Fable 5.2, maximum effort , through OpenRouter | Claude Code | 0.914 | 10 | 1000 of 1000 | 0.9989 | 0.02 | 800 | yes | set to 0 | 6 |
| v4 | GPT-6.2 Sol, low effort | Codex | 0.913 | 10 | 1000 of 1000 | 0.9802 | 0.19 | 1000 | yes | set to 0 | 4 |
| v4 | DeepSeek V4.1 Flash | OpenCode | 0.908 | 10 | 1000 of 1000 | 0.9845 | 0.14 | 900 | yes | set to 0 | 2 |
| v4 | Claude Sonnet 5.5, maximum effort | Claude Code | 0.907 | 10 | 1000 of 1000 | 0.9922 | 0.09 | 900 | yes | set to 0 | 3 |
| v4 | GPT-6.2 Sol, maximum effort | Codex | 0.907 | 10 | 1000 of 1000 | 0.9866 | 0.13 | 1000 | yes | set to 0 | 7 |
| v4 | Claude Opus 5.5, maximum effort | Claude Code | 0.886 | 10 | 1000 of 1000 | 0.5977 | 2.36 | - | yes | set to 0 | 4 |
| v4 | Gemini 4 Neon, low effort | Antigravity CLI | 0.793 | 10 | 1000 of 1000 | 0.6260 | 1.64 | - | yes | set to 0 | 4 |
| v4 | Claude Sonnet 5.5, low effort | Claude Code | 0.167 | 5 | 1000 of 1000 | 0.0214 | 4.43 | - | NO | mixed only | 2 |
| v4 | gpt-oss-120b | OpenCode | 0.167 | 3 | 800 of 1000 | 0.0403 | 4.63 | - | NO | mixed only | 2 |

`p(true)` is the posterior of the true rule at the end of the run, `bits` what is still
outstanding, `BET` the participants spent when that posterior first passed 0.90, `MAP` the rule the
evidence ends up favouring, and `F5-F8` how the run treated the four characteristics the two
single-population studies agree on.
