# Video script (final, 2:57)

This is the script of the submitted demo video. Every screen is a real recording (Flagsmith Cloud, GitHub, the docs pages named below, a terminal) or a motion card; every number spoken is on screen at that moment and comes from the Flagsmith results pages or the README.

## Shots and voiceover

| # | On screen | Voiceover |
|---|---|---|
| 1 | Stat card (66%), then the Stack Overflow 2025 survey page with the sentence outlined, then the Flagsmith, LaunchDarkly and Statsig docs pages, each with its key sentence outlined | "Sixty six percent of developers say they spend more time fixing AI code that is almost right. One example: an agent adds an A/B test, but no event is sent. Every devtool must tell the agent what to do. Flagsmith gives a setup prompt. LaunchDarkly gives Agent Skills. So does Statsig. Nobody measured which one works." |
| 2 | Title card, then the motion diagram 'Handoff runs on Flagsmith', then the live Flagsmith features page with `onboarding_method` | "So I made Handoff, on Flagsmith. Why Flagsmith? A fair test needs random assignment, real events and honest statistics. Flagsmith gives all three. One Flagsmith flag has two values: the official Flagsmith prompt, and an Agent Skill that I wrote from the Flagsmith docs." |
| 3 | GitHub Actions: the `trials` workflow run list, then run #10 (30 jobs, one job per trial) | "One GitHub Actions job is one trial. The runner asks Flagsmith for the handoff. Then a real coding agent adds an A/B test to a React, Node or Python app. This run has thirty trials. The primary experiment has two hundred and twenty. Then I did a full replication." |
| 4 | Terminal: a real run of `python scripts/demo_grader.py --stack node`, with the C3 FAIL line outlined | "Is the agent's work correct? A grader starts the app, clicks as a visitor does, and reads the real network traffic. The correct app passes. This copy sends the conversion when the page loads, so check C3 fails. Only a pass sends integration verified to Flagsmith." |
| 5 | Flagsmith Metrics page (`integration_verified`, `over_budget`), then the Experiments list | "Flagsmith has two metrics from real events: integration verified, and the guardrail, over budget. I wrote the decision rule before the first trial. So Flagsmith decides, not me." |
| 6 | Flagsmith experiment 728: the results cards outlined, then the per-variant table outlined | "I thought my skill would win. Flagsmith showed I was wrong. Control is the winner: more than ninety nine percent chance to be best, and fourteen point three points better. The prompt wired the test correctly in one hundred percent of one hundred and eight trials. The skill: eighty five point seven percent of one hundred and twelve." |
| 7 | Flagsmith experiment 1142: per-variant table, results cards, then the results card with both runs | "I ran it again as a second Flagsmith experiment. The prompt got ninety eight point one percent. The skill got ninety three point eight. Same winner, smaller gap, ninety five percent chance. And my own log agrees with the Flagsmith counts exactly." |
| 8 | README: the failure-cause table with the React row outlined, then the cost table with the primary rows outlined | "Why did the skill fail? Ten failures have one cause. In React, the skill used the wrong browser import, so no event left the page. The Flagsmith prompt sends the agent to the docs with the correct import. But the skill is cheaper: thirty eight percent fewer tokens per trial." |
| 9 | Flagsmith experiment 1142 'Control rolled out to everyone', then the flag's variant with weight 0% | "Then Flagsmith ships the winner with the same flag. Control goes to all users. The skill weight is zero. No redeploy." |
| 10 | Motion diagram: 'Without Flagsmith, Handoff cannot work', switching to 'With Flagsmith, one flag does all of it' | "Without Flagsmith, Handoff cannot work. I would write the randomizer, the exposure log, the metrics and the statistics myself, and judge my own test. With Flagsmith, one flag does all of this, and Flagsmith is the judge." |
| 11 | README 'Check your own app in 60 seconds', then `docs/flagsmith-contribution.md`, then the posted issue Flagsmith/flagsmith#9170 | "You can use this today. The grader is a sixty second check of your Flagsmith wiring, in one command or in CI. Plus, the failures gave six fixes for the Flagsmith prompt and docs. They are now an issue in the Flagsmith repository." |
| 12 | Closing card with the repo URL | "Handoff. Made with Flagsmith. Do not guess how to brief your agents. Use a Flagsmith flag, and measure it." |

## Sources shown on screen

| Claim | Source |
|---|---|
| 66% of developers spend more time fixing "almost-right" AI-generated code | Stack Overflow, 2025 Developer Survey results post (stackoverflow.blog) |
| Flagsmith hands agents a setup prompt | docs.flagsmith.com, "Set up an experiment with a coding agent" |
| LaunchDarkly and Statsig publish Agent Skills | launchdarkly.com/docs (Agent skills), docs.statsig.com (Agent Skills repository) |
| 108/108 vs 96/112, >99%, 14.3 points | Flagsmith results page, experiment 728 |
| 98.1% vs 93.8%, 95% | Flagsmith results page, experiment 1142 |
| 10 React failures, tokens 2.79M vs 4.50M (-38%) | README, failure table and cost table |
| Six fixes are an issue in the Flagsmith repository | Flagsmith/flagsmith#9170 |

## Not in the video

The offline regrade, the check against real Flagsmith (`docs/mock-vs-real.md`) and skill v2 are not covered; they are in the README. The skill v2 follow-up has not run (`docs/BLOCKERS.md`).

## Terminal command shown

```bash
python scripts/demo_grader.py --stack node
```

Recorded on Linux (WSL). Prerequisites: [`docs/setup.md`](setup.md).
