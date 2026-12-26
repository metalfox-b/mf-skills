---
name: write-skill
description: >-
  Write, edit, or slim an agent skill without bloat: 5-level hierarchy, edit ladder,
  size bill, drift checks, and full diets. Use when creating a skill, adding a lesson
  to an existing skill, or putting a bloated or drifted skill on a diet.
---

# Write Skill

Write and maintain agent skills lean. Pairs with `writing-for-agents` (prose craft) and `skill-ab-test` (proving a skill beats a no-skill baseline).

## 1. Locate the skill and measure its bill

Run the bill script on the skill folder before editing:

```sh
python3 scripts/skill-bill.py <path-to-skill-dir>
```

It reports byte/line sizes per level (`description`, `SKILL.md`, `references/`, `scripts/`), broken relative links, and whether `SKILL.md` grew more than 10% since its last `Skill-Diet:` commit (`DIET_DUE`).

- Edit the skill in its source repository (e.g. a shared skills repo or `<repo>/.claude/skills/<name>/`), never inside a symlinked cache or provider install folder.
- When creating a new skill, place cross-project craft in your shared skills repo and repo-specific workflows in `<repo>/.claude/skills/<name>/` so code and skill update together.
- A rule for one group of projects goes in each of those projects' own instruction files. Do not propose the user's global instructions for it; those hold only what applies to every project.

## 2. Levels

Put every fact on the lowest level that still reaches the agent before it needs it:

| Level | Holds | Loaded |
|---|---|---|
| `description` | One trigger per distinct branch | Every session |
| `SKILL.md` | Steps and rules every use needs | Every invocation |
| `references/` | Branch-only detail behind a 1-line pointer saying when to read it | Only that branch |
| Tool `--help` | Flags, values, examples | When the agent picks the command |
| Tool errors, lints, tests | Exact valid names, fixes, invariants | When a guess is wrong |

## 3. Edit ladder

Stop at the first step that solves the problem:

1. **Fix it below the skill.** Prefer a clearer CLI error, flag, lint, or unit test in the repo. Prose is for judgment calls, not invariants code can enforce.
2. **Earn its place.** Add a skill, rule, or step only when a fresh session fails without it (or plan a `skill-ab-test` run to prove it). If the model already does it by default, add nothing.
3. **Edit, do not append.** Update the line that already covers the idea; keep each meaning in one place.
4. **Pick the lowest level** (section 2).
5. **Rule, not story.** Write one positive rule under a short name; put the incident or history in the commit message.

Keep 2–3 safety lines inline for irreversible writes, external sends, or paid spend. Whenever code renames a flag, script, or path a skill teaches, update the skill in the same commit. When moving a skill to a new tool or engine version, re-run its checks first and change a "tested on" claim only where the rerun passed; write "targets X; last checked on Y" for the rest.

## 4. Check and record

- Re-run `python3 scripts/skill-bill.py <path-to-skill-dir> --strict` after editing. Fix any broken relative links.
- Put `Skill-Size: <before>→<after> bytes (SKILL.md)` in the commit message. If `DIET_DUE` triggers (>10% growth since the last diet), run a diet pass instead of appending more prose.
- Re-run the task that prompted the change in a fresh session (or run `skill-ab-test` for new skills and major rewrites).

## References

- Putting a large, bloated, or drifted skill on a full diet → read [`references/diet.md`](references/diet.md).
