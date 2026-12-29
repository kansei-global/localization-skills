#!/usr/bin/env python3
"""
word_budget.py - check one-pager copy against per-block word budgets.

Usage:
  python3 word_budget.py FILE.html [--format text|md|json] [--total-max N]
                                   [--count words|chars]

Reads an HTML file and finds every element that carries both
  data-block="name"   and   data-max-words="N"
Counts the words of visible text inside each one and reports blocks that are
over budget. Also counts links marked data-cta="primary" and warns unless
there is exactly one target for the primary call to action.

Options:
  --total-max N    Also fail if the total across all budgeted blocks exceeds N.
  --count chars    Count characters (without spaces) instead of words. Use for
                   languages written without spaces, such as Chinese, Japanese
                   or Thai, and set data-max-words to a character budget.
  --format         text (default), md or json.

Exit code: 0 all within budget, 1 something is over or the CTA rule fails,
2 on input errors. Standard library only. Reads one local file. No network.
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}
SKIP = {"script", "style", "svg", "template"}


class Collector(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.stack = []          # [tag, block_index or None]
        self.blocks = []         # {name, max, text, line}
        self.skip_depth = 0
        self.primary = []        # hrefs of primary CTAs
        self.secondary = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("data-cta") == "primary":
            self.primary.append(a.get("href") or "")
        elif a.get("data-cta") == "secondary":
            self.secondary += 1
        if tag in VOID:
            return
        idx = None
        if "data-block" in a and "data-max-words" in a:
            try:
                limit = int(a["data-max-words"])
            except ValueError:
                raise ValueError("line %d: data-max-words must be a whole number" % self.getpos()[0])
            self.blocks.append({"name": a["data-block"], "max": limit, "text": [], "line": self.getpos()[0]})
            idx = len(self.blocks) - 1
        if tag in SKIP:
            self.skip_depth += 1
        self.stack.append((tag, idx))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                for t, _ in self.stack[i:]:
                    if t in SKIP:
                        self.skip_depth -= 1
                del self.stack[i:]
                return

    def handle_data(self, data):
        if self.skip_depth:
            return
        for _, idx in self.stack:
            if idx is not None:
                self.blocks[idx]["text"].append(data)


def count(text, mode):
    text = " ".join(text.split())
    if mode == "chars":
        return len(re.sub(r"\s", "", text))
    # A word is any run of non-space characters that contains a letter or digit.
    return sum(1 for w in text.split(" ") if re.search(r"\w", w, re.UNICODE))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check one-pager copy against word budgets.")
    ap.add_argument("file")
    ap.add_argument("--format", choices=["text", "md", "json"], default="text")
    ap.add_argument("--total-max", type=int, default=0)
    ap.add_argument("--count", choices=["words", "chars"], default="words")
    args = ap.parse_args(argv)
    try:
        with open(args.file, "r", encoding="utf-8") as fh:
            html = fh.read()
        c = Collector()
        c.feed(html)
        c.close()
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    if not c.blocks:
        print("error: no elements with data-block and data-max-words found", file=sys.stderr)
        return 2

    rows, total, over = [], 0, 0
    for b in c.blocks:
        n = count("".join(b["text"]), args.count)
        total += n
        ok = n <= b["max"]
        over += 0 if ok else 1
        rows.append({"block": b["name"], "line": b["line"], "count": n, "max": b["max"], "ok": ok})

    problems = []
    targets = set(c.primary)
    if len(c.primary) == 0:
        problems.append('no primary call to action found (mark it with data-cta="primary")')
    elif len(targets) > 1:
        problems.append("%d different primary call-to-action targets found, keep one" % len(targets))
    if args.total_max and total > args.total_max:
        problems.append("total is %d, limit is %d" % (total, args.total_max))

    unit = args.count
    if args.format == "json":
        print(json.dumps({"unit": unit, "total": total, "blocks": rows, "problems": problems,
                          "primary_cta": len(c.primary), "secondary_cta": c.secondary}, indent=2))
    elif args.format == "md":
        print("| Block | %s | Budget | Result |" % unit.capitalize())
        print("|---|---|---|---|")
        for r in rows:
            print("| %s | %d | %d | %s |" % (r["block"], r["count"], r["max"],
                                            "OK" if r["ok"] else "Over by %d" % (r["count"] - r["max"])))
        print("\nTotal: %d %s. %d block(s) over budget." % (total, unit, over))
        for p in problems:
            print("- " + p)
    else:
        for r in rows:
            flag = "ok  " if r["ok"] else "OVER"
            extra = "" if r["ok"] else "  (cut %d, line %d)" % (r["count"] - r["max"], r["line"])
            print("%s %-22s %4d / %-4d%s" % (flag, r["block"], r["count"], r["max"], extra))
        print("\nTotal: %d %s in %d blocks. %d over budget." % (total, unit, len(rows), over))
        print("Primary CTA links: %d. Secondary CTA links: %d." % (len(c.primary), c.secondary))
        for p in problems:
            print("problem: " + p)
    return 1 if (over or problems) else 0


if __name__ == "__main__":
    sys.exit(main())
