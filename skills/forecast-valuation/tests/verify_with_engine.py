#!/usr/bin/env python3
"""Developer check: open the workbook with independent tools and recalculate it.

This is NOT a runtime dependency of the plugin. It needs two packages that a
founder's machine does not have, so install them in a throwaway virtualenv:

    python3 -m venv /tmp/fv-venv && /tmp/fv-venv/bin/pip install openpyxl formulas
    /tmp/fv-venv/bin/python tests/verify_with_engine.py            # the bundled sample
    /tmp/fv-venv/bin/python tests/verify_with_engine.py A.json S.json

What it does:
  1. builds the workbook with the real command line;
  2. re-opens it with openpyxl: every formula must tokenise, every reference
     must land on a real cell of a real sheet, each case sheet may only read
     its own column of the Assumptions sheet, and annual rows must point at
     the monthly row with the matching label;
  3. recalculates every formula with the `formulas` package (an independent
     Excel formula engine) and compares each result with the cached value
     that build_model.py wrote;
  4. compares the recalculated headline numbers with tests/independent_model.py
     to the cent;
  5. changes several inputs in the saved file, recalculates again with the
     engine, and compares with the independent model run on the same changes.
     This proves the formulas are live and that the cached values are not
     doing the work.
"""

import copy
import json
import os
import re
import subprocess
import sys
import tempfile

import formulas
import openpyxl
from openpyxl.formula import Tokenizer
from openpyxl.utils import column_index_from_string, get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import independent_model  # noqa: E402

CENT = 0.005
CASE_COLUMN = {"Bear": "C", "Base": "D", "Bull": "E"}
REF = re.compile(r"^(?:(?:'([^']+)'|([A-Za-z0-9_.]+))!)?\$?([A-Z]{1,3})\$?(\d+)(?::\$?([A-Z]{1,3})\$?(\d+))?$")
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print("%s  %s%s" % ("ok  " if ok else "FAIL", name, (" :: " + str(detail)[:600]) if (detail and not ok) else ""))


def references(formula, here):
    """(sheet, column letter, row, is_range) for every cell a formula reads."""
    out = []
    for token in Tokenizer(formula).items:
        if token.type == "OPERAND" and token.subtype == "RANGE":
            m = REF.match(token.value)
            if not m:
                raise ValueError("Unreadable reference %r in %r" % (token.value, formula))
            sheet = m.group(1) or m.group(2) or here
            if m.group(5):
                for col in range(column_index_from_string(m.group(3)), column_index_from_string(m.group(5)) + 1):
                    for row in range(int(m.group(4)), int(m.group(6)) + 1):
                        out.append((sheet, get_column_letter(col), row, True))
            else:
                out.append((sheet, m.group(3), int(m.group(4)), False))
    return out


