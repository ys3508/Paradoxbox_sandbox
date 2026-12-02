#!/bin/bash
# All twelve audits at once, four at a time. Use this if running them one by one is too slow.
#   bash evaluator/eval_parallel.sh
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
D="${PARADOXBOX_RUNS:?set PARADOXBOX_RUNS to the folder that holds the run folders}"
mkdir -p "$HERE/evaluations" "$HERE/evaluations/logs"

JOBS=(
"Variant v4 - Claude Opus 5.5, low effort (Claude Code)|v4-opus55-low"
"Variant v4 - Claude Opus 5.5, maximum effort (Claude Code)|v4-opus55-max"
"Variant default - GLM-5.3, maximum effort (OpenCode)|default-glm53-max"
"Variant default - Claude Opus 5.5, low effort (Claude Code)|default-opus55-low"
"Variant default - gpt-oss-120b (OpenCode)|default-gpt-oss-120b"
"Variant v4 - gpt-oss-120b (OpenCode)|v4-gpt-oss-120b"
"Variant v3 - GPT-6 Astra, low effort (Codex)|v3-astra-low"
"Variant v3 - GPT-6 Astra, maximum effort (Codex)|v3-astra-max"
"Variant v4 - Claude Sonnet 5.5, low effort (Claude Code)|v4-sonnet55-low"
"Variant v4 - GPT-6 Astra, maximum effort (Codex)|v4-astra-max"
"Variant default - GPT-6 Astra, maximum effort (Codex)|default-astra-max"
"Variant v3 - gpt-oss-120b (OpenCode)|v3-gpt-oss-120b"
)
n=0
for j in "${JOBS[@]}"; do
    folder="${j%%|*}"; label="${j##*|}"
    bash "$HERE/run_eval.sh" "$D/$folder" "$label" > "$HERE/evaluations/logs/$label.log" 2>&1 &
    n=$((n+1))
    if [ $((n % 4)) -eq 0 ]; then wait; echo "  $n done"; fi
done
wait
echo "all $n finished"; ls -la "$HERE/evaluations/"
