---
name: forecast-valuation
description: Stage 6 of the Accelerator. Builds a real spreadsheet (model.xlsx) that forecasts the business for 36 months in a bear, base and bull case, values the company three ways (discounted cash flow, the VC method and comparables), and explains each number in plain English, with every assumption labelled founder, source or agent. Use after the financing map has passed, or when the founder asks for a financial model, forecast, runway, break-even or valuation for an existing Accelerator project.
argument-hint: "[project-slug]"
allowed-tools:
  - Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
  - Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/build_model.py" *)
---

# Stage 6: forecast and valuation

Arguments: $ARGUMENTS

Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`.

In this file, BUILD always means this command, typed in full with the quotes:

`python3 "${CLAUDE_SKILL_DIR}/scripts/build_model.py"`

It needs only Python 3 and its standard library. It never needs a package install or the internet.

Then run the loop's steps 0 to 5 with the parameters below. One rule holds through all of them: **you never do the model's arithmetic yourself.** You write inputs to `assumptions.json`, BUILD computes, and you quote results from `model-summary.json`.

## Stage parameters

- Stage id `forecast-valuation`, folder `06-forecast-valuation/` (called F below).
- Needs: `financing-map` passed (or skipped).
- Reads: `P/state.json` (capital, hours, team, country, idea type), `P/00-intake/intake.md`, `P/01-market-research/market-research.md`, `P/03-positioning/positioning.md`, `P/04-capital-plan/capital-plan.md` and `budget.csv`, `P/05-financing-map/financing-map.md`, `P/research/freshness/forecast-valuation.md`, `P/sources.json`, and `P/founder.md` in file mode.
- Writes: `F/assumptions.json`, then through BUILD `F/model.xlsx` and `F/model-summary.json`, then `F/valuation-explained.md`.
- Rubric: `${CLAUDE_SKILL_DIR}/rubric.md`
- References: `${CLAUDE_SKILL_DIR}/references/valuation-methods.md` (the methods, with dated sources; a fallback that the scout's note overrides), `${CLAUDE_SKILL_DIR}/assets/schema.md` (the format of `assumptions.json`), `${CLAUDE_SKILL_DIR}/assets/sample-assumptions.json` (a complete file to copy the shape from; its numbers are illustrations).

Resuming: if `F/model.xlsx` exists but `F/valuation-explained.md` does not, finish "Generate" from part 6 before the fact-check.

## Scout questions (step 1)

1. What is the current tax rate on company profit for a small company in <country>, from the tax authority or the law?
2. What is the latest yearly inflation figure for <country>, from the statistics office or central bank?
3. What do payment providers that work in <country> charge per transaction today? (Skip if the capital plan already cites it.)
4. For <business type> businesses like this one: what published figures exist for customers lost per month, gross margin, and the cost to win a customer? Name the publisher, the year and the sample.
5. Which listed companies, recent acquisitions or sector averages give a company value to revenue multiple for <sector>? Open the row for this sector in the latest Damodaran revenue multiples table and report its date. For each named company or deal give the multiple, the date and the page.
6. What are the latest published medians for pre-seed and seed valuations, round sizes and the share sold per round, for <country or region> if any exist and for the US otherwise? Say which place each figure covers.
7. Do the figures in the bundled valuation note still match their sources, and is there a newer edition of any of them?
8. What changed in <country> in the last 12 months that a three-year forecast must include (a new tax or levy, a currency or banking rule, a change to the minimum wage or to employer charges)? Use the authority's own page.
9. Is there a newer free, public data set of valuation multiples, round sizes or startup benchmarks than the ones the bundled note uses? Name it, its publisher and its date.

## Generate (step 2)

Read `schema.md` and `valuation-methods.md` first. Then work through parts 1 to 7 in order.

### 1. Collect the inputs

Fill every input in `schema.md`. Take each from the first place in this list that has it:

| Input | Where it comes from | Basis |
|---|---|---|
| Starting cash | `founder.capital_usd` in state. Never more. Money the founder hopes to raise is not cash. | `founder` |
| Price | Intake (fact 4) and positioning | `founder` |
| New customers per month, by year | Built bottom-up: how the founder reaches customers (intake fact 5), their hours per week, how many one person can serve, and the reachable market from the market research. State the chain in `why`. | `founder` or `agent_assumption` |
| Customers lost per month, cost to win a customer, cost to serve | The founder's own figures, else a published benchmark from the freshness note or the market research, else your estimate | `founder`, `source` or `agent_assumption` |
| Running and one-off costs | Every line of `budget.csv`, with its month | as in the capital plan |
| Team and pay | Intake (team, months without income), the capital plan's milestones | `founder` or `agent_assumption` |
| Tax, cost increases, fees | The freshness note | `source` |
| Investment and its month | Financing map, section 2 | `founder` or `agent_assumption` |
| Discount rate, growth after year 3, exit, dilution | `valuation-methods.md`, refreshed by the freshness note | `source` or `agent_assumption` |

Ask the founder only for what none of these has.

- **Interactive:** ask in plain text, at most four questions per message, then wait. Ask for a fact or a number, and ask how they know it. Do not suggest an answer. If the founder does not know, the input becomes `agent_assumption` and the `why` says the founder did not know.
- **File mode:** take answers from `P/founder.md` only. Never invent a founder's answer. An input that is not there becomes `agent_assumption` with its reason, and is listed in the gate summary as a gap.

### 2. Write the three cases

Write each case's story before its numbers.

- **Base** is what the founder and the evidence expect.
- **Bear** is a bad outcome, not base minus ten percent. Change the things that really go wrong: a later start, fewer customers won, more customers lost, a lower price, no investment. Change at least three inputs, and let costs that the founder cannot avoid stay. If the business runs out of cash in the bear case, leave that visible.
- **Bull** is a good outcome the market research can support. Customers at the end of year 3 must not exceed the reachable market in the market research.
- A growth number is never written without its reason in `why`.

### 3. Find comparables

A comparable is a named listed company, a named deal, or a sector average, with a company value to revenue multiple you read on a page you opened today. Use the freshness note first. You may run at most 6 more web searches and open the pages. Record each new source under a key `N1`, `N2` in `F/assumptions.sources.json`, in the pending format the loop defines.

If you cannot verify at least `min_comparables` of them, leave the list short. Do not pad it, do not estimate a multiple, do not use a multiple from memory. The workbook will show "Not enough public comparables" and you will say so to the founder.

### 4. Write `F/assumptions.json`

Follow `schema.md` exactly. Every input has `label`, `value`, `unit`, `basis`, `source_id` and `why`. Keep the valuation inputs consistent with each other:

- `target_return_multiple` equals (1 + `discount_rate`) to the power of `exit_year`, or the `why` says why the two investors differ.
- `exit_revenue_multiple` follows from the comparables (the median, less `comps_discount`), or the `why` says why not.

### 5. Merge sources, then build

If you wrote a pending file:

`STATE merge-sources P --pending F/assumptions.sources.json --rewrite F/assumptions.json --stage forecast-valuation --by forecast-valuation`

Then:

`BUILD "F/assumptions.json"`

BUILD finds `sources.json` and `state.json` in P by itself. It writes `F/model.xlsx` and `F/model-summary.json`, re-opens the workbook and re-checks every formula.

- Each `error:` line names an input and what is wrong. Fix `assumptions.json` and run BUILD again. Never work around an error.
- Each `warning:` line is a judgement. Either change the inputs and rebuild, or keep them and explain the point in `valuation-explained.md`. A warning is never ignored.
- After any change to `assumptions.json`, run BUILD again before you write or revise anything else. The workbook, the summary and the explanation must always come from the same inputs.

### 6. Write `F/valuation-explained.md`

Take every model figure from `model-summary.json`, copied exactly and rounded to whole currency units, never rounded up to look better. Write money as `USD 5,000`. Mark each model figure `(model)`. Cite published facts as `[S12]`. Label assumptions as the loop's content rules say. Explain every finance term the first time it appears, in one short sentence. A fifteen-year-old must be able to follow it.

The file has exactly these sections:

```
# What the company is worth: <company>
Written on: YYYY-MM-DD. Currency: <code>. Forecast: 36 months from <month and year>.
Figures marked (model) are results of the formulas in model.xlsx. The same figures are in model-summary.json, and their inputs are in assumptions.json, each labelled founder, source or agent assumption. This is a planning tool, not financial, tax or legal advice.