def structure_checks(path, data):
    wb = openpyxl.load_workbook(path)
    check("openpyxl opens the workbook: %d sheets" % len(wb.sheetnames), len(wb.sheetnames) == 10)
    formulas_seen, bad_parse, bad_ref, empty_ref, wrong_case = 0, [], [], [], []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if cell.data_type != "f":
                    continue
                formulas_seen += 1
                where = "%s!%s" % (ws.title, cell.coordinate)
                try:
                    refs = references(cell.value, ws.title)
                except Exception as exc:  # noqa: BLE001
                    bad_parse.append("%s: %s" % (where, exc))
                    continue
                for sheet, col, r, in_range in refs:
                    if sheet not in wb.sheetnames:
                        bad_ref.append("%s -> %s" % (where, sheet))
                        continue
                    target = wb[sheet]
                    if r > target.max_row or column_index_from_string(col) > target.max_column:
                        bad_ref.append("%s -> %s!%s%d is outside the sheet" % (where, sheet, col, r))
                    elif (not in_range and target["%s%d" % (col, r)].value is None
                          and '=""' not in cell.value and "ISNUMBER" not in cell.value):
                        empty_ref.append("%s -> %s!%s%d is empty" % (where, sheet, col, r))
                    # A case sheet reads only its own column of the Assumptions sheet (or column A, the labels).
                    if ws.title in CASE_COLUMN and sheet == "Assumptions" and col not in ("A", CASE_COLUMN[ws.title]):
                        wrong_case.append("%s reads Assumptions!%s%d" % (where, col, r))
                    if ws.title in CASE_COLUMN and sheet in CASE_COLUMN and sheet != ws.title:
                        wrong_case.append("%s reads the %s sheet" % (where, sheet))
                    if ws.title == "VC method" and sheet == "Assumptions" and col != cell.column_letter:
                        wrong_case.append("%s reads Assumptions!%s%d" % (where, col, r))
                    if ws.title == "Summary" and sheet in CASE_COLUMN and CASE_COLUMN[sheet] != cell.column_letter:
                        wrong_case.append("%s reads the %s sheet" % (where, sheet))
    check("every formula tokenises (%d formulas)" % formulas_seen, not bad_parse and formulas_seen > 4000, bad_parse[:3])
    check("every reference lands on a real sheet and inside its used area", not bad_ref, bad_ref[:3])
    check("no formula reads an empty cell without testing for it", not empty_ref, empty_ref[:3])
    check("each case reads only its own inputs and its own sheet", not wrong_case, wrong_case[:3])

    # Annual rows must point at the monthly row with the matching meaning.
    many = data["meta"]["unit_plural"]
    cap = many[:1].upper() + many[1:]
    pairs = {
        "%s at the year end" % cap: "%s at the end of the month" % cap, "New %s won" % many: "New %s won" % many,
        "Revenue": "Revenue", "Cost of sales": "Total cost of sales",
        "Gross profit": "Gross profit (revenue minus cost of sales)", "Operating costs": "Total operating costs",
        "Operating profit": "Operating profit (gross profit minus operating costs)",
        "Tax": "Tax (only once earlier losses are earned back)",
        "Free cash flow": "Free cash flow (operating profit minus tax)",
        "Investment received": "Investment received", "Cash at the year end": "Cash at the end of the month",
        "People being paid at the year end": "People being paid",
    }
    annual, wrong_rows, checked = wb["Annual"], [], 0
    block = None
    for row in annual.iter_rows(min_row=1):
        label = row[0].value
        if isinstance(label, str) and label.endswith(" case"):
            block = label[:-5]
        if label in pairs:
            for cell in row[2:5]:
                for sheet, col, r, _ in references(cell.value, "Annual"):
                    checked += 1
                    if sheet != block or wb[sheet]["A%d" % r].value != pairs[label]:
                        wrong_rows.append("Annual!%s (%s, %s case) reads %s!%s%d (%s)" % (
                            cell.coordinate, label, block, sheet, col, r, wb[sheet]["A%d" % r].value))
            for index, cell in enumerate(row[2:5]):
                cols = {col for _, col, _, _ in references(cell.value, "Annual")}
                first = get_column_letter(3 + 12 * index)
                last = get_column_letter(14 + 12 * index)
                if not cols <= {get_column_letter(c) for c in range(3 + 12 * index, 15 + 12 * index)} or last not in cols:
                    wrong_rows.append("Annual!%s reads months outside %s to %s" % (cell.coordinate, first, last))
    check("annual rows read the right monthly rows, the right case and the right 12 months (%d references)"
          % checked, not wrong_rows and checked > 900, wrong_rows[:3])
    styles = {wb["Assumptions"]["D8"].font.color.rgb, wb["Base"]["C12"].font.color.rgb}
    check("inputs and formulas are styled differently", len(styles) == 2)
    check("panes are frozen on the monthly sheets", wb["Base"].freeze_panes == "C7")
    return wb


def engine_values(path):
    """Recalculate with the `formulas` package. Returns {(sheet upper, coordinate): value}."""
    model = formulas.ExcelModel().loads(path).finish()
    solution = model.calculate()
    out = {}
    for key, ranges in solution.items():
        m = re.match(r"^'\[[^\]]+\]([^']+)'!([A-Z]+\d+)$", key)
        if not m:
            continue
        value = ranges.value[0][0]
        if hasattr(value, "item"):
            value = value.item()
        out[(m.group(1), m.group(2))] = value
    return out


def plain(value):
    if value is None or str(value) in ("empty", ""):
        return ""
    return value


def close(a, b, tolerance):
    a, b = plain(a), plain(b)
    if isinstance(a, bool) or isinstance(b, bool) or isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(float(a) - float(b)) <= tolerance


def compare_with_cache(path, engine):
    cached = openpyxl.load_workbook(path, data_only=True)
    live = openpyxl.load_workbook(path)
    wrong, compared = [], 0
    for ws in live.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if cell.data_type != "f":
                    continue
                compared += 1
                want = cached[ws.title][cell.coordinate].value
                got = engine.get((ws.title.upper(), cell.coordinate))
                if not close(got, want, 1e-6 * max(1.0, abs(want) if isinstance(want, (int, float)) else 1.0)):
                    wrong.append("%s!%s engine %r, cached %r" % (ws.title, cell.coordinate, got, want))
    check("independent engine agrees with every cached value (%d formula cells)" % compared,
          not wrong and compared > 4000, wrong[:5])


def compare_with_independent(engine, cells, data, label):
    expected = independent_model.run(data)
    wrong = []
    for name, want in expected.items():
        sheet, coordinate = cells[name].split("!")
        got = engine.get((sheet.upper(), coordinate))
        if not close(got, want, CENT):
            wrong.append("%s (%s): engine %r, independent %r" % (name, cells[name], got, want))
    check("%s: engine results equal the independent model to the cent (%d numbers)" % (label, len(expected)),
          not wrong, wrong[:5])
    return expected


