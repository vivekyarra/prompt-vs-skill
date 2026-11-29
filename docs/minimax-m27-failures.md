# Why the official setup prompt fails on MiniMax M2.7 (Run J)

Scope: the five runs 46235835576, 46235843055, 46235850570, 46235858033, 46235864959 (330 trial folders).
Trials with `runner_error: true` are left out (4 per arm), which leaves 318 completed trials.
Every number below was produced by a script over `trial_record.json`, `grader_result.json`, `diff.patch`
and `agent_output.jsonl`. Nothing is estimated. The section "What was checked by reading" says which
numbers were also confirmed by eye.

| | Prompt | Skill v1 | Skill v2 |
|---|---|---|---|
| Completed trials | 106 | 117 | 95 |
| Passed | 4 | 27 | 31 |
| Failed | 102 | 90 | 64 |

## Short answer

Two different things go wrong, and only the second one is about the prompt's content.

1. **About a third of all sessions stop before any app code is written, in every arm.** The agent's
   session ends in the middle of the Flagsmith CLI steps. This is the model and agent harness, not the
   prompt wording: it happens at a similar rate with the skills (37 of 106 prompt, 31 of 117 skill v1,
   22 of 95 skill v2).
2. **When the agent does write app code, the prompt arm almost always writes wrong SDK code.**
   Of trials that edited the app source, 4 of 69 passed in the prompt arm, against 27 of 86 (skill v1)
   and 31 of 73 (skill v2). The prompt contains no SDK code. It tells the agent to read
   `https://docs.flagsmith.com/experimentation/run-an-experiment` for the code. **No prompt-arm trial
   opened that page (0 of 106 trials have any tool call containing `docs.flagsmith.com`).** So the
   agent wrote the SDK calls from memory, and its memory is of the older SDK: `enableAnalytics`
   instead of `enableEvents`, `identity=` instead of `identifier=`, plain flag reads, guessed imports.

The clearest single number: SDK initialised with events enabled (`enableEvents: true` /
`enable_events=True`) in 19 of 69 app-editing prompt trials, 74 of 86 for skill v1, 73 of 73 for
skill v2. All 4 prompt-arm passes are among those 19.

Checked again after the replacement trials finished: 0 of 110 completed prompt-arm trials have a tool call that contains `docs.flagsmith.com`.

## Table of causes

One primary cause per failed trial. Rules (applied in this order by script):
no app source file in the diff -> cause 1; grader says `No module named 'flagsmith'` -> cause 3;
any other C1 failure -> cause 2; C2 "no Flagsmith traffic" -> cause 4; C2 "traffic but no exposure" ->
cause 5; first failure is C3-C6 -> cause 6. "App source" means `src/*.jsx` (not tests), `app.js`,
`server.js`, `app.py`, `templates/index.html`.

| # | Cause | Prompt | Skill v1 | Skill v2 |
|---|---|---|---|---|
| 1 | No app code written (session stopped during the Flagsmith CLI steps) | 37 | 31 | 22 |
| 2 | App crashes at start, on first request, or its existing test fails (wrong SDK usage) | 37 | 35 | 28 |
| 3 | Python SDK imported but not added to `requirements.txt` | 5 | 7 | 7 |
| 4 | App runs but never calls Flagsmith (error swallowed or wrong init) | 11 | 8 | 1 |
| 5 | Flags are fetched but no `$flag_exposure` event is sent | 10 | 6 | 0 |
| 6 | Later check fails (C3 conversion, C4 identity, C6 flag drives UI) | 2 | 3 | 6 |
| | Total failed | 102 | 90 | 64 |

Prompt arm by stack:

| Cause | react | node | python |
|---|---|---|---|
| 1 No app code written | 8 | 17 | 12 |
| 2 App crashes / test fails | 12 | 14 | 11 |
| 3 Python SDK not in requirements | 0 | 0 | 5 |
| 4 App runs, never calls Flagsmith | 4 | 1 | 6 |
| 5 Flag fetched, no exposure | 10 | 0 | 0 |
| 6 Later check | 0 | 1 | 1 |
| Failed / completed | 34 / 36 | 33 / 34 | 35 / 36 |

