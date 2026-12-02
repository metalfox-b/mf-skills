#!/usr/bin/env python3
"""Score a with-vs-without skill test. Stdlib only.

Usage: score-runs.py results.json [--min-gain 1] [--max-cost-ratio 2.0] [--min-runs 3]

results.json:
{
  "skill": "game-e2e-testing", "task": "three-hit-combo-replay@<commit>", "model": "<model + settings>",
  "checks": ["replay_pass", "negative_control_fails", "repeat_same_hash"],
  "load_marker": "game-e2e-testing/SKILL.md",          # optional, default "<skill>/SKILL.md"
  "runs": [
    {"id": "wo1", "arm": "without", "passed": ["replay_pass"], "tokens": 41000, "seconds": 310},
    {"id": "w1", "arm": "with", "loaded": true, "passed": ["replay_pass", "repeat_same_hash"], "tokens": 52000, "seconds": 380},
    {"id": "w2", "arm": "with", "transcript": "runs/w2/transcript.txt", "passed": []}   # loaded is grepped from transcript
  ]
}
Prints a markdown report (paste it into evals/<skill>/<date>.md) and a final VERDICT line.
"""
import json, statistics as st, sys, argparse, pathlib

ap = argparse.ArgumentParser()
ap.add_argument("results"); ap.add_argument("--min-gain", type=float, default=1)
ap.add_argument("--max-cost-ratio", type=float, default=2.0); ap.add_argument("--min-runs", type=int, default=3)
a = ap.parse_args()
d = json.load(open(a.results)); checks = d["checks"]
marker = d.get("load_marker", f'{d["skill"]}/SKILL.md')

def loaded(r):
    if r["arm"] == "without": return None
    if "loaded" in r: return bool(r["loaded"])
    if "transcript" in r: return marker in pathlib.Path(r["transcript"]).read_text(errors="ignore")
    raise SystemExit(f'run {r["id"]}: "with" run needs "loaded" or "transcript"')

runs = d["runs"]
for r in runs:
    r["_loaded"] = loaded(r)
    bad = [c for c in r.get("passed", []) if c not in checks]
    if bad: raise SystemExit(f'run {r["id"]}: unknown checks {bad}')
misses = [r["id"] for r in runs if r["arm"] == "with" and r["_loaded"] is False]
wo = [r for r in runs if r["arm"] == "without"]
w = [r for r in runs if r["arm"] == "with" and r["_loaded"]]

print(f'# {d["skill"]}: with vs without\n\nTask: {d.get("task","?")}  Model: {d.get("model","?")}\n')
print("| run | arm | skill loaded | " + " | ".join(checks) + " | passed | tokens | seconds |")
print("|---|---|---|" + "---|" * len(checks) + "---|---|---|")
for r in runs:
    p = set(r.get("passed", []))
    ld = {None: "n/a", True: "yes", False: "NO (discarded)"}[r["_loaded"]]
    print(f'| {r["id"]} | {r["arm"]} | {ld} | ' + " | ".join("pass" if c in p else "fail" for c in checks)
          + f' | {len(p)}/{len(checks)} | {r.get("tokens","?")} | {r.get("seconds","?")} |')

def med(rs, k):
    v = [r[k] for r in rs if isinstance(r.get(k), (int, float))]
    return st.median(v) if v else None
n = lambda rs: [len(r.get("passed", [])) for r in rs]
if len(wo) < a.min_runs or len(w) < a.min_runs:
    print(f"\nVERDICT: INCOMPLETE (need {a.min_runs}+ per arm; have {len(wo)} without, {len(w)} loaded with). "
          f"Silent misses to re-run: {misses or 'none'}"); sys.exit(2)
mw, mwo = st.median(n(w)), st.median(n(wo))
print(f"\nMedian checks passed: without {mwo}, with {mw} (of {len(checks)}). Silent misses discarded: {misses or 'none'}\n")
print("| check | without | with |\n|---|---|---|")
better, worse = [], []
for c in checks:
    x = sum(c in r.get("passed", []) for r in wo); y = sum(c in r.get("passed", []) for r in w)
    print(f"| {c} | {x}/{len(wo)} | {y}/{len(w)} |")
    (better if y > x else worse if y < x else []).append(c)
cost = {k: (med(w, k), med(wo, k)) for k in ("tokens", "seconds")}
ratios = {k: v[0] / v[1] for k, v in cost.items() if v[0] and v[1]}
print("\nCost (median with / without): " + (", ".join(f"{k} x{v:.2f}" for k, v in ratios.items()) or "unknown"))
if mwo == len(checks): v = "DROP (baseline already passes every check: task too easy, or skill unneeded; try a harder task before concluding)"
elif mw - mwo >= a.min_gain and not worse: v = "KEEP"
elif not better and mw <= mwo: v = "DROP"
else: v = "REVISE"
if v == "KEEP" and any(r > a.max_cost_ratio for r in ratios.values()): v = "KEEP (but cost is high: slim the skill)"
print(f"Improved: {better or 'none'}. Regressed: {worse or 'none'}.\nVERDICT: {v}")