## 1. The short answer
Three lines: the base-case value on each method (model). One line: the range to talk about and the one sentence that explains the gap.

## 2. The forecast in three cases
A table: bear, base, bull. Rows: revenue in years 1, 2 and 3; customers at the end of year 3; break-even month; the month cash runs out, if it does; the extra money needed. Then one sentence per case on what drives it.

## 3. The assumptions that matter most
The five or six inputs that move the result most, each with its value, who it comes from (founder, source with citation, or agent) and why. Say plainly which are estimates.

## 4. Method 1: discounted cash flow (DCF)
What it is, in two sentences. The number here (model). The discount rate and why it is that high. How much of the value comes from after year 5. The sensitivity table. When investors trust this method and when they do not.

## 5. Method 2: the VC method
What it is. The steps with this company's numbers: exit value, the return the investor needs, post-money, the effect of later rounds, pre-money (model). The share of the company the investor would need. If the result is below zero or the share is above about half, say what that means: this investment does not fit this method.

## 6. Method 3: comparables
What it is. The comparables by name, each with its multiple, date and citation, and why each is or is not a fair match. The discount and the result (model). Or: "Not enough public comparables", what was searched, and what would count as one.

## 7. Why the three numbers disagree
What each method counts and ignores, using this company's own figures. No method is called the right one.