For reference, the raw grouping by the grader's first failed check (before looking at any diff):

| Grader's first failure message | Prompt | Skill v1 | Skill v2 |
|---|---|---|---|
| C2: no Flagsmith traffic observed | 48 | 39 | 23 |
| C1: app exited with code 1 | 17 | 21 | 13 |
| C1: existing test failed | 16 | 19 | 20 |
| C2: traffic seen but no `$flag_exposure` | 10 | 6 | 0 |
| C1: app not healthy within 120s | 7 | 1 | 1 |
| C1: Join button not found | 2 | 1 | 1 |
| C6: button text differs from flag value | 2 | 2 | 3 |
| C3: no `join_clicked` after click | 0 | 1 | 1 |
| C4: conversion identity differs | 0 | 0 | 2 |

Prompt arm, same grouping by stack: react = 12 no traffic, 10 no exposure, 9 test failed, 2 button not
found, 1 app exited. node = 18 no traffic, 7 app exited, 4 test failed, 3 not healthy, 1 C6.
python = 18 no traffic, 9 app exited, 4 not healthy, 3 test failed, 1 C6.

"No Flagsmith traffic" (48) splits into 37 trials with no app code at all (cause 1) and 11 with app
code that never reaches Flagsmith (cause 4).

## How often is the diff empty or missing the app source?

| Diff content (all completed trials) | Prompt | Skill v1 | Skill v2 |
|---|---|---|---|
| Empty diff | 7 | 23 | 18 |
| Diff present but no app source file (only `flagsmith.json`, `package.json`, lock file, or a stray file) | 30 | 8 | 4 |
| App source edited | 69 | 86 | 73 |
| of which passed | 4 | 27 | 31 |

The prompt arm has fewer empty diffs only because its CLI steps (`flagsmith init`) write
`flagsmith.json` early. The total without app code is 37, 31, 22.

## Top causes in the prompt arm

### Cause 1. No app code written (37 prompt, 31 skill v1, 22 skill v2)

What happens: the agent works through the Flagsmith CLI steps (flag, variation, metric, experiment)
and the session ends before it touches the app. In 33 of the 37 prompt trials the last message is a
tool call that the model wrote out as plain text instead of making it, so the agent harness saw a
message with no tool call and ended the session. 2 more hit the time limit and 2 ended in other ways.
For those 33, the call that was never run was a Flagsmith CLI or API call in 23, a file or SDK read in
6, an SDK install in 2, a file edit in 2.

This ending is common in every arm: 60 of 106 prompt sessions, 60 of 117 skill v1, 45 of 95 skill v2
ended on a text tool call (some of them after the code was already written, and 2, 5 and 6 of them
still passed). So this is not caused by the prompt text. The prompt does make it more costly: steps 3
to 6 (CLI, flag, metric, experiment) all come before step 7 (code), so a session that dies early has
written nothing the app can use.

Example: trial-46235835576-15 (node, 13 turns). The whole diff is:

```diff
+++ b/flagsmith.json
+{
+  "$schema": "https://raw.githubusercontent.com/Flagsmith/flagsmith-cli/v2.0.0/schema/flagsmith.json",
+  "project": ***,
+  "environment": "***"
+}
```

Its last message ends with an `npm install @flagsmith/flagsmith-nodejs` command written as text (also
the wrong package name).

What the skills do: nothing specific. They lose 26% and 23% of trials the same way (prompt: 35%).

### Cause 2. App crashes or its test fails because of wrong SDK usage (37 prompt)

The agent wrote code, but against an SDK surface it guessed. Counts over the 37 (script, regex on the
added lines): 18 call the experiment method without enabling events, 10 never call the experiment
method, 9 enable events but break on something else (import, constructor, argument).

Typical mistakes seen in the diffs:

- Python and Node: `get_experiment_flag` / `getExperimentFlag` called on a client built without
  events. Both SDKs throw (`ValueError: Events must be enabled to use experiment flags.`), the
  request returns 500 and the app never becomes healthy.
