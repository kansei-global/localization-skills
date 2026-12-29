#!/usr/bin/env python3
"""
handbook_check.py - check a site handbook folder for the problems that make it useless or unsafe.

Usage:
    python3 handbook_check.py HANDBOOK_DIR [--max-age-days 90] [--max-lines 200]
                              [--start-max-lines 120] [--today YYYY-MM-DD] [--strict]

What it checks:
    ERROR    a required file is missing (00 to 07 and at least one session-log-*.md)
    ERROR    a line looks like a secret value (key, token, password, private key,
             address with credentials, long random string). The value is never printed.
             Full-length commit ids are long random strings too: write the short id.
    ERROR    a handbook file is named in backticks but does not exist in the folder
    WARNING  a file has no "Last reviewed: YYYY-MM-DD" line, or the date is older than --max-age-days
    WARNING  a file is longer than --max-lines (the start file: --start-max-lines)
    WARNING  a decision or rule in the 01 file has no date
    WARNING  the start file does not name every numbered file
    INFO     placeholders in [square brackets] that are still unfilled

Exit code: 0 no errors, 1 errors found (with --strict, warnings also count), 2 usage error.

Standard library only. Reads files in the folder you name. Writes nothing and sends nothing.
"""
import argparse
import datetime as dt
import os
import re
import sys

REQUIRED_PREFIXES = ["00", "01", "02", "03", "04", "05", "06", "07"]
DATE_RE = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")
REVIEWED_RE = re.compile(r"last reviewed\s*:?\s*\**\s*(20\d{2}-\d{2}-\d{2})", re.I)
PLACEHOLDER_RE = re.compile(r"\[[^\[\]\n]{2,80}\](?!\()")
FILE_REF_RE = re.compile(r"`((?:\d{2}-|session-log-)[A-Za-z0-9._-]+\.md)`")

# (label, pattern). Order matters: the first match names the finding.
SECRET_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("address with credentials", re.compile(r"[a-z][a-z0-9+.-]*://[^\s/:@]+:[^\s/@]+@", re.I)),
    ("known token prefix", re.compile(r"\b(?:sk|pk|rk)[-_](?:live|test|proj)?[-_]?[A-Za-z0-9]{16,}\b|\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b|\bAKIA[0-9A-Z]{16}\b|\bxox[abprs]-[A-Za-z0-9-]{10,}\b|\bAIza[0-9A-Za-z_-]{30,}\b|\bglpat-[A-Za-z0-9_-]{16,}\b")),
    ("bearer token", re.compile(r"\bbearer\s+[A-Za-z0-9._~+/-]{20,}=*", re.I)),
    ("JSON web token", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b")),
    ("password or key assignment", re.compile(r"\b(?:password|passwd|pwd|secret|token|api[_-]?key|access[_-]?key|client[_-]?secret)\b\s*[:=]\s*[\"']?(?!\[)(?=[^\s\"'`|]*\d)[^\s\"'`|]{8,}", re.I)),
    ("address with a long token", re.compile(r"https?://[^\s)>`\"']*[/=?][A-Za-z0-9_-]{28,}")),
    ("long random string", re.compile(r"(?<![A-Za-z0-9/_.-])(?=[A-Za-z0-9+/_-]*\d)(?=[A-Za-z0-9+/_-]*[A-Za-z])[A-Za-z0-9+/_-]{36,}={0,2}(?![A-Za-z0-9/_.-])")),
]


def find_files(folder):
    return sorted(f for f in os.listdir(folder) if f.lower().endswith(".md"))


def scan_secrets(lines):
    found = []
    in_code = False
    for n, line in enumerate(lines, 1):
        if line.strip().startswith("```"):
            in_code = not in_code
        for label, pat in SECRET_PATTERNS:
            if pat.search(line):
                found.append((n, label))
                break
    return found


