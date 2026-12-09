---
name: locked-calculation-script
description: >-
  Use when someone already has cleaned data, or only an empty sheet with column
  headers, and wants a reusable script for any calculation. Walk three steps in
  order: ask confirmation questions about columns, cutoff, inclusion, grouping,
  and units; fill the fixed script template and explain how to run it; then say
  what to check for that calculation.
disable-model-invocation: true
---
# Locked calculation script

Use this when the table is already cleaned, or the user only has column headers. It works for any calculation the user asks for, including counts, rates, durations, sums, averages, and non-HR measures. Do not re-clean, impute, average conflicting rows, or fuzzy-merge records.

The three steps are sequential. Do not skip ahead.

1. **Confirm.** Ask the questions needed to lock the columns, the cutoff or period, the inclusion rules, the grouping, the units, and the exact formula. You may propose candidate interpretations. Do not calculate. Do not write the script yet.
2. **Script.** After the user confirms, fill the fixed script template in this skill from the locked rules only, and say how to run it. Do not invent a new program.
3. **Check.** Tell the user what to verify in the spreadsheet for this calculation. Do not chart until those checks pass. Do not invent result numbers, especially when the sheet has headers only.

Reply in the language the user is using.

## How a run starts

The user calls this skill and asks for a script, for example: "I want a script to calculate X."

The input may be a cleaned workbook or CSV, or only an empty sheet with column headers.

- If a file is attached, read the header row and list the columns exactly as named.
- If headers are pasted, use that list.
- If nothing is provided, ask for the header row or column list before locking rules.
- Map the request onto candidate columns, and present that mapping as something to confirm, not as fact.

## Step 1 — Ask questions to confirm the information needed

Ask only what this calculation needs. If an answer is missing, ask again. Do not silently assume the period, the cutoff, which status values mean "in", the unit, a conversion, or how groups are labelled.

Cover these locks when they apply:

**Columns**
- Which sheet or table?
- Which columns hold the record key, the measure, the unit, the group, the status, and the dates?
- Are identifiers text?
- Was a duplicate-row rule already applied upstream?

**Cutoff, period, and inclusion**
- What is the as-of date, cutoff, or period?
- Is this a point-in-time snapshot, or a flow of events during a period?
- Does a start or entry on the cutoff count in? Does an end, exit, or expiry on the cutoff count out? Use a default only if the user agrees: entry on the cutoff counts in; exit on the cutoff counts out.
- Which categories, locations, or other scopes are in or out?
- Is there one row per record? If duplicates remain, should the script fail, exclude every row with that duplicated key, or stop and ask?

**Definitions, units, grouping, and formula**
- What question should the number answer?
- Is the metric a count, a distinct count, a sum, an average, a median, a minimum, a maximum, a ratio, or a duration?
- If a unit column mixes units, what locked conversion applies? If the unit is blank or unknown, exclude the row and count it. Never guess the unit.
- If a conversion rate is needed, use only rates the user supplies.
- An average uses the included n, not every row on the sheet.
- A ratio needs its numerator and its denominator locked separately.
- A duration needs the start column, the end column or as-of date, and the unit of the result.
- Which grouping column? Do not merge different spellings or labels unless the user locks a mapping.
- Missing or unknown values: exclude and report the excluded count. Never impute.
- Slash dates such as 03/04/2026 stay unparsed unless the user locks day-first or month-first.
- Write the exact formula in one line.

**Output**
- Output columns, grouping, and where results are written.
- The template always writes included rows, excluded rows with reasons, and a reconciliation file, unless the user asks otherwise.

Then stop and wait. After the user confirms, write a short locked-rules block, then copy those decisions into `LOCKED_RULES` in the template:

```text
LOCKED RULES (do not change at runtime)
- As-of or period: ...
- Include row if: ...
- Exclude row if: ...
- Derived measure = ...
- Metric: ...
- Unit rule: ...
- Grouping: ...
- Duplicate-key rule: ...
- Required columns: ...
```

If the sheet has headers only, say that totals cannot be produced yet. Lock the rules so the same script works when data are pasted later. Do not fill dummy rows and call them results.

## Step 2 — Fill the fixed script and say how to use it

Only after Step 1 is confirmed.

The calculation logic is the template below. Copy it unchanged. Fill only the `LOCKED_RULES` block, between `# BEGIN LOCKED_RULES` and `# END LOCKED_RULES`. Do not add functions, rename outputs, or change how a metric is computed.

