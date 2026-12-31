#!/usr/bin/env python3
"""Accelerator Agent, stage 6: build the forecast and valuation workbook.

Turns `assumptions.json` into `model.xlsx`: a live spreadsheet model with
bear, base and bull forecasts for 36 months and three valuations (DCF, the
VC method and comparables). Every number in the workbook is either an input
on the Assumptions sheet or a formula that leads back to one.

Standard library only. Python 3.8 or newer. The .xlsx file is written
directly as a zip of XML parts. Every formula is also evaluated here, by a
small formula engine, so the file carries a cached value for each formula
cell and shows numbers in viewers that do not recalculate.

Usage:
  build_model.py ASSUMPTIONS.json [--out model.xlsx] [--summary model-summary.json]
                 [--sources sources.json] [--state state.json]
  build_model.py --check ASSUMPTIONS.json     validate the inputs only
  build_model.py --verify model.xlsx          re-open a workbook and re-check it
  build_model.py --self-test                  build the bundled sample and check it

Exit codes: 0 ok, 1 a problem the caller can fix (printed as `error:` lines),
2 a failed self-test or verification.
"""

import argparse
import copy
import datetime as _dt
import json
import math
import os
import re
import sys
import tempfile
import zipfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

SCHEMA_VERSION = 1
MONTHS = 36
YEARS = 3
DCF_YEARS = 5
SCENARIOS = ("bear", "base", "bull")
SCEN_COL = {"bear": 3, "base": 4, "bull": 5}          # columns C, D, E
SCEN_SHEET = {"bear": "Bear", "base": "Base", "bull": "Bull"}
BASES = ("founder", "source", "agent_assumption")
BASIS_TEXT = {"founder": "Founder", "source": "Source", "agent_assumption": "Agent assumption"}
NOT_ENOUGH = "Not enough public comparables"
ENOUGH = "Enough comparables to show the method"
NA = "n/a"
SHEET_ORDER = ("Read me", "Summary", "Assumptions", "Bear", "Base", "Bull",
               "Annual", "DCF", "VC method", "Comparables")
FIRST_MONTH_COL = 3                                   # column C
LAST_MONTH_COL = FIRST_MONTH_COL + MONTHS - 1         # column AL
BEAR_GAP_WARN = 0.75   # warn when bear year-3 revenue is above this share of base

# key: (unit, lowest, highest, whole number, default label). In labels, {unit}
# and {units} become the founder's own word for a customer ("client", "order").
DRIVERS = {
    "starting_cash": ("currency", 0, None, False, "Cash in the bank at the start"),
    "starting_customers": ("customers", 0, None, False, "{Units} already paying at the start"),
    "launch_month": ("month_number", 1, MONTHS, True, "Month the first sales start"),
    "new_customers_per_month_y1": ("customers_per_month", 0, None, False, "New {units} won each month, year 1"),
    "new_customers_per_month_y2": ("customers_per_month", 0, None, False, "New {units} won each month, year 2"),
    "new_customers_per_month_y3": ("customers_per_month", 0, None, False, "New {units} won each month, year 3"),
    "monthly_churn": ("percent_per_month", 0, 100, False, "Share of {units} lost each month (churn)"),
    "price_per_customer": ("currency_per_customer_per_month", 0, None, False, "Price per {unit} per month"),
    "annual_price_increase": ("percent_per_year", -50, 100, False, "Price increase each year"),
    "variable_cost_per_customer": ("currency_per_customer_per_month", 0, None, False,
                                   "Cost to serve one {unit} for a month"),
    "cost_of_sales_pct": ("percent_of_revenue", 0, 100, False, "Fees and other costs that scale with revenue"),
    "cac": ("currency_per_new_customer", 0, None, False, "Marketing and sales cost to win one new {unit}"),
    "annual_cost_increase": ("percent_per_year", -50, 200, False,
                             "Cost increase each year (serving cost, running costs and pay)"),
    "tax_rate": ("percent", 0, 60, False, "Tax on profit"),
    "round_amount": ("currency", 0, None, False, "Investment you plan to raise in this round"),
    "round_month": ("month_number", 0, MONTHS, True, "Month the investment arrives (0 = it does not arrive)"),
    "debt": ("currency", 0, None, False, "Loans owed at the start"),
}
VALUATION = {
    "discount_rate": ("percent_per_year", 1, 200, False,
                      "Discount rate: the yearly return an investor needs for early-stage risk"),
    "terminal_growth": ("percent_per_year", -5, 10, False, "Growth for ever after year 5 (terminal growth)"),
    "revenue_growth_y4": ("percent_per_year", -100, 500, False, "Revenue growth in year 4"),
    "revenue_growth_y5": ("percent_per_year", -100, 500, False, "Revenue growth in year 5"),
    "sensitivity_step_rate": ("percentage_points", 0.01, 50, False, "Sensitivity table: step for the discount rate"),
    "sensitivity_step_growth": ("percentage_points", 0.01, 10, False,
                                "Sensitivity table: step for terminal growth"),
    "exit_year": ("year_number", 1, DCF_YEARS, True, "Year the investor expects to sell (exit year, 1 to 5)"),
    "exit_revenue_multiple": ("multiple", 0, None, False, "Company value at exit as a multiple of that year's revenue"),
    "target_return_multiple": ("multiple", 0.01, None, False,
                               "Return the investor needs, as a multiple of their money"),
    "future_dilution": ("percent", 0, 99, False, "Share of the company sold in later rounds before exit"),
    "comps_revenue_year": ("year_number", 1, DCF_YEARS, True, "Forecast year the comparables multiple is applied to"),
    "comps_discount": ("percent", 0, 99, False, "Discount for being small and private"),
    "min_comparables": ("count", 1, 50, True, "Fewest comparables needed to show the method"),
}
ASSUMPTION_SECTIONS = (
    ("Starting point", ("starting_cash", "starting_customers", "launch_month")),
    ("{Units} and price", ("new_customers_per_month_y1", "new_customers_per_month_y2",
                           "new_customers_per_month_y3", "monthly_churn", "price_per_customer",
                           "annual_price_increase")),
    ("Cost of sales", ("variable_cost_per_customer", "cost_of_sales_pct")),
    ("Growth spending, cost increases and tax", ("cac", "annual_cost_increase", "tax_rate")),
    ("Running costs (paid every month from the first month shown)", "running_costs"),
    ("One-off costs (paid once)", "one_off_costs"),
    ("Team and pay", "team"),
    ("Funding", ("round_amount", "round_month", "debt")),
    ("Valuation: discounted cash flow (DCF)", ("discount_rate", "terminal_growth", "revenue_growth_y4",
                                                 "revenue_growth_y5", "sensitivity_step_rate",
                                                 "sensitivity_step_growth")),
    ("Valuation: VC method", ("exit_year", "exit_revenue_multiple", "target_return_multiple",
                              "future_dilution")),
    ("Valuation: comparables", ("comps_revenue_year", "comps_discount", "min_comparables")),
)
PERCENT_UNITS = ("percent", "percent_per_month", "percent_per_year", "percent_of_revenue", "percentage_points")
LINE_GROUPS = {
    # json key: (first field, its unit, second field, its unit, second-row label)
    "running_costs": ("amount", "currency_per_month", "start_month", "month_number",
                      "     first month paid (0 = not in this case)"),
    "one_off_costs": ("amount", "currency", "month", "month_number",
                      "     month paid (0 = not in this case)"),
    "team": ("monthly_cost", "currency_per_month", "start_month", "month_number",
             "     first month paid (0 = not in this case)"),
}


class InputError(Exception):
    """A problem with the inputs that the caller can fix."""

    def __init__(self, problems):
        Exception.__init__(self, "\n".join(problems))
        self.problems = list(problems)


# ------------------------------------------------------------------ helpers

def col_letter(col):
    out = ""
    while col:
        col, rem = divmod(col - 1, 26)
        out = chr(65 + rem) + out
    return out


def col_number(letters):
    num = 0
    for ch in letters:
        num = num * 26 + ord(ch) - 64
    return num


def a1(row, col, abs_row=False, abs_col=False):
    return "%s%s%s%d" % ("$" if abs_col else "", col_letter(col), "$" if abs_row else "", row)


def quote_sheet(name):
    return "'%s'" % name if re.search(r"[^A-Za-z0-9_]", name) else name


def xref(sheet, row, col):
    """Absolute reference to a cell on another sheet."""
    return "%s!%s" % (quote_sheet(sheet), a1(row, col, True, True))


def xrange_(sheet, row1, col1, row2, col2):
    return "%s!%s:%s" % (quote_sheet(sheet), a1(row1, col1, True, True), a1(row2, col2, True, True))


