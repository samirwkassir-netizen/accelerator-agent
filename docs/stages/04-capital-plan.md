# Stage 4: capital plan

Command: `/accelerator:capital-plan`. Skill: [skills/capital-plan](../../skills/capital-plan/SKILL.md).

## What it does

It plans what to spend first with the money the founder actually has. Cheap tests of the riskiest assumptions come before anything else. It works out the monthly burn and the runway, and sets three or four measurable milestones that would open the next round of funding.

## Why it exists

A first-time founder's most common money mistake is buying things before knowing whether anyone wants the product. This stage orders spending by risk: prove the things that would kill the business if wrong, then pay for what the law requires, then serve the first customers, then spend on growth.

Two terms, explained in the plan:

- Burn: what the business spends each month.
- Runway: how many months the money lasts at that rate.

## What goes in

- The founder's capital and hours from the intake record. Money the founder hopes to raise is not counted.
- The objections that are still open: each one gets a test.
- The scout's freshness note: today's registration fees, tool prices, freelancer rates and payment fees for the founder's country, each from the provider's own page.

## What comes out

- `04-capital-plan/capital-plan.md`: what must be true before real money is spent (a test for each, with a cost, a duration and a pass or fail number), the spending plan for days 1 to 30, 31 to 60 and 61 to 90, the reserve, burn and runway, the hours needed against the hours available, the milestones, what not to buy yet, and when to stop.
- `04-capital-plan/budget.csv`: every line of the spending plan.

## How quality is checked

- Fact-check of every price against its source.
- The critic scores against [seven criteria](../../skills/capital-plan/rubric.md). Automatic fails: the plan spends more than the founder has, a total that does not match its lines, a price with no source, an open fatal or major objection with no test, a milestone with no number or date, and a plan that needs more hours than the founder has without saying so.

## Example output

The excerpt below is illustrative. The names and numbers are made up to show the format; they are not research.

```
## 1. What must be true before real money is spent
| Assumption or objection | Cheapest test | Cost (USD) | Time | Passes if | Fails if |
|---|---|---|---|---|---|
| O2: the time per truck | Do the books by hand for 3 trucks for 4 weeks | 0 | 4 weeks | under 30 min per truck per week | over 45 min |

## 4. Burn and runway
Monthly burn = USD 140. Runway = (4,000 - 600 - 600) / 140 = 20 months.
```
