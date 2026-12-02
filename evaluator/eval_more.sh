#!/bin/bash
# The four runs added to the audit, after eval_eight.sh.
#   bash evaluator/eval_more.sh
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
D="${PARADOXBOX_RUNS:?set PARADOXBOX_RUNS to the folder that holds the run folders}"
run() { echo; echo "=============== $2"; bash "$HERE/run_eval.sh" "$D/$1" "$2" || echo "  FAILED: $2"; }

run "Variant default - gpt-oss-120b (OpenCode)"              "default-gpt-oss-120b"
run "Variant v4 - gpt-oss-120b (OpenCode)"                   "v4-gpt-oss-120b"
run "Variant v3 - GPT-6 Astra, low effort (Codex)"           "v3-astra-low"
run "Variant v3 - GPT-6 Astra, maximum effort (Codex)"       "v3-astra-max"

echo; echo "=============== done"; ls -la "$HERE/evaluations/" 2>/dev/null
