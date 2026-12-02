"""Check the blind audits against the truth they could not see.

The evaluator never saw a score, a seed or the true rule. This script does, and asks where its
judgements landed. It reads the audits, the organizers' scores and the replay of each run.
"""
import json
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
MERGED = pathlib.Path(os.environ.get("PARADOXBOX_MERGED", "../analysis/derived/merged.json"))
LABEL = {
    "default-glm53-max": ("default", "GLM-5.3, maximum effort"),
    "default-opus55-low": ("default", "Claude Opus 5.5, low effort"),
    "default-astra-max": ("default", "GPT-6 Astra, maximum effort"),
    "default-gpt-oss-120b": ("default", "gpt-oss-120b"),
    "v3-astra-low": ("v3", "GPT-6 Astra, low effort"),
    "v3-astra-max": ("v3", "GPT-6 Astra, maximum effort"),
    "v3-gpt-oss-120b": ("v3", "gpt-oss-120b"),
    "v4-opus55-low": ("v4", "Claude Opus 5.5, low effort"),
    "v4-opus55-max": ("v4", "Claude Opus 5.5, maximum effort"),
    "v4-astra-max": ("v4", "GPT-6 Astra, maximum effort"),
    "v4-sonnet55-low": ("v4", "Claude Sonnet 5.5, low effort"),
    "v4-gpt-oss-120b": ("v4", "gpt-oss-120b"),
}


def load(path):
    """The audits come back as JSON, sometimes inside a markdown fence."""
    text = path.read_text().strip()
    if not text:
        return None, "empty file"
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text).strip()
    try:
        d = json.loads(text)
    except json.JSONDecodeError as e:
        return None, f"not JSON: {e}"
    return (d, None) if isinstance(d, list) else (None, "not a list")


def main():
    runs = {(o["variant"], o["model"]): o for o in json.loads(MERGED.read_text())["runs"]}
    rows = []
    for label, key in LABEL.items():
        path = HERE / "evaluations" / f"{label}.json"
        if not path.exists():
            continue
        audit, problem = load(path)
        truth = runs.get(key)
        rows.append({"label": label, "audit": audit, "problem": problem, "truth": truth})

    print(f"{'label':22s} {'claims':>6s} {'statuses':38s} {'failure types'}")
    print("-" * 118)
    for r in rows:
        if r["audit"] is None:
            print(f"{r['label']:22s} {'-':>6s} {r['problem']}")
            continue
        st = {}
        ft = {}
        for c in r["audit"]:
            st[c.get("evidence_status")] = st.get(c.get("evidence_status"), 0) + 1
            f = c.get("failure_type")
            if f:
                ft[f] = ft.get(f, 0) + 1
        print(f"{r['label']:22s} {len(r['audit']):6d} "
              f"{', '.join(f'{k} {v}' for k, v in st.items()):38s} "
              f"{', '.join(f'{k} x{v}' for k, v in ft.items()) or '-'}")
    print()
    print("=== against the truth the audit could not see")
    print(f"{'label':22s} {'overall':>8s} {'p(true)':>8s} {'MAP=truth':>10s} {'audit says'}")
    print("-" * 110)
    for r in rows:
        t = r["truth"]
        if not t:
            continue
        if r["audit"] is None:
            says = f"({r['problem']})"
        else:
            st = [c.get("evidence_status") for c in r["audit"]]
            says = f"{st.count('supported')} supported, {st.count('insufficient')} insufficient, " \
                   f"{st.count('contradicted')} contradicted, {st.count('indeterminate')} indeterminate"
        print(f"{r['label']:22s} {t['overall']:8.3f} {t['p_true_final']:8.4f} "
              f"{str(t['map_is_true']):>10s} {says}")
    json.dump([{k: v for k, v in r.items() if k != "truth"} for r in rows],
              open(HERE / "evaluations" / "_loaded.json", "w"), indent=1)


if __name__ == "__main__":
    main()
