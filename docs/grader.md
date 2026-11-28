# The grader

An independent, deterministic judge of one question: is this app's Flagsmith A/B test wired correctly?

It runs the app, visits it with a real browser, and decides from the recorded Flagsmith traffic. It needs no Flagsmith credentials and sends no traffic to your Flagsmith project, so it is safe to run anywhere, including CI.

```bash
python -m grader --app-dir <path> --stack <react|node|python> --flag <name> --event join_clicked \
                 --variant-values "Join,Join free" --out result.json
```

Exit code: 0 = pass, 1 = wiring check failed, 2 = grader error. A `result.json` is always written.

## Check your own app

The same grader works on any web app:

```bash
pip install playwright==1.63.0 mitmproxy && python -m playwright install chromium
(cd path/to/your/app && npm ci)
python -m grader --app-dir path/to/your/app --stack custom --start-cmd "npm start" \
  --url http://127.0.0.1:3000/ --flag your_flag --event signup_clicked \
  --click-selector "#signup" --variant-values "Sign up,Create account" --out result.json --report
```

| Option | Meaning |
|---|---|
| `--stack react\|node\|python` | Uses the built-in install, test and start steps for that stack |
| `--stack custom` + `--start-cmd` | Any app: you give the command that starts it |
| `--url` | Page to load and health-check (default `http://127.0.0.1:<port>/`) |
| `--click-selector` | The element a visitor clicks (default `#join-btn`, or a button named Join) |
| `--event` | The conversion event the click must send |
| `--variant-values` | The button texts, as "control,variation" |
| `--report` | Prints a readable C1 to C7 table with one fix hint per failed check |

## What it checks

A pass means C1 to C6 all pass. C7 is reported as a diagnostic.

| Check | In plain language | Fixture that fails it |
|---|---|---|
| C1 App runs | Dependencies install, the app's own test passes, the app serves HTTP, and the button can be clicked | **B1** syntax error in the app source |
| C2 Exposure sent | The visitor's identity sent a `$flag_exposure` for the flag (`getExperimentFlag` / `get_experiment_flag`) | **B2** flag read with a plain getter |
| C3 Conversion on action | The conversion event arrives from the click, and none arrives during page load | **B3** event sent on page load |
| C4 Identity match | The conversion uses the same identity as the exposure | **B4** conversion sent under another identity |
| C5 Identity stable | The visitor keeps its identity after a reload, and a new visitor gets a different one | **B5** new random identity on every load |
| C6 Flag drives the UI | The button text is the flag value Flagsmith returned, for both visitors | **B6** button keeps a hard-coded text |
| C7 No server key in client | No server-side key appears in anything the browser loads | **B7** server key embedded in the page |

## How it works

1. **Install and test.** The app is copied to a clean directory, its dependencies are installed (cached by lockfile hash) and its own test suite runs.
2. **Start.** The app starts on its default port (React 5173, Node 3000, Python 5000) and the grader waits for HTTP 200.
3. **Visit.** Chromium, driven by Playwright, plays two visitors. Visitor 1 loads the page, clicks the button and reloads. Visitor 2 loads the page in a fresh browser context.
4. **Record.** Every Flagsmith request is recorded with the phase it happened in: load, click, reload, or second visitor.
5. **Decide.** C1 to C7 are evaluated from the recording, and `result.json` is written.

### Local Flagsmith service

The grader answers the Flagsmith API itself, with a local Flagsmith-compatible service (`grader/mock.py`). It serves the flags and identities endpoints, the events endpoint and the environment document, so both remote and local evaluation SDK modes are graded. It returns a multivariate flag that is enrolled in a running experiment, which is what makes the SDK experiment methods record exposures.

Two ways for the app to reach it:

| | `--mode proxy` (default, used for every trial) | `--mode emulator` |
|---|---|---|
| How | The app keeps Flagsmith's default hosts. An intercepting proxy (mitmproxy) answers every `*.flagsmith.com` request from the local service. | The app is pointed at the local service through URL environment variables. |
| Works with | Any app that uses the default Flagsmith hosts, whatever option names it chose | Apps that read the URL variables |
| Needs | `mitmproxy`, Node 22.21 or newer for Node apps | Nothing extra |

The grader supplies the app with grader-issued keys (`FLAGSMITH_CLIENT_KEY`, `FLAGSMITH_SERVER_KEY`, `VITE_FLAGSMITH_CLIENT_KEY`) and removes the caller's own `FLAGSMITH_*` and `FS_*` variables from the app's environment, so real credentials never reach the app under test.

## result.json

`passed`, `checks.C1..C7` (each with `passed` and a reason or detail), `identities` (visitor 1 on load and reload, visitor 2), `button_text`, `request_counts` per phase, `events_observed` (phase, host, event, identity), `durations` (install, tests, startup, browser, total), `grader_version` (git SHA), `mode`, `stack`, `flag`. With `--report` it also carries `hints`: one fix hint per failed check.

## The grader is itself tested

```bash
python -m pytest grader -m grader
```

The self-tests run in CI (`.github/workflows/grader.yml`) and show that:

- one reference app per stack passes every check, in both modes;
- one fixture per check (B1 to B7, built by `apps/broken/make_broken.py`) fails exactly that check, with a reason that names the problem;
- repeated runs give the same verdict;
- an app that never calls Flagsmith is reported explicitly at C2;
- SDK local evaluation is graded (`apps/reference/node-local-eval`);
- an app of a different shape is graded through the `custom` options (`apps/reference/custom-signup`).

## Use it in GitHub Actions

```yaml
name: flagsmith-wiring
on: [push, pull_request]
jobs:
  wiring:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/checkout@v4
        with: { repository: vivekyarra/prompt-vs-skill, path: .grader }
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - uses: actions/setup-node@v4
        with: { node-version: "22" }
      - run: pip install playwright==1.63.0 mitmproxy
      - run: python -m playwright install --with-deps chromium
      - run: npm ci
      - run: |
          PYTHONPATH=.grader python -m grader --app-dir . --stack custom --start-cmd "npm start" \
            --url http://127.0.0.1:3000/ --flag your_flag --event your_conversion_event \
            --click-selector "#your-button" --variant-values "Control text,Variation text" \
            --out result.json --report
```

## Adapt it to your devtool

The method works for any devtool team that onboards AI agents and wants to know which handoff gets agents to a working integration more often.

1. **Two handoffs, one task.** The prompt is the text you would paste today (`prompt/`). The skill is the same job packaged as an Agent Skill (`skill/`). Keep everything else identical: model, limits, apps, clean workspace.
2. **One task brief.** `brief/TASK_BRIEF.md` states the outcome in the user's words and never names SDK methods, so the experiment tests the handoff and not the brief.
3. **A grader contract.** The grader decides success, never the agent and never a person. It drives the app with a real browser, observes only network traffic, and applies binary checks fixed before the run.
4. **A pre-registered plan.** The question, the checks, the stopping rule and the analysis are written down before the first trial (`EXPERIMENT.md`).

To point the grader at your product, change what the local service serves and what the checks look for.

Design notes, wait timings and the documented grader changes: [grader-design-notes.md](grader-design-notes.md).