def read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        raise InputError(["File not found: %s" % path])
    except json.JSONDecodeError as exc:
        raise InputError(["%s is not valid JSON: %s" % (path, exc)])


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def month_label(start, offset):
    year, month = int(start[:4]), int(start[5:7])
    index = (month - 1) + offset
    names = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
    return "%s %d" % (names[index % 12], year + index // 12)


# --------------------------------------------------------------- validation

def _scenario_values(raw, where, problems):
    """Return (bear, base, bull), split?) from a number or a per-scenario object."""
    if is_number(raw):
        return (raw, raw, raw), False
    if isinstance(raw, dict):
        if set(raw) != set(SCENARIOS) or not all(is_number(raw[s]) for s in SCENARIOS):
            problems.append("%s.value must be a number, or an object with numbers for bear, base and bull." % where)
            return (0, 0, 0), True
        return tuple(raw[s] for s in SCENARIOS), True
    problems.append("%s.value must be a number, or an object with numbers for bear, base and bull." % where)
    return (0, 0, 0), False


def _read_input(obj, where, unit, lo, hi, whole, label, sources, problems, warnings):
    if not isinstance(obj, dict):
        problems.append("%s must be an object with value, unit, label, basis, source_id and why." % where)
        return None
    raw_values, split = _scenario_values(obj.get("value"), where, problems)
    if obj.get("unit") != unit:
        problems.append("%s.unit must be %r (got %r)." % (where, unit, obj.get("unit")))
    basis = obj.get("basis")
    if basis not in BASES:
        problems.append("%s.basis must be one of: %s." % (where, ", ".join(BASES)))
    why = obj.get("why")
    if not isinstance(why, str) or len(why.strip()) < 8:
        problems.append("%s.why is required: one line that says where the number comes from." % where)
        why = ""
    if "\n" in (why or ""):
        problems.append("%s.why must be one line." % where)
    source_id = obj.get("source_id")
    if basis == "source":
        if not isinstance(source_id, str) or not source_id.strip():
            problems.append("%s has basis `source`, so it needs a source_id from sources.json." % where)
        elif sources is not None and source_id not in sources:
            problems.append("%s.source_id %s is not in sources.json." % (where, source_id))
    elif source_id not in (None, ""):
        problems.append("%s has a source_id but its basis is `%s`. Use basis `source`, or remove the id."
                        % (where, basis))
        source_id = None
    for scen, value in zip(SCENARIOS, raw_values):
        if lo is not None and value < lo:
            problems.append("%s (%s) is %s, below the lowest allowed value %s." % (where, scen, value, lo))
        if hi is not None and value > hi:
            problems.append("%s (%s) is %s, above the highest allowed value %s." % (where, scen, value, hi))
        if whole and value != int(value):
            problems.append("%s (%s) must be a whole number." % (where, scen))
        if unit in ("percent", "percent_per_year", "percent_of_revenue") and 0 < abs(value) < 1:
            warnings.append("%s (%s) is %s percent. Percent values are written as 5 for 5 percent, "
                            "not 0.05. Check this is what you mean." % (where, scen, value))
    if unit in PERCENT_UNITS:
        values = tuple(v / 100.0 for v in raw_values)
    else:
        values = tuple(float(v) if not whole else int(v) for v in raw_values)
    text = obj.get("label") if isinstance(obj.get("label"), str) and obj.get("label").strip() else label
    return {"label": text.strip(), "unit": unit, "values": values, "raw": raw_values, "split": split,
            "basis": basis, "source_id": source_id or None, "why": (why or "").strip()}


def load_sources(path):
    """Return {id: record} from a project's sources.json."""
    data = read_json(path)
    records = data.get("sources") if isinstance(data, dict) else None
    if not isinstance(records, list):
        raise InputError(["%s must be an object with a `sources` list." % path])
    out = {}
    for rec in records:
        if isinstance(rec, dict) and isinstance(rec.get("id"), str):
            out[rec["id"]] = rec
    return out


def validate(data, sources=None, capital=None):
    """Check assumptions against the schema. Returns (model, warnings) or raises InputError."""
    problems, warnings = [], []
    if not isinstance(data, dict):
        raise InputError(["assumptions.json must be a JSON object."])
    if data.get("schema_version") != SCHEMA_VERSION:
        problems.append("schema_version must be %d." % SCHEMA_VERSION)

    meta_in = data.get("meta") if isinstance(data.get("meta"), dict) else {}
    meta = {}
    for key in ("company", "one_liner", "currency", "unit_singular", "unit_plural", "start_month", "prepared"):
        value = meta_in.get(key)
        if not isinstance(value, str) or not value.strip():
            problems.append("meta.%s is required." % key)
            value = "?"
        meta[key] = value.strip()
    if not re.match(r"^\d{4}-(0[1-9]|1[0-2])$", meta["start_month"]):
        problems.append("meta.start_month must look like 2027-01.")
        meta["start_month"] = "2000-01"
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", meta["prepared"]):
        problems.append("meta.prepared must look like 2026-12-01.")
        meta["prepared"] = "2000-01-01"
    symbol = meta_in.get("currency_symbol")
    if not isinstance(symbol, str) or not symbol.strip():
        symbol = "$" if meta["currency"].upper() == "USD" else meta["currency"].upper() + " "
    if '"' in symbol or "\\" in symbol:
        problems.append("meta.currency_symbol cannot contain quotes or backslashes.")
        symbol = "$"
    meta["symbol"] = symbol
    for key in ("idea_slug", "country", "business_type"):
        meta[key] = meta_in.get(key) if isinstance(meta_in.get(key), str) else ""

    def words(text):
        return (text.replace("{Units}", meta["unit_plural"][:1].upper() + meta["unit_plural"][1:])
                .replace("{units}", meta["unit_plural"]).replace("{unit}", meta["unit_singular"]))

    scen_in = data.get("scenarios") if isinstance(data.get("scenarios"), dict) else {}
    stories = {}
    for scen in SCENARIOS:
        story = (scen_in.get(scen) or {}).get("story") if isinstance(scen_in.get(scen), dict) else None
        if not isinstance(story, str) or len(story.strip()) < 15:
            problems.append("scenarios.%s.story is required: one or two sentences on what happens in this case."
                            % scen)
            story = ""
        stories[scen] = " ".join(story.split())

    inputs = {}
    for group, spec in (("drivers", DRIVERS), ("valuation", VALUATION)):
        block = data.get(group) if isinstance(data.get(group), dict) else {}
        for key in sorted(set(block) - set(spec)):
            problems.append("%s.%s is not a known input. Known inputs: %s." % (group, key, ", ".join(spec)))
        for key, (unit, lo, hi, whole, label) in spec.items():
            if key not in block:
                problems.append("%s.%s is missing." % (group, key))
                continue
            item = _read_input(block[key], "%s.%s" % (group, key), unit, lo, hi, whole, words(label),
                               sources, problems, warnings)
            if item is not None:
                if not (isinstance(block[key].get("label"), str) and block[key]["label"].strip()):
                    problems.append("%s.%s.label is required." % (group, key))
                inputs[key] = item

    lines = {}
    for group, (f1, u1, f2, u2, _second) in LINE_GROUPS.items():
        entries = data.get(group, [])
        if not isinstance(entries, list):
            problems.append("%s must be a list." % group)
            entries = []
        out, seen = [], set()
        for i, entry in enumerate(entries):
            where = "%s[%d]" % (group, i)
            if not isinstance(entry, dict):
                problems.append("%s must be an object." % where)
                continue
            label = entry.get("label")
            if not isinstance(label, str) or not label.strip():
                problems.append("%s.label is required." % where)
                label = "?"
            if label in seen:
                problems.append("%s.label %r is used twice in %s." % (where, label, group))
            seen.add(label)
            first = _read_input(entry.get(f1), "%s.%s" % (where, f1), u1, 0, None, False, label.strip(),
                                sources, problems, warnings)
            second = _read_input(entry.get(f2), "%s.%s" % (where, f2), u2, 0, MONTHS, True, label.strip(),
                                 sources, problems, warnings)
            if first and second:
                first["label"] = label.strip()
                out.append({"label": label.strip(), "first": first, "second": second})
        lines[group] = out
    if len(lines["running_costs"]) + len(lines["one_off_costs"]) + len(lines["team"]) == 0:
        problems.append("The model needs at least one cost line in running_costs, one_off_costs or team.")

    comps = []
    comps_in = data.get("comparables", [])
    if not isinstance(comps_in, list):
        problems.append("comparables must be a list (it may be empty).")
        comps_in = []
    for i, comp in enumerate(comps_in):
        where = "comparables[%d]" % i
        if not isinstance(comp, dict):
            problems.append("%s must be an object." % where)
            continue
        for key in ("name", "kind", "as_of", "source_id"):
            if not isinstance(comp.get(key), str) or not comp[key].strip():
                problems.append("%s.%s is required. A comparable without a source is not allowed: "
                                "leave it out instead." % (where, key))
        if comp.get("kind") not in ("listed_company", "transaction", "sector_average"):
            problems.append("%s.kind must be listed_company, transaction or sector_average." % where)
        if comp.get("metric") != "ev_to_revenue":
            problems.append("%s.metric must be ev_to_revenue (company value divided by yearly revenue)." % where)
        if not is_number(comp.get("multiple")) or comp.get("multiple") <= 0:
            problems.append("%s.multiple must be a number above 0." % where)
        if sources is not None and isinstance(comp.get("source_id"), str) and comp["source_id"] not in sources:
            problems.append("%s.source_id %s is not in sources.json." % (where, comp["source_id"]))
        comps.append({"name": str(comp.get("name", "")).strip(), "kind": comp.get("kind", ""),
                      "multiple": comp.get("multiple"), "as_of": str(comp.get("as_of", "")).strip(),
                      "source_id": comp.get("source_id"), "note": " ".join(str(comp.get("note", "")).split())})

    if problems:
        raise InputError(problems)

    for scen_index, scen in enumerate(SCENARIOS):
        rate = inputs["discount_rate"]["values"][scen_index]
        growth = inputs["terminal_growth"]["values"][scen_index]
        if rate <= growth:
            problems.append("valuation.discount_rate (%s) must be above valuation.terminal_growth, or the "
                            "terminal value has no meaning." % scen)
        if rate < 0.25:
            warnings.append("valuation.discount_rate (%s) is %.0f percent. Published target returns for "
                            "venture investors start around 25 percent for late-stage companies and are "
                            "higher for start-ups (see references/valuation-methods.md). Say why this "
                            "company is safer, or raise it." % (scen, rate * 100))
        if growth > 0.05:
            warnings.append("valuation.terminal_growth (%s) is %.1f percent. No company grows faster than "
                            "the economy for ever. Keep it at or below long-run growth."
                            % (scen, growth * 100))
    base_rate = inputs["discount_rate"]["values"][1]
    base_growth = inputs["terminal_growth"]["values"][1]
    if (base_rate - 2 * inputs["sensitivity_step_rate"]["values"][1]
            <= base_growth + inputs["sensitivity_step_growth"]["values"][1]):
        problems.append("The sensitivity steps are too wide: the lowest discount rate in the table would be at "
                        "or below the highest terminal growth. Make the steps smaller.")
    if capital is not None and is_number(capital):
        split = inputs["starting_cash"]["split"]
        for scen_index, scen in enumerate(SCENARIOS if split else ("all cases",)):
            cash = inputs["starting_cash"]["values"][scen_index]
            if abs(cash - capital) > 0.005:
                warnings.append("drivers.starting_cash (%s) is %g but intake says the founder can put in %g. "
                                "The spend plan must match the founder's real capital." % (scen, cash, capital))
    by_basis = {b: 0 for b in BASES}
    for item in _all_inputs({"inputs": inputs, "lines": lines}):
        by_basis[item["basis"]] += 1
    if problems:
        raise InputError(problems)
    model = {"meta": meta, "stories": stories, "inputs": inputs, "lines": lines, "comps": comps,
             "sources": sources, "words": words, "by_basis": by_basis}
    return model, warnings


def _all_inputs(model):
    for item in model["inputs"].values():
        yield item
    for group in LINE_GROUPS:
        for line in model["lines"][group]:
            yield line["first"]
            yield line["second"]


# ------------------------------------------------------------ formula engine

class XlError(Exception):
    """A spreadsheet error value such as #DIV/0!."""


_TOKEN = re.compile(r"""\s*(?:
      (?P<num>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)
    | (?P<str>"(?:[^"]|"")*")
    | (?P<ref>(?:(?:'[^']+'|[A-Za-z_][A-Za-z0-9_.]*)!)?\$?[A-Z]{1,3}\$?\d+(?::\$?[A-Z]{1,3}\$?\d+)?)
    | (?P<name>[A-Z][A-Z0-9.]*)
    | (?P<op><=|>=|<>|[-+*/^&=<>(),])
    )""", re.X)
_REF = re.compile(r"^(?:(?P<sheet>'[^']+'|[A-Za-z_][A-Za-z0-9_.]*)!)?\$?(?P<c1>[A-Z]{1,3})\$?(?P<r1>\d+)"
                  r"(?::\$?(?P<c2>[A-Z]{1,3})\$?(?P<r2>\d+))?$")
FUNCTIONS = ("SUM", "IF", "AND", "OR", "MAX", "MIN", "INDEX", "MATCH", "MEDIAN", "COUNT", "ISNUMBER",
             "NPV", "ROUND", "ABS")


def tokenize(formula):
    tokens, pos = [], 0
    while pos < len(formula):
        match = _TOKEN.match(formula, pos)
        if not match or match.end() == pos:
            if formula[pos:].strip() == "":
                break
            raise ValueError("Cannot read formula at %r in %r" % (formula[pos:pos + 12], formula))
        pos = match.end()
        tokens.append((match.lastgroup, match.group(match.lastgroup)))
    return tokens


def parse_formula(formula):
    """Parse a formula (without the leading =) into a small syntax tree."""
    tokens = tokenize(formula)
    pos = [0]

    def peek():
        return tokens[pos[0]] if pos[0] < len(tokens) else (None, None)

    def take(kind=None, text=None):
        tok = peek()
        if tok[0] is None or (kind and tok[0] != kind) or (text and tok[1] != text):
            raise ValueError("Unexpected %r in formula %r" % (tok[1], formula))
        pos[0] += 1
        return tok

    def binary(next_level, ops):
        def level():
            left = next_level()
            while peek()[0] == "op" and peek()[1] in ops:
                op = take()[1]
                left = ("bin", op, left, next_level())
            return left
        return level

    def unary():
        if peek() == ("op", "-"):
            take()
            return ("neg", unary())
        if peek() == ("op", "+"):
            take()
            return unary()
        return primary()

    def primary():
        kind, text = peek()
        if kind == "num":
            take()
            return ("num", float(text))
        if kind == "str":
            take()
            return ("str", text[1:-1].replace('""', '"'))
        if kind == "ref":
            take()
            m = _REF.match(text)
            sheet = m.group("sheet")
            if sheet and sheet.startswith("'"):
                sheet = sheet[1:-1]
            r1, c1 = int(m.group("r1")), col_number(m.group("c1"))
            if m.group("c2"):
                return ("range", sheet, r1, c1, int(m.group("r2")), col_number(m.group("c2")))
            return ("ref", sheet, r1, c1)
        if kind == "name":
            take()
            if text in ("TRUE", "FALSE") and peek() != ("op", "("):
                return ("bool", text == "TRUE")
            if text not in FUNCTIONS:
                raise ValueError("Function %s is not supported (formula %r)" % (text, formula))
            take("op", "(")
            args = []
            if peek() != ("op", ")"):
                args.append(comparison())
                while peek() == ("op", ","):
                    take()
                    args.append(comparison())
            take("op", ")")
            return ("func", text, args)
        if (kind, text) == ("op", "("):
            take()
            node = comparison()
            take("op", ")")
            return node
        raise ValueError("Unexpected %r in formula %r" % (text, formula))

    power = binary(unary, ("^",))
    product = binary(power, ("*", "/"))
    summation = binary(product, ("+", "-"))
    concat = binary(summation, ("&",))
    comparison = binary(concat, ("=", "<>", "<", ">", "<=", ">="))
    tree = comparison()
    if pos[0] != len(tokens):
        raise ValueError("Unexpected %r in formula %r" % (peek()[1], formula))
    return tree


def formula_literals(formula):
    """Numeric literals typed inside a formula."""
    return [float(text) for kind, text in tokenize(formula) if kind == "num"]


def formula_refs(tree, here):
    """Every (sheet, row, col) a formula reads. Ranges are expanded."""
    out = []

    def walk(node):
        kind = node[0]
        if kind == "ref":
            out.append((node[1] or here, node[2], node[3], False))
        elif kind == "range":
            for row in range(node[2], node[4] + 1):
                for col in range(node[3], node[5] + 1):
                    out.append((node[1] or here, row, col, True))
        elif kind == "bin":
            walk(node[2])
            walk(node[3])
        elif kind == "neg":
            walk(node[1])
        elif kind == "func":
            for arg in node[2]:
                walk(arg)
    walk(tree)
    return out


def _num(value):
    if value is None:
        return 0.0
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        return float(value)
    raise XlError("#VALUE!")


def _numbers(values):
    """Numbers in function arguments. Text and blanks inside ranges are skipped, as spreadsheets do."""
    out = []
    for value in values:
        if isinstance(value, list):
            for row in value:
                for item in row:
                    if isinstance(item, (int, float)) and not isinstance(item, bool):
                        out.append(float(item))
        elif value is not None:
            out.append(_num(value))
    return out


def _compare(op, left, right):
    def key(value):
        if value is None:
            return None
        if isinstance(value, bool):
            return (2, value)
        if isinstance(value, (int, float)):
            return (0, float(value))
        return (1, value.lower())
    a, b = key(left), key(right)
    if a is None and b is None:
        a = b = (0, 0.0)
    elif a is None:
        a = (b[0], "" if b[0] == 1 else (False if b[0] == 2 else 0.0))
    elif b is None:
        b = (a[0], "" if a[0] == 1 else (False if a[0] == 2 else 0.0))
    return {"=": a == b, "<>": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op]


class Engine(object):
    """Evaluates the formulas of a workbook held as {sheet: {(row, col): cell}}.

    A cell is a dict with `f` (formula text) or `v` (a constant). Results are
    stored in `value`. Evaluation follows references on demand and remembers
    each result, so every cell is computed once.
    """

    def __init__(self, sheets):
        self.sheets = sheets
        self.trees = {}

    def reset(self):
        for cells in self.sheets.values():
            for cell in cells.values():
                cell.pop("value", None)
                cell.pop("busy", None)

    def tree(self, formula):
        if formula not in self.trees:
            self.trees[formula] = parse_formula(formula)
        return self.trees[formula]

    def value(self, sheet, row, col):
        cells = self.sheets.get(sheet)
        if cells is None:
            raise XlError("#REF!")
        cell = cells.get((row, col))
        if cell is None:
            return None
        if "f" not in cell:
            return cell.get("v")
        if "value" in cell:
            return cell["value"]
        if cell.get("busy"):
            raise ValueError("Circular reference at %s!%s" % (sheet, a1(row, col)))
        cell["busy"] = True
        cell["value"] = self.ev(self.tree(cell["f"]), sheet)
        cell["busy"] = False
        return cell["value"]

    def evaluate_all(self):
        for sheet, cells in self.sheets.items():
            for (row, col), cell in sorted(cells.items()):
                if "f" in cell:
                    try:
                        self.value(sheet, row, col)
                    except XlError as exc:
                        raise ValueError("%s!%s evaluates to the error %s (formula: %s)"
                                         % (sheet, a1(row, col), exc, cell["f"]))

    def ev(self, node, sheet):
        kind = node[0]
        if kind in ("num", "str", "bool"):
            return node[1]
        if kind == "ref":
            return self.value(node[1] or sheet, node[2], node[3])
        if kind == "range":
            target = node[1] or sheet
            return [[self.value(target, row, col) for col in range(node[3], node[5] + 1)]
                    for row in range(node[2], node[4] + 1)]
        if kind == "neg":
            return -_num(self.ev(node[1], sheet))
        if kind == "bin":
            op = node[1]
            left, right = self.ev(node[2], sheet), self.ev(node[3], sheet)
            if isinstance(left, list) or isinstance(right, list):
                raise XlError("#VALUE!")
            if op in ("=", "<>", "<", ">", "<=", ">="):
                return _compare(op, left, right)
            if op == "&":
                return "".join("" if v is None else ("%g" % v if isinstance(v, float) else str(v))
                               for v in (left, right))
            a, b = _num(left), _num(right)
            if op == "+":
                return a + b
            if op == "-":
                return a - b
            if op == "*":
                return a * b
            if op == "/":
                if b == 0:
                    raise XlError("#DIV/0!")
                return a / b
            try:
                result = a ** b
            except (OverflowError, ZeroDivisionError):
                raise XlError("#NUM!")
            if isinstance(result, complex):
                raise XlError("#NUM!")
            return result
        return self.call(node[1], node[2], sheet)

    def call(self, name, args, sheet):
        if name == "IF":
            test = self.ev(args[0], sheet)
            truth = test if isinstance(test, bool) else _num(test) != 0
            if truth:
                return self.ev(args[1], sheet)
            return self.ev(args[2], sheet) if len(args) > 2 else False
        if name == "ISNUMBER":
            try:
                value = self.ev(args[0], sheet)
            except XlError:
                return False
            return isinstance(value, (int, float)) and not isinstance(value, bool)
        values = [self.ev(arg, sheet) for arg in args]
        if name == "SUM":
            # Added one by one: since Python 3.12, sum() rounds differently in the last digit.
            total = 0.0
            for number in _numbers(values):
                total += number
            return total
        if name == "MAX":
            nums = _numbers(values)
            return max(nums) if nums else 0.0
        if name == "MIN":
            nums = _numbers(values)
            return min(nums) if nums else 0.0
        if name == "COUNT":
            return float(len(_numbers(values)))
        if name == "MEDIAN":
            nums = sorted(_numbers(values))
            if not nums:
                raise XlError("#NUM!")
            mid = len(nums) // 2
            return nums[mid] if len(nums) % 2 else (nums[mid - 1] + nums[mid]) / 2.0
        if name == "AND":
            return all(_num(v) != 0 for v in values)
        if name == "OR":
            return any(_num(v) != 0 for v in values)
        if name == "ABS":
            return abs(_num(values[0]))
        if name == "ROUND":
            digits = int(_num(values[1]))
            scaled = abs(_num(values[0])) * 10 ** digits
            return math.copysign(math.floor(scaled + 0.5) / 10 ** digits, _num(values[0]))
        if name == "NPV":
            rate, total, period = _num(values[0]), 0.0, 0
            for number in _numbers(values[1:]):
                period += 1
                total += number / (1.0 + rate) ** period
            return total
        if name == "INDEX":
            grid = values[0] if isinstance(values[0], list) else [[values[0]]]
            if len(values) == 2:
                index = int(_num(values[1]))
                row, col = (1, index) if len(grid) == 1 else (index, 1)
            else:
                row, col = int(_num(values[1])), int(_num(values[2]))
            if not (1 <= row <= len(grid) and 1 <= col <= len(grid[0])):
                raise XlError("#REF!")
            return grid[row - 1][col - 1]
        if name == "MATCH":
            grid = values[1] if isinstance(values[1], list) else [[values[1]]]
            flat = grid[0] if len(grid) == 1 else [row[0] for row in grid]
            if len(values) < 3 or _num(values[2]) != 0:
                raise ValueError("MATCH is only supported with exact matching (third argument 0).")
            for position, item in enumerate(flat, 1):
                if item is not None and _compare("=", item, values[0]):
                    return float(position)
            raise XlError("#N/A")
        raise ValueError("Function %s is not supported." % name)


# ---------------------------------------------------------------- workbook

class Sheet(object):
    def __init__(self, name):
        self.name = name
        self.cells = {}
        self.widths = {}
        self.freeze = None          # (row, col) of the first unfrozen cell
        self.gridlines = True
        self.tab = None

    def put(self, row, col, value, style=("text", "general")):
        """A typed value: a label or an input."""
        if isinstance(style, str):
            style = (style, "general")
        self.cells[(row, col)] = {"v": value, "s": style}

    def f(self, row, col, formula, style=("calc", "general")):
        """A formula (written without the leading =)."""
        if isinstance(style, str):
            style = (style, "general")
        self.cells[(row, col)] = {"f": formula, "s": style}

    def band(self, row, col1, col2, style):
        for col in range(col1, col2 + 1):
            if (row, col) not in self.cells:
                self.put(row, col, None, style)


class Book(object):
    def __init__(self, model):
        self.model = model
        self.sheets = {}
        self.names = {}             # result name -> (sheet, row, col)
        self.loc = {}               # layout bookkeeping shared between builders

    def add(self, name):
        self.sheets[name] = Sheet(name)
        return self.sheets[name]

    def name(self, key, sheet, row, col):
        self.names[key] = (sheet.name if isinstance(sheet, Sheet) else sheet, row, col)


def number_format(unit, values):
    whole = all(abs(v - round(v)) < 1e-9 for v in values)
    if unit in PERCENT_UNITS:
        return "pct1" if all(abs(v * 1000 - round(v * 1000)) < 1e-9 for v in values) else "pct2"
    if unit.startswith("currency"):
        return "money0" if whole else "money2"
    if unit in ("month_number", "year_number", "count"):
        return "int"
    if unit == "multiple":
        return "mult"
    return "num0" if whole else "num2"


def unit_text(unit, meta):
    cur, one, many = meta["symbol"].strip(), meta["unit_singular"], meta["unit_plural"]
    return {
        "currency": cur, "currency_per_month": "%s / month" % cur,
        "currency_per_customer_per_month": "%s / %s / month" % (cur, one),
        "currency_per_new_customer": "%s / new %s" % (cur, one),
        "percent": "%", "percent_per_month": "% / month", "percent_per_year": "% / year",
        "percent_of_revenue": "% of revenue", "percentage_points": "% points",
        "count": "number", "customers": many, "customers_per_month": "%s / month" % many,
        "month_number": "month no.", "year_number": "year no.", "multiple": "x",
    }[unit]


def source_text(model, source_id):
    if not source_id:
        return ""
    rec = (model["sources"] or {}).get(source_id)
    if not rec:
        return "[%s]" % source_id
    return "[%s] %s: %s. %s (retrieved %s)" % (source_id, rec.get("publisher", ""), rec.get("title", ""),
                                               rec.get("url", ""), rec.get("retrieved", ""))


def build_assumptions(book):
    model, meta = book.model, book.model["meta"]
    ws = book.add("Assumptions")
    ws.widths = {1: 58, 2: 22, 3: 14, 4: 14, 5: 14, 6: 20, 7: 108, 8: 130}
    ws.put(1, 1, "Assumptions: every input to the model", "title")
    ws.put(2, 1, "Blue cells on yellow are inputs. Change one and every sheet updates. Nothing else in this "
                 "workbook is typed in: the rest is formulas.", "note")
    ws.put(3, 1, "An input that is the same in all three cases is typed once, in the Base column. Bear and "
                 "Bull copy it (grey) unless you type over them.", "note")
    head = 5
    for col, text in enumerate(("Input", "Unit", "Bear", "Base", "Bull", "Where it comes from",
                                "Why this number", "Source"), 1):
        ws.put(head, col, text, "colhead" if col in (3, 4, 5) else "colhead_left")
    ws.freeze = (head + 1, 2)
    row = head + 1
    loc = book.loc

    def write_input(row, label, item, key):
        fmt = number_format(item["unit"], item["values"])
        ws.put(row, 1, label, "text")
        ws.put(row, 2, unit_text(item["unit"], meta), "unit")
        if item["split"]:
            for scen_index, scen in enumerate(SCENARIOS):
                ws.put(row, SCEN_COL[scen], item["values"][scen_index], ("input", fmt))
        else:
            ws.put(row, 4, item["values"][1], ("input", fmt))
            ws.f(row, 3, a1(row, 4, abs_col=True), ("same", fmt))
            ws.f(row, 5, a1(row, 4, abs_col=True), ("same", fmt))
        ws.put(row, 6, BASIS_TEXT[item["basis"]], "text")
        ws.put(row, 7, item["why"], "text")
        ws.put(row, 8, source_text(model, item["source_id"]), "text")
        loc[key] = row

    for title, content in ASSUMPTION_SECTIONS:
        row += 1
        ws.put(row, 1, model["words"](title), "section")
        ws.band(row, 2, 8, "section")
        row += 1
        if isinstance(content, tuple):
            for key in content:
                item = model["inputs"][key]
                write_input(row, item["label"], item, key)
                row += 1
        else:
            second_label = LINE_GROUPS[content][4]
            if not model["lines"][content]:
                ws.put(row, 1, "None in this plan.", "note")
                row += 1
            for index, line in enumerate(model["lines"][content]):
                write_input(row, line["label"], line["first"], "%s.%d.first" % (content, index))
                write_input(row + 1, second_label, line["second"], "%s.%d.second" % (content, index))
                row += 2

    # Comparable companies: a table with its own columns.
    row += 1
    ws.put(row, 1, "Comparable companies and deals (used by the Comparables sheet)", "section")
    ws.band(row, 2, 8, "section")
    row += 1
    for col, text in ((1, "Company, deal or sector"), (2, "Type"), (3, "Value / revenue"),
                      (4, "As of"), (5, None), (6, "Where it comes from"),
                      (7, "Why it is, or is not, a fair comparison"), (8, "Source")):
        ws.put(row, col, text, "colhead" if col == 3 else "colhead_left")
    row += 1
    kinds = {"listed_company": "Listed company", "transaction": "Deal", "sector_average": "Sector average"}
    slots = max(len(model["comps"]) + 3, 6)
    loc["comps.first"], loc["comps.last"] = row, row + slots - 1
    for index in range(slots):
        comp = model["comps"][index] if index < len(model["comps"]) else None
        ws.put(row, 1, comp["name"] if comp else None, "inputtext")
        ws.put(row, 2, kinds[comp["kind"]] if comp else None, "inputtext")
        ws.put(row, 3, comp["multiple"] if comp else None, ("input", "mult"))
        ws.put(row, 4, comp["as_of"] if comp else None, "inputtext")
        ws.put(row, 6, "Source" if comp else None, "text")
        ws.put(row, 7, comp["note"] if comp else None, "inputtext")
        ws.put(row, 8, source_text(model, comp["source_id"]) if comp else None, "inputtext")
        row += 1
    ws.put(row, 1, "Add a comparable only with a source you have opened. Blank rows are ignored.", "note")
    return ws


def aref(book, key, scen):
    """Reference to an input on the Assumptions sheet, for one scenario."""
    return xref("Assumptions", book.loc[key], SCEN_COL[scen])


def build_scenario(book, scen):
    model, meta = book.model, book.model["meta"]
    words = model["words"]
    ws = book.add(SCEN_SHEET[scen])
    ws.widths = {1: 60, 2: 16}
    for col in range(FIRST_MONTH_COL, LAST_MONTH_COL + 1):
        ws.widths[col] = 11.5
    title = {"bear": "Bear case: the bad outcome", "base": "Base case: the expected outcome",
             "bull": "Bull case: the good outcome"}[scen]
    ws.put(1, 1, "%s, month by month" % title, "title")
    ws.put(2, 1, model["stories"][scen], "note")
    MONTH, YEAR, CAL = 4, 5, 6
    ws.put(MONTH, 1, "Month", "colhead_left")
    ws.put(YEAR, 1, "Year", "colhead_left")
    ws.put(CAL, 1, "Calendar month", "colhead_left")
    for r in (MONTH, YEAR, CAL):
        ws.put(r, 2, "Unit" if r == MONTH else None, "colhead_left")
    for i in range(MONTHS):
        col = FIRST_MONTH_COL + i
        ws.put(MONTH, col, i + 1, ("colhead", "int"))
        ws.put(YEAR, col, i // 12 + 1, ("colhead", "int"))
        ws.put(CAL, col, month_label(meta["start_month"], i), "colhead")
    ws.freeze = (CAL + 1, FIRST_MONTH_COL)
    cur = meta["symbol"].strip()
    rows = {}
    state = {"row": CAL + 1}

    def A(key):
        return aref(book, key, scen)

    def section(text):
        state["row"] += 1
        ws.put(state["row"], 1, words(text), "section")
        ws.band(state["row"], 2, LAST_MONTH_COL, "section")
        state["row"] += 1

    def line(key, label, unit, fmt, make, kind="calc", label_formula=None):
        """One row: `make(col, first)` returns the formula for a month column."""
        row = state["row"]
        rows[key] = row
        if label_formula:
            ws.f(row, 1, label_formula, "bold" if kind == "total" else "text")
        else:
            ws.put(row, 1, words(label), "bold" if kind == "total" else "text")
        ws.put(row, 2, unit, "unit")
        for i in range(MONTHS):
            col = FIRST_MONTH_COL + i
            ws.f(row, col, make(col, i == 0), (kind, fmt))
        state["row"] += 1
        return row

    def c(key, col):                       # this month's cell in a row
        return a1(rows[key], col)

    def p(key, col):                       # last month's cell in a row
        return a1(rows[key], col - 1)

    def m(col):
        return a1(MONTH, col, abs_row=True)

    def y(col):
        return a1(YEAR, col, abs_row=True)

    many = meta["unit_plural"]
    cost_growth = lambda col: "(1+%s)^(%s-1)" % (A("annual_cost_increase"), y(col))  # noqa: E731

    section("{Units}")
    rows["cust_end"] = state["row"] + 3     # the start of a month refers to the end of the month before
    line("cust_start", "{Units} at the start of the month", many, "num1",
         lambda col, first: A("starting_customers") if first else p("cust_end", col))
    new_range = xrange_("Assumptions", book.loc["new_customers_per_month_y1"], SCEN_COL[scen],
                        book.loc["new_customers_per_month_y3"], SCEN_COL[scen])
    line("cust_new", "New {units} won", many, "num1",
         lambda col, first: "IF(%s>=%s,INDEX(%s,%s),0)" % (m(col), A("launch_month"), new_range, y(col)))
    line("cust_lost", "{Units} lost", many, "num1",
         lambda col, first: "%s*%s" % (c("cust_start", col), A("monthly_churn")))
    line("cust_end", "{Units} at the end of the month", many, "num1",
         lambda col, first: "%s+%s-%s" % (c("cust_start", col), c("cust_new", col), c("cust_lost", col)),
         kind="total")

    section("Revenue")
    line("price", "Price per {unit} per month", cur, "money2",
         lambda col, first: "%s*(1+%s)^(%s-1)" % (A("price_per_customer"), A("annual_price_increase"), y(col)))
    line("revenue", "Revenue", cur, "money0",
         lambda col, first: "%s*%s" % (c("cust_end", col), c("price", col)), kind="total")

    section("Cost of sales: what it costs to serve {units}")
    line("delivery", "Cost to serve {units}", cur, "money0",
         lambda col, first: "%s*%s*%s" % (c("cust_end", col), A("variable_cost_per_customer"), cost_growth(col)))
    line("fees", "Fees and other costs that scale with revenue", cur, "money0",
         lambda col, first: "%s*%s" % (c("revenue", col), A("cost_of_sales_pct")))
    line("cos", "Total cost of sales", cur, "money0",
         lambda col, first: "%s+%s" % (c("delivery", col), c("fees", col)))
    line("gross_profit", "Gross profit (revenue minus cost of sales)", cur, "money0",
         lambda col, first: "%s-%s" % (c("revenue", col), c("cos", col)), kind="total")
    line("gross_margin", "Gross margin (gross profit as a share of revenue)", "%", "pct1",
         lambda col, first: "IF(%s>0,%s/%s,0)" % (c("revenue", col), c("gross_profit", col), c("revenue", col)))

    section("Operating costs: what it costs to run the company")
    first_opex = line("cac", "Marketing and sales to win new {units}", cur, "money0",
                      lambda col, first: "%s*%s" % (c("cust_new", col), A("cac")))
    last_opex = first_opex
    for group in ("running_costs", "one_off_costs", "team"):
        for index, _line in enumerate(model["lines"][group]):
            k1, k2 = "%s.%d.first" % (group, index), "%s.%d.second" % (group, index)
            label = xref("Assumptions", book.loc[k1], 1)
            if group == "one_off_costs":
                make = (lambda k1=k1, k2=k2: lambda col, first: "IF(%s=%s,%s,0)" % (m(col), A(k2), A(k1)))()
            else:
                make = (lambda k1=k1, k2=k2: lambda col, first: "IF(AND(%s>0,%s>=%s),%s*%s,0)" % (
                    A(k2), m(col), A(k2), A(k1), cost_growth(col)))()
            last_opex = line("%s.%d" % (group, index), None, cur, "money0", make, label_formula=label)
    line("opex", "Total operating costs", cur, "money0",
         lambda col, first: "SUM(%s:%s)" % (a1(first_opex, col), a1(last_opex, col)), kind="total")
    team = model["lines"]["team"]
    if team:
        line("headcount", "People being paid", "people", "int",
             lambda col, first: "+".join("IF(AND(%s>0,%s>=%s),1,0)" % (
                 A("team.%d.second" % i), m(col), A("team.%d.second" % i)) for i in range(len(team))))
    else:
        rows["headcount"] = state["row"]
        ws.put(state["row"], 1, "People being paid", "text")
        ws.put(state["row"], 2, "people", "unit")
        for col in range(FIRST_MONTH_COL, LAST_MONTH_COL + 1):
            ws.put(state["row"], col, 0, ("calc", "int"))
        state["row"] += 1

    section("Profit and tax")
    line("op_profit", "Operating profit (gross profit minus operating costs)", cur, "money0",
         lambda col, first: "%s-%s" % (c("gross_profit", col), c("opex", col)), kind="total")
    line("cum_profit", "Operating profit so far (running total)", cur, "money0",
         lambda col, first: c("op_profit", col) if first else "%s+%s" % (p("cum_profit", col), c("op_profit", col)))
    rows["cum_tax"] = state["row"] + 1      # tax and its running total refer to each other's rows
    line("tax", "Tax (only once earlier losses are earned back)", cur, "money0",
         lambda col, first: "MAX(0,%s*MAX(0,%s))" % (A("tax_rate"), c("cum_profit", col)) if first
         else "MAX(0,%s*MAX(0,%s)-%s)" % (A("tax_rate"), c("cum_profit", col), p("cum_tax", col)))
    line("cum_tax", "Tax paid so far (running total)", cur, "money0",
         lambda col, first: c("tax", col) if first else "%s+%s" % (p("cum_tax", col), c("tax", col)))
    line("fcf", "Free cash flow (operating profit minus tax)", cur, "money0",
         lambda col, first: "%s-%s" % (c("op_profit", col), c("tax", col)), kind="total")

    section("Cash")
    rows["cash_end"] = state["row"] + 3
    line("cash_start", "Cash at the start of the month", cur, "money0",
         lambda col, first: A("starting_cash") if first else p("cash_end", col))
    line("cash_fcf", "Free cash flow", cur, "money0", lambda col, first: c("fcf", col))
    line("invest", "Investment received", cur, "money0",
         lambda col, first: "IF(%s=%s,%s,0)" % (m(col), A("round_month"), A("round_amount")))
    line("cash_end", "Cash at the end of the month", cur, "money0",
         lambda col, first: "%s+%s+%s" % (c("cash_start", col), c("cash_fcf", col), c("invest", col)),
         kind="total")
    line("burn", "Cash burned this month", cur, "money0",
         lambda col, first: "MAX(0,0-%s)" % c("cash_fcf", col))
    line("months_left", "Months of cash left at this month's burn (blank = not burning)", "months", "num1",
         lambda col, first: 'IF(%s>0,MAX(0,%s)/%s,"")' % (c("burn", col), c("cash_end", col), c("burn", col)))

    section("Flags (used by the key results below)")
    rows["flag_profit"] = state["row"]      # each month looks at the month after it
    line("flag_profit", "In profit from this month to the end of the forecast (1 = yes)", "flag", "int",
         lambda col, first: "IF(%s>0,1,0)" % c("op_profit", col) if col == LAST_MONTH_COL
         else "IF(AND(%s>0,%s=1),1,0)" % (c("op_profit", col), a1(rows["flag_profit"], col + 1)), kind="same")
    line("flag_cash", "Cash below zero (1 = yes)", "flag", "int",
         lambda col, first: "IF(%s<0,1,0)" % c("cash_end", col), kind="same")

    section("Key results")
    first, last = FIRST_MONTH_COL, LAST_MONTH_COL

    def span(key):
        return "%s:%s" % (a1(rows[key], first), a1(rows[key], last))

    def result(key, label, unit, fmt, formula):
        row = state["row"]
        rows[key] = row
        ws.put(row, 1, label, "bold")
        ws.put(row, 2, unit, "unit")
        ws.f(row, 3, formula, ("total", fmt))
        book.name("%s.%s" % (scen, key), ws, row, 3)
        state["row"] += 1

    result("total_revenue", "Revenue over the 36 months", cur, "money0", "SUM(%s)" % span("revenue"))
    result("break_even_month", "Break-even month: in profit from then on (0 = not reached)",
           "month no.", "int", "IF(SUM(%s)=0,0,MATCH(1,%s,0))" % (span("flag_profit"), span("flag_profit")))
    result("cash_out_month", "First month cash falls below zero (0 = never in 36 months)", "month no.", "int",
           "IF(SUM(%s)=0,0,MATCH(1,%s,0))" % (span("flag_cash"), span("flag_cash")))
    result("runway_months", "Runway: months the cash lasts (36 = the whole forecast)", "months", "int",
           "IF(%s=0,COUNT(%s:%s),%s-1)" % (a1(rows["cash_out_month"], 3), a1(MONTH, first, True),
                                           a1(MONTH, last, True), a1(rows["cash_out_month"], 3)))
    result("lowest_cash", "Lowest cash balance at a month end", cur, "money0", "MIN(%s)" % span("cash_end"))
    result("funding_gap", "Extra money needed so cash never falls below zero", cur, "money0",
           "MAX(0,0-%s)" % a1(rows["lowest_cash"], 3))
    result("cash_end_36", "Cash at the end of month 36", cur, "money0", a1(rows["cash_end"], last))
    book.loc["rows"] = rows                 # the three scenario sheets share one layout
    return ws


def build_annual(book):
    model, meta = book.model, book.model["meta"]
    words, cur = model["words"], meta["symbol"].strip()
    rows = book.loc["rows"]
    ws = book.add("Annual")
    ws.widths = {1: 50, 2: 16, 3: 15, 4: 15, 5: 15, 6: 16}
    ws.put(1, 1, "Annual summary: the three cases, year by year", "title")
    ws.put(2, 1, "Each number adds up the monthly sheet for that case. Balances (cash, %s, people) are the "
                 "figure at the year end." % meta["unit_plural"], "note")
    row = 3
    annual = {}
    for scen in SCENARIOS:
        sheet = SCEN_SHEET[scen]
        row += 1
        ws.put(row, 1, "%s case" % sheet, "section")
        ws.band(row, 2, 6, "section")
        row += 1
        ws.put(row, 1, None, "colhead_left")
        ws.put(row, 2, "Unit", "colhead_left")
        for i in range(YEARS):
            ws.put(row, 3 + i, "Year %d" % (i + 1), "colhead")
        ws.put(row, 6, "3-year total", "colhead")
        row += 1
        r = {}

        def year_cols(i):
            return FIRST_MONTH_COL + 12 * i, FIRST_MONTH_COL + 12 * i + 11

        def add(key, label, unit, fmt, kind, source=None, how="sum", ratio=None):
            r[key] = row
            ws.put(row, 1, words(label), "bold" if kind == "total" else "text")
            ws.put(row, 2, unit, "unit")
            for i in range(YEARS):
                c1, c2 = year_cols(i)
                col = 3 + i
                if how == "sum":
                    formula = "SUM(%s)" % xrange_(sheet, rows[source], c1, rows[source], c2)
                elif how == "end":
                    formula = xref(sheet, rows[source], c2)
                elif how == "ratio":
                    formula = "IF(%s>0,%s/%s,0)" % (a1(r[ratio[1]], col), a1(r[ratio[0]], col), a1(r[ratio[1]], col))
                else:                                   # growth on the year before
                    if i == 0:
                        continue
                    formula = "IF(%s>0,%s/%s-1,0)" % (a1(r[source], col - 1), a1(r[source], col),
                                                      a1(r[source], col - 1))
                ws.f(row, col, formula, (kind, fmt))
                book.name("%s.%s_y%d" % (scen, key, i + 1), ws, row, col)
            if how == "sum":
                ws.f(row, 6, "SUM(%s:%s)" % (a1(row, 3), a1(row, 5)), (kind, fmt))
            elif how == "ratio":
                ws.f(row, 6, "IF(%s>0,%s/%s,0)" % (a1(r[ratio[1]], 6), a1(r[ratio[0]], 6), a1(r[ratio[1]], 6)),
                     (kind, fmt))

        for spec in (
            ("customers_end", "{Units} at the year end", meta["unit_plural"], "num1", "calc", "cust_end", "end"),
            ("customers_new", "New {units} won", meta["unit_plural"], "num1", "calc", "cust_new", "sum"),
            ("revenue", "Revenue", cur, "money0", "total", "revenue", "sum"),
            ("revenue_growth", "Revenue growth on the year before", "%", "pct1", "calc", "revenue", "growth"),
            ("cos", "Cost of sales", cur, "money0", "calc", "cos", "sum"),
            ("gross_profit", "Gross profit", cur, "money0", "total", "gross_profit", "sum"),
            ("gross_margin", "Gross margin", "%", "pct1", "calc", None, "ratio", ("gross_profit", "revenue")),
            ("opex", "Operating costs", cur, "money0", "calc", "opex", "sum"),
            ("op_profit", "Operating profit", cur, "money0", "total", "op_profit", "sum"),
            ("op_margin", "Operating margin", "%", "pct1", "calc", None, "ratio", ("op_profit", "revenue")),
            ("tax", "Tax", cur, "money0", "calc", "tax", "sum"),
            ("fcf", "Free cash flow", cur, "money0", "total", "fcf", "sum"),
            ("invest", "Investment received", cur, "money0", "calc", "invest", "sum"),
            ("cash_end", "Cash at the year end", cur, "money0", "total", "cash_end", "end"),
            ("headcount", "People being paid at the year end", "people", "int", "calc", "headcount", "end"),
        ):
            add(spec[0], spec[1], spec[2], spec[3], spec[4], spec[5], spec[6], spec[7] if len(spec) > 7 else None)
            row += 1
        annual[scen] = r
    book.loc["annual"] = annual
    ws.freeze = (4, 3)
    return ws


def build_dcf(book):
    meta = book.model["meta"]
    cur = meta["symbol"].strip()
    annual = book.loc["annual"]
    ws = book.add("DCF")
    ws.widths = {1: 62, 2: 16, 3: 15, 4: 15, 5: 15, 6: 15, 7: 15}
    ws.put(1, 1, "Discounted cash flow (DCF): what the future cash is worth today", "title")
    ws.put(2, 1, "Years 1 to 3 come from the monthly forecast. Years 4 and 5 grow revenue by the two growth "
                 "inputs and keep the year 3 cash margin.", "note")
    ws.put(3, 1, "Each year's cash is divided by (1 + discount rate) once for every year you wait for it. "
                 "The terminal value stands for all the years after year 5.", "note")
    row = 4
    dcf = {}
    for scen in SCENARIOS:
        r = {}
        row += 1
        ws.put(row, 1, "%s case" % SCEN_SHEET[scen], "section")
        ws.band(row, 2, 7, "section")
        row += 1
        for key, label, unit, fmt, formula in (
            ("rate", "Discount rate (the yearly return an early-stage investor needs)", "% / year", "pct1",
             aref(book, "discount_rate", scen)),
            ("growth", "Growth for ever after year 5 (terminal growth)", "% / year", "pct1",
             aref(book, "terminal_growth", scen)),
        ):
            r[key] = row
            ws.put(row, 1, label, "text")
            ws.put(row, 2, unit, "unit")
            ws.f(row, 3, formula, ("link", fmt))
            row += 1
        ws.put(row, 1, None, "colhead_left")
        ws.put(row, 2, "Unit", "colhead_left")
        for i in range(DCF_YEARS):
            ws.put(row, 3 + i, "Year %d" % (i + 1), "colhead")
        row += 1
        r["year"] = row
        ws.put(row, 1, "Year number", "text")
        ws.put(row, 2, "year no.", "unit")
        for i in range(DCF_YEARS):
            ws.put(row, 3 + i, i + 1, ("calc", "int"))
        row += 1
        r["revenue"], r["rev_growth"], r["fcf"], r["margin"], r["factor"], r["pv"] = range(row, row + 6)
        labels = (("revenue", "Revenue", cur, "money0"), ("rev_growth", "Revenue growth", "%", "pct1"),
                  ("fcf", "Free cash flow", cur, "money0"),
                  ("margin", "Free cash flow as a share of revenue", "%", "pct1"),
                  ("factor", "Discount factor: 1 / (1 + discount rate) ^ year", "factor", "factor"),
                  ("pv", "Free cash flow in today's money (present value)", cur, "money0"))
        for key, label, unit, fmt in labels:
            ws.put(r[key], 1, label, "bold" if key in ("revenue", "fcf", "pv") else "text")
            ws.put(r[key], 2, unit, "unit")
        last_year_margin = a1(r["margin"], 2 + YEARS, abs_col=True)
        for i in range(DCF_YEARS):
            col = 3 + i
            if i < YEARS:
                ws.f(r["revenue"], col, xref("Annual", annual[scen]["revenue"], col), ("link", "money0"))
                ws.f(r["fcf"], col, xref("Annual", annual[scen]["fcf"], col), ("link", "money0"))
            else:
                key = "revenue_growth_y%d" % (i + 1)
                ws.f(r["revenue"], col, "%s*(1+%s)" % (a1(r["revenue"], col - 1), aref(book, key, scen)),
                     ("calc", "money0"))
                ws.f(r["fcf"], col, "%s*%s" % (a1(r["revenue"], col), last_year_margin), ("calc", "money0"))
            if i > 0:
                ws.f(r["rev_growth"], col, "IF(%s>0,%s/%s-1,0)" % (
                    a1(r["revenue"], col - 1), a1(r["revenue"], col), a1(r["revenue"], col - 1)), ("calc", "pct1"))
            ws.f(r["margin"], col, "IF(%s>0,%s/%s,0)" % (a1(r["revenue"], col), a1(r["fcf"], col),
                                                        a1(r["revenue"], col)), ("calc", "pct1"))
            ws.f(r["factor"], col, "1/(1+%s)^%s" % (a1(r["rate"], 3, True, True), a1(r["year"], col)),
                 ("calc", "factor"))
            ws.f(r["pv"], col, "%s*%s" % (a1(r["fcf"], col), a1(r["factor"], col)), ("calc", "money0"))
            book.name("%s.dcf_revenue_y%d" % (scen, i + 1), ws, r["revenue"], col)
            book.name("%s.dcf_fcf_y%d" % (scen, i + 1), ws, r["fcf"], col)
        row += 7
        last = 2 + DCF_YEARS
        rate, growth = a1(r["rate"], 3), a1(r["growth"], 3)
        steps = (
            ("sum_pv", "Present value of years 1 to 5", cur, "money0", "calc",
             "SUM(%s:%s)" % (a1(r["pv"], 3), a1(r["pv"], last))),
            ("terminal", "Terminal value at the end of year 5: year 5 cash x (1 + growth) / (rate - growth)",
             cur, "money0", "calc", "IF(AND(%s>0,%s>%s),%s*(1+%s)/(%s-%s),0)" % (
                 a1(r["fcf"], last), rate, growth, a1(r["fcf"], last), growth, rate, growth)),
            ("pv_terminal", "Terminal value in today's money", cur, "money0", "calc",
             "%s*%s" % (a1(row + 1, 3), a1(r["factor"], last))),
            ("enterprise", "Value of the business (enterprise value)", cur, "money0", "total",
             "%s+%s" % (a1(row, 3), a1(row + 2, 3))),
            ("cash", "Plus cash in the bank today", cur, "money0", "link", aref(book, "starting_cash", scen)),
            ("debt", "Less loans owed today", cur, "money0", "link", aref(book, "debt", scen)),
            ("equity", "DCF value of the company today, before new investment", cur, "money0", "total",
             "%s+%s-%s" % (a1(row + 3, 3), a1(row + 4, 3), a1(row + 5, 3))),
            ("terminal_share", "Share of the business value that comes from the terminal value", "%", "pct1",
             "calc", "IF(%s>0,%s/%s,0)" % (a1(row + 3, 3), a1(row + 2, 3), a1(row + 3, 3))),
        )
        for key, label, unit, fmt, kind, formula in steps:
            r[key] = row
            ws.put(row, 1, label, "bold" if kind == "total" else "text")
            ws.put(row, 2, unit, "unit")
            ws.f(row, 3, formula, (kind, fmt))
            book.name("%s.dcf_%s" % (scen, key), ws, row, 3)
            row += 1
        dcf[scen] = r
    book.loc["dcf"] = dcf

    # Sensitivity table, base case. Each cell recomputes the whole DCF.
    b = dcf["base"]
    row += 1
    ws.put(row, 1, "Sensitivity, base case: DCF value of the company for other discount rates and growth",
           "section")
    ws.band(row, 2, 7, "section")
    row += 1
    ws.put(row, 1, "Rows: discount rate. Columns: terminal growth. The middle cell equals the base DCF value "
                   "above.", "note")
    row += 1
    head = row
    ws.put(head, 1, "Discount rate (down) and terminal growth (across)", "colhead_left")
    ws.put(head, 2, None, "colhead_left")
    step_rate = aref(book, "sensitivity_step_rate", "base")
    step_growth = aref(book, "sensitivity_step_growth", "base")
    ws.f(head, 4, a1(b["growth"], 3, True, True), ("colhead", "pct1"))
    ws.f(head, 3, "%s-%s" % (a1(head, 4), step_growth), ("colhead", "pct1"))
    ws.f(head, 5, "%s+%s" % (a1(head, 4), step_growth), ("colhead", "pct1"))
    mid = head + 3
    ws.f(mid, 2, a1(b["rate"], 3, True, True), ("colhead", "pct1"))
    for offset in (-1, -2):
        ws.f(mid + offset, 2, "%s-%s" % (a1(mid + offset + 1, 2), step_rate), ("colhead", "pct1"))
    for offset in (1, 2):
        ws.f(mid + offset, 2, "%s+%s" % (a1(mid + offset - 1, 2), step_rate), ("colhead", "pct1"))
    fcf_range = "%s:%s" % (a1(b["fcf"], 3, True, True), a1(b["fcf"], 2 + DCF_YEARS, True, True))
    fcf_last = a1(b["fcf"], 2 + DCF_YEARS, True, True)
    year_last = a1(b["year"], 2 + DCF_YEARS, True, True)
    for i in range(5):
        r_ = head + 1 + i
        ws.put(r_, 1, "Discount rate" if i == 2 else None, "text")
        rate = a1(r_, 2, abs_col=True)
        for j in range(3):
            growth = a1(head, 3 + j, abs_row=True)
            formula = ("NPV(%s,%s)+IF(AND(%s>0,%s>%s),%s*(1+%s)/(%s-%s),0)/(1+%s)^%s+%s-%s" % (
                rate, fcf_range, fcf_last, rate, growth, fcf_last, growth, rate, growth, rate, year_last,
                a1(b["cash"], 3, True, True), a1(b["debt"], 3, True, True)))
            ws.f(r_, 3 + j, formula, ("total" if (i, j) == (2, 1) else "calc", "money0"))
            book.name("sens.r%d.g%d" % (i, j), ws, r_, 3 + j)
        book.name("sens.rate%d" % i, ws, r_, 2)
    for j in range(3):
        book.name("sens.growth%d" % j, ws, head, 3 + j)
    ws.freeze = (5, 3)
    return ws


def build_vc(book):
    meta = book.model["meta"]
    cur = meta["symbol"].strip()
    dcf = book.loc["dcf"]
    ws = book.add("VC method")
    ws.widths = {1: 66, 2: 20, 3: 15, 4: 15, 5: 15}
    ws.put(1, 1, "The VC method: work back from what an investor needs to earn", "title")
    ws.put(2, 1, "Guess what the company could sell for in the exit year. Divide by the return the investor "
                 "needs. That is the most the company can be worth today, after their money goes in.", "note")
    ws.put(3, 1, "Then allow for later rounds, which shrink the investor's share before the exit.", "note")
    head = 5
    ws.put(head, 1, None, "colhead_left")
    ws.put(head, 2, "Unit", "colhead_left")
    for scen in SCENARIOS:
        ws.put(head, SCEN_COL[scen], SCEN_SHEET[scen], "colhead")
    rows_spec = (
        ("exit_year", "Exit year", "year no.", "int", "link", lambda s, x: aref(book, "exit_year", s)),
        ("exit_revenue", "Revenue in the exit year", cur, "money0", "link",
         lambda s, x: "INDEX(%s,1,%s)" % (xrange_("DCF", dcf[s]["revenue"], 3, dcf[s]["revenue"], 2 + DCF_YEARS),
                                          x("exit_year"))),
        ("exit_multiple", "Company value at exit as a multiple of revenue", "x revenue", "mult", "link",
         lambda s, x: aref(book, "exit_revenue_multiple", s)),
        ("exit_value", "Company value at exit", cur, "money0", "total",
         lambda s, x: "%s*%s" % (x("exit_revenue"), x("exit_multiple"))),
        ("target_multiple", "Return the investor needs, as a multiple of their money", "x money", "mult", "link",
         lambda s, x: aref(book, "target_return_multiple", s)),
        ("implied_return", "The same return as a yearly rate", "% / year", "pct1", "calc",
         lambda s, x: "%s^(1/%s)-1" % (x("target_multiple"), x("exit_year"))),
        ("post_money_raw", "Post-money value today, before allowing for later rounds", cur, "money0", "calc",
         lambda s, x: "IF(%s>0,%s/%s,0)" % (x("target_multiple"), x("exit_value"), x("target_multiple"))),
        ("dilution", "Share of the company sold in later rounds (dilution)", "%", "pct1", "link",
         lambda s, x: aref(book, "future_dilution", s)),
        ("post_money", "Post-money value today, after allowing for later rounds", cur, "money0", "total",
         lambda s, x: "%s*(1-%s)" % (x("post_money_raw"), x("dilution"))),
        ("investment", "Investment in this round", cur, "money0", "link",
         lambda s, x: aref(book, "round_amount", s)),
        ("pre_money", "Pre-money value today (VC method): post-money minus the investment", cur, "money0", "total",
         lambda s, x: "%s-%s" % (x("post_money"), x("investment"))),
        ("investor_share", "Share of the company the investor needs today", "%", "pct1", "calc",
         lambda s, x: "IF(%s>0,%s/%s,0)" % (x("post_money"), x("investment"), x("post_money"))),
        ("investor_share_exit", "The investor's share at exit, after later rounds", "%", "pct1", "calc",
         lambda s, x: "%s*(1-%s)" % (x("investor_share"), x("dilution"))),
        ("investor_multiple", "Check: the investor's money multiple at exit", "x money", "mult", "calc",
         lambda s, x: "IF(%s>0,%s*%s/%s,0)" % (x("investment"), x("investor_share_exit"), x("exit_value"),
                                               x("investment"))),
        ("pre_money_raw", "For comparison: pre-money value if there were no later rounds", cur, "money0", "calc",
         lambda s, x: "%s-%s" % (x("post_money_raw"), x("investment"))),
    )
    r = {}
    row = head + 1
    for key, label, unit, fmt, kind, make in rows_spec:
        r[key] = row
        ws.put(row, 1, label, "bold" if kind == "total" else "text")
        ws.put(row, 2, unit, "unit")
        for scen in SCENARIOS:
            col = SCEN_COL[scen]
            ws.f(row, col, make(scen, lambda k, col=col: a1(r[k], col)), (kind, fmt))
            book.name("%s.vc_%s" % (scen, key), ws, row, col)
        row += 1
    row += 1
    ws.put(row, 1, "A pre-money value below zero means the investment asked for is larger than this method "
                   "can support.", "note")
    book.loc["vc"] = r
    ws.freeze = (head + 1, 3)
    return ws


def build_comparables(book):
    meta = book.model["meta"]
    cur = meta["symbol"].strip()
    loc, dcf = book.loc, book.loc["dcf"]
    ws = book.add("Comparables")
    ws.widths = {1: 62, 2: 20, 3: 17, 4: 17, 5: 17, 6: 100, 7: 130}
    ws.put(1, 1, "Comparables: what similar companies are valued at", "title")
    ws.put(2, 1, "Each row is a real company, deal or sector average with a source. The multiple is company "
                 "value divided by one year of revenue.", "note")
    ws.put(3, 1, "The list is typed on the Assumptions sheet. If there are too few, this method is not shown: "
                 "a made-up comparable is worse than none.", "note")
    head = 5
    for col, text in ((1, "Company, deal or sector"), (2, "Type"), (3, "Value / revenue"),
                      (4, "As of"), (5, None), (6, "Why it is, or is not, a fair comparison"), (7, "Source")):
        ws.put(head, col, text, "colhead" if col == 3 else "colhead_left")
    row = head + 1
    first = row
    for src_row in range(loc["comps.first"], loc["comps.last"] + 1):
        for col, src_col, style in ((1, 1, "text"), (2, 2, "text"), (4, 4, "text"), (6, 7, "text"), (7, 8, "text")):
            cell = xref("Assumptions", src_row, src_col)
            ws.f(row, col, 'IF(%s="","",%s)' % (cell, cell), style)
        cell = xref("Assumptions", src_row, 3)
        ws.f(row, 3, 'IF(ISNUMBER(%s),%s,"")' % (cell, cell), ("link", "mult"))
        row += 1
    last = row - 1
    multiples = "%s:%s" % (a1(first, 3, True, True), a1(last, 3, True, True))
    row += 1
    r = {}
    r["count"], r["needed"], r["enough"], r["status"], r["low"], r["median"], r["high"] = range(row, row + 7)
    enough = a1(r["enough"], 3, True, True)
    stats = (
        ("count", "Comparables with a multiple", "number", "int", "calc", "COUNT(%s)" % multiples),
        ("needed", "Fewest needed to show the method", "number", "int", "link",
         aref(book, "min_comparables", "base")),
        ("enough", "Enough comparables? (1 = yes)", "flag", "int", "calc",
         "IF(%s>=%s,1,0)" % (a1(r["count"], 3), a1(r["needed"], 3))),
        ("status", "Status", "", "general", "bold", 'IF(%s=1,"%s","%s")' % (enough, ENOUGH, NOT_ENOUGH)),
        ("low", "Lowest multiple", "x revenue", "mult", "calc", 'IF(%s=1,MIN(%s),"%s")' % (enough, multiples, NA)),
        ("median", "Middle multiple (median)", "x revenue", "mult", "total",
         'IF(%s=1,MEDIAN(%s),"%s")' % (enough, multiples, NA)),
        ("high", "Highest multiple", "x revenue", "mult", "calc",
         'IF(%s=1,MAX(%s),"%s")' % (enough, multiples, NA)),
    )
    for key, label, unit, fmt, kind, formula in stats:
        ws.put(r[key], 1, label, "bold" if kind in ("total", "bold") else "text")
        ws.put(r[key], 2, unit, "unit")
        ws.f(r[key], 3, formula, (kind, fmt))
        book.name("comps.%s" % key, ws, r[key], 3)
    row += 8
    ws.put(row, 1, "Value by case", "colhead_left")
    ws.put(row, 2, "Unit", "colhead_left")
    for scen in SCENARIOS:
        ws.put(row, SCEN_COL[scen], SCEN_SHEET[scen], "colhead")
    row += 1
    median = a1(r["median"], 3, True, True)
    spec = (
        ("discount", "Discount for being small and private", "%", "pct1", "link",
         lambda s, x: aref(book, "comps_discount", s), False),
        ("multiple_used", "Multiple used: median x (1 - discount)", "x revenue", "mult", "calc",
         lambda s, x: "%s*(1-%s)" % (median, x("discount")), True),
        ("year", "Forecast year the multiple is applied to", "year no.", "int", "link",
         lambda s, x: aref(book, "comps_revenue_year", s), False),
        ("revenue", "Revenue in that year", cur, "money0", "link",
         lambda s, x: "INDEX(%s,1,%s)" % (xrange_("DCF", dcf[s]["revenue"], 3, dcf[s]["revenue"], 2 + DCF_YEARS),
                                          x("year")), False),
        ("value_then", "Value of the business at the start of that year", cur, "money0", "calc",
         lambda s, x: "%s*%s" % (x("revenue"), x("multiple_used")), True),
        ("rate", "Discount rate", "% / year", "pct1", "link", lambda s, x: aref(book, "discount_rate", s), False),
        ("value_now", "Value of the business today: divided by (1 + rate) for each year of waiting", cur,
         "money0", "calc", lambda s, x: "%s/(1+%s)^(%s-1)" % (x("value_then"), x("rate"), x("year")), True),
        ("cash", "Plus cash in the bank today", cur, "money0", "link",
         lambda s, x: aref(book, "starting_cash", s), False),
        ("debt", "Less loans owed today", cur, "money0", "link", lambda s, x: aref(book, "debt", s), False),
        ("equity", "Comparables value of the company today", cur, "money0", "total",
         lambda s, x: "%s+%s-%s" % (x("value_now"), x("cash"), x("debt")), True),
    )
    for key, label, unit, fmt, kind, make, guarded in spec:
        r[key] = row
        ws.put(row, 1, label, "bold" if kind == "total" else "text")
        ws.put(row, 2, unit, "unit")
        for scen in SCENARIOS:
            col = SCEN_COL[scen]
            formula = make(scen, lambda k, col=col: a1(r[k], col))
            if guarded:
                formula = 'IF(%s=1,%s,"%s")' % (enough, formula, NA)
            ws.f(row, col, formula, (kind, fmt))
            book.name("%s.comps_%s" % (scen, key), ws, row, col)
        row += 1
    book.loc["comps"] = r
    ws.freeze = (head + 1, 2)
    return ws


def build_summary(book):
    model, meta = book.model, book.model["meta"]
    words, cur = model["words"], meta["symbol"].strip()
    names = book.names
    ws = book.add("Summary")
    ws.gridlines = False
    ws.widths = {1: 66, 2: 16, 3: 17, 4: 17, 5: 17}
    ws.put(1, 1, "%s: summary" % meta["company"], "title")
    ws.put(2, 1, "Three cases and three ways to value the company, side by side. Every number here is a "
                 "formula that leads back to the Assumptions sheet.", "note")
    row = 4
    summary = {}

    def header(text):
        ws.put(row, 1, text, "section")
        ws.put(row, 2, "Unit", "section")
        for scen in SCENARIOS:
            ws.put(row, SCEN_COL[scen], SCEN_SHEET[scen], "section_center")

    def link(key, label, unit, fmt, name, kind="link"):
        summary[key] = row
        ws.put(row, 1, words(label), "bold" if kind == "total" else "text")
        ws.put(row, 2, unit, "unit")
        for scen in SCENARIOS:
            sheet, r_, c_ = names[name % scen]
            ws.f(row, SCEN_COL[scen], xref(sheet, r_, c_), (kind, fmt))
            book.name("%s.summary_%s" % (scen, key), ws, row, SCEN_COL[scen])

    header("The three cases")
    row += 1
    for key, label, unit, fmt, name in (
        ("revenue_y1", "Revenue, year 1", cur, "money0", "%s.revenue_y1"),
        ("revenue_y2", "Revenue, year 2", cur, "money0", "%s.revenue_y2"),
        ("revenue_y3", "Revenue, year 3", cur, "money0", "%s.revenue_y3"),
        ("customers_y3", "{Units} at the end of year 3", meta["unit_plural"], "num1", "%s.customers_end_y3"),
        ("gross_margin_y3", "Gross margin, year 3", "%", "pct1", "%s.gross_margin_y3"),
        ("op_profit_y3", "Operating profit, year 3", cur, "money0", "%s.op_profit_y3"),
        ("fcf_y3", "Free cash flow, year 3", cur, "money0", "%s.fcf_y3"),
        ("headcount_y3", "People being paid at the end of year 3", "people", "int", "%s.headcount_y3"),
        ("break_even_month", "Break-even month: in profit from then on (0 = not reached)", "month no.", "int",
         "%s.break_even_month"),
        ("cash_out_month", "First month cash falls below zero (0 = never)", "month no.", "int",
         "%s.cash_out_month"),
        ("runway_months", "Runway in months (36 = the whole forecast)", "months", "int", "%s.runway_months"),
        ("lowest_cash", "Lowest cash balance", cur, "money0", "%s.lowest_cash"),
        ("funding_gap", "Extra money needed so cash never falls below zero", cur, "money0", "%s.funding_gap"),
        ("cash_end_36", "Cash at the end of month 36", cur, "money0", "%s.cash_end_36"),
    ):
        link(key, label, unit, fmt, name)
        row += 1

    row += 1
    header("What the company is worth today, by method")
    row += 1
    first_value = row
    link("dcf", "DCF: value of the future cash", cur, "money0", "%s.dcf_equity", kind="total")
    row += 1
    link("vc", "VC method: pre-money value", cur, "money0", "%s.vc_pre_money", kind="total")
    row += 1
    link("comps", "Comparables: value from similar companies", cur, "money0", "%s.comps_equity", kind="total")
    row += 1
    for key, label, func in (("low", "Lowest of the methods", "MIN"), ("high", "Highest of the methods", "MAX")):
        summary[key] = row
        ws.put(row, 1, label, "text")
        ws.put(row, 2, cur, "unit")
        for scen in SCENARIOS:
            col = SCEN_COL[scen]
            ws.f(row, col, "%s(%s:%s)" % (func, a1(first_value, col), a1(first_value + 2, col)), ("calc", "money0"))
            book.name("%s.summary_%s" % (scen, key), ws, row, col)
        row += 1
    summary["comps_status"] = row
    ws.put(row, 1, "Comparables status", "text")
    sheet, r_, c_ = names["comps.status"]
    ws.f(row, 3, xref(sheet, r_, c_), "link")
    row += 2

    header("Why the three methods disagree")
    row += 1
    for key, label, unit, fmt, name in (
        ("discount_rate", "DCF: discount rate used", "% / year", "pct1", "%s.dcf_rate_link"),
        ("terminal_share", "DCF: share of the value that comes from after year 5", "%", "pct1",
         "%s.dcf_terminal_share"),
        ("vc_exit_value", "VC method: company value at exit", cur, "money0", "%s.vc_exit_value"),
        ("vc_return", "VC method: yearly return the investor needs", "% / year", "pct1", "%s.vc_implied_return"),
        ("vc_share", "VC method: share of the company the investor needs today", "%", "pct1",
         "%s.vc_investor_share"),
        ("comps_multiple", "Comparables: multiple used after the discount", "x revenue", "mult",
         "%s.comps_multiple_used"),
        ("comps_revenue", "Comparables: revenue the multiple is applied to", cur, "money0", "%s.comps_revenue"),
    ):
        link(key, label, unit, fmt, name)
        row += 1

    row += 1
    header("Checks: each should say OK")
    row += 1
    rows, annual, dcf = book.loc["rows"], book.loc["annual"], book.loc["dcf"]
    checks = (
        ("check_cash", "Cash adds up: start + free cash flow + investment = end",
         lambda s: "%s+SUM(%s)+SUM(%s)-%s" % (
             aref(book, "starting_cash", s),
             xrange_(SCEN_SHEET[s], rows["fcf"], FIRST_MONTH_COL, rows["fcf"], LAST_MONTH_COL),
             xrange_(SCEN_SHEET[s], rows["invest"], FIRST_MONTH_COL, rows["invest"], LAST_MONTH_COL),
             xref(SCEN_SHEET[s], rows["cash_end"], LAST_MONTH_COL))),
        ("check_annual", "Annual revenue equals the monthly revenue",
         lambda s: "%s-%s" % (xref("Annual", annual[s]["revenue"], 6), xref(SCEN_SHEET[s], rows["total_revenue"], 3))),
        ("check_customers", "%s add up: start + won - lost = end" % (meta["unit_plural"][:1].upper()
                                                                     + meta["unit_plural"][1:]),
         lambda s: "%s+SUM(%s)-SUM(%s)-%s" % (
             aref(book, "starting_customers", s),
             xrange_(SCEN_SHEET[s], rows["cust_new"], FIRST_MONTH_COL, rows["cust_new"], LAST_MONTH_COL),
             xrange_(SCEN_SHEET[s], rows["cust_lost"], FIRST_MONTH_COL, rows["cust_lost"], LAST_MONTH_COL),
             xref(SCEN_SHEET[s], rows["cust_end"], LAST_MONTH_COL))),
    )
    for key, label, make in checks:
        summary[key] = row
        ws.put(row, 1, label, "text")
        for scen in SCENARIOS:
            col = SCEN_COL[scen]
            ws.f(row, col, 'IF(ROUND(%s,0)=0,"OK","Check")' % make(scen), "check")
            book.name("%s.%s" % (scen, key), ws, row, col)
        row += 1
    summary["check_sens"] = row
    ws.put(row, 1, "Sensitivity table: the middle cell equals the base DCF value", "text")
    sheet, r_, c_ = names["sens.r2.g1"]
    ws.f(row, SCEN_COL["base"], 'IF(ROUND(%s-%s,0)=0,"OK","Check")' % (
        xref(sheet, r_, c_), xref("DCF", dcf["base"]["equity"], 3)), "check")
    book.name("base.check_sens", ws, row, SCEN_COL["base"])
    ws.freeze = (5, 2)
    return ws


def build_readme(book):
    model, meta = book.model, book.model["meta"]
    ws = book.add("Read me")
    ws.gridlines = False
    ws.widths = {1: 4, 2: 30, 3: 120}
    row = 1
    ws.put(row, 2, "%s: forecast and valuation model" % meta["company"], "title")
    row += 1
    ws.put(row, 2, meta["one_liner"], "subtitle")
    row += 1
    ws.put(row, 2, "Prepared %s with the Accelerator Agent. Currency: %s. The forecast starts in %s and runs "
                   "for 36 months." % (meta["prepared"], meta["currency"], month_label(meta["start_month"], 0)),
           "note")
    row += 2

    def heading(text):
        ws.put(row, 2, text, "section")
        ws.band(row, 3, 3, "section")

    heading("How to use it")
    row += 1
    for index, text in enumerate((
        "Open the Assumptions sheet. Every blue cell on yellow is an input. Change one and every sheet updates.",
        "Each input says where it comes from: Founder (you told us), Source (a published source, named in the "
        "Source column) or Agent assumption (an estimate, with the reason).",
        "Bear, Base and Bull are the same model run on three sets of inputs: a bad outcome, the expected outcome "
        "and a good outcome.",
        "Summary puts the three cases and the three valuation methods side by side. Start there.",
        "The workbook recalculates when it opens. If a cell looks stale, change any input and change it back.",
    ), 1):
        ws.put(row, 2, "Step %d" % index, "bold")
        ws.put(row, 3, text, "text")
        row += 1
    row += 1
    heading("Colour key")
    row += 1
    for style, sample, text in (
        (("input", "money0"), 1000, "Input. Type over it. Only the Assumptions sheet has these."),
        (("same", "money0"), 1000, "Copies the Base input, or a helper row. You can type over a Bear or Bull copy."),
        (("calc", "money0"), 1000, "Formula. Do not type over it."),
        (("link", "money0"), 1000, "Formula that brings a number from another sheet."),
        (("total", "money0"), 1000, "A total or a headline result."),
    ):
        ws.put(row, 2, sample, style)
        ws.put(row, 3, text, "text")
        row += 1
    row += 1
    heading("The sheets")
    row += 1
    for name, text in (
        ("Summary", "The three cases and the three valuations side by side, plus checks that the model adds up."),
        ("Assumptions", "Every input, with its unit, where it comes from and why."),
        ("Bear, Base, Bull", "36 months of %s, price, revenue, costs line by line, team, profit, tax, cash, "
                             "runway and the break-even month." % meta["unit_plural"]),
        ("Annual", "The monthly sheets added up by year."),
        ("DCF", "Discounted cash flow: future cash turned into today's money, with a sensitivity table."),
        ("VC method", "What an investor can pay today if they need a set return when the company is sold."),
        ("Comparables", "What similar companies are valued at, as a multiple of revenue, with sources."),
    ):
        ws.put(row, 2, name, "bold")
        ws.put(row, 3, text, "text")
        row += 1
    row += 1
    heading("What the model leaves out, on purpose")
    row += 1
    for index, text in enumerate((
        "Customers pay in the month they are billed. There are no unpaid invoices and no stock.",
        "Equipment and set-up costs are counted in full in the month they are paid.",
        "Tax is charged on profit only after earlier losses have been earned back. Sales tax or VAT is not modelled.",
        "Because of the three points above, free cash flow equals operating profit minus tax.",
        "Loans are taken off the valuations, but interest and repayments are not in the monthly forecast.",
        "Years 4 and 5 exist only in the valuations: revenue grows by the two growth inputs and the cash "
        "margin stays at the year 3 level.",
    ), 1):
        ws.put(row, 2, "Not modelled %d" % index, "unit")
        ws.put(row, 3, text, "text")
        row += 1
    row += 1
    heading("Where the inputs come from")
    row += 1
    counts = model["by_basis"]
    for basis in BASES:
        ws.put(row, 2, BASIS_TEXT[basis], "bold")
        ws.put(row, 3, "%d input%s" % (counts[basis], "" if counts[basis] == 1 else "s"), "text")
        row += 1
    ws.put(row, 2, "Comparables", "bold")
    ws.put(row, 3, "%d, each with a source" % len(model["comps"]), "text")
    row += 2
    ws.put(row, 2, "A forecast is a set of assumptions, not a promise. This workbook is a planning tool. It is "
                   "not financial, tax or legal advice.", "note")
    return ws


def build_book(model):
    book = Book(model)
    build_assumptions(book)
    for scen in SCENARIOS:
        build_scenario(book, scen)
    build_annual(book)
    build_dcf(book)
    for scen in SCENARIOS:               # a name for the discount-rate link, used by the summary
        book.name("%s.dcf_rate_link" % scen, "DCF", book.loc["dcf"][scen]["rate"], 3)
    build_vc(book)
    build_comparables(book)
    build_summary(book)
    build_readme(book)
    sheets = {name: {pos: cell for pos, cell in book.sheets[name].cells.items()} for name in SHEET_ORDER}
    engine = Engine(sheets)
    engine.evaluate_all()
    return book


# ------------------------------------------------------------- xlsx writing

BLUE, GREY, GREEN, WHITE, DARK, LIGHT, YELLOW, LINE = (
    "FF1F3FBF", "FF6B7280", "FF1B6E3C", "FFFFFFFF", "FF1F2937", "FFEEF1F5", "FFFFF6D6", "FF9AA3AF")
KINDS = {
    "text": {}, "bold": {"b": 1}, "title": {"b": 1, "sz": 15}, "subtitle": {"sz": 11, "color": GREY},
    "note": {"i": 1, "color": GREY}, "unit": {"color": GREY},
    "section": {"b": 1, "color": WHITE, "fill": DARK},
    "section_center": {"b": 1, "color": WHITE, "fill": DARK, "align": "center"},
    "colhead": {"b": 1, "fill": LIGHT, "border": "bottom", "align": "center"},
    "colhead_left": {"b": 1, "fill": LIGHT, "border": "bottom"},
    "input": {"color": BLUE, "fill": YELLOW, "border": "box"},
    "inputtext": {"color": BLUE, "fill": YELLOW, "border": "box"},
    "same": {"color": GREY}, "calc": {}, "link": {"color": GREEN},
    "total": {"b": 1, "border": "top"}, "check": {"b": 1, "color": GREEN, "align": "center"},
}


def number_formats(symbol):
    cur = '"%s"' % symbol
    return {
        "general": None,
        "money0": '%s#,##0;[Red]-%s#,##0' % (cur, cur),
        "money2": '%s#,##0.00;[Red]-%s#,##0.00' % (cur, cur),
        "pct1": "0.0%", "pct2": "0.00%", "mult": '0.00"x"', "int": "0",
        "num0": "#,##0", "num1": "#,##0.0", "num2": "#,##0.00", "factor": "0.0000",
    }


class Styles(object):
    """Collects the cell formats in use and writes styles.xml."""

    def __init__(self, symbol):
        self.formats = number_formats(symbol)
        self.fonts, self.fills, self.borders, self.numfmts, self.xfs = [], [], [], [], []
        self.index = {}
        self.font(())
        self.fills.extend(['<fill><patternFill patternType="none"/></fill>',
                           '<fill><patternFill patternType="gray125"/></fill>'])
        self.border(None)
        self.xf(("text", "general"))

    def font(self, key):
        spec = dict(key)
        xml = "<font>%s%s<sz val=\"%s\"/><color rgb=\"%s\"/><name val=\"Arial\"/><family val=\"2\"/></font>" % (
            "<b/>" if spec.get("b") else "", "<i/>" if spec.get("i") else "", spec.get("sz", 10),
            spec.get("color", "FF111827"))
        if xml not in self.fonts:
            self.fonts.append(xml)
        return self.fonts.index(xml)

    def fill(self, color):
        if not color:
            return 0
        xml = ('<fill><patternFill patternType="solid"><fgColor rgb="%s"/><bgColor indexed="64"/>'
               '</patternFill></fill>' % color)
        if xml not in self.fills:
            self.fills.append(xml)
        return self.fills.index(xml)

    def border(self, kind):
        side = '<%%s style="thin"><color rgb="%s"/></%%s>' % LINE
        parts = {"left": "<left/>", "right": "<right/>", "top": "<top/>", "bottom": "<bottom/>"}
        for name in {"bottom": ("bottom",), "top": ("top",), "box": ("left", "right", "top", "bottom")}.get(kind, ()):
            parts[name] = side % (name, name)
        xml = "<border>%s%s%s%s<diagonal/></border>" % (parts["left"], parts["right"], parts["top"], parts["bottom"])
        if xml not in self.borders:
            self.borders.append(xml)
        return self.borders.index(xml)

    def xf(self, style):
        if style in self.index:
            return self.index[style]
        kind, fmt = style
        spec = KINDS[kind]
        code = self.formats[fmt]
        fmt_id = 0
        if code:
            if code not in self.numfmts:
                self.numfmts.append(code)
            fmt_id = 164 + self.numfmts.index(code)
        font = self.font(tuple(sorted((k, v) for k, v in spec.items() if k in ("b", "i", "sz", "color"))))
        fill, border = self.fill(spec.get("fill")), self.border(spec.get("border"))
        align = '<alignment horizontal="%s" vertical="center"/>' % spec["align"] if spec.get("align") else \
            '<alignment vertical="center"/>'
        xml = ('<xf numFmtId="%d" fontId="%d" fillId="%d" borderId="%d" xfId="0" applyNumberFormat="1" '
               'applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">%s</xf>'
               % (fmt_id, font, fill, border, align))
        self.xfs.append(xml)
        self.index[style] = len(self.xfs) - 1
        return self.index[style]

    def xml(self):
        numfmts = "".join('<numFmt numFmtId="%d" formatCode="%s"/>' % (164 + i, escape(code, {'"': "&quot;"}))
                          for i, code in enumerate(self.numfmts))
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                '<numFmts count="%d">%s</numFmts><fonts count="%d">%s</fonts><fills count="%d">%s</fills>'
                '<borders count="%d">%s</borders>'
                '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                '<cellXfs count="%d">%s</cellXfs>'
                '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
                '</styleSheet>' % (len(self.numfmts), numfmts, len(self.fonts), "".join(self.fonts),
                                   len(self.fills), "".join(self.fills), len(self.borders),
                                   "".join(self.borders), len(self.xfs), "".join(self.xfs)))


def _number_text(value):
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, int):
        return str(value)
    if value == int(value) and abs(value) < 1e15:
        return str(int(value))
    return repr(float(value))