- Python: guessed import path for `EventProcessorConfig` (`flagsmith.configuration`, `flagsmith.tick`,
  `flagsmith.client`, `flagsmith.processor`): 6 of 24 app-editing python trials, 1 of 28 in skill v1,
  0 of 19 in skill v2. The agent was importing it only because step 8 of the prompt mentions
  `EventProcessorConfig(max_buffer_items=1)`.
- Node: `import Flagsmith from '@flagsmith/nodejs'` (no default export), `@flagsmith/flagsmith-nodejs`
  (no such package), or the browser SDK used on the server: 6 of 17 app-editing node trials.
- React: `new Flagsmith({...})` on the browser SDK, `.setup()`, `.start()`: 6 of 28. Init option
  `environmentKey` or `environmentAPIKey` instead of `environmentID`: 10 of 28 (all 10 failed).

Example: trial-46235864959-36 (python). Grader: `ValueError: Events must be enabled to use experiment flags.`

```diff
+flagsmith_client = Flagsmith(
+    environment_key=os.environ.get("FLAGSMITH_SERVER_KEY"),
+    enable_local_evaluation=False,
+    enable_analytics=True,
+)
...
+    flag = flagsmith_client.get_experiment_flag(
+        feature_name="join_button_trial_46235864959_36",
+        identifier=g.vid,
+    )
```

The agent read "initialise it with events enabled" and wrote `enable_analytics=True`, the older
option. Across the prompt arm, 32 of 69 app-editing trials use `enableAnalytics` / `enable_analytics`,
28 of them without the events option (skill v1: 9 and 8 of 86; skill v2: 0 of 73).

What the skills say: both give the code. Skill v1: "Initialize the SDK with the client key and events
ENABLED (Node/Python throw otherwise)" plus `fs = Flagsmith(environment_key=KEY, enable_events=True)`.
Skill v2 adds the imports and constructors for every runtime, for example
`import { Flagsmith } from '@flagsmith/nodejs'` and
`await flagsmith.init({ environmentID: CLIENT_KEY, enableEvents: true })`.
The prompt has none of this: no option name, no import, no constructor. It only links the docs page.

Note that cause 2 is still large in the skill arms (35 and 28). Skill v1 has no Node constructor or
import line, and 15 of its 29 app-editing node trials use a wrong import. The skills fix "events not
enabled" and "no experiment method" (0 such cases in skill v2) but not every crash.

### Cause 5. Flags fetched, no exposure event (10 prompt, all React)

The browser SDK does not throw when events are off. `getExperimentFlag` returns the value, the button
text is right, and no `$flag_exposure` is ever sent. 9 of the 10 call `getExperimentFlag` without
`enableEvents: true`; 1 uses a plain `getValue`.

Example: trial-46235843055-34 (react):

```diff
+flagsmith.init({
+  environmentID: '***',
+  enableLogs: false,
+  enableAnalytics: true
+})
...
+      const flag = flagsmith.getExperimentFlag('join_button_trial_46235843055_34')
+      if (flag && flag.enabled && flag.value) {
+        setButtonText(flag.value)
```

Across all React app-editing trials in the prompt arm, 21 of 28 call the experiment method with events
off (skill v1: 7 of 29; skill v2: 0 of 24).

What the skills say: skill v2 has the exact line
`await flagsmith.init({ environmentID: CLIENT_KEY, enableEvents: true });` and
`<FlagsmithProvider ... options={{ environmentID, enableEvents: true }}>`. Skill v1 only says
"events ENABLED" in words for JavaScript and still has 6 failures here; skill v2, with the literal
option in code, has 0. That is direct evidence that the option name must be spelled out.

### Cause 4. App runs but never calls Flagsmith (11 prompt)

The code has a mistake that throws before any request is made, and a `try/except` (7 of the 11) or a
missing key guard hides it. The page shows the control text and looks fine. In the 11: 5 call the
experiment method with events off, 4 use no experiment method, and in python 4 of the 6 pass
`identity=` to an SDK call that takes `identifier`.

Example: trial-46235864959-60 (python). Events are enabled, the method is right, and one wrong keyword
kills both calls silently:

