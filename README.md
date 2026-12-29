# Metal Fox Skills

[Make It a 10](skills/make-it-a-10/SKILL.md) reviews a draft, design, plan, video, or code change in two passes. It scores the work against specific criteria and prioritizes fixes within your budget.

[Break the Internet](skills/break-the-internet/SKILL.md) plans a trailer, teaser, reveal, or release. It diverges without limits, strikes clichés, scores for spread and for selling the project, then shrinks the winners to versions that can be made.

[Skill A/B Test](skills/skill-ab-test/SKILL.md) proves whether an agent skill earns its place. It runs the same frozen task with and without the skill, confirms the skill loaded, scores pass checks, and records keep, revise, or drop. Needs Python 3 for `scripts/score-runs.py`.

[Clear Writing](skills/clear-writing/SKILL.md) writes and edits your personal emails, texts, DMs, and posts so the reader gets the point in one read, in your own voice. Fill in `references/voice.md` with your voice profile. The optional tell checker needs Python 3.11 or later.

[Write Skill](skills/write-skill/SKILL.md) writes, edits, and diets agent skills without bloat using a 5-level hierarchy, an edit ladder, and a context-bill/drift checker (`scripts/skill-bill.py`, needs Python 3).

## Installation

Clone the repository:

```sh
git clone https://github.com/metalfox-b/mf-skills.git
cd mf-skills
```

### Codex

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD/skills/make-it-a-10" ~/.agents/skills/
ln -s "$PWD/skills/break-the-internet" ~/.agents/skills/
ln -s "$PWD/skills/skill-ab-test" ~/.agents/skills/
ln -s "$PWD/skills/clear-writing" ~/.agents/skills/
ln -s "$PWD/skills/write-skill" ~/.agents/skills/
```

In a new Codex chat, use `$make-it-a-10` with the work you want reviewed. Use `$break-the-internet` when planning a trailer, teaser, or reveal.

### Claude Code

Install it as a plugin:

```
/plugin install mf-skills --marketplace metalfox-b/mf-skills
```

To give every session in a project the plugin, add this to the project's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "mf-skills": { "source": { "source": "github", "repo": "metalfox-b/mf-skills" } }
  },
  "enabledPlugins": { "mf-skills@mf-skills": true }
}
```

Or link the folder by hand:

```sh
mkdir -p ~/.claude/skills
ln -s "$PWD/skills/make-it-a-10" ~/.claude/skills/
ln -s "$PWD/skills/break-the-internet" ~/.claude/skills/
ln -s "$PWD/skills/skill-ab-test" ~/.claude/skills/
ln -s "$PWD/skills/clear-writing" ~/.claude/skills/
ln -s "$PWD/skills/write-skill" ~/.claude/skills/
```

In a new Claude Code session, try `/make-it-a-10 Review README.md for a first-time contributor. I have 30 minutes to improve it.` For a reveal, try `/break-the-internet Plan a short-form trailer. The hook is the one thing that is different. I have one weekend and the footage I already have.`

Keep the clone in place. Run `git pull` inside it to update the linked skills.

## License

Free to use, change, and share under the [MIT License](LICENSE). Keep the license notice, which credits [@metalfox](https://x.com/metalfox) on X. Clear Writing's checker also carries the Clear Voice notice in [`skills/clear-writing/NOTICE.md`](skills/clear-writing/NOTICE.md).