def sheet_xml(sheet, styles, strings, first):
    rows = {}
    for (row, col), cell in sheet.cells.items():
        rows.setdefault(row, []).append((col, cell))
    max_row = max(rows) if rows else 1
    max_col = max(col for cells in rows.values() for col, _ in cells) if rows else 1
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
           '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>'
           '<dimension ref="A1:%s"/>' % a1(max_row, max_col)]
    view = '<sheetView workbookViewId="0"%s%s>' % (' tabSelected="1"' if first else "",
                                                   "" if sheet.gridlines else ' showGridLines="0"')
    if sheet.freeze:
        row, col = sheet.freeze
        top_left = a1(row, col)
        attrs = ""
        if col > 1:
            attrs += ' xSplit="%d"' % (col - 1)
        if row > 1:
            attrs += ' ySplit="%d"' % (row - 1)
        pane = "bottomRight" if (col > 1 and row > 1) else ("bottomLeft" if row > 1 else "topRight")
        view += ('<pane%s topLeftCell="%s" activePane="%s" state="frozen"/>'
                 '<selection pane="%s" activeCell="%s" sqref="%s"/>' % (attrs, top_left, pane, pane, top_left,
                                                                         top_left))
    out.append("<sheetViews>%s</sheetView></sheetViews>" % view)
    out.append('<sheetFormatPr defaultRowHeight="15"/>')
    if sheet.widths:
        out.append("<cols>%s</cols>" % "".join(
            '<col min="%d" max="%d" width="%s" customWidth="1"/>' % (col, col, width)
            for col, width in sorted(sheet.widths.items())))
    out.append("<sheetData>")
    for row in sorted(rows):
        out.append('<row r="%d">' % row)
        for col, cell in sorted(rows[row], key=lambda item: item[0]):
            ref, style = a1(row, col), styles.xf(cell["s"])
            if "f" in cell:
                value = cell["value"]
                formula = escape(cell["f"])
                if isinstance(value, str):
                    out.append('<c r="%s" s="%d" t="str"><f>%s</f><v>%s</v></c>' % (ref, style, formula, escape(value)))
                elif isinstance(value, bool):
                    out.append('<c r="%s" s="%d" t="b"><f>%s</f><v>%d</v></c>' % (ref, style, formula, value))
                else:
                    out.append('<c r="%s" s="%d"><f>%s</f><v>%s</v></c>' % (ref, style, formula, _number_text(value)))
            elif cell["v"] is None:
                out.append('<c r="%s" s="%d"/>' % (ref, style))
            elif isinstance(cell["v"], str):
                if cell["v"] not in strings:
                    strings[cell["v"]] = len(strings)
                out.append('<c r="%s" s="%d" t="s"><v>%d</v></c>' % (ref, style, strings[cell["v"]]))
            else:
                out.append('<c r="%s" s="%d"><v>%s</v></c>' % (ref, style, _number_text(cell["v"])))
        out.append("</row>")
    out.append("</sheetData>")
    out.append('<pageMargins left="0.5" right="0.5" top="0.6" bottom="0.6" header="0.3" footer="0.3"/>')
    out.append('<pageSetup orientation="landscape" fitToWidth="1" fitToHeight="0"/>')
    out.append("</worksheet>")
    return "".join(out)


