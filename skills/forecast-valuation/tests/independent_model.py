#!/usr/bin/env python3
"""An independent calculation of the forecast and valuation model.

This file does not import build_model.py and does not use spreadsheet
formulas. It reads the same assumptions.json and works the model out with
plain loops, written from the description in assets/schema.md. The tests
compare its answers with the workbook, to the cent. If the two ever
disagree, one of them has a bug.

Usage: independent_model.py ASSUMPTIONS.json     prints the results as JSON
"""

import json
import sys

CASES = ("bear", "base", "bull")
MONTHS = 36


def pick(entry, case):
    """The value of one input for one case, in model units (percent as a fraction)."""
    value = entry["value"]
    if isinstance(value, dict):
        value = value[case]
    if entry["unit"].startswith("percent"):
        return value / 100.0
    return value


def run_case(data, case):
    d = {key: pick(entry, case) for key, entry in data["drivers"].items()}
    v = {key: pick(entry, case) for key, entry in data["valuation"].items()}
    running = [(pick(x["amount"], case), pick(x["start_month"], case)) for x in data.get("running_costs", [])]
    one_off = [(pick(x["amount"], case), pick(x["month"], case)) for x in data.get("one_off_costs", [])]
    team = [(pick(x["monthly_cost"], case), pick(x["start_month"], case)) for x in data.get("team", [])]
    new_by_year = [d["new_customers_per_month_y1"], d["new_customers_per_month_y2"], d["new_customers_per_month_y3"]]

    customers = d["starting_customers"]
    cash = d["starting_cash"]
    unused_losses = 0.0
    months = []
    for month in range(1, MONTHS + 1):
        year = (month - 1) // 12                      # 0, 1 or 2
        dearer = (1 + d["annual_cost_increase"]) ** year
        won = new_by_year[year] if month >= d["launch_month"] else 0.0
        lost = customers * d["monthly_churn"]
        customers = customers + won - lost
        price = d["price_per_customer"] * (1 + d["annual_price_increase"]) ** year
        revenue = customers * price
        cost_of_sales = customers * d["variable_cost_per_customer"] * dearer + revenue * d["cost_of_sales_pct"]
        operating_costs = won * d["cac"]
        for amount, start in running:
            if start > 0 and month >= start:
                operating_costs += amount * dearer
        for amount, when in one_off:
            if month == when:
                operating_costs += amount
        people = 0
        for pay, start in team:
            if start > 0 and month >= start:
                operating_costs += pay * dearer
                people += 1
        profit = revenue - cost_of_sales - operating_costs
        # Tax with losses carried forward: a loss is banked and used up by later profits.
        if profit <= 0:
            unused_losses += -profit
            tax = 0.0
        else:
            used = min(unused_losses, profit)
            unused_losses -= used
            tax = d["tax_rate"] * (profit - used)
        free_cash = profit - tax
        invested = d["round_amount"] if month == d["round_month"] else 0.0
        cash = cash + free_cash + invested
        months.append({"customers": customers, "won": won, "revenue": revenue, "cost_of_sales": cost_of_sales,
                       "operating_costs": operating_costs, "profit": profit, "tax": tax, "free_cash": free_cash,
                       "invested": invested, "cash": cash, "people": people})

    out = {}

    def total(key, year):
        return sum(m[key] for m in months[12 * year:12 * year + 12])

    for year in range(3):
        n = year + 1
        out["revenue_y%d" % n] = total("revenue", year)
        out["op_profit_y%d" % n] = total("profit", year)
        out["tax_y%d" % n] = total("tax", year)
        out["fcf_y%d" % n] = total("free_cash", year)
        out["opex_y%d" % n] = total("operating_costs", year)
        out["gross_profit_y%d" % n] = total("revenue", year) - total("cost_of_sales", year)
        out["invest_y%d" % n] = total("invested", year)
        out["cash_end_y%d" % n] = months[12 * year + 11]["cash"]
        out["customers_end_y%d" % n] = months[12 * year + 11]["customers"]
        out["headcount_y%d" % n] = months[12 * year + 11]["people"]
    out["total_revenue"] = sum(m["revenue"] for m in months)
    out["cash_end_36"] = months[-1]["cash"]

    # Break-even: the first month of the final unbroken run of profitable months.
    break_even = 0
    for month in range(MONTHS, 0, -1):
        if months[month - 1]["profit"] > 0:
            break_even = month
        else:
            break
    out["break_even_month"] = break_even
    below = [i + 1 for i, m in enumerate(months) if m["cash"] < 0]
    out["cash_out_month"] = below[0] if below else 0
    out["runway_months"] = below[0] - 1 if below else MONTHS
    out["lowest_cash"] = min(m["cash"] for m in months)
    out["funding_gap"] = max(0.0, -out["lowest_cash"])

    # Five years of revenue and free cash flow for the valuations.
    revenue = [out["revenue_y1"], out["revenue_y2"], out["revenue_y3"]]
    free_cash = [out["fcf_y1"], out["fcf_y2"], out["fcf_y3"]]
    margin = free_cash[2] / revenue[2] if revenue[2] > 0 else 0.0
    for growth in (v["revenue_growth_y4"], v["revenue_growth_y5"]):
        revenue.append(revenue[-1] * (1 + growth))
        free_cash.append(revenue[-1] * margin)
    for n in range(5):
        out["dcf_revenue_y%d" % (n + 1)] = revenue[n]
        out["dcf_fcf_y%d" % (n + 1)] = free_cash[n]

    def dcf(rate, growth):
        present = sum(cash_n / (1 + rate) ** (n + 1) for n, cash_n in enumerate(free_cash))
        terminal = free_cash[4] * (1 + growth) / (rate - growth) if (free_cash[4] > 0 and rate > growth) else 0.0
        present_terminal = terminal / (1 + rate) ** 5
        return present, terminal, present_terminal

    present, terminal, present_terminal = dcf(v["discount_rate"], v["terminal_growth"])
    out["dcf_sum_pv"] = present
    out["dcf_terminal"] = terminal
    out["dcf_pv_terminal"] = present_terminal
    out["dcf_enterprise"] = present + present_terminal
    out["dcf_equity"] = present + present_terminal + d["starting_cash"] - d["debt"]
    out["dcf_terminal_share"] = present_terminal / out["dcf_enterprise"] if out["dcf_enterprise"] > 0 else 0.0
    if case == "base":
        step_r, step_g = v["sensitivity_step_rate"], v["sensitivity_step_growth"]
        for i in range(5):
            for j in range(3):
                p, _, pt = dcf(v["discount_rate"] + (i - 2) * step_r, v["terminal_growth"] + (j - 1) * step_g)
                out["sens.r%d.g%d" % (i, j)] = p + pt + d["starting_cash"] - d["debt"]

    # VC method.
    exit_value = revenue[int(v["exit_year"]) - 1] * v["exit_revenue_multiple"]
    post_raw = exit_value / v["target_return_multiple"]
    post = post_raw * (1 - v["future_dilution"])
    out["vc_exit_value"] = exit_value
    out["vc_post_money_raw"] = post_raw
    out["vc_post_money"] = post
    out["vc_pre_money"] = post - d["round_amount"]
    out["vc_pre_money_raw"] = post_raw - d["round_amount"]
    out["vc_investor_share"] = d["round_amount"] / post if post > 0 else 0.0
    out["vc_implied_return"] = v["target_return_multiple"] ** (1.0 / v["exit_year"]) - 1

    # Comparables.
    multiples = sorted(c["multiple"] for c in data.get("comparables", []))
    if len(multiples) >= v["min_comparables"]:
        half = len(multiples) // 2
        median = multiples[half] if len(multiples) % 2 else (multiples[half - 1] + multiples[half]) / 2.0
        year = int(v["comps_revenue_year"])
        business = revenue[year - 1] * median * (1 - v["comps_discount"]) / (1 + v["discount_rate"]) ** (year - 1)
        out["comps_equity"] = business + d["starting_cash"] - d["debt"]
        out["comps_multiple_used"] = median * (1 - v["comps_discount"])
    else:
        out["comps_equity"] = "n/a"
        out["comps_multiple_used"] = "n/a"
    return out


def run(data):
    """Results keyed like the `cells` map in model-summary.json: `base.dcf_equity`, `sens.r2.g1`."""
    results = {}
    for case in CASES:
        for key, value in run_case(data, case).items():
            results[key if key.startswith("sens.") else "%s.%s" % (case, key)] = value
    return results


if __name__ == "__main__":
    with open(sys.argv[1], "r", encoding="utf-8") as handle:
        print(json.dumps(run(json.load(handle)), indent=2, sort_keys=True))
