#!/usr/bin/env python3
"""
check_locale_rules.py - check a locale rules table for gaps and mixed-locale mistakes.

Usage:
    python3 check_locale_rules.py RULES.json [--all] [--json]

    RULES.json   A file that follows assets/locale-rules.template.json.
    --all        Apply the full checks to draft locales too (default: drafts get warnings).
    --json       Print the result as JSON.

What it checks, per locale:
    - required fields are present
    - language tag, direction, currency code and status have valid shapes
    - one price for every product, in a precision the currency allows
    - emails, documents and checkout use the same language as the locale
    - documents use the same currency as the locale
    - tax display is declared, with a label when a label is needed
    - legal page paths exist and sit inside the locale's own URL space
    - URL prefixes and hreflang values are unique across locales

It does not check whether tax or legal content is correct. A qualified person must do that.
Exit code 0 when there are no errors, 1 when there are errors, 2 for a file that cannot be read.
Standard library only. Reads one file, writes nothing, makes no network calls.
"""
import argparse
import json
import re
import sys

RTL_LANGS = {"ar", "he", "fa", "ur", "ps", "sd", "ug", "yi", "dv", "ckb"}
ZERO_DECIMAL = {"JPY", "KRW", "VND", "CLP", "ISK", "HUF", "TWD", "UGX", "PYG", "RWF", "XAF", "XOF", "XPF"}
THREE_DECIMAL = {"BHD", "KWD", "OMR", "JOD", "TND", "IQD", "LYD"}
REQUIRED = ["status", "language", "region", "dir", "urlPrefix", "hreflang", "currency", "prices",
            "tax", "formats", "address", "phone", "legal", "emails", "documents"]
TAG = re.compile(r"^[a-z]{2,3}(-[A-Z][a-z]{3})?(-[A-Z]{2}|-\d{3})?$")


def decimals(value):
    s = repr(value) if isinstance(value, float) else str(value)
    if "e" in s.lower():
        return 0
    return len(s.split(".")[1].rstrip("0")) if "." in s else 0