def write_xlsx(book, path):
    meta = book.model["meta"]
    styles, strings = Styles(meta["symbol"]), {}
    parts = {}
    for index, name in enumerate(SHEET_ORDER, 1):
        parts["xl/worksheets/sheet%d.xml" % index] = sheet_xml(book.sheets[name], styles, strings, index == 1)
    ordered = sorted(strings, key=strings.get)
    parts["xl/sharedStrings.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="%d" uniqueCount="%d">%s</sst>'
        % (len(ordered), len(ordered),
           "".join('<si><t xml:space="preserve">%s</t></si>' % escape(text) for text in ordered)))
    parts["xl/styles.xml"] = styles.xml()
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    parts["xl/workbook.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="%s">'
        '<workbookPr/><bookViews><workbookView xWindow="0" yWindow="0" windowWidth="28800" windowHeight="16000" '
        'activeTab="0"/></bookViews><sheets>%s</sheets><calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>'
        % (rel, "".join('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (escape(name), i, i)
                        for i, name in enumerate(SHEET_ORDER, 1))))
    count = len(SHEET_ORDER)
    parts["xl/_rels/workbook.xml.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s'
        '<Relationship Id="rId%d" Type="%s/styles" Target="styles.xml"/>'
        '<Relationship Id="rId%d" Type="%s/sharedStrings" Target="sharedStrings.xml"/></Relationships>'
        % ("".join('<Relationship Id="rId%d" Type="%s/worksheet" Target="worksheets/sheet%d.xml"/>' % (i, rel, i)
                   for i in range(1, count + 1)), count + 1, rel, count + 2, rel))
    parts["_rels/.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="%s/officeDocument" Target="xl/workbook.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/'
        'core-properties" Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" Type="%s/extended-properties" Target="docProps/app.xml"/></Relationships>'
        % (rel, rel))
    stamp = "%sT00:00:00Z" % meta["prepared"]
    parts["docProps/core.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        '<dc:title>%s: forecast and valuation model</dc:title><dc:creator>Accelerator Agent</dc:creator>'
        '<dcterms:created xsi:type="dcterms:W3CDTF">%s</dcterms:created>'
        '<dcterms:modified xsi:type="dcterms:W3CDTF">%s</dcterms:modified></cp:coreProperties>'
        % (escape(meta["company"]), stamp, stamp))
    parts["docProps/app.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        '<Application>Accelerator Agent</Application></Properties>')
    main = "application/vnd.openxmlformats-officedocument.spreadsheetml"
    parts["[Content_Types].xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="%s.sheet.main+xml"/>%s'
        '<Override PartName="/xl/styles.xml" ContentType="%s.styles+xml"/>'
        '<Override PartName="/xl/sharedStrings.xml" ContentType="%s.sharedStrings+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.'
        'core-properties+xml"/>'
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.'
        'extended-properties+xml"/></Types>'
        % (main, "".join('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="%s.worksheet+xml"/>'
                         % (i, main) for i in range(1, count + 1)), main, main))
    order = ["[Content_Types].xml", "_rels/.rels", "docProps/app.xml", "docProps/core.xml", "xl/workbook.xml",
             "xl/_rels/workbook.xml.rels", "xl/styles.xml", "xl/sharedStrings.xml"]
    order += ["xl/worksheets/sheet%d.xml" % i for i in range(1, count + 1)]
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".tmp-", suffix=".xlsx")
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as archive:
            for name in order:
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))   # fixed: same input, same file
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                archive.writestr(info, parts[name].encode("utf-8"))
        mask = os.umask(0)
        os.umask(mask)
        os.chmod(tmp, 0o666 & ~mask)        # mkstemp makes the file private; use the normal permissions
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


