#!/usr/bin/env python3
"""Self-check for check.py. Run: python3 scripts/test_check.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import analyze  # noqa: E402

SLOPPY = """Hi Sam,

I hope this email finds you well! I wanted to reach out because it's not just a move — it's a journey. We need to leverage our robust, seamless, and holistic plan.

Feel free to reach out with any questions!

Best,
Alex"""

CLEAN = """Can you send the signed lease by Thursday? The landlord needs it before he books the movers.

The deposit is $1,200, the same as last year."""


def ids(text, channel="email"):
    return {h["id"] for h in analyze(text, channel)["hints"]}


bad = ids(SLOPPY)
assert {"stalled-opening", "em-dash", "not-x-its-y", "leverage-verb", "cta-fluff"} <= bad, bad
good = ids(CLEAN)
assert not any(h in good for h in ("stalled-opening", "em-dash", "point-first?")), good
assert "\"leverage\"" not in str(analyze('He said "leverage it" twice.', "message")["hints"])
assert "message-structure" in ids("Yes, 7 works.\n\n- bring wine\n- bring chairs\n- bring snacks", "message")
print("check.py self-check passed")
