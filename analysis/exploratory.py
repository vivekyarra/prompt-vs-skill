"""Report the exploratory runs (declared in EXPERIMENT.md after the freeze) from our own trial log.

Each run is one JSONL file of trial records. Arms come from the record: `arm` when present (three-arm runs:
`skill_v1`, `skill_v2`), else `variant` (`prompt`, `skill`). Runner errors are counted as not passed, as declared.
Intervals use the same Beta(1,1) posterior and Monte Carlo as analysis/analyze.py. No verdict is computed.

Usage: python analysis/exploratory.py --out docs/exploratory-runs.md
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import _mmp, beta_binomial_diff, beta_interval  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ARM_ORDER = ["prompt", "skill", "skill_v1", "skill_v2"]
ARM_LABEL = {"prompt": "prompt", "skill": "skill v2", "skill_v1": "skill v1", "skill_v2": "skill v2"}
STACKS = ["react", "node", "python"]

RUNS = [
    {
        "file": "data/three_arm_deepseek.jsonl",
        "title": "Three arms on DeepSeek V4 Flash (Runs C to I)",
        "what": "Prompt, skill v1 and skill v2, one third each, assigned by Flagsmith flag "
                "`onboarding_method_three_arm` (experiment 2104, Development environment).",
    },
    {
        "file": "data/three_arm_minimax.jsonl",
        "title": "Three arms on MiniMax M2.7 (Run J)",
        "what": "Prompt, skill v1 and skill v2, one third each, assigned by Flagsmith flag "
                "`onboarding_method_three_arm_minimax` (experiment 2165, Development environment). "
                "MiniMax M2.7 is in the same model family as the primary model (MiniMax M3.1 Flash) but is a different model.",
    },
    {
        "file": "data/deepseek_skill_v2.jsonl",
        "title": "Prompt against skill v2 on DeepSeek V4 Flash (Run B)",
        "what": "Two arms assigned by Flagsmith flag `onboarding_method` (experiment 2088, Development environment); "
                "the skill arm installed skill v2.",
    },
    {
        "file": "data/three_arm_glm.jsonl",
        "title": "Three arms on GLM 5.3 Flash (Run K)",
        "what": "Prompt, skill v1 and skill v2, one third each, assigned by Flagsmith.",
    },
]


def arm_of(rec: dict) -> str:
    return rec.get("arm") or rec.get("variant") or "unknown"


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def tokens(rec: dict) -> float:
    return (rec.get("input_tokens") or 0) + (rec.get("output_tokens") or 0)


def med(vals: list[float], digits: int = 0) -> str:
    m = _mmp([v for v in vals if v is not None])
    return "n/a" if not m else f"{m['median']:.{digits}f}"


def section(run: dict, seed: int) -> list[str]:
    recs = load(ROOT / run["file"])
    if not recs:
        return []
    arms = [a for a in ARM_ORDER if any(arm_of(r) == a for r in recs)]
    by = {a: [r for r in recs if arm_of(r) == a] for a in arms}
    counts = {a: (sum(1 for r in by[a] if r.get("passed")), len(by[a])) for a in arms}
    models = sorted({str(r.get("model")) for r in recs})
    run_ids = sorted({str(r.get("trial_id", "")).split("-")[1] for r in recs if str(r.get("trial_id", "")).count("-") >= 2})
    out = [f"## {run['title']}", "", run["what"], "",
           f"- Records: {len(recs)} in `{run['file']}`, model `{', '.join(models)}`, `trials` runs {', '.join(run_ids)}.",
           f"- Runner errors (counted as not passed): {sum(1 for r in recs if r.get('runner_error'))}. "
           f"Trials that hit a limit: {sum(1 for r in recs if (r.get('limit_hit') or 'none') != 'none')}.", "",
           "| Arm | Passed | Rate | 95% credible interval | Median turns | Median tokens | Median minutes | Runner errors | Limit hit |",
           "|---|---|---|---|---|---|---|---|---|"]
    for a in arms:
        s, n = counts[a]
        lo, hi = beta_interval(s, n, seed=seed)
        rs = by[a]
        out.append(
            f"| {ARM_LABEL[a]} | {s}/{n} | {pct(s / n)} | [{pct(lo)}, {pct(hi)}] | {med([r.get('turns') for r in rs])} | "
            f"{med([tokens(r) for r in rs])} | {med([(r.get('duration_s') or 0) / 60 for r in rs], 1)} | "
            f"{sum(1 for r in rs if r.get('runner_error'))} | {sum(1 for r in rs if (r.get('limit_hit') or 'none') != 'none')} |")
    ns = [counts[a][1] for a in arms]
    exp = sum(ns) / len(ns)
    chi = sum((n - exp) ** 2 / exp for n in ns)
    p_srm = math.erfc(math.sqrt(chi / 2)) if len(ns) == 2 else math.exp(-chi / 2)  # chi-square, 1 or 2 degrees of freedom
    out += ["", f"Sample ratio: {', '.join(f'{ARM_LABEL[a]} {counts[a][1]}' for a in arms)} against an equal split; "
            f"chi-square = {chi:.2f}, p = {p_srm:.4f}. " + ("**Mismatch**: the arms are not the equal sizes the flag was set to, "
            "so read this run with extra care." if p_srm < 0.01 else "OK.")]
    for note in run.get("notes", []):
        out += ["", note]
    out += ["", "| Comparison | Difference in pass rate | 95% credible interval | P(first is better) |", "|---|---|---|---|"]
    pairs = [(a, "prompt") for a in arms if a != "prompt"]
    if "skill_v1" in arms and "skill_v2" in arms:
        pairs.append(("skill_v2", "skill_v1"))
    for b, a in pairs:
        d = beta_binomial_diff(*counts[a], *counts[b], seed=seed)
        out.append(f"| {ARM_LABEL[b]} minus {ARM_LABEL[a]} | {d['mean_diff']:+.3f} | [{d['ci_low']:+.3f}, {d['ci_high']:+.3f}] | "
                   f"{pct(d['p_b_better'])} |")
    out += ["", "| Stack | " + " | ".join(ARM_LABEL[a] for a in arms) + " |", "|---|" + "---|" * len(arms)]
    for st in STACKS:
        cells = []
        for a in arms:
            rs = [r for r in by[a] if r.get("stack") == st]
            cells.append(f"{sum(1 for r in rs if r.get('passed'))}/{len(rs)}")
        out.append(f"| {st} | " + " | ".join(cells) + " |")
    fails: dict[str, dict[str, int]] = {}
    for a in arms:
        for r in by[a]:
            if r.get("passed") or r.get("runner_error"):
                continue
            failed = [c for c, ok in sorted((r.get("checks") or {}).items()) if ok is False and c != "C7"]
            key = failed[0] if failed else "no check result"
            fails.setdefault(key, {}).setdefault(a, 0)
            fails[key][a] += 1
    if fails:
        out += ["", "First failed check of each failed trial (runner errors excluded):", "",
                "| First failed check | " + " | ".join(ARM_LABEL[a] for a in arms) + " |", "|---|" + "---|" * len(arms)]
        for key in sorted(fails):
            out.append(f"| {key} | " + " | ".join(str(fails[key].get(a, 0)) for a in arms) + " |")
    out.append("")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/exploratory-runs.md")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args(argv)
    lines = [
        "# Exploratory runs after the freeze",
        "",
        "Generated by `analysis/exploratory.py` from our own trial log. Every run here was declared in `EXPERIMENT.md` "
        "before its first trial, ran as its own Flagsmith experiment, and is exploratory: it is never pooled with the "
        "primary result or the replication, and it gives no verdict. Runner errors count as not passed. "
        "These runs used other models than the primary experiment, so they answer a different question: does the "
        "pattern hold on another model?",
        "",
    ]
    for run in RUNS:
        lines += section(run, args.seed)
    (ROOT / args.out).write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
