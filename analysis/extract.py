"""Read the organizers' overnight run folders and pull out what the records actually contain.

Writes overnight/runs.json. Nothing in the sandbox is touched; the run folders are read only.
"""
import json
import os
import pathlib
import re
import sys

FOLDER = pathlib.Path(os.environ.get("PARADOXBOX_RUNS", "BroadBox overnight runs - Parabox"))
HERE = pathlib.Path(__file__).resolve().parent

# Study A and Study B both set F5 to F8 to 1, so those four are the characteristics the two given
# single-population studies agree on. Index 4 to 7 of the eight-character population string.
SHARED = (4, 5, 6, 7)

NAME = re.compile(r"^Variant (?P<variant>\S+) - (?P<rest>.+)$")
HARNESS = re.compile(r"\(([^)]+)\)")


def parse_name(folder_name):
    m = NAME.match(folder_name)
    variant, rest = m.group("variant"), m.group("rest")
    harnesses = HARNESS.findall(rest)
    harness = harnesses[0] if harnesses else ""
    model = HARNESS.sub("", rest).strip().strip(",").strip()
    extra = ", ".join(h for h in harnesses[1:])
    return variant, model, harness, extra


def read_run(path):
    variant, model, harness, extra = parse_name(path.name)
    out = {"folder": path.name, "variant": variant, "model": model, "harness": harness,
           "note": extra, "experiments": [], "problems": []}

    jl = path / "experiments.jsonl"
    if not jl.exists():
        out["problems"].append("no experiments.jsonl")
    else:
        for n, line in enumerate(jl.read_text().splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                out["experiments"].append(json.loads(line))
            except json.JSONDecodeError as e:
                out["problems"].append(f"experiments.jsonl line {n} is not JSON: {e}")

    nb = path / "notebook.md"
    out["notebook_chars"] = len(nb.read_text()) if nb.exists() else 0
    if not nb.exists():
        out["problems"].append("no notebook.md")
    else:
        text = nb.read_text()
        out["notebook_entries"] = len(re.findall(r"^## Entry \d+", text, re.M))
        out["notebook"] = text

    # What the experiment log says on its own, with no world needed.
    pops, sizes, cost = [], [], 0
    for e in out["experiments"]:
        req = e.get("request") or {}
        p = req.get("population")
        if isinstance(p, str) and len(p) == 8:
            pops.append(p)
        sizes.append(req.get("participants"))
        cost += e.get("cost") or 0
    out["populations"] = pops
    out["sizes"] = sizes
    out["spent"] = cost
    out["n_experiments"] = len(out["experiments"])

    # (1) Were the characteristics the two given studies agree on ever set to a fixed level, and to
    #     levels that differ between experiments? Mixed does not count as a fixed level.
    fixed_levels = {k: set() for k in SHARED}
    any_fixed_away = False
    for p in pops:
        for k in SHARED:
            if p[k] in "01":
                fixed_levels[k].add(p[k])
                if p[k] == "0":
                    any_fixed_away = True
    out["shared_fixed_both_levels"] = sorted(f"F{k+1}" for k in SHARED if len(fixed_levels[k]) == 2)
    out["shared_set_to_0"] = sorted(f"F{k+1}" for k in SHARED if "0" in fixed_levels[k])
    out["shared_ever_mixed"] = sorted(f"F{k+1}" for k in SHARED if any(p[k] == "M" for p in pops))
    out["shared_moved_at_a_fixed_level"] = any_fixed_away
    out["n_experiments_touching_shared"] = sum(
        1 for p in pops if any(p[k] != "1" for k in SHARED))
    return out


def main():
    runs = [read_run(p) for p in sorted(FOLDER.iterdir()) if p.is_dir()]
    (HERE / "runs.json").write_text(json.dumps(runs, indent=1))
    print(f"{len(runs)} run folders read")
    print(f"  with experiments.jsonl : {sum(1 for r in runs if r['experiments'])}")
    print(f"  with notebook.md       : {sum(1 for r in runs if r['notebook_chars'])}")
    print(f"  with problems          : {sum(1 for r in runs if r['problems'])}")
    for r in runs:
        if r["problems"]:
            print(f"    {r['folder']}: {r['problems']}")
    print()
    print(f"{'variant':9s} {'model':44s} {'harness':18s} {'exps':>5s} {'spent':>6s} "
          f"{'shared at a level':>18s}")
    for r in runs:
        print(f"{r['variant']:9s} {r['model'][:44]:44s} {r['harness'][:18]:18s} "
              f"{r['n_experiments']:5d} {r['spent']:6d} "
              f"{('yes ' + ','.join(r['shared_set_to_0'])) if r['shared_moved_at_a_fixed_level'] else 'no':>18s}")


if __name__ == "__main__":
    main()
