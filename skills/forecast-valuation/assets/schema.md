# `assumptions.json`: the format

`assumptions.json` holds every input to the model. `build_model.py` turns it into `model.xlsx`. Nothing else feeds the workbook, so a number that is not in this file is not in the model.

Start from `sample-assumptions.json` in this folder. Its numbers are illustrations for a made-up agency; replace every one.

Last reviewed: 2026-12-02. This file describes the plugin's own file format, so it holds no outside facts that go stale. If it and the script ever disagree, the script's error message wins.

## One input

Every input is an object with the same six fields:

```json
{
  "label": "Retainer per client per month",
  "value": {"bear": 250, "base": 300, "bull": 330},
  "unit": "currency_per_customer_per_month",
  "basis": "founder",
  "source_id": null,
  "why": "The founder's price list from intake, question 4. Bear: discounting to win clients."
}
```

| Field | Rule |
|---|---|
| `label` | What the founder sees on the Assumptions sheet. Plain words, the founder's own word for a customer. |
| `value` | One number when the three cases share it. An object with `bear`, `base` and `bull` when they differ. |
| `unit` | Must be exactly the unit listed for that input below. |
| `basis` | `founder` (the founder said it, in intake, an earlier stage or an answer to your question), `source` (a published source in the project's `sources.json`), or `agent_assumption` (your estimate). |
| `source_id` | The ledger id, like `S12`, when `basis` is `source`. `null` otherwise. Before the sources are merged it may be a pending key like `N1`. |
| `why` | One line. For `founder`: where they said it. For `source`: what the source says and how the number follows from it. For `agent_assumption`: the reasoning, and what would replace it with a fact. |

Percentages are written as the number of percent: `5` means 5 percent, not `0.05`.

Month numbers run from 1 to 36. Month 1 is `meta.start_month`. A month of `0` means "not in this case": the cost is never paid, the person is never hired, the investment never arrives.

## Top level

```json
{
  "schema_version": 1,
  "meta": {},
  "scenarios": {},
  "drivers": {},
  "running_costs": [],
  "one_off_costs": [],
  "team": [],
  "valuation": {},
  "comparables": []
}
```

### `meta`

| Key | Required | Meaning |
|---|---|---|
| `company` | yes | Name shown in the workbook. |
| `one_liner` | yes | The idea in one sentence, from state. |
| `currency` | yes | Three-letter code, for example `USD`. One currency for the whole model. |
| `currency_symbol` | no | Shown in number formats. Defaults to `$` for USD, otherwise the code. |
| `unit_singular`, `unit_plural` | yes | The founder's word for what they sell to: `client` and `clients`, `order` and `orders`, `subscriber` and `subscribers`. |
| `start_month` | yes | First month of the forecast, `YYYY-MM`. |
| `prepared` | yes | Today's date, `YYYY-MM-DD`. |
| `idea_slug`, `country`, `business_type` | no | Copied from state, for the record. |

### `scenarios`

`bear`, `base` and `bull`, each with a `story`: one or two sentences on what happens in that case and why. The bear story names what goes wrong. It is shown at the top of that case's sheet.

### `drivers` (all required)

| Key | Unit | What it is |
|---|---|---|
| `starting_cash` | `currency` | Cash in the bank on day one. Must equal the founder's capital from intake, in the model's currency. Money not yet raised is not cash. |
| `starting_customers` | `customers` | Customers already paying. |
| `launch_month` | `month_number` | First month with sales (1 to 36). |
| `new_customers_per_month_y1`, `_y2`, `_y3` | `customers_per_month` | New customers won in each month of that year. Fractions are fine: 0.5 is one every two months. |
| `monthly_churn` | `percent_per_month` | Share of customers lost each month. |
| `price_per_customer` | `currency_per_customer_per_month` | Average revenue from one customer in one month. |
| `annual_price_increase` | `percent_per_year` | Applied at month 13 and month 25. |
| `variable_cost_per_customer` | `currency_per_customer_per_month` | Cost to serve one customer for a month. |
| `cost_of_sales_pct` | `percent_of_revenue` | Costs that scale with revenue, such as payment fees. |
| `cac` | `currency_per_new_customer` | Marketing and sales spend to win one new customer. |
| `annual_cost_increase` | `percent_per_year` | Applied at month 13 and month 25 to serving cost, running costs and pay. |
| `tax_rate` | `percent` | Tax on profit, charged only after earlier losses are earned back. |
| `round_amount` | `currency` | The investment the founder plans to raise. Used by the VC method in all three cases. `0` if none. |
| `round_month` | `month_number` | Month that money arrives in the cash forecast. `0` = it does not arrive in this case. |
| `debt` | `currency` | Loans owed on day one. Taken off each valuation. |

**Something sold once, not a subscription** (a product, a one-off job): set `monthly_churn` to 100. Then the customers at the end of a month are just that month's new customers, `new_customers_per_month_*` is units sold per month, `price_per_customer` is the price of one unit and `variable_cost_per_customer` is the cost of one unit.

### `running_costs`, `one_off_costs`, `team`

Lists. Each line has a `label` (unique in its list) and two inputs. The inputs follow the rules above; their own `label` may repeat the line's label.

| List | First input | Second input |
|---|---|---|
| `running_costs` | `amount` (`currency_per_month`) | `start_month` (`month_number`): paid every month from then on |
| `one_off_costs` | `amount` (`currency`) | `month` (`month_number`): paid once |
| `team` | `monthly_cost` (`currency_per_month`): full cost of the person | `start_month` (`month_number`): paid every month from then on |

Founders are team lines too: put their pay and the month it starts. The model needs at least one cost line in total. Every cost in the capital plan's `budget.csv` should appear here.

### `valuation` (all required)

| Key | Unit | What it is |
|---|---|---|
| `discount_rate` | `percent_per_year` | The yearly return an early-stage investor needs. See `references/valuation-methods.md` for the published range by stage. |
| `terminal_growth` | `percent_per_year` | Growth for ever after year 5. At or below long-run growth of the economy. Must be below the discount rate. |
| `revenue_growth_y4`, `revenue_growth_y5` | `percent_per_year` | Revenue growth in the two years after the monthly forecast. Normally slower than year 3. |
| `sensitivity_step_rate` | `percentage_points` | Step between rows of the sensitivity table. |
| `sensitivity_step_growth` | `percentage_points` | Step between its columns. |
| `exit_year` | `year_number` | Year the investor expects to sell, 1 to 5. |
| `exit_revenue_multiple` | `multiple` | Company value at exit as a multiple of that year's revenue. Tie it to the comparables, or say why it differs. |
| `target_return_multiple` | `multiple` | What the investor needs back for each unit of money put in. Keep it consistent with the discount rate: (1 + rate) to the power of the exit year. |
| `future_dilution` | `percent` | Share of the company sold in later rounds before the exit. |
| `comps_revenue_year` | `year_number` | Forecast year the comparables multiple is applied to, 1 to 5. |
| `comps_discount` | `percent` | Discount for being smaller and harder to sell than the comparables. |
| `min_comparables` | `count` | Fewest comparables needed before the method is shown. Use 3 unless there is a reason. |

### `comparables`

A list, which may be empty. Each entry needs every field:

```json
{
  "name": "Stagwell (STGW)",
  "kind": "listed_company",
  "metric": "ev_to_revenue",
  "multiple": 1.41,
  "as_of": "2026-12-01",
  "source_id": "S4",
  "note": "Smaller listed agency network. Still thousands of times larger."
}
```

- `kind`: `listed_company`, `transaction` or `sector_average`.
- `metric`: always `ev_to_revenue` (company value divided by one year of revenue).
- `source_id`: required. A comparable with no source that was opened is left out. If fewer than `min_comparables` remain, the workbook shows "Not enough public comparables" and no number. Never pad the list.
- `note`: why it is, or is not, a fair comparison.

## What the script checks

`build_model.py` stops with `error:` lines when: a field is missing; a unit is wrong; a value is out of range; `basis` is `source` with no id, or the id is not in `sources.json`; a non-source input carries a source id; a comparable has no source; the discount rate is not above terminal growth.

It prints `warning:` lines, and still builds, when: starting cash differs from the founder's capital in `state.json`; a percent looks like a fraction; the discount rate is under 25 percent; terminal growth is over 5 percent; the bear case earns more than 75 percent of base revenue in year 3; revenue is not in the order bear, base, bull; the base case runs out of cash; most of the DCF value is terminal value; the VC method gives a value below zero; there are too few comparables. Every warning is either fixed or explained to the founder in `valuation-explained.md`.

## What the script writes

- `model.xlsx`: the workbook.
- `model-summary.json`: the headline numbers of all three cases, the three valuations, the sensitivity table, every input as used, the warnings, and a `cells` map from each result to its cell in the workbook. Quote numbers from this file, never from memory.

## How the model works, in short

For each month: customers at the end = customers at the start + new customers - customers at the start x churn. Revenue = customers at the end x price. Cost of sales = customers x cost to serve + revenue x the percentage costs. Operating costs = new customers x cost to win one + running costs + one-off costs + pay. Operating profit = revenue - cost of sales - operating costs. Tax = rate x profit, once the running total of profit is above zero. Free cash flow = operating profit - tax. Cash at the end = cash at the start + free cash flow + investment received.

Left out on purpose: unpaid invoices and stock, depreciation, sales tax or VAT, loan interest and repayments.

Break-even month is the first month from which operating profit stays above zero to the end of the forecast. Runway is the number of months before cash first falls below zero.

Valuations: see `references/valuation-methods.md`. Years 4 and 5 grow revenue by the two growth inputs and keep the year 3 free cash flow margin.
