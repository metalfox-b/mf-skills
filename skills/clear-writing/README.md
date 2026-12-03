# Clear Writing

An agent skill that writes and edits your personal messages so readers understand them in one read.

## What it is

This skill tells an AI agent how to write, revise, or patch personal emails, texts, DMs, social posts, and notes.

The rules come from the ISO 24495-1 plain-language principles. They also add sentence craft and a "point first" rule.

The skill removes tells. A tell is a pattern that shows that nobody chose the words. Examples are stock sentence shapes, empty openers, em dashes, and inflated words.

A voice profile in `references/voice.md` keeps the result in your own voice. It starts blank; fill it in yourself or ask the agent to build it from 10 to 20 messages you wrote.

## Requirements

- An agent that reads skills, such as Codex or Claude Code.
- Python 3.11 or later, for the optional checker. It uses the standard library only.

## Use

Ask the agent to write or fix a personal message. The skill starts by itself. Example: "Text Sam that I can't make Saturday and offer Sunday."

To scan a draft for tells, run the checker:

```bash
python3 scripts/check.py draft.txt -c email
```

The channels are `email`, `message`, `social`, and `doc`. The output is a list of hints, not a grade.

To test the checker, run:

```bash
python3 scripts/test_check.py
```

## Configuration

Edit `references/voice.md` to change the voice profile. Edit `assets/tells.json` to add or remove checker patterns.

## Credits

- ISO 24495-1:2023, Plain language, Part 1, and the International Plain Language Federation. The principles are restated in new words.
- IPLF and IIID, document design pattern library, draft 0.6 (2025).
- Verlyn Klinkenborg, *Several Short Sentences About Writing* (2012). The ideas are paraphrased.
- US Federal Plain Language Guidelines and US Army AR 25-50. Both are in the public domain.
- Clear Voice plugin (MIT). The checker and its patterns are adapted from it. See `NOTICE.md`.
