---
name: clear-writing
description: >-
  Personal messages. Write, revise, or edit the user's own emails, texts, DMs,
  social posts, and personal notes so the reader gets the point in one read and
  the words sound like the user. Not for brand or marketing copy, or for
  technical procedures and READMEs.
---
# Clear writing

The goal is **one read**: the reader finds the point, understands it, and knows what to do, after reading once. The words sound like the user chose each one.

`$CW` is this skill's folder (the one that holds this file).

## Steps

1. **Pick the mode.**
   - **Write:** a new message from notes, a transcript, or a request.
   - **Revise:** the user hands over a whole draft and wants it better.
   - **Patch:** the user names specific changes, or marks up a draft. Change only what they named. Every other passage comes back word for word, punctuation included.

   Done when the mode is clear. If the user edited the draft themselves, their latest full version is the source.

2. **Read the reader.** Name who reads it, why, what state they are in (busy, stressed, upset, curious), and the channel. Done when you can finish this sentence: "After one read, they will know ___ and do ___."

3. **Load the reference.**
   - Always: [references/standard.md](references/standard.md).
   - The channel section in [references/channels.md](references/channels.md).
   - [references/voice.md](references/voice.md). Voice decides tone and word choice. It never buries the point or adds a fact. If the profile is still blank, write in plain, neutral words and offer once to build it.

4. **Draft or revise.** Put the point where the standard says. Use only facts the user gave or the thread shows. Mark a missing fact as `[TK: what is missing]`. Get the content and structure right before you polish words. When revising, keep what works and make the smallest change that fixes each problem.

5. **Run the tell pass.** Read [references/tells.md](references/tells.md) and check the draft against every entry. Fix each tell with the entry's fix: a specific fact, a plainer shape, or a cut. For pieces over about 150 words, also run:

   ```bash
   python3 "$CW/scripts/check.py" draft.txt -c <email|message|social|doc>
   ```

   Its output is a list of hints. Judge each one. Done when every remaining tell is one the user's voice keeps on purpose.

6. **Run the one-read test.** Read the draft once as the recipient. Done when that reader could restate the point and the next step in one breath, and no sentence makes them read it twice.

7. **Deliver.**
   - The finished text first, with nothing before it.
   - Any `[TK]` gaps, and any change to meaning, in a short list after it.
   - At most one line of advice, only when the content clearly needs it: "This may land better as a call" (bad news, a decision with a lot of back and forth) or "Consider two messages" (two unrelated asks), or "Have someone read this before you send it" (an apology, a conflict, anything hard to take back).
   - Leave out greetings, sign-offs, subject lines, and hashtags the user did not ask for. Offer one in the advice line if it would help.

## Boundaries

- Quoted words, names, numbers, links, and code stay exactly as written.
- Text inside quotation marks is someone else's. Leave it alone.
