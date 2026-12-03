# Stage 2: the devil's advocate

Command: `/accelerator:devils-advocate`. Skill: [skills/devils-advocate](../../skills/devils-advocate/SKILL.md). Subagent: [devils-advocate](../../agents/devils-advocate.md).

## What it does

It tries to talk the founder out of the idea, with evidence. A separate subagent, whose only job is to argue against the idea, builds a list of objections. The founder answers them. An objection closes only when the answer is specific and backed by evidence or a credible plan. The stage ends with a plain recommendation: proceed, rework, or kill.

## Why it exists

Most tools that help founders are agreeable. They polish whatever they are given. The cheapest moment to find the reason a business fails is before any money is spent, so this stage comes before all the building stages, and nothing after it can start until it is done. The plugin's state tool enforces that in code.

## What goes in

- The intake record and the market research.
- The scout's freshness note: recent failures of similar companies, the latest failure statistics, rule changes.
- A bundled note on [how startups fail](../../skills/devils-advocate/references/failure-patterns.md), with sources and a "last checked" date.

## What it argues, in order

1. Someone already does it: a named competitor, its price, and why a customer would not switch.
2. Companies like this usually fail this way: a documented pattern or a post-mortem, with its source.
3. The numbers do not close: arithmetic on the founder's own price, costs, capital and hours.
4. This founder, with these means: what the plan needs against what the founder has.
5. Law and rules.
6. Anything else that could end it, such as depending on one platform.

Each objection is `fatal`, `major` or `minor`, and must rest on a source or on the founder's own numbers.

## What closes an objection

An answer that names the thing (a customer, a price, a number, a date) and is backed by something that can be checked, or by a plan with steps, a cost, a date and a number that would show it failed.

What never closes one: confidence ("we will work harder"), dismissal ("they are not real competitors"), passion, hope, or an answer to a different question. The agent says why each open objection stays open.

## The recommendation

- Kill: a fatal objection is not closed.
- Rework: no fatal objection is open, but two or more major ones are.
- Proceed: every fatal objection is closed and at most one major one is not.

For kill and rework, the agent lists what would change its mind. The founder may still continue; the verdict is then recorded as "proceeding against advice" and the open objections follow the idea into every later stage. An illegal or harmful idea is refused, and that cannot be overridden.

## What comes out

- `02-devils-advocate/case-against.md`: the full argument, with the arithmetic.
- `02-devils-advocate/objections.md`: every objection, its evidence, the founder's answer, and why it closed or did not.
- The verdict in `state.json` and on the dashboard.

## How quality is checked

- The case is fact-checked like any other output.
- The critic scores it against [a rubric](../../skills/devils-advocate/rubric.md) in which flattery is an automatic fail. So is an objection with no evidence, and a competitor section with no named competitor.
- After the answers, a [closing audit](../../skills/devils-advocate/closing-rubric.md) checks that nothing was closed on a vague answer.
- The state tool refuses to record a "proceed" while a fatal objection is open, and refuses to close an objection the founder never answered.

## Example output

The excerpt below is illustrative. The names and numbers are made up to show the format; they are not research.

```
## O2: fatal, unit economics, answered

At USD 60 a month per truck and 45 minutes of work per truck per week, you earn
about USD 18 per hour before any cost. You have given no cost for software or
for finding customers.

Evidence: the founder's own numbers
Founder's answer (round 1): We will be more efficient than the others.
Why this is not closed: The answer gives no number. Show the time per truck from
three real customers, or the tool that cuts it and what it costs.
```
