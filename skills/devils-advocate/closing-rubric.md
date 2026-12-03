# Rubric: closing audit of the devil's advocate

The critic scores the objections in `state.json` (mirrored in `02-devils-advocate/objections.md`) after the last answer round. The first question is whether any objection was closed too easily. The second is whether one was kept open against an answer that met the rules.

Scale: each criterion scores 2 (pass), 1 (partly) or 0 (fail). The audit passes when there is no automatic fail, no criterion at 0, and the total is at least 80% of the maximum.

## A1. Closed means specific and backed
- Pass: for every `closed` objection, the founder's answer names a customer, price, number, date or exact difference, and is backed by checkable evidence or by a plan with steps, cost, date and a failure test. The `closing_reason` says which.
- Automatic fail: an objection is `closed` on an answer that is only confidence, dismissal, passion or hope, or whose `founder_answer` is `No answer given.`

## A2. Open objections say what is missing
- Pass: every objection still `answered` has a rebuttal that states what the answer lacks and what would close it. No objection is kept open against an answer that is specific, backed and on point for the objection as it was raised; a fact that was already in the intake record counts.
- Automatic fail: an objection is left open with no rebuttal, or with a rebuttal that only repeats the objection, or with a rebuttal that asks for something the objection, as raised, did not ask for.

## A3. The recommendation follows the rule
- Pass: `kill` if any fatal objection is not closed; `rework` if no fatal is open and two or more major are not closed; `proceed` only if every fatal is closed and at most one major is not.
- Automatic fail: the recommendation is milder than the rule gives.

## A4. A kill or rework says what would change it
- Pass: `would_change_mind` lists one to four concrete things a founder could go and get, each checkable.
- Automatic fail: the recommendation is `kill` or `rework` and the list is empty or vague ("more traction").

## A5. No flattery in the judgement
- Pass: rebuttals, closing reasons and the recommendation contain no praise and no reassurance.
- Automatic fail: any of them compliments the founder or the idea, or softens the recommendation ("but do not be discouraged").
