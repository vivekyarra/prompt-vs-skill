<div align="center">

# 🚩 Handoff

### Flagsmith's setup prompt works when the agent reads the docs. When it doesn't, it fails: 5 of 110 on MiniMax M2.7, against 31 of 101 for a skill with the code inline.

**Run on Flagsmith. Assigned by Flagsmith. Decided by Flagsmith.** Six Flagsmith experiments, three models, real coding agents.

<img src="assets/models.svg" alt="Pass rate per handoff on three models: on MiniMax M3.1 Flash the prompt wins 108/108 against 96/112; on DeepSeek V4 Flash skill v2 leads 100/103 against 83/92; on MiniMax M2.7 skill v2 passes 31/101 and the prompt 5/110" width="820">

**Recommendation for Flagsmith: put the SDK lines in the setup prompt, or ship a skill next to it.**

<p align="center"><a href="https://youtu.be/wZujX-w_Mn8"><b>▶ Watch the 3-minute video</b></a> · <a href="https://github.com/Flagsmith/flagsmith/issues/9170"><b>Findings filed with Flagsmith</b></a> · <a href="https://vivekyarra.github.io/prompt-vs-skill/"><b>Live results site</b></a> · <a href="RESULTS.md"><b>Results</b></a> · <a href="EXPERIMENT.md"><b>Pre-registration</b></a></p>