# ------------------------------------------------------------------ results

def cell_value(book, name):
    sheet, row, col = book.names[name]
    cell = book.sheets[sheet].cells[(row, col)]
    return cell["value"] if "f" in cell else cell["v"]


def summarise(book, warnings):
    """The headline numbers, read back from the evaluated workbook."""
    model, meta = book.model, book.model["meta"]

    def get(name):
        value = cell_value(book, name)
        return round(value, 6) if isinstance(value, float) else value

    scenarios = {}
    for scen in SCENARIOS:
        g = lambda key, scen=scen: get("%s.%s" % (scen, key))  # noqa: E731
        years = lambda key, g=g: [g("%s_y%d" % (key, i)) for i in (1, 2, 3)]  # noqa: E731
        enough = get("comps.enough") == 1
        scenarios[scen] = {
            "story": model["stories"][scen],
            "revenue": years("revenue"), "customers_end": years("customers_end"),
            "gross_profit": years("gross_profit"), "gross_margin": years("gross_margin"),
            "operating_costs": years("opex"), "operating_profit": years("op_profit"), "tax": years("tax"),
            "free_cash_flow": years("fcf"), "investment_received": years("invest"),
            "cash_end": years("cash_end"), "team_size_end": years("headcount"),
            "total_revenue_36_months": g("total_revenue"), "break_even_month": g("break_even_month"),
            "cash_out_month": g("cash_out_month"), "runway_months": g("runway_months"),
            "lowest_cash": g("lowest_cash"), "funding_gap": g("funding_gap"), "cash_end_month_36": g("cash_end_36"),
            "dcf": {
                "discount_rate": g("dcf_rate_link"), "terminal_growth": model["inputs"]["terminal_growth"][
                    "values"][SCENARIOS.index(scen)],
                "revenue_years_1_to_5": [g("dcf_revenue_y%d" % i) for i in range(1, 6)],
                "free_cash_flow_years_1_to_5": [g("dcf_fcf_y%d" % i) for i in range(1, 6)],
                "present_value_years_1_to_5": g("dcf_sum_pv"), "terminal_value": g("dcf_terminal"),
                "present_value_of_terminal_value": g("dcf_pv_terminal"), "enterprise_value": g("dcf_enterprise"),
                "cash_today": g("dcf_cash"), "debt_today": g("dcf_debt"), "value_of_company": g("dcf_equity"),
                "terminal_value_share": g("dcf_terminal_share"),
            },
            "vc_method": {
                "exit_year": g("vc_exit_year"), "exit_revenue": g("vc_exit_revenue"),
                "exit_multiple": g("vc_exit_multiple"), "exit_value": g("vc_exit_value"),
                "target_return_multiple": g("vc_target_multiple"), "implied_yearly_return": g("vc_implied_return"),
                "post_money_before_dilution": g("vc_post_money_raw"), "future_dilution": g("vc_dilution"),
                "post_money": g("vc_post_money"), "investment": g("vc_investment"),
                "pre_money": g("vc_pre_money"), "investor_share_today": g("vc_investor_share"),
                "investor_share_at_exit": g("vc_investor_share_exit"),
                "pre_money_without_dilution": g("vc_pre_money_raw"),
            },
            "comparables": ({
                "status": "shown", "discount": g("comps_discount"), "multiple_used": g("comps_multiple_used"),
                "revenue_year": g("comps_year"), "revenue": g("comps_revenue"),
                "value_of_business_today": g("comps_value_now"), "value_of_company": g("comps_equity"),
            } if enough else {"status": "not_enough_public_comparables", "value_of_company": None}),
        }
    enough = get("comps.enough") == 1
    summary = {
        "schema_version": SCHEMA_VERSION, "company": meta["company"], "currency": meta["currency"],
        "prepared": meta["prepared"], "start_month": meta["start_month"], "months": MONTHS,
        "note": "Numbers are the cached values of the workbook's formulas, computed by build_model.py with the "
                "same formulas. Rates and shares are fractions: 0.5 means 50 percent.",
        "scenarios": scenarios,
        "comparables": {"count": int(get("comps.count")), "needed": int(get("comps.needed")),
                        "status": ENOUGH if enough else NOT_ENOUGH,
                        "lowest": get("comps.low") if enough else None,
                        "median": get("comps.median") if enough else None,
                        "highest": get("comps.high") if enough else None,
                        "list": [{k: c[k] for k in ("name", "kind", "multiple", "as_of", "source_id")}
                                 for c in model["comps"]]},
        "sensitivity_base_case": {
            "discount_rates": [get("sens.rate%d" % i) for i in range(5)],
            "terminal_growth": [get("sens.growth%d" % j) for j in range(3)],
            "value_of_company": [[get("sens.r%d.g%d" % (i, j)) for j in range(3)] for i in range(5)],
        },
        "checks": {scen: {key: get("%s.%s" % (scen, key)) for key in ("check_cash", "check_annual",
                                                                       "check_customers")}
                   for scen in SCENARIOS},
        "inputs_by_basis": dict(model["by_basis"]),
        "inputs": input_list(model),
        "warnings": list(warnings),
        "cells": {name: "%s!%s" % (sheet, a1(row, col)) for name, (sheet, row, col) in sorted(book.names.items())},
    }
    summary["checks"]["base"]["check_sens"] = get("base.check_sens")
    return summary


