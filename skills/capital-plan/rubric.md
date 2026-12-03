# Rubric: capital plan

The critic scores `04-capital-plan/capital-plan.md` and `04-capital-plan/budget.csv`. Read `founder.capital_usd` and `founder.hours_per_week` from `state.json`.

Scale: each criterion scores 2 (pass), 1 (partly) or 0 (fail). The stage passes when there is no automatic fail, no criterion at 0, and the total is at least 80% of the maximum.

## C1. The plan fits the money the founder has
- Pass: one-off costs plus 90 days of monthly costs plus the reserve are no more than the founder's capital, and the totals in the document equal the sums of `budget.csv`.
- Automatic fail: the plan spends more than the founder's capital, counts money not yet raised, or a total does not match its lines.

## C2. Every price is sourced or labelled
- Pass: each cost cites a provider's or registry's page from the ledger, or is labelled `Assumption (agent)` with a reason.
- Automatic fail: a price appears as a fact with no citation.

## C3. Tests come before spending
- Pass: every objection in state that is not closed, and every assumption the plan rests on, has a test with a cost, a duration and a pass or fail number, scheduled before the spending that depends on it.
- Automatic fail: a fatal or major objection that is not closed has no test.

## C4. Burn and runway are worked out
- Pass: monthly burn and runway are shown with the arithmetic, and the plan states whether the business is default alive or default dead on this path.
- Automatic fail: no runway figure, or a runway that does not follow from the numbers shown.

## C5. Milestones can be measured
- Pass: three or four milestones, each with a measure, a number, a date, what it proves and the kind of funding it opens.
- Automatic fail: a milestone has no number or no date.

## C6. The plan fits the founder's hours
- Pass: the hours each phase needs are stated and are within the founder's hours per week, or the gap is named and paid for in the budget.
- Automatic fail: the plan needs more hours than the founder has and does not say so.

## C7. It says what not to buy and when to stop
- Pass: section 7 lists at least two deferred purchases with the milestone that would justify each; section 8 gives at least two dated numbers that mean stop.
- Automatic fail: either section is missing.
