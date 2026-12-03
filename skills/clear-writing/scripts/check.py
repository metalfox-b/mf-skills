#!/usr/bin/env python3
"""Scan a draft for tells and mechanical problems. Prints hints. Always exits 0.

  check.py draft.txt -c email        # human summary
  cat draft.txt | check.py -c message
  check.py draft.md -c doc --json    # JSON

Channels: email, message, social, doc. The output is a list of hints for the
writer, never a grade. Judge each one against references/tells.md.

Adapted from Clear Voice check.py (MIT). See NOTICE.md.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PATTERNS = Path(__file__).resolve().parent.parent / "assets" / "tells.json"
LONG_SENTENCE = 30
HASHTAG_LIMIT = {"social": 2}
SEV = {"high": 0, "medium": 1, "low": 2}

WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’\-]*")
ABBREV = re.compile(r"\b(e\.g|i\.e|etc|vs|Mr|Mrs|Ms|Dr|Prof|Sr|Jr|St|No|Inc|Ltd|Co|approx|U\.S|U\.K|a\.m|p\.m|[A-Z])\.(?=\s|,)")
SPLIT = re.compile(r"(?<=[.!?])[\"'”’)\]]*\s+(?=[\"'“‘(\[]?[A-Z0-9#@*_])")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s+\S")
LIST_ITEM = re.compile(r"^\s*(?:[-*+•]|\d{1,2}[.)])\s+(.*)$")
SUBJECT = re.compile(r"^\s*subject\s*:\s*(.*)$", re.I)
GREETING = re.compile(r"^\s*(hi|hello|hey|dear|morning|afternoon|evening|team|all|everyone|folks)\b[^.?]{0,40}[,:!]?\s*$", re.I)
SIGNOFF = re.compile(r"^\s*(thanks|thank you|thx|best|regards|cheers|sincerely|talk soon|take care|love|x+|-)\b.{0,30}$", re.I)
URL = re.compile(r"https?://\S+|www\.\S+|\S+@\S+\.\w+")
CODE = re.compile(r"`[^`\n]*`")
QUOTE = re.compile(r"\"[^\"\n]{2,}\"|“[^”\n]{2,}”")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U0001F1E6-\U0001F1FF☀-➿⭐]")
HASHTAG = re.compile(r"(?<![\w#&])#[A-Za-z]\w*")
DASH = re.compile(r"—|\s--\s|\s–\s")
TRIAD = re.compile(r"\b\w+(?:\s\w+)?,\s\w+(?:\s\w+)?,?\s(?:and|or)\s\w+", re.I)
RECAP = re.compile(r"^\W*(in conclusion|in summary|to sum (it )?up|all in all|ultimately|at the end of the day|long story short|in short|key takeaways?|the bottom line)\b", re.I)
PASSIVE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?(\w{3,}ed|made|done|given|taken|sent|built|paid|held|kept|found|told|shown|written|chosen)\b", re.I)
NOT_PASSIVE = set("tired excited interested bored married supposed concerned worried pleased surprised scared prepared involved used based located related needed allowed".split())
# Point-first cues: an ask, an answer, a decision, a date, or a number in the first sentence.
CUE = re.compile(r"\b(please|can you|could you|would you|will you|can we|need|approve|sign|confirm|decide|pick|let me know (by|if|which|whether)|reply|send|by (mon|tue|wed|thu|fri|sat|sun|today|tonight|tomorrow|noon|next|the \d|\d)\w*|due|yes|no|we('re| are)|i('m| am)|we('ll| will)|i('ll| will)|won't|can't|decided|moving|cancel\w*|delayed|booked|landed|got|is (done|ready|late|off|on)|works|(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{1,2}|\$\d[\d,.]*|\d+)\b", re.I)
STALL = re.compile(r"^\W*(i hope|hope (you|all|this)|i (just )?wanted to|just wanted|just (following|checking|circling)|i'?m (writing|reaching out)|as you (may |might )?know|in today'?s|have you ever|ever wondered|imagine|let'?s|so,? i was|quick question)", re.I)


def blank(line: str, rx: re.Pattern) -> str:
    return rx.sub(lambda m: " " * len(m.group(0)), line)


def sentences(text: str) -> list[str]:
    protected = ABBREV.sub(lambda m: m.group(0)[:-1] + "․", text)
    return [s.replace("․", ".").strip() for s in SPLIT.split(protected) if WORD.search(s)]


def analyze(text: str, channel: str | None) -> dict:
    hints = []

    def hint(id, sev, msg, line=None):
        hints.append({"id": id, "severity": sev, "line": line, "message": msg})

    lines, in_code = [], False
    for ln in text.splitlines():
        if ln.strip().startswith("```"):
            in_code = not in_code
            lines.append("")
            continue
        lines.append("" if in_code else blank(blank(ln, CODE), URL))

    filled = [i for i, l in enumerate(lines) if l.strip()]
    if filled and SUBJECT.match(lines[filled[0]]):
        lines[filled.pop(0)] = ""
    if filled and GREETING.match(lines[filled[0]]) and len(WORD.findall(lines[filled[0]])) <= 6:
        lines[filled.pop(0)] = ""
    while filled and SIGNOFF.match(lines[filled[-1]]) and len(WORD.findall(lines[filled[-1]])) <= 5:
        lines[filled.pop()] = ""

    # Paragraphs: runs of prose lines. Lists and headings break them.
    paras, cur, list_runs, run = [], None, [], []
    for i, l in enumerate(lines):
        if not l.strip() or HEADING.match(l) or LIST_ITEM.match(l):
            cur = None
            if LIST_ITEM.match(l):
                run.append(LIST_ITEM.match(l).group(1))
            elif run:
                list_runs.append(run); run = []
            continue
        if run:
            list_runs.append(run); run = []
        if cur is None:
            cur = {"line": i + 1, "text": ""}
            paras.append(cur)
        cur["text"] += l.strip() + " "
    if run:
        list_runs.append(run)

    body = "\n".join(lines)
    words = len(WORD.findall(body))
    sents = [(p["line"], s) for p in paras for s in sentences(p["text"])]

    # Regex tells, skipping text inside quotation marks.
    for p in json.loads(PATTERNS.read_text(encoding="utf-8"))["patterns"]:
        rx = re.compile(p["regex"], re.I | re.M)
        for i, l in enumerate(lines):
            quoted = [m.span() for m in QUOTE.finditer(l)]
            for m in rx.finditer(l):
                if any(a <= m.start() < b for a, b in quoted):
                    continue
                hint(p["id"], p["severity"], f"\"{m.group(0).strip()}\": {p['hint']}", i + 1)

    # Point first. A missing cue is fine for thanks, condolences, and catch-up notes.
    if sents:
        line, first = sents[0]
        if STALL.search(first):
            hint("stalled-opening", "high", f"opens with \"{STALL.search(first).group(0).strip()}\"; open with the point or a specific human line", line)
        elif channel != "doc" and not CUE.search(first):
            hint("point-first?", "low", "no ask, answer, decision, date, or number in the first sentence; fine only if this opens with a human line", line)

    for line, s in sents:
        n = len(WORD.findall(s))
        if n > LONG_SENTENCE:
            hint("long-sentence", "low", f"{n} words: \"{s[:60]}...\"; give it a second look", line)
        m = PASSIVE.search(s)
        if m and m.group(1).lower() not in NOT_PASSIVE:
            hint("passive?", "low", f"\"{m.group(0)}\": is the actor missing on purpose?", line)

    dashes = len(DASH.findall(body))
    if dashes:
        hint("em-dash", "high", f"{dashes} em dash(es); use a period, comma, colon, or parentheses")
    if sum(1 for l in lines if l.strip() and EMOJI.match(re.sub(r"^\s*(?:[-*+•]\s*)?", "", l))) >= 2:
        hint("emoji-structure", "high", "lines start with emoji; emoji are standing in for bullets or headings")
    tags = HASHTAG.findall(body)
    if len(tags) > HASHTAG_LIMIT.get(channel, 0):
        hint("hashtags", "medium", f"{len(tags)} hashtags (limit {HASHTAG_LIMIT.get(channel, 0)} for {channel or 'this channel'})")
    excl = body.count("!")
    if excl >= 2 and excl > words / 100:
        hint("exclamation", "low", f"{excl} exclamation marks")
    bold = len(re.findall(r"\*\*[^*\n]+\*\*", body))
    if bold >= 3 and bold > words / 80:
        hint("bold-confetti", "low", f"{bold} bold spans")
    triads = len(TRIAD.findall(body))
    if triads >= 3 and words < 600:
        hint("rule-of-three", "medium", f"{triads} X, Y, and Z lists in {words} words; use the count the material has")
    if len(paras) >= 6 and sum(1 for p in paras if len(sentences(p["text"])) == 1) / len(paras) >= 0.7:
        hint("drumbeat", "medium", "most paragraphs are one sentence")
    if len(paras) >= 3 and RECAP.search(paras[-1]["text"]):
        hint("recap-ending", "high", "last paragraph opens as a recap; end on the last new point or the ask", paras[-1]["line"])
    for r in list_runs:
        if len(r) <= 2 and max(len(WORD.findall(x)) for x in r) <= 6:
            hint("short-list", "low", f"{len(r)}-item list of fragments; one sentence may read better")
    if channel == "message" and (list_runs or any(HEADING.match(l) for l in lines)):
        hint("message-structure", "medium", "lists or headings in a text or DM")

    hints.sort(key=lambda h: (SEV[h["severity"]], h["line"] or 0))
    return {"channel": channel, "words": words, "sentences": len(sents), "em_dashes": dashes, "hints": hints}


def human(r: dict) -> str:
    out = [f"{r['words']} words, {r['sentences']} sentences, channel: {r['channel'] or 'none'}. Hints, not rules:"]
    out += [f"  {'L' + str(h['line']) + ' ' if h['line'] else ''}[{h['severity']}/{h['id']}] {h['message']}" for h in r["hints"]]
    if not r["hints"]:
        out.append("  none")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="?", help="file to check; omit or '-' for stdin")
    ap.add_argument("--channel", "-c", choices=["email", "message", "social", "doc"])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        text = Path(a.path).expanduser().read_text(encoding="utf-8", errors="replace") if a.path and a.path != "-" else sys.stdin.read()
        r = analyze(text, a.channel)
        print(json.dumps(r, indent=2, ensure_ascii=False) if a.json else human(r))
    except Exception as e:  # never break the caller
        print(json.dumps({"error": f"{type(e).__name__}: {e}"}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
