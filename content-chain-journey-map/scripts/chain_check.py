#!/usr/bin/env python3
"""
chain_check.py - check a content chain for dead ends, gaps and mixed languages, and draw it.

Input: a CSV file with one row per content asset (page, form, email, ad, download, call script).
Required columns:
    id        short unique id, for example "home" or "email-welcome-1"
    title     what the asset is
    stage     journey stage name
    segment   audience segment, or "all"
    language  language code of the asset, for example en, de, ar
    next      id of the single next asset. Several ids separated by ";" are allowed for a real
              branch. Write EXIT for a deliberate end (handover to a person, unsubscribe, done).
Optional columns:
    entry     "yes" for an entry point (site page reached from outside, ad, form, referral)
    type, channel, trigger, measure, owner, status

Usage:
    python3 chain_check.py chain.csv [--stages "Notice,Explore,Evaluate,Decide,Start,Use,Return"]
                           [--mermaid-dir DIR] [--matrix FILE] [--strict]

    --stages       Stage names in journey order. Default: order of first appearance in the CSV.
    --mermaid-dir  Write one Mermaid flowchart per language: DIR/chain-<language>.mmd
                   Rounded boxes are entry points, dashed boxes are not live yet,
                   thick boxes are dead ends.
    --matrix FILE  Write the stage by segment matrix per language as Markdown.
    --strict       Warnings also give exit code 1.

Findings:
    ERROR    duplicate id, missing required value, "next" names an unknown id,
             a dead end (no next step and no EXIT), a step into another language
    WARNING  an asset nothing leads to and that is not an entry point, an asset that cannot be
             reached from any entry point, a loop with no way out, more than one next step,
             a step backwards in the journey, no measure, no owner, no entry point in a language
    GAP      a stage and segment with no asset, per language

Exit code: 0 no errors, 1 errors (with --strict also warnings), 2 usage error.
Standard library only. Reads the CSV, writes only the files you ask for, sends nothing.
"""
import argparse
import csv
import os
import re
import sys
from collections import OrderedDict, defaultdict

REQUIRED = ["id", "title", "stage", "segment", "language", "next"]
EXIT = "EXIT"


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise ValueError("the file is empty")
        fields = [(f or "").strip().lower() for f in reader.fieldnames]
        missing = [c for c in REQUIRED if c not in fields]
        if missing:
            raise ValueError("missing column(s): " + ", ".join(missing))
        rows = []
        for n, raw in enumerate(reader, 2):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in raw.items()}
            if not any(row.values()):
                continue
            row["_line"] = n
            rows.append(row)
        return rows


def node_id(asset_id):
    return "n_" + re.sub(r"[^A-Za-z0-9_]", "_", asset_id)


def label(text):
    return text.replace('"', "'").replace("[", "(").replace("]", ")")


def write_mermaid(folder, lang, assets, stages):
    lines = ["flowchart TD"]
    by_stage = defaultdict(list)
    for a in assets:
        by_stage[a["stage"]].append(a)
    for i, stage in enumerate(stages):
        if not by_stage.get(stage):
            continue
        lines.append(f'  subgraph s{i}["{label(stage)}"]')
        for a in by_stage[stage]:
            shape = ('(["{}"])' if a.get("entry", "").lower() in ("yes", "y", "true", "1") else '["{}"]')
            text = label(a["title"]) + (f"<br/>{label(a['channel'])}" if a.get("channel") else "")
            lines.append("    " + node_id(a["id"]) + shape.format(text))
        lines.append("  end")
    uses_exit = False
    for a in assets:
        for nxt in a["_next"]:
            if nxt == EXIT:
                uses_exit = True
                lines.append(f"  {node_id(a['id'])} --> exit_node")
            else:
                trig = a.get("trigger", "")
                arrow = f'-- "{label(trig)}" -->' if trig and len(a["_next"]) == 1 else "-->"
                lines.append(f"  {node_id(a['id'])} {arrow} {node_id(nxt)}")
        if not a["_next"]:
            lines.append(f"  {node_id(a['id'])}:::deadend")
        elif a.get("status") and a["status"].lower() != "live":
            lines.append(f"  {node_id(a['id'])}:::planned")
    if uses_exit:
        lines.append('  exit_node(("Exit: handover, done or unsubscribed"))')
    lines.append("  classDef planned stroke-dasharray: 5 5")
    lines.append("  classDef deadend stroke-width:4px")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"chain-{re.sub(r'[^A-Za-z0-9_-]', '_', lang)}.mmd")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


