# Stage 0: intake

Command: `/accelerator:intake`. Skill: [skills/intake](../../skills/intake/SKILL.md).

## What it does

It writes down the idea and the founder's real limits: country, the money they can put in, the hours they have, their skills and their team. Before that, it does two checks. It refuses ideas that are illegal or built on harming people. And if the idea is too vague to judge, it asks sharper questions and does not start research.

## Why it exists

Every later stage depends on these facts. A plan for USD 50,000 is useless to a founder with USD 5,000. A market study for "everyone" studies nothing. Writing the facts down once, in the founder's own words, stops later stages from quietly assuming better ones.

## What goes in

- The founder's description of the idea.
- Twelve facts: what is sold, who pays, their problem, the price, how the first customers will be reached, country and city, capital in USD, hours per week, months without income, skills and team, evidence so far, and the type of idea.
- In a scripted run, the same facts from a `founder.md` file.

## What comes out

- `00-intake/answers.md`: the founder's answers, word for word.
- `00-intake/intake.md`: the record, with a "Rules to know" section (licences and registration, found by the scout and cited) and an "Open gaps" section for anything the founder did not know.
- The project folder itself, with `state.json` and a dashboard `README.md`.

## How quality is checked

- The scout looks up whether the activity is legal and licensed in the founder's country. If it is illegal there, the run stops.
- The fact-checker verifies the "Rules to know" section against its sources.
- The critic scores the record against [seven criteria](../../skills/intake/rubric.md). It fails automatically if the record contains anything the founder did not say, if capital or hours is missing, or if the customer is "everyone".
- The founder confirms the record at the gate.

## Example output

The excerpt below is illustrative. The names and numbers are made up to show the format; they are not research.

```
# Intake: Weekly accounting for food trucks
Recorded on: 2026-12-01. Mode: interactive.
Screen: not refused. Regulated: yes (bookkeeping for others may need registration).

## The founder
- Country and city: <country>, <city>
- Capital the founder can put in: USD 4,000
- Hours per week: 15

## Rules to know
- <the licence or registration rule, in one sentence> [S1]

## Open gaps
- The founder does not know yet what one customer would pay per month.
```