## 8. Which number to quote, and how to defend it
A range, the method behind each end, and two or three sentences the founder can say. Match the advice to the funders in the financing map. If the model shows the business is not a fit for venture capital, say so and say what it is a fit for.

## 9. What an investor will push back on
Four to six likely objections, each with the honest answer and the input in the workbook they can change to test it.

## 10. What we could not find
Inputs that are estimates because no source or founder figure exists, comparables that could not be verified, and every BUILD warning that still stands.

## 11. Say it in your own words
Three short sentences, one per method, that the founder should be able to say without notes.
```

### 7. Check your own work

Before the fact-check, confirm: every `(model)` figure appears in `model-summary.json`; `checks` in `model-summary.json` all say `OK`; `workbook.verified` is `true`; every remaining warning is covered in section 10.

## Revising (step 4, when the critic failed)

A required change to a number means: edit `assumptions.json`, run BUILD, then update every figure in `valuation-explained.md` from the new `model-summary.json`. Never edit a figure in the explanation alone.

## Fact-check and critic (steps 3 and 4)

Files to check and to score: `valuation-explained.md`, `assumptions.json` and `model-summary.json`. `model.xlsx` is binary: its inputs are `assumptions.json` and its results are `model-summary.json`. Figures marked `(model)` are arithmetic: they are checked against `model-summary.json`, and the inputs with basis `source` are checked against their sources.

## Gate summary (step 5)

- The paths of `model.xlsx` and `valuation-explained.md`.
- Base-case value on each method (model), or "Not enough public comparables".
- Revenue in year 3 for bear, base and bull, the break-even month, and the month cash runs out in the bear case.
- How many inputs are founder, source and agent assumption (from `inputs_by_basis`), and the three estimates that matter most.
- Every warning that still stands, and every gap from file mode.
- The line: "This is a planning tool, not financial, tax or legal advice."

**The gate has one extra condition: the founder can say, in their own words, what the company is worth on each method and why.**

- **Interactive:** before asking for the decision, ask the founder to explain each of the three numbers back to you in a sentence or two, without reading. For each method, their answer is good enough if it has the number (roughly) and the reason behind it. If one is missing or wrong, explain that method again in simpler words with their own figures and ask once more, at most twice per method. Then ask for the decision as the loop says. If they still cannot explain a method, tell them which one, and offer `revise` or `stop` before `pass`. Record what they said in the gate note.
- **File mode:** the test cannot be done. Follow the gate lines in `founder.md`, and add to the note: `Teach-back not done: the founder was not present. Read section 11 of valuation-explained.md before talking to an investor.`
