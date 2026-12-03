# Rubric: forecast and valuation

The critic scores `06-forecast-valuation/valuation-explained.md`, `assumptions.json` and `model-summary.json`. `model.xlsx` is binary and cannot be read: its inputs are `assumptions.json` and its results are `model-summary.json`, which the build script wrote from the workbook. Read `founder.capital_usd` from `state.json`, and the capital plan, the market research and the financing map for the cross-checks.

How to read `model-summary.json`: `scenarios.<case>` holds each case's results; `inputs` lists every input as the model used it, with its basis and reason; `warnings` are the build script's own doubts; `checks` are the workbook's internal checks; `workbook.verified` says the file was re-opened and re-checked. Rates and shares in that file are fractions: 0.5 means 50 percent.

Scale: each criterion scores 2 (pass), 1 (partly) or 0 (fail). The stage passes when there is no automatic fail, no criterion at 0, and the total is at least 80% of the maximum.

## C1. Every number can be traced
- Pass: every figure in `valuation-explained.md` is one of three things: a model result marked `(model)` that equals the value in `model-summary.json` after ordinary rounding; a published fact with a citation that is in the ledger; or an input that appears in `assumptions.json` with the same value. The explanation and the summary come from the same build: the inputs quoted in the text equal `inputs` in `model-summary.json`.
- Automatic fail: any number that cannot be traced to one of those three places. A `(model)` figure that differs from `model-summary.json`. A figure rounded up to look better. `workbook.verified` is not `true`, or any entry in `checks` is not `OK`.

## C2. Every assumption is labelled honestly
- Pass: every input has a basis and a one-line reason. `founder` is used only for what the founder said (in intake, an earlier stage, `founder.md` or an answer in this stage). `source` is used only where the cited source gives that figure for that place and time. Everything else is `agent_assumption`, and the reason says what the estimate rests on. The explanation names the estimates that matter most as estimates.
- Automatic fail: an agent's estimate labelled `founder` or `source`. A `source` input whose fact-check verdict is `not_supported` or `uncited` and is still in the file. A reason that only restates the label ("assumed", "estimate", "industry standard").

## C3. Growth has a reason
- Pass: the number of new customers each year is built from things that can be counted (how customers are reached, hours available, how many one person can serve, conversion from a named channel) and the chain is written in the reason. Growth in years 4 and 5 is lower than in year 3, or the reason says why not. Customers at the end of year 3 in every case fit inside the reachable market in the market research.
- Automatic fail: a growth figure with no reason. Customers at the end of year 3 above the reachable market in the market research. A base case that needs more work than the team in the model can do, with nothing said about it.

## C4. The bear case is truly bad
- Pass: the bear case changes at least three inputs that would really go wrong (timing, customers won, customers lost, price, funding), its story names the cause, and its year 3 revenue is at most 75% of the base case. Costs the founder cannot avoid stay in. If cash runs out, the month and the amount needed are stated. The bull case stays within what the market research supports.
- Automatic fail: bear is base with one input nudged, or bear year 3 revenue is above 90% of base. Revenue is not in the order bear, base, bull. A bear case that runs out of cash is described as survivable without saying where the money comes from.

## C5. The spending matches the founder's real money
- Pass: starting cash equals the founder's capital in `state.json` (converted, with the rate cited, if the model is not in USD). Every line of the capital plan's `budget.csv` is in the model at about the same amount and month, or the difference is explained. Founders' pay starts no later than the months without income the founder gave at intake, or the text says how they live until then. An investment appears in the cash forecast only in the month the financing map makes plausible, and the base case does not depend on it to survive unless the text says so.
- Automatic fail: starting cash above the founder's capital. Money not yet raised counted as cash on day one. The base case runs out of cash and the explanation does not say so and does not say where the money comes from.

## C6. The three valuations fit together
- Pass: all three methods use the same forecast. The VC method's return multiple matches the DCF discount rate over the exit year ((1 + rate) to the power of the year), or the text explains why the two differ. The exit multiple follows from the comparables after the discount, or the text explains why not. The discount rate sits in a published range for the company's stage, with the citation, or the text says why it is outside. Terminal growth is at or below long-run economic growth. The share of DCF value that comes from after year 5 is stated. The text explains the gap between the methods with this company's own figures.
- Automatic fail: a method fed different revenue from the others. A discount rate at or below terminal growth. A valuation in the text that is not the one in `model-summary.json`. A negative or very low result on any method that is left out, softened or replaced by a better-looking number.

## C7. Comparables are real, or absent
- Pass: each comparable is a named company, deal or sector average with a multiple, a date and a ledger source that the fact-checker verified, and a line on why it is or is not a fair match. The discount for size is stated as an assumption with its reason. If there are fewer than the minimum, the text says "Not enough public comparables", lists what was searched, and gives no comparables value.
- Automatic fail: a comparable with no source, with a source that does not state the multiple, or with a multiple the fact-checker could not verify. A comparables value shown when `comparables.status` in `model-summary.json` says there are not enough.

## C8. A first-time founder can follow it and repeat it
- Pass: `valuation-explained.md` has all eleven sections. Each method has what it is, the number here, why, and when investors trust it or do not. Every finance term is explained in one plain sentence where it first appears. Section 8 gives a range and words the founder can say, and fits the funders in the financing map. Section 9 has at least four objections with honest answers. Section 11 has one sentence per method. No em dashes, no emojis, none of the banned words in the loop's content rules. The line that this is not financial, tax or legal advice is present.
- Automatic fail: a finance term used and never explained (for example: discount rate, terminal value, pre-money, post-money, dilution, multiple, free cash flow, runway, churn, gross margin). A missing section. One method presented as the true value. Praise of the idea or a promise about the outcome.

## C9. Doubts are on the page
- Pass: every entry in `warnings` in `model-summary.json` is either gone because the inputs changed, or explained to the founder in section 10. Gaps from file mode and inputs the founder did not know are listed. The text says what the model leaves out (unpaid invoices and stock, depreciation, sales tax, loan interest).
- Automatic fail: a standing warning that the text does not mention.
