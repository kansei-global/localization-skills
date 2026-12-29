#!/usr/bin/env python3
"""
voice_lint.py - check text against a brand's vocabulary and style rules.

Usage:
  python3 voice_lint.py FILE [FILE ...] --rules RULES.json
                        [--format text|json] [--max-findings N] [--no-warnings]

FILE may be plain text, Markdown or HTML (.html, .htm). In Markdown, fenced
code blocks and inline code are skipped. In HTML, tags, <script> and <style>
are skipped. Line numbers always refer to the original file.

RULES.json keys (all optional, see references/style-rules-format.md):
  banned_words       [{ "term", "replace", "severity", "inflect", "note" }]
  banned_phrases     [{ "term", "replace", "severity", "note" }]
  banned_patterns    [{ "regex", "message", "severity" }]
  banned_characters  [{ "char", "name", "replace", "severity" }]
  names              [{ "correct", "wrong": [...] }]
  style              { "max_sentence_words", "max_avg_sentence_words",
                       "max_paragraph_sentences", "allow_exclamation",
                       "allow_all_caps_words", "all_caps_allow",
                       "heading_case", "small_words", "proper_nouns",
                       "no_repeated_words" }

Exit code: 0 no errors, 1 at least one error-level finding, 2 bad input.
The linter checks words and mechanics. It cannot judge tone or truth.
Standard library only. Reads local files. No network access.
"""
import argparse
import json
import re
import sys

DEFAULT_SMALL = ["a", "an", "and", "as", "at", "but", "by", "for", "in", "nor",
                 "of", "on", "or", "per", "the", "to", "via", "vs", "with"]
SENT_END = re.compile(r"[.?!\u3002\uff01\uff1f]+[\"')\]\u201d\u2019]*(?=\s|$)")
WORD = re.compile(r"[^\W\d_]+(?:['\u2019-][^\W\d_]+)*", re.UNICODE)


def blank(match):
    """Replace matched text with spaces, keeping newlines so positions hold."""
    return re.sub(r"[^\n]", " ", match.group(0))


def mask(text, is_html):
    if is_html:
        text = re.sub(r"(?is)<(script|style)\b.*?</\1\s*>", blank, text)
        text = re.sub(r"(?s)<!--.*?-->", blank, text)
        text = re.sub(r"(?s)<[^>]*>", blank, text)
    else:
        text = re.sub(r"(?ms)^(```|~~~).*?^\1[^\n]*$", blank, text)
        text = re.sub(r"`[^`\n]*`", blank, text)
        # Keep link text, drop link targets.
        text = re.sub(r"\]\([^)\n]*\)", lambda m: "]" + " " * (len(m.group(0)) - 1), text)
        text = re.sub(r"https?://\S+", blank, text)
    return text


