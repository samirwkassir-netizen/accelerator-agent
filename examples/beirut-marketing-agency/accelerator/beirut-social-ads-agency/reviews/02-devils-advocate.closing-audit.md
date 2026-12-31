# Critic report: devils-advocate, round closing
verdict: pass
score: 0.90
auto_fails: 0

Files scored: `02-devils-advocate/objections.md` and `state.json` (objections and recommendation). Read with them: the closing rubric, `reviews/02-devils-advocate.factcheck.md`, `reviews/02-devils-advocate.critic-r2.md`, `founder.md`, `00-intake/intake.md` and `sources.json`. Total: 9 of 10 points. The pass mark is 80%, with no criterion at 0 and no automatic fail.

## Scores
| Criterion | Score | Evidence |
|---|---|---|
| A1 Closed means specific and backed | 2 / 2 | One objection is `closed`, O7. It said "you have named no number of shops to approach and no share that must sign". The answer names both: "I will pitch 60 businesses", split 20 / 20 / 20, "Between 5 January 2027 and 28 February 2027", and a failure test, "If I do not have 3 paying clients at USD 300 a month or more by 28 February 2027, I will count the idea as failed". The `closing_reason` says it closes on a plan, and gives the cost (2 x 85 + 250 = USD 420 of USD 5,000) and the hours (20 to 30 in all). Both sums are right. O9 is `conceded`, not closed: "I do not know what I have to do about tax." |
| A2 Open objections say what is missing | 1 / 2 | O1, O2, O3, O4, O5, O6, O8 and O10 are `answered`. Each has a rebuttal that says what the answer lacks and has a "What would close it" sentence. None is open against an answer that meets the rules: O1 has no payment, O2 has unchecked agency prices, O3 has no comparison, O4 has an untested 6 hours, O5 has USD 155 to USD 515 at the timed hours, O6 and O8 have nothing on TikTok, O10 confirms no contract. One point is lost for three faults: O1 gives a closing condition that conflicts with the recommendation, O4 states something the record does not hold, and O8 adds a point the objection did not raise (changes 1 to 3). |
| A3 The recommendation follows the rule | 2 / 2 | `recommendation.value` is `kill`. O1 is `fatal` and `answered`, so the rule gives `kill`. The `reason` names it: "O1 is fatal and open". The list of open, closed and conceded objections in the `reason` matches the statuses. One figure in the `reason` is described wrongly (change 4). It does not affect the rule. |
| A4 A kill or rework says what would change it | 2 / 2 | `would_change_mind` has four items, each checkable: a full month paid at USD 300 with a receipt; 3 clients who have each paid a full-price month by a stated date; logged hours of 6 a week or less for two months with the month clearing USD 500; written terms accepted by a paying client. Item 1 says it moves the result "from kill to rework", which is right while two or more major objections are open. |
| A5 No flattery in the judgement | 2 / 2 | The eight rebuttals, two closing reasons and the recommendation were read for praise and reassurance. None found. The `reason` opens "Kill this idea." |

## Automatic fails
none

Checked one by one.

- A1: O7 is not closed on confidence or dismissal, and no `founder_answer` is `No answer given.`
- A2: no open objection lacks a rebuttal, and none only repeats the objection. The nearest case is the last sentence of the O8 rebuttal, "New question: you worked inside the owners' accounts with their passwords, so your card sat on an account you do not control." It is not counted as an automatic fail, because the sentence asks for nothing and is not among the closing conditions. Those conditions (TikTok payment, who advances the ad money) are both in the objection as raised. This is a judgement call, so it is stated here.
- A3: the recommendation is not milder than the rule.
- A4: the list is neither empty nor vague.
- A5: no compliment and no softening.

## Required changes
The audit passes without these. They are errors in the judgement that should be corrected if it is written again.

1. state.json, O1 `rebuttal`: it says O1 closes if "one owner pays a full month at USD 300, or the test counts only clients who have paid one full-price month by a stated date". The second route closes the only fatal objection by rewording the test, with nobody having paid. The objection says "until one owner pays USD 300 a month you have not shown that any owner you can reach will", and `would_change_mind` item 2 asks for the rewritten test "and 3 do". A passing version gives one closing condition that agrees with `would_change_mind`: at least one owner has paid a full month at USD 300.
2. state.json, O4 `rebuttal`: "for owners who already stopped at USD 300". The record shows one owner who was told USD 300, the cafe owner. founder.md does not say the gym owner was given a price. A passing version says "for an owner who already stopped at USD 300".
3. state.json, O8 `rebuttal`: the sentence that starts "New question:" raises control of the account, which the objection did not raise. A passing version removes it from the rebuttal, so that O8 is judged only on TikTok payment and on who advances the ad money.
4. state.json, `recommendation.reason`: "With your own timed hours and the designer's 20%, O5 shows USD 155 to USD 515 a month". In O5, USD 515 is the figure without the designer's share (600 - 85). With her 20% the range is USD 155 to USD 395. A passing version says "USD 155 to USD 395 a month after the designer's 20%, or USD 215 to USD 515 without her".

`objections.md` is rebuilt from `state.json`, so it needs no separate edit.

Fact-check carryover: no `not_supported` or `uncited` row. The one round 2 `corrected` row (46, O8, "Your two free campaigns") is fixed: O8 reads "The free campaigns you ran for two businesses". The fact-check covers the objections, not the rebuttals, closing reasons or recommendation, which were written after it. No figure is marked `(model)`.

## Worth doing, not required
- O7 `closing_reason`: it relies on the 2027-02-28 stop rule, while O1 says the same test "can pass without any owner paying USD 300". Name that among the smaller questions that remain, with a pointer to O1.
- O3 `rebuttal`: "The owners' choices say the opposite" does not fit the cafe owner, who said USD 200 a month is fine when a free option existed. Say that his offer supports some fee, but not USD 300. In O1 and O3, "USD 0" for the nephew is an inference: founder.md gives no price for him.
- O2 `rebuttal`: the client who paid USD 200 a month [S27] is given with no date. The fact-check (round 1, row 18) records a review of January 2023 for work begun in December 2022. Add the date.