def input_list(model):
    """Every input as the model used it, so a reader can trace a result without opening the workbook."""
    out = []

    def add(key, item, label):
        out.append({"key": key, "label": label, "unit": item["unit"], "bear": item["raw"][0],
                    "base": item["raw"][1], "bull": item["raw"][2], "basis": item["basis"],
                    "source_id": item["source_id"], "why": item["why"]})

    for key, item in model["inputs"].items():
        add(key, item, item["label"])
    for group, (first, _u1, second, _u2, _label) in LINE_GROUPS.items():
        for index, line in enumerate(model["lines"][group]):
            add("%s[%d].%s" % (group, index, first), line["first"], line["label"])
            add("%s[%d].%s" % (group, index, second), line["second"], "%s: %s" % (line["label"], second.replace("_", " ")))
    return out


def model_warnings(book):
    """Judgement checks on the finished model. They do not stop the build."""
    out = []
    rev = {scen: cell_value(book, "%s.revenue_y3" % scen) for scen in SCENARIOS}
    if rev["base"] > 0 and rev["bear"] > BEAR_GAP_WARN * rev["base"]:
        out.append("Bear year-3 revenue is %.0f percent of base. A bear case is a bad outcome, not base minus a "
                   "little: change the drivers that would really go wrong." % (100 * rev["bear"] / rev["base"]))
    if not rev["bear"] <= rev["base"] <= rev["bull"]:
        out.append("Year-3 revenue is not in the order bear, base, bull. Check the three sets of inputs.")
    if cell_value(book, "base.cash_out_month") != 0:
        out.append("In the base case cash falls below zero in month %d and the plan needs %.0f more. Either the "
                   "plan changes or the founder must say where that money comes from."
                   % (cell_value(book, "base.cash_out_month"), cell_value(book, "base.funding_gap")))
    if cell_value(book, "base.dcf_terminal_share") > 0.75:
        out.append("In the base case %.0f percent of the DCF value comes from the terminal value. Say this "
                   "plainly in the explanation." % (100 * cell_value(book, "base.dcf_terminal_share")))
    if cell_value(book, "base.vc_pre_money") < 0:
        out.append("The VC method gives a pre-money value below zero in the base case: the investment asked for "
                   "is more than the method supports. Say so; do not hide it.")
    elif cell_value(book, "base.vc_investor_share") > 0.5:
        out.append("On the VC method the investor would need %.0f percent of the company in the base case. A "
                   "share above half means this investment does not fit venture-style returns. Say so, and "
                   "say which kind of funding fits better." % (100 * cell_value(book, "base.vc_investor_share")))
    if cell_value(book, "comps.enough") != 1:
        out.append("%s: %d found, %d needed. The comparables method is not shown."
                   % (NOT_ENOUGH, cell_value(book, "comps.count"), cell_value(book, "comps.needed")))
    for scen in SCENARIOS:
        for key in ("check_cash", "check_annual", "check_customers"):
            if cell_value(book, "%s.%s" % (scen, key)) != "OK":
                out.append("Internal check %s failed in the %s case. This is a bug in the model." % (key, scen))
    return out