def check(data, strict_drafts=False):
    errors, warnings = [], []

    def err(loc, msg, draft=False):
        (warnings if (draft and not strict_drafts) else errors).append("%s: %s" % (loc, msg))

    def warn(loc, msg):
        warnings.append("%s: %s" % (loc, msg))

    locales = data.get("locales")
    if not isinstance(locales, dict) or not locales:
        return ["file: no 'locales' object found"], []
    products = data.get("products") or []
    if not products:
        warn("file", "no 'products' list, so price coverage cannot be checked")
    default = data.get("defaultLocale")
    if default not in locales:
        errors.append("file: defaultLocale %r is not one of the locales" % default)
    elif locales[default].get("status") != "published":
        warn("file", "defaultLocale %r is not published" % default)

    seen_prefix, seen_hreflang = {}, {}
    for code, loc in locales.items():
        if code.startswith("_"):
            continue
        if not isinstance(loc, dict):
            errors.append("%s: entry is not an object" % code)
            continue
        draft = loc.get("status") != "published"
        if not TAG.match(code):
            warn(code, "locale key is not a language-region tag such as de-DE or zh-Hant-TW")
        if loc.get("status") not in ("draft", "published"):
            err(code, "status must be 'draft' or 'published'")
        for key in REQUIRED:
            if key not in loc or loc[key] in (None, "", {}):
                err(code, "missing '%s'" % key, draft)

        lang = str(loc.get("language") or "")
        base = lang.split("-")[0].lower()
        if lang and not code.lower().startswith(base):
            err(code, "language %r does not match the locale key" % lang)
        d = loc.get("dir")
        if d not in ("ltr", "rtl"):
            err(code, "dir must be 'ltr' or 'rtl'")
        elif base and (base in RTL_LANGS) != (d == "rtl"):
            err(code, "dir %r looks wrong for language %r" % (d, lang))

        cur = loc.get("currency")
        if not (isinstance(cur, str) and re.match(r"^[A-Z]{3}$", cur)):
            err(code, "currency must be a 3-letter ISO 4217 code")
            cur = None

        # prices
        prices = loc.get("prices") if isinstance(loc.get("prices"), dict) else {}
        real = {k: v for k, v in prices.items() if not k.startswith("_")}
        for p in products:
            if p not in real:
                err(code, "no price for product %r" % p, draft)
        for p, v in real.items():
            if products and p not in products:
                warn(code, "price for unknown product %r" % p)
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                err(code, "price for %r must be a number, not %r (format it at display time)" % (p, v))
                continue
            if v < 0:
                err(code, "price for %r is negative" % p)
            if cur:
                allowed = 0 if cur in ZERO_DECIMAL else 3 if cur in THREE_DECIMAL else 2
                if decimals(v) > allowed:
                    err(code, "price %r for %r has more decimals than %s allows (%d)" % (v, p, cur, allowed))
        if not loc.get("pricesReviewed"):
            warn(code, "no 'pricesReviewed' date for the price list")

        # tax
        tax = loc.get("tax") if isinstance(loc.get("tax"), dict) else {}
        disp = tax.get("display")
        if tax and disp not in ("inclusive", "exclusive", "none"):
            err(code, "tax.display must be 'inclusive', 'exclusive' or 'none'")
        if disp in ("inclusive", "exclusive") and not tax.get("label"):
            err(code, "tax.label is needed so the price says whether tax is included", draft)

        # same language and currency across the journey
        for section, key in (("emails", "language"), ("documents", "language"), ("payments", "checkoutLanguage"), ("support", "language")):
            sec = loc.get(section) if isinstance(loc.get(section), dict) else {}
            val = sec.get(key)
            if val and str(val).split("-")[0].lower() != base:
                level = warn if section == "support" else err
                level(code, "%s.%s is %r but the locale language is %r" % (section, key, val, lang))
        docs = loc.get("documents") if isinstance(loc.get("documents"), dict) else {}
        if docs.get("currency") and cur and docs["currency"] != cur:
            err(code, "documents.currency %r differs from the locale currency %r" % (docs["currency"], cur))

        # URL space and legal pages
        prefix = loc.get("urlPrefix")
        if isinstance(prefix, str) and prefix:
            if not prefix.startswith("/") and not re.match(r"^https?://", prefix):
                err(code, "urlPrefix must start with '/' or be a full origin")
            if prefix in seen_prefix:
                err(code, "urlPrefix %r is also used by %s" % (prefix, seen_prefix[prefix]))
            seen_prefix[prefix] = code
        h = loc.get("hreflang")
        if h:
            if h in seen_hreflang:
                err(code, "hreflang %r is also used by %s" % (h, seen_hreflang[h]))
            seen_hreflang[h] = code
        legal = loc.get("legal") if isinstance(loc.get("legal"), dict) else {}
        for page in ("terms", "privacy"):
            if not legal.get(page):
                err(code, "legal.%s is missing" % page, draft)
        other_prefixes = [l.get("urlPrefix") for c, l in locales.items()
                          if c != code and isinstance(l, dict) and isinstance(l.get("urlPrefix"), str)]
        for page, path in legal.items():
            if page.startswith("_") or page.startswith("reviewed") or not isinstance(path, str) or not path:
                continue
            if isinstance(prefix, str) and not path.startswith(prefix):
                err(code, "legal.%s (%s) is outside this locale's URL space %s" % (page, path, prefix))
            elif isinstance(prefix, str):
                longer = [o for o in other_prefixes if o and len(o) > len(prefix) and path.startswith(o)]
                if longer:
                    err(code, "legal.%s (%s) points into another locale's URL space %s" % (page, path, longer[0]))
        if legal and not legal.get("reviewedOn"):
            warn(code, "legal pages have no review date (legal.reviewedOn)")

        addr = loc.get("address") if isinstance(loc.get("address"), dict) else {}
        if addr and not addr.get("lines"):
            err(code, "address.lines is missing", draft)
        fmt = loc.get("formats") if isinstance(loc.get("formats"), dict) else {}
        for key in ("defaultTimeZone", "measurement", "paperSize"):
            if fmt and not fmt.get(key):
                warn(code, "formats.%s is not set" % key)

    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description="Check a locale rules table.")
    ap.add_argument("rules")
    ap.add_argument("--all", action="store_true", help="full checks for draft locales too")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        with open(a.rules, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as e:
        print("cannot read %s: %s" % (a.rules, e), file=sys.stderr)
        return 2
    errors, warnings = check(data, strict_drafts=a.all)
    if a.json:
        json.dump({"errors": errors, "warnings": warnings}, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        for e in errors:
            print("ERROR    " + e)
        for w in warnings:
            print("warning  " + w)
        n = len([k for k in data.get("locales", {}) if not k.startswith("_")]) if isinstance(data.get("locales"), dict) else 0
        print("\n%d locales checked, %d errors, %d warnings" % (n, len(errors), len(warnings)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
