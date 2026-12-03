# Stage 5: financing map

Command: `/accelerator:financing-map`. Skill: [skills/financing-map](../../skills/financing-map/SKILL.md). Subagent: [funding-researcher](../../agents/funding-researcher.md).

## What it does

It maps where this founder could get money: grants, angel investors, accelerators, venture capital, bank loans, revenue-based financing and venture debt. Every option is a real, named one, checked on the provider's own website for the founder's country. It also explains equity and debt in plain words.

## Why it exists

Funding advice is usually generic and written for one country. A founder in Beirut or Lagos needs to know which programmes actually accept them, what each gives, what each takes, and when to apply. And they need to know which kinds of money do not fit their stage, so they stop chasing them.

Two terms, explained in the map:

- Equity: selling a share of the company. Nothing is owed back if the business fails, but the founder owns less and shares control.
- Debt: borrowing. The founder keeps the whole company, and must repay whether or not the business works.

## What goes in

- The capital plan: how much is needed, by when, and which milestone it depends on.
- The scout's freshness note: programmes taking applications now, state loan schemes, and any rules on foreign investment or moving money.
- A bundled note on [funding types](../../skills/financing-map/references/funding-types.md).

## What comes out

- `05-financing-map/options.md`: the researcher's table. One row per funder: what it gives, what it takes, who is eligible, how and when to apply, whether it fits now or later, the date it was verified, and the source.
- `05-financing-map/financing-map.md`: equity and debt explained, how much and when, what fits today, what fits after a milestone, the seven types one by one, a sensible order to try them with reasons, what each will ask for, and what could not be verified.

## How quality is checked

- A funder that could not be confirmed on its own website is not on the list. It goes under "What we could not verify".
- Fact-check of every amount, percentage, rate and deadline against the provider's page.
- The critic scores against [eight criteria](../../skills/financing-map/rubric.md). Automatic fails: a named option with no provider source, an option listed as fitting today when its rules exclude the founder, a term stated with no source, and a missing "this is not advice" line.

This stage gives information, not financial or legal advice.

## Example output

The excerpt below is illustrative. The names and numbers are made up to show the format; they are not research.

```
## 3. What fits today
| Name | Type | What it gives | What it takes | How to apply | Deadline | Source |
|---|---|---|---|---|---|---|
| <programme name> | Grant | up to USD 10,000 | nothing (grant) | online form | 2027-02-15 | [S14] |

## 5. The seven types, one by one
Venture debt: no real option for this founder today, because lenders in this
market ask for an existing venture capital round [S17].
```
