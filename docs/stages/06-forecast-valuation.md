# Stage 6: forecast and valuation

Command: `/accelerator:forecast-valuation`. Skill: [skills/forecast-valuation](../../skills/forecast-valuation/SKILL.md).

## What it does

It builds a real spreadsheet, `model.xlsx`, that forecasts the business month by month for 36 months in three cases: bear (things go badly), base (the expected case) and bull (things go well). Then it values the company three ways and explains every number in plain English.

The agent never does the arithmetic itself. It writes the inputs to one file, a script turns them into a workbook of live formulas, and the explanation quotes the script's results.

## Why it exists

Investors ask two questions a first-time founder usually cannot answer: "what do your numbers look like in three years?" and "what is the company worth?". The honest answer to both is a range built on stated assumptions. This stage produces that range and shows every assumption, so the founder can defend it and an investor can change one input and watch the result move.

It also tells the founder something they need to hear before they pitch: which kind of money fits the business. If the model shows the company cannot pay venture-style returns, the explanation says so and says what does fit.

## The three valuation methods

- **Discounted cash flow (DCF).** Add up the cash the business is expected to produce over five years and beyond, counting later years for less, because money later is worth less than money now and may never arrive.
- **The VC method.** Start from what the company could be sold for in a few years, and work backwards to what an investor could pay today and still earn the return they need.
- **Comparables.** Look at what the market pays for similar companies, as a multiple of one year of revenue, and apply that multiple with a discount for being small and private.

The three numbers always disagree. The explanation says why, using the company's own figures, and never calls one of them the true value.

## What goes in

- The founder's real cash from intake. Money the founder hopes to raise is not cash on day one.
- The price and the customers from intake, positioning and the market research. Growth is built from things that can be counted: how customers are reached, the founder's hours, how many one person can serve.
- Every line of the capital plan's budget, in its month.
- The investment and its timing from the financing map.
- The scout's freshness note: the current tax rate and inflation for the country, payment fees, published benchmarks, current revenue multiples for the sector, the latest published medians for early rounds, and anything that changed in the last 12 months.
- Comparables are named companies, deals or sector averages read on a page opened that day. If fewer than three can be verified, the workbook shows "Not enough public comparables" and gives no number for that method.

Every input carries a label that says where it came from: `founder` (the founder said it), `source` (a cited page says it) or `agent_assumption` (the agent's estimate, with its reason).

## What comes out

In `06-forecast-valuation/`:

- `assumptions.json`: every input, with its label, its source and one line on why.
- `model.xlsx`: ten sheets (Read me, Summary, Assumptions, Bear, Base, Bull, Annual, DCF, VC method, Comparables). Every result is a formula that points back to the Assumptions sheet. No number other than 0 or 1 is typed inside a formula.
- `model-summary.json`: the workbook's results as text, so the fact-checker, the critic and the deck stage can read them without opening a spreadsheet.
- `valuation-explained.md`: eleven short sections. The forecast in three cases, the assumptions that matter most, each method with its steps, why the three numbers disagree, which range to quote and how to defend it, what an investor will push back on, and what could not be found.

## How quality is checked

- **By the script.** It refuses inputs that make no sense (a discount rate at or below long-run growth, a wrong unit), warns when the bear case is barely worse than the base case, then re-opens the workbook it wrote and re-checks every formula against its own calculation. Its self-test includes a small case worked by hand on paper, matched to the cent.
- **By the fact-checker.** Inputs labelled `source` are checked against the page they cite. Figures marked `(model)` in the explanation are checked against `model-summary.json`.
- **By the critic.** [Nine criteria](../../skills/forecast-valuation/rubric.md). Automatic fails include: a number that cannot be traced, an agent's estimate labelled as the founder's or as a source's, growth with no reason, a bear case that is the base case with one input nudged, starting cash above the founder's real money, a low or negative valuation left out or softened, a comparable with no verified source, and a finance term used and never explained.
- **At the gate.** The founder must explain each of the three numbers back in their own words before passing. A founder who cannot explain a valuation cannot defend it in a meeting.

## Example output

The excerpt below is illustrative. It comes from the sample bundled with the skill: a made-up two-person agency whose operating inputs are all labelled as illustrations. It shows the format; it is not research.

```
## 1. The short answer

- Discounted cash flow: USD 69,037 (model).
- VC method: USD 5,055 before the investor's money goes in (model).
- Comparables: USD 38,165 (model).

Talk about a range of roughly USD 38,000 to USD 69,000. The VC method is far lower
because it asks a different question: what could an investor pay and still earn
venture-style returns? For a small agency the answer is "very little", and that
tells you which investors to talk to.

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue, year 3 (model) | USD 51,694 | USD 194,797 | USD 394,774 |
| Break-even month (model) | 29 | 12 | 3 |
| Month cash runs out (model) | 8 | never | never |

- Assumption (agent): 5 percent of clients leave each month (this is called churn),
  because small shops cancel often. The bear case uses 9 percent.
```

The full sample, with its workbook, is in [skills/forecast-valuation/examples](../../skills/forecast-valuation/examples/beirut-marketing-agency/).
