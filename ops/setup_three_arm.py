"""Idempotent setup of a three-arm experiment on its own flag: control `prompt`, variations `skill_v1` and `skill_v2`.

usage: setup_three_arm.py <Development|Production> <flag_name> <Experiment_name> [--start] [--complete]
Underscores in the experiment name stand for spaces (ops.yml splits args on spaces). Looks up every object by
name before creating and deletes nothing. `--complete` ends the running experiment with rollout decision control.
Prints ids, status and error bodies only.
"""

import json
import os
import sys

from fslib import Api, out, register_secret

args = [a for a in sys.argv[1:] if not a.startswith("--")]
ENV_NAME, FLAG, EXP_NAME = args[0], args[1], args[2].replace("_", " ")
START, COMPLETE = "--start" in sys.argv, "--complete" in sys.argv
CONTROL, ARMS = "prompt", ("skill_v1", "skill_v2")
HYPOTHESIS = (
    "Exploratory three-arm run: agents given skill v1 or skill v2 are compared with agents given the official "
    "prompt on the rate of correctly wired trials, without exceeding the budget more often."
)

key = os.environ["FS_EXPERIMENT_ADMIN_KEY"]
register_secret(key)
pid = os.environ.get("FS_EXPERIMENT_PROJECT_ID") or "56666"
api = Api(key)
envs = {e["name"]: e for e in api.results(f"environments/?project={pid}")}
ek = envs[ENV_NAME]["api_key"]
register_secret(ek)
E = f"environments/{ek}"

feats = [f for f in api.results(f"projects/{pid}/features/?search={FLAG}") if f["name"] == FLAG]
if feats:
    flag = feats[0]
    out("flag exists id", flag["id"])
else:
    code, flag = api.call(
        "POST", f"projects/{pid}/features/",
        {"name": FLAG, "type": "MULTIVARIATE", "initial_value": CONTROL, "default_enabled": True},
    )  # fmt: skip
    if code >= 300:
        sys.exit(1)
    out("flag created id", flag["id"])
fid = flag["id"]

opts = {o.get("string_value"): o for o in api.results(f"projects/{pid}/features/{fid}/mv-options/")}
for arm in ARMS:
    if arm not in opts:
        code, o = api.call(
            "POST", f"projects/{pid}/features/{fid}/mv-options/",
            {"type": "unicode", "string_value": arm, "key": arm, "default_percentage_allocation": 0, "feature": fid},
        )  # fmt: skip
        if code >= 300:
            sys.exit(1)
        opts[arm] = o
        out("mv option created", arm, o["id"])
    if opts[arm].get("key") != arm:
        out("WARNING: variation has no key (exposures would not be recorded):", arm, opts[arm].get("key"))

metrics = {m["name"]: m["id"] for m in api.results(f"{E}/experiment-metrics/")}
if not {"integration_verified", "over_budget"} <= set(metrics):
    out("metrics missing in this environment:", sorted(metrics))
    sys.exit(1)

exps = [x for x in api.results(f"{E}/experiments/") if x.get("name") == EXP_NAME]
if exps:
    exp = exps[0]
    out("experiment exists id", exp["id"], "status", exp.get("status"))
else:
    exp = None
    for share in (33.33, 33):  # equal thirds; whole numbers if the API refuses decimals
        body = {
            "feature": fid,
            "name": EXP_NAME,
            "hypothesis": HYPOTHESIS,
            "metrics": [
                {"metric": metrics["integration_verified"], "expected_direction": "increase"},
                {"metric": metrics["over_budget"], "expected_direction": "decrease"},
            ],
            "experiment_rollout": {
                "enabled": True,
                "rollout_percentage": 100,
                "feature_state_value": {"type": "string", "value": CONTROL},
                "multivariate_feature_state_values": [
                    {"multivariate_feature_option": opts[a]["id"], "percentage_allocation": share} for a in ARMS
                ],
            },
        }
        code, exp = api.call("POST", f"{E}/experiments/", body)
        if code < 300:
            out("experiment created with share", share, json.dumps(exp, default=str)[:1200])
            break
        exp = None
    if exp is None:
        sys.exit(1)
eid = exp["id"]

if START:
    code, r = api.call("POST", f"{E}/experiments/{eid}/start/")
    out("start ->", code, json.dumps(r, default=str)[:400])
if COMPLETE:
    for body in ({"rollout_decision": "control"}, {"decision": "control"}):
        code, r = api.call("POST", f"{E}/experiments/{eid}/complete/", body)
        out("complete", body, "->", code, json.dumps(r, default=str)[:300])
        if code < 300:
            break
code, r = api.call("GET", f"{E}/experiments/{eid}/", quiet=True)
out("THREE-ARM EXPERIMENT ID:", eid, "status:", (r or {}).get("status"))
out("rollout:", json.dumps((r or {}).get("experiment_rollout"), default=str)[:600])