- Implement only the locked rules.
- Select columns by exact header names. If a required column is missing, the template stops and lists the missing names. Do not guess synonyms unless the user locked a rename map.
- Keep identifiers in `text_columns`.
- No imputation, no silent category merge, and no conversion unless the map or rates were locked.
- Input path, sheet name, and output folder may be passed on the command line. The locked calculation rules stay inside `LOCKED_RULES`.
- The same locked rules use the same filled template. Do not invent a new method on the next run.
- On a header-only sheet, the template finishes without inventing records: status `not_available`, and no result numbers.
- If the confirmed calculation cannot be expressed with the operations in the template, stop and say which part is unsupported. Do not write a free-form replacement script.
- After filling the block, compare the rest of the file with this template. If anything outside `LOCKED_RULES` changed, restore the template and fill the block again.

Supported operations, and only these:

- Conditions: `eq`, `ne`, `in`, `not_in`, `blank`, `not_blank`, `gt`, `ge`, `lt`, `le`, `on_or_before`, `before`, `on_or_after`, `after`, `on`, `blank_or_after`, `blank_or_on_or_after`.
- Date tokens in a condition: `as_of`, `period_start`, `period_end`, or a `YYYY-MM-DD` date.
- Derived fields: `copy`, `multiply_by_map`, `divide_by_map`, `days_between`. `days_between` may use `divisor` when the locked unit is not days.
- Metrics: `count`, `count_distinct`, `sum`, `average`, `median`, `min`, `max`, `ratio`, `average_of_population_counts`.
- Duplicate policy: `fail`, or `exclude_all_duplicate_keys`.
- `date_order`: `null`, `DMY`, or `MDY`.

Then tell the user, in plain language:

1. Save the filled script as `locked_calc.py`.
2. Where to put the input file, and which sheet to use.
3. The exact command, for example `python3 locked_calc.py --input INPUT.xlsx --sheet SHEET_NAME --output calc_output`.
4. Which output files appear: `results.csv`, `included.csv`, `excluded.csv`, and `reconciliation.json`.
5. That Step 3 checks come before any chart.

If the user later changes a lock, update the locked-rules block and `LOCKED_RULES` together. Do not keep the old method as a second path. Do not edit the engine.

## Step 3 — Tell the user what to check for this calculation

Checks are done in the spreadsheet, or by reconciling figures the script prints. Do not ask whether the answer "looks right". Do not chart until the checks pass.

Always include these four:

1. **COUNT** — count the included rows, overall and per group if the result is grouped. It must match the script.
2. **SUM** — sum the included measure, or the derived field the formula defines. It must match the script. If the metric is a count, the SUM check is the count of included rows. If the metric is a ratio, check the numerator and the denominator separately, then the ratio.
3. **Hand-check 3 rows** — recompute each row from the locked formula, and confirm inclusion and group.
4. **Record the columns and formula** — write which columns and which exact formula produced each summary number. Every summary number must be traceable to cells. If it is not, delete it.

Then add checks that follow from the locked rules for this calculation, for example:

- Period or cutoff boundaries, including entry on the cutoff and exit on the cutoff.
- Unit conversion, and unknown units excluded and counted.
- Group labels, blanks, and synonyms only if a mapping was locked.
- Duplicate-key behaviour matches the lock.
- Excluded rows by reason reconcile to total rows minus included rows.
- Unparsed dates were excluded, not guessed.
- A missing measure was not treated as zero.

If there are no data rows, COUNT, SUM, and the 3-row hand-check are not applicable. Confirm only that the script did not fabricate results.

## What the template does and does not stabilise

The template fixes the program structure, the allowed operations, the output files, and the header-only behaviour. The same filled `LOCKED_RULES` and the same input produce the same outputs when the engine is copied unchanged.

It does not make the whole skill deterministic. The wording of the confirmation questions can still vary, and the values written into `LOCKED_RULES` can still vary if the confirmed rules are interpreted differently. A text skill also cannot force every platform to copy the template exactly. The comparison step is there to catch that.

## Example — calculate X, headers only

User: "I want a script to calculate X."

Columns only, no data rows:

`record_id, group, status, start_date, end_date, value, unit`

Step 1 candidate mapping, to confirm:

- Record key: `record_id`, stored as text
- Group: `group`
- Status: `status`
- Dates: `start_date`, `end_date`
- Measure: `value`
- Unit: `unit`

Ask at least:

