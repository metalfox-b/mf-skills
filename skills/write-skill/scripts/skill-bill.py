#!/usr/bin/env python3
"""Measure an agent skill's context bill per level, check relative links, and flag >10% growth since last Skill-Diet.

Usage:
  python3 scripts/skill-bill.py <skill-dir-or-SKILL.md> [--strict] [--max-bytes N]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path


LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def parse_description(text: str) -> str:
    if not text.startswith("---"):
        return ""
    parts = text.split("---", 2)
    if len(parts) < 3:
        return ""
    fm = parts[1]
    lines = fm.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("description:"):
            rest = line[len("description:") :].strip()
            if rest and rest not in (">", ">-", "|", "|-"):
                return rest.strip("\"'")
            collected = []
            for nxt in lines[i + 1 :]:
                if nxt.startswith((" ", "\t")):
                    collected.append(nxt.strip())
                elif nxt.strip() == "":
                    collected.append("")
                else:
                    break
            return " ".join(x for x in collected if x).strip()
    return ""


def dir_stats(root: Path) -> tuple[int, int]:
    if not root.is_dir():
        return 0, 0
    files = [p for p in root.rglob("*") if p.is_file() and not p.name.startswith(".")]
    return len(files), sum(p.stat().st_size for p in files)


def check_links(skill_md: Path, text: str) -> list[str]:
    broken: list[str] = []
    # Strip fenced code blocks before scanning links.
    cleaned = re.sub(r"```.*?```", "", text, flags=re.S)
    for match in LINK_RE.finditer(cleaned):
        raw = match.group(1).strip().strip("<>")
        if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "file://", "conversation://")):
            continue
        target = raw.split("#", 1)[0]
        if not target:
            continue
        resolved = (skill_md.parent / target).resolve()
        if not resolved.exists():
            broken.append(raw)
    return broken


def git_diet_baseline(skill_md: Path) -> tuple[str | None, int | None, str]:
    try:
        top = subprocess.check_output(
            ["git", "-C", str(skill_md.parent), "rev-parse", "--show-toplevel"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None, None, "no-git"

    rel = str(skill_md.resolve().relative_to(Path(top).resolve()))
    # Prefer the most recent commit mentioning Skill-Diet: on this file; fall back to the first commit.
    def find_commit(args: list[str]) -> str | None:
        try:
            out = subprocess.check_output(
                ["git", "-C", top, "log", *args, "--format=%H", "--", rel],
                stderr=subprocess.DEVNULL,
                text=True,
            ).strip()
            return out.splitlines()[0] if out else None
        except subprocess.CalledProcessError:
            return None

    sha = find_commit(["-n", "1", "--grep=Skill-Diet:"])
    kind = "last-diet"
    if not sha:
        try:
            out = subprocess.check_output(
                ["git", "-C", top, "log", "--reverse", "--format=%H", "--", rel],
                stderr=subprocess.DEVNULL,
                text=True,
            ).strip()
            sha = out.splitlines()[0] if out else None
            kind = "initial"
        except subprocess.CalledProcessError:
            sha = None
    if not sha:
        return None, None, "untracked"

    try:
        blob = subprocess.check_output(
            ["git", "-C", top, "show", f"{sha}:{rel}"],
            stderr=subprocess.DEVNULL,
        )
        return sha[:8], len(blob), kind
    except subprocess.CalledProcessError:
        return None, None, "unreadable"


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure a skill's context bill and drift.")
    parser.add_argument("target", help="Skill directory or path to SKILL.md")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on broken links or budget overflow")
    parser.add_argument("--max-bytes", type=int, default=0, help="Optional SKILL.md byte ceiling")
    args = parser.parse_args()

    p = Path(args.target).expanduser().resolve()
    skill_md = p if p.is_file() else p / "SKILL.md"
    if not skill_md.is_file():
        print(f"error: SKILL.md not found at {skill_md}", file=sys.stderr)
        return 2

    skill_dir = skill_md.parent
    raw = skill_md.read_bytes()
    text = raw.decode("utf-8", errors="replace")
    desc = parse_description(text)
    desc_bytes = len(desc.encode("utf-8"))
    md_bytes = len(raw)
    md_lines = text.count("\n") + (0 if text.endswith("\n") or not text else 1)

    ref_files, ref_bytes = dir_stats(skill_dir / "references")
    scr_files, scr_bytes = dir_stats(skill_dir / "scripts")
    total_bytes = md_bytes + ref_bytes + scr_bytes

    print(f"SKILL: {skill_dir.name} ({skill_dir})")
    print(f"  description : {desc_bytes:6d} bytes (always loaded)")
    print(f"  SKILL.md    : {md_bytes:6d} bytes ({md_lines} lines)")
    print(f"  references/ : {ref_bytes:6d} bytes ({ref_files} files)")
    print(f"  scripts/    : {scr_bytes:6d} bytes ({scr_files} files)")
    print(f"  total       : {total_bytes:6d} bytes")

    sha, base_bytes, kind = git_diet_baseline(skill_md)
    diet_due = False
    if sha and base_bytes and base_bytes > 0:
        pct = (md_bytes - base_bytes) / base_bytes * 100.0
        status = "DIET_DUE (>10% growth)" if pct > 10.0 else "OK"
        diet_due = pct > 10.0
        print(f"  growth      : {pct:+.1f}% vs {kind} {sha} ({base_bytes} bytes) [{status}]")
    else:
        print(f"  growth      : n/a ({kind})")

    broken = check_links(skill_md, text)
    if broken:
        print("  BROKEN_LINKS:")
        for link in broken:
            print(f"    - {link}")
    else:
        print("  links       : OK")

    over_budget = args.max_bytes > 0 and md_bytes > args.max_bytes
    if over_budget:
        print(f"  BUDGET_EXCEEDED: {md_bytes} > {args.max_bytes} bytes")

    if args.strict and (broken or over_budget):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
