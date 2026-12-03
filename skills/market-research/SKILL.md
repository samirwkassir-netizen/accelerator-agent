---
name: market-research
description: Stage 1 of the Accelerator. Researches the market for a founder's idea on the web, with every claim cited (the problem, the customers, the competitors, and TAM, SAM and SOM built bottom-up). Use after intake has passed, or when the founder asks to research or re-research the market for an existing Accelerator project.
argument-hint: "[project-slug]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
---

# Stage 1: market research

Arguments: $ARGUMENTS

Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`.

Then run its steps 0 to 5 with the parameters below.

## Stage parameters

- Stage id `market-research`, folder `01-market-research/`.
- Needs: `intake` passed.
- Reads: `P/state.json`, `P/00-intake/intake.md`, `P/sources.json`.
- Writes: `P/01-market-research/market-research.md` (through the subagent).
- Rubric: `${CLAUDE_SKILL_DIR}/rubric.md`
- Reference: `${CLAUDE_SKILL_DIR}/references/market-sizing.md`

## Scout questions (step 1)

1. Which official registry, census or statistics office counts <the customer group> in <country>, and what is the latest year it covers?
2. In the last 12 months, has any competitor in <the category> in <country> launched, raised money, changed its prices or shut down?
3. In the last 12 months, has any rule changed that affects selling <what is sold> to <the customer group> in <country>?
4. If the local currency is not USD: what is today's exchange rate to USD, from the central bank or another official source?
5. Do the definitions of TAM, SAM and SOM in the bundled sizing note still match what its sources say today?

## Generate (step 2)

Start the subagent `accelerator:market-researcher` and wait for it:

```
Project: P
Mode: write
Read: P/state.json, P/00-intake/intake.md, P/research/freshness/market-research.md, P/sources.json
Sizing reference: <absolute path of references/market-sizing.md>
Write: P/01-market-research/market-research.md and P/01-market-research/market-research.sources.json
```

Then merge its sources:

`STATE merge-sources P --pending P/01-market-research/market-research.sources.json --rewrite P/01-market-research/market-research.md --stage market-research --by market-researcher`

Do not rewrite the report yourself, apart from applying the fact-check in step 3. If the subagent's final message says it found fewer than three competitors, keep that statement in the report; the devil's advocate will search again.

## Revising (step 4, when the critic failed)

Start the same subagent with `Mode: revise` and one more line: `Critic report: P/reviews/01-market-research.critic-r<round>.md`. Merge its new sources the same way.

## Fact-check and critic (steps 3 and 4)

The file to check and to score is `P/01-market-research/market-research.md`.

## Gate summary (step 5)

- The three closest competitors: name, what they sell, price, each with its citation.
- TAM, SAM and SOM with currency and year, and the one input that moves SOM the most.
- The strongest piece of evidence that the problem is real, with its citation.
- The number of items under "What we could not find", and the most important one.

Say that the next stage is the devil's advocate, which will use this research to argue against the idea.