# ------------------------------------------------------------ verification

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "p": "http://schemas.openxmlformats.org/package/2006/relationships"}


def read_xlsx(path):
    """Read a workbook written by this script back into {sheet: {(row, col): cell}}."""
    with zipfile.ZipFile(path) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError("Corrupt zip member: %s" % bad)
        xml = {name: ET.fromstring(archive.read(name)) for name in archive.namelist()}
    strings = ["".join(t.text or "" for t in si.iter("{%s}t" % NS["m"]))
               for si in xml["xl/sharedStrings.xml"].findall("m:si", NS)]
    targets = {rel.get("Id"): rel.get("Target") for rel in xml["xl/_rels/workbook.xml.rels"].findall("p:Relationship", NS)}
    sheets, order = {}, []
    for sheet in xml["xl/workbook.xml"].find("m:sheets", NS):
        name = sheet.get("name")
        part = "xl/" + targets[sheet.get("{%s}id" % NS["r"])]
        cells = {}
        for c in xml[part].iter("{%s}c" % NS["m"]):
            m = re.match(r"^([A-Z]+)(\d+)$", c.get("r"))
            pos = (int(m.group(2)), col_number(m.group(1)))
            f, v, kind = c.find("m:f", NS), c.find("m:v", NS), c.get("t")
            text = v.text if v is not None else None
            if kind == "s":
                value = strings[int(text)]
            elif kind == "str":
                value = text or ""
            elif kind == "b":
                value = text == "1"
            elif text is None:
                value = None
            else:
                value = float(text)
            cell = {"style": int(c.get("s", 0))}
            if f is not None:
                cell["f"], cell["cached"], cell["has_cache"] = f.text or "", value, v is not None
            else:
                cell["v"] = value
            cells[pos] = cell
        sheets[name] = cells
        order.append(name)
    calc = xml["xl/workbook.xml"].find("m:calcPr", NS)
    return {"sheets": sheets, "order": order, "full_calc": calc is not None and calc.get("fullCalcOnLoad") == "1",
            "parts": sorted(xml)}


def same_value(a, b, tolerance=1e-9):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(a - b) <= tolerance * max(1.0, abs(a), abs(b))
    return a == b


def verify_xlsx(path):
    """Independent re-read of a built workbook. Returns (facts, problems)."""
    book = read_xlsx(path)
    problems = []
    sheets = book["sheets"]
    if tuple(book["order"]) != SHEET_ORDER:
        problems.append("Sheets are %s, expected %s." % (book["order"], list(SHEET_ORDER)))
    if not book["full_calc"]:
        problems.append("The workbook is not set to recalculate on load.")
    engine = Engine(sheets)
    formulas = literals = dangling = 0
    for name, cells in sheets.items():
        for (row, col), cell in cells.items():
            if "f" not in cell:
                continue
            formulas += 1
            where = "%s!%s" % (name, a1(row, col))
            if not cell["has_cache"]:
                problems.append("%s has no cached value." % where)
            if isinstance(cell["cached"], str) and cell["cached"].startswith("#"):
                problems.append("%s caches the error %s." % (where, cell["cached"]))
            try:
                tree = engine.tree(cell["f"])
            except ValueError as exc:
                problems.append("%s does not parse: %s" % (where, exc))
                continue
            for number in formula_literals(cell["f"]):
                if number not in (0.0, 1.0):
                    literals += 1
                    problems.append("%s has the number %g typed inside its formula: %s" % (where, number, cell["f"]))
            for sheet, r, c, in_range in formula_refs(tree, name):
                if sheet not in sheets:
                    problems.append("%s refers to a sheet that does not exist: %s" % (where, sheet))
                elif (r, c) not in sheets[sheet] and not in_range:
                    dangling += 1
                    problems.append("%s refers to %s!%s, which is not a cell of the model." % (where, sheet, a1(r, c)))
    try:
        engine.evaluate_all()
    except ValueError as exc:
        problems.append(str(exc))
    else:
        for name, cells in sheets.items():
            for (row, col), cell in cells.items():
                if "f" in cell and not same_value(cell["value"], cell["cached"]):
                    problems.append("%s!%s: cached %r but the formula gives %r." % (
                        name, a1(row, col), cell["cached"], cell["value"]))
    facts = {"sheets": len(sheets), "formulas": formulas, "cells": sum(len(c) for c in sheets.values())}
    return facts, problems, book, engine


