# Video script (final, 2:58)

This is the script of the submitted demo video. Every screen is a real recording (Flagsmith Cloud, GitHub, the docs pages named below, a terminal) or a motion card; every number spoken is on screen at that moment and comes from the Flagsmith results pages or the README.

## Shots and voiceover

| # | On screen | Voiceover |
|---|---|---|
| 1 | Stat card (66%), then the Stack Overflow 2025 survey page with the sentence highlighted, then the Flagsmith, LaunchDarkly and Statsig docs pages, each with its key sentence highlighted, then the title card | "Sixty six percent of developers say they now spend more time fixing AI code that's almost right, but not quite. Like an A/B test your agent wired that never sends a single event. Every devtool must choose how to brief that agent. Flagsmith ships a setup prompt. LaunchDarkly ships Agent Skills. So does Statsig. Nobody had measured which one works." |
| 2 | Motion diagram 'Handoff runs on Flagsmith', then the live Flagsmith features page with `onboarding_method` | "So I built Handoff, entirely on Flagsmith. One multivariate flag, onboarding method: control is Flagsmith's official prompt, the variant is an Agent Skill I wrote from Flagsmith's docs. Flagsmith assigns every trial, records every exposure, and calls the winner." |
| 3 | GitHub Actions: the `trials` workflow run list, then run #10 (30 jobs, one job per trial) | "Each GitHub Actions job is one trial. The runner asks Flagsmith which handoff it gets, then a real coding agent, same brief, same limits, adds an A/B test to a random React, Node or Python app. This run is thirty trials. The primary experiment is two hundred and twenty, then a full replication." |
| 4 | Terminal: a real run of `python scripts/demo_grader.py --stack node`, zooming to the C3 FAIL line | "A grader runs the agent's finished app behind a proxy, clicks it like a visitor, and checks the real network traffic. The correct app passes. This copy fires the conversion on page load, so C3 fails. Only a pass sends integration verified to Flagsmith." |
| 5 | Flagsmith Metrics page (`integration_verified`, `over_budget`), then experiment 728's header and hypothesis | "In Flagsmith, integration verified is the primary metric and over budget the guardrail. The decision rule was fixed before trial one, so Flagsmith, not me, decides." |
| 6 | Flagsmith experiment 728: the results cards highlighted, then the per-variant table highlighted | "I bet on the skill. Flagsmith said I was wrong: control wins, over ninety nine percent chance to be best, fourteen point three points ahead. The prompt wired the test in a hundred percent of a hundred and eight trials. The skill, eighty five point seven percent of a hundred and twelve." |
| 7 | Flagsmith experiment 1142: per-variant table, results cards, then the results card with both runs | "I ran it again, as its own Flagsmith experiment: ninety eight point one percent against ninety three point eight. Same winner, smaller gap, ninety five percent chance. And our own log matches Flagsmith's counts exactly." |
| 8 | README: the failure-cause table with the React row highlighted, then the cost table with the token columns highlighted | "Ten skill failures are that exact almost-right bug: in React, the wrong browser import, so events silently never left the page. Flagsmith's prompt links the docs with the right import. The skill was cheaper, though: thirty eight percent fewer tokens per trial." |
| 9 | Flagsmith experiment 1142 'Control rolled out to everyone', then the flag's variant with weight 0% | "Then ship the winner with the same Flagsmith flag. Control rolled out to everyone, skill weight zero. No redeploy." |
| 10 | Motion diagram: 'Without Flagsmith, Handoff collapses', switching to 'With Flagsmith, one flag does all of it' | "Without Flagsmith, Handoff collapses. I'd hand-roll the randomizer, log exposures myself, write my own stats, and grade my own homework. With Flagsmith, assignment, exposures, metrics, inference and rollout all live on one flag." |
| 11 | README 'Check your own app in 60 seconds', then `docs/flagsmith-contribution.md` | "And it's reusable today: a sixty second Flagsmith wiring check for any web app, in one command or in CI, plus six concrete fixes for Flagsmith's prompt and docs." |
| 12 | Closing card with the repo URL | "Handoff. Built on Flagsmith. Stop guessing how to brief your agents. Measure it." |

## Sources shown on screen

| Claim | Source |
|---|---|
| 66% of developers spend more time fixing "almost-right" AI-generated code | Stack Overflow, 2025 Developer Survey results post (stackoverflow.blog) |
| Flagsmith hands agents a setup prompt | docs.flagsmith.com, "Set up an experiment with a coding agent" |
| LaunchDarkly and Statsig publish Agent Skills | launchdarkly.com/docs (Agent skills), docs.statsig.com (Agent Skills repository) |
| 108/108 vs 96/112, >99%, 14.3 points | Flagsmith results page, experiment 728 |
| 98.1% vs 93.8%, 95% | Flagsmith results page, experiment 1142 |
| 10 React failures, tokens 2.79M vs 4.50M (-38%) | README, failure table and cost table |

## Not in the video

The offline regrade, the check against real Flagsmith (`docs/mock-vs-real.md`) and skill v2 are not covered; they are in the README. The skill v2 follow-up has not run (`docs/BLOCKERS.md`).

## Terminal command shown

```bash
python scripts/demo_grader.py --stack node
```

Recorded on Linux (WSL). Prerequisites: [`docs/setup.md`](setup.md).
