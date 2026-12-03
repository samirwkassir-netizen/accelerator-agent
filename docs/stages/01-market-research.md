# Stage 1: market research

Command: `/accelerator:market-research`. Skill: [skills/market-research](../../skills/market-research/SKILL.md). Subagent: [market-researcher](../../agents/market-researcher.md).

## What it does

It researches the market on the web and writes a report in which every claim has a source: whether the problem is real, who the customers are and how many exist, who already sells to them, and how big the market is. The market size is built bottom-up, from counted customers and a real price.

## Why it exists

Founders tend to size a market from a headline ("a USD 10 billion industry") and to meet their competitors after launch. This stage does the looking first, and writes down what it could not find instead of filling the gap.

## What goes in

- The intake record.
- The scout's freshness note: the latest official counts, recent moves by competitors, rule changes, today's exchange rate.
- A bundled note on bottom-up sizing, used as a fallback.

## What comes out

`01-market-research/market-research.md`, with these sections: summary, the problem, the customers, competitors (a table with name, what they sell, price, where, size or funding, source), market size (the inputs, the arithmetic, then TAM, SAM and SOM), and "What we could not find".

Three terms, explained once in the report:

- TAM, total addressable market: every customer of this type in the chosen area, times what one spends a year.
- SAM, serviceable available market: the part this product, language and channel can actually serve.
- SOM, serviceable obtainable market: what this founder can win in three years with the money and hours they have.

## How quality is checked

- The researcher has web tools and nothing else: no shell, no way to change the state.
- The fact-checker opens every cited source and checks each number, name and claim. Anything unsupported is removed or marked.
- The critic scores against [eight criteria](../../skills/market-research/rubric.md). Automatic fails include any uncited number, a market size that is only a share of a big headline number, a competitor named without a source, and a missing "What we could not find" section.
- Up to three rounds of revision, then the founder decides at the gate.

## Example output

The excerpt below is illustrative. The names and numbers are made up to show the format; they are not research.

```
## Market size (bottom-up)
| Input | Value | Year | Source |
|---|---|---|---|
| Licensed food trucks in <city> | 420 | 2025 | [S3] |
| Price per truck per month | USD 60 | 2026 | Assumption (founder): planned price |
| Trucks one founder can serve | 80 | | Assumption (agent): 15 hours a week, 45 minutes per truck per week |

TAM = 420 x USD 60 x 12 = USD 302,400 a year.
SOM = 80 x USD 60 x 12 = USD 57,600 a year.

## What we could not find
- How many trucks already pay for bookkeeping. Searched: <the searches>.
```
