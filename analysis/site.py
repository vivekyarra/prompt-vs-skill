"""Build the results site (docs/index.html): one self-contained page with every experiment and every trial.

All numbers come from the committed data files. Primary-run corrections (data/corrections.jsonl) are applied the same
way as scripts/check_readme_numbers.py. Trials that ended in a runner error are listed but not counted in pass rates.

Usage: python analysis/site.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import beta_binomial_diff, beta_interval  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/vivekyarra/prompt-vs-skill"

EXPERIMENTS = [
    {"key": "primary", "file": "data/trials.jsonl", "fs": 728, "env": "Production", "model": "MiniMax M3.1 Flash",
     "title": "Primary experiment", "kind": "Pre-registered", "skill": "skill v1"},
    {"key": "replication", "file": "data/replication.jsonl", "fs": 1142, "env": "Production", "model": "MiniMax M3.1 Flash",
     "title": "Replication", "kind": "Pre-registered", "skill": "skill v1"},
    {"key": "minimax27", "file": "data/three_arm_minimax.jsonl", "fs": 2165, "env": "Development", "model": "MiniMax M2.7",
     "title": "Three arms on MiniMax M2.7", "kind": "Exploratory"},
    {"key": "minimax27c", "file": "data/three_arm_minimax_confirmation.jsonl", "fs": 2736, "env": "Development",
     "model": "MiniMax M2.7", "title": "Confirmation run on MiniMax M2.7", "kind": "Exploratory"},
    {"key": "deepseek3", "file": "data/three_arm_deepseek.jsonl", "fs": 2104, "env": "Development", "model": "DeepSeek V4 Flash",
     "title": "Three arms on DeepSeek V4 Flash", "kind": "Exploratory"},
    {"key": "deepseek2", "file": "data/deepseek_skill_v2.jsonl", "fs": 2088, "env": "Development", "model": "DeepSeek V4 Flash",
     "title": "Prompt against skill v2 on DeepSeek V4 Flash", "kind": "Exploratory", "skill": "skill v2"},
]
ARM_LABEL = {"prompt": "Official prompt", "skill_v1": "Skill v1", "skill_v2": "Skill v2"}
ARM_ORDER = ["prompt", "skill_v1", "skill_v2"]


def jl(rel: str) -> list[dict]:
    p = ROOT / rel
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def arm_of(rec: dict, skill_label: str | None) -> str:
    if rec.get("arm"):
        return rec["arm"]
    if rec.get("variant") == "prompt":
        return "prompt"
    return "skill_v2" if skill_label == "skill v2" else "skill_v1"


def build() -> dict:
    fixed = {c["trial_id"] for c in jl("data/corrections.jsonl") if c.get("new_passed")}
    exps, trials = [], []
    for e in EXPERIMENTS:
        rows = jl(e["file"])
        if not rows:
            continue
        arms = {}
        for r in rows:
            a = arm_of(r, e.get("skill"))
            err = bool(r.get("runner_error"))
            ok = bool(r.get("passed")) or (e["key"] == "primary" and r["trial_id"] in fixed)
            first = next((c for c, v in sorted((r.get("checks") or {}).items()) if v is False and c != "C7"), "")
            run_id = r["trial_id"].split("-")[1] if r["trial_id"].count("-") >= 2 else ""
            trials.append([r["trial_id"], e["key"], a, r.get("stack") or "", 2 if err and e["kind"] != "Pre-registered" else int(ok), r.get("turns") or 0,
                           round(((r.get("input_tokens") or 0) + (r.get("output_tokens") or 0)) / 1e6, 2),
                           round((r.get("duration_s") or 0) / 60, 1), "" if ok or err else first, run_id])
            if err and e["kind"] != "Pre-registered":  # exploratory runs report completed trials; pre-registered runs count every record
                arms.setdefault(a, [0, 0, 0])[2] += 1
                continue
            s = arms.setdefault(a, [0, 0, 0])
            s[0] += ok
            s[1] += 1
        out_arms = []
        for a in ARM_ORDER:
            if a not in arms or not arms[a][1]:
                continue
            s, n, errs = arms[a]
            lo, hi = beta_interval(s, n)
            out_arms.append({"arm": a, "label": ARM_LABEL[a], "pass": s, "n": n, "rate": s / n, "lo": lo, "hi": hi, "errors": errs})
        diffs = []
        base = next((x for x in out_arms if x["arm"] == "prompt"), None)
        for x in out_arms:
            if base and x is not base:
                d = beta_binomial_diff(base["pass"], base["n"], x["pass"], x["n"])
                diffs.append({"label": f"{x['label']} minus prompt", "mean": d["mean_diff"], "lo": d["ci_low"], "hi": d["ci_high"],
                              "p": d["p_b_better"]})
        exps.append({k: e[k] for k in ("key", "fs", "env", "model", "title", "kind")} | {"arms": out_arms, "diffs": diffs,
                                                                                              "records": len(rows)})
    return {"experiments": exps, "trials": trials, "repo": REPO_URL}


def main() -> int:
    data = build()
    tpl = (Path(__file__).resolve().parent / "site_template.html").read_text(encoding="utf-8")
    html = tpl.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    (ROOT / "docs" / "index.html").write_text(html, encoding="utf-8", newline="\n")
    n = len(data["trials"])
    print(f"wrote docs/index.html: {len(data['experiments'])} experiments, {n} trial records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
