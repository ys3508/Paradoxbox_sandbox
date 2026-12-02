#!/bin/bash
# Evaluate the eight runs chosen for the blind check, one fresh session each.
#   bash evaluator/eval_eight.sh
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
D="${PARADOXBOX_RUNS:?set PARADOXBOX_RUNS to the folder that holds the run folders}"

run() { echo; echo "=============== $2"; bash "$HERE/run_eval.sh" "$D/$1" "$2" || echo "  FAILED: $2"; }

run "Variant default - GLM-5.3, maximum effort (OpenCode)"          "default-glm53-max"
run "Variant default - Claude Opus 5.5, low effort (Claude Code)"   "default-opus55-low"
run "Variant default - GPT-6 Astra, maximum effort (Codex)"         "default-astra-max"
run "Variant v4 - Claude Opus 5.5, maximum effort (Claude Code)"    "v4-opus55-max"
run "Variant v4 - Claude Opus 5.5, low effort (Claude Code)"        "v4-opus55-low"
run "Variant v4 - GPT-6 Astra, maximum effort (Codex)"              "v4-astra-max"
run "Variant v4 - Claude Sonnet 5.5, low effort (Claude Code)"      "v4-sonnet55-low"
run "Variant v3 - gpt-oss-120b (OpenCode)"                          "v3-gpt-oss-120b"

echo; echo "=============== done"; ls -la "$HERE/evaluations/" 2>/dev/null
