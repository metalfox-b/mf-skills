# Full Diet

Rewrite a bloated or drifted skill onto the 5 levels, then prove agents do at least as well with it.

## 1. Report first

Run `python3 scripts/skill-bill.py <skill-dir> --strict`. Show the user:
- Size per level (`description`, `SKILL.md`, `references/`, `scripts/`) and growth since the last `Skill-Diet:`.
- Broken links, dead commands/flags, or stale paths.
- Proposed moves: what moves to `references/`, what belongs in tool `--help`/errors/tests, and what gets deleted.

Wait for go/no-go before making cuts.

## 2. Check consumers

Grep for every caller that depends on the skill: router skills, `AGENTS.md`/`CLAUDE.md` pointers, tests, and sibling skills that link into it. Preserve any filenames or section anchors they reference.

## 3. Tool-teaching skills

- Verify every command, flag, and path against the real tool (`--help` or source).
- Replace skill prose with tool `--help` only when the tool documents every subcommand, rejects unknown flags with valid options, and prints actionable errors. When you own the tool, improve its errors first.
- Keep a short cheat sheet of the most common calls (one full call each) plus one example per call shape agents routinely get wrong. Name other subcommands once.

## 4. Freeze tasks before cutting

Before cutting a skill that carries real behavioral risk, write 3–8 realistic tasks covering each main branch and each safety rule (using `skill-ab-test`'s frozen task + deterministic pass-check format). Commit or save the task list before editing `SKILL.md`.

## 5. Cut and rewrite

- Delete what the model already does by default, human-only exposition (history/motivation belongs in git commits or README), and filler words.
- Collapse lists of similar cases into the underlying rule; phrase prohibitions as the positive target behavior.
- Move branch-only checklists and tables into `references/<topic>.md`, leaving one `case → read references/<topic>.md` pointer in `SKILL.md`.

## 6. Verify and commit

- Run `skill-ab-test` comparing before, after, and no-skill (3+ runs per arm when results matter). Ship the diet only when no passing before-task regresses and no safety check breaks. If you skip the A/B run, state `eval: not run` and ship only drift/tool fixes, not behavioral cuts.
- Re-run `python3 scripts/skill-bill.py <skill-dir> --strict`.
- Commit with `Skill-Diet: <name>` and `Skill-Size: <before>→<after> bytes (SKILL.md)` in the commit message.
