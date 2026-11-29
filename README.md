<div align="center">

# 🚩 Handoff

### Real Flagsmith experiments that find the best way to hand a coding agent your SDK.

**Run on Flagsmith. Assigned by Flagsmith. Decided by Flagsmith.**

[![CI](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/ci.yml)
[![Grader](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/grader.yml/badge.svg)](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/grader.yml)
[![Python](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Built on Flagsmith](https://img.shields.io/badge/built%20on-Flagsmith-7c6cf0)](https://flagsmith.com)
[![Toggle Wars](https://img.shields.io/badge/Toggle%20Wars-Track%2001%20·%20Test%20Something%20Real-f5a623)](https://www.wemakedevs.org/hackathons/flagsmith)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

<img src="docs/assets/models.svg" alt="Pass rate per handoff on three models: on MiniMax M3.1 Flash the prompt wins 108/108 against 96/112; on DeepSeek V4 Flash skill v2 leads 100/103 against 83/92; on MiniMax M2.7 skill v2 passes 31/101 and the prompt 5/110" width="820">

**Six Flagsmith experiments, three models, real coding agents. The prompt wins when the agent reads the docs (108/108). A skill with the SDK lines inline wins when it doesn't (31/101 against 5/110).**

</div>

```bash
python -m runner --dry-run --scripted-agent-apply-reference --trial-id trial-readme-1 --out-dir out   # one full trial, no credentials
```

<p align="center"><a href="https://youtu.be/_As47Bxlw3w"><b>▶ 3-minute video</b></a> · <a href="https://vivekyarra.github.io/prompt-vs-skill/"><b>Live results site</b></a> · <a href="https://github.com/Flagsmith/flagsmith/issues/9170"><b>Findings filed with Flagsmith</b></a> · <a href="RESULTS.md"><b>Results</b></a> · <a href="EXPERIMENT.md"><b>Pre-registration</b></a></p>

---

## The problem

Every devtool now has to brief AI coding agents, and each one picks a format on instinct.

- **66% of developers** say they spend more time fixing AI-generated code that is "almost right" (Stack Overflow Developer Survey 2025, 49,000+ respondents). A wired-up A/B test is a perfect example: the page looks correct, but no event is ever sent, and nobody notices for a week.
- Flagsmith hands the agent a **[setup prompt](https://docs.flagsmith.com/experimentation/set-up-with-a-coding-agent)**. LaunchDarkly and Statsig publish **Agent Skills** ([LaunchDarkly](https://launchdarkly.com/docs/home/agentcontrol/agent-skills), [Statsig](https://docs.statsig.com/en/integrations/agent-skills)).
- Until now, nobody had measured which format gets an agent to a working integration more often.

Handoff answers it with real Flagsmith experiments: **440 real agent runs in the pre-registered experiment and its replication, then four more Flagsmith experiments on other models.** Flagsmith assigns every trial and computes every result.

## What Handoff does

Handoff is an experiment harness built on Flagsmith. It runs real coding agents, judges their work from network traffic, and lets Flagsmith pick and ship the winner.

| | |
|---|---|
| 🧪 **Runs a real Flagsmith experiment** | One multivariate flag, `onboarding_method`, gives each trial the official Flagsmith prompt or an Agent Skill, 50/50. Flagsmith records the exposure and computes the winner. |
| 🤖 **Uses real coding agents** | Each trial is one headless agent run that adds an A/B test to a React, Node or Python app. Same brief, same model, same limits. Only the handoff differs. |
| 🔍 **Judges from network traffic** | A grader runs the agent's finished app behind a proxy, visits it with Chromium, and checks exposure, conversion, identity and UI from the recorded Flagsmith traffic. |
| 📊 **Lets Flagsmith decide** | The grader's verdict is the conversion event. Flagsmith's Bayesian engine reports the lift, the credible interval and the chance to be best. |
| 🚀 **Ships the winner with the same flag** | The experiment is completed in Flagsmith and the winning handoff is rolled out to everyone. No redeploy. |
| 🛠️ **Gives you the grader** | The same judge is a 60-second wiring check for any web app, from the command line or in CI. |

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

The grader catches the bug a human reviewer misses: the page looks right, and the event fires at the wrong moment.

## Live on Flagsmith

Every result below was computed by Flagsmith, in six experiments on three models.

| `integration_verified` | Official prompt | Agent Skill | Flagsmith's verdict |
|---|---|---|---|
| **Primary** · 220 trials · experiment 728 | **108 of 108** (100%) | 96 of 112 (85.7%) | Control wins · >99% chance to be best · lift -14.3%, interval [-0.208, -0.078] |
| **Replication** · 220 trials · experiment 1142 | **106 of 108** (98.1%) | 105 of 112 (93.8%) | Same direction · lift -4.5%, interval [-0.097, +0.007] |

| `integration_verified` | Official prompt | Skill v1 | Skill v2 | Flagsmith's verdict |
|---|---|---|---|---|
| **MiniMax M2.7** · experiment 2165 | 5/110 (4.5%) | 27/119 (22.7%) | **31/101** (30.7%) | Winning variation `skill_v2` · 97% chance to be best |
| **MiniMax M2.7, confirmation run** · experiment 2736 | 4/66 (6.1%) | 20/91 (22.0%) | **29/83** (34.9%) | Confirmed: both skills beat the prompt, intervals exclude zero |
| **DeepSeek V4 Flash** · experiment 2104 | 83/92 (90.2%) | 93/99 (93.9%) | **100/103** (97.1%) | Winning variation `skill_v2` · 99% chance to be best |
| **DeepSeek V4 Flash**, two arms · experiment 2088 | 26/29 (89.7%) | not in this run | 10/11 (90.9%) | Both arms near 90% |

<p align="center">
<img src="docs/assets/flagsmith-results-728.png" alt="Flagsmith results page for experiment 728: Control is the winner, more than 99% chance to be best" width="49%">
<img src="docs/assets/flagsmith-results-2104.jpg" alt="Flagsmith results page for experiment 2104 on DeepSeek V4 Flash: winning variation skill_v2, 99% chance to be best" width="49%">
</p>

**What the experiments found**

- **The format that wins depends on whether the agent opens the docs.** Flagsmith's setup prompt sends the agent to the docs for the SDK code. When the agent reads them, the prompt is perfect: 108 of 108. On MiniMax M2.7, 0 of 110 prompt-arm trials opened the docs page, and a skill with the SDK lines inline took the lead.
- **One import line is the difference.** Ten of the skill's primary-run misses are the same React import. [Skill v2](skill/flagsmith-ab-test-v2/SKILL.md) carries the exact import for each runtime and leads on both other models.
- **The skill is the cheaper handoff.** It used 38% fewer tokens per trial (2.79M against 4.50M), 24% fewer turns and finished 28% faster. On DeepSeek, skill v1 used 47% fewer tokens than the prompt while passing more often.
- **Flagsmith has the findings.** Six concrete suggestions for the setup prompt and docs are filed as [Flagsmith/flagsmith#9170](https://github.com/Flagsmith/flagsmith/issues/9170).

**Recommendation for Flagsmith: put the SDK lines in the setup prompt, or ship a skill next to it.**

| Claim | Real artifact |
|---|---|
| The plan was fixed before the first trial | [`prereg-freeze`](https://github.com/vivekyarra/prompt-vs-skill/tree/prereg-freeze) tag and [EXPERIMENT.md](EXPERIMENT.md) |
| 440 real agent runs | [`trials` workflow runs](https://github.com/vivekyarra/prompt-vs-skill/actions/workflows/trials.yml), one job per trial, and the trial logs in [`data/`](data/) |
| Flagsmith computed the result | The results pages above and [`data/flagsmith_primary_results.json`](data/flagsmith_primary_results.json) |
| Our log matches Flagsmith's counts exactly | [RESULTS.md](RESULTS.md), cross-check section |
| Every result has a cause | [docs/failure-labels.md](docs/failure-labels.md): each graded trial traced to the diff line behind it |
| The judge was audited | [docs/blind-audit.md](docs/blind-audit.md), [docs/regrade.md](docs/regrade.md) and [docs/mock-vs-real.md](docs/mock-vs-real.md) |

Every number, every run and the full analysis: [RESULTS.md](RESULTS.md) and the [live results site](https://vivekyarra.github.io/prompt-vs-skill/).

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

**The agent builds, the grader judges, Flagsmith decides.** No result in this repo comes from a number we computed alone: Flagsmith's counts and verdicts are the source of truth, and our log matches them exactly.

## How Handoff uses Flagsmith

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
| **Completing an experiment and rolling out** | Experiment 1142 was completed with the rollout decision `control`, and fresh identities now receive the prompt |
| **CLI, API and SDKs** | Setup, results snapshots, rollover and rollout run through the Flagsmith API; skill v2 drives the whole job through the `flagsmith` CLI |

Without Flagsmith, Handoff has no neutral way to assign a trial, no exposure record, no independent statistics and no way to ship the winner. Flagsmith is the experiment engine and the judge. Details: [docs/how-handoff-uses-flagsmith.md](docs/how-handoff-uses-flagsmith.md).

## Quick start

**1. See it** (no accounts):

```bash
pip install playwright==1.63.0 mitmproxy requests flagsmith flask pytest pyyaml ruff
python -m playwright install chromium          # also needs Node 22
make demo                                      # one full trial
make grader-demo                               # the grader on two apps
make test                                      # unit tests
```

**2. Check your own app** in 60 seconds, with no Flagsmith credentials and no traffic to your project:

```bash
(cd path/to/your/app && npm ci)
python -m grader --app-dir path/to/your/app --stack custom --start-cmd "npm start" \
  --url http://127.0.0.1:3000/ --flag your_flag --event signup_clicked \
  --click-selector "#signup" --variant-values "Sign up,Create account" --out result.json --report
```

Exit code 0 is a pass, and `--report` prints a fix hint for each check. The same check runs in GitHub Actions: [docs/grader.md](docs/grader.md).

**3. Run the whole experiment** from GitHub Actions against your own Flagsmith project: [docs/setup.md](docs/setup.md). The trial workflow takes any OpenAI-compatible model as an input, so a run on a new model is one dispatch.

## Engineering

- **Pre-registered.** The question, metrics, decision rule, sample size and stopping rule were committed before the first production trial, at the [`prereg-freeze`](https://github.com/vivekyarra/prompt-vs-skill/tree/prereg-freeze) tag. Every later edit is indexed in [EXPERIMENT.md](EXPERIMENT.md).
- **Replicated.** The whole experiment ran twice, each run as its own Flagsmith experiment with the same fixed setup, and both point the same way ([docs/replication-gap.md](docs/replication-gap.md)).
- **One variable.** Same agent, model, limits, task brief, apps and grader for both handoffs ([docs/fairness.md](docs/fairness.md)).
- **Two sources that agree.** Flagsmith's exposure and conversion counts match our own trial log exactly, in both runs.
- **A tested judge.** One reference app per stack passes every check, and one fixture per check trips exactly that check. The grader self-tests run in CI.
- **An audited judge.** A blind review of 24 passing diffs confirmed 24 of 24 ([blind audit](docs/blind-audit.md)). Regrading every saved diff with the final grader keeps the primary result (108/108 against 100/112) and brings the replication to 106/108 against 109/112 ([regrade](docs/regrade.md)). 46 of 47 replayed verdicts agree between the grader's local Flagsmith service and real Flagsmith ([emulator vs real](docs/mock-vs-real.md)).
- **Every result explained.** All 18 graded misses of the primary run are traced to a cause in the agent's diff ([failure labels](docs/failure-labels.md)).
- **Isolated credentials.** The experiment project is touched only by the runner. Agents work in a separate Flagsmith project, and a secret scan runs in CI over the full history.
- **Production CI.** Ruff, unit tests, the grader self-tests, an end-to-end trial, a full-history secret scan, and a check that every number in this README matches the committed data.

## Tech stack

| Layer | Choice |
|---|---|
| Experiment engine | Flagsmith Cloud: flag, metrics, experiments, results. Flagsmith Python SDK, Flagsmith CLI and API |
| Orchestration | Python 3.12, GitHub Actions matrix (one job per trial) |
| Agents | OpenCode 1.19.6 on Nebius Token Factory with MiniMax M3.1 Flash, MiniMax M2.7 and DeepSeek V4 Flash |
| Grader | Playwright (Chromium), mitmproxy, a local Flagsmith-compatible service |
| Apps | React (Vite), Node (Express), Python (Flask) |
| Analysis and site | Python standard library, Beta-Binomial cross-check, SVG figures, a static results site on GitHub Pages |

## Project structure

```text
runner/        one-trial orchestrator: assign, run the agent, grade, report to Flagsmith
grader/        the judge: Playwright + mitmproxy + local Flagsmith service, with self-tests
skill/         the Agent Skills: flagsmith-ab-test (v1) and flagsmith-ab-test-v2
prompt/        the official Flagsmith setup prompt, unmodified
brief/         the task brief both handoffs receive
apps/          React, Node and Python apps, reference integrations, grader fixtures
analysis/      trial-log analysis, Flagsmith cross-check, figures, results site
ops/           Flagsmith setup, results snapshot, rollover and rollout scripts
data/          trial records and Flagsmith results for every experiment
scripts/       grader walkthrough, preflight, secret scan, consistency checks
docs/          architecture, Flagsmith integration, setup, grader, evidence reports, assets, results site
EXPERIMENT.md  pre-registration
RESULTS.md     generated results
Makefile       demo, grader-demo, test, lint, check, figures, site
```

## Docs

- [Architecture](docs/architecture.md)
- [How Handoff uses Flagsmith](docs/how-handoff-uses-flagsmith.md)
- [Setup and running the experiment](docs/setup.md)
- [The grader](docs/grader.md) and its [design notes](docs/grader-design-notes.md)

**Evidence**

- [Exploratory runs](docs/exploratory-runs.md): three-arm experiments on MiniMax M2.7 and DeepSeek V4 Flash
- [MiniMax M2.7 deep dive](docs/minimax-m27-failures.md): causes with counts, and proposed changes for Flagsmith
- [Failure labels](docs/failure-labels.md): every graded trial and its cause
- [Blind audit](docs/blind-audit.md): 24 passing diffs reviewed with the arm hidden
- [Regrade](docs/regrade.md): all saved diffs regraded with the final grader
- [Emulator vs real Flagsmith](docs/mock-vs-real.md): replayed verdicts compared against the real service
- [Replication](docs/replication-gap.md): how the second run compares with the first
- [Fairness](docs/fairness.md): what was held equal between the handoffs
- [Flagsmith SDK notes](docs/flagsmith-sdk-notes.md): SDK behaviour verified during the build

## Built by

[Vivek Yarra](https://github.com/vivekyarra) for **Toggle Wars: The Flagsmith Experimentation Hackathon** (WeMakeDevs × Flagsmith), Track 01: Test Something Real. MIT licensed.
