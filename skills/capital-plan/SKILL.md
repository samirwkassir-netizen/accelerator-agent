---
name: capital-plan
description: Stage 4 of the Accelerator. Plans what to spend first with the money the founder actually has (cheap tests of the riskiest assumptions before anything else), works out burn and runway, and sets the measurable milestones that would open the next round of funding. Use after positioning has passed, or when the founder asks for a budget or spending plan for an existing Accelerator project.
argument-hint: "[project-slug]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
---

# Stage 4: capital plan

Arguments: $ARGUMENTS

Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`.

Then run its steps 0 to 5 with the parameters below.

## Stage parameters

- Stage id `capital-plan`, folder `04-capital-plan/`.
- Needs: `positioning` passed (or skipped).
- Reads: `P/state.json` (capital, hours, objections), `P/00-intake/intake.md`, `P/01-market-research/market-research.md`, `P/03-positioning/positioning.md`, `P/sources.json`.
- Writes: `P/04-capital-plan/capital-plan.md`, `P/04-capital-plan/budget.csv`.
- Rubric: `${CLAUDE_SKILL_DIR}/rubric.md`
- Reference: `${CLAUDE_SKILL_DIR}/references/runway-and-milestones.md`

## Scout questions (step 1)

Before asking the scout, list the things this business must pay for in its first six months (from the intake record and the positioning). Then ask:

1. What does it cost today to register a <business type> in <country>, and what recurring fees or minimum capital apply? Use the official registry's page.
2. What is today's published price of each tool or service on this list: <the list>? Use each provider's own pricing page and say which plan.
3. What do freelancers or part-time staff for <the roles the plan needs> charge in <country> today, from a published rate card or a platform's own data?
4. If the plan uses paid ads: what recent, published cost benchmarks exist for <the platform> in <country or region>?
5. What do payment providers that work in <country> charge per transaction today, from their own pricing pages?
6. Do the fundraising figures in the bundled note still match their sources?

## Generate (step 2)

Write both files yourself. Use prices from the freshness note and the ledger, each cited. A cost with no published price is written as `Assumption (agent): ... because ...`. If a price you need is missing, run at most 5 web searches, open the provider's page, cite it with an `[N..]` key and a pending file `P/04-capital-plan/capital-plan.sources.json`, then merge it.

All arithmetic uses the founder's capital from `state.json` (`founder.capital_usd`) and hours (`founder.hours_per_week`). Never plan to spend money the founder does not have. Money the founder hopes to raise is not capital.

`capital-plan.md` has exactly these sections:

```
# Capital plan: <idea one-liner>
Written on: YYYY-MM-DD. Capital available: USD <n>. Hours per week: <n>.

## 1. What must be true before real money is spent
One row per objection in state that is not closed, plus any assumption the plan depends on:
| Assumption or objection | Cheapest test | Cost (USD) | Time | Passes if | Fails if |
Each test costs as little as possible and has a number that decides pass or fail.

## 2. Spending plan
Three phases: days 1 to 30, 31 to 60, 61 to 90. Each line: item | why it is needed now | one-off or monthly | cost (USD) | source or assumption.
The tests from section 1 come first. A phase starts only if the tests before it passed.
Then: total one-off, total monthly, and the total for 90 days.

## 3. Reserve
The amount kept unspent and why. State it as an assumption.

## 4. Burn and runway
Monthly burn = the monthly costs above. Runway in months = (capital - one-off costs - reserve) / monthly burn. Show the numbers.
Then one sentence: on this plan, is the business default alive or default dead, and what would change that.

## 5. Hours
Hours per week the plan needs in each phase, against the hours the founder has. If the plan needs more, say what is cut or who is paid to do it (and that cost is in section 2).

## 6. Milestones that open the next round
Three or four. Each: what is measured | the number | the date | what it proves | which kind of funding it makes possible.

## 7. Not yet
Things the founder will be tempted to buy that should wait, each with the milestone that would justify it.

## 8. When to stop
Two or three numbers with dates. If they are missed, the founder should stop or go back to the devil's advocate.
```

`budget.csv` holds every line of section 2 with this header:

`phase,item,category,cost_usd,recurring,source_or_assumption,why`

`recurring` is `one-off` or `monthly`. The totals in `capital-plan.md` must equal the sums of this file.

## Fact-check and critic (steps 3 and 4)

Files to check and to score: `capital-plan.md` and `budget.csv`.

## Gate summary (step 5)

- Capital available, total planned spend for 90 days, and the reserve.
- Monthly burn and runway in months.
- The first test: what it is, what it costs, and the number that decides it.
- The milestones, in one line each.
- Any price that is an assumption and not a published figure.