def find_row(ws, label):
    for row in ws.iter_rows(min_col=1, max_col=1):
        if row[0].value == label:
            return row[0].row
    raise KeyError(label)


def main():
    sample = os.path.join(SKILL, "assets", "sample-assumptions.json")
    sources = os.path.join(SKILL, "assets", "sample-sources.json")
    if len(sys.argv) == 3:
        sample, sources = sys.argv[1], sys.argv[2]
    with open(sample, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "model.xlsx")
        done = subprocess.run([sys.executable, os.path.join(SKILL, "scripts", "build_model.py"), sample,
                               "--sources", sources, "--out", path], capture_output=True, text=True)
        check("build_model.py runs from the command line", done.returncode == 0, done.stdout + done.stderr)
        with open(os.path.join(tmp, "model-summary.json"), "r", encoding="utf-8") as handle:
            summary = json.load(handle)
        wb = structure_checks(path, data)
        print("recalculating with the formulas package (about a minute)...")
        engine = engine_values(path)
        compare_with_cache(path, engine)
        expected = compare_with_independent(engine, summary["cells"], data, "as built")
        for name in ("base.dcf_equity", "base.vc_pre_money", "base.comps_equity", "base.break_even_month",
                     "base.runway_months", "bear.total_revenue", "base.total_revenue", "bull.total_revenue"):
            print("      %-24s %s" % (name, expected[name] if isinstance(expected[name], str)
                                      else "{:,.2f}".format(expected[name])))

        # Change inputs in the saved file, then recalculate with the engine.
        changed = copy.deepcopy(data)
        ws = wb["Assumptions"]

        def set_input(group, key, case, value, sheet_value=None):
            entry = changed[group][key]
            if isinstance(entry["value"], dict):
                entry["value"][case] = value
            else:                       # typed once in the Base column: Bear and Bull copy it
                assert case == "base", "%s is typed once, in the Base column" % key
                entry["value"] = value
            row = find_row(ws, entry["label"])
            ws["%s%d" % (CASE_COLUMN[case.capitalize()], row)].value = value if sheet_value is None else sheet_value

        set_input("drivers", "price_per_customer", "base", 345.5)
        set_input("drivers", "monthly_churn", "bear", 14, 0.14)
        set_input("drivers", "new_customers_per_month_y2", "bull", 7.25)
        set_input("drivers", "starting_cash", "base", 1200)        # tight cash: runway and funding gap must move
        set_input("drivers", "round_month", "base", 20)
        set_input("drivers", "tax_rate", "base", 30, 0.30)          # typed once: changes all three cases
        set_input("valuation", "discount_rate", "base", 42, 0.42)
        set_input("valuation", "exit_year", "base", 4)
        set_input("valuation", "comps_revenue_year", "base", 3)
        first = find_row(ws, changed["comparables"][0]["name"])
        ws["C%d" % first].value = 3.3
        changed["comparables"][0]["multiple"] = 3.3
        changed_path = os.path.join(tmp, "changed.xlsx")
        wb.save(changed_path)
        print("recalculating the changed workbook...")
        engine2 = engine_values(changed_path)
        after = compare_with_independent(engine2, summary["cells"], changed, "after changing 10 inputs in the file")
        moved = [n for n in ("base.dcf_equity", "base.vc_pre_money", "base.comps_equity", "base.runway_months",
                             "bear.total_revenue", "bull.total_revenue")
                 if after[n] != expected[n]]
        check("the changes moved the results (formulas are live under the engine)", len(moved) >= 5, moved)

        # Remove comparables in the file: the method must switch itself off.
        for row in range(first, first + len(data["comparables"])):
            ws["C%d" % row].value = None
        none_path = os.path.join(tmp, "no-comps.xlsx")
        wb.save(none_path)
        print("recalculating with the comparables deleted...")
        engine3 = engine_values(none_path)
        sheet, coordinate = summary["cells"]["base.comps_equity"].split("!")
        status_sheet, status_cell = summary["cells"]["comps.status"].split("!")
        check("deleting the comparables in the file turns the method off",
              engine3.get((sheet.upper(), coordinate)) == "n/a"
              and engine3.get((status_sheet.upper(), status_cell)) == "Not enough public comparables",
              (engine3.get((sheet.upper(), coordinate)), engine3.get((status_sheet.upper(), status_cell))))
    print("%s: %d of %d checks passed" % ("engine verification passed" if all(results) else
                                          "engine verification FAILED", sum(results), len(results)))
    return 0 if all(results) else 2


if __name__ == "__main__":
    sys.exit(main())
