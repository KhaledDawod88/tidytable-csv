# tidytable-csv

Clean a messy CSV in one command and get a before/after report of every fix.

**What it is:** one Python script, standard library only.
**When to use it:** before you load a CSV into Excel, SQL or a dashboard and you do not trust it yet.

## 3 steps

1. Install Python 3.8 or newer.
2. Run: `python src/tidy.py samples/messy.csv --out clean.csv --report report.md`
3. Open `report.md` to see what changed. Use `clean.csv`.

## What it fixes

- Extra spaces and non-breaking spaces.
- `N/A`, `null`, `-`, `unknown` turned into real blanks.
- Dates in 9 common formats turned into `YYYY-MM-DD`.
- Numbers like `1,200` turned into `1200`.
- ALL CAPS or all lowercase text turned into Title Case (emails are left alone).
- Duplicate rows (ignoring case) and fully empty rows removed.

## Read this before trusting it

- Slash and dot dates are read **day first** (`03/02/2026` is 3 February). If your data is month first, change the order in `DATE_FORMATS` at the top of `src/tidy.py`.
- Blank cells are reported, never filled in. That choice belongs to you.
- Title Case can wrongly change names like "McDonald". Check the Customer-type columns.

`samples/` has a messy file, the clean result and the report.

By Khaled Dawod. MIT license.
