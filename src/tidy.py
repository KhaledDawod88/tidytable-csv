#!/usr/bin/env python3
"""Clean a messy CSV and write a before/after report. Standard library only."""
import argparse, csv, re, sys
from datetime import datetime

EMPTY = {"", "n/a", "na", "null", "none", "-", "--", "nan", "#n/a", "unknown"}
DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y/%m/%d", "%d %b %Y", "%d %B %Y", "%b %d, %Y", "%B %d, %Y"]

def parse_date(s):
    for f in DATE_FORMATS:
        try:
            return datetime.strptime(s, f).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return None

def clean_cell(raw, stats):
    s = raw.replace("\u00a0", " ")
    s2 = re.sub(r"\s+", " ", s).strip()
    if s2 != raw:
        stats["trimmed"] += 1
    if s2.lower() in EMPTY:
        if s2 != "":
            stats["empty_tokens"] += 1
        return ""
    return s2

def column_kind(values):
    vals = [v for v in values if v]
    if not vals:
        return "text"
    if sum(parse_date(v) is not None for v in vals) / len(vals) >= 0.8 and any(not re.fullmatch(r"\d+(\.\d+)?", v) for v in vals):
        return "date"
    numeric = lambda v: re.fullmatch(r"-?[\d,]+(\.\d+)?%?", v) is not None
    if sum(numeric(v) for v in vals) / len(vals) >= 0.8:
        return "number"
    return "text"

def tidy(header, rows):
    stats = dict(trimmed=0, empty_tokens=0, dates_fixed=0, numbers_fixed=0, duplicates=0, blank_rows=0, case_fixed=0)
    cleaned = [[clean_cell(c, stats) for c in r] for r in rows]
    before_rows = len(rows)
    kept = []
    for r in cleaned:
        if not any(r):
            stats["blank_rows"] += 1
        else:
            kept.append(r)
    cleaned = kept
    kinds = []
    for i in range(len(header)):
        col = [r[i] for r in cleaned]
        kind = column_kind(col)
        kinds.append(kind)
        for r in cleaned:
            v = r[i]
            if not v:
                continue
            if kind == "date":
                d = parse_date(v)
                if d and d != v:
                    r[i] = d; stats["dates_fixed"] += 1
            elif kind == "number":
                n = v.replace(",", "")
                if n != v:
                    r[i] = n; stats["numbers_fixed"] += 1
            else:
                if v.isupper() and len(v) > 3 or v.islower():
                    t = v.title()
                    if "@" not in v and t != v:
                        r[i] = t; stats["case_fixed"] += 1
    seen, unique = set(), []
    for r in cleaned:
        key = tuple(x.lower() for x in r)
        if key in seen:
            stats["duplicates"] += 1
            continue
        seen.add(key); unique.append(r)
    blanks = [sum(1 for r in unique if not r[i]) for i in range(len(header))]
    return unique, kinds, stats, before_rows, blanks

def report(name, header, kinds, stats, before, after, blanks):
    lines = [f"# Cleaning report: {name}", "", f"Rows before: {before}", f"Rows after: {after}", "",
             "| Fix | Count |", "|---|---|"]
    labels = [("trimmed", "Cells with extra spaces trimmed"), ("empty_tokens", "N/A, null, dash cells turned into real blanks"),
              ("dates_fixed", "Dates changed to YYYY-MM-DD"), ("numbers_fixed", "Numbers stripped of thousands commas"),
              ("case_fixed", "Text cells fixed to Title Case"), ("duplicates", "Duplicate rows removed"), ("blank_rows", "Empty rows removed")]
    lines += [f"| {t} | {stats[k]} |" for k, t in labels]
    lines += ["", "## Columns", "", "| Column | Type found | Blank cells left |", "|---|---|---|"]
    lines += [f"| {h} | {k} | {b} |" for h, k, b in zip(header, kinds, blanks)]
    lines += ["", "Blank cells are not filled in for you. Decide per column whether to drop, fill or keep them."]
    return "\n".join(lines) + "\n"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input")
    p.add_argument("--out", default="clean.csv")
    p.add_argument("--report", default="report.md")
    a = p.parse_args()
    with open(a.input, newline="", encoding="utf-8-sig") as f:
        data = list(csv.reader(f))
    header = [h.strip() for h in data[0]]
    rows = [(r + [""] * len(header))[:len(header)] for r in data[1:]]
    unique, kinds, stats, before, blanks = tidy(header, rows)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(unique)
    with open(a.report, "w", encoding="utf-8") as f:
        f.write(report(a.input.rsplit("/", 1)[-1], header, kinds, stats, before, len(unique), blanks))
    print(f"{before} rows in, {len(unique)} rows out. Report: {a.report}")

if __name__ == "__main__":
    sys.exit(main())
