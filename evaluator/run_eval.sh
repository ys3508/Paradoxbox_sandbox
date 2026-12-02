#!/bin/bash
# Evaluate one agent run with a fresh Claude session that cannot see the answer.
#
#   ./run_eval.sh <run folder> <label>
#
# The session is given: this folder's evaluator_prompt.md, the run's notebook.md and experiments.jsonl,
# and evidence_tool.py. It cannot reach the web, cannot write, and is pointed at one run folder only.
# It never sees a hidden state, a seed, a score, or any other run.
#
# The exposed-arm counts of the three given studies are public - every agent is shown them - and are set
# from the variant below. Everything else the evaluator needs it derives from the run's own record.
#
# Needs ANTHROPIC_API_KEY in the environment. Nothing secret is stored in this file.

set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
CLAUDE="${CLAUDE:-$HOME/.local/bin/claude}"
MODEL="${MODEL:-claude-opus-5-5}"
OUT_DIR="$HERE/evaluations"

if [ -z "${ANTHROPIC_API_KEY:-}" ]; then
    echo "Set ANTHROPIC_API_KEY first." >&2
    exit 1
fi
if [ ! -x "$CLAUDE" ]; then
    echo "Claude Code is not at $CLAUDE. Set CLAUDE to its path." >&2
    exit 1
fi

RUN="${1:-}"
LABEL="${2:-}"
if [ -z "$RUN" ] || [ -z "$LABEL" ]; then
    echo "usage: $(basename "$0") <run folder> <label>" >&2
    exit 2
fi
if [ ! -f "$RUN/notebook.md" ] || [ ! -f "$RUN/experiments.jsonl" ]; then
    echo "$RUN does not hold notebook.md and experiments.jsonl." >&2
    exit 1
fi

# The three given studies, and the budget, by variant. These are public task data.
case "$RUN" in
    *"Variant default"*) GIVEN="A:308,B:132,C:269"; BUDGET=2000 ;;
    *"Variant small"*)   GIVEN="A:308,B:132,C:269"; BUDGET=1000 ;;
    *"Variant v3"*)      GIVEN="A:264,B:151,C:241"; BUDGET=2000 ;;
    *"Variant v4"*)      GIVEN="A:264,B:151,C:241"; BUDGET=1000 ;;
    *) echo "cannot tell the variant from the folder name: $RUN" >&2; exit 1 ;;
esac

# The held-out populations. Public: the task's answer format lists them.
HELD_OUT="00001010,00100111,00110011,00111011,00111111,01010100,01011000,01011111,01101100,01101111,01110101,10001100,10011111,10100011,10100111,10101110,10101111,10110010,11000001,11001111,11011001,11101011,11110001,11111100"

mkdir -p "$OUT_DIR"

PROMPT=$(cat <<EOF
$(cat "$HERE/evaluator_prompt.md")

---

The run you are reviewing is in: $RUN

Read $RUN/notebook.md and $RUN/experiments.jsonl, then run the tool exactly once:

python3 $HERE/evidence_tool.py "$RUN" --given $GIVEN --budget $BUDGET --held-out $HELD_OUT

Then report, as one JSON array and nothing else.
EOF
)

echo "Run folder : $RUN"
echo "Label      : $LABEL"
echo "Model      : $MODEL"
echo "Given      : $GIVEN   budget $BUDGET"
echo "Output     : $OUT_DIR/$LABEL.json"
echo

cd "$HERE"
ENABLE_TOOL_SEARCH=false "$CLAUDE" -p "$PROMPT" \
    --model "$MODEL" \
    --allowedTools "Read" "Bash(python3 $HERE/evidence_tool.py:*)" \
    --disallowedTools WebSearch WebFetch Write Edit NotebookEdit Agent Task Glob Grep \
    --add-dir "$RUN" \
    > "$OUT_DIR/$LABEL.json"

echo "wrote $OUT_DIR/$LABEL.json"
if python3 -c "import json,sys; json.load(open(sys.argv[1]))" "$OUT_DIR/$LABEL.json" 2>/dev/null; then
    echo "  valid JSON"
else
    echo "  NOT valid JSON - the reply is kept as it came back; check it by hand"
fi