class Linter:
    def __init__(self, rules):
        self.rules = rules
        self.style = rules.get("style") or {}
        self.findings = []

    def add(self, path, line, col, rule, severity, message, suggestion=""):
        self.findings.append({"file": path, "line": line, "col": col, "rule": rule,
                              "severity": severity, "message": message, "suggestion": suggestion})

    @staticmethod
    def pos(text, index):
        line = text.count("\n", 0, index) + 1
        col = index - (text.rfind("\n", 0, index) + 1) + 1
        return line, col

    def scan(self, path, raw):
        is_html = path.lower().endswith((".html", ".htm"))
        text = mask(raw, is_html)
        self.words(path, text)
        self.phrases(path, text)
        self.patterns(path, text)
        self.characters(path, text)
        self.names(path, text)
        self.mechanics(path, text, is_html)

    def words(self, path, text):
        for item in self.rules.get("banned_words") or []:
            term = item["term"]
            pat = re.escape(term)
            if item.get("inflect", True):
                stem = pat[:-1] if term.endswith("e") else pat
                pat = r"(?:%s|%s(?:s|es|d|ed|ing|ly))" % (pat, stem)
            rx = re.compile(r"(?<![\w-])%s(?![\w-])" % pat, re.IGNORECASE | re.UNICODE)
            for m in rx.finditer(text):
                line, col = self.pos(text, m.start())
                self.add(path, line, col, "banned-word", item.get("severity", "error"),
                         'banned word "%s"' % m.group(0),
                         item.get("replace") or item.get("note") or "delete or rephrase")

    def phrases(self, path, text):
        for item in self.rules.get("banned_phrases") or []:
            parts = [re.escape(p) for p in item["term"].split()]
            rx = re.compile(r"(?<!\w)%s(?!\w)" % r"\s+".join(parts), re.IGNORECASE | re.UNICODE)
            for m in rx.finditer(text):
                line, col = self.pos(text, m.start())
                self.add(path, line, col, "banned-phrase", item.get("severity", "error"),
                         'banned phrase "%s"' % " ".join(m.group(0).split()),
                         item.get("replace") or item.get("note") or "delete or rephrase")

    def patterns(self, path, text):
        for item in self.rules.get("banned_patterns") or []:
            try:
                rx = re.compile(item["regex"], re.UNICODE)
            except re.error as exc:
                raise ValueError("bad regex %r: %s" % (item.get("regex"), exc))
            for m in rx.finditer(text):
                line, col = self.pos(text, m.start())
                self.add(path, line, col, "pattern", item.get("severity", "error"),
                         item.get("message", "matches a banned pattern"), item.get("replace", ""))

    def characters(self, path, text):
        for item in self.rules.get("banned_characters") or []:
            ch = item["char"]
            start = 0
            while True:
                i = text.find(ch, start)
                if i < 0:
                    break
                line, col = self.pos(text, i)
                self.add(path, line, col, "banned-character", item.get("severity", "error"),
                         "banned character %s (U+%04X)" % (item.get("name", "character"), ord(ch[0])),
                         item.get("replace", "remove"))
                start = i + len(ch)

    def names(self, path, text):
        for item in self.rules.get("names") or []:
            for wrong in item.get("wrong") or []:
                rx = re.compile(r"(?<!\w)%s(?!\w)" % re.escape(wrong), re.UNICODE)
                for m in rx.finditer(text):
                    line, col = self.pos(text, m.start())
                    self.add(path, line, col, "name", "error",
                             'name written as "%s"' % wrong, 'write "%s"' % item["correct"])

    def mechanics(self, path, text, is_html):
        st = self.style
        if st.get("allow_exclamation", True) is False:
            for m in re.finditer(r"[!\uff01]", text):
                line, col = self.pos(text, m.start())
                self.add(path, line, col, "exclamation", "error", "exclamation mark", "end with a period")

        if st.get("allow_all_caps_words", True) is False:
            allow = set(st.get("all_caps_allow") or [])
            for m in re.finditer(r"(?<![\w-])[A-Z]{4,}(?![\w-])", text):
                if m.group(0) not in allow:
                    line, col = self.pos(text, m.start())
                    self.add(path, line, col, "all-caps", "warning",
                             'all-caps word "%s"' % m.group(0), "use normal case, or add it to all_caps_allow")

        if st.get("no_repeated_words"):
            for m in re.finditer(r"(?<!\w)([^\W\d_]{2,})[ \t]+\1(?!\w)", text, re.IGNORECASE | re.UNICODE):
                line, col = self.pos(text, m.start())
                self.add(path, line, col, "repeated-word", "warning",
                         'repeated word "%s"' % m.group(1), "delete one")

        lines = text.split("\n")
        heading_case = st.get("heading_case")
        body_lines = []
        for n, ln in enumerate(lines, 1):
            hm = None if is_html else re.match(r"^(\s{0,3}#{1,6}\s+)(.*?)\s*#*\s*$", ln)
            if hm:
                if heading_case in ("title", "sentence") and hm.group(2).strip():
                    self.heading(path, n, len(hm.group(1)) + 1, hm.group(2), heading_case)
                body_lines.append("")
            elif re.match(r"^\s*(\|.*\||[-=*_]{3,}|\|?[\s:|-]+\|[\s:|-]*)\s*$", ln):
                body_lines.append("")   # tables and rules are not prose
            else:
                body_lines.append(ln)
        self.sentences(path, body_lines)

    def heading(self, path, line, col, heading, mode):
        small = set(w.lower() for w in (self.style.get("small_words") or DEFAULT_SMALL))
        proper = set(self.style.get("proper_nouns") or [])
        for item in self.rules.get("names") or []:
            proper.update(item.get("correct", "").split())
        tokens = [t for t in re.split(r"\s+", heading.strip()) if t]
        words = [(i, t) for i, t in enumerate(tokens) if WORD.search(t)]
        after_colon = set()
        for i, t in enumerate(tokens[:-1]):
            if t.endswith((":", "?", ".")):
                after_colon.add(i + 1)
        for k, (i, tok) in enumerate(words):
            core = tok.strip("\"'()[]*_.,:;?\u201c\u201d\u2018\u2019")
            if not core or not core[0].isalpha():
                continue
            if core in proper or (len(core) > 1 and core[1:] != core[1:].lower()):
                continue   # proper noun, acronym or mixed case such as iOS
            first = k == 0 or i in after_colon
            last = k == len(words) - 1
            if mode == "title":
                if core[0].islower() and (first or last or core.lower() not in small):
                    self.add(path, line, col, "heading-case", "warning",
                             'heading word "%s" is not capitalized' % core, "use Title Case")
            else:
                if core[0].isupper() and not first:
                    self.add(path, line, col, "heading-case", "warning",
                             'heading word "%s" is capitalized' % core,
                             "use sentence case, or add it to proper_nouns")

    def sentences(self, path, body_lines):
        st = self.style
        max_words = int(st.get("max_sentence_words") or 0)
        max_avg = float(st.get("max_avg_sentence_words") or 0)
        max_para = int(st.get("max_paragraph_sentences") or 0)
        counts = []
        para, para_line = [], 0
        blocks = []
        for n, ln in enumerate(body_lines + [""], 1):
            is_item = bool(re.match(r"^\s*([-*+]|\d+[.)])\s+", ln))
            if not ln.strip() or is_item:
                if para:
                    blocks.append((para_line, " ".join(para)))
                    para = []
                if is_item:
                    blocks.append((n, re.sub(r"^\s*([-*+]|\d+[.)])\s+(\[[ xX]\]\s+)?", "", ln)))
                continue
            if not para:
                para_line = n
            para.append(ln.strip())
        for line, block in blocks:
            pieces, start = [], 0
            for m in SENT_END.finditer(block):
                pieces.append(block[start:m.end()])
                start = m.end()
            if block[start:].strip():
                pieces.append(block[start:])
            real = 0
            for s in pieces:
                n_words = len(WORD.findall(s))
                if n_words == 0:
                    continue
                real += 1
                counts.append(n_words)
                if max_words and n_words > max_words:
                    self.add(path, line, 1, "sentence-length", "warning",
                             "sentence has %d words (limit %d): \"%s...\"" % (
                                 n_words, max_words, " ".join(s.split()[:6])),
                             "split it")
            if max_para and real > max_para:
                self.add(path, line, 1, "paragraph-length", "warning",
                         "paragraph has %d sentences (limit %d)" % (real, max_para), "break it up")
        if max_avg and counts:
            avg = sum(counts) / float(len(counts))
            if avg > max_avg:
                self.add(path, 1, 1, "average-sentence-length", "warning",
                         "average sentence length is %.1f words (target %.0f)" % (avg, max_avg),
                         "shorten sentences")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint text against brand vocabulary and style rules.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--rules", required=True)
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--max-findings", type=int, default=0, help="stop printing after N findings (0 = all)")
    ap.add_argument("--no-warnings", action="store_true", help="show errors only")
    args = ap.parse_args(argv)
    try:
        with open(args.rules, "r", encoding="utf-8") as fh:
            rules = json.load(fh)
        if not isinstance(rules, dict):
            raise ValueError("rules file must hold a JSON object")
    except (OSError, ValueError) as exc:
        print("error: cannot read rules: %s" % exc, file=sys.stderr)
        return 2
    linter = Linter(rules)
    for path in args.files:
        try:
            with open(path, "r", encoding="utf-8") as fh:
                raw = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            print("error: cannot read %s: %s" % (path, exc), file=sys.stderr)
            return 2
        try:
            linter.scan(path, raw)
        except (KeyError, ValueError, TypeError) as exc:
            print("error: bad rules file: %s" % exc, file=sys.stderr)
            return 2
    found = linter.findings
    if args.no_warnings:
        found = [f for f in found if f["severity"] == "error"]
    found.sort(key=lambda f: (f["file"], f["line"], f["col"]))
    errors = sum(1 for f in found if f["severity"] == "error")
    shown = found[:args.max_findings] if args.max_findings else found
    if args.format == "json":
        print(json.dumps({"errors": errors, "warnings": len(found) - errors, "findings": shown},
                         indent=2, ensure_ascii=False))
    else:
        for f in shown:
            tip = ("  -> " + f["suggestion"]) if f["suggestion"] else ""
            print("%s:%d:%d  %-7s %-16s %s%s" % (f["file"], f["line"], f["col"], f["severity"],
                                                 f["rule"], f["message"], tip))
        if len(shown) < len(found):
            print("... %d more" % (len(found) - len(shown)))
        print("%d error(s), %d warning(s) in %d file(s)." % (errors, len(found) - errors, len(args.files)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
