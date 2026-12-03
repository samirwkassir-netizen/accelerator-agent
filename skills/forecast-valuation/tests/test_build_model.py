#!/usr/bin/env python3
"""Tests for scripts/build_model.py. Standard library only.

Run from anywhere:  python3 tests/test_build_model.py

What is checked:
  1. the script's own --self-test;
  2. the sample workbook against tests/independent_model.py, to the cent;
  3. the hand-checked case in tests/hand-check/ against the paper working;
  4. 40 random sets of assumptions: each workbook must verify, and must agree
     with the independent model to the cent.
"""

import contextlib
import copy
import io
import json
import os
import random
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SKILL, "scripts"))
sys.path.insert(0, HERE)
sys.setrecursionlimit(20000)

import build_model  # noqa: E402
import independent_model  # noqa: E402

SAMPLE = os.path.join(SKILL, "assets", "sample-assumptions.json")
SAMPLE_SOURCES = os.path.join(SKILL, "assets", "sample-sources.json")
CENT = 0.005


def load(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def workbook_values(data, sources):
    """Build a workbook in a temp folder, verify it, and return {name: value} read back from the file."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "assumptions.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle)
        sources_path = os.path.join(tmp, "sources.json")
        with open(sources_path, "w", encoding="utf-8") as handle:
            json.dump({"schema_version": 1, "sources": list(sources.values())}, handle)
        book, summary, out, _ = build_model.build(path, os.path.join(tmp, "model.xlsx"), "", sources_path)
        facts, problems, read, _ = build_model.verify_xlsx(out)
        values = {}
        for name, (sheet, row, col) in book.names.items():
            cell = read["sheets"][sheet][(row, col)]
            values[name] = cell["cached"] if "f" in cell else cell["v"]
        return values, problems, summary


def differences(workbook, independent):
    out = []
    for name, expected in independent.items():
        got = workbook[name]
        if isinstance(expected, str) or isinstance(got, str):
            if got != expected:
                out.append("%s: workbook %r, independent %r" % (name, got, expected))
        elif abs(got - expected) > CENT:
            out.append("%s: workbook %.6f, independent %.6f" % (name, got, expected))
    return out


def random_case(rng):
    """A random but valid set of assumptions, different in every case and every input."""
    data = copy.deepcopy(load(SAMPLE))

    def three(low, high, digits=2, whole=False):
        values = [rng.randint(low, high) if whole else round(rng.uniform(low, high), digits) for _ in range(3)]
        return {"bear": values[0], "base": values[1], "bull": values[2]}

    d, v = data["drivers"], data["valuation"]
    d["starting_cash"]["value"] = three(0, 60000)
    d["starting_customers"]["value"] = three(0, 40, 1)
    d["launch_month"]["value"] = three(1, 9, whole=True)
    for year in (1, 2, 3):
        d["new_customers_per_month_y%d" % year]["value"] = three(0, 12, 2)
    d["monthly_churn"]["value"] = three(0, 25, 2)
    d["price_per_customer"]["value"] = three(5, 900, 2)
    d["annual_price_increase"]["value"] = three(-10, 20, 1)
    d["variable_cost_per_customer"]["value"] = three(0, 300, 2)
    d["cost_of_sales_pct"]["value"] = three(0, 30, 1)
    d["cac"]["value"] = three(0, 800, 2)
    d["annual_cost_increase"]["value"] = three(-5, 25, 1)
    d["tax_rate"]["value"] = three(0, 40, 1)
    d["round_amount"]["value"] = three(0, 250000)
    d["round_month"]["value"] = three(0, 36, whole=True)
    d["debt"]["value"] = three(0, 20000)
    for group, first, second in (("running_costs", "amount", "start_month"), ("one_off_costs", "amount", "month"),
                                 ("team", "monthly_cost", "start_month")):
        template = data[group][0]
        data[group] = []
        for index in range(rng.randint(0 if group != "running_costs" else 1, 6)):
            line = copy.deepcopy(template)
            line["label"] = "%s line %d" % (group, index + 1)
            line[first]["value"] = three(0, 4000, 2)
            line[second]["value"] = three(0, 36, whole=True)
            data[group].append(line)
    v["discount_rate"]["value"] = three(25, 80, 1)
    v["terminal_growth"]["value"] = three(0, 4, 1)
    v["revenue_growth_y4"]["value"] = three(-20, 80, 1)
    v["revenue_growth_y5"]["value"] = three(-20, 60, 1)
    v["sensitivity_step_rate"]["value"] = rng.choice([2.5, 5, 7.5])
    v["sensitivity_step_growth"]["value"] = rng.choice([0.5, 1])
    v["exit_year"]["value"] = three(1, 5, whole=True)
    v["exit_revenue_multiple"]["value"] = three(0.2, 8, 2)
    v["target_return_multiple"]["value"] = three(1.5, 30, 1)
    v["future_dilution"]["value"] = three(0, 60, 1)
    v["comps_revenue_year"]["value"] = three(1, 5, whole=True)
    v["comps_discount"]["value"] = three(0, 70, 1)
    v["min_comparables"]["value"] = rng.randint(1, 4)
    comp = data["comparables"][0]
    data["comparables"] = [dict(comp, name="Comparable %d" % i, multiple=round(rng.uniform(0.2, 9), 2))
                           for i in range(rng.randint(0, 7))]
    return data


class BuildModelTests(unittest.TestCase):
    def test_self_test(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = build_model.self_test()
        self.assertEqual(code, 0, buffer.getvalue())

    def test_sample_matches_independent_model(self):
        data = load(SAMPLE)
        sources = build_model.load_sources(SAMPLE_SOURCES)
        values, problems, _ = workbook_values(data, sources)
        self.assertEqual(problems, [])
        self.assertEqual(differences(values, independent_model.run(data)), [])

    def test_hand_check(self):
        folder = os.path.join(HERE, "hand-check")
        data = load(os.path.join(folder, "assumptions.json"))
        expected = load(os.path.join(folder, "expected.json"))
        self.assertEqual(data, build_model.tiny_case(), "tests/hand-check/assumptions.json and tiny_case() differ")
        self.assertEqual(expected, build_model.TINY_EXPECTED)
        values, problems, _ = workbook_values(data, build_model.TINY_SOURCES)
        self.assertEqual(problems, [])
        for name, by_hand in expected.items():
            self.assertAlmostEqual(values[name], by_hand, delta=CENT, msg=name)
        self.assertEqual(differences(values, independent_model.run(data)), [])
        for case in ("bear", "bull"):          # the same inputs in every case give the same answers
            for name, by_hand in expected.items():
                if name.startswith("base."):
                    self.assertAlmostEqual(values[name.replace("base.", case + ".")], by_hand, delta=CENT)

    def test_random_cases(self):
        rng = random.Random(20261201)
        sources = build_model.load_sources(SAMPLE_SOURCES)
        shown = hidden = 0
        for index in range(40):
            data = random_case(rng)
            values, problems, summary = workbook_values(data, sources)
            self.assertEqual(problems, [], "random case %d" % index)
            self.assertEqual(differences(values, independent_model.run(data)), [], "random case %d" % index)
            if summary["comparables"]["status"] == build_model.NOT_ENOUGH:
                hidden += 1
            else:
                shown += 1
        self.assertTrue(shown > 5 and hidden > 5, "the random cases should cover both comparables outcomes")

    def test_worked_example_is_fresh(self):
        """examples/ holds the sample's real output. It must equal a fresh build, byte for byte."""
        example = os.path.join(SKILL, "examples", "beirut-marketing-agency")
        stage = os.path.join(example, "06-forecast-valuation")
        self.assertEqual(load(os.path.join(stage, "assumptions.json")), load(SAMPLE))
        self.assertEqual(load(os.path.join(example, "sources.json")), load(SAMPLE_SOURCES))
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "model.xlsx")
            build_model.build(os.path.join(stage, "assumptions.json"), out, None, os.path.join(example, "sources.json"))
            with open(out, "rb") as fresh, open(os.path.join(stage, "model.xlsx"), "rb") as kept:
                self.assertEqual(fresh.read(), kept.read(), "examples/.../model.xlsx is stale: rebuild it")
            self.assertEqual(load(os.path.join(tmp, "model-summary.json")), load(os.path.join(stage, "model-summary.json")))

    def test_worked_example_explanation_quotes_the_model(self):
        """Every USD figure in the example explanation is a model result, an input, or a stated round-off."""
        stage = os.path.join(SKILL, "examples", "beirut-marketing-agency", "06-forecast-valuation")
        summary = load(os.path.join(stage, "model-summary.json"))
        known = set()

        def collect(node):
            if isinstance(node, dict):
                for value in node.values():
                    collect(value)
            elif isinstance(node, list):
                for value in node:
                    collect(value)
            elif isinstance(node, (int, float)) and not isinstance(node, bool):
                known.add(int(round(node)))

        collect(summary["scenarios"])
        collect(summary["sensitivity_base_case"])
        collect(summary["inputs"])
        with open(os.path.join(stage, "valuation-explained.md"), "r", encoding="utf-8") as handle:
            text = handle.read()
        import re
        unknown = []
        for match in re.finditer(r"USD (-?[0-9][0-9,]*)", text):
            value = int(match.group(1).replace(",", ""))
            rounded = value % 1000 == 0 and any(abs(k - value) < 1000 for k in known)   # "about USD 69,000"
            if value not in known and not rounded:
                unknown.append(match.group(0))
        self.assertEqual(unknown, [])
        self.assertEqual(text.count("(model)") > 30, True)

    def test_copy_rules(self):
        """House rules for every text file in the skill: no long dashes, none of the banned words."""
        import re
        banned = re.compile(r"\u2014|\u2013|dive deep|unlock|leverag|game-changer|seamless|let's explore|elevate|empower",
                            re.I)
        hits = []
        for root, _, names in os.walk(SKILL):
            for name in names:
                if name.endswith((".md", ".json", ".py")) and name != os.path.basename(__file__):
                    path = os.path.join(root, name)
                    with open(path, "r", encoding="utf-8") as handle:
                        for number, line in enumerate(handle, 1):
                            if banned.search(line):
                                hits.append("%s:%d %s" % (os.path.relpath(path, SKILL), number, line.strip()[:80]))
        self.assertEqual(hits, [])

    def test_cli_reports_input_errors(self):
        data = load(SAMPLE)
        del data["drivers"]["cac"]["basis"]
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "assumptions.json")
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(data, handle)
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = build_model.main([path, "--sources", SAMPLE_SOURCES])
            self.assertEqual(code, 1)
            self.assertIn("error: drivers.cac.basis", buffer.getvalue())
            self.assertFalse(os.path.exists(os.path.join(tmp, "model.xlsx")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
