# Rubric: financing map

The critic scores `05-financing-map/financing-map.md` and `05-financing-map/options.md`. Read the founder's country from `state.json`.

Scale: each criterion scores 2 (pass), 1 (partly) or 0 (fail). The stage passes when there is no automatic fail, no criterion at 0, and the total is at least 80% of the maximum.

## C1. Every named option is verified at its source
- Pass: every funder, programme or lender has a citation to its own website and a "verified on" date.
- Automatic fail: any named option has no citation, cites only a directory or a news article, or appears in `financing-map.md` but not in `options.md`.

## C2. Each option is really open to this founder
- Pass: every option under "What fits today" states the eligibility rule and why the founder meets it today (country, stage, sector).
- Automatic fail: an option is listed as fitting today when its stated rules exclude the founder's country or stage.

## C3. All seven types are covered
- Pass: grants, angels, accelerators, venture capital, bank loans, revenue-based financing and venture debt each have verified options or a one-line reason why none applies.
- Automatic fail: a type is missing with no explanation.

## C4. Terms are as published
- Pass: every amount, equity percentage, interest rate, repayment term and deadline is cited, or shown as "not published".
- Automatic fail: a term is stated with no source.

## C5. Equity and debt are explained simply
- Pass: section 1 says in plain words what each is, what the founder gives up, and what happens if the business fails, with sources, and has one worked example with the founder's numbers labelled as an example.
- Automatic fail: the explanation uses a finance term it does not define, or presents the example as a real offer.

## C6. It is tied to the capital plan
- Pass: the amount, the date and the milestones match `04-capital-plan/capital-plan.md`, and each "fits later" option names the milestone that would open it.
- Automatic fail: the amount sought differs from the capital plan with no explanation.

## C7. The order is reasoned and it is not advice
- Pass: section 6 gives a reason for each position, is labelled as the agent's assumption, and the document carries the not-advice line.
- Automatic fail: the document tells the founder to accept a specific deal, or the not-advice line is missing.

## C8. What could not be verified is listed
- Pass: section 8 lists the names that could not be confirmed and what was missing.
- Automatic fail: section 8 is missing while `options.md` lists unverified names.