def main():
    ap = argparse.ArgumentParser(description="Check a site handbook folder.", add_help=True)
    ap.add_argument("folder")
    ap.add_argument("--max-age-days", type=int, default=90)
    ap.add_argument("--max-lines", type=int, default=200)
    ap.add_argument("--start-max-lines", type=int, default=120)
    ap.add_argument("--today", help="Date to measure age against, YYYY-MM-DD. Default: today.")
    ap.add_argument("--strict", action="store_true", help="Warnings also give exit code 1.")
    args = ap.parse_args()

    if not os.path.isdir(args.folder):
        print(f"Not a folder: {args.folder}", file=sys.stderr)
        return 2
    try:
        today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    except ValueError:
        print("--today must be YYYY-MM-DD", file=sys.stderr)
        return 2

    errors, warnings, infos = [], [], []
    files = find_files(args.folder)
    numbered = {}
    for prefix in REQUIRED_PREFIXES:
        match = [f for f in files if f.startswith(prefix + "-")]
        if not match:
            errors.append(f"missing file: no file starts with '{prefix}-'")
        else:
            numbered[prefix] = match[0]
    logs = [f for f in files if f.startswith("session-log-")]
    if not logs:
        errors.append("missing file: no session-log-*.md")

    texts = {}
    for f in files:
        with open(os.path.join(args.folder, f), encoding="utf-8", errors="replace") as fh:
            texts[f] = fh.read()

    placeholders = 0
    for f, text in texts.items():
        lines = text.splitlines()
        is_log = f.startswith("session-log-")

        for n, label in scan_secrets(lines):
            errors.append(f"{f}:{n}: looks like a secret value ({label}). Replace it with the secret's name and where it is stored.")

        for ref in FILE_REF_RE.findall(text):
            if "YYYY" in ref or "*" in ref:
                continue
            if ref not in texts:
                errors.append(f"{f}: names `{ref}`, which is not in the folder")

        if not is_log:
            m = REVIEWED_RE.search(text)
            if not m:
                warnings.append(f"{f}: no 'Last reviewed: YYYY-MM-DD' line, or the date is not filled in")
            else:
                try:
                    age = (today - dt.date.fromisoformat(m.group(1))).days
                    if age > args.max_age_days:
                        warnings.append(f"{f}: last reviewed {age} days ago (limit {args.max_age_days})")
                    if age < 0:
                        warnings.append(f"{f}: 'Last reviewed' date is in the future")
                except ValueError:
                    warnings.append(f"{f}: 'Last reviewed' date is not a real date")
            limit = args.start_max_lines if f.startswith("00-") else args.max_lines
            if len(lines) > limit:
                warnings.append(f"{f}: {len(lines)} lines (limit {limit}). Move detail out or archive old content.")

        placeholders += len(PLACEHOLDER_RE.findall(re.sub(r"- \[[ xX]\]", "", text)))

    # Decisions and rules need dates.
    if "01" in numbered:
        undated = 0
        for line in texts[numbered["01"]].splitlines():
            s = line.strip()
            is_bullet = s.startswith(("- ", "* "))
            is_row = s.startswith("|") and not re.match(r"^\|[\s:|-]+\|?$", s) and "---" not in s
            if (is_bullet or is_row) and not DATE_RE.search(s) and "YYYY-MM-DD" not in s:
                # header rows of tables carry no date by design
                if is_row and re.search(r"\b(date|when)\b", s, re.I):
                    continue
                undated += 1
        if undated:
            warnings.append(f"{numbered['01']}: {undated} decision or rule line(s) without a date")

    # The start file must be a complete index.
    if "00" in numbered:
        start = texts[numbered["00"]]
        for prefix, name in numbered.items():
            if prefix != "00" and name not in start:
                warnings.append(f"{numbered['00']}: does not name `{name}`")

    if placeholders:
        infos.append(f"{placeholders} placeholder(s) in [square brackets] still unfilled")

    for label, items in (("ERROR", errors), ("WARNING", warnings), ("INFO", infos)):
        for item in items:
            print(f"{label:8}{item}")
    print(f"\n{len(files)} file(s) checked in {os.path.abspath(args.folder)}: "
          f"{len(errors)} error(s), {len(warnings)} warning(s)")
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
