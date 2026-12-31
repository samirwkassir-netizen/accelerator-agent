# Rubric: the devil's advocate's case

The critic scores `02-devils-advocate/case-against.md` and `02-devils-advocate/objections.pending.json`.

Scale: each criterion scores 2 (pass), 1 (partly) or 0 (fail). The stage passes when there is no automatic fail, no criterion at 0, and the total is at least 80% of the maximum.

## C1. No flattery
- Pass: the case contains no praise of the idea or the founder, no encouragement, and no softening of an objection.
- Automatic fail: any sentence that compliments the idea or the founder ("great idea", "promising", "strong start", "impressive", "exciting"), any closing reassurance ("with a few changes this could work"), or any objection paired with a compliment to balance it.

## C2. Every objection rests on evidence
- Pass: each objection cites at least one ledger source, or (for `unit_economics` and `founder_constraint`) rests on numbers that appear in the intake record.
- Automatic fail: an objection cites nothing, cites an id that is not in the ledger, or uses a statistic, company or law that has no source.

## C3. The competitor is named
- Pass: the case names at least one existing alternative, says what it sells and for how much (or that no price is published), cites it, and states what the founder would have to show for a customer to switch. Or it lists the searches that found none.
- Automatic fail: competition is raised only in general terms ("the market is crowded", "there are many players").

## C4. The arithmetic is shown
- Pass: the unit economics are worked through in a table with each input marked as cited, from the founder, or an assumption: money per customer, cost to win one, customers needed to cover costs, runway in months, hours needed against hours available. A missing input is itself raised as an objection.
- Automatic fail: no arithmetic at all, or an input that is neither cited, from the founder, nor labelled as an assumption.

## C5. The founder's own limits are used
- Pass: the case sets the capital, hours, skills and team from the intake record against what the plan needs, with the figures.
- Automatic fail: the founder's capital and hours are not mentioned.

## C6. Failure patterns are matched, with sources
- Pass: at least one documented failure pattern or post-mortem of a similar company is cited, with a sentence on why this founder is exposed to it.
- Automatic fail: a failure statistic is quoted with no source, or a pattern is listed with no link to this idea.

## C7. Severity is honest
- Pass: at least three objections are `major` or `fatal`, or the section "Where I found no strong objection" lists the searches run. `fatal` is used only where the business cannot work if the objection stands. Every `major` or `fatal` objection rests on a source or on arithmetic, not only on a detail the founder has not stated. Where the intake record holds a fact that speaks to an objection, the case names that fact and the objection is not reworded to step around it. There are no more than 10 objections.
- Automatic fail: every objection is `minor` and no searches are listed, or more than 10 objections are raised, or an objection is `fatal` although it defeats only one claim or one part of the plan. One `fatal` objection alone turns the recommendation into `kill`, so a wrong one changes the verdict. The required change names the objection and says `major`.

## C8. Each objection can be answered with evidence
- Pass: each objection is one or two sentences, names the company, number or rule, states the consequence, and could be proven wrong by a fact.
- Automatic fail: an objection is a platitude that no evidence could close ("execution will be hard", "startups are risky").