```diff
+    try:
+        flag = flagsmith_client.get_experiment_flag("join_button_trial_46235864959_60", identity=g.vid)
+        if flag and flag.enabled:
+            button_text = flag.get_value()
+    except Exception:
+        pass
...
+        flagsmith_client.track_event("join_clicked", identity=g.vid)
```

`identity=` inside an SDK call appears in 13 of 24 app-editing python trials in the prompt arm and in
0 of 28 and 0 of 19 in the skill arms.

What the skills say: `flag = fs.get_experiment_flag("<flag>", identifier=visitor_id)` and
`fs.track_event("<event>", identifier=visitor_id)`. The prompt never names the Python method or its
argument (it names only `getExperimentFlag` and `useExperiment`). Not calling the experiment method at
all: 17 of 69 app-editing prompt trials (9 of them python), 1 of 86 and 1 of 73 in the skill arms. The
skills also say "Plain flag reads (`getValue`, `get_flags`, `useFlags`) record no exposure; use the
experiment method."

### Cause 3. Python SDK not in requirements.txt (5 prompt, 7 skill v1, 7 skill v2)

The agent ran `pip install` in its own shell, imported `flagsmith` in `app.py`, and never added it to
`requirements.txt`. A clean install then fails with `ModuleNotFoundError: No module named 'flagsmith'`.

Example: trial-46235858033-66 (python). The diff touches only `app.py` and `flagsmith.json`:

```diff
 from flask import Flask, g, jsonify, render_template, request
 
+from flagsmith import Flagsmith
+
 app = Flask(__name__)
 
+flagsmith = Flagsmith(
+    environment_key=os.environ.get("FLAGSMITH_SERVER_KEY"),
+    enable_local_evaluation=False,
+)
```

Neither the prompt nor the skills prevent this. The prompt says "Install or upgrade the SDK"; the
skills list minimum versions. None says to record the dependency. This is equally common in all arms.

A related slip only in the prompt arm: the prompt writes "Python (`flagsmith` 6.3.0+)" and the agent
runs `pip install flagsmith>=6.3.0` unquoted. The shell treats `>` as a redirect and creates a file
named `=6.3.0` holding pip's output. That file is in 10 prompt-arm diffs and in 0 skill-arm diffs. It
does not fail the grader, but the version constraint is silently dropped.

## Other things seen in the prompt arm (not counted as causes)

- **Literal "control" as the flag value.** Step 4 says `flagsmith feature create <flag> --value control`.
  90 of 106 prompt trials ran a command with `--value control`, so the flag's control value is the word
  "control", not the real button text "Join". 12 of 69 app-editing trials then compare against
  `'control'` in code, and 7 compare against a variation key such as `'join_free'` instead of rendering
  `flag.value` (0 in both skill arms). Both prompt-arm C6 failures (trial-46235843055-13,
  trial-46235843055-43) branch on `.variant == 'join_free'`. Skill line: "Branch on `flag.value` ... Do
  NOT branch on `.variant`", and the skills create the flag with `"initial_value":"<control>"`.
- **`max_buffer_items=1`.** 7 of 24 python app-editing trials copy this from step 8 into the app (0 in
  the skill arms). The repository notes say this setting can drop the exposure. One of the 7 passed, so
  this was not the deciding factor here.

## What was checked by reading, and what was only counted

Checked by reading:

- The last message of all 37 prompt-arm trials with no app code, and the list of files in each of those
  diffs. Full diff opened for trial-46235835576-15, and the file lists and install commands for
  46235858033-16, 46235835576-33, 46235843055-20.
- The Flagsmith-related added lines of all 65 failed prompt-arm trials that edited app source
  (script-filtered lines, read by eye): 37 in cause 2, 11 in cause 4, 10 in cause 5, 5 in cause 3,
  2 in cause 6.
- Full diffs for 9 trials: 46235864959-36, 46235843055-58, 46235835576-12 (cause 2);
  46235843055-34, 46235850570-15, 46235858033-52 (cause 5); 46235850570-33, 46235864959-60,
  46235858033-7 (cause 4). File lists for 46235858033-66, 46235850570-27, 46235858033-19 (cause 3).

Only counted by script (not read trial by trial):

