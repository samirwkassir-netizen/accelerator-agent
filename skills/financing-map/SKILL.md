---
name: financing-map
description: Stage 5 of the Accelerator. Maps where this founder could get money (grants, angels, accelerators, venture capital, bank loans, revenue-based financing, venture debt) with real named options verified on each provider's own website for the founder's country, and explains equity and debt in plain words. Use after the capital plan has passed, or when the founder asks where to find funding for an existing Accelerator project.
argument-hint: "[project-slug]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
---

# Stage 5: financing map

Arguments: $ARGUMENTS

Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`.

Then run its steps 0 to 5 with the parameters below.

## Stage parameters

- Stage id `financing-map`, folder `05-financing-map/`.
- Needs: `capital-plan` passed (or skipped).
- Reads: `P/state.json`, `P/00-intake/intake.md`, `P/04-capital-plan/capital-plan.md`, `P/sources.json`.
- Writes: `P/05-financing-map/options.md` (through the subagent), `P/05-financing-map/financing-map.md`.
- Rubric: `${CLAUDE_SKILL_DIR}/rubric.md`
- Reference: `${CLAUDE_SKILL_DIR}/references/funding-types.md`

## Scout questions (step 1)

1. Which grants, competitions and accelerator programmes that accept founders from <country> in <sector> are taking applications now or in the next six months, and what are their deadlines?
2. What state-backed loan or guarantee schemes for small businesses exist in <country> today, and are they currently lending?
3. Are there current restrictions in <country> on receiving foreign investment, holding foreign currency or moving money in and out that affect raising money?
4. What are the current published terms of the standard deals named in the bundled note (for example an accelerator's standard investment)?
5. The bundled note's figures for revenue-based financing and venture debt come from one lender's guide for France and a 2021 article. What do lenders that serve <country> publish today about cost and who qualifies?

## Generate (step 2)

**First**, start the subagent `accelerator:funding-researcher` and wait for it:

```
Project: P
Mode: write
Read: P/state.json, P/00-intake/intake.md, P/04-capital-plan/capital-plan.md, P/research/freshness/financing-map.md, P/sources.json
Funding types reference: <absolute path of references/funding-types.md>
Write: P/05-financing-map/options.md and P/05-financing-map/options.sources.json
```

Merge its sources:

`STATE merge-sources P --pending P/05-financing-map/options.sources.json --rewrite P/05-financing-map/options.md --stage financing-map --by funding-researcher`

**Then** write `P/05-financing-map/financing-map.md` yourself, from `options.md`, the capital plan and the reference. Add no funder that is not in `options.md`. It has exactly these sections:

```
# Financing map: <idea one-liner>
Written on: YYYY-MM-DD. Country: <country>. Stage of the company: <idea | product built | first revenue | growing revenue>.
This is information, not financial or legal advice. Check terms with the provider and a professional before signing anything.

## 1. Equity and debt, in plain words
What each one is, what the founder gives up, and what happens if the business fails, in under 200 words, cited to the reference's sources or the freshness note. Then one worked example with this founder's own numbers, labelled as an example.

## 2. How much, and when
From the capital plan: the amount the founder's own money does not cover, the date it is needed, and the milestone it depends on.

## 3. What fits today
Only options marked `fits now` in options.md: name | type | what it gives | what it takes | how to apply | deadline | source. For each, one sentence on why the founder is eligible today.

## 4. What fits after a milestone
Options marked `fits later`, grouped by the milestone from the capital plan that would make the founder eligible.

## 5. The seven types, one by one
Grants and competitions; angels; accelerators; venture capital; bank loans; revenue-based financing; venture debt. For each: one plain sentence on what it is, then the verified options, or "No real option for this founder today, because <reason>".

## 6. A sensible order to try them
An ordered list with the reason for each position: what it costs the founder (share of the company, interest, time), how fast it is, and how likely it is given the eligibility rules. Label the order `Assumption (agent)`.

## 7. What each will ask for
The documents and numbers each type asks for, and which later stage produces them (forecast and valuation, investor deck).

## 8. What we could not verify
Copied from options.md, plus anything the scout could not confirm.
```

## Revising (step 4, when the critic failed)

If a required change needs new or re-checked funders, start the subagent again with `Mode: revise` and the line `Critic report: P/reviews/05-financing-map.critic-r<round>.md`, merge its sources, then update `financing-map.md`. Otherwise edit `financing-map.md` yourself.

## Fact-check and critic (steps 3 and 4)

Files to check and to score: `options.md` and `financing-map.md`.

## Gate summary (step 5)

- How much is needed and by when.
- The options that fit today: name, type, what it gives, deadline, each with its citation.
- The first one to try, and why.
- The types with no real option, and the count of names that could not be verified.
- The line: "This is information, not financial or legal advice."