1. What should X measure: a count, a sum, an average, a ratio, or a duration?
2. What as-of date, cutoff, or period applies?
3. Is this a snapshot on that date, or events during the period?
4. Does a start on the cutoff count in? Does an end on the cutoff count out?
5. Which status values are included?
6. If `unit` differs across rows, what conversion is locked, and what happens when `unit` is blank?
7. Group by the raw `group` text, or by a locked label map?
8. If `record_id` is duplicated, fail or exclude every row with that key?
9. What output is wanted?

Wait for confirmation. With headers only, totals are not available.

Step 2, after confirmation: copy the template, fill only `LOCKED_RULES`, and say how to set the input, sheet, and output folder, how to run it, and where the output is written.

Step 3: COUNT included rows; SUM the locked measure, or check the numerator and denominator if X is a ratio; hand-check 3 included rows for inclusion, group, and any unit or duration rule; write down the columns and formula; reconcile excluded rows by reason. No chart until these pass. If there are still no data rows, those numeric checks are not applicable.

## Fixed script template

```python
#!/usr/bin/env python3
"""Fixed calculation engine. Copy this file unchanged.
Fill only LOCKED_RULES, and only from rules the user has confirmed.
Do not add functions, rename outputs, or change how a metric is computed.
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

# BEGIN LOCKED_RULES
# Replace this block only. Leave every key that does not apply as shown.
LOCKED_RULES = {
    "input_path": "INPUT_PATH",
    "sheet": "SHEET_NAME",
    "output_dir": "calc_output",
    "as_of": None,
    "period_start": None,
    "period_end": None,
    "required_columns": [],
    "text_columns": [],
    "date_order": None,
    "duplicate_key": None,
    "duplicate_policy": "fail",
    "derived": [],
    "populations": {
        "included": []
    },
    "group_by": [],
    "group_map": {},
    "metrics": [
        {"name": "row_count", "op": "count", "population": "included"}
    ],
}
# END LOCKED_RULES

EXCEL_EPOCH = datetime(1899, 12, 30)
BLANK_TOKENS = {"", "-", "n/a", "na", "null", "none", "#n/a"}


class CalcError(Exception):
    pass


def is_blank(value):
    if value is None:
        return True
    if isinstance(value, str) and value.strip().lower() in BLANK_TOKENS:
        return True
    return False


def as_text(value):
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def parse_number(value):
    if is_blank(value) or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(",", "")
    if text.lower() in BLANK_TOKENS:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def parse_iso_date(text):
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None


def parse_date(value, date_order):
    if is_blank(value):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        try:
            return (EXCEL_EPOCH + timedelta(days=float(value))).date()
        except OverflowError:
            return None
    text = str(value).strip()
    iso = parse_iso_date(text[:10]) if len(text) >= 10 and text[4] == "-" else None
    if iso:
        return iso
    if "/" in text or "-" in text:
        sep = "/" if "/" in text else "-"
        parts = text.split(sep)
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            if date_order not in ("DMY", "MDY"):
                return None
            a, b, c = (int(p) for p in parts)
            if len(parts[2]) == 4:
                year = c
                day, month = (a, b) if date_order == "DMY" else (b, a)
            elif len(parts[0]) == 4:
                year = a
                month, day = (b, c) if date_order == "DMY" else (c, b)
            else:
                return None
            try:
                return date(year, month, day)
            except ValueError:
                return None
    return None


def resolve_date_token(token, rules):
    if token in ("as_of", "period_start", "period_end"):
        raw = rules.get(token)
        if not raw:
            raise CalcError(f"Rule {token} is required by a date condition but is empty.")
        parsed = parse_iso_date(str(raw))
        if not parsed:
            raise CalcError(f"Rule {token} must be YYYY-MM-DD.")
        return parsed
    parsed = parse_iso_date(str(token))
    if not parsed:
        raise CalcError(f"Date value {token!r} must be YYYY-MM-DD or a locked date token.")
    return parsed


def read_table(path, sheet_name, text_columns):
    path = Path(path)
    if not path.exists():
        raise CalcError(f"Input file not found: {path}")
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.reader(fh))
        if not rows:
            raise CalcError("Input CSV has no header row.")
        headers = [as_text(h) for h in rows[0]]
        data = rows[1:]
    elif path.suffix.lower() in {".xlsx", ".xlsm"}:
        try:
            import openpyxl
        except ImportError as exc:
            raise CalcError("openpyxl is required to read Excel files.") from exc
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        if sheet_name not in wb.sheetnames:
            raise CalcError(f"Sheet {sheet_name!r} not found. Sheets: {', '.join(wb.sheetnames)}")
        ws = wb[sheet_name]
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            raise CalcError("Input sheet has no header row.")
        headers = [as_text(h) for h in rows[0]]
        data = [list(r) for r in rows[1:]]
    else:
        raise CalcError("Input must be .csv, .xlsx, or .xlsm.")

    if len(headers) != len(set(headers)):
        raise CalcError("Duplicate header names. Stop and ask which column to use.")
    records = []
    for raw in data:
        if raw is None or all(is_blank(v) for v in raw):
            continue
        rec = {}
        for i, header in enumerate(headers):
            value = raw[i] if i < len(raw) else None
            if header in text_columns and not is_blank(value):
                value = as_text(value)
            rec[header] = value
        records.append(rec)
    return headers, records


def condition_columns(conditions):
    cols = []
    for cond in conditions:
        if "column" in cond:
            cols.append(cond["column"])
        if cond.get("other_column"):
            cols.append(cond["other_column"])
    return cols


def derived_columns(derived):
    cols = []
    for item in derived:
        for key in ("column", "map_column", "start", "end"):
            value = item.get(key)
            if value and value not in ("as_of", "period_start", "period_end"):
                cols.append(value)
    return cols


def check_required(headers, rules):
    needed = list(rules.get("required_columns") or [])
    if rules.get("duplicate_key"):
        needed.append(rules["duplicate_key"])
    needed.extend(rules.get("group_by") or [])
    needed.extend(derived_columns(rules.get("derived") or []))
    for conditions in (rules.get("populations") or {}).values():
        needed.extend(condition_columns(conditions))
    derived_names = {item.get("name") for item in rules.get("derived") or []}
    for metric in rules.get("metrics") or []:
        if metric.get("column") and metric.get("column") not in derived_names:
            needed.append(metric["column"])
        for side in ("numerator", "denominator"):
            col = (metric.get(side) or {}).get("column")
            if col and col not in derived_names:
                needed.append(col)
    missing = [name for name in dict.fromkeys(needed) if name not in headers]
    if missing:
        raise CalcError("Missing required columns: " + ", ".join(missing))


def apply_derived(records, rules):
    date_order = rules.get("date_order")
    for item in rules.get("derived") or []:
        name = item["name"]
        op = item["op"]
        for rec in records:
            rec["_derived_fail_" + name] = None
            if op == "copy":
                rec[name] = rec.get(item["column"])
            elif op in ("multiply_by_map", "divide_by_map"):
                number = parse_number(rec.get(item["column"]))
                key = as_text(rec.get(item["map_column"]))
                mapping = item.get("map") or {}
                if number is None or key not in mapping:
                    rec[name] = None
                    rec["_derived_fail_" + name] = "unknown_unit_or_value"
                else:
                    factor = float(mapping[key])
                    if op == "divide_by_map":
                        if factor == 0:
                            rec[name] = None
                            rec["_derived_fail_" + name] = "zero_factor"
                        else:
                            rec[name] = number / factor
                    else:
                        rec[name] = number * factor
            elif op == "days_between":
                start = parse_date(rec.get(item["start"]), date_order) if item["start"] not in ("as_of", "period_start", "period_end") else resolve_date_token(item["start"], rules)
                end_key = item["end"]
                if end_key in ("as_of", "period_start", "period_end"):
                    end = resolve_date_token(end_key, rules)
                else:
                    end = parse_date(rec.get(end_key), date_order)
                if start is None or end is None:
                    rec[name] = None
                    rec["_derived_fail_" + name] = "unparsed_or_missing_date"
                else:
                    days = (end - start).days
                    divisor = item.get("divisor")
                    rec[name] = days / float(divisor) if divisor else days
            else:
                raise CalcError(f"Unsupported derived operation: {op}")


def compare_dates(left, op, right):
    if op == "on_or_before":
        return left <= right
    if op == "before":
        return left < right
    if op == "on_or_after":
        return left >= right
    if op == "after":
        return left > right
    if op == "on":
        return left == right
    raise CalcError(f"Unsupported date comparison: {op}")


def eval_condition(rec, cond, rules):
    op = cond["op"]
    column = cond.get("column")
    value = rec.get(column) if column else None
    if op == "blank":
        return is_blank(value), "blank"
    if op == "not_blank":
        return (not is_blank(value)), "blank"
    if op in ("eq", "ne", "in", "not_in"):
        text = as_text(value)
        if op == "eq":
            ok = text == as_text(cond.get("value"))
        elif op == "ne":
            ok = text != as_text(cond.get("value"))
        elif op == "in":
            ok = text in [as_text(v) for v in cond.get("values") or []]
        else:
            ok = text not in [as_text(v) for v in cond.get("values") or []]
        return ok, f"{column} {op}"
    if op in ("gt", "ge", "lt", "le"):
        number = parse_number(value)
        target = parse_number(cond.get("value"))
        if number is None or target is None:
            return False, f"{column} not numeric"
        if op == "gt":
            return number > target, f"{column} {op}"
        if op == "ge":
            return number >= target, f"{column} {op}"
        if op == "lt":
            return number < target, f"{column} {op}"
        return number <= target, f"{column} {op}"
    if op in ("on_or_before", "before", "on_or_after", "after", "on", "blank_or_after", "blank_or_on_or_after"):
        if op.startswith("blank_or_") and is_blank(value):
            return True, f"{column} blank"
        parsed = parse_date(value, rules.get("date_order"))
        if parsed is None:
            return False, f"{column} missing or unparsed date"
        target = resolve_date_token(cond.get("value"), rules)
        base = op.replace("blank_or_", "")
        return compare_dates(parsed, base, target), f"{column} {op}"
    raise CalcError(f"Unsupported condition: {op}")


def row_in_population(rec, conditions, rules):
    reasons = []
    for cond in conditions:
        ok, reason = eval_condition(rec, cond, rules)
        if not ok:
            reasons.append(reason)
    return (not reasons), reasons


def duplicate_groups(records, key):
    counts = {}
    for rec in records:
        ident = as_text(rec.get(key))
        counts[ident] = counts.get(ident, 0) + 1
    return {ident for ident, n in counts.items() if ident and n > 1}


def group_value(rec, rules):
    parts = []
    mapping = rules.get("group_map") or {}
    for col in rules.get("group_by") or []:
        raw = as_text(rec.get(col))
        if raw in mapping:
            raw = mapping[raw]
        parts.append(raw if raw else "(blank)")
    return " | ".join(parts) if parts else "(all)"


def metric_value(rows, metric, populations_rows):
    op = metric["op"]
    if op == "count":
        return len(rows), len(rows)
    if op == "count_distinct":
        values = {as_text(r.get(metric["column"])) for r in rows if not is_blank(r.get(metric["column"]))}
        return len(values), len(rows)
    numbers = []
    if op in ("sum", "average", "median", "min", "max"):
        for row in rows:
            number = parse_number(row.get(metric["column"]))
            if number is None:
                continue
            numbers.append(number)
        if op == "sum":
            if not numbers:
                return None, 0
            return sum(numbers), len(numbers)
        if not numbers:
            return None, 0
        if op == "average":
            return sum(numbers) / len(numbers), len(numbers)
        if op == "median":
            ordered = sorted(numbers)
            mid = len(ordered) // 2
            if len(ordered) % 2:
                return ordered[mid], len(numbers)
            return (ordered[mid - 1] + ordered[mid]) / 2, len(numbers)
        if op == "min":
            return min(numbers), len(numbers)
        return max(numbers), len(numbers)
    if op == "ratio":
        num = metric["numerator"]
        den = metric["denominator"]
        n_rows = populations_rows[num["population"]]
        d_rows = populations_rows[den["population"]]
        n_val, _ = metric_value(n_rows, {"op": num.get("op", "count"), "column": num.get("column")}, populations_rows)
        d_val, _ = metric_value(d_rows, {"op": den.get("op", "count"), "column": den.get("column")}, populations_rows)
        if d_val in (None, 0):
            return None, len(d_rows)
        return n_val / d_val, len(d_rows)
    if op == "average_of_population_counts":
        names = metric.get("populations") or []
        if not names:
            raise CalcError("average_of_population_counts needs populations.")
        counts = [len(populations_rows[name]) for name in names]
        return sum(counts) / len(counts), sum(counts)
    raise CalcError(f"Unsupported metric operation: {op}")


def write_csv(path, fieldnames, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def run(rules):
    headers, records = read_table(rules["input_path"], rules.get("sheet") or "", rules.get("text_columns") or [])
    check_required(headers, rules)
    out = Path(rules.get("output_dir") or "calc_output")
    out.mkdir(parents=True, exist_ok=True)

    if not records:
        summary = {
            "status": "not_available",
            "reason": "header_only_or_no_data_rows",
            "data_rows": 0,
            "metrics": [],
        }
        (out / "reconciliation.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        write_csv(out / "results.csv", ["group", "metric", "value", "n", "status"], [])
        write_csv(out / "included.csv", headers, [])
        write_csv(out / "excluded.csv", headers + ["exclusion_reason"], [])
        return summary

    apply_derived(records, rules)

    key = rules.get("duplicate_key")
    policy = rules.get("duplicate_policy") or "fail"
    dupes = duplicate_groups(records, key) if key else set()
    if dupes and policy == "fail":
        raise CalcError(
            "Duplicate keys remain and duplicate_policy is fail: "
            + ", ".join(sorted(dupes)[:20])
        )

    populations = rules.get("populations") or {"included": []}
    pop_rows = {name: [] for name in populations}
    excluded = []
    included_any = []

    for index, rec in enumerate(records, start=2):
        ident = as_text(rec.get(key)) if key else ""
        duplicate_hit = bool(key and ident in dupes)
        if duplicate_hit and policy == "exclude_all_duplicate_keys":
            excluded.append({**rec, "source_row": index, "exclusion_reason": "duplicate_key"})
            continue
        matched = False
        reasons = []
        for name, conditions in populations.items():
            ok, why = row_in_population(rec, conditions, rules)
            if ok:
                pop_rows[name].append(rec)
                matched = True
            else:
                reasons.append(name + ": " + "; ".join(why))
        rec["source_row"] = index
        rec["group"] = group_value(rec, rules)
        if matched:
            included_any.append(rec)
        else:
            excluded.append({**rec, "exclusion_reason": " | ".join(reasons)})

    groups = sorted({group_value(rec, rules) for rec in included_any}) or ["(all)"]
    if not rules.get("group_by"):
        groups = ["(all)"]

    result_rows = []
    for metric in rules.get("metrics") or []:
        op = metric["op"]
        if op in ("ratio", "average_of_population_counts") or not rules.get("group_by"):
            value, n = metric_value(
                pop_rows.get(metric.get("population", "included"), included_any),
                metric,
                pop_rows,
            )
            result_rows.append({
                "group": "(all)",
                "metric": metric["name"],
                "value": "" if value is None else value,
                "n": n,
                "status": "ok" if value is not None else "not_available",
            })
            if rules.get("group_by") and op not in ("ratio", "average_of_population_counts"):
                pass
        if rules.get("group_by") and op not in ("ratio", "average_of_population_counts"):
            population = metric.get("population", "included")
            source = pop_rows.get(population, [])
            for group in sorted({group_value(rec, rules) for rec in source}):
                subset = [rec for rec in source if group_value(rec, rules) == group]
                value, n = metric_value(subset, metric, {k: [r for r in v if group_value(r, rules) == group] for k, v in pop_rows.items()})
                result_rows.append({
                    "group": group,
                    "metric": metric["name"],
                    "value": "" if value is None else value,
                    "n": n,
                    "status": "ok" if value is not None else "not_available",
                })

    write_csv(out / "results.csv", ["group", "metric", "value", "n", "status"], result_rows)
    include_fields = headers + [d["name"] for d in rules.get("derived") or []] + ["source_row", "group"]
    write_csv(out / "included.csv", include_fields, included_any)
    write_csv(out / "excluded.csv", include_fields + ["exclusion_reason"], excluded)

    reconciliation = {
        "status": "ok",
        "data_rows": len(records),
        "included_rows": len(included_any),
        "excluded_rows": len(excluded),
        "population_counts": {name: len(rows) for name, rows in pop_rows.items()},
        "duplicate_keys": sorted(dupes),
        "results": result_rows,
    }
    (out / "reconciliation.json").write_text(json.dumps(reconciliation, indent=2, default=str), encoding="utf-8")
    return reconciliation


def main():
    rules = dict(LOCKED_RULES)
    args = sys.argv[1:]
    if "--input" in args:
        rules["input_path"] = args[args.index("--input") + 1]
    if "--sheet" in args:
        rules["sheet"] = args[args.index("--sheet") + 1]
    if "--output" in args:
        rules["output_dir"] = args[args.index("--output") + 1]
    try:
        summary = run(rules)
    except CalcError as exc:
        print(f"STOPPED: {exc}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
```
