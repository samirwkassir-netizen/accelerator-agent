---
name: positioning
description: Stage 3 of the Accelerator. Works out who the product is for, why them, why now, and what keeps a fast AI-built copycat from taking the same customers, using the research and the devil's advocate's open objections. Use after the devils-advocate gate has passed, or when the founder asks to position or reposition an existing Accelerator project.
argument-hint: "[project-slug]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
---

# Stage 3: positioning

Arguments: $ARGUMENTS

Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`.

Then run its steps 0 to 5 with the parameters below.

## Stage parameters

- Stage id `positioning`, folder `03-positioning/`.
- Needs: `devils-advocate` passed.
- Reads: `P/state.json` (objections and verdict), `P/00-intake/intake.md`, `P/01-market-research/market-research.md`, `P/02-devils-advocate/case-against.md`, `P/sources.json`.
- Writes: `P/03-positioning/positioning.md`.
- Rubric: `${CLAUDE_SKILL_DIR}/rubric.md`
- Reference: `${CLAUDE_SKILL_DIR}/references/positioning-method.md`

## Scout questions (step 1)

1. How does each of the three closest competitors named in the market research describe itself and price itself on its own website today?
2. In the last 12 months, which new products in <the category> were launched that are built mostly with AI tools or sold at a much lower price? Name them and what they offer.
3. What dated change (a rule, a technology, a price, a customer habit) in <country> in the last 24 months makes this product more wanted or more possible now?
4. Does the positioning method in the bundled note still match its source?

## Generate (step 2)

Write `P/03-positioning/positioning.md` yourself. Read the reference first and work through its five components in its order. Use facts already in the ledger and in the freshness note; cite each one. If you need a fact that is in neither, run at most 5 web searches, open the page, and cite it with an `[N..]` key and a pending file `P/03-positioning/positioning.sources.json`, then merge it as the loop's step 2 says.

The file has exactly these sections:

```
# Positioning: <idea one-liner>
Written on: YYYY-MM-DD.

## 1. What customers would do without this
The real alternatives, from the research, with what each costs the customer. Include "do nothing".

## 2. What this offers that those do not
A short list. Each item is something the alternatives lack today, checked against their own sites in the freshness note. Mark each item "true today" or "planned".

## 3. What that is worth to the customer
For each item in section 2, the result for the customer, in their terms: money saved, time saved, sales gained. Use a number where a source or the founder gives one.

## 4. Who cares most
One narrow group to win first. Say how many of them exist (cited), where they are, and how the founder reaches them with the hours and capital in the intake record.

## 5. The market category
The few words a customer would use to describe what this is, so its value is obvious.

## 6. Why now
The dated change that makes this the right time, with its source. If there is none, say so.

## 7. What a copycat cannot take
Assume a competitor can rebuild the product with AI tools in a few weeks. List what they still could not copy quickly: relationships, a licence, local trust, proprietary data, a distribution channel, a cost advantage. For each, say whether the founder has it today or must build it, and how. If the honest answer is "nothing yet", say that, and name the one thing to build first.

## 8. Positioning statement
One sentence: For <who cares most>, <name> is the <category> that <value>, unlike <main alternative>, because <what a copycat cannot take>.

## 9. Open objections this answers, and does not
A table: objection id | what this positioning changes | still open?
Cover every objection in state that is not `closed`.

## 10. How to test it
A script for five customer conversations this week: three questions to ask, and the answer that would show this positioning is wrong.
```

Rules for this stage:

- The difference in section 2 must be a fact about the offer, not an adjective. "Replies in Arabic within one hour, seven days a week" is a difference. "Better service" is not.
- Never claim that nobody can copy the product, and never rest the defence on being first.
- Do not close an objection here. Only the devil's advocate closes objections. Section 9 says what changed.

## Fact-check and critic (steps 3 and 4)

The file to check and to score is `P/03-positioning/positioning.md`.

## Gate summary (step 5)

- The positioning statement.
- Who cares most, and how many of them there are, with the citation.
- The one thing a copycat cannot take, and whether the founder has it today.
- Which open objections are still open after this stage.