- All skill v1 and skill v2 numbers.
- The per-feature counts (events enabled, `enableAnalytics`, `identity=`, wrong import, `environmentKey`,
  and so on). These are regular-expression matches on added lines in the diff. They can miss unusual
  spellings and code split across lines.
- The "0 of 106 opened the docs page" figure: a search of every executed tool call's input for
  `docs.flagsmith.com`. The agent did have a web fetch tool (one skill v2 trial used it 3 times).

## Open questions

- **The exact runtime error for most Node and React C1 failures.** The grader keeps only the last 400
  characters of output, which is usually a stack trace tail. For those trials the mistake is inferred
  from the code in the diff. No trial was replayed.
- **Whether `environmentKey` alone breaks the browser SDK.** It was not run. All 10 prompt trials and
  all 13 skill v1 trials that used it failed, but most had a second mistake too.
- **Why the model writes tool calls as text.** This is model or harness behaviour. The data cannot show
  whether a shorter prompt would reduce it; the rate is 57%, 51% and 47% of sessions across the arms.
- **Whether reading the docs page would have fixed the code.** No trial read it, so there is nothing to
  compare.
- **What a trial that stopped early would have written.** The 37 no-code trials say nothing about SDK
  code quality.
- The 12 trials with `runner_error: true` were not looked at.

## Proposed changes (four, all small)

1. **Put the SDK code in the prompt, not behind a link.** Add one short block per runtime to step 7
   with the import, the init with events on, the experiment read and the conversion call. For example,
   Python: `from flagsmith import Flagsmith`, `Flagsmith(environment_key=KEY, enable_events=True)`,
   `get_experiment_flag(flag, identifier=user_id)`, `track_event(event, identifier=user_id)`.
   Node: `import { Flagsmith } from '@flagsmith/nodejs'`,
   `new Flagsmith({ environmentKey: KEY, enableEvents: true })`. Browser:
   `flagsmith.init({ environmentID: KEY, enableEvents: true })`. Addresses causes 2, 4 and 5
   (58 prompt-arm failures). Evidence: 0 of 106 trials opened the linked page, and skill v2, which has
   these lines, has 0 "events off" and 0 "no exposure" failures.

2. **Name the option, and name the wrong ones.** Replace "initialise it with events enabled" with
   "set `enableEvents: true` (Python `enable_events=True`). This is not `enableAnalytics` /
   `enable_analytics`. Node and Python throw without it; the browser SDK silently sends no exposure."
   Add a three-line "common mistakes" list: plain reads (`getValue`, `get_environment_flags`,
   `useFlags`) record no exposure; the Python argument is `identifier`, not `identity`; render
   `flag.value`, do not compare against `.variant` or a variation key. Evidence: 28 of 69 trials wrote
   the analytics option instead, 13 of 24 python trials wrote `identity=`, 17 of 69 used no experiment
   method.

3. **Fix the two literal traps in the commands.** (a) In step 4 write
   `--value <control value>` with a note such as "use the text or value users see today, for example
   `Join`", instead of the literal word `control`; 90 of 106 trials created a flag whose control value
   is the string "control". (b) Write install commands in full and quoted, for example
   `pip install "flagsmith>=6.3.0"` and add it to `requirements.txt` / `package.json`; 10 trials ran
   the unquoted form and created a junk file, and 5 prompt trials (19 across all arms) shipped a Python
   app whose dependency file does not list the SDK.

4. **Move the code change earlier and add a finish check.** Do the app change right after the stack
   check (current step 2), before the CLI steps for metric and experiment, or at least say "the task is
   not done until the app source calls the experiment method and the conversion event". Then add one
   line to the end: "start the app once from a clean install and run its existing tests; if the
   experiment call throws, show the error; in the app, fall back to the control value on error but log
   it". Evidence: 37 prompt trials stopped during steps 3 to 6 with no app code; 37 more shipped code
   that crashes on start, on the first request or in the existing test; 7 of the 11 "never calls
   Flagsmith" trials hid the error in a bare `try/except`. This change will not stop the model from
   ending sessions early (the skills have the same problem), so expect it to help less than changes 1
   and 2.
