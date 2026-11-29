# Pre-registered experiment

**Freeze tag:** [`prereg-freeze`](https://github.com/vivekyarra/prompt-vs-skill/tree/prereg-freeze) (annotated tag pointing to the original freeze commit `c74e23729987dd8d5b27c8ab2969cac6e2849fcc`). The commit link below remains a fallback.

**Freeze commit:** [`c74e237`](https://github.com/vivekyarra/prompt-vs-skill/commit/c74e23729987dd8d5b27c8ab2969cac6e2849fcc) (merged 2026-11-26T23:39:33Z, 1 minute 19 seconds before the first production trial record at 2026-11-26T23:40:52Z). The pre-registered table below is the one at that commit; every later edit to this file is indexed in "Amendments after the freeze (index)" at the end.

These values are fixed before any real trial runs. Only items marked "set in pilot" may be filled in after the pilot, and they must be frozen and committed before the full run.

| Item | Value |
|---|---|
| Question | Does an Agent Skill get coding agents to a correctly wired Flagsmith experiment more often than Flagsmith's official setup prompt? |
| Hypothesis | Agents given the Agent Skill pass the grader more often than agents given the official prompt, without exceeding the budget more often. |
| Unit | One trial = one agent run on one sample app |
| Identity | The trial ID (`trial-<run_id>-<index>`), unique per trial, used for every Flagsmith call about that trial |
| Flag | `onboarding_method`, multivariate. Control value `prompt`, variation `skill` (with a key, so exposures are recorded) |
| Split | 100% of trials enrolled, 50/50 |
| Exposure | Recorded when the runner calls the experiment-flag method with the trial ID, before the agent starts |
| Primary metric | `integration_verified` (occurrence, higher is better). Sent only when the grader passes all primary checks (C1–C6) |
| Guardrail metric | `over_budget` (occurrence, lower is better). Sent when the agent hits the turn limit or token limit |
| Trait | `stack` = `react`, `node`, or `python` (for secondary breakdown only) |
| Sample target | 150–200 trials per variant (final number set in pilot, see Phase 9) |
| Decision rule | Ship the winning variant only if Flagsmith reports ≥95% win probability for it AND the credible interval on the difference excludes zero AND the guardrail is not significantly worse for it. Otherwise report the result as inconclusive and state roughly how many more trials would be needed. |
| Stopping rule | Do not stop when the result looks good. Stop only when the target sample is reached or the deadline buffer (29 Nov, 12:00 IST) is hit, whichever comes first. |
| Sanity check | Sample ratio check: exposures per variant must be within roughly 45/55. A larger imbalance means a bug; pause and fix before trusting any result. |
| Fairness | Same agent, same model, same tool permissions, same turn and token limits, same sample app pool, same task brief. The only difference between variants is the handoff method. |

## Set in pilot (values chosen later)

| Item | Value |
|---|---|
| Agent (`HANDOFF_AGENT`) | `opencode` (OpenCode 1.19.6 + Nebius Token Factory; see `docs/flagsmith-sdk-notes.md` section 9). Frozen 2026-11-27. |
| Agent model ID | `MiniMaxAI/MiniMax-M3.1-Flash` (chosen from the screening below on the pooled pass rate only; the only candidate that was neither at the floor nor unusable) |
| Model prices per 1M tokens (`HANDOFF_PRICE_IN_PER_M`, `HANDOFF_PRICE_OUT_PER_M`) | input $0.15, output $0.60; cache reads $0.015 (Nebius listing, preflight 2026-11-26). The recorded `cost_usd` uses cache-read pricing; the full-price upper bound is about 6x higher on input |
| Max turns (`HANDOFF_MAX_TURNS`) | 220. The plain 1.5x p90 rule was unusable: the first pilot at 60 turns hit the cap on 10/10 trials. At a 200-turn cap every trial ended on its own (turns 59-161, p90 about 146), and 1.5x p90 is about 220 |
| Max tokens (`HANDOFF_MAX_TOKENS`) | 12,000,000 (1.5x the p90 of about 7M total tokens; the largest successful pilot run used 8.3M) |
| Final sample target | **220 trials total** (about 110 per variant; below the 150-200 per variant in section 2: a budget deviation, see the Pilot section). Fixed: N = min(400, ($35 - $9.5 recorded spend) / (1.5 x $0.076 mean cost of the final Development batch)) = 223, rounded down to 220 |
| Max parallel trials | 5 (`trials.yml`; the pilots ran 10 concurrent jobs with no rate-limit errors) |

## Pilot (Development, 2026-11-26/27): what was run and what was chosen

All pilot trials used the Development environment and are excluded from the experiment (`analysis/analyze.py` only
reads production records with Flagsmith assignment; collect.yml writes everything else to `data/pilot.jsonl`).
Models were screened on the **pooled pass rate only, never on the gap between arms**.

| Model | Trials | Pooled pass (recorded) | Mean cost/trial | Note |
|---|---|---|---|---|
| MiniMaxAI/MiniMax-M3.1-Flash | 30 (3 batches) | 19/30 recorded; 28/30 (93.3%) after grader corrections (see below) | about $0.08 (cache-read pricing) | chosen. First batch ran at a 60-turn cap and was censored |
| Qwen/Qwen3-30B-A3B-Instruct-2507 | 10 | 0/10 | $0.57 (loops to the turn/token limit) | floor; $5.74 spent |
| nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B | 10 | 0/10 | $0.04 | floor |
| nvidia/nemotron-3-super-120b-a12b | 8 | 0/8 | $0.05 | floor |
| openai/gpt-oss-120b | 8 | not scored | $0 | agent never ran under OpenCode (provider error "Expected 'id' to be a string"); the runner now records such trials as `runner_error` |

Spend recorded across all pilots: about $8.6 of the owner's Nebius balance (reported as $57.69 before the pilots).

**Ceiling warning (stated before the run):** with the chosen model both arms are expected to pass about 90% or more.
At that level a true difference smaller than roughly 10 percentage points will most likely be reported as
**inconclusive** at our sample size. This is accepted; the failure-mode analysis stands either way.

**Secondary outcomes, outside the decision rule:** turns, tokens, cost and duration per arm.

**Inference fallback:** Flagsmith returned `inference: null` for the Development pilot. If it is still null at the end
of the production run, the decision rule is applied using our own Beta-Binomial analysis (`analysis/analyze.py`),
clearly labelled as ours and not Flagsmith's.

**Budget deviation:** the owner's instruction was to work autonomously within the Nebius balance; the working cap is
$35 of recorded spend. The sample target is set from the measured cost of the final Development batch (see Freeze log)
and may fall below the 150-per-variant target in section 2; that shortfall is a budget deviation, not a change to
the pre-registered table.

## Flagsmith object IDs (not secrets)

| Object | Value |
|---|---|
| Experiment project | `handoff-experiment`, id 56666, org "Yarra's Org" |
| Experiment environments | Development id 121204, Production id 121205 |
| Sandbox project | `handoff-sandbox`, id 56668, org "Handoff Sandbox" (42328); envs Development 121208, Production 121209 |
| Flag `onboarding_method` | id 306199 (project-level, MULTIVARIATE, control `prompt`, variation `skill` option id 37439 with key `skill`, 50/50) |
| Warehouse connections | Development 13187, Production 13188 (`flagsmith` type, auto-provisioned) |
| Metrics, Development | `integration_verified` 744, `over_budget` 745 |
| Metrics, Production | `integration_verified` 747, `over_budget` 748 |
| Experiment "Handoff pilot" (Development) | id 727, running since 2026-11-26T19:37Z |
| Experiment "Handoff: Prompt vs Skill" (Production) | id 728, running since 2026-11-26T19:36:48Z, 100% rollout, 50/50 |
| Experiment "Handoff: Prompt vs Skill" (replication, Production) | id 1142, same flag, stage `replication`; completed 2026-11-27 at about 11:05Z with rollout decision `control` |
| Dashboard link | `https://app.flagsmith.com/project/56666/environment/<env key>/experiments/<id>` |

Note: Development pilot data contains a few `setup-check-*` identities (see `docs/flagsmith-sdk-notes.md` section 8); exclude them from analysis.

## Freeze log

<!-- Append entries: timestamp (UTC), commit SHA, values frozen. -->

- **2026-11-27, before any production trial.** Code frozen at commit `b056fb14a4d8a3dd9b07cf8e1fd5ade4401bd7e5`
  (branch `feat/pilot-fixes`), tested by a final Development batch of 12 trials with real Flagsmith assignment and
  bare workflow defaults (run 45907896688): 11/12 passed, 0 runner errors, mean cost $0.076, every record carried
  `model=MiniMaxAI/MiniMax-M3.1-Flash`, `max_turns=220`, `repo_sha=b056fb1`. The one failure (skill arm, React) was
  diagnosed as an agent bug (it passed `fetch: globalThis.fetch` into the SDK options, which stops event delivery;
  removing that line makes C2-C7 pass), not a harness artefact. Frozen values: agent `opencode` 1.19.6, model
  `MiniMaxAI/MiniMax-M3.1-Flash`, 220 turns, 12,000,000 tokens, prices $0.15/$0.60 per 1M, max parallel 5,
  N = 220 trials, grader waits 13 s, pass rule C1-C6 unchanged, skill and official prompt as in this commit.
  The merge to `main` is a squash of the same tree; only documentation files changed after the tested commit.
- **Deviation (2026-11-27, after 40 production trials): grader test-environment bug.** The grader ran the app's
  existing test (C1) without the placeholder credential variables it supplies at app start, so apps that read their key
  from the environment at import time were failed for that alone. Found by reading the C1 failures of production
  run 45914099371. The fix is one-directional: the test runs in the clean environment first, and only a failing
  run is retried with the placeholder variables, so no earlier pass can change. Three trials flipped (replayed 3 times
  each with the final grader; see `docs/pilot-regrade.md` on the `archive/process-notes` branch): `trial-45914099371-14` (skill, python),
  `trial-45914099371-7` (skill, python), `trial-45914099371-30` (prompt, node), all originally C1 failures.
  Per-arm rates for the first 40 trials had already been seen when this was decided. Rule applied: only these C1
  verdicts are corrected (`data/corrections.jsonl`); `integration_verified` for them is sent afterwards with
  `ops/backfill_events.py` (late events were verified to be counted in Development: a conversion for an identity
  exposed hours earlier raised the conversion count 8 -> 9). RESULTS.md reports results **as originally graded
  and as corrected**, and with and without the first 40 trials.
- **Diagnosed, not corrected (2026-11-27):** the other three failures of that batch (`docs/production-failure-diagnosis.md` on the `archive/process-notes` branch):
  trials 11 and 20 (skill, React) are agent mistakes (the SDK's isomorphic entry used in a browser loses all
  events); trial 12 (skill, node) is a **grader limitation**: the agent enabled local evaluation (triggered by the
  `ser.` prefix of the grader's placeholder server key) and the local emulator does not implement the environment-document
  endpoint. It is not corrected: whether a real environment document carries experiment enrolment is unverified,
  so counting it as a pass would be a guess. It stays a failure and is flagged here and in RESULTS.md. The skill's
  single verification step runs in Node, which cannot catch the browser-only bug; this is reported as an observation
  about the frozen skill, not changed.
- **Production batching plan:** the first production batch is 10 trials, then a count cross-check against
  Flagsmith, then batches up to 40 trials in total, then a pause until the owner has read the Nebius balance
  (predicted spend is recorded alongside) before the remaining batches. The stopping rule is unchanged: stop at
  220 trials or at 29 Nov 12:00 IST, whichever is first; the win probability is not read to decide.

## Grader corrections found in the pilot

(The pre-registered table above is unchanged.)

- **2026-11-26, grader wait bug.** All three Flagsmith SDKs flush buffered events on a 10 s timer, but the grader waited
  only 3 s after load and 5 s after the click (the spec defaults), so correct integrations without an explicit flush were
  wrongly failed on C3/C4. The grader now waits 13 s (10 s flush interval + 3 s margin) in every browser phase
  (`--load-wait` / `--click-wait`, still overridable). This deviates from the spec's 3 s / 5 s waits for this reason.
  The C1-C6 pass conditions are UNCHANGED. Details: `docs/grader.md`; pilot re-grade: `docs/pilot-regrade.md` on the `archive/process-notes` branch.

- **2026-11-27, C1 test environment (found after the 40 production trials).** The app's existing test ran in a clean
  env without the placeholder credential variables the grader supplies at app start, so apps that read their key from the
  environment at import time failed C1 spuriously (3 of 40 trials). The test now runs clean first and, only if that
  fails, is re-run once with the placeholder keys (pass if that passes). One-directional: a clean pass is never turned into a
  fail. C1-C6 pass conditions are UNCHANGED. Details: `docs/grader.md`; replays: `docs/pilot-regrade.md` on the `archive/process-notes` branch.

- **Known limitation (C6).** The local Flagsmith emulator returns a fixed variant key and the value `Join free`; an integration that
  branches on the variation KEY (e.g. `flag.variant === 'Join_free'`) instead of the flag VALUE cannot be verified and is
  scored as failing C6 (observed in one pilot trial, prompt arm, React). C6's pass condition is unchanged.

## Scope of `integration_verified` (read before interpreting results)

The grader judges runtime behaviour from network traffic. It answers all `*.flagsmith.com` requests
itself and always reports the trial's flag as enrolled in a running experiment. Therefore a trial can
pass without the agent having created the flag, keyed variation, metric or experiment in Flagsmith: the
metric means "the code the agent wrote is wired correctly (experiment-flag read, exposure, conversion on
click, same stable identity, UI driven by the flag)". It does not verify the Flagsmith-side setup.
Any finding about Flagsmith-side setup would need a separate check against the sandbox project.

## Replication (declared before it starts)

Declared on 2026-11-27, before any replication trial has been run.

- **What:** a second run of **220 trials** with the **identical frozen configuration**: the same agent, model, turn
  and token limits, skill, prompt, brief, apps and grader, all taken at the final `main` commit (the frozen
  directories are byte-identical to the primary run's).
- **Regardless of the outcome:** the replication is run whatever the primary result is. It is not conditional on a
  win, a loss or an inconclusive result, and its result cannot cancel or extend the primary run.
- **Separate experiment:** it runs in a **separate Flagsmith experiment** (its own experiment key and data), so its
  exposures and conversions never mix with the primary experiment's. Its records carry `stage: "replication"`, are
  stored in `data/replication.jsonl`, and are analysed with `python analysis/analyze.py --stage replication`.
- **Reporting:** the replication result is reported **next to** the primary result, under the same rules and with the
  same analysis code, and is labelled as the replication.
- **Decision:** the DECISION uses the **primary 220 trials alone**. Pooled numbers (primary + replication, 440
  trials) are secondary: they are reported only if clearly labelled "pooled, secondary" and never replace or
  override the primary decision.
- **Rollout records:** trials run after an experiment has ended (`--assign rollout`, `stage: "rollout"`) send no
  Flagsmith events and are excluded from both analyses.

## Stop line

**All trials end by 28 Nov 2026 12:00 IST.** After that time no trial (primary or replication) is started or
counted, whatever number has been reached. This supersedes the earlier deadline buffer of 29 Nov 12:00 IST quoted in
the stopping rule and the freeze log; the rest of the stopping rule (do not stop because the result looks good)
is unchanged. A run below its target of 220 at that time is reported with the number it reached.

## Follow-up experiment: skill v2 vs the official prompt (exploratory, declared before it starts)

**Status (2026-11-27): not run; the spending cap was reached after the replication. Skill v2 is published for a future follow-up.** The declaration below is kept as written.

Declared on 2026-11-27, before any follow-up trial has been run. Skill v2 was written **after** the primary results (see `docs/fairness.md`, "Skill v2"), so this is an exploratory comparison, not a confirmatory test.

- **What:** the identical frozen agent, model, turn and token limits, official prompt, task brief, apps and grader as the primary run. **Only the skill folder differs:** the skill arm installs `skill/flagsmith-ab-test-v2` (workflow input `skill_dir`, env `HANDOFF_SKILL_DIR`, recorded as `skill_dir`). The frozen v1 is unchanged.
- **Size:** **N = 110 trials** (about 55 per arm), stage `followup`. The count is smaller than the primary because the Nebius budget is limited.
- **Separate experiment:** a separate Flagsmith experiment named **'Handoff: Skill v2'** on the same flag, so its exposures and conversions never mix with the primary or replication experiments. Records carry `stage: "followup"`, are stored in `data/followup.jsonl`, and are analysed with `python analysis/analyze.py --stage followup`.
- **Reporting:** reported alongside, **never pooled** into the primary or the replication.
- **Decision rule:** N/A (exploratory). Report the pass rates, their intervals and the failure causes only; nothing here changes the primary decision.

## Round 04 / rollout: the winner ships through the same flag (2026-11-27)

- **What was done.** On 2026-11-27 at about 11:05Z the replication experiment (id 1142) was completed in Flagsmith with rollout decision `control`. `control` is the official prompt, the winner of the primary experiment, which is the pre-registered decision.
- **Verified.** A check of 5 fresh identities against the same flag, `onboarding_method`, returned `prompt` for all 5.
- **Confirmation trials.** 5 confirmation trials were dispatched in rollout mode (`--assign rollout`, stage `rollout`). They send no Flagsmith events and are excluded from the primary and replication analyses, as declared in the replication section above. Outcome (run 45987658792, records in `data/rollout.jsonl`): all 5 were served `prompt` (react 2, python 2, node 1), sent no events, had no runner errors and passed the wiring check.
- **Not changed.** The primary decision, both analyses and every number in `RESULTS.md` are unaffected by this step.

## Amendments after the freeze (index)

The freeze commit is [`c74e237`](https://github.com/vivekyarra/prompt-vs-skill/commit/c74e23729987dd8d5b27c8ab2969cac6e2849fcc). A git tag could not be created from the environment this work ran in (the proxy blocks tag creation), so the commit URL is the pointer to the frozen state. The table lists every commit that edited this file after the freeze (`git log c74e237..HEAD -- EXPERIMENT.md`), read from its diff.

| Date (UTC) | Commit | What changed | Category |
|---|---|---|---|
| 2026-11-27 01:52Z | [`55184be`](https://github.com/vivekyarra/prompt-vs-skill/commit/55184be6702bf9f005c92e2732677aed3f23db73) | Added the freeze-log entries for the grader test-environment deviation (3 corrected verdicts) and for the three diagnosed, not corrected, failures; added the "C1 test environment" entry under grader corrections (these entries first used the words fake and mock, scrubbed in 642c9c3). | record of event |
| 2026-11-27 07:34Z | [`c51ba0b`](https://github.com/vivekyarra/prompt-vs-skill/commit/c51ba0b93f29908d764595e894e374ff73987c97) | Added the section "Replication (declared before it starts)" and the section "Stop line" (all trials end by 28 Nov 2026 12:00 IST; it supersedes the earlier 29 Nov deadline buffer quoted in the stopping rule and freeze log). | record of event; the stop line is a clarification of the deadline part of the stopping rule |
| 2026-11-27 10:05Z | [`642c9c3`](https://github.com/vivekyarra/prompt-vs-skill/commit/642c9c3c3bd40cf8e79e924a6ea904f9ed2ebea0) | Wording scrubs (fake -> placeholder, mock -> local emulator); documentation paths updated after the docs were consolidated (`docs/verified-facts.md` -> `docs/flagsmith-sdk-notes.md`, process notes pointed to the `archive/process-notes` branch); added the section "Follow-up experiment: skill v2 vs the official prompt" (declared before it starts). | wording only (links and terms); the follow-up declaration is a record of event |
| 2026-11-27 11:42Z | [`37411d8`](https://github.com/vivekyarra/prompt-vs-skill/commit/37411d8bad77a35b7d99b7b2bf3fa9002d24c6dc) | Renamed the heading "Set in pilot (TBD)" to "Set in pilot (values chosen later)"; added the replication experiment (id 1142) row to the Flagsmith object IDs; added the follow-up status line ("not run; the spending cap was reached"); added the section "Round 04 / rollout" (replication completed with rollout decision `control`, 5 confirmation trials). | wording only (heading); record of event (rows, status line, rollout) |
| 2026-11-27 (commit of item 5) | this commit | Inserted the freeze-commit link under the title and appended this index. No existing line was edited. | clarification |
| 2026-11-28 (submission tidy-up) | this commit | Appended this row only. The grader change history this file cites as `docs/grader.md` now lives, unchanged, in `docs/grader-design-notes.md`; `docs/grader.md` is a shorter user guide. Process notes (`docs/followup-runbook.md`, `docs/BLOCKERS.md`) are kept on the [`archive/full-record`](https://github.com/vivekyarra/prompt-vs-skill/tree/archive/full-record/docs) branch. No hypothesis, metric, rule or result changed. | documentation move |
| 2026-11-28 (follow-up amendment) | this commit | Appended the section "Amendment: the skill v2 follow-up runs after the stop line" at the end of this file, before any follow-up trial. No existing line was edited. | amendment |
| 2026-11-28 (follow-up stopped) | this commit | Appended the section "Record: skill v2 follow-up stopped at 10 records" at the end of this file. No existing line was edited. | record |
| 2026-11-29 (second follow-up run and second-model run) | this commit | Appended the section "Amendment: skill v2 follow-up, second run, and an exploratory second-model run" at the end of this file, before any trial of either run. No existing line was edited. | amendment |
| 2026-11-29 (three-arm run) | this commit | Appended the section "Amendment: Run C, an exploratory three-arm run on DeepSeek" at the end of this file, before any trial of that run. No existing line was edited. | amendment |
| 2026-11-29 (Run A not run; Run D declared) | this commit | Appended "Record: Run A was not run" and "Amendment: Run D, a second block of the three-arm run" at the end of this file, before any Run D trial. No existing line was edited. | record and amendment |
| 2026-11-29 (Runs E to I declared) | this commit | Appended "Amendment: Runs E to I, five further blocks of the three-arm run" at the end of this file, before any trial of those runs. No existing line was edited. | amendment |
| 2026-11-29 (Run J declared) | this commit | Appended "Amendment: Run J, a three-arm run on MiniMax M2.7" at the end of this file, before any trial of that run. No existing line was edited. | amendment |
| 2026-11-29 (Run J time limit) | this commit | Appended "Amendment: Run J time limit moved to 13:00 UTC" at the end of this file, while Run J was running and before any of its records was read. No existing line was edited. | amendment |
| 2026-11-29 (Run B finished) | this commit | Appended "Record: Run B finished" at the end of this file. No existing line was edited. | record |
| 2026-11-29 (replacement trials) | this commit | Appended "Amendment: replacement trials for provider errors in the three-arm runs" at the end of this file, after the declared trials and before any replacement trial. No existing line was edited. | amendment |
| 2026-11-29 (Run K declared) | this commit | Appended "Amendment: Run K, a confirmation run of Run J on MiniMax M2.7" at the end of this file, before any trial of that run. No existing line was edited. | amendment |
| 2026-11-29 (Runs C to J finished) | this commit | Appended "Record: Runs C to J finished, with replacement trials" at the end of this file. No existing line was edited. | record |
| 2026-11-29 (Run K time limit) | this commit | Appended "Amendment: Run K runs to its last trial" at the end of this file, before the declared stop time and before any Run K record was read. No existing line was edited. | amendment |
| 2026-11-29 (Run K finished) | this commit | Appended "Record: Run K finished" at the end of this file. No existing line was edited. | record |
| 2026-11-29 (Run L declared) | this commit | Appended "Amendment: Run L, a three-arm run on DeepSeek with a tight token budget" at the end of this file, before any trial of that run. No existing line was edited. | amendment |
| 2026-11-29 (Run L stopped) | this commit | Appended "Record: Run L stopped" at the end of this file. No existing line was edited. | record |

### Comparison with the frozen commit

`git diff c74e237 HEAD -- EXPERIMENT.md` shows additions and exactly five removed lines. The removed lines are the heading rename ("Set in pilot (TBD)" to "values chosen later"), two documentation path updates (`docs/verified-facts.md` to `docs/flagsmith-sdk-notes.md`), one link update (`docs/pilot-regrade.md` now points to the `archive/process-notes` branch) and one wording scrub ("The mock Flagsmith" to "The local Flagsmith emulator"). Nothing else was removed or rewritten.

- **Pre-registered table** (the table under the title, 15 rows: question, hypothesis, unit, identity, flag, split, exposure, primary metric, guardrail metric, trait, sample target, decision rule, stopping rule, sanity check, fairness): the section from the title to "Set in pilot" is **line for line identical** at `c74e237` and at HEAD (22 of 22 lines equal, compared programmatically, not counting the freeze-commit link line that this commit inserts under the title).
- **Values frozen in the pilot table** (agent `opencode` 1.19.6, model `MiniMaxAI/MiniMax-M3.1-Flash`, 220 turns, 12,000,000 tokens, prices, final sample target N = 220, max parallel 5): identical, with one exception that is a documentation path in the agent row (`docs/verified-facts.md` to `docs/flagsmith-sdk-notes.md`). The pilot section and the original freeze-log entry (frozen values: agent, model, 220 turns, 12,000,000 tokens, N = 220, grader waits 13 s, pass rule C1-C6) are also identical.
- **One change touches the stopping rule's deadline.** The "Stop line" section (`c51ba0b`) moves the deadline from 29 Nov 12:00 IST to 28 Nov 2026 12:00 IST, an earlier and stricter cutoff. The stopping rule row of the table was not edited, and the rule itself ("do not stop when the result looks good; stop at the target sample or the deadline") is unchanged. The target of 220 trials was reached before either deadline, so the change did not affect when any run stopped.

None of these amendments changed the hypothesis, the metrics or the decision rule.

## Amendment: emulator serves the environment document (post-freeze), 2026-11-27

Ordered by the repository owner on 2026-11-27, after the replication and the Round 04 rollout, as a documented fix to a frozen path (`grader/mock.py`, the local Flagsmith emulator, plus the minimal wiring in `grader/cli.py`, `grader/checks.py` and `grader/browser.py` that the new endpoint needs).

- **Problem.** SDK local evaluation (`enableLocalEvaluation: true`, server key `ser.`) is legitimate Flagsmith usage. The SDK first downloads `GET <api>/environment-document/` (header `X-Environment-Key: ser.<token>`) and evaluates flags itself. The emulator had no such endpoint, so the SDK fell back to defaults and no `$flag_exposure` fired: a grader limitation counted as a failure of the integration. 8 saved trials (all skill arm, Node: 4 primary, 4 replication) are affected (`data/flagged.jsonl`).
- **What changed.**
  1. `grader/mock.py`: new endpoint `GET .../environment-document/`. With a `ser.` key it returns an environment document for the trial's flag (shape modelled on the live Development document, see `docs/grader.md`: multivariate feature state, `variants` keyed `variant_<i>` with equal weights, `metadata.experiment.in_experiment = true`). Without a `ser.` key it answers 401. Requests are recorded with kind `environment`.
  2. The SDKs bucket identities themselves by hash, so the emulator cannot give "the first identity the variation" there. `FlagsmithEmulator.local_value(identity)` reproduces the engines' hash (`md5("<django_id>,<api_key>_<identifier>")` reduced to a percentage, verified against `@flagsmith/nodejs` 9.5.0 and `flagsmith` 6.7.0) and says what the SDK computed.
  3. `grader/checks.py`, C6 only: the value that the button text is compared with is the value of the flags request for that identity, as before. Only when there is no flags request for that identity AND the app downloaded the environment document, it is `local_value(identity)`. The C6 wording and pass condition are unchanged.
  4. `grader/cli.py` and `grader/browser.py`: under local evaluation the hash can put V1 and V2 on the same variant, and then a hard-coded button text would pass C6 by chance. Only when the document was requested and V1 and V2 have the same expected value, fresh visitors (phases `v3`, `v4`, ... at most 8) are added until one identity has a different expected value, and C6 compares their button texts too. Nothing runs for apps that never request the document, or when V1 and V2 already differ.
- **Not changed.** C1 to C7 pass conditions and wording, the pass rule, the waits, the remote-evaluation path (identities endpoint, first identity gets the variation), `skill/flagsmith-ab-test/`, `prompt/`, `brief/`. Apps that never call the new endpoint see byte-for-byte the same emulator behaviour; the full grader self-test suite (`pytest grader -m grader`) passes again, which shows it.
- **Live check.** Real Flagsmith counts exposures sent by `@flagsmith/nodejs` 9.5.0 under local evaluation: in the Development environment, 6 identities evaluated locally by Node and 2 control identities (Python, remote) gave 8 exposure identities in the experiment results (`ops/rehearsal_node_localeval.py`, ops workflow run 45998239172; the Python SDK under local evaluation had been verified earlier). The emulator therefore reproduces what the real service accepts.
- **Hypothesis, metrics and decision rule did not change.** The experiment, its Flagsmith events, `data/trials.jsonl`, `data/replication.jsonl`, `RESULTS.md` and the pre-registered decision (primary 220 trials alone) are untouched. The saved agent diffs are regraded offline with the final grader as a sensitivity analysis only (`docs/regrade.md`, `data/regrade_results.jsonl`); nothing is sent to or altered in Flagsmith.

### Addendum to the environment-document amendment (2026-11-27, same day, appended after the offline regrade)

Appended, not edited: the entry above stays as written. It listed four grader changes; the regrade and the live check added the following. The hypothesis, the metrics and the decision rule are still unchanged.

- **Fifth change, found by the offline regrade: identity attribution under local evaluation.** The regrade of the 8 flagged trials (run 45999409003) still failed them on C5 and C6 for a grader reason: with SDK local evaluation and no explicit flush, the exposure of the grader's own health-check request (made before any visitor, throw-away identity) is delivered by the SDK's 10 s timer inside the `load` phase and was taken for V1's identity. Only when the environment document was requested, `phase_identity` now skips events whose own `timestamp` is earlier than the start of the phase (`FlagsmithEmulator.phase_starts`). With remote evaluation the flags request decides as before. C1 to C7 pass conditions and wording are unchanged. Self-tests: `test_local_evaluation_without_explicit_flush_passes_with_default_waits` (emulator and proxy) and a unit test.
- **Self-test status, recorded after the fact.** The entry above said the full suite passes while it was still running. Final state for the grader tree `814c52706be0da66043cf4617c3355bcd47fd1f9`: `pytest grader -m grader` passed locally (57 passed, 10 non-grader tests deselected) and the CI `grader` workflow passed on the same commit (e5d0af5). The first local run of the earlier tree (55 passed) predates the fifth change.
- **The live Node check changed Development state (read this).** `ops/rehearsal_node_localeval.py` (ops workflow run 45998239172, Development only, Production untouched) had to start an experiment to observe exposures. `rollover_experiment.py` therefore COMPLETED the experiment that was running in Development, "Handoff pilot 2" (id 1058, rollout decision `control`; a completed experiment cannot be restarted), and created and started "Handoff node localeval rehearsal" (id 1414), which the script completed again (`rollout_winner.py prompt`; five fresh identities then all returned `prompt`). The rehearsal sent exposures and `integration_verified` events for identities `rehearsal-node-1..6` and two remote Python controls `rehearsal-node-ctl-1..2` into experiment 1414 in Development. No Production experiment, flag state, event or record was touched. The docstring of the script originally said the pilot experiment had ended; that was wrong and is corrected in the script.
- **Regrade.** The saved diffs were regraded offline with the final grader: `docs/regrade.md`, `data/regrade_results.jsonl`, `data/regrade_summary.json`. Counting rule fixed in advance; 11 verdict changes counted (3 C1 fix, 8 environment document), all fail to pass; no pass-to-fail change counted. Nothing was sent to or altered in Flagsmith by the regrade.

## Amendment: freeze tag published (2026-11-27)

The repository owner requested publication of the annotated `prereg-freeze` tag at the original freeze commit. The tag link was added under the title. This supersedes the earlier note that the proxy prevented tag creation; that historical note is preserved. No pre-registered value, metric, hypothesis or decision rule changed.

## Declaration: mock vs real Flagsmith agreement check (exploratory, declared before it starts), 2026-11-28

Declared before any real-Flagsmith regrade has been run. Exploratory: it measures how far the local emulator's verdicts agree with verdicts graded against the real service. It cannot change the primary decision, the replication result, any Flagsmith event or any `data/*.jsonl` record.

- **Selection (fixed, committed with this entry):** every trial recorded as failed (`passed` false, as logged, before corrections) in `data/trials.jsonl` (19) and `data/replication.jsonl` (9), plus 20 passing trials drawn with seed 20261128 from the 398 passing trials of both runs that have a non-empty saved diff. Script `scripts/mock_vs_real_select.py`, output `data/mock_vs_real_selection.json` (48 trials). A test (`tests/test_mock_vs_real_select.py`) pins the committed file to the script's output.
- **Where:** the sandbox project (`FS_SANDBOX_*`), one new flag per trial in a sandbox environment. Never the Production or Development experiments (728, 1142, 1058, 1414), never their flags or events.
- **What is compared:** for each selected trial, the saved diff is replayed as in `docs/regrade.md` (same app copy, same placeholder rule for env names), but the app talks to real Flagsmith instead of the emulator. The verdict per check (C2-C6) is read from the recorded traffic plus what the real service then reports for the trial's identities. The comparison baseline is the offline emulator regrade (`data/regrade_results.jsonl`), so that the only difference between the two is mock vs real.
- **Frozen paths:** `grader/` is not changed. The real-Flagsmith harness lives outside it.
- **Reporting:** `docs/mock-vs-real.md`, an agreement table (overall, by arm, by stack, by check), every disagreement listed with its cause. Trials that cannot be replayed (no diff) are listed and left out of the rate.

### Record: mock vs real Flagsmith agreement check run (2026-11-28)

Appended after the run; the declaration above is unchanged. Exploratory. Reported runs: ops workflow 46121487717, 46121490475, 46121493473, 46121496011 (sandbox project only). Before them: 46119629420 (failed at the first artifact download, no verdict) and 46120467895 (4-trial smoke test, same verdicts as the reported run). 47 of the 48 selected trials were replayed (`trial-45947367007-33` has no diff). Same verdict as the emulator regrade: 46 of 47; the one difference (`trial-45967760241-64`, replication, prompt, React: emulator fail C6, real pass) and one same-verdict C6 difference (`trial-45967755797-1`) are both apps that branch on the variant key, which the emulator does not serve (`variant_<i>` instead of the option key). Details: `docs/mock-vs-real.md`, `data/mock_vs_real_results.jsonl`. No recorded verdict, Flagsmith event, experiment-project object or pre-registered decision was changed; `grader/` was not changed.

### Record: variant-key audit after the agreement check (2026-11-28, exploratory)

Appended; nothing above is edited. The agreement check found one emulator limitation: the local emulator returns variant keys `variant_<i>`, real Flagsmith returns the option's own key, so an app that picks the button text from the variant key alone fails C6 on the emulator. `ops/variant_key_audit.py` (ops runs 46126189089, 46126191750, read-only) scanned the artifacts of all 440 trials (425 with a non-empty diff): 12 diffs compare something named `variant` in added source lines, 2 of them without also reading the flag value (`trial-45967755797-1`, `trial-45967760241-64`), both already in the agreement sample. One recorded verdict is therefore an emulator false fail (`trial-45967760241-64`, replication, prompt arm). It is NOT corrected: no verdict, Flagsmith event or decision is changed; `docs/mock-vs-real.md` shows the sensitivity with it counted as a pass. `grader/` is not changed. Wording note: the declaration above says "mock vs real"; in the repository's terms that is "local emulator vs real Flagsmith".

## Amendment: the skill v2 follow-up runs after the stop line (2026-11-28)

Appended before any follow-up trial. The owner raised the spend cap to $40 of recorded spend for the follow-up on 2026-11-28 (UTC). The "Stop line" section named the primary and the replication; the follow-up declared above is exploratory and is run after that time. Two points of its declaration are updated, everything else stands: (1) the grader is the final grader tree `814c52706be0` (after the environment-document amendment), not the tree the primary was graded with; both follow-up arms are graded by the same tree; (2) skill v2 is the tree `274b7bef8135` (extended on 2026-11-27 after the declaration, before any follow-up trial). N = 110 records, stage `followup`, experiment 'Handoff: Skill v2', never pooled, decision rule N/A. The Production flag serves 50/50 while the follow-up runs and is returned to `prompt` afterwards (`ops/rollout_winner.py Production prompt`), which is the primary decision and not a verdict on the follow-up. Procedure: `docs/followup-runbook.md` on the `archive/full-record` branch.

### Record: skill v2 follow-up stopped at 10 records (2026-11-28)

Appended after the run; the declaration and the amendment above are unchanged. Exploratory, never pooled, no verdict.

- **What ran:** Flagsmith experiment 1794 'Handoff: Skill v2' on `onboarding_method` (created 2026-11-28 by ops run 46188346384, 50/50, verified). One `trials` run, 46188415765: 10 trials, stage `followup`, skill tree `274b7bef8135`, grader tree `814c52706be0`, repository commit `8d3550f6bbdc`, agent OpenCode 1.19.6, model `MiniMaxAI/MiniMax-M3.1-Flash`, limits and prices as frozen.
- **Why it stopped:** the model provider returned "Payment Required: You have exhausted your budget" during the batch. 6 of the 10 trials ended as runner errors (one before the agent started, five mid-run). `scripts/check_followup_records.py data/followup.jsonl --expect 10 --cap-usd 40` reports `FOLLOW-UP RECORDS: FAIL` (runner errors 60%, over the 5% stop limit). No further batch was dispatched. The follow-up reached 10 of its 110 records.
- **What was graded:** 4 trials. Prompt arm: 2 of 3 passed (one Node trial failed C6). Skill v2 arm: 1 of 1 passed. Four graded trials support no conclusion about skill v2; none is drawn.
- **Flagsmith counts (read by ops run 46191864696, as of 2026-11-28T21:30:01Z, before the experiment was ended):** exposures control 5, skill 5; `integration_verified` control 2, skill 1; `over_budget` 0 and 0. They match the records in `data/followup.jsonl` (5 per arm; passes prompt 2, skill 1). Runner-error trials count in Flagsmith as exposed non-conversions.
- **Recorded spend:** $1.49 for the 10 records (cache-read pricing).
- **Closed out:** experiment 1794 was completed on 2026-11-28T21:30:41Z with rollout decision `control` (ops run 46191926143); 5 fresh identities all returned `prompt`. This restores the pre-registered primary decision on the flag and is not a verdict on the follow-up.
- **Also run, in Development only, with local assignment and no Flagsmith exposure:** a 4-trial pilot of `deepseek-ai/DeepSeek-V4.1-Flash-1017` (`trials` run 46190282074), to see whether a second model can do the task under the same agent. 4 of 4 passed (skill v1 arm 3, prompt arm 1). It is a feasibility check, not an experiment, and is not in `data/`.
- **Status:** skill v2 remains not measured. The primary result and the replication are unaffected.

## Amendment: skill v2 follow-up, second run, and an exploratory second-model run (2026-11-29)

Appended before any trial of either run. Both are exploratory, are never pooled with the primary, the replication or each other, and cannot change the pre-registered result.

**Why a second run.** The follow-up declared above stopped at 10 of 110 records when the model provider's budget ran out (see "Record: skill v2 follow-up stopped at 10 records"). Experiment 1794 is completed and cannot be resumed. Those 10 records stay in `data/followup.jsonl` and are not reused.

**Run A: skill v2 follow-up, second run (Production).**
- Same question, arms, agent, limits, brief, apps, skill tree (`274b7bef8135`) and grader tree (`814c52706be0`) as the follow-up declaration and its amendment.
- Model: MiniMax-M3.1-Flash, the model of the primary and the replication. It is served by a different provider this time (NVIDIA API, model id `minimaxai/minimax-m3.1-flash`) because the original provider account has no balance. The provider change is the only difference from the declared follow-up.
- A new Flagsmith experiment on `onboarding_method`, named 'Handoff: Skill v2 run 2', 50/50, stage `followup`. N = 110 records in total, runner errors included, no top-up batches, no early stop on a result.
- Records go to `data/followup_run2.jsonl`. Decision rule N/A; the two pass rates, their intervals and the failure causes are reported.

**Run B: second model, DeepSeek (Development environment).**
- Question: does the official prompt versus skill v2 comparison look the same on a second model? Arms: official prompt (control) and skill v2 (tree `274b7bef8135`). Same agent (OpenCode 1.19.6), brief, apps, limits and grader tree (`814c52706be0`).
- Model: `deepseek-ai/DeepSeek-V4-Flash-0731`, served by Dahl. A 4-trial pilot with local assignment (`trials` run 46230163506, not counted) showed about 2 million tokens per trial; the available token grant covers about 45 trials.
- It runs in the **Development** environment of the same Flagsmith project so that it can run at the same time as Run A: its own experiment on that environment's `onboarding_method`, named 'Handoff DeepSeek skill v2', 50/50. N = 40 records in total, runner errors included. If the token grant runs out first, the run stops and is reported with the number it reached.
- Records go to `data/deepseek_skill_v2.jsonl`. With about 20 trials per arm this run can only show a large difference; it is reported with intervals and no verdict.

**Both runs.** After the last trial of each run, a Flagsmith snapshot is taken, the experiment is completed and the flag in that environment is returned to `prompt`.

## Amendment: Run C, an exploratory three-arm run on DeepSeek (2026-11-29)

Appended before any trial of Run C. Exploratory, never pooled with any other run, and it cannot change the pre-registered result.

- **Question:** on a second model, how do skill v1 and skill v2 each compare with the official prompt?
- **Arms:** official prompt (control), skill v1 (tree `eb5aa00e5679`, the skill measured in the primary) and skill v2 (tree `274b7bef8135`). Equal thirds.
- **Model and agent:** `deepseek-ai/DeepSeek-V4-Flash-0731` served by Dahl, OpenCode 1.19.6. Same brief, apps, limits and grader tree (`814c52706be0`) as Runs A and B.
- **Flagsmith:** its own flag `onboarding_method_three_arm` (multivariate: control `prompt`, variations `skill_v1` and `skill_v2`) and its own experiment 'Handoff three arm DeepSeek', in the Development environment so that it runs beside Runs A and B. `onboarding_method` is not touched.
- **Code:** three-arm support is on the branch `feat/three-arm` (pull request 37); trials are dispatched from that branch, and `repo_sha` in each record names the commit. Two-arm behaviour is unchanged.
- **Size:** N = 42 records in total (about 14 per arm), stage `threearm`, runner errors included. The size is set by the token grant available (about 2 million tokens per trial). If the grant runs out first, the run stops and is reported with the number it reached.
- **Reporting:** counts and intervals per arm, prompt against each skill arm, and skill v1 against skill v2 from our own log. With about 14 trials per arm this run can only show a large difference; no verdict is drawn. Records go to `data/three_arm_deepseek.jsonl`.

### Record: Run A was not run (2026-11-29)

Appended. Before any Run A trial, a 4-trial pilot with local assignment (`trials` run 46231426070, Development, not counted) tested MiniMax-M3.1-Flash through the NVIDIA API. All four trials hit the 30-minute wall-clock limit after 40 to 72 turns; three failed because the agent had not finished. The provider is too slow for this task, so a run there would measure provider speed and could not be compared with the primary. Run A was therefore not dispatched: experiment 2089 'Handoff: Skill v2 run 2' has no exposures and was completed on 2026-11-29T06:31:53Z with rollout decision `control` (ops run 46233869419; 5 fresh identities returned `prompt`). Skill v2 remains not measured on MiniMax-M3.1-Flash.

## Amendment: Run D, a second block of the three-arm run (2026-11-29)

Appended before any trial of Run D. Same design as Run C in every respect (arms, model `deepseek-ai/DeepSeek-V4-Flash-0731` through Dahl, agent, brief, apps, limits, grader tree, flag `onboarding_method_three_arm`, experiment 'Handoff three arm DeepSeek', code branch), with a separate token grant. N = 42 further records, stage `threearm`, runner errors included; it stops early only if its token grant runs out. It was decided before any Run C result was read. Run C and Run D share one Flagsmith experiment, so Flagsmith reports them together; our own log reports each block (by `trials` run id) and both together. Exploratory, no verdict.

## Amendment: Runs E to I, five further blocks of the three-arm run (2026-11-29)

Appended before any trial of Runs E to I. Same design as Runs C and D in every respect (arms, model, agent, brief, apps, limits, grader tree, flag, Flagsmith experiment 2104, code branch); each block has its own token grant and N = 42 records, so the three-arm run has a target of 294 records in total, about 98 per arm. A block stops early only if its token grant runs out, and is then reported with the number it reached.

What was known when this was decided: the first three Run C records (all in the `skill_v1` arm, all passed) and Flagsmith's exposure counts for 8 identities (control 3, skill_v1 4, skill_v2 1). No comparison between arms was available. The reason for the larger size is that more token grants became available, not any result. Exploratory, never pooled with the primary or the replication, no verdict.

## Amendment: Run J, a three-arm run on MiniMax M2.7, the same model family as the primary (2026-11-29)

Appended before any trial of Run J. Exploratory, never pooled with any other run, and it cannot change the pre-registered result.

- **Why:** the skill v2 follow-up on the primary model (MiniMax M3.1 Flash) stopped at 10 records and Run A was not run, because no working access to that model remained. Run J asks the same question on the nearest model we can reach, `MiniMaxAI/MiniMax-M2.7` through Dahl (`https://inference.dahl.global/v1`). It is a different model from the primary, so it does not complete the stopped follow-up; it is a separate same-family run and is reported as that.
- **Arms:** `prompt` (control), `skill_v1` (`skill/flagsmith-ab-test`), `skill_v2` (`skill/flagsmith-ab-test-v2`), one third each, assigned by Flagsmith.
- **Flagsmith:** its own flag `onboarding_method_three_arm_minimax` and its own experiment 'Handoff three arm MiniMax M2.7' in the Development environment. `onboarding_method` and `onboarding_method_three_arm` are not touched.
- **Everything else** (agent, brief, apps, limits, grader tree, metrics, code branch `feat/three-arm`, stage `threearm`) is the same as Run C.
- **Size:** N = 330 records, about 110 per arm, in five blocks of 66, each block on its own token grant. Runner errors are included. A block stops early only if its token grant runs out or at 10:30 UTC on 2026-11-29, and is then reported with the number it reached.
- **Records:** `data/three_arm_minimax.jsonl`.
- **Comparisons reported:** each skill arm against the prompt arm, and skill v2 against skill v1, with intervals. No verdict.

What was known when this was decided: a pilot of 4 trials with local assignment on this model (trials run 46235008406), of which three records had been read: one skill-arm trial passed and two prompt-arm trials failed, each in about two minutes with no runner error. Pilot records are not part of Run J.

## Amendment: Run J time limit moved to 13:00 UTC (2026-11-29)

Appended while Run J was running. The stop time of Run J moves from 10:30 UTC to 13:00 UTC on 2026-11-29, so that all 330 declared trials can finish; the size and everything else stay as declared. The reason is throughput: GitHub ran fewer jobs in parallel than expected. No Run J record had been read when this was decided; only job counts (finished, queued, failed) were known. Runs B to I have no time limit and are not changed.

## Record: Run B finished (2026-11-29)

Run B (prompt against skill v2 on DeepSeek V4 Flash, Flagsmith experiment 2088, Development) ran all 40 declared trials in `trials` run 46232273550, with no runner error and no limit hit. Records: `data/deepseek_skill_v2.jsonl`. Flagsmith results snapshot: `data/flagsmith_deepseek_skill_v2_results.json` (ops run 46242694728, as of 2026-11-29T08:32:11Z).

- Our log: prompt 26 of 29 passed, skill v2 10 of 11 passed. Flagsmith: control n = 29, sum = 26; skill n = 11, sum = 10. The two agree.
- Sample ratio: 29 to 11 against a 50/50 flag (chi-square 8.10, p = 0.0044). This is a sample ratio mismatch and is reported with the run. We did not find its cause.
- Experiment 2088 was completed with rollout decision control at 2026-11-29T08:33:19Z (ops run 46243118536); five fresh identities then all received `prompt`.
- Exploratory, no verdict, never pooled.

## Amendment: replacement trials for provider errors in the three-arm runs (2026-11-29)

Appended after the declared trials of Runs C to J had finished and their records had been read, and before any replacement trial.

- **What happened:** 28 of the 294 DeepSeek records and 12 of the 330 MiniMax M2.7 records are runner errors caused by the model provider (Dahl): "all hosts are at capacity" (13), "too many parallel requests for this API key" (7), and reply streams that ended mid-task (20). In these trials the agent did not get to finish, so they carry no information about the handoff.
- **Change:** each such record is replaced by one new trial in the same Flagsmith experiment (28 on DeepSeek in experiment 2104, 12 on MiniMax M2.7 in experiment 2165), with the same configuration and a fresh Flagsmith assignment. A replacement that again ends in a provider error is replaced once more, until 11:15 UTC on 2026-11-29. The results tables report completed trials; the provider-error records stay in the data files and are counted in a note.
- **Limits of this change:** it was decided after the results were known, so it is a deviation from "runner errors are included", and both views are reported. Flagsmith counted the provider-error trials as exposures without a conversion, so Flagsmith's totals are larger than the completed-trial tables by exactly those records. Replacement arms are assigned by Flagsmith, not matched to the arm of the lost trial.
- **Known when decided:** completed trials on DeepSeek: prompt 77 of 84, skill v1 81 of 87, skill v2 92 of 95. On MiniMax M2.7: prompt 4 of 106, skill v1 27 of 117, skill v2 31 of 95.

## Amendment: Run K, a confirmation run of Run J on MiniMax M2.7 (2026-11-29)

Appended before any trial of Run K. Exploratory, analysed on its own, never pooled with the primary or the replication.

- **Why:** Run J showed a large gap between the arms on MiniMax M2.7. Run K repeats Run J as a separate Flagsmith experiment to see whether that gap appears again. It was decided after the Run J results were read (completed trials: prompt 4 of 106, skill v1 27 of 117, skill v2 31 of 95), so it is a confirmation of a result we had seen, and it is reported as that.
- **Design:** identical to Run J (arms, model `MiniMaxAI/MiniMax-M2.7` through Dahl, agent, brief, apps, limits, grader tree, metrics, stage `threearm`), code from `main`.
- **Flagsmith:** its own flag `onboarding_method_three_arm_minimax_2` and its own experiment 'Handoff three arm MiniMax M2.7 confirmation' in the Development environment.
- **Size:** N = 330 records in five blocks of 66. It stops at 11:45 UTC on 2026-11-29 or when a token grant runs out, and is then reported with the number it reached. Trials that end in a provider error are not replaced; they are counted in a note, as in Run J.
- **Records:** `data/three_arm_minimax_confirmation.jsonl`.
- **What would count as confirmed:** in Run K alone, each skill arm has a higher pass rate than the prompt arm with a 95% credible interval on the difference that excludes zero. Anything else is reported as not confirmed.

## Record: Runs C to J finished, with replacement trials (2026-11-29)

- **Runs C to I (DeepSeek V4 Flash, Flagsmith experiment 2104):** all 294 declared trials ran; 28 ended in a provider error and all 28 replacement trials completed. `data/three_arm_deepseek.jsonl` holds 322 records, 294 of them completed trials. Completed trials: prompt 83 of 92, skill v1 93 of 99, skill v2 100 of 103. Flagsmith snapshot `data/flagsmith_three_arm_deepseek_results.json` (ops run 46252924723, as of 2026-11-29T10:34:02Z): control n = 107, sum = 83; skill_v1 n = 105, sum = 93; skill_v2 n = 110, sum = 100; chance to win skill_v2 0.992, skill_v1 0.976. The pass counts agree with our log; the exposure counts are the completed trials plus the provider-error trials. The experiment was completed with rollout decision control (ops run 46253136599), as declared for an exploratory run with no verdict.
- **Run J (MiniMax M2.7, Flagsmith experiment 2165):** all 330 declared trials ran; 12 ended in a provider error; of the 12 replacements one ended in a provider error and was replaced once more. `data/three_arm_minimax.jsonl` holds 343 records, 330 of them completed trials. Completed trials: prompt 5 of 110, skill v1 27 of 119, skill v2 31 of 101. Flagsmith snapshot `data/flagsmith_three_arm_minimax_results.json` (ops run 46253837368, as of 2026-11-29T10:48:25Z): control n = 114, sum = 5; skill_v1 n = 124, sum = 27; skill_v2 n = 105, sum = 31; chance to win skill_v2 0.967, skill_v1 0.955. The pass counts agree with our log. The experiment was completed with rollout decision control (ops run 46254438764). Run J finished before its first time limit; the later limit was not needed.
- **Replacement runs:** `trials` runs 46249669147 and 46249677505 (DeepSeek), 46249686051, 46249694444, 46249702419 and 46252912589 (MiniMax M2.7).
- **A pilot that is not part of any run:** 4 trials each on GLM 5.3 Flash (run 46235000504) and MiniMax M2.7 (run 46235008406) with local assignment. GLM was not taken further because trials took 18 to 30 minutes.
- **Failure analysis for Run J:** `docs/minimax-m27-failures.md`, written after the results and exploratory.
- All of this is exploratory and is never pooled with the primary result or the replication. Report: `docs/exploratory-runs.md`.

## Amendment: Run K runs to its last trial (2026-11-29)

Appended while Run K was running, before its declared stop time of 11:45 UTC. The time limit of Run K is removed so that the trials already queued can finish; the size and everything else stay as declared. No Run K trial record had been read when this was decided. What was known: job counts (about 39 trials still to finish) and that some trials had ended in provider errors.

## Record: Run K finished (2026-11-29)

Run K (confirmation run on MiniMax M2.7, Flagsmith experiment 2736) ran all 330 declared trials in `trials` runs 46250260588, 46250269003, 46250277774, 46250286506 and 46250295648; the last trial ended after the first declared stop time, under the amendment above. 240 trials completed and 90 ended in a provider error (prompt 31, skill v1 29, skill v2 30); as declared, these were not replaced. Records: `data/three_arm_minimax_confirmation.jsonl`.

- Completed trials: prompt 4 of 66, skill v1 20 of 91, skill v2 29 of 83. Differences against the prompt: skill v1 +0.152 [+0.047, +0.257], skill v2 +0.280 [+0.160, +0.397]. By the test declared before the run, the Run J result is confirmed.
- Flagsmith snapshot `data/flagsmith_three_arm_minimax_confirmation_results.json` (ops run 46261932730, as of 2026-11-29T12:22:42Z): control n = 97, sum = 4; skill_v1 n = 120, sum = 20; skill_v2 n = 113, sum = 29. The pass counts agree with our log. The snapshot holds no inference block for this experiment.
- The experiment was completed with rollout decision control (ops run 46262814127).
- Exploratory, analysed on its own, never pooled with the primary result or the replication.

## Amendment: Run L, a three-arm run on DeepSeek with a tight token budget (2026-11-29)

Appended before any trial of Run L. Exploratory, analysed on its own, never pooled with any other run.

- **Question:** in the earlier runs the guardrail `over_budget` almost never fired, because the limits (220 turns, 12M tokens) were far above what a trial uses. Run L asks what the guardrail shows when the budget is close to real use.
- **Design:** identical to Run C (three arms, model `deepseek-ai/DeepSeek-V4-Flash-0731` through Dahl, agent, brief, apps, grader tree, metrics, stage `threearm`, code from `main`), with one change: the token limit is 1,500,000 per trial. The turn limit stays at 220.
- **How the budget was chosen:** from Run C to I, already seen: median tokens per trial were 1.64M for the prompt arm, 0.86M for skill v1 and 1.20M for skill v2. The limit sits between them, so this run is expected to separate the arms on the guardrail, and it is reported with that in mind.
- **Flagsmith:** its own flag `onboarding_method_three_arm_budget` and its own experiment 'Handoff three arm DeepSeek tight budget' in the Development environment. Metrics as before: `integration_verified` (primary) and `over_budget` (guardrail).
- **Size:** N = 90 records in three blocks of 30. It stops at 16:45 UTC on 2026-11-29 or when a token grant runs out. Provider-error trials are not replaced; they are counted in a note.
- **Records:** `data/three_arm_deepseek_budget.jsonl`.
- **Reported:** per arm, the share of trials that went over budget and the pass rate, with intervals. No verdict.

## Record: Run L stopped (2026-11-29)

Run L (tight token budget on DeepSeek, Flagsmith experiment 3036) was stopped at about 15:38 UTC, before its declared size, because the model provider was ending most replies mid-task. 40 records exist in `data/three_arm_deepseek_budget.jsonl` (`trials` runs 46277201733, 46277216547, 46277231679): 21 completed trials and 19 provider errors. Of the completed trials all 21 passed; the guardrail `over_budget` fired in 2 of 6 prompt trials, 1 of 8 skill v1 trials and 2 of 7 skill v2 trials. The experiment was completed with rollout decision control (ops run 46279656985). The run is too small to support a comparison and is not used in any report.