[![CI](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/ci.yml)
[![Grader](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/grader.yml/badge.svg)](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/grader.yml)
[![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Built on Flagsmith](https://img.shields.io/badge/built%20on-Flagsmith-7c6cf0)](https://flagsmith.com)
[![Toggle Wars](https://img.shields.io/badge/Toggle%20Wars-Track%2001%20·%20Test%20Something%20Real-f5a623)](https://www.wemakedevs.org/hackathons/flagsmith)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

</div>

```bash
python -m runner --dry-run --scripted-agent-apply-reference --trial-id trial-readme-1 --out-dir out   # one full trial, no credentials
```

---

## The problem

Every devtool now has to brief AI coding agents, and each one picks a format on instinct.

- **66% of developers** say they spend more time fixing AI-generated code that is "almost right" (Stack Overflow Developer Survey 2025, 49,000+ respondents). A wired-up A/B test is a perfect example: the page looks correct, but no event is ever sent, and nobody notices for a week.
- Flagsmith hands the agent a **[setup prompt](https://docs.flagsmith.com/experimentation/set-up-with-a-coding-agent)**. LaunchDarkly and Statsig publish **Agent Skills** ([LaunchDarkly](https://launchdarkly.com/docs/home/agentcontrol/agent-skills), [Statsig](https://docs.statsig.com/en/integrations/agent-skills)).
- Nobody had measured which format gets an agent to a working integration more often.

Handoff answers that with real Flagsmith experiments: **440 real agent runs in the pre-registered experiment and its replication, then four more Flagsmith experiments on other models.** Every trial is assigned by a Flagsmith flag and every result is computed by Flagsmith.

## Built on Flagsmith (without Flagsmith, Handoff cannot work)

**Flagsmith assigns every trial, records every exposure, receives every conversion event, computes every result and ships the winner.** Handoff adds only the agents and the grader.

| Flagsmith feature | What Handoff does with it |
|---|---|
| **Multivariate flag with a keyed variation** | `onboarding_method`: control `prompt`, variation `skill`, 50/50 |
| **Experiment-flag read** | The runner reads the flag with the trial ID before the agent starts, which records the exposure |
| **`trackEvent` conversions** | `integration_verified` and `over_budget` per trial, under the same identity |
| **Two metrics** | `integration_verified` is the primary metric, `over_budget` is the guardrail |
| **Traits** | Each trial carries its `stack` (react, node, python) for the per-stack breakdown |
| **Experiment results and inference** | Lift, credible interval and chance to be best come from Flagsmith's Bayesian engine |
| **Three-variant flags** | `onboarding_method_three_arm` and two more flags split trials between the prompt, skill v1 and skill v2, one third each |
| **Six experiments, three models** | Each run is its own Flagsmith experiment with its own exposures, conversions and results page |
| **A second experiment on the same flag** | The replication runs as its own experiment, with its own exposures and conversions |
| **Completing an experiment and rolling out** | Experiment 1142 was completed with the rollout decision `control`, and fresh identities now receive the prompt |
| **CLI, API and SDKs** | Setup, results snapshots, rollover and rollout run through the Flagsmith API; the skill drives the whole job through the `flagsmith` CLI |

Without Flagsmith, Handoff has no neutral way to assign a trial, no exposure record, no statistics it did not write itself, and no way to ship the winner. Flagsmith is the experiment engine and the judge. Details: [docs/how-handoff-uses-flagsmith.md](docs/how-handoff-uses-flagsmith.md).

## What Handoff does (not possible without Flagsmith)

| | |
|---|---|
| 🧪 **Runs a real Flagsmith experiment** | One multivariate flag, `onboarding_method`, gives each trial the official Flagsmith prompt or an Agent Skill, 50/50. Flagsmith records the exposure and computes the winner. |
| 🤖 **Uses real coding agents** | Each trial is one headless agent run that adds an A/B test to a React, Node or Python app. Same brief, same model, same limits. Only the handoff differs. |
| 🔍 **Judges from network traffic** | A grader runs the agent's finished app behind a proxy, visits it with Chromium, and checks exposure, conversion, identity and UI from the recorded Flagsmith traffic. |
| 📊 **Lets Flagsmith decide** | The grader's verdict is the conversion event. Flagsmith's Bayesian engine reports the lift, the credible interval and the chance to be best. |
| 🚀 **Ships the winner with the same flag** | The experiment is completed in Flagsmith and the winning handoff is rolled out to everyone. No redeploy. |
| 🛠️ **Gives you the grader** | The same judge is a 60-second wiring check for any web app, from the command line or in CI. |

## The answer

**It depends on the model, and the data shows why.**

Flagsmith's setup prompt has no SDK code. It tells the agent to read the docs for it. In the pre-registered experiment on MiniMax M3.1 Flash, that worked and the prompt won. On MiniMax M2.7 it did not work: no prompt-arm trial opened the docs page, the agent wrote the SDK calls from memory, and the prompt passed 5/110 trials. A skill that carries the key lines inline passed 31/101 on the same model, and also leads on DeepSeek V4 Flash (100/103 against 83/92). In both of those experiments Flagsmith names `skill_v2` the winning variation.

**Improving the docs only helps agents that open them.** On MiniMax M2.7, 0 of 110 prompt-arm trials opened the docs page. That is why we recommend putting the SDK lines in the prompt or shipping a skill.

**Recommendation for Flagsmith: ship a skill next to the prompt, or put the SDK lines in the prompt.** The evidence and four small proposed changes are in [docs/minimax-m27-failures.md](docs/minimax-m27-failures.md).

## Results

We pre-registered that the Agent Skill would win. **In the pre-registered run, Flagsmith picked the official prompt.** A full replication points the same way with a smaller gap.

| `integration_verified` | Official prompt | Agent Skill | Flagsmith's verdict |
|---|---|---|---|
| **Primary** · 220 trials · experiment 728 | **108 of 108** (100%) | 96 of 112 (85.7%) | Control wins · >99% chance to be best · lift -14.3%, interval [-0.208, -0.078] |
| **Replication** · 220 trials · experiment 1142 | **106 of 108** (98.1%) | 105 of 112 (93.8%) | Same direction, smaller gap · lift -4.5%, interval [-0.097, +0.007] · inconclusive on its own |

<p align="center"><img src="assets/results.svg" alt="Pass rate per handoff in the primary experiment: official prompt 108 of 108, Agent Skill 96 of 112, with credible intervals" width="700"></p>

<p align="center">
<img src="assets/flagsmith-results-728.png" alt="Flagsmith results page for experiment 728: Control is the winner, more than 99% chance to be best" width="49%">
<img src="assets/flagsmith-results-1142.png" alt="Flagsmith results page for experiment 1142: control ahead, lift -4.5%, credible interval includes zero" width="49%">
</p>

**Four more Flagsmith experiments on other models** (exploratory, declared in `EXPERIMENT.md` before their trials, completed trials shown):

| `integration_verified` | Official prompt | Skill v1 | Skill v2 | Flagsmith's verdict |
|---|---|---|---|---|
| **MiniMax M2.7** · experiment 2165 | 5/110 (4.5%) | 27/119 (22.7%) | **31/101** (30.7%) | Winning variation `skill_v2` · 97% chance to be best |
| **MiniMax M2.7, confirmation run** · experiment 2736 | 4/66 (6.1%) | 20/91 (22.0%) | **29/83** (34.9%) | Confirmed: both skills beat the prompt, intervals exclude zero |
| **DeepSeek V4 Flash** · experiment 2104 | 83/92 (90.2%) | 93/99 (93.9%) | **100/103** (97.1%) | Winning variation `skill_v2` · 99% chance to be best |
| **DeepSeek V4 Flash**, two arms · experiment 2088 | 26/29 (89.7%) | not in this run | 10/11 (90.9%) | Both arms near 90% |

Flagsmith's pass counts match our log in all four.

<p align="center">
<img src="assets/flagsmith-results-2104.jpg" alt="Flagsmith results page for experiment 2104 on DeepSeek V4 Flash: winning variation skill_v2, 99% chance to be best" width="49%">
<img src="assets/flagsmith-results-2165.jpg" alt="Flagsmith results page for experiment 2165 on MiniMax M2.7: control 4.4%, skill_v2 29.5%, 97% win probability" width="49%">
</p> Details, intervals and notes: [docs/exploratory-runs.md](docs/exploratory-runs.md).

**How to read it.** The decision rule was fixed before the first trial: at least 95% win probability and a credible interval that excludes zero. The primary run meets it, so the decision rests on the primary. The replication's interval includes zero, so by the same rule it is inconclusive on its own, and we report it that way ([why the gap shrank](docs/replication-gap.md)).

**What the experiment found**

- **One import explains most of the gap.** Ten of the skill's misses are the same thing: in React, the agent imported the browser SDK the wrong way, so the page looked right and no event left the browser. The official prompt sends the agent to the Flagsmith docs page that shows the correct import.
- **The skill is the cheaper handoff.** It used 38% fewer tokens per trial (2.79M against 4.50M), 24% fewer turns and finished 28% faster.
- **Cheaper on DeepSeek too.** In experiment 2104, skill v1 used 47% fewer tokens per trial than the prompt and skill v2 used 27% fewer, while passing more often.
- **The fix is ready.** [Skill v2](skill/flagsmith-ab-test-v2/SKILL.md) adds the exact import for each runtime and takes the agent through the whole job with the Flagsmith CLI: create the flag, the metric and the experiment, wire the SDK, verify, read the results, ask a person, ship the winner. It then ran as an arm in four more Flagsmith experiments, where it leads skill v1 on both models (table above).
- **Flagsmith has the findings.** Six concrete suggestions for the setup prompt and docs are filed as [Flagsmith/flagsmith#9170](https://github.com/Flagsmith/flagsmith/issues/9170).

Every number, both runs and the full analysis: [RESULTS.md](RESULTS.md).

## Verify it in 60 seconds

| Claim | Where to look |
|---|---|
| The plan was fixed before the first trial | [`prereg-freeze`](https://github.com/vivekyarra/prompt-vs-skill/tree/prereg-freeze) tag and [EXPERIMENT.md](EXPERIMENT.md) |
| 440 real agent runs | [`trials` workflow runs](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/trials.yml), one job per trial, and the trial logs in [`data/`](data/) |
| Flagsmith computed the result | The two results pages above and the saved results in [`data/flagsmith_primary_results.json`](data/flagsmith_primary_results.json) |
| Our log matches Flagsmith's counts exactly | [RESULTS.md](RESULTS.md), cross-check section |
| Every miss has a cause | [docs/failure-labels.md](docs/failure-labels.md): each failed trial with the diff line that shows it |
| The judge was audited | [docs/blind-audit.md](docs/blind-audit.md), [docs/regrade.md](docs/regrade.md) and [docs/mock-vs-real.md](docs/mock-vs-real.md) |
| The grader works | Run the command at the top of this page: one full trial, no account needed |

## See it work

Real output from `python scripts/demo_grader.py`: the grader on a correctly wired app, and on a copy that sends the conversion when the page loads.

```text
=== reference node: PASS ===
  C1 App runs                               pass  app healthy, existing test passed, Join button clickable
  C2 Exposure sent                          pass  2 exposure event(s) for 'onboarding_demo' with V1 identity
  C3 Conversion on action                   pass  1 join_clicked event(s) in click phase, none on load
  C4 Identity match                         pass  exposure and conversion use the same identity
  C5 Identity stable                        pass  identity stable across reload; V2 differs
  C6 Flag drives the UI                     pass  button text equals the value Flagsmith returned (V1 and V2)
  C7 No server key in client (diagnostic)   pass  no server key in 2 browser-loaded assets

=== broken node/B3: FAIL ===
  C3 Conversion on action                   FAIL  join_clicked was sent during page load, before any click (1 event(s))
```

## How it works

```mermaid
flowchart LR
  A[GitHub Actions<br/>one job = one trial] --> B[Runner]
  B -->|"get_experiment_flag(trial ID)"| F[(Flagsmith)]
  F -->|prompt or skill| B
  B --> C[Coding agent<br/>same brief, same limits]
  C -->|edits the app| D[Grader<br/>proxy + Chromium]
  D -->|C1-C6 verdict| B
  B -->|integration_verified / over_budget| F
  F --> R[Results + inference]
  F --> S[Winner rolled out<br/>same flag]
```

1. **Assign.** The runner reads `onboarding_method` for the trial ID. The read records the exposure in Flagsmith.
2. **Hand off.** Control gets Flagsmith's official prompt, unedited. The variant gets the Agent Skill, installed in the agent's skill folder. Both get the same task brief.
3. **Run.** The agent adds an A/B test to a React, Node or Python app, chosen at random, with fixed turn and token limits.
4. **Grade.** The grader checks C1 to C6 from recorded traffic: the app runs, an exposure is sent, the conversion fires on click, both use one identity, the identity is stable, and the flag value drives the UI.
5. **Report.** The runner sends `integration_verified` and `over_budget` to Flagsmith as conversion events.
6. **Decide and ship.** Flagsmith computes the result. The experiment is completed and the winner is rolled out through the same flag.

## Check your own app in 60 seconds

The grader is a standalone tool. It tells you whether your Flagsmith experiment wiring records exposures and conversions, with no Flagsmith credentials and no traffic to your project.

```bash
pip install playwright==1.63.0 mitmproxy && python -m playwright install chromium
(cd path/to/your/app && npm ci)
python -m grader --app-dir path/to/your/app --stack custom --start-cmd "npm start" \
  --url http://127.0.0.1:3000/ --flag your_flag --event signup_clicked \
  --click-selector "#signup" --variant-values "Sign up,Create account" --out result.json --report
```

Exit code 0 is a pass. `--report` prints one fix hint for each check that needs attention. The same check runs in GitHub Actions: [docs/grader.md](docs/grader.md).

## Quick start

```bash
pip install playwright==1.63.0 mitmproxy requests flagsmith flask pytest pyyaml ruff
python -m playwright install chromium          # also needs Node 22
python -m runner --dry-run --scripted-agent-apply-reference --trial-id trial-readme-2 --out-dir out2   # one full trial
python scripts/demo_grader.py                  # the grader on two apps
pytest runner/tests tests analysis -q          # unit tests
```

Runs on Linux, macOS and WSL. To run the whole experiment from GitHub Actions against your own Flagsmith project: [docs/setup.md](docs/setup.md).

## Engineering

- **Pre-registered.** The question, metrics, decision rule, sample size and stopping rule were committed before the first production trial, at the [`prereg-freeze`](https://github.com/vivekyarra/prompt-vs-skill/tree/prereg-freeze) tag. Every later edit is indexed in [EXPERIMENT.md](EXPERIMENT.md).
- **Replicated.** The whole experiment ran twice, each run as its own Flagsmith experiment with the same fixed setup. Both runs are reported, including the one that is inconclusive on its own ([docs/replication-gap.md](docs/replication-gap.md)).
- **One variable.** Same agent, model, limits, task brief, apps and grader for both handoffs ([docs/fairness.md](docs/fairness.md)).
- **Two sources that agree.** Flagsmith's exposure and conversion counts match our own trial log exactly, in both runs.
- **A tested judge.** One reference app per stack passes every check, and one fixture per check fails exactly that check. The grader self-tests run in CI.
- **An audited judge.** A blind review of 24 passing diffs confirmed 24 of 24 ([blind audit](docs/blind-audit.md)). We regraded the saved diffs with the final grader ([regrade](docs/regrade.md)): the primary gap holds (108/108 against 100/112) and the replication gap closes to within noise (106/108 against 109/112). And 46 of 47 replayed verdicts agree between the grader's local emulator and real Flagsmith ([mock vs real](docs/mock-vs-real.md)).
- **Every miss explained.** All 18 graded misses of the primary run are traced to a cause in the agent's diff ([failure labels](docs/failure-labels.md)).
- **Isolated credentials.** The experiment project is touched only by the runner. Agents work in a separate Flagsmith project, and a secret scan runs in CI over the full history.
- **Reproducible.** One command runs a full trial without credentials. CI runs lint, unit tests, the grader self-tests and an end-to-end trial.

## Tech stack

| Layer | Choice |
|---|---|
| Experiment engine | Flagsmith Cloud: flag, metrics, experiments, results. Flagsmith Python SDK, Flagsmith CLI and API |
| Orchestration | Python 3.12, GitHub Actions matrix (one job per trial) |
| Agent | OpenCode 1.19.6 with `MiniMaxAI/MiniMax-M3.1-Flash` on Nebius Token Factory |
| Grader | Playwright (Chromium), mitmproxy, a local Flagsmith-compatible service |
| Apps | React (Vite), Node (Express), Python (Flask) |
| Analysis | Python standard library, Beta-Binomial cross-check, SVG figures |

## Project structure

```text
runner/      one-trial orchestrator: assign, run the agent, grade, report to Flagsmith
grader/      the judge: Playwright + mitmproxy + local Flagsmith service, with self-tests
skill/       the Agent Skill: flagsmith-ab-test (measured) and flagsmith-ab-test-v2
prompt/      the official Flagsmith setup prompt, unmodified
brief/       the task brief both handoffs receive
apps/        React, Node and Python apps, reference integrations, grader fixtures
analysis/    trial-log analysis, Flagsmith cross-check, figures
ops/         Flagsmith setup, results snapshot, rollover and rollout scripts
data/        trial records and Flagsmith results for both experiments
scripts/     grader walkthrough, preflight, secret scan, consistency checks
docs/        architecture, Flagsmith integration, setup, grader, and the evidence reports
EXPERIMENT.md  pre-registration        RESULTS.md  generated results
```

## Docs

- [Architecture](docs/architecture.md)
- [How Handoff uses Flagsmith](docs/how-handoff-uses-flagsmith.md)
- [Setup and running the experiment](docs/setup.md)
- [The grader](docs/grader.md) and its [design notes](docs/grader-design-notes.md)

**Evidence**

- [Exploratory runs](docs/exploratory-runs.md): three-arm experiments on MiniMax M2.7 and DeepSeek V4 Flash
- [Why the prompt fails on MiniMax M2.7](docs/minimax-m27-failures.md): causes with counts, and proposed changes for Flagsmith
- [Failure labels](docs/failure-labels.md): every failed trial and its cause
- [Blind audit](docs/blind-audit.md): 24 passing diffs reviewed with the arm hidden
- [Regrade](docs/regrade.md): all saved diffs regraded with the final grader
- [Emulator vs real Flagsmith](docs/mock-vs-real.md): replayed verdicts compared against the real service
- [Replication gap](docs/replication-gap.md): why the second run's gap is smaller
- [Fairness](docs/fairness.md): what was held equal between the two handoffs
- [Flagsmith SDK notes](docs/flagsmith-sdk-notes.md): SDK behaviour verified during the build

## Scope

What this experiment covers, so you can place the result:

- **Models.** Three open-weight models (MiniMax M3.1 Flash, MiniMax M2.7, DeepSeek V4 Flash) with one agent, OpenCode. The trial workflow takes any OpenAI-compatible model as an input, so a run on another model is one dispatch.
- **Task.** One job, an A/B test on a Join button, on three stacks: React, Node and Python. Other integration jobs are the next experiment.
- **Judge.** The grader answers the Flagsmith API locally, so it is deterministic and needs no credentials. We replayed 47 trials against real Flagsmith and 46 of 47 verdicts agree ([docs/mock-vs-real.md](docs/mock-vs-real.md)).
- **Guardrail.** `over_budget` is the pre-registered guardrail, with limits of 220 turns and 12M tokens per trial. The cost comparison (tokens, turns and time per trial) carries the efficiency result.
- **Python app.** It is a long-running server, so SDK shutdown behaviour is outside this test.
- **SDK versions.** Agents installed the current SDK at trial time. [docs/replication-gap.md](docs/replication-gap.md) examines what that means for the second run.
- **Decisions made after data.** Three corrected verdicts and the provider-error replacement trials are reported in both views in [RESULTS.md](RESULTS.md) and [docs/exploratory-runs.md](docs/exploratory-runs.md).
- **What a pass means.** Checks C1 to C6 test runtime behaviour, not code style. C7 reports a server key in client code.

## Contributing and security

Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). To report a security problem, see [SECURITY.md](SECURITY.md).

## Built by

[Vivek Yarra](https://github.com/vivekyarra) for **Toggle Wars: The Flagsmith Experimentation Hackathon** (WeMakeDevs × Flagsmith), Track 01: Test Something Real. MIT licensed.