def main():
    ap = argparse.ArgumentParser(description="Check a content chain CSV.")
    ap.add_argument("csv_file")
    ap.add_argument("--stages")
    ap.add_argument("--mermaid-dir")
    ap.add_argument("--matrix")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    try:
        rows = load(args.csv_file)
    except (OSError, ValueError) as e:
        print(f"Cannot read {args.csv_file}: {e}", file=sys.stderr)
        return 2
    if not rows:
        print("The CSV has no asset rows.", file=sys.stderr)
        return 2

    errors, warnings, gaps = [], [], []
    assets = OrderedDict()
    for r in rows:
        for c in REQUIRED:
            if c != "next" and not r.get(c):
                errors.append(f"line {r['_line']}: '{c}' is empty")
        if not r.get("id"):
            continue
        if r["id"] in assets:
            errors.append(f"line {r['_line']}: duplicate id '{r['id']}'")
            continue
        r["_next"] = [x.strip() for x in r.get("next", "").split(";") if x.strip()]
        r["_next"] = [EXIT if x.upper() == EXIT else x for x in r["_next"]]
        assets[r["id"]] = r

    if args.stages:
        stages = [s.strip() for s in args.stages.split(",") if s.strip()]
        for a in assets.values():
            if a["stage"] and a["stage"] not in stages:
                errors.append(f"{a['id']}: stage '{a['stage']}' is not in --stages")
    else:
        stages = list(OrderedDict.fromkeys(a["stage"] for a in assets.values() if a["stage"]))
    stage_index = {s: i for i, s in enumerate(stages)}
    is_entry = lambda a: a.get("entry", "").lower() in ("yes", "y", "true", "1")

    incoming = defaultdict(list)
    for a in assets.values():
        if not a["_next"]:
            errors.append(f"{a['id']}: dead end. No next step. Give it one, or write EXIT if the journey ends here on purpose")
        real_next = [n for n in a["_next"] if n != EXIT]
        if len(a["_next"]) > 1:
            warnings.append(f"{a['id']}: {len(a['_next'])} next steps. One piece should hand over to one next step unless this is a real branch")
        for n in real_next:
            if n not in assets:
                errors.append(f"{a['id']}: next step '{n}' does not exist")
                continue
            if n == a["id"]:
                warnings.append(f"{a['id']}: points to itself")
            b = assets[n]
            incoming[n].append(a["id"])
            if a["language"] and b["language"] and a["language"].lower() != b["language"].lower():
                errors.append(f"{a['id']} ({a['language']}) leads to {n} ({b['language']}): a journey must stay in one language")
            ia, ib = stage_index.get(a["stage"]), stage_index.get(b["stage"])
            if ia is not None and ib is not None and ib < ia and not (ia == len(stages) - 1):
                warnings.append(f"{a['id']} ({a['stage']}) leads back to {n} ({b['stage']})")
        if "measure" in a and not a.get("measure"):
            warnings.append(f"{a['id']}: no measure")
        if "owner" in a and not a.get("owner"):
            warnings.append(f"{a['id']}: no owner")

    for a in assets.values():
        if not incoming.get(a["id"]) and not is_entry(a):
            warnings.append(f"{a['id']}: nothing leads here and it is not marked as an entry point")

    # Reachability from entry points, and a way out of every loop.
    languages = list(OrderedDict.fromkeys(a["language"] for a in assets.values() if a["language"]))
    for lang in languages:
        group = [a for a in assets.values() if a["language"] == lang]
        entries = [a["id"] for a in group if is_entry(a)]
        if not entries:
            warnings.append(f"language {lang}: no entry point is marked")
        seen, todo = set(entries), list(entries)
        while todo:
            cur = todo.pop()
            for n in assets[cur]["_next"]:
                if n != EXIT and n in assets and n not in seen:
                    seen.add(n)
                    todo.append(n)
        if entries:
            for a in group:
                if a["id"] not in seen and incoming.get(a["id"]):
                    warnings.append(f"{a['id']}: cannot be reached from any entry point in {lang}")

    can_exit = {a["id"] for a in assets.values() if EXIT in a["_next"]}
    changed = True
    while changed:
        changed = False
        for a in assets.values():
            if a["id"] not in can_exit and any(n in can_exit for n in a["_next"]):
                can_exit.add(a["id"])
                changed = True
    for a in assets.values():
        if a["_next"] and a["id"] not in can_exit and all(n in assets for n in a["_next"] if n != EXIT):
            warnings.append(f"{a['id']}: no path from here reaches an EXIT. The reader loops or the chain is unfinished")

    # Stage by segment matrix, per language.
    matrix_lines = []
    for lang in languages:
        group = [a for a in assets.values() if a["language"] == lang]
        segments = list(OrderedDict.fromkeys(a["segment"] for a in group if a["segment"] and a["segment"].lower() != "all"))
        if not segments:
            segments = ["all"]
        matrix_lines += [f"## Language: {lang}", "", "| Stage | " + " | ".join(segments) + " |", "|---|" + "---|" * len(segments)]
        for stage in stages:
            cells = []
            for seg in segments:
                ids = [a["id"] for a in group if a["stage"] == stage and (a["segment"] == seg or a["segment"].lower() == "all")]
                cells.append(", ".join(ids) if ids else "GAP")
                if not ids:
                    gaps.append(f"{lang}: no asset for stage '{stage}', segment '{seg}'")
            matrix_lines.append(f"| {stage} | " + " | ".join(cells) + " |")
        matrix_lines.append("")

    if args.matrix:
        os.makedirs(os.path.dirname(os.path.abspath(args.matrix)), exist_ok=True)
        with open(args.matrix, "w", encoding="utf-8") as fh:
            fh.write("# Content Matrix\n\nAsset ids by stage and segment. GAP marks an empty cell.\n\n" + "\n".join(matrix_lines))
    written = []
    if args.mermaid_dir:
        for lang in languages:
            written.append(write_mermaid(args.mermaid_dir, lang, [a for a in assets.values() if a["language"] == lang], stages))

    for name, items in (("ERROR", errors), ("WARNING", warnings), ("GAP", gaps)):
        for item in items:
            print(f"{name:8}{item}")
    print(f"\n{len(assets)} asset(s), {len(languages)} language(s), {len(stages)} stage(s): "
          f"{len(errors)} error(s), {len(warnings)} warning(s), {len(gaps)} gap(s)")
    if any(a.get("status") for a in assets.values()):
        counts = OrderedDict()
        for a in assets.values():
            key = (a.get("status") or "no status").lower()
            counts[key] = counts.get(key, 0) + 1
        print("By status: " + ", ".join(f"{k} {v}" for k, v in counts.items()))
    if args.matrix:
        print(f"Matrix written to {args.matrix}")
    for p in written:
        print(f"Diagram written to {p}")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