# ---------------------------------------------------------------- commands

def find_default(path, name):
    """sources.json and state.json live one folder above the stage folder."""
    candidate = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(path))), name)
    return candidate if os.path.isfile(candidate) else None


def build(assumptions_path, out_path=None, summary_path=None, sources_path=None, state_path=None,
          require_sources=True):
    data = read_json(assumptions_path)
    folder = os.path.dirname(os.path.abspath(assumptions_path))
    sources_path = sources_path or find_default(assumptions_path, "sources.json")
    sources = load_sources(sources_path) if sources_path else None
    if sources is None and require_sources:
        raise InputError(["No sources.json found. Pass --sources <path to the project's sources.json> so every "
                          "source_id can be checked."])
    state_path = state_path or find_default(assumptions_path, "state.json")
    capital = None
    if state_path:
        state = read_json(state_path)
        capital = (state.get("founder") or {}).get("capital_usd") if isinstance(state, dict) else None
        if capital is not None and str((data.get("meta") or {}).get("currency", "")).upper() != "USD":
            capital = None                   # intake capital is in USD; do not compare across currencies
    model, warnings = validate(data, sources, capital)
    book = build_book(model)
    warnings = warnings + model_warnings(book)
    out_path = out_path or os.path.join(folder, "model.xlsx")
    write_xlsx(book, out_path)
    facts, problems, _, _ = verify_xlsx(out_path)        # re-open the file just written and re-check it
    if problems:
        raise RuntimeError("The workbook failed its own check: " + "; ".join(problems[:5]))
    summary = summarise(book, warnings)
    summary["workbook"] = {"file": os.path.basename(out_path), "sheets": facts["sheets"],
                           "formula_cells": facts["formulas"], "verified": True,
                           "verified_means": "Re-opened after writing: every formula parses, points at real "
                                             "cells, has no number typed inside it other than 0 or 1, and "
                                             "equals its cached value when recalculated."}
    if summary_path is None:
        summary_path = os.path.join(os.path.dirname(os.path.abspath(out_path)), "model-summary.json")
    if summary_path:
        with open(summary_path, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
    return book, summary, out_path, summary_path


def money(value, currency):
    return "%s %s" % (currency, "{:,.0f}".format(value)) if isinstance(value, (int, float)) else str(value)


def print_report(summary, out_path, summary_path):
    cur = summary["currency"]
    print("ok: wrote %s" % out_path)
    if summary_path:
        print("ok: wrote %s" % summary_path)
    print("%-34s %16s %16s %16s" % ("", "bear", "base", "bull"))
    rows = (
        ("Revenue, year 3", lambda s: money(s["revenue"][2], cur)),
        ("Break-even month (0 = none)", lambda s: "%d" % s["break_even_month"]),
        ("Cash below zero in month (0 = no)", lambda s: "%d" % s["cash_out_month"]),
        ("Runway, months", lambda s: "%d" % s["runway_months"]),
        ("DCF value", lambda s: money(s["dcf"]["value_of_company"], cur)),
        ("VC method pre-money", lambda s: money(s["vc_method"]["pre_money"], cur)),
        ("Comparables value", lambda s: money(s["comparables"]["value_of_company"], cur)
         if s["comparables"]["status"] == "shown" else NA),
    )
    for label, show in rows:
        print("%-34s %16s %16s %16s" % ((label,) + tuple(show(summary["scenarios"][s]) for s in SCENARIOS)))
    if summary["comparables"]["status"] == NOT_ENOUGH:
        print("comparables: %s" % NOT_ENOUGH)
    for warning in summary["warnings"]:
        print("warning: %s" % warning)


# ---------------------------------------------------------------- self-test

def tiny_case():
    """A case small enough to check on paper. The working is in tests/hand-check/README.md."""
    def item(value, unit, label):
        return {"value": value, "unit": unit, "label": label, "basis": "agent_assumption", "source_id": None,
                "why": "Round number chosen so the case can be checked by hand."}
    drivers = {key: item(0, spec[0], spec[4]) for key, spec in DRIVERS.items()}
    valuation = {key: item(0, spec[0], spec[4]) for key, spec in VALUATION.items()}
    for key, value in (("starting_cash", 1000), ("starting_customers", 10), ("launch_month", 1),
                       ("price_per_customer", 100), ("variable_cost_per_customer", 20), ("tax_rate", 20),
                       ("round_amount", 1500)):
        drivers[key]["value"] = value
    for key, value in (("discount_rate", 25), ("sensitivity_step_rate", 5), ("sensitivity_step_growth", 1),
                       ("exit_year", 5), ("exit_revenue_multiple", 2), ("target_return_multiple", 4),
                       ("future_dilution", 25), ("comps_revenue_year", 1), ("comps_discount", 50),
                       ("min_comparables", 3)):
        valuation[key]["value"] = value
    comps = [{"name": "Comparable %s" % letter, "kind": "listed_company", "metric": "ev_to_revenue",
              "multiple": multiple, "as_of": "2026-12-01", "source_id": "S1", "note": "Test value."}
             for letter, multiple in (("A", 1.0), ("B", 2.0), ("C", 4.0))]
    return {
        "schema_version": 1,
        "meta": {"company": "Hand check", "one_liner": "Ten customers at 100 a month, checked on paper.",
                 "currency": "USD", "unit_singular": "customer", "unit_plural": "customers",
                 "start_month": "2027-01", "prepared": "2026-12-01"},
        "scenarios": {s: {"story": "The same inputs in all three cases, so each case gives one answer."}
                      for s in SCENARIOS},
        "drivers": drivers, "valuation": valuation,
        "running_costs": [{"label": "Rent", "amount": item(300, "currency_per_month", "Rent"),
                           "start_month": item(1, "month_number", "Rent")}],
        "one_off_costs": [{"label": "Set-up", "amount": item(2000, "currency", "Set-up"),
                           "month": item(1, "month_number", "Set-up")}],
        "team": [],
        "comparables": comps,
    }


TINY_SOURCES = {"S1": {"id": "S1", "url": "https://example.com/test", "title": "Test source",
                       "publisher": "Test", "retrieved": "2026-12-01"}}
TINY_EXPECTED = {     # worked by hand in tests/hand-check/README.md
    "base.revenue_y1": 12000.0, "base.fcf_y1": 3200.0, "base.fcf_y2": 4800.0, "base.fcf_y3": 4800.0,
    "base.tax_y1": 800.0, "base.cash_end_36": 13800.0, "base.break_even_month": 2.0, "base.cash_out_month": 1.0,
    "base.runway_months": 0.0, "base.lowest_cash": -500.0, "base.funding_gap": 500.0,
    "base.dcf_sum_pv": 11628.544, "base.dcf_terminal": 19200.0, "base.dcf_pv_terminal": 6291.456,
    "base.dcf_enterprise": 17920.0, "base.dcf_equity": 18920.0,
    "base.vc_exit_value": 24000.0, "base.vc_post_money_raw": 6000.0, "base.vc_post_money": 4500.0,
    "base.vc_pre_money": 3000.0, "comps.median": 2.0, "base.comps_equity": 13000.0,
}


def self_test():
    here = os.path.dirname(os.path.abspath(__file__))
    assets = os.path.join(os.path.dirname(here), "assets")
    sample, sample_sources = os.path.join(assets, "sample-assumptions.json"), os.path.join(assets, "sample-sources.json")
    results = []

    def check(name, condition, detail=""):
        results.append(bool(condition))
        print("%s  %s%s" % ("ok  " if condition else "FAIL", name, (" :: " + detail) if detail and not condition else ""))

    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "model.xlsx")
        book, summary, _, summary_path = build(sample, out, None, sample_sources)
        check("sample builds", os.path.getsize(out) > 20000)
        check("summary file is written", os.path.isfile(summary_path))
        facts, problems, read, engine = verify_xlsx(out)
        check("workbook re-opens: %d sheets, %d formulas" % (facts["sheets"], facts["formulas"]), facts["formulas"] > 4000)
        check("every formula parses, has a cached value and points at real cells; no numbers typed in formulas; "
              "cached values equal a fresh recalculation", not problems, "; ".join(problems[:5]))
        base = summary["scenarios"]["base"]
        bear, bull = summary["scenarios"]["bear"], summary["scenarios"]["bull"]
        check("revenue is ordered bear < base < bull in every year",
              all(bear["revenue"][i] < base["revenue"][i] < bull["revenue"][i] for i in range(3)))
        check("built-in checks all say OK", all(v == "OK" for s in summary["checks"].values() for v in s.values()),
              json.dumps(summary["checks"]))
        check("sensitivity middle cell equals the base DCF value",
              same_value(summary["sensitivity_base_case"]["value_of_company"][2][1], base["dcf"]["value_of_company"], 1e-9))
        check("VC method: investor's multiple at exit equals the target",
              all(same_value(cell_value(book, "%s.vc_investor_multiple" % s), cell_value(book, "%s.vc_target_multiple" % s), 1e-9)
                  for s in SCENARIOS))
        check("comparables are shown for the sample", summary["comparables"]["status"] == ENOUGH)

        # Live link: change one input in the file as read back and recalculate.
        sheets = read["sheets"]
        price_row = book.loc["price_per_customer"]
        before = cell_value(book, "base.revenue_y3")
        old = sheets["Assumptions"][(price_row, 4)]["v"]
        sheets["Assumptions"][(price_row, 4)]["v"] = old * 2
        engine.reset()
        engine.evaluate_all()
        sheet, row, col = book.names["base.revenue_y3"]
        check("doubling the base price input doubles base revenue (formulas are live)",
              same_value(sheets[sheet][(row, col)]["value"], before * 2, 1e-9))
        sheet, row, col = book.names["bear.revenue_y3"]
        check("and leaves the bear case alone (it has its own price)",
              same_value(sheets[sheet][(row, col)]["value"], cell_value(book, "bear.revenue_y3"), 1e-9))

        out2 = os.path.join(tmp, "again.xlsx")
        build(sample, out2, "", sample_sources)
        with open(out, "rb") as f1, open(out2, "rb") as f2:
            check("same input gives the same file, byte for byte", f1.read() == f2.read())

        data = read_json(sample)
        sources = load_sources(sample_sources)
        no_comps = copy.deepcopy(data)
        no_comps["comparables"] = no_comps["comparables"][:1]
        path = os.path.join(tmp, "no-comps.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(no_comps, fh)
        book2, summary2, out3, _ = build(path, os.path.join(tmp, "no-comps.xlsx"), "", sample_sources)
        check("too few comparables: the method says so and gives no number",
              summary2["comparables"]["status"] == NOT_ENOUGH
              and summary2["scenarios"]["base"]["comparables"]["value_of_company"] is None
              and cell_value(book2, "base.summary_comps") == NA
              and cell_value(book2, "comps.status") == NOT_ENOUGH)
        check("too few comparables: the workbook still verifies", not verify_xlsx(out3)[1])

        def rejected(change, fragment):
            broken = copy.deepcopy(data)
            change(broken)
            try:
                validate(broken, sources)
            except InputError as exc:
                return fragment in str(exc)
            return False

        check("rejects an input with no basis",
              rejected(lambda d: d["drivers"]["cac"].pop("basis"), "basis must be one of"))
        check("rejects an input with no reason",
              rejected(lambda d: d["drivers"]["cac"].update(why=""), "why is required"))
        check("rejects basis `source` without a source id",
              rejected(lambda d: d["drivers"]["cac"].update(basis="source", source_id=None), "needs a source_id"))
        check("rejects a source id that is not in the ledger",
              rejected(lambda d: d["drivers"]["cac"].update(basis="source", source_id="S999"), "not in sources.json"))
        check("rejects a comparable without a source",
              rejected(lambda d: d["comparables"][0].update(source_id=""), "comparable without a source"))
        check("rejects a discount rate at or below terminal growth",
              rejected(lambda d: d["valuation"]["discount_rate"].update(value=2), "must be above"))
        check("rejects a wrong unit",
              rejected(lambda d: d["drivers"]["monthly_churn"].update(unit="percent"), "unit must be"))
        soft = copy.deepcopy(data)
        soft["drivers"]["monthly_churn"]["value"] = dict(soft["drivers"]["monthly_churn"]["value"], bear=5.1)
        soft["drivers"]["price_per_customer"]["value"] = dict(soft["drivers"]["price_per_customer"]["value"], bear=345)
        soft["drivers"]["launch_month"]["value"] = 1
        for year in (1, 2, 3):
            key = "new_customers_per_month_y%d" % year
            soft["drivers"][key]["value"] = dict(soft["drivers"][key]["value"],
                                                 bear=soft["drivers"][key]["value"]["base"] * 0.95)
        model, _ = validate(soft, sources)
        check("warns when the bear case is only a little worse than base",
              any("bad outcome" in w for w in model_warnings(build_book(model))))

        # The case worked by hand.
        model, _ = validate(tiny_case(), TINY_SOURCES)
        tiny = build_book(model)
        wrong = ["%s: got %r, by hand %r" % (name, cell_value(tiny, name), expected)
                 for name, expected in TINY_EXPECTED.items()
                 if abs(cell_value(tiny, name) - expected) > 0.005]
        check("hand-checked case matches the paper working to the cent (%d numbers)" % len(TINY_EXPECTED),
              not wrong, "; ".join(wrong))

    passed = sum(results)
    print("%s: %d of %d checks passed" % ("self-test passed" if passed == len(results) else "self-test FAILED",
                                          passed, len(results)))
    return 0 if passed == len(results) else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the forecast and valuation workbook from assumptions.json.")
    parser.add_argument("assumptions", nargs="?", help="Path to assumptions.json.")
    parser.add_argument("--out", help="Where to write the workbook. Default: model.xlsx next to the assumptions.")
    parser.add_argument("--summary", help="Where to write the headline numbers as JSON. Default: "
                                          "model-summary.json next to the workbook.")
    parser.add_argument("--sources", help="The project's sources.json. Default: one folder above the assumptions.")
    parser.add_argument("--state", help="The project's state.json. Default: one folder above the assumptions.")
    parser.add_argument("--check", action="store_true", help="Validate the assumptions and stop.")
    parser.add_argument("--verify", metavar="XLSX", help="Re-open a workbook built by this script and re-check it.")
    parser.add_argument("--self-test", action="store_true", help="Build the bundled sample and check the result.")
    args = parser.parse_args(argv)
    sys.setrecursionlimit(20000)
    try:
        if args.self_test:
            return self_test()
        if args.verify:
            facts, problems, _, _ = verify_xlsx(args.verify)
            for problem in problems[:40]:
                print("error: %s" % problem)
            if problems:
                return 2
            print("ok: %d sheets, %d formulas. Every formula parses, points at real cells and matches its "
                  "cached value." % (facts["sheets"], facts["formulas"]))
            return 0
        if not args.assumptions:
            parser.error("give the path to assumptions.json, or use --self-test")
        if args.check:
            data = read_json(args.assumptions)
            sources_path = args.sources or find_default(args.assumptions, "sources.json")
            if not sources_path:
                raise InputError(["No sources.json found. Pass --sources <path>."])
            _, warnings = validate(data, load_sources(sources_path))
            for warning in warnings:
                print("warning: %s" % warning)
            print("ok: assumptions are valid.")
            return 0
        _, summary, out_path, summary_path = build(args.assumptions, args.out, args.summary, args.sources, args.state)
        print_report(summary, out_path, summary_path)
        return 0
    except InputError as exc:
        for problem in exc.problems:
            print("error: %s" % problem)
        return 1
    except (RuntimeError, ValueError) as exc:
        print("error: %s" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
