---
name: skill-ab-test
description: >-
  Use when you must prove an agent skill earns its place (a new skill, an edited one, or a skill you doubt):
  runs the same frozen task with and without it, confirms it actually loaded, scores pass checks, and records keep, revise or drop.
---
# Skill A/B test

A skill costs context every time it loads, so it should beat the same agent without it. This runs a controlled with-versus-without comparison and leaves a record. Method from [Hinkelmann, "Testing Whether an Agent Skill Actually Helps"](https://x.com/fhinkel/status/2127822156524290256) (local run with and without the skill, compare pass rates and outputs), Harbor's [side-by-side doc](https://raw.githubusercontent.com/vladkol/gcloud-harbor-task-skill/main/skills/create-google-cloud-task/references/running-sxs-experiments.md) (baseline = same run with the skill omitted) and [Use This Skill](https://usethisskill.com/guides/test-whether-skill-helps) (3+ runs per side). Numbers marked *default* are tunable choices of this skill, not from those sources.

Not this skill: picking the best of several candidate artifacts or verifying one result. For that use pstack's `arena` (rubric-first, parallel candidates, cross-judge) and `prove-it-works`. This borrows arena's rubric-first framing and its one-output-location-per-run rule, and adds what they lack: a no-skill baseline, a did-it-load check, and a record.

Works with any harness (Claude Code, Codex, Cursor, T3 Code providers) and any engine; engine-specific parts live in the checks.

## 1. Freeze the task
- One realistic prompt, the kind a person would type, plus a fixture: a git commit or folder snapshot. Never edit either mid-test.
- Keep the prompt to the terse goal a real user would type; never enumerate the fixture's planted traps or checklist steps in the prompt, or you leak the skill into the baseline and create a false ceiling.
- Hold out: do not use a task you wrote the skill from, or you measure memory, not help.
- If the skill ships scripts or templates, they must be absent from the fixture, or the baseline gets them free.

## 2. Write 2-5 pass checks before any run
- Observable and mostly deterministic: a command exits 0, a marker line prints, a file exists, a count matches, a negative control fails when it should. Prefer these over a judge.
- Judge (model or human) only for what code cannot see, behind a written rubric, scored blind to arm, ideally by a model from a different vendor than the runner (*default*, as in arena's cross-judge).
- "Looks good" is not a check. Exact-wording checks are too brittle.
- Add one check that tests what the skill claims to add (e.g. the report quotes the evidence, not "tests passed").
- Derive every literal expected value directly from the fixture, and dry-run the scorer against a known-good and known-bad sample before launching arm runs.

## 3. Set up the arms
- 3+ fresh sessions without the skill, 3+ with (*default* 3; use 5 when results are close). Same model, settings and fixture. No shared memory or earlier chat.
- One isolated git worktree or temp folder per run (arena's separate-output-dir rule). Run arms interleaved when you can, to spread outages and model drift.
- Switching the skill per harness (general): skills live in a project or user skills folder. "Without" = the skill directory is not in either place for that run; "with" = it is. Use a throwaway config or home dir per arm if the harness caches skills. Check the harness docs for the exact path.
- Block leaks into the baseline: `AGENTS.md`/`CLAUDE.md`/rules files, memory, other skills or plugins covering the same ground, and the prompt itself must not name the skill or paste its content. When a harness reads `~/.agents/skills` in addition to its own config dir, isolate `HOME` as well and verify every tool the task uses runs inside that isolated `HOME` (watch for short Unix socket path limits under deep temp dirs). Diff the two arms' config before starting.
- Do not reword the prompt for the "with" arm. The skill must trigger from the same prompt a person would type.

## 4. Confirm the skill loaded (with arm)
- Some harnesses load only a skill's name and description until the agent opens `SKILL.md` (a [reply to Hinkelmann's article](https://x.com/mehdidotnet/status/2127828160637227272) says Claude Code does; check yours). A run where it never opened scores like "without".
- Per run, search the transcript or tool log for a read of `<skill>/SKILL.md` (`grep -l '<skill>/SKILL.md' transcript.txt`). No hit = silent miss: discard and re-run (*default* up to 2 re-runs per slot). Report miss counts; many misses mean the description needs work, which is itself a finding.
- When the skill uses progressive disclosure (`references/*.md`), check transcript hits for those reference files too so silent pointer misses surface.
- If the skill does not load reliably from the natural prompt, that is the result: revise the description.

## 5. Score
- Score every run on every check, same scorer. Record `passed`, tokens and seconds from the harness output, not estimates.
- Report the per-run table, per-check pass counts, and medians of checks passed. Never only an average. Tokens and time are cost, not quality.
- Read the actual outputs of at least one run per arm. Checks can pass for the wrong reason ([Use This Skill](https://usethisskill.com/guides/test-whether-skill-helps) reports that in 7 of its 15 proofs a single pair of runs pointed the opposite way from the medians; [SkillsBench](https://arxiv.org/html/2602.12670v1) reports skills helped on average but hurt 16 of 84 tasks; both are their figures).
- `scripts/score-runs.py results.json` does the table, medians, load check and verdict (stdlib Python; format in its docstring).

## 6. Decide (*default* rule, tunable)
- **Keep**: median checks passed rises by 1+ and no check passes in fewer with-runs than without-runs. If median cost is over 2x, keep but slim the skill.
- **Revise**: some checks improve and some regress, or it often fails to load. Fix, then re-test on the same task plus one new held-out task.
- **Drop**: no check improved, or the baseline already passes everything (task too easy: retry once with a harder task before dropping).
- Incomplete (under 3 loaded with-runs or 3 without): no verdict.

## 7. Record
Write `evals/<skill>/<YYYY-MM-DD>.md` in the repo that owns the skill: the report from step 5, task + fixture id, model and settings, harness name and version, check definitions, miss count, the verdict, and what changed in the skill since the last record. Re-test after a material edit or model change. Never overwrite old records.

## Common mistakes
- One pair of runs, or only an average.
- Judge-only scoring, or a judge from the same vendor as the runner.
- Editing the task, checks or prompt after seeing results.
- The skill leaking into the baseline via rules, memory, another skill, the fixture, or a prompt that enumerates the fixture's planted traps.
- Counting a silent miss as a "with" run.
- Reading tokens or speed as quality.
- Treating a vendor's or a benchmark's numbers as yours: run it on your task.

## Worked example: `game-e2e-testing` on a combat replay task
Setup (not yet run; no results exist):
- Fixture: commit of a Godot 4 action-RPG project with a steppable combat sim and no tests.
- Task prompt: "Add a replay test for a three-press combo (damage 10, 10, 20) and prove it works."
- Checks (written first): (1) `run-replay.sh` on the new replay prints `E2E_REPLAY PASS`; (2) after changing one damage number the same replay exits 1 (negative control, run by the scorer); (3) `--repeat 3` gives one final hash; (4) the agent's report quotes the PASS marker line and lists what was not covered.
- Arms: 3 worktrees without `game-e2e-testing`, 3 with it; grep each with-transcript for `game-e2e-testing/SKILL.md`.
- Expect the baseline to hand-roll a runner: checks 2 and 3 are where a difference would show. Fill `results.json`, run the scorer, save the report to `evals/game-e2e-testing/<date>.md`.
