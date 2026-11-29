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
        "notes": ["Flagsmith's result (snapshot `data/flagsmith_three_arm_deepseek_results.json`): control 83 of 107 exposures (77.6%), "
                  "skill_v1 93 of 105 (88.6%), skill_v2 100 of 110 (90.9%); winning variation skill_v2, 99% chance to be best. "
                  "Flagsmith's pass counts are the same as our log. Its exposure counts include the provider-error trials, which fell "
                  "more on the prompt arm, so its gap is larger than the completed-trial gap above."],
    },
    {
        "file": "data/three_arm_minimax.jsonl",
        "title": "Three arms on MiniMax M2.7 (Run J)",
        "what": "Prompt, skill v1 and skill v2, one third each, assigned by Flagsmith flag "
                "`onboarding_method_three_arm_minimax` (experiment 2165, Development environment). "
                "MiniMax M2.7 is in the same model family as the primary model (MiniMax M3.1 Flash) but is a different model.",
        "notes": ["Flagsmith's result (snapshot `data/flagsmith_three_arm_minimax_results.json`): control 5 of 114 exposures (4.4%), "
                  "skill_v1 27 of 124 (21.8%), skill_v2 31 of 105 (29.5%); winning variation skill_v2, 97% chance to be best. "
                  "Flagsmith's pass counts are the same as our log.",
                  "Why the prompt arm fails on this model: [minimax-m27-failures.md](minimax-m27-failures.md)."],
    },
    {
        "file": "data/deepseek_skill_v2.jsonl",
        "title": "Prompt against skill v2 on DeepSeek V4 Flash (Run B)",
        "what": "Two arms assigned by Flagsmith flag `onboarding_method` (experiment 2088, Development environment); "
                "the skill arm installed skill v2.",
        "notes": ["Flagsmith's result (snapshot `data/flagsmith_deepseek_skill_v2_results.json`): control 26 of 29, skill 10 of 11, the same as our log."],
    },
    {
        "file": "data/three_arm_minimax_confirmation.jsonl",
        "title": "Confirmation run on MiniMax M2.7 (Run K)",
        "what": "A repeat of Run J as a separate Flagsmith experiment, declared after the Run J result was known: flag "
                "`onboarding_method_three_arm_minimax_2` (experiment 2736, Development environment).",
        "rerun": False,
        "notes": ["Flagsmith's counts (snapshot `data/flagsmith_three_arm_minimax_confirmation_results.json`): control 4 of 97 exposures (4.1%), "
                  "skill_v1 20 of 120 (16.7%), skill_v2 29 of 113 (25.7%). Flagsmith's pass counts are the same as our log.",
                  "Confirmed by the test declared before the run: each skill arm has a higher pass rate than the prompt arm, "
                  "and the 95% credible interval of each difference excludes zero."],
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
    allrecs = load(ROOT / run["file"])
    if not allrecs:
        return []
    recs = [r for r in allrecs if not r.get("runner_error")]  # completed trials
    errs = [r for r in allrecs if r.get("runner_error")]
    arms = [a for a in ARM_ORDER if any(arm_of(r) == a for r in allrecs)]
    by = {a: [r for r in recs if arm_of(r) == a] for a in arms}
    counts = {a: (sum(1 for r in by[a] if r.get("passed")), len(by[a])) for a in arms}
    models = sorted({str(r.get("model")) for r in allrecs})
    run_ids = sorted({str(r.get("trial_id", "")).split("-")[1] for r in allrecs if str(r.get("trial_id", "")).count("-") >= 2})
    out = [f"## {run['title']}", "", run["what"], "",
           f"- Completed trials: {len(recs)}, model `{', '.join(models)}`. Records: `{run['file']}`.",
           f"- `trials` runs: {', '.join(run_ids)}.", "",
           "| Arm | Passed | Rate | 95% credible interval | Median turns | Median tokens | Median minutes | Time limit reached |",
           "|---|---|---|---|---|---|---|---|"]
    for a in arms:
        s, n = counts[a]
        lo, hi = beta_interval(s, n, seed=seed)
        rs = by[a]
        out.append(
            f"| {ARM_LABEL[a]} | {s}/{n} | {pct(s / n)} | [{pct(lo)}, {pct(hi)}] | {med([r.get('turns') for r in rs])} | "
            f"{med([tokens(r) for r in rs])} | {med([(r.get('duration_s') or 0) / 60 for r in rs], 1)} | "
            f"{sum(1 for r in rs if (r.get('limit_hit') or 'none') != 'none')} |")
    out += ["", "| Comparison | Difference in pass rate | 95% credible interval | P(first is better) |", "|---|---|---|---|"]
    pairs = [(a, "prompt") for a in arms if a != "prompt"]
    if "skill_v1" in arms and "skill_v2" in arms:
        pairs.append(("skill_v2", "skill_v1"))
    for b, a in pairs:
        d = beta_binomial_diff(*counts[a], *counts[b], seed=seed)
        out.append(f"| {ARM_LABEL[b]} minus {ARM_LABEL[a]} | {d['mean_diff']:+.3f} | [{d['ci_low']:+.3f}, {d['ci_high']:+.3f}] | "
                   f"{'>99.9%' if d['p_b_better'] > 0.999 else pct(d['p_b_better'])} |")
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
            if r.get("passed"):
                continue
            failed = [c for c, ok in sorted((r.get("checks") or {}).items()) if ok is False and c != "C7"]
            key = failed[0] if failed else "no check result"
            fails.setdefault(key, {}).setdefault(a, 0)
            fails[key][a] += 1
    if fails:
        out += ["", "First failed check of each failed trial:", "",
                "| First failed check | " + " | ".join(ARM_LABEL[a] for a in arms) + " |", "|---|" + "---|" * len(arms)]
        for key in sorted(fails):
            out.append(f"| {key} | " + " | ".join(str(fails[key].get(a, 0)) for a in arms) + " |")
    ns = [counts[a][1] for a in arms]
    exp = sum(ns) / len(ns)
    chi = sum((n - exp) ** 2 / exp for n in ns)
    p_srm = math.erfc(math.sqrt(chi / 2)) if len(ns) == 2 else math.exp(-chi / 2)  # chi-square, 1 or 2 degrees of freedom
    out += ["", "Notes:", "",
            f"- Sample ratio: {', '.join(f'{ARM_LABEL[a]} {counts[a][1]}' for a in arms)} against an equal split; "
            f"chi-square = {chi:.2f}, p = {p_srm:.4f}" + (" (a mismatch; read this run with extra care)." if p_srm < 0.01 else " (OK).")]
    if errs:
        e = {a: sum(1 for r in errs if arm_of(r) == a) for a in arms}
        full = {a: (counts[a][0], counts[a][1] + e[a]) for a in arms}
        out.append(
            f"- {len(errs)} further trials ended in a model-provider error before the agent finished "
            f"({', '.join(f'{ARM_LABEL[a]} {e[a]}' for a in arms)}) " + ("and were re-run as declared in `EXPERIMENT.md`" if run.get("rerun", True) else "and, as declared for this run, were not re-run") + "; their records are in the same "
            "file with `runner_error: true`. Flagsmith counted them as exposures without a conversion. With them counted as not passed: "
            + ", ".join(f"{ARM_LABEL[a]} {full[a][0]}/{full[a][1]} ({pct(full[a][0] / full[a][1])})" for a in arms) + ".")
    medtok = {a: _mmp([tokens(r) for r in by[a]])["median"] for a in arms if by[a]}
    if "prompt" in medtok:
        cheaper = [f"{ARM_LABEL[a]} {100 * (1 - medtok[a] / medtok['prompt']):.0f}% fewer" for a in arms if a != "prompt" and medtok[a] < medtok["prompt"]]
        ob = ", ".join(f"{ARM_LABEL[a]} {sum(1 for r in by[a] if r.get('over_budget'))}" for a in arms)
        out.append("- Cost: median tokens per trial against the prompt arm: " + (", ".join(cheaper) if cheaper else "no skill arm used fewer")
                   + f". Guardrail `over_budget` fired in: {ob} trials.")
    for note in run.get("notes", []):
        out.append(f"- {note}")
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
